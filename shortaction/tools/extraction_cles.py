# -*- coding: utf-8 -*-
"""Extrait toutes les clés i18n utilisées par le code.

Usage : python3 tools/extraction_cles.py > tools/cles_attendues.txt
Puis : python3 tools/fusioner.py (fr/en) et tools/ecrire_langues.py (it/es/zh/de)
"""

import re
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[1]
PREFIXES = ("nav.", "dashboard.", "creer.", "liste.", "assistant.", "capture.",
            "test.", "reglages.", "tutoriel.", "premier.", "actions.")

pat_t = re.compile(r"""\bt\(\s*['"]([a-z0-9_.]+)['"]""")
pat_litteral = re.compile(r"""['"]([a-z0-9_]+(?:\.[a-z0-9_]+)+)['"]""")

cles = set()
for chemin in (RACINE / "src").rglob("*.py"):
    texte = chemin.read_text(encoding="utf-8")
    for m in pat_t.finditer(texte):
        cles.add(m.group(1))
    for m in pat_litteral.finditer(texte):
        if m.group(1).startswith(PREFIXES):
            cles.add(m.group(1))

# clés dynamiques (f-strings)
for i in range(1, 6):
    cles.add(f"assistant.etape{i}_titre")
for page in ("bienvenue", "tableau", "creer", "conditions", "touches", "test", "parametres"):
    cles.add(f"tutoriel.{page}_titre")
    cles.add(f"tutoriel.{page}_texte")

cles = {c for c in cles if c.startswith(PREFIXES)}
sys.stdout.write("\n".join(sorted(cles)) + "\n")
sys.stderr.write(f"{len(cles)} clés extraites\n")