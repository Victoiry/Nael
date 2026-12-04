"""
💾 ShortAction — Persistance : combinaisons et profils (fichiers JSON).

Emplacement des données :
- macOS   : ~/Library/Application Support/ShortAction/
- Windows : %APPDATA%\\ShortAction\\
- Linux   : ~/.config/ShortAction/

Chaque profil est un fichier distinct (combinaisons.json pour le profil
« default », combinaisons-<profil>.json pour les autres).
"""

import json
import os
import shutil
import sys
import time
from pathlib import Path

from .models import Combinaison


def dossier_donnees() -> Path:
    """Renvoie le dossier de données de ShortAction pour la plateforme actuelle."""
    if sys.platform == "darwin":
        base = Path.home() / "Library" / "Application Support" / "ShortAction"
    elif os.name == "nt":
        base = Path(os.environ.get("APPDATA", str(Path.home()))) / "ShortAction"
    else:
        base = Path(os.environ.get("XDG_CONFIG_HOME", str(Path.home() / ".config"))) / "ShortAction"
    return base


class Magasin:
    """Gère les combinaisons d'un profil dans un fichier JSON."""

    def __init__(self, dossier: Path = None, profil: str = "default"):
        self.dossier = Path(dossier) if dossier else dossier_donnees()
        self.profil = profil or "default"
        self.fichier = self.dossier / self._nom_du_fichier(self.profil)

    @staticmethod
    def _nom_du_fichier(profil: str) -> str:
        if profil in ("", "default", "défaut"):
            return "combinaisons.json"
        return f"combinaisons-{profil}.json"

    # -- lecture/écriture bas niveau --

    def _lire(self) -> list:
        if not self.fichier.exists():
            return []
        try:
            donnees = json.loads(self.fichier.read_text(encoding="utf-8"))
            return donnees if isinstance(donnees, list) else []
        except (json.JSONDecodeError, OSError):
            return []

    def _ecrire(self, donnees: list):
        self.dossier.mkdir(parents=True, exist_ok=True)
        temporaire = self.fichier.with_suffix(".tmp")
        temporaire.write_text(json.dumps(donnees, ensure_ascii=False, indent=2),
                              encoding="utf-8")
        temporaire.replace(self.fichier)  # écriture atomique

    # -- API publique --

    def liste(self):
        """Toutes les combinaisons du profil."""
        return [Combinaison.from_dict(donnees) for donnees in self._lire()]

    def obtenir(self, identifiant: str):
        return next((c for c in self.liste() if c.id == identifiant), None)

    def ajouter(self, combinaison: Combinaison) -> Combinaison:
        donnees = self._lire()
        if any(d.get("id") == combinaison.id for d in donnees):
            combinaison.id = __import__("uuid").uuid4().hex[:12]
        donnees.append(combinaison.to_dict())
        self._ecrire(donnees)
        return combinaison

    def modifier(self, combinaison: Combinaison) -> Combinaison:
        donnees = self._lire()
        combinaison.modifie_le = time.time()
        for index, donnee in enumerate(donnees):
            if donnee.get("id") == combinaison.id:
                donnees[index] = combinaison.to_dict()
                break
        else:
            donnees.append(combinaison.to_dict())
        self._ecrire(donnees)
        return combinaison

    def supprimer(self, identifiant: str) -> bool:
        donnees = self._lire()
        restantes = [d for d in donnees if d.get("id") != identifiant]
        if len(restantes) == len(donnees):
            return False
        self._ecrire(restantes)
        return True

    def conflits(self) -> set:
        """Identifiants des combinaisons qui partagent la même touche principale."""
        vus = {}
        en_conflit = set()
        for combinaison in self.liste():
            combo = combinaison.combo
            if combo in vus:
                en_conflit.add(vus[combo])
                en_conflit.add(combinaison.id)
            else:
                vus[combo] = combinaison.id
        return en_conflit

    # -- profils --

    def profils_disponibles(self) -> list:
        if not self.dossier.exists():
            return ["default"]
        profils = []
        for fichier in self.dossier.glob("combinaisons*.json"):
            nom = fichier.stem
            if nom == "combinaisons":
                profils.append("default")
            else:
                profils.append(nom[len("combinaisons-"):])
        return sorted(set(profils)) or ["default"]

    # -- export / import --

    def exporter(self, chemin) -> Path:
        chemin = Path(chemin)
        chemin.parent.mkdir(parents=True, exist_ok=True)
        if self.fichier.exists():
            shutil.copyfile(self.fichier, chemin)
        else:
            chemin.write_text("[]", encoding="utf-8")
        return chemin

    def importer(self, chemin, fusion: bool = True) -> int:
        """Importe des combinaisons depuis un fichier JSON. Renvoie le nombre ajouté."""
        donnees = json.loads(Path(chemin).read_text(encoding="utf-8"))
        if isinstance(donnees, dict):
            donnees = donnees.get("combinaisons", [])
        if not isinstance(donnees, list):
            raise ValueError("Format de fichier non reconnu (liste attendue).")
        existantes = self._lire()
        identifiants = {d.get("id") for d in existantes if isinstance(d, dict)}
        ajoutes = 0
        for donnee in donnees:
            if not isinstance(donnee, dict):
                continue
            if fusion and donnee.get("id") in identifiants:
                continue
            existantes.append(donnee)
            ajoutes += 1
        self._ecrire(existantes)
        return ajoutes
