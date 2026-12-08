r"""
================================================================================
MODULUL `entities.py` — IERARHIA DE ENTITĂȚI DIN ARENĂ (PARADIGMA OOP)
================================================================================
Acest modul reprezintă nucleul Orientat pe Obiecte al aplicației.

Arborele de MOȘTENIRE (pe 3 niveluri):
                        Entitate (ABC - Clasă Abstractă)
                         /                            \
                 Erou (ABC)                         Monstru (ABC)
              /      |      \                     /       |        \
       Razboinic    Mag    Arcas             Goblin  GolemDePiatra  DragonUmbrelor

De ce este OOP alegerea ideală aici?
- Fiecare personaj din arenă are identitate proprie (`__id`), stare proprie încapsulată
  (`_hp`, `_mana`, `_scut`, `_pozitie`) și reacționează diferit la aceleași comenzi
  (`ataca`, `abilitate_speciala`, `primeste_damage`).
- Dacă vrem să adăugăm o nouă clasă de erou (ex: `Paladin`), doar moștenim `Erou`
  și implementăm `abilitate_speciala()`, fără să modificăm restul motorului de joc
  (Principiul Open/Closed din SOLID / OOP).
"""

from abc import ABC, abstractmethod
import random
from typing import Dict, Any, Tuple
from .items import Inventar, PotiuneViata, ElixirMana, PergamentFurie


# ==============================================================================
# [ETAPA OOP 1: ABSTRACTIZARE]
# `Entitate(ABC)` este clasa abstractă de bază (Nivelul 1). Conține metodele
# `@abstractmethod` (`abilitate_speciala` și `descriere_clasa`), deci Python
# interzice instanțierea directă `Entitate(...)` (aruncă TypeError).
# ==============================================================================
class Entitate(ABC):
    """
    NIVELUL 1 ÎN IERARHIE — Clasa Abstractă `Entitate`.
    Conține atributele și metodele comune TUTUROR ființelor vii din arenă
    (atât eroi controlați de jucător, cât și monștri controlați de AI).
    """

    # Atribut de clasă (static): numără câte instanțe `Entitate` au fost create
    # pentru a aloca fiecărui obiect un ID unic.
    _contor_id: int = 0

    def __init__(
        self,
        nume: str,
        max_hp: int,
        atac: int,
        armura: int,
        raza_atac: int,
        pozitie: Tuple[int, int] = (0, 0),
    ) -> None:
        # Incrementăm contorul static al clasei
        Entitate._contor_id += 1

        # `__id` este atribut PRIVAT (dublu underscore) -> nu poate fi suprascris din exterior
        self.__id: int = Entitate._contor_id

        # Atribute PROTEJATE (un singur underscore): accesibile în subclasele derivate
        self._nume: str = nume
        self._max_hp: int = max_hp
        self._hp: int = max_hp          # La creare, entitatea pornește cu viața plină
        self._atac: int = atac          # Puterea de bază a loviturilor
        self._armura: int = armura      # Cât damage fixează/reduce la fiecare lovitură primită
        self._raza_atac: int = raza_atac  # Distanța Manhattan la care poate lovi (1 = melee, >1 = ranged)
        self._scut: int = 0             # Puncte temporare care absorb damage-ul înaintea vieții
        self._pozitie: Tuple[int, int] = pozitie  # Coordonata (rând, coloană) pe matricea 2D

    # ==========================================================================
    # [ETAPA OOP 2: ÎNCAPSULARE]
    # - `self.__id` este PRIVAT (name-mangling).
    # - `self._hp`, `self._mana`, `self._scut` sunt PROTEJATE.
    # - `@property` + `@hp.setter` validează automat ca HP să rămână în [0, max_hp].
    # ==========================================================================

    @property
    def id(self) -> int:
        """Getter pentru ID-ul privat unic al instanței."""
        return self.__id

    @property
    def nume(self) -> str:
        return self._nume

    @property
    def hp(self) -> int:
        """Getter pentru punctele curente de viață."""
        return self._hp

    @hp.setter
    def hp(self, valoare: int) -> None:
        """
        Setter ÎNCAPSULAT cu validare de invariant:
        Nu permite niciodată ca viața să scadă sub 0 (valori negative invalide)
        sau să depășească plafonul `_max_hp`.
        """
        self._hp = max(0, min(self._max_hp, int(valoare)))

    @property
    def max_hp(self) -> int:
        return self._max_hp

    @property
    def atac(self) -> int:
        return self._atac

    @property
    def armura(self) -> int:
        return self._armura

    @property
    def raza_atac(self) -> int:
        return self._raza_atac

    @property
    def scut(self) -> int:
        return self._scut

    @property
    def pozitie(self) -> Tuple[int, int]:
        return self._pozitie

    @pozitie.setter
    def pozitie(self, coord: Tuple[int, int]) -> None:
        """Setter care normalizează poziția sub formă de tuplu de întregi `(rând, coloană)`."""
        self._pozitie = (int(coord[0]), int(coord[1]))

    @property
    def este_viu(self) -> bool:
        """Proprietate calculată dinamic: entitatea trăiește cât timp are HP > 0."""
        return self._hp > 0

    # ==========================================================================
    # METODE COMUNE DE MODIFICARE CONTROLATĂ A STĂRII
    # ==========================================================================

    def vindeca(self, cantitate: int) -> int:
        """
        Crește HP-ul folosind setter-ul încapsulat `self.hp = ...`
        și returnează exact câte puncte de viață au fost restaurate efectiv.
        """
        inainte = self._hp
        self.hp = self._hp + max(0, cantitate)
        return self._hp - inainte

    def adauga_scut(self, valoare: int) -> None:
        """Adaugă puncte de scut temporar."""
        self._scut = max(0, self._scut + valoare)

    def creste_atac(self, bonus: int) -> None:
        """Mărește puterea de atac a entității (ex: la folosirea unui pergament sau level-up)."""
        self._atac = max(1, self._atac + bonus)

    def primeste_damage(self, damage_brut: int, ignora_armura: bool = False) -> Dict[str, Any]:
        """
        Calculează efectul unei lovituri încasate:
        1. Scade armura țintei (cu excepția atacurilor magice care au `ignora_armura=True`).
        2. Scutul activ absoarbe cât poate din damage.
        3. Restul de damage scade din `self.hp` (prin setter-ul validat).
        """
        reducere = 0 if ignora_armura else self._armura
        # Garantăm că orice atac valid produce cel puțin 2 puncte de damage
        damage_dupa_armura = max(2, damage_brut - reducere)

        # Scutul absoarbe prioritar lovitura
        absorbit_scut = min(self._scut, damage_dupa_armura)
        self._scut -= absorbit_scut
        damage_final = damage_dupa_armura - absorbit_scut

        # Actualizăm viața prin setter-ul `@hp.setter`
        self.hp = self._hp - damage_final

        return {
            "damage_final": damage_final,
            "absorbit_scut": absorbit_scut,
            "hp_ramas": self._hp,
            "ucis": not self.este_viu,
        }

    def ataca(self, tinta: "Entitate") -> Dict[str, Any]:
        """
        Metoda standard de atac (moștenită de majoritatea entităților, dar
        SUPRASCRISĂ polimorfic de `Arcas`, care are șansă de lovitură critică).
        """
        variatie = random.randint(-2, 3)
        damage_brut = max(3, self._atac + variatie)
        rezultat = tinta.primeste_damage(damage_brut)

        nota_scut = f" ({rezultat['absorbit_scut']} în scut)" if rezultat["absorbit_scut"] else ""
        return {
            "atacator": self._nume,
            "tinta": tinta.nume,
            "tip": "atac_baza",
            "critic": False,
            "damage": rezultat["damage_final"],
            "absorbit_scut": rezultat["absorbit_scut"],
            "ucis": rezultat["ucis"],
            "paradigma": f"OOP • Moștenire ({self.__class__.__name__}.ataca)",
            "mesaj": f"{self._nume} lovește pe {tinta.nume}: {rezultat['damage_final']} dmg{nota_scut}.",
        }

    # ==========================================================================
    # CONTRACTE ABSTRACTE PENTRU SUBCLASE (ABSTRACTIZARE + POLIMORFISM)
    # ==========================================================================

    @abstractmethod
    def abilitate_speciala(self, tinta: "Entitate") -> Dict[str, Any]:
        """Fiecare subclasă concretă TREBUIE să își implementeze propria abilitate unică."""
        pass

    @abstractmethod
    def descriere_clasa(self) -> str:
        """Returnează o scurtă descriere a specializării clasei."""
        pass

    def to_dict(self) -> Dict[str, Any]:
        """Transformă obiectul într-un dicționar serializabil JSON pentru interfața Web."""
        return {
            "id": self.__id,
            "nume": self._nume,
            "clasa": self.__class__.__name__,
            "hp": self._hp,
            "max_hp": self._max_hp,
            "atac": self._atac,
            "armura": self._armura,
            "scut": self._scut,
            "raza_atac": self._raza_atac,
            "pozitie": list(self._pozitie),
            "este_viu": self.este_viu,
            "descriere": self.descriere_clasa(),
        }


# ==============================================================================
# [ETAPA OOP 3: MOȘTENIRE — NIVELUL 2] & [BONUS OOP: COMPUNERE]
# `Erou(Entitate)` moștenește toate atributele/metodele din `Entitate` prin
# `super().__init__(...)` și adaugă Mana, XP, Nivel și un obiect `Inventar`.
# ==============================================================================

class Erou(Entitate):
    """
    Clasă abstractă intermediară care extinde `Entitate` cu mecanici specifice
    personajului jucătorului: Mana, Nivel, Experiență (XP) și COMPUNEREA cu `Inventar`.
    """

    def __init__(
        self,
        nume: str,
        max_hp: int,
        max_mana: int,
        cost_abilitate: int,
        nume_abilitate: str,
        atac: int,
        armura: int,
        raza_atac: int,
        pozitie: Tuple[int, int] = (0, 0),
    ) -> None:
        # Inițializăm atributele de bază din `Entitate`
        super().__init__(nume, max_hp, atac, armura, raza_atac, pozitie)

        # Atribute suplimentare specifice doar eroilor
        self._max_mana: int = max_mana
        self._mana: int = max_mana
        self._cost_abilitate: int = cost_abilitate
        self._nume_abilitate: str = nume_abilitate
        self._nivel: int = 1
        self._xp: int = 0
        self._ucideri: int = 0

        # COMPUNERE OOP: Eroul DEȚINE o instanță a clasei `Inventar`
        # și începe aventura cu o Poțiune de Viață și un Elixir de Mana.
        self._inventar: Inventar = Inventar(capacitate_maxima=6)
        self._inventar.adauga(PotiuneViata(45))
        self._inventar.adauga(ElixirMana(35))

    @property
    def mana(self) -> int:
        return self._mana

    @mana.setter
    def mana(self, valoare: int) -> None:
        """Setter încapsulat: menține Mana între `[0, _max_mana]`."""
        self._mana = max(0, min(self._max_mana, int(valoare)))

    @property
    def max_mana(self) -> int:
        return self._max_mana

    @property
    def cost_abilitate(self) -> int:
        return self._cost_abilitate

    @property
    def nume_abilitate(self) -> str:
        return self._nume_abilitate

    @property
    def inventar(self) -> Inventar:
        return self._inventar

    @property
    def nivel(self) -> int:
        return self._nivel

    def restaureaza_mana(self, cantitate: int) -> int:
        """Adaugă Mana în mod validat și returnează diferența câștigată."""
        inainte = self._mana
        self.mana = self._mana + max(0, cantitate)
        return self._mana - inainte

    def castiga_xp(self, puncte: int) -> bool:
        """
        Adaugă experiență la învingerea unui inamic.
        Dacă XP-ul atinge pragul `nivel * 100`, eroul crește în nivel și primește bonusuri.
        """
        self._xp += puncte
        self._ucideri += 1
        prag = self._nivel * 100
        if self._xp >= prag:
            self._xp -= prag
            self._nivel += 1
            self._max_hp += 18
            self.hp = self._hp + 25
            self._max_mana += 10
            self.mana = self._mana + 15
            self._atac += 4
            return True
        return False

    def to_dict(self) -> Dict[str, Any]:
        """Extinde dicționarul din `Entitate.to_dict()` cu datele specifice `Erou`."""
        baza = super().to_dict()
        baza.update(
            {
                "mana": self._mana,
                "max_mana": self._max_mana,
                "cost_abilitate": self._cost_abilitate,
                "nume_abilitate": self._nume_abilitate,
                "nivel": self._nivel,
                "xp": self._xp,
                "ucideri": self._ucideri,
                "inventar": self._inventar.to_list(),
            }
        )
        return baza


# ==============================================================================
# [ETAPA OOP 3: MOȘTENIRE — NIVELUL 3] & [ETAPA OOP 4: POLIMORFISM]
# `Razboinic(Erou)`, `Mag(Erou)` și `Arcas(Erou)` moștenesc `Erou` și implementează
# POLIMORFIC metoda `abilitate_speciala()` (iar `Arcas` suprascrie și `ataca()`).
# Aceeași comandă `erou.abilitate_speciala(tinta)` produce 3 comportamente unice!
# ==============================================================================

class Razboinic(Erou):
    """
    Subclasă concretă 1: Războinicul.
    Specializat în luptă corp-la-corp (raza 1), viață mare, armură mare.
    """

    def __init__(self, nume: str = "Aldric Războinicul", pozitie: Tuple[int, int] = (0, 0)) -> None:
        super().__init__(
            nume=nume,
            max_hp=145,
            max_mana=60,
            cost_abilitate=20,
            nume_abilitate="Lovitură Seismică",
            atac=22,
            armura=7,
            raza_atac=1,
            pozitie=pozitie,
        )

    def descriere_clasa(self) -> str:
        return "Tanc melee rezistent; abilitatea acordă scut protector."

    def abilitate_speciala(self, tinta: Entitate) -> Dict[str, Any]:
        """
        Implementare POLIMORFICĂ 1:
        Consumă 20 Mana, lovește cu 165% putere și îi oferă Războinicului +16 Scut.
        """
        if self.mana < self._cost_abilitate:
            return {"succes": False, "mesaj": "Mana insuficientă!"}

        self.mana -= self._cost_abilitate
        damage_brut = int(self._atac * 1.65)
        self.adauga_scut(16)
        rezultat = tinta.primeste_damage(damage_brut)

        return {
            "succes": True,
            "atacator": self._nume,
            "tinta": tinta.nume,
            "tip": "abilitate_speciala",
            "critic": True,
            "damage": rezultat["damage_final"],
            "ucis": rezultat["ucis"],
            "paradigma": "OOP • Polimorfism (Razboinic.abilitate_speciala)",
            "mesaj": f"Lovitură Seismică în {tinta.nume}: {rezultat['damage_final']} dmg și +16 Scut!",
        }


class Mag(Erou):
    """
    Subclasă concretă 2: Magul.
    Atacă de la distanță (raza 3) și are rezervă mare de Mana.
    """

    def __init__(self, nume: str = "Lyra Arhimaga", pozitie: Tuple[int, int] = (0, 0)) -> None:
        super().__init__(
            nume=nume,
            max_hp=105,
            max_mana=110,
            cost_abilitate=25,
            nume_abilitate="Explozie Arcană",
            atac=24,
            armura=3,
            raza_atac=3,
            pozitie=pozitie,
        )
        # Magul primește un Elixir suplimentar de Mana în inventar
        self._inventar.adauga(ElixirMana(35))

    def descriere_clasa(self) -> str:
        return "Atacator magic la distanță (rază 3); ignoră armura inamicului."

    def abilitate_speciala(self, tinta: Entitate) -> Dict[str, Any]:
        """
        Implementare POLIMORFICĂ 2:
        Consumă 25 Mana, ignoră complet armura țintei (`ignora_armura=True`)
        și vindecă Magul cu +10 HP prin drenaj arcan.
        """
        if self.mana < self._cost_abilitate:
            return {"succes": False, "mesaj": "Mana insuficientă!"}

        self.mana -= self._cost_abilitate
        damage_brut = int(self._atac * 1.75)
        rezultat = tinta.primeste_damage(damage_brut, ignora_armura=True)
        vindecat = self.vindeca(10)

        return {
            "succes": True,
            "atacator": self._nume,
            "tinta": tinta.nume,
            "tip": "abilitate_speciala",
            "critic": True,
            "damage": rezultat["damage_final"],
            "ucis": rezultat["ucis"],
            "paradigma": "OOP • Polimorfism (Mag.abilitate_speciala)",
            "mesaj": f"Explozie Arcană în {tinta.nume}: {rezultat['damage_final']} dmg (armură ignorată) și +{vindecat} HP!",
        }


class Arcas(Erou):
    """
    Subclasă concretă 3: Arcașul.
    Demonstrează suprascrierea (override) ATÂT a metodei `ataca()`, CÂT ȘI a `abilitate_speciala()`.
    """

    def __init__(self, nume: str = "Kael Vânătorul", pozitie: Tuple[int, int] = (0, 0)) -> None:
        super().__init__(
            nume=nume,
            max_hp=120,
            max_mana=80,
            cost_abilitate=20,
            nume_abilitate="Ploaie de Săgeți",
            atac=21,
            armura=4,
            raza_atac=3,
            pozitie=pozitie,
        )
        self._inventar.adauga(PergamentFurie(6, 15))

    def descriere_clasa(self) -> str:
        return "Țintaș la distanță (rază 3) cu 35% șansă critică."

    def ataca(self, tinta: Entitate) -> Dict[str, Any]:
        """
        SUPRASCRIERE POLIMORFICĂ (Method Overriding) a atacului de bază:
        Spre deosebire de `Entitate.ataca()`, Arcașul are 35% șansă de lovitură critică (x1.6 dmg).
        """
        este_critic = random.random() < 0.35
        multiplicator = 1.6 if este_critic else 1.0
        damage_brut = int((self._atac + random.randint(0, 4)) * multiplicator)
        rezultat = tinta.primeste_damage(damage_brut)
        prefix = "CRITIC! " if este_critic else ""

        return {
            "atacator": self._nume,
            "tinta": tinta.nume,
            "tip": "atac_baza",
            "critic": este_critic,
            "damage": rezultat["damage_final"],
            "absorbit_scut": rezultat["absorbit_scut"],
            "ucis": rezultat["ucis"],
            "paradigma": "OOP • Polimorfism (Arcas.ataca override)",
            "mesaj": f"{prefix}{self._nume} săgetează pe {tinta.nume}: {rezultat['damage_final']} dmg.",
        }

    def abilitate_speciala(self, tinta: Entitate) -> Dict[str, Any]:
        """
        Implementare POLIMORFICĂ 3:
        Trage două săgeți consecutive (prima ignoră armura).
        """
        if self.mana < self._cost_abilitate:
            return {"succes": False, "mesaj": "Mana insuficientă!"}

        self.mana -= self._cost_abilitate
        lovitura_1 = tinta.primeste_damage(int(self._atac * 1.15), ignora_armura=True)
        lovitura_2 = (
            tinta.primeste_damage(int(self._atac * 1.15))
            if tinta.este_viu
            else {"damage_final": 0, "ucis": True}
        )
        total_dmg = lovitura_1["damage_final"] + lovitura_2["damage_final"]

        return {
            "succes": True,
            "atacator": self._nume,
            "tinta": tinta.nume,
            "tip": "abilitate_speciala",
            "critic": True,
            "damage": total_dmg,
            "ucis": not tinta.este_viu,
            "paradigma": "OOP • Polimorfism (Arcas.abilitate_speciala)",
            "mesaj": f"Ploaie de Săgeți (2 lovituri) în {tinta.nume}: {total_dmg} dmg total!",
        }


# ==============================================================================
# NIVELUL 2 & 3 ÎN IERARHIE (RAMURA AI): Clasa `Monstru` și Subclasele Concrete
# ==============================================================================

class Monstru(Entitate):
    """Clasă abstractă de bază pentru toți inamicii din arenă."""

    def __init__(
        self,
        nume: str,
        tip_cod: str,
        max_hp: int,
        atac: int,
        armura: int,
        raza_atac: int,
        xp_recompensa: int,
        pozitie: Tuple[int, int] = (0, 0),
    ) -> None:
        super().__init__(nume, max_hp, atac, armura, raza_atac, pozitie)
        self._tip_cod: str = tip_cod
        self._xp_recompensa: int = xp_recompensa

    @property
    def tip_cod(self) -> str:
        return self._tip_cod

    @property
    def xp_recompensa(self) -> int:
        return self._xp_recompensa

    def to_dict(self) -> Dict[str, Any]:
        baza = super().to_dict()
        baza.update({"tip_cod": self._tip_cod, "xp_recompensa": self._xp_recompensa})
        return baza


class Goblin(Monstru):
    """Inamic ușor și agil de apropiere."""

    def __init__(self, pozitie: Tuple[int, int] = (0, 0), index: int = 1) -> None:
        super().__init__(
            nume=f"Goblin #{index}",
            tip_cod="goblin",
            max_hp=48,
            atac=13,
            armura=2,
            raza_atac=1,
            xp_recompensa=45,
            pozitie=pozitie,
        )

    def descriere_clasa(self) -> str:
        return "Cercetaș rapid cu pumnal care penetrează armura."

    def abilitate_speciala(self, tinta: Entitate) -> Dict[str, Any]:
        """Atac surpriză al Goblinului care ignoră armura eroului."""
        rezultat = tinta.primeste_damage(self._atac + 5, ignora_armura=True)
        return {
            "atacator": self._nume,
            "tinta": tinta.nume,
            "tip": "abilitate_monstru",
            "critic": True,
            "damage": rezultat["damage_final"],
            "ucis": rezultat["ucis"],
            "paradigma": "OOP • Polimorfism (Goblin.abilitate_speciala)",
            "mesaj": f"{self._nume} lovește cu Pumnal Ascuns: {rezultat['damage_final']} dmg!",
        }


class GolemDePiatra(Monstru):
    """Inamic rezistent cu armură mare și scut mineral."""

    def __init__(self, pozitie: Tuple[int, int] = (0, 0), index: int = 1) -> None:
        super().__init__(
            nume=f"Golem #{index}",
            tip_cod="golem",
            max_hp=82,
            atac=17,
            armura=6,
            raza_atac=1,
            xp_recompensa=70,
            pozitie=pozitie,
        )

    def descriere_clasa(self) -> str:
        return "Colos de granit cu armură ridicată."

    def abilitate_speciala(self, tinta: Entitate) -> Dict[str, Any]:
        """Golemul lovește greu și își activează +10 Scut."""
        self.adauga_scut(10)
        rezultat = tinta.primeste_damage(self._atac + 4)
        return {
            "atacator": self._nume,
            "tinta": tinta.nume,
            "tip": "abilitate_monstru",
            "critic": False,
            "damage": rezultat["damage_final"],
            "ucis": rezultat["ucis"],
            "paradigma": "OOP • Polimorfism (GolemDePiatra.abilitate_speciala)",
            "mesaj": f"{self._nume} folosește Pumn de Stâncă ({rezultat['damage_final']} dmg) și +10 Scut!",
        }


class DragonUmbrelor(Monstru):
    """Boss-ul arenei: poate ataca de la distanță 2 și își regenerează viața."""

    def __init__(self, pozitie: Tuple[int, int] = (0, 0)) -> None:
        super().__init__(
            nume="Dragonul Umbrelor",
            tip_cod="dragon",
            max_hp=135,
            atac=22,
            armura=5,
            raza_atac=2,
            xp_recompensa=150,
            pozitie=pozitie,
        )

    def descriere_clasa(self) -> str:
        return "Boss legendar cu atac de foc la distanță (rază 2)."

    def abilitate_speciala(self, tinta: Entitate) -> Dict[str, Any]:
        """Suflu de foc care ignoră armura și vindecă Dragonul cu +8 HP."""
        rezultat = tinta.primeste_damage(int(self._atac * 1.3), ignora_armura=True)
        vindecat = self.vindeca(8)
        return {
            "atacator": self._nume,
            "tinta": tinta.nume,
            "tip": "abilitate_monstru",
            "critic": True,
            "damage": rezultat["damage_final"],
            "ucis": rezultat["ucis"],
            "paradigma": "OOP • Polimorfism (DragonUmbrelor.abilitate_speciala)",
            "mesaj": f"{self._nume} scuipă Flăcări Umbrelor: {rezultat['damage_final']} dmg (+{vindecat} HP)!",
        }


def creeaza_erou(clasa_aleasa: str, nume: str = "") -> Erou:
    """
    Funcție Factory (Design Pattern OOP):
    Primește un șir ('mag', 'arcas' sau 'razboinic') și returnează o instanță
    polimorfică a subclasei corespunzătoare din `Erou`.
    """
    optiune = (clasa_aleasa or "razboinic").strip().lower()
    if optiune == "mag":
        return Mag(nume=nume or "Lyra Arhimaga")
    if optiune == "arcas":
        return Arcas(nume=nume or "Kael Vânătorul")
    return Razboinic(nume=nume or "Aldric Războinicul")
