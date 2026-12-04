# -*- coding: utf-8 -*-
"""Écrit translations/it.json, es.json, zh.json, de.json et vérifie que
les 6 fichiers partagent exactement le même jeu de clés que en.json."""

import json
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RACINE / "tools"))

from traductions_it import IT  # noqa: E402
from traductions_es import ES  # noqa: E402
from traductions_zh import ZH  # noqa: E402
from traductions_de import DE  # noqa: E402

dossier = RACINE / "translations"
reference = json.loads((dossier / "en.json").read_text(encoding="utf-8"))
cles_reference = set(reference)

for langue, donnees in (("it", IT), ("es", ES), ("zh", ZH), ("de", DE)):
    manquantes = sorted(cles_reference - set(donnees))
    superflues = sorted(set(donnees) - cles_reference)
    if manquantes or superflues:
        print(f"[{langue}] manquantes : {manquantes}")
        print(f"[{langue}] superflues : {superflues}")
        raise SystemExit(1)
    (dossier / f"{langue}.json").write_text(
        json.dumps({c: donnees[c] for c in sorted(donnees)},
                   ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"{langue}.json : {len(donnees)} clés ✔")

# vérification finale des 6 fichiers
jeux = {}
for langue in ("fr", "en", "it", "es", "zh", "de"):
    jeux[langue] = set(json.loads((dossier / f"{langue}.json").read_text(encoding="utf-8")))
    for c, v in json.loads((dossier / f"{langue}.json").read_text(encoding="utf-8")).items():
        if not isinstance(v, str) or not v.strip():
            raise SystemExit(f"{langue}.{c} : valeur vide ou invalide")
if len({frozenset(s) for s in jeux.values()}) != 1:
    raise SystemExit("Les jeux de clés diffèrent entre les langues !")
print(f"✔ Les 6 langues partagent exactement les {len(cles_reference)} mêmes clés.")
