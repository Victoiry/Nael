# -*- coding: utf-8 -*-
"""Modèles de données de Sillage et conversion JSON."""

import re
import uuid
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Dict, List, Optional

COULEURS = ("#e76f51", "#2a9d8f", "#4f772d", "#577590", "#9b5de5", "#d4a373")


def maintenant_utc() -> datetime:
    return datetime.now(timezone.utc)


def vers_iso(date: Optional[datetime] = None) -> str:
    date = date or maintenant_utc()
    if date.tzinfo is None:
        date = date.replace(tzinfo=timezone.utc)
    return date.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")


def depuis_iso(texte: str) -> datetime:
    if not texte:
        return maintenant_utc()
    try:
        date = datetime.fromisoformat(str(texte).replace("Z", "+00:00"))
    except ValueError:
        return maintenant_utc()
    if date.tzinfo is None:
        date = date.replace(tzinfo=timezone.utc)
    return date.astimezone(timezone.utc)


def nouvel_id(prefixe: str) -> str:
    return f"{prefixe}_{uuid.uuid4().hex[:12]}"


def _texte(valeur: object, nom: str, maximum: int = 5000, obligatoire: bool = False) -> str:
    texte = str(valeur or "").strip()
    if obligatoire and not texte:
        raise ValueError(f"Le champ « {nom} » est obligatoire.")
    if len(texte) > maximum:
        raise ValueError(f"Le champ « {nom} » dépasse {maximum} caractères.")
    return texte


def _couleur(valeur: object) -> str:
    texte = str(valeur or COULEURS[0])
    return texte if re.match(r"^#[0-9a-fA-F]{6}$", texte) else COULEURS[0]


@dataclass
class Paquet:
    nom: str
    description: str = ""
    couleur: str = COULEURS[0]
    icone: str = "📚"
    id: str = field(default_factory=lambda: nouvel_id("p"))
    cree_le: str = field(default_factory=vers_iso)
    modifie_le: str = field(default_factory=vers_iso)
    archive: bool = False

    def vers_dict(self) -> dict:
        return {
            "id": self.id,
            "nom": self.nom,
            "description": self.description,
            "couleur": self.couleur,
            "icone": self.icone,
            "cree_le": self.cree_le,
            "modifie_le": self.modifie_le,
            "archive": self.archive,
        }

    @classmethod
    def depuis_dict(cls, donnees: dict) -> "Paquet":
        return cls(
            id=_texte(donnees.get("id"), "id", 40) or nouvel_id("p"),
            nom=_texte(donnees.get("nom"), "nom", 80, obligatoire=True),
            description=_texte(donnees.get("description"), "description", 400),
            couleur=_couleur(donnees.get("couleur")),
            icone=_texte(donnees.get("icone"), "icone", 8) or "📚",
            cree_le=_texte(donnees.get("cree_le"), "cree_le", 40) or vers_iso(),
            modifie_le=_texte(donnees.get("modifie_le"), "modifie_le", 40) or vers_iso(),
            archive=bool(donnees.get("archive", False)),
        )


@dataclass
class Carte:
    paquet_id: str
    recto: str
    verso: str
    astuce: str = ""
    tags: List[str] = field(default_factory=list)
    id: str = field(default_factory=lambda: nouvel_id("c"))
    cree_le: str = field(default_factory=vers_iso)
    modifie_le: str = field(default_factory=vers_iso)
    repetitions: int = 0
    intervalle: float = 0.0
    facteur: float = 2.5
    echeance: str = field(default_factory=vers_iso)
    lapses: int = 0
    total_revisions: int = 0

    @property
    def nouvelle(self) -> bool:
        return self.total_revisions == 0

    def est_due(self, maintenant: Optional[datetime] = None) -> bool:
        maintenant = maintenant or maintenant_utc()
        return not self.nouvelle and depuis_iso(self.echeance) <= maintenant

    def vers_dict(self) -> dict:
        return {
            "id": self.id,
            "paquet_id": self.paquet_id,
            "recto": self.recto,
            "verso": self.verso,
            "astuce": self.astuce,
            "tags": list(self.tags),
            "cree_le": self.cree_le,
            "modifie_le": self.modifie_le,
            "repetitions": self.repetitions,
            "intervalle": self.intervalle,
            "facteur": round(self.facteur, 3),
            "echeance": self.echeance,
            "lapses": self.lapses,
            "total_revisions": self.total_revisions,
        }

    @classmethod
    def depuis_dict(cls, donnees: dict) -> "Carte":
        tags = donnees.get("tags") or []
        if isinstance(tags, str):
            tags = [t.strip() for t in tags.split(",") if t.strip()]
        if not isinstance(tags, list):
            tags = []
        return cls(
            id=_texte(donnees.get("id"), "id", 40) or nouvel_id("c"),
            paquet_id=_texte(donnees.get("paquet_id"), "paquet_id", 40, obligatoire=True),
            recto=_texte(donnees.get("recto"), "recto", 3000, obligatoire=True),
            verso=_texte(donnees.get("verso"), "verso", 5000, obligatoire=True),
            astuce=_texte(donnees.get("astuce"), "astuce", 1000),
            tags=[_texte(t, "tag", 30) for t in tags[:12] if _texte(t, "tag", 30)],
            cree_le=_texte(donnees.get("cree_le"), "cree_le", 40) or vers_iso(),
            modifie_le=_texte(donnees.get("modifie_le"), "modifie_le", 40) or vers_iso(),
            repetitions=max(0, int(donnees.get("repetitions", 0) or 0)),
            intervalle=max(0.0, float(donnees.get("intervalle", 0.0) or 0.0)),
            facteur=min(3.0, max(1.3, float(donnees.get("facteur", 2.5) or 2.5))),
            echeance=_texte(donnees.get("echeance"), "echeance", 40) or vers_iso(),
            lapses=max(0, int(donnees.get("lapses", 0) or 0)),
            total_revisions=max(0, int(donnees.get("total_revisions", 0) or 0)),
        )


@dataclass
class Revision:
    carte_id: str
    paquet_id: str
    note: int
    intervalle_avant: float
    intervalle_apres: float
    facteur_apres: float
    duree_ms: int = 0
    id: str = field(default_factory=lambda: nouvel_id("r"))
    date: str = field(default_factory=vers_iso)

    def vers_dict(self) -> dict:
        return {
            "id": self.id,
            "carte_id": self.carte_id,
            "paquet_id": self.paquet_id,
            "note": self.note,
            "date": self.date,
            "intervalle_avant": self.intervalle_avant,
            "intervalle_apres": self.intervalle_apres,
            "facteur_apres": self.facteur_apres,
            "duree_ms": self.duree_ms,
        }

    @classmethod
    def depuis_dict(cls, donnees: dict) -> "Revision":
        note = int(donnees.get("note", 0) or 0)
        if note not in (0, 1, 2, 3):
            raise ValueError("La note de révision doit être 0, 1, 2 ou 3.")
        return cls(
            id=_texte(donnees.get("id"), "id", 40) or nouvel_id("r"),
            carte_id=_texte(donnees.get("carte_id"), "carte_id", 40, obligatoire=True),
            paquet_id=_texte(donnees.get("paquet_id"), "paquet_id", 40, obligatoire=True),
            note=note,
            date=_texte(donnees.get("date"), "date", 40) or vers_iso(),
            intervalle_avant=max(0.0, float(donnees.get("intervalle_avant", 0) or 0)),
            intervalle_apres=max(0.0, float(donnees.get("intervalle_apres", 0) or 0)),
            facteur_apres=min(3.0, max(1.3, float(donnees.get("facteur_apres", 2.5) or 2.5))),
            duree_ms=max(0, int(donnees.get("duree_ms", 0) or 0)),
        )


@dataclass
class Parametres:
    nouvelles_par_jour: int = 20
    revisions_par_jour: int = 200
    objectif_quotidien: int = 30
    theme: str = "auto"
    animations: bool = True
    afficher_astuces: bool = True

    def vers_dict(self) -> dict:
        return {
            "nouvelles_par_jour": self.nouvelles_par_jour,
            "revisions_par_jour": self.revisions_par_jour,
            "objectif_quotidien": self.objectif_quotidien,
            "theme": self.theme,
            "animations": self.animations,
            "afficher_astuces": self.afficher_astuces,
        }

    @classmethod
    def depuis_dict(cls, donnees: Optional[dict]) -> "Parametres":
        donnees = donnees or {}
        theme = str(donnees.get("theme", "auto"))
        if theme not in ("auto", "clair", "sombre"):
            theme = "auto"
        return cls(
            nouvelles_par_jour=min(500, max(0, int(donnees.get("nouvelles_par_jour", 20) or 0))),
            revisions_par_jour=min(2000, max(1, int(donnees.get("revisions_par_jour", 200) or 200))),
            objectif_quotidien=min(1000, max(1, int(donnees.get("objectif_quotidien", 30) or 30))),
            theme=theme,
            animations=bool(donnees.get("animations", True)),
            afficher_astuces=bool(donnees.get("afficher_astuces", True)),
        )


def paquet_en_dict(paquet: Paquet) -> Dict[str, object]:
    return paquet.vers_dict()