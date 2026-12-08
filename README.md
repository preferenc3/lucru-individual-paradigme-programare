# Lucru Individual — Paradigme de Programare: RPG Tactical Arena (OOP + Procedural)

Aplicație interactivă cu interfață Web minimală și server Python (fără dependențe externe), realizată ca **Lucru Individual la disciplina Paradigme de Programare**, demonstrând colaborarea curată între **Paradigma Orientată pe Obiecte (OOP)** și **Paradigma Procedurală**.

---

## 1. Cum pornești aplicația

Din directorul proiectului (`/Users/preference/.gemini/antigravity/scratch/rpg_paradigme`):

### Varianta A — Interfața Web Modernă (Recomandat pentru prezentare)
```bash
python3 server.py
```
Apoi deschide în browser: **http://127.0.0.1:8080**

### Varianta B — Demonstrație rapidă în Terminal (CLI ASCII)
```bash
python3 cli_demo.py
```

### Varianta C — Rulare teste automate (inclusiv validarea AST că pachetul procedural nu are clase)
```bash
python3 -m unittest discover -s tests -v
```

---

## 2. Împărțirea Arhitecturală pe Cele Două Paradigme

Proiectul separă strict responsabilitățile în două pachete independente, astfel încât fiecare paradigmă este folosită acolo unde excelează:

### A. Paradigma Orientată pe Obiecte — pachetul `oop_engine/`
Modelează **entitățile lumii virtuale, starea lor internă și interacțiunile polimorfice**:

| Concept OOP | Unde este implementat | Cum funcționează în cod |
|---|---|---|
| **Abstractizare** | `oop_engine/entities.py` (`Entitate`), `oop_engine/items.py` (`Obiect`) | Folosește `ABC` și `@abstractmethod` (`abilitate_speciala`, `descriere_clasa`, `aplica`) pentru a impune contracte subclaselor. |
| **Încapsulare** | `Entitate` (`_hp`, `_scut`, `__id`), `Inventar` (`__obiecte`) | Accesul și modificarea stării se fac controlat prin `@property` și `@hp.setter` (care plafonează automat viața în `[0, max_hp]`). |
| **Moștenire (3 niveluri)** | `Entitate -> Erou -> Razboinic / Mag / Arcas`<br>`Entitate -> Monstru -> Goblin / GolemDePiatra / DragonUmbrelor` | Reutilizează logica de bază și specializează atributele și metodele pe ramuri. |
| **Polimorfism** | `abilitate_speciala()`, `Arcas.ataca()`, `Obiect.aplica()` | Războinicul câștigă scut, Magul ignoră armura și se vindecă, Arcașul lovește de două ori / critic, iar poțiunile aplică efecte distincte fără `if/elif` pe tip. |
| **Compunere** | `Erou._inventar = Inventar()` | Fiecare `Erou` deține o instanță `Inventar` care gestionează obiecte `PotiuneViata`, `ElixirMana`, `PergamentFurie`. |

---

### B. Paradigma Procedurală — pachetul `procedural_engine/`
Conține **ZERO clase (`0` definiții `class` — verificat automat prin AST în `tests/test_paradigms.py`)**. Toată logica este bazată pe **descompunere top-down în subrutine/proceduri** care prelucrează structuri simple de date (matrici 2D, tupluri, liste, dicționare):

1. **`procedural_engine/map_generator.py` — Generator Procedural de Temniță 2D**
   - `initializeaza_matrice()` &rarr; `genereaza_camere()` &rarr; `sapa_coridor_l()` &rarr; `plaseaza_elemente_tactice()` &rarr; `verifica_conectivitate_bfs()` &rarr; `extrage_pozitii_spawn()`.
2. **`procedural_engine/pathfinding.py` — Algoritmi pe Graf/Grilă**
   - `gaseste_drum_astar()`: Algoritmul **A\*** scris procedural pentru navigația AI-ului monștrilor și previzualizarea traseului jucătorului (evitând zidurile și ocolind lava cu cost penalizat).
   - `are_linie_vizuala_libera()`: Algoritmul **Bresenham** procedural pentru verificarea obstacolelor pe linia de tir.
3. **`procedural_engine/analytics.py` — Pipeline Procedural de Statistici**
   - `filtreaza_evenimente()` &rarr; agregare metrici &rarr; `sorteaza_evenimente_mergesort()` (**MergeSort** scris manual în stil procedural) &rarr; `calculeaza_rating_performanta()`.

---

## 3. Sfat pentru prezentarea în fața profesorului

1. Deschide aplicația web și apasă butonul **„Explicație Paradigme (Profesor)”** din dreapta-sus pentru a prezenta schema comparativă.
2. Plasează mouse-ul pe hartă pentru a arăta **traseul A\* calculat procedural** în timp real.
3. Apasă **„Pas Auto-Demo”** sau **„Simulare Continuă”** și arată în panoul din dreapta (**Inspector Live Paradigme**) cum fiecare acțiune este etichetată fie `[OOP • Polimorfism]`, fie `[PROCEDURAL • gaseste_drum_astar]`, împreună cu filtrul dedicat `OOP` / `Procedural`.
