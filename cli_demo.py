#!/usr/bin/env python3
"""
Demonstrație rapidă în consolă (CLI) a interacțiunii dintre:
1. Paradigma Procedurală (generare hartă ASCII, BFS, A*, MergeSort statistici)
2. Paradigma OOP (ierarhie Entitate, încapsulare, compunere Inventar, polimorfism)
"""
from oop_engine.arena_session import SesiuneArena
from procedural_engine.map_generator import ZID, LAVA, SANCTUAR, CUFAR, PILON


SIMBOLURI = {
    ZID: "#",
    1: ".",
    LAVA: "~",
    SANCTUAR: "+",
    CUFAR: "$",
    PILON: "O",
}


def afiseaza_harta_ascii(stare: dict) -> None:
    """Funcție procedurală de afișare ASCII a matricei 2D."""
    matrice = stare["harta"]["matrice"]
    erou_poz = tuple(stare["erou"]["pozitie"])
    monstri_poz = {
        tuple(m["pozitie"]): m["tip_cod"][0].upper()
        for m in stare["monstri"]
        if m["este_viu"]
    }

    print(f"\n--- Harta Procedurală (Seed #{stare['harta']['seed']}) ---")
    for r, rand in enumerate(matrice):
        linie = []
        for c, val in enumerate(rand):
            if (r, c) == erou_poz:
                linie.append("@")
            elif (r, c) in monstri_poz:
                linie.append(monstri_poz[(r, c)])
            else:
                linie.append(SIMBOLURI.get(val, "."))
        print(" ".join(linie))
    print("Legendă: @ = Erou | G = Goblin/Golem | D = Dragon | + = Sanctuar | $ = Cufăr | ~ = Lavă")


def ruleaza_demo() -> None:
    print("=================================================================")
    print(" DEMO ACADEMIC: RPG Arena (OOP + Paradigma Procedurală)")
    print("=================================================================")
    sesiune = SesiuneArena(clasa_erou="arcas", nume_erou="Kael Vânătorul", dificultate="usor", seed=2026)
    stare = sesiune.exporta_stare()
    afiseaza_harta_ascii(stare)

    print("\nSimulăm automat 12 ture tactice (A* Procedural + Luptă Polimorfică OOP)...")
    for _ in range(12):
        rez = sesiune.tura_automata_demo()
        stare = rez["stare"]
        if stare["stare_joc"] != "activ":
            break

    afiseaza_harta_ascii(stare)
    stats = stare["statistici"]
    print("\n--- Ultimele 6 intrări din Inspectorul de Paradigme ---")
    for ev in reversed(stare["jurnal"][:6]):
        print(f" [T{ev['tura']}] [{ev['paradigma']}] -> {ev['mesaj']}")

    print("\n--- Raport Procedural (procedural_engine/analytics.py) ---")
    print(f" Stare joc        : {stare['stare_joc'].upper()}")
    print(f" Apeluri OOP      : {stats['apeluri_oop']}")
    print(f" Apeluri Proced.  : {stats['apeluri_procedurale']}")
    print(f" Damage provocat  : {stats['damage_provocat']} (Medie/tură: {stats['medie_damage_pe_tura']})")
    print(f" Scor & Rating    : {stats['scor_tactic']} -> {stats['calificativ']}")


if __name__ == "__main__":
    ruleaza_demo()
