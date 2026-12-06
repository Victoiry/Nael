"""
🌍 ShortAction — Internationalisation légère (fichiers JSON).

Pour ajouter une langue :
1. créer `translations/xx.json` (mêmes clés que `en.json`) ;
2. l'ajouter au dictionnaire `LANGUES` ci-dessous.

Une clé manquante retombe automatiquement sur l'anglais, puis sur la
clé elle-même — l'application reste fonctionnelle quelle que soit la langue.
"""

import json
import sys
from pathlib import Path

LANGUES = {
    "fr": "Français",
    "en": "English",
    "it": "Italiano",
    "es": "Español",
    "zh": "中文",
    "de": "Deutsch",
}

def _trouver_dossier_translations() -> Path:
    """Trouve les JSON aussi bien en source qu'avec PyInstaller."""
    candidats = []
    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
        candidats.append(Path(sys._MEIPASS) / "translations")
        candidats.append(Path(sys._MEIPASS) / "shortaction" / "translations")
    # src/shortaction/core/i18n.py -> parents[3] = racine du projet ShortAction
    candidats.append(Path(__file__).resolve().parents[3] / "translations")
    candidats.append(Path(__file__).resolve().parents[2] / "translations")
    for candidat in candidats:
        if candidat.is_dir():
            return candidat
    return candidats[0]


DOSSIER_TRANSLATIONS = _trouver_dossier_translations()


class Traducteur:
    """Charge les traductions JSON et traduit les clés."""

    def __init__(self, langue: str = "fr", dossier=None):
        self.dossier = Path(dossier) if dossier else DOSSIER_TRANSLATIONS
        self.langue = langue if langue in LANGUES else "fr"
        self._anglais = {}
        self._table = {}
        self._recharger()

    def _charger_fichier(self, langue: str) -> dict:
        chemin = self.dossier / f"{langue}.json"
        if not chemin.exists():
            return {}
        try:
            donnees = json.loads(chemin.read_text(encoding="utf-8"))
            return donnees if isinstance(donnees, dict) else {}
        except (json.JSONDecodeError, OSError):
            return {}

    def _recharger(self):
        self._anglais = self._charger_fichier("en")
        self._table = self._charger_fichier(self.langue)

    def changer_langue(self, langue: str):
        if langue in LANGUES and langue != self.langue:
            self.langue = langue
            self._recharger()

    def __call__(self, cle: str, **mots_cles) -> str:
        texte = self._table.get(cle)
        if texte is None:
            texte = self._anglais.get(cle)
        if texte is None:
            return cle
        if mots_cles:
            try:
                return texte.format(**mots_cles)
            except (KeyError, IndexError, ValueError):
                return texte
        return texte


# Traducteur global utilisé par l'interface
traducteur = Traducteur()


def t(cle: str, **mots_cles) -> str:
    """Raccourci : t("dashboard.titre") -> texte traduit."""
    return traducteur(cle, **mots_cles)


def langues_disponibles() -> dict:
    return dict(LANGUES)
