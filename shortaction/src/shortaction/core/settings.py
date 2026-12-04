"""
⚙️ ShortAction — Réglages de l'application.

Tout est centralisé dans un objet `Parametres` sérialisé en JSON
(parametres.json dans le dossier de données). L'interface y accède
et sauvegarde immédiatement après chaque changement.
"""

import json
from dataclasses import asdict, dataclass, field, fields
from pathlib import Path

from .store import dossier_donnees


@dataclass
class Parametres:
    # -- Général --
    langue: str = "fr"                 # fr, en, it, es, zh, de
    notifications: bool = True
    lancement_auto: bool = False       # (info : à activer via macOS/Windows)
    profil: str = "default"

    # -- Apparence --
    theme: str = "clair"               # "clair" | "sombre"
    couleur_accent: str = "#4f8cff"
    couleurs_personnalisees: bool = False
    taille_interface: int = 100        # pourcentage (80 à 150)
    densite: str = "confortable"       # "compacte" | "confortable"
    animations: bool = True

    # -- Clavier --
    backend: str = "auto"              # auto | macos | windows | simulation
    avertir_entree_securisee: bool = True

    # -- Combinaisons (affichage de la liste) --
    colonnes_visibles: list = field(default_factory=lambda: [
        "nom", "description", "touches", "utilisations",
    ])
    tri: str = "modifie_le"            # nom | touches | utilisations | modifie_le
    ordre_desc: bool = True
    filtre: str = "toutes"             # toutes | actives | inactives | action | sans_action

    # -- Tutoriel --
    tutoriel_vu: bool = False
    support_windows_propose: bool = False  # question posée au premier lancement

    # -- Sérialisation --

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, donnees: dict) -> "Parametres":
        """Construit des réglages depuis un dictionnaire, en ignorant les
        clés inconnues (rétro-compatibilité entre versions)."""
        if not isinstance(donnees, dict):
            return cls()
        noms_valides = {champ.name for champ in fields(cls)}
        return cls(**{cle: valeur for cle, valeur in donnees.items()
                      if cle in noms_valides})


def chemin_parametres() -> Path:
    return dossier_donnees() / "parametres.json"


def charger_parametres() -> Parametres:
    try:
        donnees = json.loads(chemin_parametres().read_text(encoding="utf-8"))
        return Parametres.from_dict(donnees)
    except (OSError, json.JSONDecodeError, TypeError, ValueError):
        return Parametres()


def sauvegarder_parametres(parametres: Parametres):
    chemin = chemin_parametres()
    chemin.parent.mkdir(parents=True, exist_ok=True)
    chemin.write_text(json.dumps(parametres.to_dict(), ensure_ascii=False, indent=2),
                      encoding="utf-8")


# Le singleton utilisé par l'application
parametres = charger_parametres()
