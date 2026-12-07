#!/usr/bin/env python3
"""Génère GUIDE.md à partir des notices affichées dans les applications."""

import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[1]
if str(RACINE) not in sys.path:
    sys.path.insert(0, str(RACINE))

from interfaces.aide import GUIDES  # noqa: E402
from interfaces.noyau import charger_catalogue  # noqa: E402

ICONES = {
    "calculette": "🧮",
    "chrono": "⏱️",
    "compare": "🔎",
    "convertisseur": "📐",
    "dates": "📅",
    "depenses": "💶",
    "depotscore": "🩺",
    "des": "🎲",
    "doublons": "🔍",
    "encodeur": "🔗",
    "garcon-runner": "🏃",
    "hachage": "🔑",
    "minitodo": "📝",
    "morse": "📯",
    "mots": "📝",
    "mots-de-passe": "🔐",
    "poids-dossiers": "📏",
    "pomodoro": "⏱️",
    "renomme": "🏷️",
    "sauvegarde": "🗃️",
    "shortaction": "⌨️",
    "sillage": "🌊",
    "tri-fichiers": "🗂️",
}

NOMS_AFFICHES = {
    "minitodo": "Mini To-Do",
    "mots-de-passe": "Mots de passe",
    "poids-dossiers": "Poids-dossiers",
    "garcon-runner": "Petit Garçon Runner",
    "tri-fichiers": "Tri-fichiers",
}


def main() -> None:
    lignes = [
        "# 🧰 Atelier — le guide des 23 applications",
        "",
        "Bienvenue dans **Atelier**. Chaque programme possède sa propre fenêtre "
        "graphique, son icône et un bouton **Guide** ou **Comment ça marche ?**. "
        "Aucune commande de terminal n’est demandée pour utiliser les applications.",
        "",
        "## Installation",
        "",
        "- **Windows** : télécharge le fichier `<Application>1.0.exe` dans la "
        "[release Atelier 1.0](https://github.com/Victoiry/Projet/releases/tag/programmes-v1.0), "
        "puis double-clique dessus.",
        "- **macOS** : télécharge le fichier `<Application>1.0.pkg`. Le paquet est "
        "**universel** (Mac Intel et Apple Silicon) et installe l’application dans "
        "**Applications**.",
        "- Au premier lancement sur macOS, si un avertissement apparaît : clic droit "
        "sur l’application → **Ouvrir** → **Ouvrir**.",
        "",
        "Les fichiers de version inclus dans chaque dossier du dépôt portent aussi "
        "le nom `<Application>1.0`.",
        "",
        "## Les applications en bref",
        "",
        "| Application | À quoi elle sert |",
        "|---|---|",
    ]
    programmes = charger_catalogue()["programmes"]
    for programme in programmes:
        identifiant = programme["id"]
        nom = NOMS_AFFICHES.get(identifiant, programme["nom"])
        lignes.append(
            f"| {ICONES[identifiant]} **{nom}** | {GUIDES[identifiant]['resume']} |"
        )

    lignes += ["", "---", "", "## Mode d’emploi détaillé", ""]
    for programme in programmes:
        identifiant = programme["id"]
        notice = GUIDES[identifiant]
        nom = NOMS_AFFICHES.get(identifiant, programme["nom"])
        lignes += [f"### {ICONES[identifiant]} {nom}", "", notice["resume"], ""]
        lignes.append("**Dans la fenêtre :**")
        lignes.append("")
        for numero, etape in enumerate(notice["etapes"], 1):
            lignes.append(f"{numero}. {etape}")
        if notice.get("exemple"):
            lignes += ["", f"**Exemple :** `{notice['exemple']}`"]
        if notice.get("astuce"):
            lignes += ["", f"**À retenir :** {notice['astuce']}"]
        lignes.append("")

    lignes += [
        "---",
        "",
        "Les applications sont indépendantes : tu peux installer uniquement celles "
        "dont tu as besoin. Les fichiers `.exe` et `.pkg` sont déjà compilés ; il "
        "n’est pas nécessaire d’installer Python.",
        "",
    ]
    (RACINE / "GUIDE.md").write_text("\n".join(lignes), encoding="utf-8")
    print(f"✓ GUIDE.md — {len(programmes)} applications documentées")


if __name__ == "__main__":
    main()
