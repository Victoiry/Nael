#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
📐 Convertisseur d'unités — longueurs, masses, températures, temps, données, vitesses.

Utilisation :
    python convertisseur.py 5 km en mi        -> 5 km = 3.106855961 mile
    python convertisseur.py 100 c en f        -> 100 °C = 212 Fahrenheit
    python convertisseur.py 2,5 go en mo      -> la virgule décimale fonctionne
    python convertisseur.py --liste           -> toutes les unités connues
    python convertisseur.py                   -> mode interactif (menus)
Aucune dépendance : juste Python 3 !
"""

import argparse
import math
import re
import sys

# --- Couleurs du terminal ---
COULEURS_ON = sys.stdout.isatty()


def c(texte, code):
    return f"\033[{code}m{texte}\033[0m" if COULEURS_ON else texte


def vert(t):  return c(t, "32")
def jaune(t): return c(t, "33")
def rouge(t): return c(t, "31")
def cyan(t):  return c(t, "36")
def gras(t):  return c(t, "1")


class ErreurConversion(Exception):
    """Conversion impossible (unité inconnue, catégories différentes…)."""


# --- Unités : alias -> (catégorie, nom français, facteur vers l'unité de base) ---
UNITES = {}


def _ajouter(categorie, nom, alias_list, facteur):
    for alias in alias_list:
        UNITES[alias] = (categorie, nom, facteur)


# Longueur (base : mètre)
_ajouter("Longueur", "mètre", ["m", "mètre", "metre"], 1)
_ajouter("Longueur", "kilomètre", ["km", "kilomètre", "kilometre"], 1000)
_ajouter("Longueur", "centimètre", ["cm", "centimètre"], 0.01)
_ajouter("Longueur", "millimètre", ["mm", "millimètre"], 0.001)
_ajouter("Longueur", "pouce", ["in", "pouce", "inch"], 0.0254)
_ajouter("Longueur", "pied", ["ft", "pied", "foot", "feet"], 0.3048)
_ajouter("Longueur", "yard", ["yd", "yard"], 0.9144)
_ajouter("Longueur", "mile", ["mi", "mile", "miles"], 1609.344)

# Masse (base : gramme)
_ajouter("Masse", "gramme", ["g", "gramme", "gram"], 1)
_ajouter("Masse", "kilogramme", ["kg", "kilo"], 1000)
_ajouter("Masse", "milligramme", ["mg"], 0.001)
_ajouter("Masse", "tonne", ["t", "tonne", "tonnes"], 1_000_000)
_ajouter("Masse", "once", ["oz", "once"], 28.349523125)
_ajouter("Masse", "livre", ["lb", "lbs", "livre"], 453.59237)

# Temps (base : seconde)
_ajouter("Temps", "seconde", ["s", "seconde", "sec", "second"], 1)
_ajouter("Temps", "milliseconde", ["ms"], 0.001)
_ajouter("Temps", "minute", ["min", "minute"], 60)
_ajouter("Temps", "heure", ["h", "heure", "hour"], 3600)
_ajouter("Temps", "jour", ["j", "jour", "day"], 86400)
_ajouter("Temps", "semaine", ["sem", "semaine", "week"], 604800)

# Données (base : octet — notation décimale SI : 1 Ko = 1000 octets)
_ajouter("Données", "octet", ["o", "octet", "byte"], 1)
_ajouter("Données", "kilooctet", ["ko", "kb", "kilooctet"], 1000)
_ajouter("Données", "mégaoctet", ["mo", "mb", "mégaoctet", "megaoctet"], 1000 ** 2)
_ajouter("Données", "gigaoctet", ["go", "gb", "gigaoctet", "gigaoctet"], 1000 ** 3)
_ajouter("Données", "teraoctet", ["to", "tb", "teraoctet", "terabyte"], 1000 ** 4)

# Vitesse (base : mètre/seconde)
_ajouter("Vitesse", "mètre/seconde", ["m/s"], 1)
_ajouter("Vitesse", "km/h", ["km/h", "kmh", "kph"], 1000 / 3600)
_ajouter("Vitesse", "mile/h", ["mph", "mi/h"], 0.44704)
_ajouter("Vitesse", "nœud", ["nd", "nœud", "noeud", "kt", "kn"], 1852 / 3600)

# Températures (cas particulier : formules, pas facteurs)
TEMPERATURES = {
    "c": "Celsius", "°c": "Celsius", "celsius": "Celsius",
    "f": "Fahrenheit", "°f": "Fahrenheit", "fahrenheit": "Fahrenheit",
    "k": "Kelvin", "kelvin": "Kelvin",
}
ORDRE_CATEGORIES = ["Longueur", "Masse", "Température", "Temps", "Données", "Vitesse"]


def resoudre(nom: str):
    """Renvoie (catégorie, nom français, facteur) pour un alias, ou None."""
    nom = nom.strip().lower()
    if nom in TEMPERATURES:
        return ("Température", TEMPERATURES[nom], None)
    return UNITES.get(nom)


def _vers_celsius(valeur: float, temperature: str) -> float:
    if temperature == "Celsius":
        return valeur
    if temperature == "Fahrenheit":
        return (valeur - 32) * 5 / 9
    return valeur - 273.15  # Kelvin


def _depuis_celsius(valeur: float, temperature: str) -> float:
    if temperature == "Celsius":
        return valeur
    if temperature == "Fahrenheit":
        return valeur * 9 / 5 + 32
    return valeur + 273.15  # Kelvin


def convertir(valeur: float, u1: str, u2: str) -> str:
    """Convertit `valeur` de l'unité u1 vers u2 et renvoie le résultat formaté."""
    r1, r2 = resoudre(u1), resoudre(u2)
    if r1 is None:
        raise ErreurConversion(f"unité inconnue : « {u1} » (voir --liste)")
    if r2 is None:
        raise ErreurConversion(f"unité inconnue : « {u2} » (voir --liste)")
    if r1[0] != r2[0]:
        raise ErreurConversion(f"catégories différentes : « {u1} » est {r1[0]}, « {u2} » est {r2[0]}")
    if r1[0] == "Température":
        resultat = _depuis_celsius(_vers_celsius(valeur, r1[1]), r2[1])
    else:
        resultat = valeur * r1[2] / r2[2]
    return forme(resultat)


def forme(x: float) -> str:
    """Formate un nombre proprement (entier si possible, sinon 10 chiffres utiles)."""
    if not math.isfinite(x):
        return str(x)
    if x == int(x) and abs(x) < 1e15:
        return str(int(x))
    return f"{x:.10g}"


MOTIF = re.compile(
    r"^([+-]?(?:\d+(?:[.,]\d+)?|[.,]\d+))\s*([^\s]+)\s+(?:en|vers|to|→)\s+([^\s]+)$",
    re.IGNORECASE,
)


def convertir_ligne(ligne: str) -> str:
    """Parse « 5 km en mi » et renvoie une phrase du type « 5 km = 3.106… mile »."""
    match = MOTIF.match(ligne.strip())
    if not match:
        raise ErreurConversion("format attendu : <valeur> <unité> en <unité>  (ex : 5 km en mi)")
    valeur = float(match.group(1).replace(",", "."))
    u1, u2 = match.group(2), match.group(3)
    resultat = convertir(valeur, u1, u2)
    nom_u1 = resoudre(u1)[1]
    nom_u2 = resoudre(u2)[1]
    return f"{forme(valeur)} {u1} ({nom_u1}) = {resultat} {u2} ({nom_u2})"


def afficher_liste():
    print(gras("📐 Unités connues :"))
    for categorie in ORDRE_CATEGORIES:
        if categorie == "Température":
            print(f"\n  {categorie} : c (Celsius), f (Fahrenheit), k (Kelvin)")
            continue
        alias = sorted({nom for cat, nom, _ in UNITES.values() if cat == categorie})
        tous = {}
        for a, (cat, nom, _) in UNITES.items():
            if cat == categorie:
                tous.setdefault(nom, []).append(a)
        parties = [f"{nom} ({', '.join(sorted(alias_list))})" for nom, alias_list in tous.items()]
        print(f"\n  {categorie} : " + " ; ".join(parties))


def interactif():
    print(gras("📐 Convertisseur — choisis une catégorie"))
    for numero, categorie in enumerate(ORDRE_CATEGORIES, 1):
        print(f"  {numero}. {categorie}")
    while True:
        try:
            choix = input(cyan("\n➜ catégorie (numéro ou nom, quit pour sortir) : ")).strip()
        except (EOFError, KeyboardInterrupt):
            print("\nÀ bientôt ! 👋")
            return
        if choix.lower() in ("quit", "quitter", "q"):
            print("À bientôt ! 👋")
            return
        categorie = None
        if choix.isdigit() and 1 <= int(choix) <= len(ORDRE_CATEGORIES):
            categorie = ORDRE_CATEGORIES[int(choix) - 1]
        for connue in ORDRE_CATEGORIES:
            if choix.lower() == connue.lower():
                categorie = connue
        if categorie is None:
            print(rouge("✖ Choix invalide."))
            continue
        afficher_liste_categorie(categorie)
        while True:
            try:
                entree = input(cyan(f"➜ {categorie} — ex : 5 km en mi (vide = catégories, quit = sortir) : ")).strip()
            except (EOFError, KeyboardInterrupt):
                print("\nÀ bientôt ! 👋")
                return
            if not entree:
                break
            if entree.lower() in ("quit", "quitter", "q"):
                print("À bientôt ! 👋")
                return
            try:
                print(vert("  " + convertir_ligne(entree)))
            except ErreurConversion as erreur:
                print(rouge(f"✖ {erreur}"))


def afficher_liste_categorie(categorie: str):
    if categorie == "Température":
        print("  Unités : c (Celsius), f (Fahrenheit), k (Kelvin)")
        return
    tous = {}
    for alias, (cat, nom, _) in UNITES.items():
        if cat == categorie:
            tous.setdefault(nom, []).append(alias)
    print("  Unités : " + " ; ".join(f"{nom} ({', '.join(sorted(l))})" for nom, l in tous.items()))


def main():
    parseur = argparse.ArgumentParser(description="📐 Convertisseur d'unités")
    parseur.add_argument("expression", nargs="*", help="ex : 5 km en mi")
    parseur.add_argument("--liste", action="store_true", help="affiche toutes les unités connues")
    args = parseur.parse_args()

    if args.liste:
        afficher_liste()
        return

    if not args.expression:
        interactif()
        return

    try:
        print(vert(convertir_ligne(" ".join(args.expression))))
    except ErreurConversion as erreur:
        print(rouge(f"✖ {erreur}"))
        sys.exit(1)


if __name__ == "__main__":
    main()
