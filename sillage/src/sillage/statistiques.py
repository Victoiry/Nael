# -*- coding: utf-8 -*-
"""Statistiques de progression et indicateurs du tableau de bord."""

from collections import defaultdict
from datetime import datetime, timedelta
from typing import Dict, Optional

from .magasin import Magasin
from .modeles import Carte, Parametres, Revision, depuis_iso, maintenant_utc

JOURS_FR = ("lun.", "mar.", "mer.", "jeu.", "ven.", "sam.", "dim.")
MOIS_FR = (
    "janvier", "février", "mars", "avril", "mai", "juin",
    "juillet", "août", "septembre", "octobre", "novembre", "décembre",
)


def date_fr(date) -> str:
    return f"{date.day} {MOIS_FR[date.month - 1]} {date.year}"


def calculer_statistiques(magasin: Magasin, maintenant: Optional[datetime] = None) -> dict:
    maintenant = maintenant or maintenant_utc()
    instantane = magasin.instantane()
    parametres = Parametres.depuis_dict(instantane.get("parametres"))
    paquets = [p for p in instantane["paquets"] if not p.get("archive")]
    paquets_actifs = {p["id"] for p in paquets}
    cartes = [
        Carte.depuis_dict(c) for c in instantane["cartes"]
        if c["paquet_id"] in paquets_actifs
    ]
    revisions = [
        Revision.depuis_dict(r) for r in instantane["revisions"]
        if r["paquet_id"] in paquets_actifs
    ]

    local = maintenant.astimezone()
    aujourdhui = local.date()
    debut_jour = local.replace(hour=0, minute=0, second=0, microsecond=0)
    debut_utc = debut_jour.astimezone(maintenant.tzinfo)
    limite_30 = maintenant - timedelta(days=30)

    def jour_local(iso: str):
        return depuis_iso(iso).astimezone(local.tzinfo).date()

    revisions_du_jour = [r for r in revisions if jour_local(r.date) == aujourdhui]
    revisions_30 = [r for r in revisions if depuis_iso(r.date) >= limite_30]
    reussies_30 = sum(1 for r in revisions_30 if r.note >= 2)
    retention = round(100 * reussies_30 / len(revisions_30)) if revisions_30 else 0

    dues = [c for c in cartes if c.est_due(maintenant)]
    en_retard = [c for c in dues if depuis_iso(c.echeance) < debut_utc]
    nouvelles = [c for c in cartes if c.nouvelle]

    jours_avec_revision = {jour_local(r.date) for r in revisions}
    jour = aujourdhui
    if jour not in jours_avec_revision:
        jour = jour - timedelta(days=1)
    serie = 0
    while jour in jours_avec_revision:
        serie += 1
        jour -= timedelta(days=1)

    par_jour: Dict[object, list] = defaultdict(list)
    for revision in revisions:
        par_jour[jour_local(revision.date)].append(revision)
    activite = []
    for decalage in range(6, -1, -1):
        jour = aujourdhui - timedelta(days=decalage)
        du_jour = par_jour.get(jour, [])
        activite.append({
            "date": jour.isoformat(),
            "libelle": JOURS_FR[jour.weekday()],
            "compte": len(du_jour),
            "reussies": sum(1 for r in du_jour if r.note >= 2),
        })

    echeances = []
    for decalage in range(7):
        jour = aujourdhui + timedelta(days=decalage)
        if decalage == 0:
            compte = sum(
                1 for c in cartes
                if not c.nouvelle and jour_local(c.echeance) <= jour
            )
        else:
            compte = sum(
                1 for c in cartes
                if not c.nouvelle and jour_local(c.echeance) == jour
            )
        echeances.append({
            "date": jour.isoformat(),
            "libelle": JOURS_FR[jour.weekday()],
            "compte": compte,
        })

    par_paquet = []
    for paquet in paquets:
        cartes_paquet = [c for c in cartes if c.paquet_id == paquet["id"]]
        revisions_paquet = [
            r for r in revisions_30 if r.paquet_id == paquet["id"]
        ]
        reussies = sum(1 for r in revisions_paquet if r.note >= 2)
        par_paquet.append({
            "id": paquet["id"],
            "nom": paquet["nom"],
            "couleur": paquet.get("couleur", "#e76f51"),
            "icone": paquet.get("icone", "📚"),
            "total": len(cartes_paquet),
            "nouvelles": sum(1 for c in cartes_paquet if c.nouvelle),
            "dues": sum(1 for c in cartes_paquet if c.est_due(maintenant)),
            "apprises": sum(1 for c in cartes_paquet if not c.nouvelle),
            "matures": sum(1 for c in cartes_paquet if c.intervalle >= 21),
            "retention": round(100 * reussies / len(revisions_paquet)) if revisions_paquet else 0,
        })

    revues = len(revisions_du_jour)
    return {
        "date": aujourdhui.isoformat(),
        "date_fr": date_fr(aujourdhui),
        "total_cartes": len(cartes),
        "nouvelles": len(nouvelles),
        "dues": len(dues),
        "en_retard": len(en_retard),
        "apprises": sum(1 for c in cartes if not c.nouvelle),
        "matures": sum(1 for c in cartes if c.intervalle >= 21),
        "revues_aujourdhui": revues,
        "reussies_aujourdhui": sum(1 for r in revisions_du_jour if r.note >= 2),
        "retention_30": retention,
        "serie": serie,
        "objectif": parametres.objectif_quotidien,
        "progression": min(1.0, revues / parametres.objectif_quotidien),
        "temps_aujourdhui_ms": sum(r.duree_ms for r in revisions_du_jour),
        "activite_7_jours": activite,
        "echeances_7_jours": echeances,
        "paquets": par_paquet,
        "paquets_total": len(paquets),
    }