#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
📝 Mots — compte mots, caractères, lignes et en dit plus.

Utilisation :
    python mots.py "Votre texte ici"          -> compte directement
    python mots.py rapport.txt                -> compte un fichier
    cat rapport.md | python mots.py           -> compte le texte reçu (pipe)
    python mots.py rapport.txt --mots-cles    -> top 10 des mots (mots vides exclus)
Aucune dépendance : juste Python 3 !
"""

import re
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


# Mots français « vides » à ignorer pour les mots-clés
ARRETS = {
    "alors", "au", "aucun", "aussi", "autre", "avant", "avec", "avoir", "car", "ce", "cela",
    "ces", "ceux", "chaque", "ci", "comme", "comment", "dans", "de", "des", "du", "dedans",
    "dehors", "depuis", "deux", "devrait", "doit", "donc", "elle", "elles", "en", "encore",
    "est", "et", "fait", "hors", "ici", "il", "ils", "je", "juste", "la", "le", "les", "leur",
    "là", "ma", "maintenant", "mais", "mes", "moi", "moins", "mon", "mot", "même", "ni", "nom",
    "notre", "nous", "par", "parce", "pas", "peu", "plupart", "pour", "pourquoi", "quand", "que",
    "quel", "quelle", "quelles", "quels", "qui", "sa", "sans", "ses", "se", "sera", "son",
    "sont", "sous", "sur", "ta", "te", "tes", "ton", "tous", "tout", "trop", "très", "tu", "un",
    "une", "votre", "vers", "vous", "été", "être", "avait", "a", "à", "ont", "its", "the", "of",
}

MOTAGE = re.compile(r"[\w'’-]+", re.UNICODE)


def lire_texte(args):
    """Trouve le texte à analyser : argument, fichier existant ou stdin."""
    if not args:
        if sys.stdin.isatty():
            return None
        return sys.stdin.read()
    if len(args) == 1:
        chemin = Path(args[0]).expanduser()
        if chemin.is_file():
            try:
                return chemin.read_text(encoding="utf-8", errors="replace")
            except OSError as erreur:
                print(rouge(f"✖ Fichier illisible : {erreur}"))
                sys.exit(1)
    return " ".join(args)


def compter(texte: str) -> dict:
    mots = MOTAGE.findall(texte)
    lignes = texte.splitlines()
    paragraphes = [p for p in re.split(r"\n\s*\n", texte.strip()) if p.strip()]
    phrases = [p for p in re.split(r"[.!?…]+", texte) if p.strip()]
    plus_long = max(mots, key=len, default="")
    moyenne = (sum(len(m) for m in mots) / len(mots)) if mots else 0
    return {
        "caracteres": len(texte),
        "sans_espaces": sum(1 for ch in texte if not ch.isspace()),
        "mots": len(mots),
        "lignes": len(lignes),
        "paragraphes": len(paragraphes),
        "phrases": len(phrases),
        "plus_long": plus_long,
        "moyenne": moyenne,
    }


def afficher(stats: dict):
    print(gras("📝 Statistiques :"))
    lignes = [
        ("Caractères (espaces compris)", f"{stats['caracteres']:,}".replace(",", " ")),
        ("Caractères (sans espaces)", f"{stats['sans_espaces']:,}".replace(",", " ")),
        ("Mots", f"{stats['mots']:,}".replace(",", " ")),
        ("Lignes", f"{stats['lignes']:,}".replace(",", " ")),
        ("Paragraphes", f"{stats['paragraphes']:,}".replace(",", " ")),
        ("Phrases", f"{stats['phrases']:,}".replace(",", " ")),
        ("Longueur moyenne des mots", f"{stats['moyenne']:.1f}".replace(".", ",")),
    ]
    if stats["plus_long"]:
        lignes.append(("Mot le plus long", f"« {stats['plus_long']} » ({len(stats['plus_long'])} lettres)"))
    for etiquette, valeur in lignes:
        print(f"   {etiquette:<32} : {valeur}")
    minutes = stats["mots"] / 200  # lecture à ~200 mots/minute
    if stats["mots"]:
        if minutes < 1:
            temps = f"≈ {max(1, int(minutes * 60))} s"
        else:
            temps = f"≈ {minutes:.1f} min".replace(".", ",")
        print(f"   {'Temps de lecture estimé':<32} : {temps}")


def mots_cles(texte: str, nombre: int = 10):
    compte = {}
    for brut in MOTAGE.findall(texte):
        mot = brut.lower().strip("'-’")
        if len(mot) < 2 or mot.isdigit() or mot in ARRETS:
            continue
        compte[mot] = compte.get(mot, 0) + 1
    top = sorted(compte.items(), key=lambda item: item[1], reverse=True)[:nombre]
    if not top:
        print(cyan("\n🔑 Aucun mot notable trouvé."))
        return
    plus_frequent = top[0][1]
    print(gras(f"\n🔑 Top {len(top)} des mots :"))
    for mot, frequent in top:
        barre = "█" * max(1, round(20 * frequent / plus_frequent))
        print(f"   {mot:<16} {frequent:>6}  {cyan(barre)}")


AIDE = """
📝 AIDE — Mots

  python mots.py "texte…"           compte le texte donné
  python mots.py fichier.txt        compte un fichier
  cat fichier | python mots.py      compte l'entrée standard
  --mots-cles                       affiche le top 10 des mots
"""


def main():
    args = sys.argv[1:]
    afficher_mots_cles = "--mots-cles" in args
    args = [a for a in args if a != "--mots-cles"]

    if args and args[0].lower() in ("aide", "help", "--help", "-h"):
        print(AIDE)
        return

    texte = lire_texte(args)
    if texte is None:
        print(rouge("✖ Donne-moi un texte, un fichier… ou colle quelque chose !"))
        print(AIDE)
        sys.exit(1)

    stats = compter(texte)
    afficher(stats)
    if afficher_mots_cles:
        mots_cles(texte)


if __name__ == "__main__":
    main()
