"""Identité visible commune : Atelier.

Le nom du dépôt et les identifiants techniques restent inchangés. Seul le nom
présenté dans les fenêtres, les guides et les releases utilise cette constante.
"""

from __future__ import annotations

NOM = "Atelier"
NOM_LONG = "Atelier — applications pratiques"
SLOGAN = "Des outils simples, utiles et réunis au même endroit."


def titre(application: str, version: str = "1.0") -> str:
    """Titre de fenêtre : nom de l’application d’abord, famille ensuite."""
    return f"{application} {version} — {NOM}"


def etiquette_version(version: str = "1.0") -> str:
    return f"{NOM.upper()}  ·  {version}"
