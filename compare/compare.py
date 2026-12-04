#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
🔎 Compare — compare deux fichiers texte ligne par ligne.

Utilisation :
    python compare.py version1.txt version2.txt
    python compare.py a.txt b.txt --contexte 5

Affiche les différences en couleurs (+ ajouté, - supprimé), avec un
résumé et un pourcentage de similarité.

Code de sortie : 0 si les fichiers sont identiques, 1 sinon (pratique
dans les scripts, comme la commande diff).
Aucune dépendance : juste Python 3 !
"""

import argparse
import difflib
import sys
from pathlib import Path

# --- Couleurs du terminal ---
COULEURS_ON = sys.stdout.isatty()


def c(texte, code):
    return f"\033[{code}m{texte}\033[0m" if COULEURS_ON else texte


def vert(t):  return c(t, "32")
def rouge(t): return c(t, "31")
def cyan(t):  return c(t, "36")
def gras(t):  return c(t, "1")


def lire_lignes(chemin: Path):
    try:
        return chemin.read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError as erreur:
        print(rouge(f"✖ {chemin} : {erreur}"))
        sys.exit(1)


def main():
    parseur = argparse.ArgumentParser(description="🔎 Compare deux fichiers texte")
    parseur.add_argument("fichier1", help="premier fichier")
    parseur.add_argument("fichier2", help="second fichier")
    parseur.add_argument("--contexte", type=int, default=3, metavar="N",
                         help="lignes de contexte autour des différences")
    args = parseur.parse_args()

    chemin1 = Path(args.fichier1).expanduser()
    chemin2 = Path(args.fichier2).expanduser()
    for chemin in (chemin1, chemin2):
        if not chemin.is_file():
            print(rouge(f"✖ Fichier introuvable : {chemin}"))
            sys.exit(1)

    lignes1 = lire_lignes(chemin1)
    lignes2 = lire_lignes(chemin2)

    diff = list(difflib.unified_diff(
        lignes1, lignes2,
        fromfile=str(chemin1), tofile=str(chemin2),
        lineterm="", n=args.contexte,
    ))

    if not diff:
        print(vert(f"✅ Les deux fichiers sont identiques ({len(lignes1)} lignes)."))
        sys.exit(0)

    for ligne in diff:
        if ligne.startswith(("+++", "---")):
            print(gras(ligne))
        elif ligne.startswith("@@"):
            print(cyan(ligne))
        elif ligne.startswith("+"):
            print(vert(ligne))
        elif ligne.startswith("-"):
            print(rouge(ligne))
        else:
            print(ligne)

    ajoutees = sum(1 for l in diff if l.startswith("+") and not l.startswith("+++"))
    supprimees = sum(1 for l in diff if l.startswith("-") and not l.startswith("---"))
    similarite = difflib.SequenceMatcher(None, lignes1, lignes2).ratio() * 100

    barre = "█" * int(similarite // 5)
    print(gras(f"\n📊 Résumé : {vert('+' + str(ajoutees))} {rouge('-' + str(supprimees))} "
               f"— similarité {similarite:.1f} %".replace(".", ",")))
    print(f"   {cyan(barre)}")
    sys.exit(1)


if __name__ == "__main__":
    main()
