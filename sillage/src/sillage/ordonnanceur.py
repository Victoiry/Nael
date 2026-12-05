# -*- coding: utf-8 -*-
"""Moteur de répétition espacée de Sillage (variante SM-2).

Notes utilisateur : 0 = À revoir, 1 = Difficile, 2 = Bien, 3 = Facile.
L'algorithme est pur : il ne lit ni n'écrit aucune donnée.
"""

from dataclasses import replace
from datetime import timedelta
from typing import Dict, Optional

from .modeles import Carte, depuis_iso, maintenant_utc, vers_iso

NOTES = {
    0: {"libelle": "À revoir", "qualite": 1},
    1: {"libelle": "Difficile", "qualite": 3},
    2: {"libelle": "Bien", "qualite": 4},
    3: {"libelle": "Facile", "qualite": 5},
}

INTERVALLE_MAX_JOURS = 3650.0  # 10 ans : évite les dépassements de date


def _jours_en_texte(jours: float) -> str:
    if jours < 1:
        minutes = max(1, round(jours * 24 * 60))
        if minutes < 60:
            return f"{minutes} min"
        return f"{round(minutes / 60)} h"
    if jours < 2:
        return "1 jour"
    if jours < 30:
        return f"{round(jours)} jours"
    if jours < 365:
        return f"{max(1, round(jours / 30))} mois"
    annees = jours / 365
    if annees < 2:
        return f"{annees:.1f} an".replace(".0 an", " an")
    return f"{round(annees)} ans"


def _nouvel_intervalle(carte: Carte, note: int) -> float:
    if note == 0:
        return 0.0
    if note == 1:
        if carte.repetitions == 0:
            return 1.0
        return min(INTERVALLE_MAX_JOURS, max(1.0, round(carte.intervalle * 1.2)))
    if carte.repetitions == 0:
        return 2.0 if note == 3 else 1.0
    if carte.repetitions == 1:
        return 8.0 if note == 3 else 6.0
    multiplicateur = 1.25 if note == 3 else 1.0
    return min(
        INTERVALLE_MAX_JOURS,
        max(1.0, round(carte.intervalle * carte.facteur * multiplicateur)),
    )


def _nouveau_facteur(facteur: float, note: int) -> float:
    qualite = NOTES[note]["qualite"]
    nouveau = facteur + (0.1 - (5 - qualite) * (0.08 + (5 - qualite) * 0.02))
    return min(3.0, max(1.3, nouveau))


def planifier(carte: Carte, note: int, maintenant=None) -> Carte:
    """Renvoie une copie de la carte avec son nouvel état de mémorisation."""
    if note not in NOTES:
        raise ValueError("Note invalide : utilisez 0 (à revoir), 1, 2 ou 3 (facile).")
    maintenant = maintenant or maintenant_utc()
    intervalle_avant = carte.intervalle
    facteur = _nouveau_facteur(carte.facteur, note)
    intervalle = _nouvel_intervalle(carte, note)

    if note == 0:
        repetitions = 0
        echeance = maintenant + timedelta(minutes=10)
    else:
        repetitions = carte.repetitions + 1
        echeance = maintenant + timedelta(days=intervalle)

    return replace(
        carte,
        repetitions=repetitions,
        intervalle=float(intervalle),
        facteur=facteur,
        echeance=vers_iso(echeance),
        lapses=carte.lapses + (1 if note == 0 else 0),
        total_revisions=carte.total_revisions + 1,
        modifie_le=vers_iso(maintenant),
    )


def previsualiser(carte: Carte, maintenant=None) -> Dict[int, str]:
    """Délai affiché sur chacun des quatre boutons de réponse."""
    maintenant = maintenant or maintenant_utc()
    resultats = {}
    for note in NOTES:
        if note == 0:
            resultats[note] = "10 min"
            continue
        copie = planifier(carte, note, maintenant=maintenant)
        jours = copie.intervalle
        resultats[note] = _jours_en_texte(jours if jours > 0 else 1 / 144)
    return resultats


def libelle_echeance(carte: Carte, maintenant=None) -> str:
    maintenant = maintenant or maintenant_utc()
    if carte.nouvelle:
        return "nouvelle"
    delta = depuis_iso(carte.echeance) - maintenant
    jours = delta.total_seconds() / 86400
    if jours <= 0:
        return "à réviser"
    return f"dans {_jours_en_texte(jours)}"


def intervalle_avant(carte: Carte) -> float:
    return carte.intervalle