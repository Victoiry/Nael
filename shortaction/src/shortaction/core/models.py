"""
🧩 ShortAction — Modèles de données : combinaisons et conditions.

Une `Combinaison` possède :
- un nom et une description choisis par l'utilisateur,
- une liste de touches normalisées (ex. ["cmd", "shift", "f8"]),
- une action à effectuer (voir core.actions),
- des conditions d'utilisation (toutes les applications, certaines,
  ShortAction actif, condition personnalisée…),
- un identifiant unique et des dates de création/modification.

Les combinaisons sont normalisées sous une forme canonique
(ex. "cmd+shift+f8") pour pouvoir comparer et rechercher facilement.
"""

from __future__ import annotations

import time
import uuid
from dataclasses import dataclass, field

# Ordre canonique des modificatifs (sert à normaliser les combinaisons)
MODIFIATEURS = ("cmd", "ctrl", "alt", "shift", "fn")

# Alias -> nom canonique (symboles macOS, français, anglais, Windows…)
ALIAS_TOUCHE = {
    # Modificateurs
    "command": "cmd", "cmd": "cmd", "⌘": "cmd", "super": "cmd",
    "win": "cmd", "windows": "cmd", "meta": "cmd",
    "control": "ctrl", "ctrl": "ctrl", "^": "ctrl", "start": "ctrl",
    "option": "alt", "alt": "alt", "altgr": "alt", "alt gr": "alt", "⌥": "alt",
    "shift": "shift", "maj": "shift", "⇧": "shift",
    "fn": "fn", "function": "fn",
    # Touches spéciales
    "return": "enter", "enter": "enter", "↩": "enter", "⏎": "enter",
    "escape": "esc", "esc": "esc", "⎋": "esc",
    "backspace": "backspace", "delete": "backspace", "⌫": "backspace",
    "forwarddelete": "delete", "del": "delete", "suppr": "delete",
    "insert": "insert",
    # Navigation
    "up": "up", "down": "down", "left": "left", "right": "right",
    "pageup": "pageup", "page up": "pageup",
    "pagedown": "pagedown", "page down": "pagedown",
    "home": "home", "end": "end",
    # Multimédias (au mieux, selon la plateforme)
    "volumeup": "volumeup", "volumedown": "volumedown", "mute": "mute",
    "playpause": "playpause", "nexttrack": "nexttrack", "prevtrack": "prevtrack",
    # Symboles ambigus
    "plus": "+", "+": "plus",
}

# Affichage lisible (colonne « Touches » de l'interface)
SYMBOLES_AFFICHAGE = {"cmd": "⌘", "ctrl": "⌃", "alt": "⌥", "shift": "⇧", "fn": "fn"}
NOMS_AFFICHAGE = {
    "enter": "↩", "esc": "⎋", "backspace": "⌫", "delete": "⌦",
    "up": "↑", "down": "↓", "left": "←", "right": "→",
    "space": "espace", "capslock": "verr. maj", "insert": "insert",
    "tab": "tab", "pageup": "page préc.", "pagedown": "page suiv.",
    "home": "début", "end": "fin", "volumeup": "vol +", "volumedown": "vol −",
    "mute": "muet", "playpause": "lecture", "nexttrack": "piste suiv.",
    "prevtrack": "piste préc.", "fn": "fn",
}


def normaliser_touche(brut: str) -> str:
    """Normalise le nom d'une touche (« ⌘ », « Command », « F8 »… -> « cmd », « f8 »)."""
    texte = " ".join(str(brut).strip().lower().split())
    return ALIAS_TOUCHE.get(texte, texte)


def normaliser_combinaison(touches) -> str:
    """["⌘", "⇧", "F8"] -> "cmd+shift+f8".

    Modificateurs en tête (ordre canonique), puis les autres touches
    dans l'ordre où elles apparaissent, sans doublons.
    """
    canoniques = [nom for nom in (normaliser_touche(touche) for touche in touches) if nom]
    modificateurs = [m for m in MODIFIATEURS if m in canoniques]
    vus = set()
    autres = []
    for touche in canoniques:
        if touche not in MODIFIATEURS and touche not in vus:
            vus.add(touche)
            autres.append(touche)
    return "+".join(modificateurs + autres)


def decomposer_combinaison(combo: str):
    """Operation inverse : "cmd+shift+f8" -> ["cmd", "shift", "f8"]."""
    return [nom for nom in (normaliser_touche(partie) for partie in combo.split("+")) if nom]


# Types de conditions d'utilisation
CONDITIONS = ("toutes", "applications", "shortaction", "personnalisee")


@dataclass
class Condition:
    """Quand une combinaison doit-elle fonctionner ?"""

    type: str = "toutes"            # toutes | applications | shortaction | personnalisee
    applications: list = field(default_factory=list)  # noms d'applications (sous-chaînes)
    expression: str = ""            # condition personnalisée (stockée, pas encore évaluée)

    def verifier(self, application: str = "", shortaction_actif: bool = True) -> bool:
        if self.type == "applications":
            if not application or not self.applications:
                return False
            cible = application.lower()
            return any(
                nom.strip().lower() in cible
                for nom in self.applications if nom.strip()
            )
        if self.type == "shortaction":
            return shortaction_actif
        # « toutes » et « personnalisee » (non évaluée en v0.1) : toujours vrai
        return True

    def to_dict(self) -> dict:
        return {"type": self.type, "applications": list(self.applications),
                "expression": self.expression}

    @classmethod
    def from_dict(cls, donnees: dict) -> "Condition":
        donnees = donnees or {}
        return cls(
            type=donnees.get("type", "toutes"),
            applications=list(donnees.get("applications", []) or []),
            expression=donnees.get("expression", "") or "",
        )


@dataclass
class Combinaison:
    """Une combinaison de touches + son action + ses conditions."""

    nom: str
    touches: list = field(default_factory=list)   # liste canonique, ex. ["cmd", "shift", "f8"]
    description: str = ""
    action_type: str = "rien"
    action_params: dict = field(default_factory=dict)
    condition: Condition = field(default_factory=Condition)
    active: bool = True
    id: str = field(default_factory=lambda: uuid.uuid4().hex[:12])
    cree_le: float = field(default_factory=time.time)
    modifie_le: float = field(default_factory=time.time)

    @property
    def combo(self) -> str:
        """Forme canonique, ex. "cmd+shift+f8"."""
        return normaliser_combinaison(self.touches)

    @property
    def touches_affichage(self) -> str:
        """Affichage lisible, ex. "⇧⌘F8" (ordre macOS : ⌃⌥⇧⌘)."""
        parties = self.combo.split("+") if self.combo else []
        ordre_macos = ("ctrl", "alt", "shift", "cmd")
        modificateurs = "".join(
            SYMBOLES_AFFICHAGE[touche]
            for touche in sorted((t for t in parties if t in ordre_macos),
                                 key=ordre_macos.index)
        )
        autres = []
        for touche in parties:
            if touche in SYMBOLES_AFFICHAGE:
                continue
            if touche in NOMS_AFFICHAGE:
                autres.append(NOMS_AFFICHAGE[touche])
            elif len(touche) <= 3 and touche != "plus":
                autres.append(touche.upper())
            else:
                autres.append(touche)
        return modificateurs + "+".join(autres)

    def verifier_conditions(self, application: str = "", shortaction_actif: bool = True) -> bool:
        """La combinaison est-elle active et ses conditions remplies ?"""
        if not self.active:
            return False
        return self.condition.verifier(application, shortaction_actif)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "nom": self.nom,
            "description": self.description,
            "touches": list(self.touches),
            "action_type": self.action_type,
            "action_params": dict(self.action_params),
            "condition": self.condition.to_dict(),
            "active": self.active,
            "cree_le": self.cree_le,
            "modifie_le": self.modifie_le,
        }

    @classmethod
    def from_dict(cls, donnees: dict) -> "Combinaison":
        donnees = donnees or {}
        return cls(
            id=donnees.get("id") or uuid.uuid4().hex[:12],
            nom=donnees.get("nom", "") or "",
            description=donnees.get("description", "") or "",
            touches=[normaliser_touche(touche) for touche in donnees.get("touches", []) or []],
            action_type=donnees.get("action_type", "rien") or "rien",
            action_params=dict(donnees.get("action_params", {}) or {}),
            condition=Condition.from_dict(donnees.get("condition")),
            active=bool(donnees.get("active", True)),
            cree_le=float(donnees.get("cree_le", time.time())),
            modifie_le=float(donnees.get("modifie_le", time.time())),
        )
