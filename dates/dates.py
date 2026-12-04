#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
📅 Dates — le calculateur de dates toujours pratique.

Utilisation :
    python dates.py difference 25/12/2026 01/01/2027   -> jours entre deux dates
    python dates.py age 15/06/1990                     -> âge exact
    python dates.py rebours 25/12/2026 "Noël"          -> compte à rebours d'un évènement
    python dates.py ajout 04/12/2026 +100j             -> la date après ajout
    python dates.py ajout 04/12/2026 -3sem             -> la date avant retrait
    python dates.py maintenant                         -> aujourd'hui, n° de semaine

Formats acceptés : 25/12/2026, 25/12/26, 2026-12-25, 25.12.2026,
« aujourd'hui », « demain », « hier ».
Unités pour « ajout » : j (jours), sem (semaines), mois, ans.
Aucune dépendance : juste Python 3 !
"""

import calendar
import re
import sys
from datetime import date, datetime, timedelta

# --- Couleurs du terminal ---
COULEURS_ON = sys.stdout.isatty()


def c(texte, code):
    return f"\033[{code}m{texte}\033[0m" if COULEURS_ON else texte


def vert(t):  return c(t, "32")
def rouge(t): return c(t, "31")
def cyan(t):  return c(t, "36")
def gras(t):  return c(t, "1")


MOIS_FR = ("janvier", "février", "mars", "avril", "mai", "juin", "juillet",
           "août", "septembre", "octobre", "novembre", "décembre")
JOURS_FR = ("lundi", "mardi", "mercredi", "jeudi", "vendredi", "samedi", "dimanche")

AIDE = """
📅 AIDE — Dates

  difference <d1> <d2>        nombre de jours entre deux dates
  age <date de naissance>     âge exact (+ anniversaire prochain)
  rebours <date> ["nom"]      compte à rebours d'un évènement
  ajout <date> <±quantité>    ex : +100j, -3sem, +2mois, +1ans
  maintenant                  aujourd'hui + n° de semaine

  Formats : 25/12/2026, 2026-12-25, 25.12.2026, demain, hier, aujourd'hui…
"""


def parser_date(texte: str):
    """Analyse une date dans plusieurs formats. Renvoie None si impossible."""
    texte = texte.strip().strip('"').strip("'")
    special = texte.lower()
    aujourdhui = date.today()
    if special in ("aujourd'hui", "aujourdhui", "maintenant", "today"):
        return aujourdhui
    if special == "demain":
        return aujourdhui + timedelta(days=1)
    if special == "hier":
        return aujourdhui - timedelta(days=1)
    for format in ("%d/%m/%Y", "%d/%m/%y", "%Y-%m-%d", "%d-%m-%Y", "%d.%m.%Y"):
        try:
            return datetime.strptime(texte, format).date()
        except ValueError:
            pass
    return None


def lire_date(argument, nom="date"):
    resultat = parser_date(argument)
    if resultat is None:
        print(rouge(f"✖ Date « {argument} » non comprise ({nom})."))
        print("  Formats acceptés : 25/12/2026, 2026-12-25, demain, hier, aujourd'hui…")
        sys.exit(1)
    return resultat


def formater(d: date) -> str:
    """25/12/2026 -> vendredi 25 décembre 2026."""
    return f"{JOURS_FR[d.weekday()]} {d.day} {MOIS_FR[d.month - 1]} {d.year}"


def ajouter_mois(d: date, nb: int) -> date:
    """Ajoute des mois en respectant la fin du mois (31/01 + 1 mois -> 28/02)."""
    total = d.month - 1 + nb
    annee = d.year + total // 12
    mois = total % 12 + 1
    return date(annee, mois, min(d.day, calendar.monthrange(annee, mois)[1]))


def ajouter_ans(d: date, nb: int) -> date:
    annee = d.year + nb
    return date(annee, d.month, min(d.day, calendar.monthrange(annee, d.month)[1]))


def commande_difference(dates):
    if len(dates) != 2:
        print(rouge("✖ Usage : difference <date1> <date2>"))
        sys.exit(1)
    d1, d2 = lire_date(dates[0]), lire_date(dates[1])
    delta = abs((d2 - d1).days)
    semaines, jours = divmod(delta, 7)
    debut, fin = (d1, d2) if d1 <= d2 else (d2, d1)
    print(gras(f"📅 Du {formater(debut)} au {formater(fin)} :"))
    print(f"   {gras(str(delta))} jours")
    if semaines:
        print(f"   soit {semaines} semaine(s) et {jours} jour(s)")
    if delta >= 60:
        print(f"   ≈ {delta / 30.44:.1f} mois".replace(".", ","))


def commande_age(dates):
    if not dates:
        print(rouge("✖ Usage : age <date de naissance>"))
        sys.exit(1)
    ddn = lire_date(dates[0], "date de naissance")
    aujourdhui = date.today()
    if ddn > aujourdhui:
        print(rouge("✖ Cette date est dans le futur…"))
        sys.exit(1)

    # Âge exact (années, mois, jours) avec emprunt de jours au mois précédent
    ans = aujourdhui.year - ddn.year
    mois = aujourdhui.month - ddn.month
    jours = aujourdhui.day - ddn.day
    if jours < 0:
        mois -= 1
        mois_precedent = aujourdhui.month - 1 or 12
        annee_precedent = aujourdhui.year if aujourdhui.month > 1 else aujourdhui.year - 1
        jours += calendar.monthrange(annee_precedent, mois_precedent)[1]
    if mois < 0:
        ans -= 1
        mois += 12

    vecus = (aujourdhui - ddn).days
    print(gras(f"🎂 Né(e) le : {formater(ddn)}"))
    print(f"   Âge exact : {gras(f'{ans} ans, {mois} mois et {jours} jours')}")
    print(f"   soit {vecus} jours vécus")

    # Prochain anniversaire (29 février géré)
    def meme_date(annee):
        try:
            return date(annee, ddn.month, ddn.day)
        except ValueError:  # 29 février dans une année non bissextile
            return date(annee, 3, 1)

    prochain = meme_date(aujourdhui.year)
    if prochain < aujourdhui:
        prochain = meme_date(aujourdhui.year + 1)
    reste = (prochain - aujourdhui).days
    if reste == 0:
        print(vert("   🎉 Joyeux anniversaire !"))
    else:
        print(f"   🎈 Prochain anniversaire dans {reste} jour(s) ({formater(prochain)})")


MOTIF_AJOUT = re.compile(
    r"^([+-]?)(\d+)\s*(j|jours?|sem|semaines?|mois|ans?|an(es)?|ann(eée|ée)s?)$",
    re.IGNORECASE,
)


def commande_ajout(dates):
    if len(dates) != 2:
        print(rouge("✖ Usage : ajout <date> <+/-quantité><unité>   (ex : +100j, -3sem, +2mois)"))
        sys.exit(1)
    d = lire_date(dates[0])
    match = MOTIF_AJOUT.match(dates[1].strip())
    if not match:
        print(rouge(f"✖ « {dates[1]} » non compris. Exemples : +100j, -3sem, +2mois, +1ans"))
        sys.exit(1)
    signe, nombre, unite = match.group(1), int(match.group(2)), match.group(3).lower()
    if signe == "-":
        nombre = -nombre

    if unite.startswith("j"):
        resultat = d + timedelta(days=nombre)
    elif unite.startswith("sem"):
        resultat = d + timedelta(weeks=nombre)
    elif unite == "mois":
        resultat = ajouter_mois(d, nombre)
    else:
        resultat = ajouter_ans(d, nombre)

    ecart = (resultat - d).days
    quand = f"dans {ecart} jour(s)" if ecart >= 0 else f"il y a {-ecart} jour(s)"
    print(gras(f"📅 {formater(d)}   {dates[1]}"))
    print(f"   ➜ {formater(resultat)}  ({quand})")


def commande_rebours(dates):
    if not dates:
        print(rouge("✖ Usage : rebours <date> [\"nom de l'évènement\"]"))
        sys.exit(1)
    evenement = lire_date(dates[0])
    nom = " ".join(dates[1:]).strip().strip('"') or "l'évènement"
    reste = (evenement - date.today()).days
    if reste > 0:
        semaines, jours = divmod(reste, 7)
        detail = f" ({semaines} semaine(s) {jours} jour(s))" if semaines else ""
        print(gras(f"🎉 {nom} : plus que {reste} jour(s){detail} !"))
        print(f"   📆 {formater(evenement)}")
    elif reste == 0:
        print(vert(f"🎊 {nom} est AUJOURD'HUI ! 🎊"))
    else:
        print(cyan(f"⏳ {nom} : c'était il y a {-reste} jour(s) ({formater(evenement)})."))


def commande_maintenant(_):
    aujourdhui = date.today()
    semaine = aujourdhui.isocalendar()[1]
    jour_annee = aujourdhui.timetuple().tm_yday
    fin_annee = date(aujourdhui.year, 12, 31)
    print(gras(f"📅 {formater(aujourdhui)}"))
    print(f"   Semaine {semaine} — jour {jour_annee} de l'année")
    print(f"   Encor {(fin_annee - aujourdhui).days} jour(s) avant la fin de l'année 🎄")


def main():
    args = sys.argv[1:]
    if not args or args[0].lower() in ("aide", "help", "--help", "-h"):
        print(AIDE)
        return
    commande = args[0].lower()
    reste = args[1:]
    if commande == "difference":
        commande_difference(reste)
    elif commande == "age":
        commande_age(reste)
    elif commande in ("rebours", "compte-a-rebours"):
        commande_rebours(reste)
    elif commande in ("ajout", "ajouter"):
        commande_ajout(reste)
    elif commande in ("maintenant", "aujourdhui", "today"):
        commande_maintenant(reste)
    else:
        print(rouge(f"✖ Commande inconnue : « {commande} »."))
        print(AIDE)
        sys.exit(1)


if __name__ == "__main__":
    main()
