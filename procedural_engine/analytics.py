"""
================================================================================
MODULUL `analytics.py` — PIPELINE PROCEDURAL DE STATISTICI ȘI MERGESORT
================================================================================
Paradigmă: 100% PROCEDURALĂ (zero clase).

Acest modul preia lista brută de dicționare din jurnalul de luptă și o trece
printr-o succesiune de proceduri de prelucrare a datelor:
  1. `filtreaza_evenimente`         -> selecție secvențială după tipul actorului
  2. `sorteaza_evenimente_mergesort`-> sortare Divide-et-Impera O(N log N) scrisă manual
  3. `calculeaza_rating_performanta`-> încadrare pe praguri de scor
  4. `calculeaza_statistici_lupta`  -> agregare completă a indicatorilor de meci
"""

from typing import List, Dict, Any


def interclaseaza_liste(
    stanga: List[Dict[str, Any]], dreapta: List[Dict[str, Any]], cheie: str
) -> List[Dict[str, Any]]:
    """
    Subrutină de INTERCLASARE (Merge) pentru algoritmul MergeSort:
    Primește două subliste deja ordonate descrescător după `cheie` și le combină
    în timp liniar O(len(stanga) + len(dreapta)) într-o singură listă sortată.
    """
    rezultat: List[Dict[str, Any]] = []
    i = 0  # Cursor pentru sublista `stanga`
    j = 0  # Cursor pentru sublista `dreapta`

    # Comparăm elementele din fruntea celor două subliste și îl alegem pe cel mai mare
    while i < len(stanga) and j < len(dreapta):
        if stanga[i].get(cheie, 0) >= dreapta[j].get(cheie, 0):
            rezultat.append(stanga[i])
            i += 1
        else:
            rezultat.append(dreapta[j])
            j += 1

    # Copiem eventualele elemente rămase în sublista stângă
    while i < len(stanga):
        rezultat.append(stanga[i])
        i += 1

    # Copiem eventualele elemente rămase în sublista dreaptă
    while j < len(dreapta):
        rezultat.append(dreapta[j])
        j += 1

    return rezultat


def sorteaza_evenimente_mergesort(
    evenimente: List[Dict[str, Any]], cheie: str = "damage"
) -> List[Dict[str, Any]]:
    """
    ALGORITMUL MERGESORT IMPLEMENTAT PROCEDURAL (fără `.sort()` sau `sorted()`):
    Demonstrează paradigma procedurală clasică de tip Divide-et-Impera:
      - Cazul de bază: o listă cu 0 sau 1 elemente este deja sortată.
      - Împărțire: taie lista în două jumătăți egale.
      - Cucerire & Combinare: sortează recursiv jumătățile și le interclasează.
    """
    if len(evenimente) <= 1:
        return list(evenimente)

    mijloc = len(evenimente) // 2
    jumatate_stanga = sorteaza_evenimente_mergesort(evenimente[:mijloc], cheie)
    jumatate_dreapta = sorteaza_evenimente_mergesort(evenimente[mijloc:], cheie)

    return interclaseaza_liste(jumatate_stanga, jumatate_dreapta, cheie)


def filtreaza_evenimente(
    jurnal: List[Dict[str, Any]], actor_tip: str
) -> List[Dict[str, Any]]:
    """Parcurge secvențial jurnalul și extrage doar acțiunile aparținând `actor_tip`."""
    filtrate: List[Dict[str, Any]] = []
    for intrare in jurnal:
        if intrare.get("actor_tip") == actor_tip:
            filtrate.append(intrare)
    return filtrate


def calculeaza_rating_performanta(scor: int, este_viu: bool) -> str:
    """Atribuie un calificativ final pe baza scorului acumulat și a supraviețuirii."""
    if not este_viu:
        return "C (Căzut în luptă)"
    if scor >= 450:
        return "S (Maestru Tactic)"
    if scor >= 280:
        return "A (Veteran)"
    if scor >= 150:
        return "B (Luptător)"
    return "C (Inițiat)"


def calculeaza_statistici_lupta(
    jurnal: List[Dict[str, Any]],
    tura_curenta: int,
    erou_dict: Dict[str, Any],
    inamici_ramasi: int,
    inamici_totali: int,
) -> Dict[str, Any]:
    """
    PIPELINE-UL PROCEDURAL DE ANALIZĂ:
    Agregă damage-ul total, rata de lovituri critice, raportul de apeluri
    între paradigma OOP și cea Procedurală, topul loviturilor și scorul tactic.
    """
    # 1. Separăm evenimentele eroului de cele ale monștrilor
    actiuni_erou = filtreaza_evenimente(jurnal, "erou")
    actiuni_inamici = filtreaza_evenimente(jurnal, "monstru")

    # 2. Calculăm suma damage-ului provocat și frecvența loviturilor critice
    damage_provocat = 0
    lovituri_critice = 0
    atacuri_erou = 0
    evenimente_cu_damage: List[Dict[str, Any]] = []

    for ev in actiuni_erou:
        dmg = int(ev.get("damage", 0))
        if dmg > 0:
            damage_provocat += dmg
            atacuri_erou += 1
            evenimente_cu_damage.append(ev)
            if ev.get("critic"):
                lovituri_critice += 1

    # 3. Calculăm damage-ul total încasat de la inamici
    damage_primit = 0
    for ev in actiuni_inamici:
        damage_primit += int(ev.get("damage", 0))

    # 4. Numărăm câte operații au fost executate în OOP vs. Procedural
    apeluri_oop = 0
    apeluri_procedurale = 0
    for ev in jurnal:
        eticheta = ev.get("paradigma", "")
        if eticheta.startswith("OOP"):
            apeluri_oop += 1
        elif eticheta.startswith("PROCEDURAL"):
            apeluri_procedurale += 1

    # 5. Ordonăm loviturile cu MergeSort procedural și extragem Top 3
    clasament_lovituri = sorteaza_evenimente_mergesort(evenimente_cu_damage, "damage")
    top_lovituri = [
        {
            "tura": item.get("tura", 1),
            "mesaj": item.get("mesaj", ""),
            "damage": item.get("damage", 0),
        }
        for item in clasament_lovituri[:3]
    ]

    # 6. Calculăm mediile și formula scorului tactic
    medie_dmg_tura = round(damage_provocat / max(1, tura_curenta), 1)
    rata_critica = round((lovituri_critice / max(1, atacuri_erou)) * 100, 1)
    inamici_invinsi = max(0, inamici_totali - inamici_ramasi)

    scor = (
        inamici_invinsi * 100
        + damage_provocat
        - int(damage_primit * 0.5)
        + (erou_dict.get("hp", 0) if erou_dict.get("este_viu") else 0)
    )
    scor = max(0, scor)

    return {
        "tura_curenta": tura_curenta,
        "damage_provocat": damage_provocat,
        "damage_primit": damage_primit,
        "medie_damage_pe_tura": medie_dmg_tura,
        "rata_critica_procente": rata_critica,
        "inamici_invinsi": inamici_invinsi,
        "inamici_totali": inamici_totali,
        "apeluri_oop": apeluri_oop,
        "apeluri_procedurale": apeluri_procedurale,
        "top_lovituri": top_lovituri,
        "scor_tactic": scor,
        "calificativ": calculeaza_rating_performanta(scor, bool(erou_dict.get("este_viu", True))),
    }
