"""
================================================================================
PACHETUL `oop_engine` — PARADIGMA ORIENTATĂ PE OBIECTE (OOP)
================================================================================
Acest pachet grupează toată logica bazată pe OBIECTE și CLASE a aplicației.

În Paradigma Orientată pe Obiecte, programul este organizat în jurul ENTITĂȚILOR
(obiecte) care combină în aceeași unitate:
  1. STAREA (atributele/datele interne, ex: viața, mana, poziția, lista de poțiuni)
  2. COMPORTAMENTUL (metodele care acționează asupra stării, ex: ataca(), vindeca())

Cei 4 piloni fundamentali OOP + Compunerea demonstrați în acest pachet:
  - ABSTRACTIZARE : Clasele `Entitate` și `Obiect` moștenesc `ABC` (Abstract Base Class)
                    și definesc metode `@abstractmethod` care obligă subclasele să le implementeze.
  - ÎNCAPSULARE   : Datele sensibile sunt ascunse (`_hp` protejat, `__id` și `__obiecte` private)
                    și pot fi citite/modificate doar controlat prin `@property` și setteri cu validare.
  - MOȘTENIRE     : Ierarhie pe 3 niveluri (`Entitate` -> `Erou` -> `Razboinic` / `Mag` / `Arcas`
                    și `Entitate` -> `Monstru` -> `Goblin` / `GolemDePiatra` / `DragonUmbrelor`).
  - POLIMORFISM   : Aceeași metodă apelată (`entitate.abilitate_speciala(tinta)` sau `obiect.aplica(erou)`)
                    produce efecte diferite în funcție de clasa concretă a obiectului la runtime.
  - COMPUNERE     : Relație de tip "ARE-UN" (has-a): un obiect `Erou` conține în interiorul său
                    o instanță a clasei `Inventar`, care la rândul ei agregă obiecte `Obiect`.
"""

# Exportăm clasele principale la nivelul pachetului pentru importuri curate
from .items import Obiect, PotiuneViata, ElixirMana, PergamentFurie, Inventar
from .entities import (
    Entitate,
    Erou,
    Razboinic,
    Mag,
    Arcas,
    Monstru,
    Goblin,
    GolemDePiatra,
    DragonUmbrelor,
    creeaza_erou,
)

__all__ = [
    "Obiect",
    "PotiuneViata",
    "ElixirMana",
    "PergamentFurie",
    "Inventar",
    "Entitate",
    "Erou",
    "Razboinic",
    "Mag",
    "Arcas",
    "Monstru",
    "Goblin",
    "GolemDePiatra",
    "DragonUmbrelor",
    "creeaza_erou",
]
