#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
📏 Poids-dossiers — vois qui bouffe toute la place sur ton disque.

Utilisation :
    python poids-dossiers.py .                  -> analyse le dossier courant
    python poids-dossiers.py ~/Téléchargements  -> analyse le dossier choisi
    python poids-dossiers.py . --profond 3      -> détaille les sous-dossiers sur 3 niveaux
    python poids-dossiers.py . --top 15         -> top 15 des fichiers les plus lourds

Affiche : taille totale, sous-dossiers les plus lourds (avec barres),
et les plus gros fichiers. Lecture seule, ça ne touche à rien.
"""

import argparse
import sys
from pathlib import Path

# --- Couleurs du terminal ---
COULEURS_ON = sys.stdout.isatty()


def c(texte, code):
    return f"\033[{code}m{texte}\033[0m" if COULEURS_ON else texte


def gras(t):  return c(t, "1")
def cyan(t):  return c(t, "36")


LARGEUR_BARRE = 24


def taille_humaine(noctets: float) -> str:
    """Formate une taille en français : 1536 -> 1,5 Ko."""
    if noctets < 1024:
        return f"{int(noctets)} o"
    for unite in ("Ko", "Mo", "Go", "To"):
        noctets /= 1024
        if noctets < 1024 or unite == "To":
            return f"{noctets:.1f}".replace(".", ",") + f" {unite}"
    return "?"


def analyse(dossier: Path):
    """Parcourt le dossier une seule fois : renvoie (tailles, fichiers).

    tailles : {chemin: taille_totale} pour chaque dossier (y compris lui-même)
    fichiers : [(chemin, taille), ...]
    """
    tailles = {}
    fichiers = []

    def _parcours(chemin: Path) -> int:
        total = 0
        try:
            enfants = sorted(chemin.iterdir())
        except OSError:
            tailles[chemin] = 0
            return 0
        for enfant in enfants:
            try:
                if enfant.is_symlink():
                    continue
                if enfant.is_dir():
                    total += _parcours(enfant)
                elif enfant.is_file():
                    taille = enfant.stat().st_size
                    fichiers.append((enfant, taille))
                    total += taille
            except OSError:
                continue  # permission refusée… : on passe
        tailles[chemin] = total
        return total

    _parcours(dossier)
    return tailles, fichiers


def afficher_sous_dossiers(dossier: Path, tailles: dict, niveau: int, max_niveau: int):
    """Affiche les sous-dossiers d'un dossier, avec barres, jusqu'à max_niveau."""
    sous_dossiers = [e for e in dossier.iterdir() if e.is_dir() and not e.is_symlink()] \
        if dossier.exists() else []
    sous_dossiers = [e for e in sous_dossiers if e in tailles]
    if not sous_dossiers:
        return
    sous_dossiers.sort(key=lambda e: tailles[e], reverse=True)
    plus_lourd = max(tailles[e] for e in sous_dossiers) or 1
    indentation = "  " * niveau
    for sous in sous_dossiers:
        taille = tailles[sous]
        barre = "█" * max(1, int(LARGEUR_BARRE * taille / plus_lourd)) if taille else ""
        print(f"{indentation}{sous.name + '/':<32.32} {taille_humaine(taille):>10}  {cyan(barre)}")
        if niveau + 1 < max_niveau:
            afficher_sous_dossiers(sous, tailles, niveau + 1, max_niveau)


def main():
    parseur = argparse.ArgumentParser(description="📏 Analyse l'espace disque d'un dossier")
    parseur.add_argument("dossier", nargs="?", default=".", help="dossier à analyser")
    parseur.add_argument("--profond", type=int, default=1, metavar="NIVEAUX",
                         help="profondeur de détail des sous-dossiers")
    parseur.add_argument("--top", type=int, default=10, metavar="N",
                         help="nombre de plus gros fichiers à afficher")
    args = parseur.parse_args()

    dossier = Path(args.dossier).expanduser().resolve()
    if not dossier.is_dir():
        print(f"✖ Dossier introuvable : {dossier}")
        sys.exit(1)

    print(f"⏳ Analyse de {dossier}…")
    tailles, fichiers = analyse(dossier)

    total = tailles.get(dossier, 0)
    print(f"\n{gras('📏 Poids total :')} {gras(taille_humaine(total))} "
          f"({len(fichiers)} fichier(s))\n")

    # Fichiers directement à la racine du dossier analysé
    a_la_racine = sum(taille for chemin, taille in fichiers if chemin.parent == dossier)
    if a_la_racine:
        print(f"   fichiers à la racine : {taille_humaine(a_la_racine)}\n")

    # Sous-dossiers les plus lourds
    print(gras("📂 Sous-dossiers (les plus lourds d'abord) :"))
    afficher_sous_dossiers(dossier, tailles, 1, max(1, args.profond))

    # Plus gros fichiers
    if fichiers and args.top > 0:
        print(gras(f"\n🐘 Top {args.top} des fichiers :"))
        for chemin, taille in sorted(fichiers, key=lambda f: f[1], reverse=True)[:args.top]:
            try:
                relatif = chemin.relative_to(dossier)
            except ValueError:
                relatif = chemin
            print(f"   {taille_humaine(taille):>10}  {relatif}")


if __name__ == "__main__":
    main()
