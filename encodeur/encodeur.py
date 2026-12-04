#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
🔗 Encodeur — Base64 et URL, encoder / décoder.

Utilisation :
    python encodeur.py b64 enc "Bonjour"           -> Qm9uam91cg==
    python encodeur.py b64 dec "Qm9uam91cg=="      -> Bonjour
    python encodeur.py url enc "ça va ?"           -> %C3%A7a%20va%20%3F
    python encodeur.py url dec "%C3%A7a%20va%20%3F" -> ça va ?
    python encodeur.py b64 enc --fichier image.png -> encode un fichier binaire

Aliases acceptés : base64/b64, url/uri, enc/encoder, dec/decoder/décoder.
Aucune dépendance : juste Python 3 !
"""

import argparse
import base64
import binascii
import sys
import urllib.parse
from pathlib import Path

# --- Couleurs du terminal ---
COULEURS_ON = sys.stdout.isatty()


def c(texte, code):
    return f"\033[{code}m{texte}\033[0m" if COULEURS_ON else texte


def vert(t):  return c(t, "32")
def rouge(t): return c(t, "31")
def gras(t):  return c(t, "1")


def base64_encoder(donnees: bytes) -> str:
    return base64.b64encode(donnees).decode("ascii")


def base64_decoder(texte: str):
    """Renvoie les octets décodés, ou lève ValueError si ce n'est du Base64 valide."""
    propre = "".join(texte.split())  # ignore espaces et retours à la ligne
    return base64.b64decode(propre, validate=True)


def afficher_octets(donnees: bytes):
    """Affiche du texte décodé, ou prévient s'il s'agit de binaire."""
    try:
        texte = donnees.decode("utf-8")
    except UnicodeDecodeError:
        apercu = donnees[:32].hex(" ")
        print(rouge(f"⚠ Données binaires décodées ({len(donnees)} octets) — "
                    f"pas de texte UTF-8 :\n   {apercu}…"))
        return
    print(vert(texte))


def main():
    parseur = argparse.ArgumentParser(description="🔗 Encodeur Base64 / URL")
    parseur.add_argument("type", choices=["b64", "base64", "url", "uri"],
                         help="type d'encodage")
    parseur.add_argument("action", help="enc, encoder, dec, decoder, décoder")
    parseur.add_argument("texte", nargs="*", help="le texte à encoder/décoder")
    parseur.add_argument("--fichier", help="lire l'entrée dans ce fichier (binaire OK)")
    args = parseur.parse_args()

    action = args.action.lower()
    if action in ("enc", "encoder"):
        encoder = True
    elif action in ("dec", "decoder", "décoder", "decoder"):
        encoder = False
    else:
        print(rouge(f"✖ Action « {args.action} » inconnue — utilisez enc ou dec."))
        sys.exit(1)

    # Lecture de l'entrée
    if args.fichier:
        chemin = Path(args.fichier).expanduser()
        if not chemin.is_file():
            print(rouge(f"✖ Fichier introuvable : {chemin}"))
            sys.exit(1)
        entree = chemin.read_bytes()
    elif args.texte:
        entree = " ".join(args.texte).encode("utf-8")
    elif not sys.stdin.isatty():
        entree = sys.stdin.buffer.read()
    else:
        print(rouge("✖ Donne-moi un texte, ou un fichier avec --fichier."))
        sys.exit(1)

    est_url = args.type in ("url", "uri")

    if est_url:
        texte_entree = entree.decode("utf-8", errors="replace")
        if encoder:
            resultat = urllib.parse.quote(texte_entree, safe="")
            print(vert(resultat))
        else:
            print(vert(urllib.parse.unquote(texte_entree)))
        return

    # Base64
    if encoder:
        print(vert(base64_encoder(entree)))
    else:
        try:
            donnees = base64_decoder(entree.decode("utf-8", errors="replace"))
        except (binascii.Error, ValueError):
            print(rouge("✖ Ce n'est pas du Base64 valide."))
            sys.exit(1)
        afficher_octets(donnees)


if __name__ == "__main__":
    main()
