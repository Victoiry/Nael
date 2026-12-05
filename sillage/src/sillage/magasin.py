# -*- coding: utf-8 -*-
"""Persistance locale de Sillage : un fichier JSON, écritures atomiques."""

import copy
import json
import os
import shutil
import tempfile
import threading
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

from . import NOM, __version__
from .modeles import (
    Carte,
    Parametres,
    Paquet,
    Revision,
    depuis_iso,
    maintenant_utc,
    nouvel_id,
    vers_iso,
)
from .ordonnanceur import planifier

VERSION_SCHEMA = 1


class ErreurMagasin(Exception):
    """Erreur de stockage présentable à l'utilisateur."""


class Introuvable(ErreurMagasin):
    """L'élément demandé n'existe pas."""


class Validation(ErreurMagasin):
    """Les données fournies sont invalides."""


def dossier_donnees() -> Path:
    personnalise = os.environ.get("SILLAGE_DONNEES", "").strip()
    if personnalise:
        return Path(personnalise).expanduser()
    if os.name == "nt":
        base = Path(os.environ.get("APPDATA", Path.home() / "AppData" / "Roaming"))
        return base / NOM
    if os.uname().sysname == "Darwin":  # type: ignore[attr-defined]
        return Path.home() / "Library" / "Application Support" / NOM
    base = Path(os.environ.get("XDG_DATA_HOME", Path.home() / ".local" / "share"))
    return base / "sillage"


def _vide() -> dict:
    return {
        "version": VERSION_SCHEMA,
        "paquets": [],
        "cartes": [],
        "revisions": [],
        "parametres": Parametres().vers_dict(),
    }


def _date_locale(date: datetime) -> str:
    return date.astimezone().date().isoformat()


class Magasin:
    """Magasin thread-safe ; chaque modification est persistée immédiatement."""

    def __init__(self, chemin: Optional[os.PathLike] = None):
        self.chemin = Path(chemin) if chemin else dossier_donnees() / "sillage.json"
        self._verrou = threading.RLock()
        self._donnees = _vide()
        if self.chemin.exists():
            self._charger()

    # -- chargement / sauvegarde -------------------------------------------

    def _charger(self) -> None:
        try:
            brut = json.loads(self.chemin.read_text(encoding="utf-8"))
            self._donnees = self._normaliser(brut)
        except Exception as erreur:
            sauvegarde = self.chemin.with_suffix(".corrompu.json")
            try:
                shutil.copy2(self.chemin, sauvegarde)
            except OSError:
                pass
            raise ErreurMagasin(
                f"Le fichier de données est illisible ({self.chemin}). "
                f"Une copie de sécurité a été placée dans {sauvegarde}."
            ) from erreur

    def _normaliser(self, brut: dict) -> dict:
        if not isinstance(brut, dict):
            raise Validation("Le fichier de données n'est pas un objet JSON.")
        paquets = [Paquet.depuis_dict(p) for p in brut.get("paquets", [])]
        cartes = [Carte.depuis_dict(c) for c in brut.get("cartes", [])]
        revisions = [Revision.depuis_dict(r) for r in brut.get("revisions", [])]
        return {
            "version": VERSION_SCHEMA,
            "paquets": [p.vers_dict() for p in paquets],
            "cartes": [c.vers_dict() for c in cartes],
            "revisions": [r.vers_dict() for r in revisions],
            "parametres": Parametres.depuis_dict(brut.get("parametres")).vers_dict(),
        }

    def _sauvegarder(self) -> None:
        self.chemin.parent.mkdir(parents=True, exist_ok=True)
        if self.chemin.exists():
            try:
                shutil.copy2(self.chemin, self.chemin.with_suffix(".bak"))
            except OSError:
                pass
        descripteur, temporaire = tempfile.mkstemp(
            prefix=".sillage-", suffix=".tmp", dir=str(self.chemin.parent)
        )
        try:
            with os.fdopen(descripteur, "w", encoding="utf-8") as fichier:
                json.dump(self._donnees, fichier, ensure_ascii=False, indent=2)
                fichier.flush()
                os.fsync(fichier.fileno())
            os.replace(temporaire, self.chemin)
        except Exception:
            try:
                os.unlink(temporaire)
            except OSError:
                pass
            raise

    # -- paquets ------------------------------------------------------------

    def lister_paquets(self, inclure_archives: bool = False) -> List[Paquet]:
        with self._verrou:
            return [
                Paquet.depuis_dict(p) for p in self._donnees["paquets"]
                if inclure_archives or not p.get("archive")
            ]

    def obtenir_paquet(self, paquet_id: str) -> Paquet:
        with self._verrou:
            for paquet in self._donnees["paquets"]:
                if paquet["id"] == paquet_id:
                    return Paquet.depuis_dict(paquet)
        raise Introuvable("Ce paquet n'existe pas.")

    def creer_paquet(
        self,
        nom: str,
        description: str = "",
        couleur: str = "",
        icone: str = "📚",
    ) -> Paquet:
        with self._verrou:
            try:
                paquet = Paquet.depuis_dict({
                    "nom": nom,
                    "description": description,
                    "couleur": couleur or "#e76f51",
                    "icone": icone,
                })
            except ValueError as erreur:
                raise Validation(str(erreur)) from None
            self._donnees["paquets"].append(paquet.vers_dict())
            self._sauvegarder()
            return paquet

    def modifier_paquet(self, paquet_id: str, **champs) -> Paquet:
        with self._verrou:
            for index, brut in enumerate(self._donnees["paquets"]):
                if brut["id"] != paquet_id:
                    continue
                fusion = dict(brut)
                for cle in ("nom", "description", "couleur", "icone", "archive"):
                    if cle in champs:
                        fusion[cle] = champs[cle]
                fusion["modifie_le"] = vers_iso()
                try:
                    paquet = Paquet.depuis_dict(fusion)
                except ValueError as erreur:
                    raise Validation(str(erreur)) from None
                self._donnees["paquets"][index] = paquet.vers_dict()
                self._sauvegarder()
                return paquet
        raise Introuvable("Ce paquet n'existe pas.")

    def supprimer_paquet(self, paquet_id: str) -> None:
        with self._verrou:
            if not any(p["id"] == paquet_id for p in self._donnees["paquets"]):
                raise Introuvable("Ce paquet n'existe pas.")
            self._donnees["paquets"] = [
                p for p in self._donnees["paquets"] if p["id"] != paquet_id
            ]
            self._donnees["cartes"] = [
                c for c in self._donnees["cartes"] if c["paquet_id"] != paquet_id
            ]
            self._donnees["revisions"] = [
                r for r in self._donnees["revisions"] if r["paquet_id"] != paquet_id
            ]
            self._sauvegarder()

    # -- cartes -------------------------------------------------------------

    def lister_cartes(self, paquet_id: Optional[str] = None) -> List[Carte]:
        with self._verrou:
            return [
                Carte.depuis_dict(c) for c in self._donnees["cartes"]
                if paquet_id is None or c["paquet_id"] == paquet_id
            ]

    def obtenir_carte(self, carte_id: str) -> Carte:
        with self._verrou:
            for carte in self._donnees["cartes"]:
                if carte["id"] == carte_id:
                    return Carte.depuis_dict(carte)
        raise Introuvable("Cette carte n'existe pas.")

    def creer_carte(
        self,
        paquet_id: str,
        recto: str,
        verso: str,
        astuce: str = "",
        tags: Optional[Sequence[str]] = None,
    ) -> Carte:
        with self._verrou:
            self.obtenir_paquet(paquet_id)
            try:
                carte = Carte.depuis_dict({
                    "paquet_id": paquet_id,
                    "recto": recto,
                    "verso": verso,
                    "astuce": astuce,
                    "tags": list(tags or []),
                    "echeance": vers_iso(),
                })
            except ValueError as erreur:
                raise Validation(str(erreur)) from None
            self._donnees["cartes"].append(carte.vers_dict())
            self._sauvegarder()
            return carte

    def modifier_carte(self, carte_id: str, **champs) -> Carte:
        with self._verrou:
            for index, brut in enumerate(self._donnees["cartes"]):
                if brut["id"] != carte_id:
                    continue
                fusion = dict(brut)
                for cle in ("recto", "verso", "astuce", "tags"):
                    if cle in champs:
                        fusion[cle] = champs[cle]
                fusion["modifie_le"] = vers_iso()
                try:
                    carte = Carte.depuis_dict(fusion)
                except ValueError as erreur:
                    raise Validation(str(erreur)) from None
                self._donnees["cartes"][index] = carte.vers_dict()
                self._sauvegarder()
                return carte
        raise Introuvable("Cette carte n'existe pas.")

    def supprimer_carte(self, carte_id: str) -> None:
        with self._verrou:
            if not any(c["id"] == carte_id for c in self._donnees["cartes"]):
                raise Introuvable("Cette carte n'existe pas.")
            self._donnees["cartes"] = [
                c for c in self._donnees["cartes"] if c["id"] != carte_id
            ]
            self._donnees["revisions"] = [
                r for r in self._donnees["revisions"] if r["carte_id"] != carte_id
            ]
            self._sauvegarder()

    # -- révisions ----------------------------------------------------------

    def enregistrer_revision(
        self,
        carte_id: str,
        note: int,
        duree_ms: int = 0,
        maintenant=None,
    ) -> Tuple[Carte, Revision]:
        with self._verrou:
            maintenant = maintenant or maintenant_utc()
            for index, brut in enumerate(self._donnees["cartes"]):
                if brut["id"] != carte_id:
                    continue
                carte = Carte.depuis_dict(brut)
                avant = carte.intervalle
                try:
                    nouvelle = planifier(carte, note, maintenant=maintenant)
                except ValueError as erreur:
                    raise Validation(str(erreur)) from None
                revision = Revision(
                    carte_id=carte.id,
                    paquet_id=carte.paquet_id,
                    note=note,
                    date=vers_iso(maintenant),
                    intervalle_avant=avant,
                    intervalle_apres=nouvelle.intervalle,
                    facteur_apres=nouvelle.facteur,
                    duree_ms=max(0, int(duree_ms or 0)),
                )
                self._donnees["cartes"][index] = nouvelle.vers_dict()
                self._donnees["revisions"].append(revision.vers_dict())
                self._sauvegarder()
                return nouvelle, revision
        raise Introuvable("Cette carte n'existe pas.")

    def lister_revisions(self, limite: int = 0) -> List[Revision]:
        with self._verrou:
            revisions = [
                Revision.depuis_dict(r) for r in self._donnees["revisions"]
            ]
        revisions.sort(key=lambda r: r.date, reverse=True)
        return revisions[:limite] if limite > 0 else revisions

    def cartes_a_reviser(
        self,
        paquet_id: Optional[str] = None,
        limite: int = 0,
        maintenant=None,
    ) -> List[Carte]:
        with self._verrou:
            maintenant = maintenant or maintenant_utc()
            parametres = Parametres.depuis_dict(self._donnees["parametres"])
            paquets_actifs = {
                p["id"] for p in self._donnees["paquets"] if not p.get("archive")
            }
            cartes = [
                Carte.depuis_dict(c) for c in self._donnees["cartes"]
                if c["paquet_id"] in paquets_actifs
                and (paquet_id is None or c["paquet_id"] == paquet_id)
            ]
            revisions = [
                Revision.depuis_dict(r) for r in self._donnees["revisions"]
            ]
            aujourdhui = _date_locale(maintenant)
            revisions_du_jour = [
                r for r in revisions if _date_locale(depuis_iso(r.date)) == aujourdhui
            ]
            premieres: Dict[str, str] = {}
            for revision in sorted(revisions, key=lambda r: r.date):
                premieres.setdefault(revision.carte_id, revision.date)
            introduites_aujourdhui = sum(
                1 for date in premieres.values()
                if _date_locale(depuis_iso(date)) == aujourdhui
            )

            dues = sorted(
                (c for c in cartes if c.est_due(maintenant)),
                key=lambda c: c.echeance,
            )
            nouvelles = sorted(
                (c for c in cartes if c.nouvelle),
                key=lambda c: (c.cree_le, c.id),
            )
            quota_nouvelles = max(
                0, parametres.nouvelles_par_jour - introduites_aujourdhui
            )
            quota_revisions = max(
                0, parametres.revisions_par_jour - len(revisions_du_jour)
            )
            selection = dues[:quota_revisions] + nouvelles[:quota_nouvelles]
            if limite > 0:
                selection = selection[:limite]
            return selection

    # -- paramètres et statistiques ----------------------------------------

    def obtenir_parametres(self) -> Parametres:
        with self._verrou:
            return Parametres.depuis_dict(self._donnees.get("parametres"))

    def modifier_parametres(self, **champs) -> Parametres:
        with self._verrou:
            fusion = self._donnees.get("parametres", {})
            fusion = {**fusion, **champs}
            parametres = Parametres.depuis_dict(fusion)
            self._donnees["parametres"] = parametres.vers_dict()
            self._sauvegarder()
            return parametres

    def instantane(self) -> dict:
        with self._verrou:
            return copy.deepcopy(self._donnees)

    def compter_par_paquet(self, maintenant=None) -> Dict[str, dict]:
        with self._verrou:
            maintenant = maintenant or maintenant_utc()
            resultat = {
                p["id"]: {"total": 0, "nouvelles": 0, "dues": 0}
                for p in self._donnees["paquets"]
            }
            for brut in self._donnees["cartes"]:
                carte = Carte.depuis_dict(brut)
                compteurs = resultat.setdefault(
                    carte.paquet_id, {"total": 0, "nouvelles": 0, "dues": 0}
                )
                compteurs["total"] += 1
                if carte.nouvelle:
                    compteurs["nouvelles"] += 1
                elif carte.est_due(maintenant):
                    compteurs["dues"] += 1
            return resultat

    # -- import / export ----------------------------------------------------

    def exporter(self) -> dict:
        instantane = self.instantane()
        instantane.update({
            "application": NOM,
            "version_application": __version__,
            "exporte_le": vers_iso(),
        })
        return instantane

    def importer(self, donnees: dict, mode: str = "remplacer") -> dict:
        if mode not in ("remplacer", "fusionner"):
            raise Validation("Mode d'import inconnu (remplacer ou fusionner).")
        if not isinstance(donnees, dict):
            raise Validation("Le fichier importé n'est pas un objet JSON.")
        try:
            entrant = self._normaliser({
                "paquets": donnees.get("paquets", []),
                "cartes": donnees.get("cartes", []),
                "revisions": donnees.get("revisions", []),
                "parametres": donnees.get("parametres", {}),
            })
        except ValueError as erreur:
            raise Validation(str(erreur)) from None
        with self._verrou:
            if mode == "remplacer":
                self._donnees = entrant
            else:
                self._fusionner(entrant)
            self._sauvegarder()
            return {
                "paquets": len(self._donnees["paquets"]),
                "cartes": len(self._donnees["cartes"]),
                "revisions": len(self._donnees["revisions"]),
            }

    def _fusionner(self, entrant: dict) -> None:
        existants_paquets = {p["id"]: p for p in self._donnees["paquets"]}
        existants_cartes = {c["id"]: c for c in self._donnees["cartes"]}
        existants_revisions = {r["id"]: r for r in self._donnees["revisions"]}
        paquets_ids: Dict[str, str] = {}
        cartes_ids: Dict[str, str] = {}

        for paquet in entrant["paquets"]:
            ancien = paquet["id"]
            if ancien in existants_paquets:
                paquet["id"] = nouvel_id("p")
            paquets_ids[ancien] = paquet["id"]
            existants_paquets[paquet["id"]] = paquet

        for carte in entrant["cartes"]:
            ancien = carte["id"]
            if carte["paquet_id"] in paquets_ids:
                carte["paquet_id"] = paquets_ids[carte["paquet_id"]]
            if carte["paquet_id"] not in existants_paquets:
                continue
            if ancien in existants_cartes:
                carte["id"] = nouvel_id("c")
            cartes_ids[ancien] = carte["id"]
            existants_cartes[carte["id"]] = carte

        for revision in entrant["revisions"]:
            if revision["carte_id"] not in cartes_ids:
                continue
            revision["carte_id"] = cartes_ids[revision["carte_id"]]
            if revision["paquet_id"] in paquets_ids:
                revision["paquet_id"] = paquets_ids[revision["paquet_id"]]
            if revision["id"] in existants_revisions:
                revision["id"] = nouvel_id("r")
            existants_revisions[revision["id"]] = revision

        self._donnees["paquets"] = list(existants_paquets.values())
        self._donnees["cartes"] = list(existants_cartes.values())
        self._donnees["revisions"] = list(existants_revisions.values())

    def reinitialiser(self) -> None:
        with self._verrou:
            self._donnees = _vide()
            self._sauvegarder()