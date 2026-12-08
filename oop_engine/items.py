"""
================================================================================
MODULUL `items.py` — OBIECTE CONSUMABILE ȘI INVENTAR (PARADIGMA OOP)
================================================================================
Acest fișier demonstrează:
1. ABSTRACTIZAREA: Clasa `Obiect(ABC)` nu poate fi instanțiată direct; ea servește
   drept șablon (interfață/contract) pentru orice obiect din joc.
2. MOȘTENIREA & POLIMORFISMUL: Clasele `PotiuneViata`, `ElixirMana` și `PergamentFurie`
   moștenesc `Obiect` și implementează fiecare propria versiune a metodei `aplica()`.
3. COMPUNEREA & ÎNCAPSULAREA: Clasa `Inventar` ascunde lista internă privată `__obiecte`
   (name-mangling cu dublu underscore `__`) astfel încât codul extern să nu poată
   depăși capacitatea maximă a ghiozdanului.
"""

from abc import ABC, abstractmethod
from typing import Dict, List, Any


# ==============================================================================
# [ETAPA OOP 1: ABSTRACTIZARE]
# Clasa `Obiect(ABC)` + metoda `@abstractmethod def aplica()` definesc un șablon
# abstract. Obiectul generic NU poate fi instanțiat direct — doar subclasele lui.
# ==============================================================================
class Obiect(ABC):
    """
    CLASĂ ABSTRACTĂ DE BAZĂ (Abstract Base Class).
    Definește structura comună a tuturor obiectelor consumabile.
    Dacă cineva încearcă `Obiect("x", "y", "z")`, Python aruncă `TypeError`,
    deoarece metoda abstractă `aplica()` nu are implementare în clasa de bază.
    """

    def __init__(self, cod: str, nume: str, descriere: str) -> None:
        # Atribute protejate (prefixate prin convenție OOP în Python cu `_`):
        # nu trebuie modificate direct din exteriorul clasei sau subclaselor.
        self._cod: str = cod
        self._nume: str = nume
        self._descriere: str = descriere

    # ==========================================================================
    # [ETAPA OOP 2: ÎNCAPSULARE]
    # Atributele `_cod`, `_nume`, `_descriere` sunt protejate, iar accesul extern
    # se face exclusiv prin proprietăți read-only `@property` (nu pot fi corupte).
    # ==========================================================================
    @property
    def cod(self) -> str:
        return self._cod

    @property
    def nume(self) -> str:
        return self._nume

    @property
    def descriere(self) -> str:
        return self._descriere

    @abstractmethod
    def aplica(self, tinta: Any) -> Dict[str, Any]:
        """
        METODĂ ABSTRACTĂ POLIMORFICĂ.
        Fiecare subclasă concretă este OBLIGATĂ să suprascrie (override) această metodă
        și să definească ce efect are obiectul asupra entității `tinta`.
        """
        pass

    def to_dict(self) -> Dict[str, Any]:
        """Serializează starea obiectului într-un dicționar pentru trimiterea JSON către UI."""
        return {
            "cod": self._cod,
            "nume": self._nume,
            "descriere": self._descriere,
            # `self.__class__.__name__` reflectă la runtime tipul concret al instanței
            "clasa_oop": self.__class__.__name__,
        }


# ==============================================================================
# [ETAPA OOP 3: MOȘTENIRE] & [ETAPA OOP 4: POLIMORFISM]
# `PotiuneViata`, `ElixirMana` și `PergamentFurie` MOȘTENESC clasa abstractă
# `Obiect` (folosind `super().__init__`) și suprascriu POLIMORFIC `aplica()`.
# ==============================================================================
class PotiuneViata(Obiect):
    """
    SUBCLASĂ CONCRETĂ 1: Moștenește `Obiect`.
    La apelul `aplica(tinta)`, vindecă viața (HP) eroului.
    """

    def __init__(self, valoare_vindecare: int = 45) -> None:
        # Apelăm constructorul clasei părinte (`Obiect`) prin `super().__init__`
        super().__init__(
            cod="hp_potion",
            nume="Poțiune de Viață",
            descriere=f"Restaurează +{valoare_vindecare} HP instantaneu.",
        )
        # Atribut specific doar acestei subclase
        self._valoare_vindecare: int = valoare_vindecare

    def aplica(self, tinta: Any) -> Dict[str, Any]:
        """Implementarea polimorfică specifică pentru Poțiunea de Viață."""
        # Interacțiune între obiecte: trimitem mesajul `.vindeca()` către obiectul `tinta`
        vindecat = tinta.vindeca(self._valoare_vindecare)
        return {
            "succes": True,
            "mesaj": f"{tinta.nume} folosește {self.nume} (+{vindecat} HP).",
            "paradigma": "OOP • Polimorfism (PotiuneViata.aplica)",
            "valoare": vindecat,
        }


class ElixirMana(Obiect):
    """
    SUBCLASĂ CONCRETĂ 2: Moștenește `Obiect`.
    La apelul `aplica(tinta)`, reîncarcă energia magică (Mana) a eroului.
    """

    def __init__(self, valoare_mana: int = 35) -> None:
        super().__init__(
            cod="mana_elixir",
            nume="Elixir de Mana",
            descriere=f"Restaurează +{valoare_mana} Mana pentru abilități.",
        )
        self._valoare_mana: int = valoare_mana

    def aplica(self, tinta: Any) -> Dict[str, Any]:
        """Implementarea polimorfică specifică pentru Elixirul de Mana."""
        recuperat = tinta.restaureaza_mana(self._valoare_mana)
        return {
            "succes": True,
            "mesaj": f"{tinta.nume} bea {self.nume} (+{recuperat} Mana).",
            "paradigma": "OOP • Polimorfism (ElixirMana.aplica)",
            "valoare": recuperat,
        }


class PergamentFurie(Obiect):
    """
    SUBCLASĂ CONCRETĂ 3: Moștenește `Obiect`.
    La apelul `aplica(tinta)`, crește permanent atacul și adaugă un scut protector.
    """

    def __init__(self, bonus_atac: int = 6, bonus_scut: int = 15) -> None:
        super().__init__(
            cod="fury_scroll",
            nume="Pergament de Furie",
            descriere=f"Oferă +{bonus_atac} Atac și +{bonus_scut} Scut.",
        )
        self._bonus_atac: int = bonus_atac
        self._bonus_scut: int = bonus_scut

    def aplica(self, tinta: Any) -> Dict[str, Any]:
        """Implementarea polimorfică specifică pentru Pergamentul de Furie."""
        tinta.creste_atac(self._bonus_atac)
        tinta.adauga_scut(self._bonus_scut)
        return {
            "succes": True,
            "mesaj": f"{tinta.nume} citește {self.nume}: +{self._bonus_atac} Atac, +{self._bonus_scut} Scut!",
            "paradigma": "OOP • Polimorfism (PergamentFurie.aplica)",
            "valoare": self._bonus_atac,
        }


# ==============================================================================
# [ETAPA OOP 2: ÎNCAPSULARE PRIVATĂ] & [BONUS OOP: COMPUNERE]
# Lista `self.__obiecte` este PRIVATĂ (dublu underscore `__`).
# `Inventar.foloseste()` apelează POLIMORFIC `obiect_ales.aplica(posesor)` fără
# niciun `if isinstance(...)`.
# ==============================================================================
class Inventar:
    """
    CLASA INVENTAR — Demonstrează ÎNCAPSULAREA PRIVATĂ și COMPUNEREA.
    Un obiect `Erou` NU moștenește `Inventar` (eroul nu "este un" inventar),
    ci CONȚINE o instanță `Inventar` (eroul "are un" inventar -> Compunere OOP).
    """

    def __init__(self, capacitate_maxima: int = 6) -> None:
        self._capacitate_maxima: int = capacitate_maxima
        # Atribut PRIVAT (`__obiecte` cu dublu underscore):
        # Python aplică name-mangling (`_Inventar__obiecte`), împiedicând accesul accidental
        # din exterior și forțând folosirea metodelor `adauga()` și `foloseste()`.
        self.__obiecte: List[Obiect] = []

    @property
    def capacitate_maxima(self) -> int:
        return self._capacitate_maxima

    @property
    def numar_obiecte(self) -> int:
        return len(self.__obiecte)

    def adauga(self, obiect: Obiect) -> bool:
        """
        Adaugă un obiect polimorfic în inventar doar dacă nu s-a atins limita maximă.
        Returnează `True` dacă obiectul a încăput, sau `False` dacă inventarul e plin.
        """
        if len(self.__obiecte) >= self._capacitate_maxima:
            return False
        self.__obiecte.append(obiect)
        return True

    def foloseste(self, index: int, posesor: Any) -> Dict[str, Any]:
        """
        Extrage obiectul de la poziția `index` și îi apelează POLIMORFIC metoda `.aplica(posesor)`.
        Observație OOP importantă: `Inventar` NU folosește `if isinstance(obiect, PotiuneViata)`!
        El apelează direct `obiect.aplica(posesor)`, lăsând polimorfismul să decidă comportamentul.
        """
        if index < 0 or index >= len(self.__obiecte):
            return {
                "succes": False,
                "mesaj": "Slot de inventar inexistent.",
                "paradigma": "OOP • Încapsulare (Inventar.foloseste)",
            }
        # Scoatem obiectul consumat din lista privată
        obiect_ales: Obiect = self.__obiecte.pop(index)
        # Apel polimorfic (Dynamic Dispatch)
        return obiect_ales.aplica(posesor)

    def to_list(self) -> List[Dict[str, Any]]:
        """Exportă conținutul inventarului sub formă de listă serializabilă JSON."""
        return [
            {"index": idx, **obiect.to_dict()}
            for idx, obiect in enumerate(self.__obiecte)
        ]
