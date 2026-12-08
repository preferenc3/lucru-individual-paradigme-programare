"""
================================================================================
MODULUL `map_generator.py` — GENERATOR PROCEDURAL DE TEMNIȚĂ 2D
================================================================================
Paradigmă: 100% PROCEDURALĂ (zero clase).

Acest modul construiește harta jocului printr-un PIPELINE SECVENȚIAL de proceduri
care transformă pas cu pas o matrice bidimensională de numere întregi:

  [Pas 1] `initializeaza_matrice`     -> Umple matricea H x W cu valoarea `ZID` (0)
  [Pas 2] `genereaza_camere`          -> Sapă camere dreptunghiulare (`PODEA` = 1)
  [Pas 3] `sapa_coridor_l`            -> Unește centrele camerelor prin tuneluri în 'L'
  [Pas 4] `plaseaza_elemente_tactice` -> Presară sanctuare, cufere, lavă și piloni
  [Pas 5] `verifica_conectivitate_bfs`-> Parcurge graful cu BFS pentru a valida accesibilitatea
  [Pas 6] `extrage_pozitii_spawn`     -> Alege coordonatele inițiale pt. erou și inamici
"""

from collections import deque
import random
from typing import Dict, List, Tuple, Any

# ==============================================================================
# CONSTANTE SIMBOLICE PENTRU CODIFICAREA CELULELOR ÎN MATRICEA 2D
# ==============================================================================
ZID = 0       # Celulă solidă: blochează atât deplasarea, cât și linia vizuală
PODEA = 1     # Celulă liberă: cost normal de deplasare (1)
LAVA = 2      # Capcană: traversabilă, dar scade 10 HP și are cost A* mărit (5)
SANCTUAR = 3  # Bonus unic: vindecă +35 HP și +20 Mana la călcare
CUFAR = 4     # Recompensă unică: oferă un obiect consumabil în inventar
PILON = 5     # Obstacol interior: blochează mișcarea și proiectilele la distanță


def initializeaza_matrice(latime: int, inaltime: int, valoare: int = ZID) -> List[List[int]]:
    """
    SUBRUTINA 1: Alocă și inițializează o matrice 2D (listă de liste)
    cu `inaltime` rânduri și `latime` coloane, toate setate pe `valoare`.
    """
    matrice: List[List[int]] = []
    for _ in range(inaltime):
        # Construim un rând nou independent în memorie
        rand: List[int] = [valoare] * latime
        matrice.append(rand)
    return matrice


def verifica_suprapunere_camera(
    camera_noua: Dict[str, int], camere_existente: List[Dict[str, int]], margine: int = 1
) -> bool:
    """
    Funcție procedurală de testare geometrică (AABB collision test pe grilă):
    Verifică dacă dreptunghiul `camera_noua` se suprapune (inclusiv o `margine` de zid)
    cu oricare dintre camerele deja săpate în listă.
    """
    for cam in camere_existente:
        # Condiția ca două dreptunghiuri să fie complet separate pe axele X sau Y
        fara_intersectie = (
            camera_noua["x2"] + margine < cam["x1"]
            or camera_noua["x1"] - margine > cam["x2"]
            or camera_noua["y2"] + margine < cam["y1"]
            or camera_noua["y1"] - margine > cam["y2"]
        )
        # Dacă NU sunt separate, înseamnă că se suprapun
        if not fara_intersectie:
            return True
    return False


def sapa_camera(matrice: List[List[int]], camera: Dict[str, int]) -> None:
    """
    Procedură cu efect lateral (mutație in-place asupra parametrului `matrice`):
    Înlocuiește zidurile din interiorul coordonatelor `[y1..y2, x1..x2]` cu `PODEA`.
    """
    for r in range(camera["y1"], camera["y2"] + 1):
        for c in range(camera["x1"], camera["x2"] + 1):
            matrice[r][c] = PODEA


def centru_camera(camera: Dict[str, int]) -> Tuple[int, int]:
    """Calculează coordonata centrală `(rând, coloană)` a unui dicționar cameră."""
    rand = (camera["y1"] + camera["y2"]) // 2
    col = (camera["x1"] + camera["x2"]) // 2
    return (rand, col)


def sapa_coridor_l(
    matrice: List[List[int]],
    start: Tuple[int, int],
    final: Tuple[int, int],
    rng: random.Random,
) -> None:
    """
    Procedură care sapă un tunel ortogonal în formă de 'L' între două puncte `(r1, c1)` și `(r2, c2)`.
    Alege aleatoriu (50%/50%) dacă merge mai întâi pe orizontală sau pe verticală.
    """
    r1, c1 = start
    r2, c2 = final

    if rng.random() < 0.5:
        # Varianta A: segment orizontal pe rândul r1, apoi segment vertical pe coloana c2
        pas_c = 1 if c2 >= c1 else -1
        for c in range(c1, c2 + pas_c, pas_c):
            matrice[r1][c] = PODEA

        pas_r = 1 if r2 >= r1 else -1
        for r in range(r1, r2 + pas_r, pas_r):
            matrice[r][c2] = PODEA
    else:
        # Varianta B: segment vertical pe coloana c1, apoi segment orizontal pe rândul r2
        pas_r = 1 if r2 >= r1 else -1
        for r in range(r1, r2 + pas_r, pas_r):
            matrice[r][c1] = PODEA

        pas_c = 1 if c2 >= c1 else -1
        for c in range(c1, c2 + pas_c, pas_c):
            matrice[r2][c] = PODEA


def genereaza_camere(
    matrice: List[List[int]],
    latime: int,
    inaltime: int,
    incercari_maxime: int,
    rng: random.Random,
) -> List[Dict[str, int]]:
    """
    SUBRUTINA 2 & 3: Construiește structura arhitecturală a temniței:
    - O cameră centrală spațioasă.
    - Câte o cameră în cele 4 cadrane ale hărții pentru distribuție echilibrată.
    - Camere suplimentare plasate aleatoriu unde mai există spațiu liber.
    - Coridoare în 'L' care leagă camerele într-un graf conex cu bucle tactice.
    """
    camere: List[Dict[str, int]] = []

    # 1. Săpăm camera centrală a arenei
    cw, ch = 5, 3
    cx1 = (latime - cw) // 2
    cy1 = (inaltime - ch) // 2
    camera_centrala = {"x1": cx1, "y1": cy1, "x2": cx1 + cw - 1, "y2": cy1 + ch - 1}
    sapa_camera(matrice, camera_centrala)
    camere.append(camera_centrala)

    # 2. Definim limitele celor 4 cadrane (Stânga-Sus, Dreapta-Sus, Stânga-Jos, Dreapta-Jos)
    cadrane = [
        (1, max(1, cx1 - 4), 1, max(1, cy1 - 3)),
        (min(latime - 4, cx1 + cw + 1), latime - 4, 1, max(1, cy1 - 3)),
        (1, max(1, cx1 - 4), min(inaltime - 4, cy1 + ch + 1), inaltime - 4),
        (min(latime - 4, cx1 + cw + 1), latime - 4, min(inaltime - 4, cy1 + ch + 1), inaltime - 4),
    ]
    rng.shuffle(cadrane)

    for min_x, max_x, min_y, max_y in cadrane:
        w = rng.randint(3, 4)
        h = rng.randint(2, 3)
        x1 = rng.randint(min(min_x, max_x), max(min_x, max_x))
        y1 = rng.randint(min(min_y, max_y), max(min_y, max_y))
        x2 = min(latime - 2, x1 + w - 1)
        y2 = min(inaltime - 2, y1 + h - 1)
        candidat = {"x1": x1, "y1": y1, "x2": x2, "y2": y2}

        sapa_camera(matrice, candidat)
        # Conectăm noua cameră de camera anterioară printr-un coridor în L
        sapa_coridor_l(matrice, centru_camera(camere[-1]), centru_camera(candidat), rng)
        camere.append(candidat)

    # 3. Încercăm adăugarea de camere extra dacă nu se suprapun cu cele existente
    for _ in range(incercari_maxime):
        w = rng.randint(3, 4)
        h = rng.randint(2, 3)
        x1 = rng.randint(1, latime - w - 2)
        y1 = rng.randint(1, inaltime - h - 2)
        candidat = {"x1": x1, "y1": y1, "x2": x1 + w - 1, "y2": y1 + h - 1}

        if not verifica_suprapunere_camera(candidat, camere, margine=1):
            sapa_camera(matrice, candidat)
            sapa_coridor_l(matrice, centru_camera(camere[-1]), centru_camera(candidat), rng)
            camere.append(candidat)

    # 4. Închidem circuitul coridoarelor ca jucătorul să nu rămână prins în fundături
    if len(camere) >= 3:
        sapa_coridor_l(matrice, centru_camera(camere[-1]), centru_camera(camere[0]), rng)
        sapa_coridor_l(matrice, centru_camera(camere[-1]), centru_camera(camere[1]), rng)

    return camere


def verifica_conectivitate_bfs(
    matrice: List[List[int]], start: Tuple[int, int]
) -> List[Tuple[int, int]]:
    """
    SUBRUTINA 5 — ALGORITMUL BFS (Breadth-First Search / Parcurgere în Lățime):
    Explorează procedural matricea pornind din `start`, folosind o coadă FIFO (`deque`)
    și o mulțime `vizitat`, returnând lista tuturor celulelor la care se poate ajunge pe jos.
    """
    inaltime = len(matrice)
    latime = len(matrice[0])
    vizitat = set([start])
    coada = deque([start])
    accesibile: List[Tuple[int, int]] = []

    # Vectorii de deplasare pe cele 4 direcții cardinale (Sus, Jos, Stânga, Dreapta)
    directii = [(-1, 0), (1, 0), (0, -1), (0, 1)]

    while coada:
        r, c = coada.popleft()
        accesibile.append((r, c))

        for dr, dc in directii:
            nr, nc = r + dr, c + dc
            # Verificăm încadrarea în matrice și dacă celula nu este zid/pilon
            if 0 <= nr < inaltime and 0 <= nc < latime:
                if (nr, nc) not in vizitat and matrice[nr][nc] not in (ZID, PILON):
                    vizitat.add((nr, nc))
                    coada.append((nr, nc))

    return accesibile


def numara_vecini_liberi(matrice: List[List[int]], r: int, c: int) -> int:
    """Numără câți vecini ortogonali ai celulei `(r, c)` sunt de tip `PODEA`."""
    liberi = 0
    for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
        if matrice[r + dr][c + dc] == PODEA:
            liberi += 1
    return liberi


def plaseaza_elemente_tactice(
    matrice: List[List[int]],
    pozitie_start: Tuple[int, int],
    dificultate: str,
    rng: random.Random,
) -> Dict[str, int]:
    """
    SUBRUTINA 4: Populează camerele deschise cu obiecte interactive de teren:
    - Sanctuare de vindecare (`SANCTUAR`)
    - Cufere cu obiecte (`CUFAR`)
    - Bălți de lavă (`LAVA`)
    - Piloni de acoperire tactică (`PILON`), validați cu BFS ca să nu blocheze niciodată un coridor!
    """
    inaltime = len(matrice)
    latime = len(matrice[0])
    candidati: List[Tuple[int, int]] = []

    # Selectăm doar celule aflate în zone largi (cel puțin 3 vecini liberi)
    for r in range(1, inaltime - 1):
        for c in range(1, latime - 1):
            if (r, c) != pozitie_start and matrice[r][c] == PODEA:
                if numara_vecini_liberi(matrice, r, c) >= 3:
                    candidati.append((r, c))

    rng.shuffle(candidati)

    nr_lava = {"usor": 2, "normal": 4, "greu": 6}.get(dificultate, 4)
    nr_sanctuare = 2
    nr_cufere = 2
    nr_piloni = 2

    contoare = {"lava": 0, "sanctuare": 0, "cufere": 0, "piloni": 0}
    # Numărăm câte celule sunt conectate înainte de a pune piloni solizi
    total_initial = len(verifica_conectivitate_bfs(matrice, pozitie_start))

    for r, c in candidati:
        if contoare["sanctuare"] < nr_sanctuare:
            matrice[r][c] = SANCTUAR
            contoare["sanctuare"] += 1
        elif contoare["cufere"] < nr_cufere:
            matrice[r][c] = CUFAR
            contoare["cufere"] += 1
        elif contoare["lava"] < nr_lava:
            matrice[r][c] = LAVA
            contoare["lava"] += 1
        elif contoare["piloni"] < nr_piloni and numara_vecini_liberi(matrice, r, c) == 4:
            # Punem temporar pilonul și testăm cu BFS dacă nu a tăiat accesul spre vreo cameră
            matrice[r][c] = PILON
            if len(verifica_conectivitate_bfs(matrice, pozitie_start)) == total_initial - 1:
                total_initial -= 1
                contoare["piloni"] += 1
            else:
                # Dacă pilonul ar bloca o intrare, anulăm modificarea
                matrice[r][c] = PODEA

    return contoare


def extrage_pozitii_spawn(
    matrice: List[List[int]],
    accesibile: List[Tuple[int, int]],
    start_erou: Tuple[int, int],
    dificultate: str,
    rng: random.Random,
) -> List[Dict[str, Any]]:
    """
    SUBRUTINA 6: Selectează poziții libere din lista validată BFS pentru inamici,
    impunând o distanță Manhattan >= 5 față de locul de start al eroului.
    """
    eligibile = [
        pos
        for pos in accesibile
        if matrice[pos[0]][pos[1]] == PODEA
        and (abs(pos[0] - start_erou[0]) + abs(pos[1] - start_erou[1])) >= 5
    ]
    rng.shuffle(eligibile)

    config_inamici = {
        "usor": ["goblin", "goblin", "golem"],
        "normal": ["goblin", "goblin", "golem", "dragon"],
        "greu": ["goblin", "golem", "golem", "dragon", "goblin"],
    }.get(dificultate, ["goblin", "goblin", "golem", "dragon"])

    spawns: List[Dict[str, Any]] = []
    for idx, tip in enumerate(config_inamici):
        if idx < len(eligibile):
            spawns.append({"tip": tip, "pozitie": eligibile[idx]})
    return spawns


def genereaza_harta_procedural(
    latime: int = 15,
    inaltime: int = 11,
    dificultate: str = "normal",
    seed: int | None = None,
) -> Dict[str, Any]:
    """
    FUNCȚIA PRINCIPALĂ (Orchestratorul Pipeline-ului Procedural):
    Apelează în ordine subrutinele 1..6 și returnează un dicționar pur de date.
    Același `seed` va produce de fiecare dată exact aceeași hartă (determinism procedural).
    """
    seed_folosit = seed if seed is not None else random.randint(1000, 99999)
    rng = random.Random(seed_folosit)

    # 1. Alocare matrice plină cu ziduri
    matrice = initializeaza_matrice(latime, inaltime, ZID)

    # 2 & 3. Săpare camere și coridoare
    camere = genereaza_camere(matrice, latime, inaltime, incercari_maxime=20, rng=rng)

    # Alegem punctul de plecare al eroului într-o cameră laterală
    camera_start = camere[1] if len(camere) > 1 else camere[0]
    start_erou = centru_camera(camera_start)
    matrice[start_erou[0]][start_erou[1]] = PODEA

    # 4. Plasare sanctuare, cufere, lavă și piloni
    elemente = plaseaza_elemente_tactice(matrice, start_erou, dificultate, rng)

    # 5. Validare finală BFS a tuturor celulelor conectate
    accesibile = verifica_conectivitate_bfs(matrice, start_erou)

    # 6. Calcul poziții de apariție pentru monștri
    spawns_inamici = extrage_pozitii_spawn(matrice, accesibile, start_erou, dificultate, rng)

    return {
        "seed": seed_folosit,
        "latime": latime,
        "inaltime": inaltime,
        "dificultate": dificultate,
        "matrice": matrice,
        "numar_camere": len(camere),
        "celule_accesibile": len(accesibile),
        "elemente_tactice": elemente,
        "start_erou": start_erou,
        "spawns_inamici": spawns_inamici,
        "trace_procedural": [
            f"initializeaza_matrice({latime}, {inaltime})",
            f"genereaza_camere(seed={seed_folosit}) -> {len(camere)} camere",
            f"verifica_conectivitate_bfs() -> {len(accesibile)} celule accesibile",
        ],
    }
