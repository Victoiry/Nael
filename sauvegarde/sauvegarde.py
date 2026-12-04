#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
🗃️ Sauvegarde — crée des sauvegardes compressées d'un dossier.

Utilisation :
    python sauvegarde.py ~/Documents                     -> sauvegarde dans ./sauvegardes/
    python sauvegarde.py ~/Documents --vers ~/Backups    -> choisissez la destination
    python sauvegarde.py ~/Documents --liste             -> liste les sauvegardes existantes

Chaque sauvegarde est une archive ZIP horodatée :
    Documents-2026-12-04_18-30.zip

Règles de sécurité : les fichiers cachés et les liens sont ignorés, et
la destination ne peut pas se trouver à l'intérieur de la source.
Aucune dépendance : juste Python 3 !
"""

import argparse
import sys
import zipfile
from datetime import datetime
from pathlib import Path

# --- Couleurs du terminal ---
COULEURS_ON = sys.stdout.isatty()


def c(texte, code):
    return f"\033[{code}m{texte}\033[0m" if COULEURS_ON else texte


def vert(t):  return c(t, "32")
def rouge(t): return c(t, "31")
def cyan(t):  return c(t, "36")
def gras(t):  return c(t, "1")


def taille_humaine(noctets: float) -> str:
    """Formate une taille en français : 1536 -> 1,5 Ko."""
    if noctets < 1024:
        return f"{int(noctets)} o"
    for unite in ("Ko", "Mo", "Go", "To"):
        noctets /= 1024
        if noctets < 1024 or unite == "To":
            return f"{noctets:.1f}".replace(".", ",") + f" {unite}"
    return "?"


def lister_sauvegardes(destination: Path):
    archives = sorted(destination.glob("*.zip"), key=lambda a: a.stat().st_mtime, reverse=True) \
        if destination.is_dir() else []
    if not archives:
        print(cyan(f"Aucune sauvegarde dans {destination}."))
        return
    total = 0
    print(gras(f"🗃️  Sauvegardes de {destination} ({len(archives)}) :"))
    for archive in archives:
        taille = archive.stat().st_size
        total += taille
        date_formatee = datetime.fromtimestamp(archive.stat().st_mtime).strftime("%d/%m/%Y %H:%M")
        print(f"   {date_formatee}   {taille_humaine(taille):>10}   {archive.name}")
    print(gras(f"\n   Total : {taille_humaine(total)}"))


def main():
    parseur = argparse.ArgumentParser(description="🗃️ Sauvegarde compressée d'un dossier")
    parseur.add_argument("dossier", nargs="?", help="le dossier à sauvegarder")
    parseur.add_argument("--vers", default="sauvegardes", metavar="DOSSIER",
                         help="dossier de destination (défaut : ./sauvegardes)")
    parseur.add_argument("--liste", action="store_true",
                         help="liste les sauvegardes existantes puis quitte")
    args = parseur.parse_args()

    destination = Path(args.vers).expanduser().resolve()

    if args.liste:
        lister_sauvegardes(destination)
        return

    if not args.dossier:
        print(rouge("✖ Quel dossier sauvegarder ? (ex : python sauvegarde.py ~/Documents)"))
        sys.exit(1)

    source = Path(args.dossier).expanduser().resolve()
    if not source.is_dir():
        print(rouge(f"✖ Dossier introuvable : {source}"))
        sys.exit(1)

    # Garde-fou : la destination ne doit pas être dans la source (ni l'inverse)
    if destination == source or source in destination.parents or destination in source.parents:
        print(rouge("✖ La destination est à l'intérieur du dossier à sauvegarder "
                    "(risque de boucle infinie). Choisissez --vers ailleurs."))
        sys.exit(1)

    fichiers = [f for f in source.rglob("*")
                if f.is_file() and not f.is_symlink()
                and not any(partie.startswith(".") for partie in f.relative_to(source).parts)]

    if not fichiers:
        print(cyan(f"Aucun fichier à sauvegarder dans {source}."))
        sys.exit(1)

    destination.mkdir(parents=True, exist_ok=True)
    horodatage = datetime.now().strftime("%Y-%m-%d_%H-%M")
    archive = destination / f"{source.name}-{horodatage}.zip"

    compresses = 0
    octets = 0
    with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED) as zf:
        for fichier in fichiers:
            try:
                zf.write(fichier, Path(source.name) / fichier.relative_to(source))
                compresses += 1
                octets += fichier.stat().st_size
            except OSError:
                continue  # fichier verrouillé ou illisible : on passe

    if compresses == 0:
        archive.unlink(missing_ok=True)
        print(rouge("✖ Aucun fichier n'a pu être compressé."))
        sys.exit(1)

    taille_archive = archive.stat().st_size
    if octets and taille_archive < octets:
        reduction = f"{100 * (1 - taille_archive / octets):.0f} % de moins".replace(".", ",")
    else:
        reduction = "données déjà compressées, taille équivalente"
    print(vert(f"✅ Sauvegarde créée : {archive}"))
    print(f"   {compresses} fichier(s), {taille_humaine(octets)} → {taille_humaine(taille_archive)} "
          f"({reduction})")


if __name__ == "__main__":
    main()
