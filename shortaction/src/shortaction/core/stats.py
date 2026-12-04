"""
📈 ShortAction — Statistiques d'utilisation des combinaisons.

Compteurs par jour et par combinaison, liste des derniers utilisés,
historique global — le tout dans statistiques.json.
"""

import json
from datetime import date, timedelta
from pathlib import Path

from .store import dossier_donnees


class Statistiques:
    """Suivi des utilisations (persisté en JSON)."""

    def __init__(self, dossier: Path = None):
        self.dossier = Path(dossier) if dossier else dossier_donnees()
        self.fichier = self.dossier / "statistiques.json"
        self._donnees = self._lire()

    # -- bas niveau --

    def _lire(self) -> dict:
        try:
            donnees = json.loads(self.fichier.read_text(encoding="utf-8"))
            if isinstance(donnees, dict):
                donnees.setdefault("jours", {})
                donnees.setdefault("recent", [])
                return donnees
        except (OSError, json.JSONDecodeError):
            pass
        return {"jours": {}, "recent": []}

    def _ecrire(self):
        self.dossier.mkdir(parents=True, exist_ok=True)
        self.fichier.write_text(json.dumps(self._donnees, ensure_ascii=False),
                                encoding="utf-8")

    @staticmethod
    def _jour(courant: date = None) -> str:
        return (courant or date.today()).isoformat()

    # -- API publique --

    def enregistrer(self, identifiant: str):
        """Note une utilisation de la combinaison `identifiant` (maintenant)."""
        jour = self._donnees["jours"].setdefault(self._jour(), {})
        jour[identifiant] = jour.get(identifiant, 0) + 1
        recent = [i for i in self._donnees.get("recent", []) if i != identifiant]
        recent.insert(0, identifiant)
        self._donnees["recent"] = recent[:20]
        self._ecrire()

    def utilisations_aujourdhui(self, identifiant: str) -> int:
        return self._donnees["jours"].get(self._jour(), {}).get(identifiant, 0)

    def total_aujourdhui(self) -> int:
        return sum(self._donnees["jours"].get(self._jour(), {}).values())

    def total_historique(self, identifiant: str) -> int:
        return sum(jour.get(identifiant, 0) for jour in self._donnees["jours"].values())

    def derniers_utilises(self, limite: int = 5) -> list:
        """Identifiants des combinaisons les plus récemment utilisées."""
        return list(self._donnees.get("recent", []))[:limite]

    def par_jour(self, nb_jours: int = 7) -> list:
        """Totaux des `nb_jours` derniers jours : [(date, total), ...]."""
        resultats = []
        aujourdhui = date.today()
        for delta in range(nb_jours - 1, -1, -1):
            jour = self._jour(aujourdhui - timedelta(days=delta))
            resultats.append((jour, sum(self._donnees["jours"].get(jour, {}).values())))
        return resultats
