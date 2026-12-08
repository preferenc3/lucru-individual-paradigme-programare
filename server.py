#!/usr/bin/env python3
"""
================================================================================
MODULUL `server.py` — SERVER WEB LOCAL & REST API (BIBLIOTECA STANDARD PYTHON)
================================================================================
Acest fișier pornește un server HTTP multi-threaded local care:
  1. Servește interfața grafică web din folderul `web/` (`index.html`, `styles.css`, `app.js`).
  2. Expune rute JSON (`/api/*`) prin care browserul apelează motorul OOP (`oop_engine`)
     și algoritmii procedurali (`procedural_engine`).

Avantaj major pentru prezentare: NU necesită `pip install` sau biblioteci externe —
funcționează direct pe orice calculator cu Python 3 instalat!
"""

from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
import json
import os
import sys
import threading
from typing import Optional
from urllib.parse import urlparse, parse_qs
import webbrowser

# Determinăm calea absolută către folderul proiectului și subdirectorul `web`
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
WEB_DIR = os.path.join(BASE_DIR, "web")
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from oop_engine.arena_session import SesiuneArena
from procedural_engine import gaseste_drum_astar


class ManagerSesiuneGlobal:
    """
    Clasă simplă (Singleton de aplicație) care păstrează în memorie
    sesiunea curentă de joc și permite reinițializarea unei arene noi.
    """

    def __init__(self) -> None:
        self.sesiune: SesiuneArena = SesiuneArena(
            clasa_erou="mag", nume_erou="Lyra Arhimaga", dificultate="normal"
        )

    def joc_nou(
        self,
        clasa_erou: str = "mag",
        nume_erou: str = "",
        dificultate: str = "normal",
        seed: Optional[int] = None,
    ) -> SesiuneArena:
        """Creează o nouă instanță `SesiuneArena` cu parametrii primiți din UI."""
        self.sesiune = SesiuneArena(
            clasa_erou=clasa_erou,
            nume_erou=nume_erou,
            dificultate=dificultate,
            seed=seed,
        )
        return self.sesiune


# Instanța activă gestionată de server
MANAGER = ManagerSesiuneGlobal()


class ArenaRequestHandler(SimpleHTTPRequestHandler):
    """
    Handler HTTP care moștenește `SimpleHTTPRequestHandler` din biblioteca standard.
    - Orice cerere către `/api/...` este procesată ca API JSON.
    - Orice altă cerere (`/`, `/styles.css`, `/app.js`) servește fișierele din `web/`.
    """

    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=WEB_DIR, **kwargs)

    def end_headers(self) -> None:
        """
        Dezactivăm cache-ul HTTP astfel încât orice Refresh în browser să încarce
        imediat cea mai nouă versiune a fișierelor HTML/CSS/JS.
        """
        self.send_header("Cache-Control", "no-store, no-cache, must-revalidate")
        super().end_headers()

    def log_message(self, format: str, *args) -> None:
        """Afișează în fereastra Terminalului cererile procesate."""
        sys.stdout.write(f"[RPG-Server] {format % args}\n")

    def _trimite_json(self, payload: dict, status: int = 200) -> None:
        """Helper intern care serializează un dicționar Python în răspuns HTTP JSON UTF-8."""
        corp = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(corp)))
        self.end_headers()
        self.wfile.write(corp)

    def _citeste_json_body(self) -> dict:
        """Citește și decodează corpul JSON al unei cereri HTTP POST."""
        lungime = int(self.headers.get("Content-Length", "0"))
        if lungime <= 0:
            return {}
        raw = self.rfile.read(lungime).decode("utf-8")
        return json.loads(raw) if raw else {}

    def do_GET(self) -> None:
        """Tratează cererile HTTP GET (citire stare, previzualizare drum A* și fișiere statice)."""
        parsed = urlparse(self.path)

        # Ruta 1: Returnează starea completă a partidei curente
        if parsed.path == "/api/state":
            self._trimite_json({"succes": True, "stare": MANAGER.sesiune.exporta_stare()})
            return

        # Ruta 2: Calculează PROCEDURAL cu A* drumul de la erou până la celula de sub mouse
        if parsed.path == "/api/preview_path":
            params = parse_qs(parsed.query)
            try:
                r = int(params.get("r", ["0"])[0])
                c = int(params.get("c", ["0"])[0])
                stare = MANAGER.sesiune.exporta_stare()
                matrice = stare["harta"]["matrice"]
                start = tuple(stare["erou"]["pozitie"])
                ocupate = {
                    tuple(m["pozitie"]) for m in stare["monstri"] if m["este_viu"]
                }
                drum = gaseste_drum_astar(matrice, start, (r, c), ocupate)
                self._trimite_json(
                    {
                        "succes": True,
                        "drum": [list(p) for p in drum],
                        "paradigma": "PROCEDURAL • gaseste_drum_astar",
                    }
                )
            except Exception as exc:
                self._trimite_json({"succes": False, "mesaj": str(exc)}, status=400)
            return

        # Pentru orice altă cale, servim fișierele statice din `web/`
        super().do_GET()

    def do_POST(self) -> None:
        """Tratează comenzile de joc trimise de utilizator prin HTTP POST."""
        parsed = urlparse(self.path)
        try:
            data = self._citeste_json_body()
        except Exception:
            self._trimite_json({"succes": False, "mesaj": "Payload JSON invalid."}, status=400)
            return

        # Pornire meci nou (generează hartă procedurală + instanțiază obiecte OOP)
        if parsed.path == "/api/new_game":
            seed_raw = data.get("seed")
            seed_val = None
            if seed_raw not in (None, ""):
                try:
                    seed_val = int(seed_raw)
                except ValueError:
                    seed_val = abs(hash(str(seed_raw))) % 99999
            sesiune = MANAGER.joc_nou(
                clasa_erou=data.get("clasa_erou", "mag"),
                nume_erou=data.get("nume_erou", ""),
                dificultate=data.get("dificultate", "normal"),
                seed=seed_val,
            )
            self._trimite_json({"succes": True, "stare": sesiune.exporta_stare()})
            return

        # Deplasare erou pe grilă
        if parsed.path == "/api/move":
            rez = MANAGER.sesiune.muta_erou(data.get("r", 0), data.get("c", 0))
            self._trimite_json(rez)
            return

        # Atac de bază sau abilitate specială polimorfică
        if parsed.path == "/api/attack":
            rez = MANAGER.sesiune.ataca_inamic(
                monstru_id=data.get("monstru_id", 0),
                foloseste_abilitate=bool(data.get("abilitate", False)),
            )
            self._trimite_json(rez)
            return

        # Folosire obiect din Inventar (Compunere & Polimorfism OOP)
        if parsed.path == "/api/use_item":
            rez = MANAGER.sesiune.foloseste_obiect_inventar(data.get("index", 0))
            self._trimite_json(rez)
            return

        # Așteptare tactică (+Mana și +Scut)
        if parsed.path == "/api/wait":
            rez = MANAGER.sesiune.asteapta_si_incarca_mana()
            self._trimite_json(rez)
            return

        # Executare automată a unei ture demonstrative
        if parsed.path == "/api/auto_turn":
            rez = MANAGER.sesiune.tura_automata_demo()
            self._trimite_json(rez)
            return

        self._trimite_json({"succes": False, "mesaj": "Rută API inexistentă."}, status=404)


def porneste_server(port: int = 8080, deschide_browser: bool = False) -> None:
    """
    Caută primul port liber începând cu `8080`, pornește serverul HTTP
    și (dacă s-a pasat `--open`) deschide automat pagina în browserul implicit.
    """
    server = None
    port_activ = port
    for candidat in range(port, port + 20):
        try:
            server = ThreadingHTTPServer(("127.0.0.1", candidat), ArenaRequestHandler)
            port_activ = candidat
            break
        except OSError:
            continue

    if server is None:
        raise RuntimeError("Nu s-a putut găsi un port disponibil între 8080 și 8099.")

    url = f"http://127.0.0.1:{port_activ}"
    print("============================================================", flush=True)
    print(" RPG Arena (OOP + Paradigma Procedurală) este ACTIVĂ la:", flush=True)
    print(f" -> {url}", flush=True)
    print(" Închide această fereastră sau apasă Ctrl+C pentru oprire.", flush=True)
    print("============================================================", flush=True)

    if deschide_browser:
        # Deschidem browserul după 0.4 secunde, când socket-ul ascultă deja conexiuni
        threading.Timer(0.4, lambda: webbrowser.open(url)).start()

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nServer oprit cu succes.")
        server.server_close()


if __name__ == "__main__":
    port_ales = int(os.environ.get("PORT", "8080"))
    deschide = "--open" in sys.argv
    porneste_server(port_ales, deschide_browser=deschide)
