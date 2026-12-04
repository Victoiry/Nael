#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
🔐 Générateur de mots de passe — des mots de passe solides, en une commande.

Utilisation :
    python motdepasse.py                      -> 1 mot de passe (16 caractères)
    python motdepasse.py --longueur 24        -> un mot de passe de 24 caractères
    python motdepasse.py --nombre 5           -> 5 mots de passe d'un coup
    python motdepasse.py --sans-symboles      -> lettres + chiffres seulement
    python motdepasse.py --ambigus            -> autorise 0, O, 1, l, I… (exclus par défaut)
    python motdepasse.py --copier             -> copie le résultat dans le presse-papiers

Aléatoire fourni par le module `secrets` (cryptographiquement sûr).
Aucune dépendance : juste Python 3 !
"""

import argparse
import math
import platform
import secrets
import shutil
import string
import subprocess
import sys

# --- Couleurs du terminal ---
COULEURS_ON = sys.stdout.isatty()


def c(texte, code):
    return f"\033[{code}m{texte}\033[0m" if COULEURS_ON else texte


def vert(t):   return c(t, "32")
def jaune(t):  return c(t, "33")
def rouge(t):  return c(t, "31")
def cyan(t):   return c(t, "36")
def gras(t):   return c(t, "1")


MINUSCULES = string.ascii_lowercase
MAJUSCULES = string.ascii_uppercase
CHIFFRES = string.digits
SYMBOLES = "!@#$%^&*()-_=+[]{};:,.<>?/"

# Caractères faciles à confondre à l'œil (0/O, 1/l/I…)
AMBIGUS = "0O1lI|'`\""


def generer(longueur: int, ensembles: list) -> str:
    """Construit un mot de passe avec au moins un caractère de chaque famille choisie."""
    alphabet = "".join(ensembles)
    resultat = [secrets.choice(famille) for famille in ensembles]
    resultat += [secrets.choice(alphabet) for _ in range(longueur - len(resultat))]
    secrets.SystemRandom().shuffle(resultat)
    return "".join(resultat)


def force_du_mot_de_passe(longueur: int, taille_alphabet: int) -> str:
    """Estime la robustesse grâce à l'entropie (en bits)."""
    bits = longueur * math.log2(taille_alphabet)
    if bits < 45:
        return "faible 🔴"
    if bits < 70:
        return "correct 🟡"
    if bits < 100:
        return "solide 🟢"
    return "excellent 💪"


def copier_dans_presse_papiers(texte: str) -> bool:
    """Tente une copie dans le presse-papiers selon l'outil disponible."""
    candidats = {
        "Darwin": [["pbcopy"]],
        "Windows": [["clip"]],
        "Linux": [["wl-copy"], ["xclip", "-selection", "clipboard"], ["xsel", "-ib"]],
    }.get(platform.system(), [])
    for commande in candidats:
        if shutil.which(commande[0]) is None:
            continue
        try:
            subprocess.run(
                commande, input=texte.encode("utf-8"), check=True,
                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            )
            return True
        except (subprocess.SubprocessError, OSError):
            continue
    return False


def main():
    parseur = argparse.ArgumentParser(
        description="🔐 Générateur de mots de passe sécurisés",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parseur.add_argument("--longueur", "-l", type=int, default=16, help="longueur du mot de passe")
    parseur.add_argument("--nombre", "-n", type=int, default=1, help="nombre de mots de passe à générer")
    parseur.add_argument("--sans-symboles", action="store_true", help="pas de caractères spéciaux")
    parseur.add_argument("--sans-chiffres", action="store_true", help="pas de chiffres")
    parseur.add_argument("--sans-majuscules", action="store_true", help="pas de majuscules")
    parseur.add_argument("--ambigus", action="store_true", help="autoriser 0, O, 1, l, I… (exclus par défaut)")
    parseur.add_argument("--copier", action="store_true", help="copier le premier mot de passe dans le presse-papiers")
    args = parseur.parse_args()

    if not 4 <= args.longueur <= 128:
        print(rouge("✖ La longueur doit être entre 4 et 128."))
        sys.exit(1)
    if not 1 <= args.nombre <= 50:
        print(rouge("✖ Le nombre doit être entre 1 et 50."))
        sys.exit(1)

    ensembles = [MINUSCULES]
    if not args.sans_majuscules:
        ensembles.append(MAJUSCULES)
    if not args.sans_chiffres:
        ensembles.append(CHIFFRES)
    if not args.sans_symboles:
        ensembles.append(SYMBOLES)
    if not args.ambigus:
        exclus = set(AMBIGUS)
        ensembles = ["".join(caractere for caractere in famille if caractere not in exclus)
                     for famille in ensembles]
    ensembles = [famille for famille in ensembles if famille]

    taille_alphabet = len("".join(ensembles))
    mot = ""
    for _ in range(args.nombre):
        mot = generer(args.longueur, ensembles)
        print(f"{gras(mot)}  {force_du_mot_de_passe(args.longueur, taille_alphabet)}")

    if args.copier:
        if copier_dans_presse_papiers(mot):
            print(cyan("📋 Premier mot de passe copié dans le presse-papiers !"))
        else:
            print(jaune("⚠ Presse-papiers introuvable — copie le mot de passe manuellement."))


if __name__ == "__main__":
    main()
