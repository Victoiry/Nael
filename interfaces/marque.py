"""Identité visible commune : Atelier.

Le nom du dépôt et les identifiants techniques restent inchangés. Seul le nom
présenté dans les fenêtres, les guides et les releases utilise cette constante.
"""

from __future__ import annotations

NOM = "Atelier"
NOM_LONG = "Atelier — applications pratiques"
SLOGAN = "Des outils simples, utiles et réunis au même endroit."

# Noms présentés dans les fenêtres et les guides. Les identifiants, les noms
# de fichiers et les paquets restent volontairement sans accents ni espaces.
NOMS_AFFICHES = {
    "calculette": "Calculette",
    "chrono": "Chrono",
    "compare": "Compare",
    "convertisseur": "Convertisseur",
    "dates": "Dates",
    "depenses": "Dépenses",
    "depotscore": "DepotScore",
    "des": "Dés",
    "doublons": "Doublons",
    "encodeur": "Encodeur",
    "garcon-runner": "Petit Garçon Runner",
    "hachage": "Hachage",
    "minitodo": "Mini To-Do",
    "morse": "Morse",
    "mots": "Mots",
    "mots-de-passe": "Mots de passe",
    "poids-dossiers": "Poids-dossiers",
    "pomodoro": "Pomodoro",
    "renomme": "Renomme",
    "sauvegarde": "Sauvegarde",
    "shortaction": "ShortAction",
    "sillage": "Sillage",
    "tri-fichiers": "Tri-fichiers",
}


def nom_affiche(projet: str, defaut: str | None = None) -> str:
    """Nom lisible de l'application, sans changer son identifiant technique."""
    return NOMS_AFFICHES.get(projet, defaut if defaut is not None else projet)


def titre(application: str, version: str = "1.0") -> str:
    """Titre de fenêtre : nom de l’application d’abord, famille ensuite."""
    return f"{application} {version} — {NOM}"


def etiquette_version(version: str = "1.0") -> str:
    return f"{NOM.upper()}  ·  {version}"
