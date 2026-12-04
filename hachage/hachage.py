#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
🔑 Hachage — calcule les empreintes numériques (checksums) d'un fichier ou d'un texte.

Utilisation :
    python hachage.py facture.pdf                 -> MD5, SHA-1, SHA-256, SHA-512
    python hachage.py facture.pdf --algo sha256   -> seulement SHA-256
    python hachage.py --texte "bonjour"           -> hacher un texte brut (UTF-8)
    python hachage.py photo.jpg --verifier <empreinte_sha256>
                                                   -> vérifier une empreinte SHA-256

Note : MD5 et SHA-1 conviennent aux checksums, pas à la sécurité
(pour ça, SHA-256 ou mieux).
Aucune dépendance : juste Python 3 !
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


ALGOS = ("md5", "sha1", "sha256", "sha512")
TAILLE_BLOC = 1024 * 1024  # 1 Mo


def hacher_fichier(chemin: Path, algo: str) -> str:
    """Hache un fichier par blocs (fonctionne même sur les gros fichiers)."""
    h = hashlib.new(algo)
    with open(chemin, "rb") as fichier:
        for bloc in iter(lambda: fichier.read(TAILLE_BLOC), b""):
            h.update(bloc)
    return h.hexdigest()


def hacher_texte(texte: str, algo: str) -> str:
    return hashlib.new(algo, texte.encode("utf-8")).hexdigest()


def main():
    parseur = argparse.ArgumentParser(description="🔑 Empreintes (MD5, SHA-1, SHA-256, SHA-512)")
    parseur.add_argument("fichier", nargs="?", help="fichier à hacher")
    parseur.add_argument("--texte", "-t", help="hacher ce texte (UTF-8) au lieu d'un fichier")
    parseur.add_argument("--algo", "-a", choices=(*ALGOS, "tous"), default="tous",
                         help="algorithme à utiliser")
    parseur.add_argument("--verifier", "-v", metavar="EMPREINTE",
                         help="comparer avec cette empreinte SHA-256")
    args = parseur.parse_args()

    if bool(args.fichier) == bool(args.texte is not None):
        print(rouge("✖ Donne soit un fichier, soit --texte (pas les deux, pas aucun)."))
        sys.exit(1)

    algos = ALGOS if args.algo == "tous" else (args.algo,)

    if args.texte is not None:
        description = f"texte « {args.texte} »"
        hacher = lambda algo: hacher_texte(args.texte, algo)  # noqa: E731
    else:
        chemin = Path(args.fichier).expanduser()
        if not chemin.is_file():
            print(rouge(f"✖ Fichier introuvable : {chemin}"))
            sys.exit(1)
        description = str(chemin)
        hacher = lambda algo: hacher_fichier(chemin, algo)  # noqa: E731

    print(f"{gras('🔑 Empreintes de :')} {description}\n")
    for algo in algos:
        print(f"  {algo.upper():<7} {hacher(algo)}")

    if args.verifier:
        attendu = args.verifier.strip().lower()
        obtenu = hacher("sha256")
        print()
        if obtenu == attendu:
            print(vert("✅ L'empreinte SHA-256 correspond !"))
        else:
            print(rouge("❌ L'empreinte SHA-256 ne correspond PAS !"))
            print(f"   attendu : {attendu}")
            print(f"   obtenu  : {obtenu}")
            sys.exit(2)

    print(cyan("\nℹ️  MD5/SHA-1 : checksums uniquement. Pour la sécurité, utilise SHA-256 ou plus."))


if __name__ == "__main__":
    main()
