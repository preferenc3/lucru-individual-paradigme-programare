"""
================================================================================
SUITA DE TESTE AUTOMATE (`test_paradigms.py`)
================================================================================
Verifică atât corectitudinea logică a aplicației, cât și respectarea strictă
a regulilor academice pentru cele două paradigme:
  1. Inspectează arborele sintactic (AST) al întregului pachet `procedural_engine`
     pentru a demonstra că NU conține nicio clasă (`0` noduri `ast.ClassDef`).
  2. Testează Abstractizarea OOP (`TypeError` la instanțierea claselor abstracte).
  3. Testează Încapsularea, Compunerea și Polimorfismul OOP.
  4. Testează generatorul procedural de hărți, algoritmul A* și MergeSort-ul manual.
"""

import ast
import os
import unittest

from oop_engine.entities import (
    Entitate,
    Razboinic,
    Mag,
    Arcas,
    Goblin,
    GolemDePiatra,
)
from oop_engine.items import Obiect, PotiuneViata
from oop_engine.arena_session import SesiuneArena
from procedural_engine import (
    genereaza_harta_procedural,
    gaseste_drum_astar,
    sorteaza_evenimente_mergesort,
)


class TestParadigme(unittest.TestCase):
    def test_procedural_engine_fara_nicio_clasa(self) -> None:
        """
        Demonstrație formală pentru paradigma procedurală:
        Parsează codul sursă al fiecărui fișier din `procedural_engine/` și
        garantează că nu există niciun `class` definit în acel pachet.
        """
        proc_dir = os.path.join(
            os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
            "procedural_engine",
        )
        for fname in os.listdir(proc_dir):
            if fname.endswith(".py"):
                fpath = os.path.join(proc_dir, fname)
                with open(fpath, "r", encoding="utf-8") as f:
                    arbore = ast.parse(f.read(), filename=fname)
                clase_gasite = [
                    nod.name for nod in ast.walk(arbore) if isinstance(nod, ast.ClassDef)
                ]
                self.assertEqual(
                    clase_gasite,
                    [],
                    f"Fișierul procedural {fname} NU are voie să conțină clase!",
                )

    def test_oop_abstractizare(self) -> None:
        """Clasele abstracte `Entitate` și `Obiect` nu pot fi instanțiate direct."""
        with self.assertRaises(TypeError):
            Entitate("Abstract", 100, 10, 2, 1)  # type: ignore
        with self.assertRaises(TypeError):
            Obiect("cod", "Nume", "Desc")  # type: ignore

    def test_oop_incapsulare_si_polimorfism(self) -> None:
        """Verifică protecția `@hp.setter` și apelurile polimorfice ale subclaselor."""
        razboinic = Razboinic("Aldric")
        mag = Mag("Lyra")
        arcas = Arcas("Kael")
        golem = GolemDePiatra(index=1)

        # Încapsulare: setter-ul plafonează automat viața în intervalul [0, max_hp]
        razboinic.hp = 9999
        self.assertEqual(razboinic.hp, razboinic.max_hp)
        razboinic.hp = -50
        self.assertEqual(razboinic.hp, 0)
        self.assertFalse(razboinic.este_viu)
        razboinic.hp = 100

        # Polimorfism Războinic: lovitura specială adaugă scut
        r1 = razboinic.abilitate_speciala(golem)
        self.assertTrue(r1["succes"])
        self.assertGreater(razboinic.scut, 0)

        # Polimorfism Mag: abilitatea ignoră armura Golemului
        golem_hp_inainte = golem.hp
        r2 = mag.abilitate_speciala(golem)
        self.assertTrue(r2["succes"])
        self.assertLess(golem.hp, golem_hp_inainte)

        # Polimorfism Obiect: Poțiunea restaurează HP
        razboinic.hp = 40
        rez_item = PotiuneViata(30).aplica(razboinic)
        self.assertTrue(rez_item["succes"])
        self.assertEqual(razboinic.hp, 70)

        # Polimorfism Arcaș: dublă lovitură la abilitatea specială
        goblin = Goblin(index=1)
        r3 = arcas.abilitate_speciala(goblin)
        self.assertTrue(r3["succes"])

    def test_procedural_harta_astar_si_mergesort(self) -> None:
        """Verifică conectivitatea hărții, existența drumului A* și sortarea MergeSort."""
        harta = genereaza_harta_procedural(latime=15, inaltime=11, dificultate="normal", seed=42)
        self.assertEqual(len(harta["matrice"]), 11)
        self.assertEqual(len(harta["matrice"][0]), 15)
        self.assertGreater(harta["celule_accesibile"], 30)
        self.assertGreaterEqual(len(harta["spawns_inamici"]), 3)

        # A* găsește traseu valid de la erou la fiecare inamic
        start = harta["start_erou"]
        for sp in harta["spawns_inamici"]:
            drum = gaseste_drum_astar(harta["matrice"], start, sp["pozitie"], set())
            self.assertGreaterEqual(len(drum), 2)
            self.assertEqual(drum[0], start)
            self.assertEqual(drum[-1], sp["pozitie"])

        # MergeSort ordonează descrescător după cheia 'damage'
        evenimente = [{"damage": 12}, {"damage": 45}, {"damage": 7}, {"damage": 29}]
        sortate = sorteaza_evenimente_mergesort(evenimente, "damage")
        self.assertEqual([x["damage"] for x in sortate], [45, 29, 12, 7])

    def test_integrare_sesiune_arena(self) -> None:
        """Rulează 5 ture automate și confirmă apelarea ambelor paradigme."""
        sesiune = SesiuneArena(clasa_erou="mag", dificultate="usor", seed=101)
        for _ in range(5):
            rez = sesiune.tura_automata_demo()
            self.assertTrue(rez["succes"])
        stare = sesiune.exporta_stare()
        self.assertGreaterEqual(stare["statistici"]["apeluri_oop"], 1)
        self.assertGreaterEqual(stare["statistici"]["apeluri_procedurale"], 1)


if __name__ == "__main__":
    unittest.main()
