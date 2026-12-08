"""
================================================================================
MODULUL `pathfinding.py` — ALGORITMI PROCEDURALI DE NAVIGAȚIE (A* & BRESENHAM)
================================================================================
Paradigmă: 100% PROCEDURALĂ (zero clase).

De ce folosim Paradigma Procedurală pentru acești algoritmi?
- Algoritmii de căutare în grafuri (precum A*) și de geometrie discretă (Bresenham)
  sunt prin natura lor transformări matematice pas-cu-pas asupra unor coordonate `(r, c)`
  și matrici numerice `matrice[r][c]`. Scrierea lor ca funcții pure/proceduri fără
  overhead de obiecte îi face rapizi, clari și ușor de testat izolat.
"""

import heapq
from typing import List, Tuple, Set, Dict
from .map_generator import ZID, PILON, LAVA


def distanta_manhattan(p1: Tuple[int, int], p2: Tuple[int, int]) -> int:
    """
    Euristica h(n) pentru grila ortogonală (4 direcții):
    Suma diferențelor absolute pe rânduri și coloane: |r1 - r2| + |c1 - c2|.
    Este o euristică ADMISIBILĂ (nu supraestimează niciodată numărul real de pași),
    ceea ce garantează că algoritmul A* găsește drumul optim.
    """
    return abs(p1[0] - p2[0]) + abs(p1[1] - p2[1])


def este_celula_traversabila(matrice: List[List[int]], r: int, c: int) -> bool:
    """Returnează `True` dacă `(r, c)` se află în limitele matricei și nu e zid sau pilon."""
    inaltime = len(matrice)
    latime = len(matrice[0])
    if not (0 <= r < inaltime and 0 <= c < latime):
        return False
    return matrice[r][c] not in (ZID, PILON)


def cost_pas_celula(matrice: List[List[int]], r: int, c: int) -> int:
    """
    Funcție de cost pe muchie g(u, v):
    - O podea obișnuită costă 1.
    - O celulă cu LAVĂ costă 5, determinând AI-ul A* să ocolească lava
      ori de câte ori există un drum ocolitor rezonabil!
    """
    if matrice[r][c] == LAVA:
        return 5
    return 1


def reconstruieste_drum(
    parinti: Dict[Tuple[int, int], Tuple[int, int]], curent: Tuple[int, int]
) -> List[Tuple[int, int]]:
    """
    Urmărește dicționarul `parinti` înapoi de la destinație până la start,
    apoi inversează lista pentru a obține pașii în ordinea `[start, ..., destinatie]`.
    """
    drum: List[Tuple[int, int]] = [curent]
    while curent in parinti:
        curent = parinti[curent]
        drum.append(curent)
    drum.reverse()
    return drum


def gaseste_drum_astar(
    matrice: List[List[int]],
    start: Tuple[int, int],
    destinatie: Tuple[int, int],
    pozitii_blocate: Set[Tuple[int, int]],
) -> List[Tuple[int, int]]:
    """
    ALGORITMUL A* (A-Star) IMPLEMENTAT PROCEDURAL:
    Folosește formula `f(n) = g(n) + h(n)`:
      - `g(n)` = costul real acumulat de la `start` până la celula `n`
      - `h(n)` = estimarea Manhattan de la `n` până la `destinatie`
      - `coada_prioritati` (Min-Heap `heapq`) extrage mereu nodul cu cel mai mic `f(n)`.
    """
    if start == destinatie:
        return [start]

    # Elemente în heap: (scor_f, contor_egalitate, coordonata_nod)
    coada_prioritati: List[Tuple[int, int, Tuple[int, int]]] = []
    heapq.heappush(coada_prioritati, (distanta_manhattan(start, destinatie), 0, start))

    parinti: Dict[Tuple[int, int], Tuple[int, int]] = {}
    cost_g: Dict[Tuple[int, int], int] = {start: 0}
    inchise: Set[Tuple[int, int]] = set()
    contor_ordine = 0

    directii = [(-1, 0), (1, 0), (0, -1), (0, 1)]

    while coada_prioritati:
        _, _, curent = heapq.heappop(coada_prioritati)

        # Dacă nodul a fost deja expandat optim, îl sărim
        if curent in inchise:
            continue

        # Am ajuns la țintă -> reconstruim și returnăm traseul complet
        if curent == destinatie:
            return reconstruieste_drum(parinti, curent)

        inchise.add(curent)

        # Explorăm cei 4 vecini ortogonali
        for dr, dc in directii:
            vecin = (curent[0] + dr, curent[1] + dc)

            if not este_celula_traversabila(matrice, vecin[0], vecin[1]):
                continue

            # Evităm celulele ocupate de alte entități (cu excepția celulei țintă finale)
            if vecin in pozitii_blocate and vecin != destinatie:
                continue

            cost_nou = cost_g[curent] + cost_pas_celula(matrice, vecin[0], vecin[1])

            # Relaxarea muchiei: am găsit un drum mai ieftin către `vecin`
            if vecin not in cost_g or cost_nou < cost_g[vecin]:
                cost_g[vecin] = cost_nou
                parinti[vecin] = curent
                contor_ordine += 1
                f_scor = cost_nou + distanta_manhattan(vecin, destinatie)
                heapq.heappush(coada_prioritati, (f_scor, contor_ordine, vecin))

    # Dacă bucla se termină fără a atinge destinația, nu există drum liber
    return []


def calculeaza_mutari_valide(
    matrice: List[List[int]],
    origine: Tuple[int, int],
    pozitii_ocupate: Set[Tuple[int, int]],
) -> List[Tuple[int, int]]:
    """Returnează lista vecinilor direcți (la distanță 1) în care o unitate poate păși."""
    mutari: List[Tuple[int, int]] = []
    for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
        nr, nc = origine[0] + dr, origine[1] + dc
        if este_celula_traversabila(matrice, nr, nc) and (nr, nc) not in pozitii_ocupate:
            mutari.append((nr, nc))
    return mutari


def are_linie_vizuala_libera(
    matrice: List[List[int]], p1: Tuple[int, int], p2: Tuple[int, int]
) -> bool:
    """
    ALGORITMUL LUI BRESENHAM PE GRILĂ 2D (Line-of-Sight / Raycasting discret):
    Trasează o dreaptă discretă între `p1` (atacator) și `p2` (țintă).
    Dacă dreapta intersectează un `ZID` sau un `PILON`, atacul la distanță este blocat!
    """
    r0, c0 = p1
    r1, c1 = p2
    dr = abs(r1 - r0)
    dc = abs(c1 - c0)
    sr = 1 if r0 < r1 else -1
    sc = 1 if c0 < c1 else -1
    eroare = dr - dc

    r, c = r0, c0
    while (r, c) != (r1, c1):
        # Nu testăm chiar celula de plecare, ci doar celulele intermediare de pe traiectorie
        if (r, c) != (r0, c0) and not este_celula_traversabila(matrice, r, c):
            return False

        dublu_err = 2 * eroare
        if dublu_err > -dc:
            eroare -= dc
            r += sr
        if dublu_err < dr:
            eroare += dr
            c += sc

    return True


def calculeaza_celule_in_raza(
    matrice: List[List[int]], origine: Tuple[int, int], raza: int
) -> List[Tuple[int, int]]:
    """
    Scanează pătratul de latură `2 * raza + 1` din jurul `origine` și păstrează
    toate celulele care îndeplinesc ambele condiții:
      1. `distanta_manhattan(origine, celula) <= raza`
      2. `are_linie_vizuala_libera(matrice, origine, celula) == True`
    """
    inaltime = len(matrice)
    latime = len(matrice[0])
    rezultat: List[Tuple[int, int]] = []

    for r in range(max(0, origine[0] - raza), min(inaltime, origine[0] + raza + 1)):
        for c in range(max(0, origine[1] - raza), min(latime, origine[1] + raza + 1)):
            if (r, c) == origine:
                continue
            if distanta_manhattan(origine, (r, c)) <= raza:
                if este_celula_traversabila(matrice, r, c) and are_linie_vizuala_libera(
                    matrice, origine, (r, c)
                ):
                    rezultat.append((r, c))

    return rezultat
