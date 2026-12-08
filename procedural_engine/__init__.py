"""
================================================================================
PACHETUL `procedural_engine` — PARADIGMA PROCEDURALĂ (100% FĂRĂ CLASE)
================================================================================
În Paradigma Procedurală (derivată din programarea imperativă structurată,
specifică limbajelor precum C sau Pascal și suportată nativ de Python):

1. DATELE ȘI FUNCȚIILE SUNT SEPARATE:
   - Nu există clase (`class`), nu există obiecte cu metode proprii (`self`),
     nu există moștenire sau polimorfism.
   - Datele sunt reprezentate prin structuri pasive simple: matrici 2D (`List[List[int]]`),
     tupluri de coordonate `(r, c)`, liste și dicționare.

2. DESCOMPUNERE TOP-DOWN (Divide & Impera pe Subrutine):
   - O problemă mare (ex: generarea unei hărți valide sau calculul statisticilor)
     este spartă într-o secvență ordonată de subrutine/proceduri mici, fiecare
     având o singură responsabilitate clară și flux de control structurat
     (secvență, decizie `if/else`, repetiție `for/while`).

Notă: Testul automat `test_procedural_engine_fara_nicio_clasa` din `tests/test_paradigms.py`
parsează codul sursă al acestui pachet cu AST și garantează că există ZERO clase definite aici.
"""

from .map_generator import (
    ZID,
    PODEA,
    LAVA,
    SANCTUAR,
    CUFAR,
    PILON,
    genereaza_harta_procedural,
)
from .pathfinding import (
    distanta_manhattan,
    gaseste_drum_astar,
    calculeaza_mutari_valide,
    calculeaza_celule_in_raza,
)
from .analytics import (
    sorteaza_evenimente_mergesort,
    calculeaza_statistici_lupta,
)

__all__ = [
    "ZID",
    "PODEA",
    "LAVA",
    "SANCTUAR",
    "CUFAR",
    "PILON",
    "genereaza_harta_procedural",
    "distanta_manhattan",
    "gaseste_drum_astar",
    "calculeaza_mutari_valide",
    "calculeaza_celule_in_raza",
    "sorteaza_evenimente_mergesort",
    "calculeaza_statistici_lupta",
]
