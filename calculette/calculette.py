#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
🧮 Calculette — évalue des expressions mathématiques de façon SÉCURISÉE.

Utilisation :
    python calculette.py "2 + 3 * (4 - 1)"    -> 11
    python calculette.py "sqrt(16) + pi"      -> 8
    python calculette.py                      -> mode interactif

Opérations : +  -  *  /  //  %  **  et parenthèses
Fonctions : sqrt, sin, cos, tan, ln, log, exp, abs, round, floor, ceil, min, max, pow
Constantes : pi, e, tau

Sécurité : l'expression est analysée avec le module `ast` et seules les
opérations mathématiques de la liste ci-dessus sont autorisées — aucune
instruction du système ne peut être exécutée.
Aucune dépendance : juste Python 3 !
"""

import ast
import math
import operator
import sys

# --- Couleurs du terminal ---
COULEURS_ON = sys.stdout.isatty()


def c(texte, code):
    return f"\033[{code}m{texte}\033[0m" if COULEURS_ON else texte


def vert(t):  return c(t, "32")
def rouge(t): return c(t, "31")
def cyan(t):  return c(t, "36")
def gras(t):  return c(t, "1")


class ErreurCalculette(Exception):
    """Expression refusée ou impossible à évaluer."""


OPERATIONS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod,
}

CONSTANTES = {"pi": math.pi, "e": math.e, "tau": math.tau}

FONCTIONS = {
    "sqrt": math.sqrt, "sin": math.sin, "cos": math.cos, "tan": math.tan,
    "ln": math.log, "log": math.log10, "exp": math.exp,
    "abs": abs, "round": round, "floor": math.floor, "ceil": math.ceil,
    "min": min, "max": max, "pow": pow,
}


def _puissance(a, b):
    """** avec une garde folle : 9**9**9 ferait planter la machine !"""
    if isinstance(a, int) and isinstance(b, int) and abs(b) > 10_000:
        raise ErreurCalculette("exposant trop grand (maximum 10000)")
    return a ** b


def evaluer(expression: str):
    """Évalue une expression mathématique de manière sécurisée."""
    try:
        arbre = ast.parse(expression, mode="eval")
    except SyntaxError:
        raise ErreurCalculette("je ne comprends pas cette écriture")

    def _evaluer(noeud):
        if isinstance(noeud, ast.Expression):
            return _evaluer(noeud.body)
        if isinstance(noeud, ast.Constant):
            if isinstance(noeud.value, (int, float)) and not isinstance(noeud.value, bool):
                return noeud.value
            raise ErreurCalculette("seuls les nombres sont autorisés comme valeurs")
        if isinstance(noeud, ast.BinOp) and type(noeud.op) in OPERATIONS:
            return OPERATIONS[type(noeud.op)](_evaluer(noeud.left), _evaluer(noeud.right))
        if isinstance(noeud, ast.BinOp) and isinstance(noeud.op, ast.Pow):
            return _puissance(_evaluer(noeud.left), _evaluer(noeud.right))
        if isinstance(noeud, ast.UnaryOp):
            if isinstance(noeud.op, ast.UAdd):
                return +_evaluer(noeud.operand)
            if isinstance(noeud.op, ast.USub):
                return -_evaluer(noeud.operand)
            raise ErreurCalculette("opérateur unaire non autorisé")
        if isinstance(noeud, ast.Name):
            if noeud.id in CONSTANTES:
                return CONSTANTES[noeud.id]
            raise ErreurCalculette(f"« {noeud.id} » : ni constante ni fonction connue")
        if isinstance(noeud, ast.Call):
            if (isinstance(noeud.func, ast.Name) and noeud.func.id in FONCTIONS
                    and not noeud.keywords):
                return FONCTIONS[noeud.func.id](*[_evaluer(a) for a in noeud.args])
            raise ErreurCalculette(
                "appel non autorisé (fonctions : " + ", ".join(sorted(FONCTIONS)) + ")")
        raise ErreurCalculette("cette partie de l'expression n'est pas autorisée")

    return _evaluer(arbre)


def forme(x):
    """Formate un résultat proprement (entier si possible)."""
    if isinstance(x, float):
        if math.isfinite(x) and x.is_integer() and abs(x) < 1e16:
            return str(int(x))
        return f"{x:.12g}"
    return str(x)


def calculer(expression: str) -> str:
    """Renvoie le résultat formaté (lève des exceptions en cas de problème)."""
    return forme(evaluer(expression))


AIDE = """
🧮 AIDE — Calculette

  Expression : nombres, +  -  *  /  //  %  **  et parenthèses
  Fonctions  : sqrt, sin, cos, tan, ln, log, exp, abs, round, floor, ceil, min, max, pow
  Constantes : pi, e, tau

  Exemples :
    2 + 3 * (4 - 1)      -> 11
    sqrt(16) + pi        -> 7.14159265359
    2 ** 10              -> 1024
    round(3.14159, 2)    -> 3.14
    min(3, 7) / max(3, 7)-> 0.428571428571

  « quit » pour fermer.
"""


def main():
    args = sys.argv[1:]

    def gerer_erreur(erreur):
        if isinstance(erreur, ErreurCalculette):
            print(rouge(f"✖ {erreur}"))
        elif isinstance(erreur, ZeroDivisionError):
            print(rouge("✖ Division par zéro — impossible !"))
        elif isinstance(erreur, OverflowError):
            print(rouge("✖ Le résultat est trop grand."))
        elif isinstance(erreur, ValueError):
            print(rouge(f"✖ Calcul impossible : {erreur}"))
        else:
            raise

    if args:
        expression = " ".join(args)
        try:
            print(vert(calculer(expression)))
        except (ErreurCalculette, ZeroDivisionError, OverflowError, ValueError) as erreur:
            gerer_erreur(erreur)
            sys.exit(1)
        return

    # Mode interactif
    print(gras("🧮 Calculette — tape une expression (ex : 2+3*sqrt(16)), « aide » ou « quit »"))
    while True:
        try:
            entree = input(cyan("\n➜ ")).strip()
        except (EOFError, KeyboardInterrupt):
            print("\nÀ bientôt ! 👋")
            return
        if not entree:
            continue
        if entree.lower() in ("quit", "quitter", "q"):
            print("À bientôt ! 👋")
            return
        if entree.lower() in ("aide", "help", "?"):
            print(AIDE)
            continue
        try:
            print(vert("= " + calculer(entree)))
        except (ErreurCalculette, ZeroDivisionError, OverflowError, ValueError) as erreur:
            gerer_erreur(erreur)


if __name__ == "__main__":
    main()
