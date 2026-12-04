#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
🏷️ Renomme — renomme des fichiers en masse (et prudemment).

Utilisation :
    python renomme.py photos --trouver "IMG" --remplacer "VACANCES"  -> simulation
    python renomme.py photos --trouver "IMG" --remplacer "VACANCES" --appliquer
    python renomme.py photos --numeroter "photo"                     -> photo(01).jpg…
    python renomme.py photos --numeroter "photo" --appliquer

Règles de sécurité :
    - seuls les FICHIERS du dossier (non récursif), fichiers cachés ignorés
    - jamais d'écrasement : un fichier dont la cible existe est sauté
    - par défaut : SIMULATION, il faut --appliquer pour renommer vraiment
"""

import argparse
import sys
from pathlib import Path

# --- Couleurs du terminal ---
COULEURS_ON = sys.stdout.isatty()


def c(texte, code):
    return f"\033[{code}m{texte}\033[0m" if COULEURS_ON else texte


def vert(t):  return c(t, "32")
def jaune(t): return c(t, "33")
def rouge(t): return c(t, "31")
def cyan(t):  return c(t, "36")


def main():
    parseur = argparse.ArgumentParser(description="🏷️ Renommage de fichiers en masse")
    parseur.add_argument("dossier", help="dossier contenant les fichiers à renommer")
    parseur.add_argument("--trouver", metavar="TEXTE", help="texte à remplacer dans le nom")
    parseur.add_argument("--remplacer", default="", metavar="TEXTE", help="texte de remplacement")
    parseur.add_argument("--numeroter", metavar="PREFIXE", help="remplace le nom par PREFIXE(n).extension")
    parseur.add_argument("--appliquer", action="store_true",
                         help="renomme vraiment (sinon : simulation)")
    args = parseur.parse_args()

    if bool(args.trouver) == bool(args.numeroter):
        print(rouge("✖ Choisis un mode : --trouver … --remplacer … OU --numeroter PREFIXE."))
        sys.exit(1)

    dossier = Path(args.dossier).expanduser().resolve()
    if not dossier.is_dir():
        print(rouge(f"✖ Dossier introuvable : {dossier}"))
        sys.exit(1)

    fichiers = sorted(
        f for f in dossier.iterdir()
        if f.is_file() and not f.name.startswith(".") and not f.is_symlink()
    )
    if not fichiers:
        print(cyan("🎉 Aucun fichier à renommer dans ce dossier."))
        return

    # Calcul des nouveaux noms
    renommages = []  # (ancien, nouveau)
    sautes = []      # (ancien, raison)
    if args.numeroter:
        largeur = max(2, len(str(len(fichiers))))
        for numero, fichier in enumerate(fichiers, 1):
            nouveau = f"{args.numeroter}({numero:0{largeur}d}){fichier.suffix}"
            if nouveau == fichier.name:
                continue  # déjà bien nommé
            renommages.append((fichier, fichier.with_name(nouveau)))
    else:
        if args.trouver is None:
            print(rouge("✖ --trouver est requis avec ce mode."))
            sys.exit(1)
        for fichier in fichiers:
            nouveau_nom = fichier.name.replace(args.trouver, args.remplacer)
            if nouveau_nom == fichier.name:
                sautes.append((fichier, "contient déjà le bon nom"))
                continue
            renommages.append((fichier, fichier.with_name(nouveau_nom)))

    # Détection des cibles déjà prises (jamais d'écrasement !)
    plans = []
    cibles_prises = set()
    for ancien, nouveau in renommages:
        if nouveau.exists() or nouveau in cibles_prises:
            raison = "existe déjà" if nouveau.exists() else "déjà réservé par un autre renommage"
            sautes.append((ancien, f"« {nouveau.name} » {raison}"))
        else:
            plans.append((ancien, nouveau))
            cibles_prises.add(nouveau)

    if args.appliquer:
        print(f"🏷️  {dossier}")
    else:
        print(f"🏷️  {dossier}  —  SIMULATION (rien ne sera renommé)")

    if not plans:
        print(cyan("Aucun renommage possible."))
    for ancien, nouveau in plans:
        print(f"   {ancien.name}  ➜  {vert(nouveau.name)}")

    if not args.appliquer:
        print(f"\n👆 {len(plans)} fichier(s) seraient renommés. "
              f"Relance avec --appliquer pour le faire vraiment.")
    else:
        rennomes = 0
        for ancien, nouveau in plans:
            try:
                ancien.rename(nouveau)
                rennomes += 1
            except OSError as erreur:
                print(rouge(f"✖ {ancien.name} : {erreur}"))
        print(vert(f"\n✅ {rennomes}/{len(plans)} fichier(s) renommé(s)."))

    for ancien, raison in sautes:
        print(jaune(f"⚠ {ancien.name} sauté ({raison})"))


if __name__ == "__main__":
    main()
