#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
🔍 Doublons — trouve les fichiers identiques d'un dossier.

Utilisation :
    python doublons.py ~/Pictures            -> analyse (dossiers inclus)
    python doublons.py . --pas-profond       -> dossier courant uniquement
    python doublons.py . --min 1024          -> ignore les fichiers < 1 Ko

Méthode : regroupement par taille (rapide), puis comparaison des empreintes
SHA-256 seulement entre fichiers de même taille.

⚠️ Programme en LECTURE SEULE : rien n'est supprimé ni déplacé, c'est un rapport.
"""

import argparse
import hashlib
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


TAILLE_BLOC = 1024 * 1024  # 1 Mo


def taille_humaine(noctets: float) -> str:
    """Formate une taille en français : 1536 -> 1,5 Ko."""
    if noctets < 1024:
        return f"{int(noctets)} o"
    for unite in ("Ko", "Mo", "Go", "To"):
        noctets /= 1024
        if noctets < 1024 or unite == "To":
            return f"{noctets:.1f}".replace(".", ",") + f" {unite}"
    return "?"


def hacher(chemin: Path) -> str:
    h = hashlib.sha256()
    with open(chemin, "rb") as fichier:
        for bloc in iter(lambda: fichier.read(TAILLE_BLOC), b""):
            h.update(bloc)
    return h.hexdigest()


def main():
    parseur = argparse.ArgumentParser(description="🔍 Détective de fichiers en double")
    parseur.add_argument("dossier", help="dossier à analyser")
    parseur.add_argument("--pas-profond", action="store_true",
                         help="n'analyser que le dossier lui-même (pas les sous-dossiers)")
    parseur.add_argument("--min", type=int, default=0, metavar="OCTETS",
                         help="ignorer les fichiers plus petits que N octets")
    args = parseur.parse_args()

    dossier = Path(args.dossier).expanduser().resolve()
    if not dossier.is_dir():
        print(f"✖ Dossier introuvable : {dossier}")
        sys.exit(1)

    # 1. Repérer les fichiers (en ignorant les fichiers cachés)
    if args.pas_profond:
        candidats = dossier.glob("*")
    else:
        candidats = dossier.rglob("*")
    fichiers = []
    for chemin in candidats:
        try:
            if not chemin.is_file() or chemin.is_symlink():
                continue
            if any(partie.startswith(".") for partie in chemin.relative_to(dossier).parts):
                continue
            if chemin.stat().st_size < args.min:
                continue
            fichiers.append(chemin)
        except OSError:
            continue  # permission refusée, fichier spécial… : on passe

    print(f"🔍 Analyse de {dossier} — {len(fichiers)} fichier(s) examiné(s)…\n")

    # 2. Regrouper par taille (seuls les doublons possibles ont la même taille)
    par_taille = {}
    for chemin in fichiers:
        try:
            par_taille.setdefault(chemin.stat().st_size, []).append(chemin)
        except OSError:
            continue

    # 3. Parmi les mêmes tailles, comparer les empreintes SHA-256
    groupes = []
    for taille, meme_taille in par_taille.items():
        if len(meme_taille) < 2:
            continue
        par_empreinte = {}
        for chemin in meme_taille:
            try:
                par_empreinte.setdefault(hacher(chemin), []).append(chemin)
            except OSError:
                continue
        for empreinte, copies in par_empreinte.items():
            if len(copies) >= 2:
                groupes.append((taille, copies))

    # 4. Rapport
    if not groupes:
        print(vert("🎉 Aucun doublon trouvé — tout est unique !"))
        return

    gaspille = 0
    for numero, (taille, copies) in enumerate(sorted(groupes, key=lambda g: g[0], reverse=True), 1):
        gaspille += taille * (len(copies) - 1)
        print(gras(f"Groupe {numero} — {len(copies)} copies × {taille_humaine(taille)}"))
        for copie in copies:
            print(f"   {copie}")
        print()

    print(gras(f"📦 {len(groupes)} groupe(s) de doublon(s) — ") +
          f"{rouge(taille_humaine(gaspille))} pourraient être libérés "
          f"(espace gaspillé par les copies).")


if __name__ == "__main__":
    main()
