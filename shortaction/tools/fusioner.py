# -*- coding: utf-8 -*-
"""Fusionne les fragments A+B+C en translations/fr.json et translations/en.json,
et vérifie que le jeu de clés correspond à celui utilisé par le code."""

import json
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RACINE / "tools"))

import traductions_a  # noqa: E402
import traductions_b  # noqa: E402
import traductions_c  # noqa: E402

MASTER = {}
for fragment in (traductions_a, traductions_b, traductions_c):
    for cle, valeurs in fragment.TRADUCTIONS.items():
        if not isinstance(valeurs, tuple) or len(valeurs) != 2:
            raise SystemExit(f"Entrée invalide : {cle!r} -> {valeurs!r}")
        if cle in MASTER:
            raise SystemExit(f"Doublon : {cle}")
        MASTER[cle] = valeurs

# comparaison avec les clés extraites du code
attendues = set((RACINE / "tools" / "cles_attendues.txt").read_text(encoding="utf-8").split())
possedees = set(MASTER)
manquantes = sorted(attendues - possedees)
superflues = sorted(possedees - attendues)
if manquantes:
    print("CLÉS MANQUANTES :", manquantes)
if superflues:
    print("clés en trop (ignores) :", superflues)
if manquantes:
    raise SystemExit(1)

dossier = RACINE / "translations"
dossier.mkdir(exist_ok=True)
for index, langue in ((0, "fr"), (1, "en")):
    donnees = {cle: valeurs[index] for cle, valeurs in sorted(MASTER.items())}
    (dossier / f"{langue}.json").write_text(
        json.dumps(donnees, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"{langue}.json : {len(donnees)} clés")
print("FUSION OK")
