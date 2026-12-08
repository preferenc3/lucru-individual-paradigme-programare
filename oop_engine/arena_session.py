"""
================================================================================
MODULUL `arena_session.py` — PUNTEA DINTRE OOP ȘI PARADIGMA PROCEDURALĂ
================================================================================
Acest fișier arată CUM colaborează practic cele două paradigme într-o aplicație reală:

1. Ce face prin OOP (`oop_engine`):
   - Menține obiectul `_erou` și lista polimorfică de obiecte `_monstri`.
   - Execută lupta, abilitățile speciale, scuturile, vindecarea și inventarul
     prin apeluri de metode pe obiecte (`self._erou.abilitate_speciala(tinta)`).

2. Ce deleagă către PARADIGMA PROCEDURALĂ (`procedural_engine`):
   - Construirea matricei 2D a temniței (`genereaza_harta_procedural`).
   - Calculul drumului optim A* pe grilă (`gaseste_drum_astar`).
   - Calculul razei vizuale Bresenham (`calculeaza_celule_in_raza`).
   - Procesarea jurnalului și sortarea MergeSort a statisticilor (`calculeaza_statistici_lupta`).
"""

import random
from typing import Dict, List, Any, Tuple, Optional

from .entities import (
    Erou,
    Monstru,
    Goblin,
    GolemDePiatra,
    DragonUmbrelor,
    creeaza_erou,
)
from .items import PotiuneViata, ElixirMana, PergamentFurie
from procedural_engine import (
    PODEA,
    LAVA,
    SANCTUAR,
    CUFAR,
    genereaza_harta_procedural,
    distanta_manhattan,
    gaseste_drum_astar,
    calculeaza_mutari_valide,
    calculeaza_celule_in_raza,
    calculeaza_statistici_lupta,
)


class SesiuneArena:
    """
    Clasă coordonatoare a unei partide.
    Încapsulează starea meciului curent și înregistrează în `_jurnal` ce paradigmă
    a fost responsabilă pentru fiecare operație executată.
    """

    def __init__(
        self,
        clasa_erou: str = "mag",
        nume_erou: str = "",
        dificultate: str = "normal",
        seed: Optional[int] = None,
    ) -> None:
        # PASUL 1 (PROCEDURAL): Apelăm pipeline-ul procedural pentru a construi matricea 2D
        harta_data = genereaza_harta_procedural(
            latime=15, inaltime=11, dificultate=dificultate, seed=seed
        )
        self._seed: int = harta_data["seed"]
        self._dificultate: str = dificultate
        self._matrice: List[List[int]] = harta_data["matrice"]
        self._info_harta: Dict[str, Any] = {
            "seed": harta_data["seed"],
            "latime": harta_data["latime"],
            "inaltime": harta_data["inaltime"],
            "numar_camere": harta_data["numar_camere"],
            "celule_accesibile": harta_data["celule_accesibile"],
            "elemente_tactice": harta_data["elemente_tactice"],
        }

        # PASUL 2 (OOP): Instanțiem polimorfic subelasa de Erou aleasă
        self._erou: Erou = creeaza_erou(clasa_erou, nume_erou)
        self._erou.pozitie = harta_data["start_erou"]

        # PASUL 3 (OOP): Instanțiem lista polimorfică de Monștri (Goblin, Golem, Dragon)
        self._monstri: List[Monstru] = []
        contor_goblin = 0
        contor_golem = 0
        for sp in harta_data["spawns_inamici"]:
            tip = sp["tip"]
            poz = sp["pozitie"]
            if tip == "goblin":
                contor_goblin += 1
                self._monstri.append(Goblin(pozitie=poz, index=contor_goblin))
            elif tip == "golem":
                contor_golem += 1
                self._monstri.append(GolemDePiatra(pozitie=poz, index=contor_golem))
            elif tip == "dragon":
                self._monstri.append(DragonUmbrelor(pozitie=poz))

        self._inamici_totali: int = len(self._monstri)
        self._tura: int = 1
        self._stare_joc: str = "activ"  # Valori posibile: 'activ', 'victorie', 'infrangere'
        self._jurnal: List[Dict[str, Any]] = []
        self._ultimele_trasee_ai: List[List[List[int]]] = []

        # Consemnăm în jurnal pașii inițiali executați de ambele paradigme
        for pas_proc in harta_data["trace_procedural"]:
            self._adauga_jurnal(
                actor_tip="sistem",
                paradigma="PROCEDURAL • Map Generator",
                mesaj=pas_proc,
            )
        self._adauga_jurnal(
            actor_tip="sistem",
            paradigma=f"OOP • Instanțiere ({self._erou.__class__.__name__})",
            mesaj=f"{self._erou.nume} a intrat în arenă contra {self._inamici_totali} inamici.",
        )

    def _adauga_jurnal(
        self,
        actor_tip: str,
        paradigma: str,
        mesaj: str,
        damage: int = 0,
        critic: bool = False,
    ) -> None:
        """Adaugă un eveniment etichetat cu paradigma aferentă în istoricul meciului."""
        self._jurnal.append(
            {
                "id": len(self._jurnal) + 1,
                "tura": self._tura,
                "actor_tip": actor_tip,
                "paradigma": paradigma,
                "mesaj": mesaj,
                "damage": damage,
                "critic": critic,
            }
        )

    def _monstri_vii(self) -> List[Monstru]:
        """Filtrează lista de obiecte `Monstru` păstrând doar instanțele cu `este_viu == True`."""
        return [m for m in self._monstri if m.este_viu]

    def _monstru_dupa_id(self, monstru_id: int) -> Optional[Monstru]:
        """Caută un monstru viu după proprietatea încapsulată `m.id`."""
        for m in self._monstri_vii():
            if m.id == monstru_id:
                return m
        return None

    def _aplica_efect_teren(self) -> None:
        """
        Verifică celula din matricea procedurală pe care a pășit eroul
        și aplică efectele corespunzătoare prin metodele OOP ale obiectului `Erou`.
        """
        r, c = self._erou.pozitie
        tip_celula = self._matrice[r][c]

        if tip_celula == LAVA:
            # Lava provoacă 10 damage direct (ignoră armura)
            rez = self._erou.primeste_damage(10, ignora_armura=True)
            self._adauga_jurnal(
                actor_tip="monstru",
                paradigma="OOP • Entitate.primeste_damage (Lavă)",
                mesaj=f"Lava arde pe {self._erou.nume} (-{rez['damage_final']} HP)!",
                damage=rez["damage_final"],
            )
        elif tip_celula == SANCTUAR:
            # Sanctuarul restaurează HP și Mana, apoi devine podea normală
            hp_rec = self._erou.vindeca(35)
            mana_rec = self._erou.restaureaza_mana(20)
            self._matrice[r][c] = PODEA
            self._adauga_jurnal(
                actor_tip="erou",
                paradigma="OOP • Încapsulare (vindeca & restaureaza_mana)",
                mesaj=f"Sanctuar: +{hp_rec} HP și +{mana_rec} Mana.",
            )
        elif tip_celula == CUFAR:
            # Cufărul creează o instanță OOP `Obiect` și o adaugă prin compunere în `Inventar`
            self._matrice[r][c] = PODEA
            obiect_gasit = random.choice(
                [PotiuneViata(45), ElixirMana(35), PergamentFurie(6, 15)]
            )
            if self._erou.inventar.adauga(obiect_gasit):
                self._adauga_jurnal(
                    actor_tip="erou",
                    paradigma=f"OOP • Compunere (Inventar.adauga {obiect_gasit.__class__.__name__})",
                    mesaj=f"Cufăr deschis: ai primit {obiect_gasit.nume}!",
                )
            else:
                hp_rec = self._erou.vindeca(20)
                self._adauga_jurnal(
                    actor_tip="erou",
                    paradigma="OOP • Inventar plin -> vindeca",
                    mesaj=f"Inventar plin! Energia cufărului oferă +{hp_rec} HP.",
                )

    def _verifica_final_joc(self) -> None:
        """Actualizează starea sesiunii dacă eroul a murit sau toți inamicii au fost învinși."""
        if not self._erou.este_viu:
            self._stare_joc = "infrangere"
            self._adauga_jurnal(
                actor_tip="sistem",
                paradigma="OOP • Stare Sesiune",
                mesaj=f"{self._erou.nume} a fost învins!",
            )
        elif len(self._monstri_vii()) == 0:
            self._stare_joc = "victorie"
            self._adauga_jurnal(
                actor_tip="sistem",
                paradigma="OOP • Stare Sesiune",
                mesaj=f"VICTORIE în {self._tura} ture!",
            )

    def _executa_tura_inamicilor(self) -> None:
        """
        Tura AI-ului combină ambele paradigme pentru fiecare monstru viu:
        - Dacă eroul e în raza calculată PROCEDURAL -> atacă POLIMORFIC (OOP).
        - Altfel -> calculează PROCEDURAL drumul cel mai scurt cu A* și face un pas.
        """
        self._ultimele_trasee_ai = []
        if self._stare_joc != "activ":
            return

        # Regenerare pasivă de +4 Mana pentru erou la finalul fiecărei ture
        self._erou.restaureaza_mana(4)

        for monstru in self._monstri_vii():
            if not self._erou.este_viu:
                break

            # Apel PROCEDURAL: verificăm linia vizuală și raza de atac pe matrice
            celule_atac = calculeaza_celule_in_raza(
                self._matrice, monstru.pozitie, monstru.raza_atac
            )
            if self._erou.pozitie in celule_atac:
                # Apel OOP POLIMORFIC: 30% șansă abilitate specială, 70% atac normal
                rez = (
                    monstru.abilitate_speciala(self._erou)
                    if random.random() < 0.30
                    else monstru.ataca(self._erou)
                )
                self._adauga_jurnal(
                    actor_tip="monstru",
                    paradigma=rez["paradigma"],
                    mesaj=rez["mesaj"],
                    damage=rez["damage"],
                    critic=rez["critic"],
                )
            else:
                # Apel PROCEDURAL: algoritmul A* găsește drumul optim pe matricea 2D
                ocupate = {m.pozitie for m in self._monstri_vii() if m.id != monstru.id}
                drum = gaseste_drum_astar(
                    self._matrice, monstru.pozitie, self._erou.pozitie, ocupate
                )
                if len(drum) >= 2 and drum[1] != self._erou.pozitie:
                    poz_veche = monstru.pozitie
                    monstru.pozitie = drum[1]
                    self._ultimele_trasee_ai.append([list(p) for p in drum])
                    self._adauga_jurnal(
                        actor_tip="monstru",
                        paradigma="PROCEDURAL • gaseste_drum_astar (A*)",
                        mesaj=f"{monstru.nume} avansează {poz_veche} -> {monstru.pozitie}.",
                    )

        self._tura += 1
        self._verifica_final_joc()

    def muta_erou(self, rand_tinta: int, col_tinta: int) -> Dict[str, Any]:
        """Mută eroul cu 1 pas către celula indicată (folosind A* pentru ținte aflate la distanță)."""
        if self._stare_joc != "activ":
            return {"succes": False, "mesaj": "Partida s-a încheiat."}

        destinatie = (int(rand_tinta), int(col_tinta))
        ocupate = {m.pozitie for m in self._monstri_vii()}

        if destinatie in ocupate:
            return {"succes": False, "mesaj": "Celulă ocupată de un inamic!"}

        if distanta_manhattan(self._erou.pozitie, destinatie) == 1:
            mutari = calculeaza_mutari_valide(self._matrice, self._erou.pozitie, ocupate)
            if destinatie not in mutari:
                return {"succes": False, "mesaj": "Zid sau pilon impenetrabil!"}
            pas_urmator = destinatie
            paradigma_msg = "PROCEDURAL • calculeaza_mutari_valide"
        else:
            drum = gaseste_drum_astar(self._matrice, self._erou.pozitie, destinatie, ocupate)
            if len(drum) < 2:
                return {"succes": False, "mesaj": "Destinație inaccesibilă!"}
            pas_urmator = drum[1]
            paradigma_msg = f"PROCEDURAL • gaseste_drum_astar ({len(drum)-1} pași)"

        veche = self._erou.pozitie
        self._erou.pozitie = pas_urmator
        self._adauga_jurnal(
            actor_tip="erou",
            paradigma=paradigma_msg,
            mesaj=f"{self._erou.nume} se mută {veche} -> {pas_urmator}.",
        )
        self._aplica_efect_teren()
        self._verifica_final_joc()
        if self._stare_joc == "activ":
            self._executa_tura_inamicilor()
        return {"succes": True, "stare": self.exporta_stare()}

    def ataca_inamic(self, monstru_id: int, foloseste_abilitate: bool = False) -> Dict[str, Any]:
        """Verifică procedural raza de atac, apoi execută polimorfic atacul OOP al eroului."""
        if self._stare_joc != "activ":
            return {"succes": False, "mesaj": "Partida s-a încheiat."}

        tinta = self._monstru_dupa_id(int(monstru_id))
        if not tinta:
            return {"succes": False, "mesaj": "Ținta nu mai este activă."}

        celule_in_raza = calculeaza_celule_in_raza(
            self._matrice, self._erou.pozitie, self._erou.raza_atac
        )
        if tinta.pozitie not in celule_in_raza:
            return {
                "succes": False,
                "mesaj": f"Ținta nu este în rază ({self._erou.raza_atac}) sau e după un zid!",
            }

        if foloseste_abilitate:
            rez = self._erou.abilitate_speciala(tinta)
            if not rez.get("succes", True):
                return {"succes": False, "mesaj": rez["mesaj"]}
        else:
            rez = self._erou.ataca(tinta)

        self._adauga_jurnal(
            actor_tip="erou",
            paradigma=rez["paradigma"],
            mesaj=rez["mesaj"],
            damage=rez["damage"],
            critic=rez["critic"],
        )

        # Dacă inamicul a murit, acordăm XP eroului prin metoda încapsulată `castiga_xp`
        if rez.get("ucis"):
            nivel_nou = self._erou.castiga_xp(tinta.xp_recompensa)
            msg = f"{tinta.nume} eliminat (+{tinta.xp_recompensa} XP)."
            if nivel_nou:
                msg += f" Nivelul {self._erou.nivel} atins!"
            self._adauga_jurnal(
                actor_tip="erou",
                paradigma="OOP • Încapsulare (Erou.castiga_xp)",
                mesaj=msg,
            )

        self._verifica_final_joc()
        if self._stare_joc == "activ":
            self._executa_tura_inamicilor()
        return {"succes": True, "stare": self.exporta_stare()}

    def foloseste_obiect_inventar(self, index_slot: int) -> Dict[str, Any]:
        """Folosește un obiect din `Inventar` ca acțiune bonus (fără a pierde tura)."""
        if self._stare_joc != "activ":
            return {"succes": False, "mesaj": "Partida s-a încheiat."}

        rez = self._erou.inventar.foloseste(int(index_slot), self._erou)
        if not rez.get("succes"):
            return {"succes": False, "mesaj": rez["mesaj"]}

        self._adauga_jurnal(
            actor_tip="erou",
            paradigma=rez["paradigma"],
            mesaj=rez["mesaj"],
        )
        return {"succes": True, "stare": self.exporta_stare()}

    def asteapta_si_incarca_mana(self) -> Dict[str, Any]:
        """Acțiune defensivă: încarcă +12 Mana și +5 Scut, apoi trece la tura inamicilor."""
        if self._stare_joc != "activ":
            return {"succes": False, "mesaj": "Partida s-a încheiat."}

        rec = self._erou.restaureaza_mana(12)
        self._erou.adauga_scut(5)
        self._adauga_jurnal(
            actor_tip="erou",
            paradigma="OOP • Încapsulare (restaureaza_mana & adauga_scut)",
            mesaj=f"{self._erou.nume} așteaptă tactic: +{rec} Mana, +5 Scut.",
        )
        self._executa_tura_inamicilor()
        return {"succes": True, "stare": self.exporta_stare()}

    def tura_automata_demo(self) -> Dict[str, Any]:
        """
        Pilot automat pentru demonstrații:
        1. Se vindecă din inventar dacă viața scade sub 45%.
        2. Atacă polimorfic cel mai slăbit inamic aflat în rază.
        3. Sau avansează procedural cu A* către cel mai apropiat inamic.
        """
        if self._stare_joc != "activ":
            return {"succes": False, "mesaj": "Partida s-a încheiat."}

        if self._erou.hp <= int(self._erou.max_hp * 0.45):
            for item in self._erou.to_dict()["inventar"]:
                if item["cod"] == "hp_potion":
                    self.foloseste_obiect_inventar(item["index"])
                    break

        celule_atac = set(
            calculeaza_celule_in_raza(self._matrice, self._erou.pozitie, self._erou.raza_atac)
        )
        tinte_in_raza = [m for m in self._monstri_vii() if m.pozitie in celule_atac]
        if tinte_in_raza:
            tinte_in_raza.sort(key=lambda m: m.hp)
            foloseste_sp = self._erou.mana >= self._erou.cost_abilitate
            return self.ataca_inamic(tinte_in_raza[0].id, foloseste_abilitate=foloseste_sp)

        monstri = self._monstri_vii()
        if not monstri:
            return {"succes": True, "stare": self.exporta_stare()}

        monstri.sort(key=lambda m: distanta_manhattan(self._erou.pozitie, m.pozitie))
        tinta = monstri[0]
        ocupate = {m.pozitie for m in monstri if m.id != tinta.id}
        drum = gaseste_drum_astar(self._matrice, self._erou.pozitie, tinta.pozitie, ocupate)
        if len(drum) >= 2 and drum[1] != tinta.pozitie:
            return self.muta_erou(drum[1][0], drum[1][1])

        return self.asteapta_si_incarca_mana()

    def exporta_stare(self) -> Dict[str, Any]:
        """Colectează datele OOP + rezultatele pipeline-ului statistic PROCEDURAL într-un JSON."""
        ocupate = {m.pozitie for m in self._monstri_vii()}
        mutari_valide = (
            calculeaza_mutari_valide(self._matrice, self._erou.pozitie, ocupate)
            if self._stare_joc == "activ"
            else []
        )
        celule_atac = (
            calculeaza_celule_in_raza(self._matrice, self._erou.pozitie, self._erou.raza_atac)
            if self._stare_joc == "activ"
            else []
        )

        erou_data = self._erou.to_dict()
        # Apel PROCEDURAL către modulul de analiză și sortare MergeSort
        statistici = calculeaza_statistici_lupta(
            jurnal=self._jurnal,
            tura_curenta=self._tura,
            erou_dict=erou_data,
            inamici_ramasi=len(self._monstri_vii()),
            inamici_totali=self._inamici_totali,
        )

        return {
            "stare_joc": self._stare_joc,
            "tura": self._tura,
            "dificultate": self._dificultate,
            "harta": {**self._info_harta, "matrice": self._matrice},
            "erou": erou_data,
            "monstri": [m.to_dict() for m in self._monstri],
            "tactic": {
                "mutari_valide": [list(p) for p in mutari_valide],
                "celule_in_raza_atac": [list(p) for p in celule_atac],
                "ultimele_trasee_ai": self._ultimele_trasee_ai,
            },
            "statistici": statistici,
            "jurnal": list(reversed(self._jurnal[-40:])),
        }
