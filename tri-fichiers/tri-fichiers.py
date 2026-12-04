#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
🗂️ Tri-fichiers — range automatiquement un dossier par type de fichier.

Utilisation :
    python tri-fichiers.py ~/Téléchargements              -> SIMULATION (rien n'est bougé)
    python tri-fichiers.py ~/Téléchargements --appliquer  -> déplace vraiment les fichiers
    python tri-fichiers.py . --appliquer

Crée des sous-dossiers par catégorie :
    Images · Documents · Vidéos · Musiques · Archives · Code · Exécutables · Autres

Règles de sécurité :
    - seuls les FICHIERS du dossier choisi sont triés (jamais les sous-dossiers)
    - les fichiers cachés (commençant par .) sont ignorés
    - en cas de nom déjà pris, un numéro est ajouté : photo(1).jpg
    - par défaut : simulation. Il faut --appliquer pour déplacer.
"""

import argparse
import shutil
import sys
from pathlib import Path

CATEGORIES = {
    "Images": {".jpg", ".jpeg", ".png", ".gif", ".webp", ".heic", ".bmp", ".svg",
               ".tif", ".tiff", ".ico", ".avif", ".psd", ".raw"},
    "Documents": {".pdf", ".doc", ".docx", ".odt", ".rtf", ".txt", ".md", ".csv",
                  ".xls", ".xlsx", ".ods", ".ppt", ".pptx", ".odp", ".epub", ".mobi"},
    "Vidéos": {".mp4", ".mov", ".avi", ".mkv", ".webm", ".m4v", ".mpg", ".mpeg", ".wmv", ".flv"},
    "Musiques": {".mp3", ".wav", ".flac", ".aac", ".ogg", ".oga", ".m4a", ".wma",
                 ".aiff", ".aif", ".opus", ".mid", ".midi"},
    "Archives": {".zip", ".rar", ".7z", ".tar", ".gz", ".bz2", ".xz", ".zst",
                 ".iso", ".dmg", ".pkg"},
    "Code": {".py", ".js", ".ts", ".jsx", ".tsx", ".html", ".htm", ".css", ".scss",
             ".java", ".c", ".cpp", ".h", ".hpp", ".cs", ".go", ".rs", ".rb", ".php",
             ".sh", ".bash", ".zsh", ".sql", ".json", ".xml", ".yml", ".yaml", ".toml",
             ".ini", ".ipynb", ".lua", ".r", ".pl"},
    "Exécutables": {".exe", ".msi", ".apk", ".deb", ".rpm", ".bat", ".cmd", ".ps1", ".appimage"},
}
AUTRE = "Autres"


def categorie_de(fichier: Path) -> str:
    """Renvoie la catégorie d'un fichier d'après son extension."""
    extension = fichier.suffix.lower()
    for categorie, extensions in CATEGORIES.items():
        if extension in extensions:
            return categorie
    return AUTRE


def destination_libre(dossier: Path, nom: str) -> Path:
    """Renvoie un chemin libre dans `dossier` (ajoute (1), (2)… si le nom est pris)."""
    cible = dossier / nom
    if not cible.exists():
        return cible
    racine, extension = Path(nom).stem, Path(nom).suffix
    for numero in range(1, 10000):
        cible = dossier / f"{racine}({numero}){extension}"
        if not cible.exists():
            return cible
    raise RuntimeError(f"impossible de trouver une place pour {nom}")


def main():
    parseur = argparse.ArgumentParser(description="🗂️ Trie un dossier par type de fichier")
    parseur.add_argument("dossier", help="le dossier à ranger (ex : ~/Téléchargements)")
    parseur.add_argument("--appliquer", action="store_true",
                         help="déplace vraiment les fichiers (sinon : simulation)")
    args = parseur.parse_args()

    dossier = Path(args.dossier).expanduser().resolve()
    if not dossier.is_dir():
        print(f"✖ Dossier introuvable : {dossier}")
        sys.exit(1)

    moi = Path(__file__).resolve()
    a_trier = sorted(
        fichier for fichier in dossier.iterdir()
        if fichier.is_file() and not fichier.name.startswith(".") and fichier.resolve() != moi
    )

    if not a_trier:
        print("🎉 Rien à trier — ce dossier ne contient que des dossiers ou des fichiers cachés.")
        return

    # Regrouper par catégorie
    par_categorie = {}
    for fichier in a_trier:
        par_categorie.setdefault(categorie_de(fichier), []).append(fichier)

    if args.appliquer:
        print(f"📂 {dossier}")
    else:
        print(f"📂 {dossier}  —  SIMULATION (rien ne sera bougé)")

    for categorie in list(CATEGORIES) + [AUTRE]:
        fichiers = par_categorie.get(categorie)
        if not fichiers:
            continue
        print(f"\n🗂️  {categorie} ({len(fichiers)})")
        for fichier in fichiers:
            print(f"   {fichier.name}")

    total = len(a_trier)
    if not args.appliquer:
        print(f"\n👆 {total} fichier(s) seraient triés. Relance avec --appliquer pour déplacer.")
        return

    bouges = 0
    for categorie, fichiers in par_categorie.items():
        dossier_cible = dossier / categorie
        dossier_cible.mkdir(exist_ok=True)
        for fichier in fichiers:
            try:
                shutil.move(str(fichier), str(destination_libre(dossier_cible, fichier.name)))
                bouges += 1
            except (OSError, RuntimeError) as erreur:
                print(f"✖ {fichier.name} : {erreur}")
    print(f"\n✅ {bouges}/{total} fichier(s) rangé(s) dans des sous-dossiers de {dossier.name}/.")


if __name__ == "__main__":
    main()
