#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
📯 Morse — convertit texte ↔ code Morse (détection automatique).

Utilisation :
    python morse.py "Le café est prêt"     -> texte vers Morse
    python morse.py "... .- .. / --- ."    -> Morse vers texte (ou collez du Morse)
    cat message.txt | python morse.py      -> depuis l'entrée standard

Les accents sont simplifiés (é → E). Les mots sont séparés par « / ».
Aucune dépendance : juste Python 3 !
"""

import sys
import unicodedata

# --- Couleurs du terminal ---
COULEURS_ON = sys.stdout.isatty()


def c(texte, code):
    return f"\033[{code}m{texte}\033[0m" if COULEURS_ON else texte


def vert(t):  return c(t, "32")
def rouge(t): return c(t, "31")
def cyan(t):  return c(t, "36")
def gras(t):  return c(t, "1")


MORSE = {
    "A": ".-", "B": "-...", "C": "-.-.", "D": "-..", "E": ".", "F": "..-.",
    "G": "--.", "H": "....", "I": "..", "J": ".---", "K": "-.-", "L": ".-..",
    "M": "--", "N": "-.", "O": "---", "P": ".--.", "Q": "--.-", "R": ".-.",
    "S": "...", "T": "-", "U": "..-", "V": "...-", "W": ".--", "X": "-..-",
    "Y": "-.--", "Z": "--..",
    "0": "-----", "1": ".----", "2": "..---", "3": "...--", "4": "....-",
    "5": ".....", "6": "-....", "7": "--...", "8": "---..", "9": "----.",
    ".": ".-.-.-", ",": "--..--", "?": "..--..", "'": ".----.", "!": "-.-.--",
    "-": "-....-", "/": "-..-.", "(": "-.--.", ")": "-.--.-", "&": ".-...",
    ":": "---...", ";": "-.-.-.", "=": "-...-", "+": ".-.-.", "_": "..--.-",
    '"': ".-..-.", "$": "...-..-", "@": ".--.-.",
}
INVERSE = {code: lettre for lettre, code in MORSE.items()}

CARACTERES_MORSE = set(".-") | set(INVERSE)


def simplifier(caractere: str) -> str:
    """Épile le premier accent : é → e, ç → c… (majuscules conservées)."""
    decompose = unicodedata.normalize("NFD", caractere)
    return "".join(lettre for lettre in decompose if unicodedata.category(lettre) != "Mn")


def encoder(texte: str):
    """Texte → Morse. Renvoie (morse, caractères inconnus)."""
    mots = []
    inconnus = set()
    for mot in texte.upper().split():
        symboles = []
        for caractere in mot:
            if caractere == " ":
                continue
            base = simplifier(caractere)
            if base in MORSE:
                symboles.append(MORSE[base])
            else:
                inconnus.add(caractere)
                symboles.append("?")
        mots.append(" ".join(symboles))
    return " / ".join(mots), inconnus


def decoder(morse: str):
    """Morse → texte. Renvoie (texte, séquences inconnues)."""
    morse = morse.replace("·", ".").replace("−", "-").replace("–", "-")
    texte_mots = []
    inconnues = set()
    for mot in morse.split("/"):
        lettres = []
        for symbole in mot.split():
            symbole = symbole.replace("·", ".").replace("−", "-").replace("–", "-")
            if symbole in INVERSE:
                lettres.append(INVERSE[symbole])
            elif symbole:
                inconnues.add(symbole)
        texte_mots.append("".join(lettres))
    return " ".join(texte_mots).strip(), inconnues


def ressemble_a_morse(entree: str) -> bool:
    """Vrai si l'entrée ne contient que des caractères Morse plausibles."""
    caractères = set(entree)
    return bool(caractères & {".", "-"}) and caractères <= (CARACTERES_MORSE | {" ", "\n", "\t", "/"})


def main():
    args = sys.argv[1:]
    if args and args[0].lower() in ("aide", "help", "--help", "-h"):
        print(__doc__)
        return

    if args:
        entree = " ".join(args)
    elif not sys.stdin.isatty():
        entree = sys.stdin.read()
    else:
        print(rouge("✖ Donne-moi un texte ou du code Morse."))
        print(__doc__)
        sys.exit(1)

    entree = entree.strip()
    if not entree:
        print(rouge("✖ Entrée vide."))
        sys.exit(1)

    if ressemble_a_morse(entree):
        texte, inconnues = decoder(entree)
        print(gras("📯 Morse → texte :"))
        print(vert(texte or "(rien de décodable)"))
        if inconnues:
            print(cyan(f"⚠ Séquences inconnues ignorées : {' '.join(sorted(inconnues))}"))
    else:
        morse, inconnus = encoder(entree)
        print(gras("📯 Texte → Morse :"))
        print(vert(morse))
        if inconnus:
            print(cyan(f"⚠ Caractères inconnus remplacés par « ? » : {''.join(sorted(inconnus))}"))


if __name__ == "__main__":
    main()
