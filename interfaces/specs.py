"""Description des formulaires graphiques de chaque programme."""

from __future__ import annotations

from pathlib import Path

DESCRIPTIONS = {
    "calculette": "Calculs mathématiques sûrs, sans passer par le terminal.",
    "chrono": "Un chronomètre persistant avec tours et temps intermédiaires.",
    "compare": "Compare deux fichiers texte et visualise leurs différences.",
    "convertisseur": "Convertit longueurs, masses, températures, données et vitesses.",
    "dates": "Différences, âge, comptes à rebours et calculs de dates.",
    "depenses": "Note et consulte tes dépenses en toute simplicité.",
    "depotscore": "Audite un dépôt GitHub et affiche son score de qualité.",
    "des": "Dés, pile ou face et tirages au sort.",
    "doublons": "Retrouve les fichiers identiques sans jamais les supprimer.",
    "encodeur": "Encode et décode du Base64 ou des URL.",
    "hachage": "Calcule les empreintes MD5, SHA-1, SHA-256 et SHA-512.",
    "minitodo": "Gère ta liste de tâches.",
    "morse": "Convertit un texte en Morse et inversement.",
    "mots": "Compte mots, caractères, lignes et estime le temps de lecture.",
    "mots-de-passe": "Génère des mots de passe robustes et personnalisés.",
    "poids-dossiers": "Visualise ce qui occupe l’espace disque.",
    "pomodoro": "Lance une session de concentration avec pauses.",
    "renomme": "Renomme des fichiers en masse avec simulation préalable.",
    "sauvegarde": "Crée une archive ZIP de sauvegarde.",
    "tri-fichiers": "Range un dossier par catégorie, avec simulation par défaut.",
}


def _champ(identifiant, label, type="texte", defaut="", **extra):
    return {"id": identifiant, "label": label, "type": type, "defaut": defaut, **extra}


SPECS = {
    "calculette": {
        "champs": [_champ("expression", "Expression", defaut="2 + 3 * (4 - 1)")],
    },
    "chrono": {
        "champs": [_champ("action", "Action", "choix", "demarrer",
                          options=["demarrer", "tour", "statut", "arret", "reset"])],
    },
    "compare": {
        "champs": [
            _champ("fichier1", "Premier fichier", "fichier"),
            _champ("fichier2", "Second fichier", "fichier"),
            _champ("contexte", "Lignes de contexte", defaut="3"),
        ],
    },
    "convertisseur": {
        "champs": [_champ("expression", "Conversion", defaut="5 km en mi")],
    },
    "dates": {
        "champs": [
            _champ("action", "Opération", "choix", "maintenant",
                   options=["maintenant", "difference", "age", "rebours", "ajout"]),
            _champ("parametres", "Paramètres", defaut=""),
        ],
    },
    "depenses": {
        "champs": [
            _champ("action", "Action", "choix", "liste",
                   options=["liste", "ajouter", "total", "supprimer", "aide"]),
            _champ("parametres", "Paramètres (ex. 12,50 courses)", defaut=""),
        ],
    },
    "depotscore": {
        "champs": [
            _champ("cible", "Dépôt ou compte GitHub", defaut="Victoiry"),
            _champ("format", "Format", "choix", "texte",
                   options=["texte", "json", "markdown"]),
            _champ("plateforme", "Plateforme", "choix", "auto",
                   options=["auto", "windows", "macos", "linux", "source"]),
            _champ("details", "Afficher les détails", "case", False),
            _champ("sans_couleur", "Désactiver les couleurs", "case", True),
        ],
    },
    "des": {
        "champs": [_champ("parametres", "Tirage", defaut="2d6+3")],
    },
    "doublons": {
        "champs": [
            _champ("dossier", "Dossier à analyser", "dossier", "~"),
            _champ("pas_profond", "Ne pas analyser les sous-dossiers", "case", False),
            _champ("minimum", "Taille minimale en octets", defaut="0"),
        ],
    },
    "encodeur": {
        "champs": [
            _champ("type", "Encodage", "choix", "b64", options=["b64", "url"]),
            _champ("action", "Action", "choix", "enc", options=["enc", "dec"]),
            _champ("texte", "Texte", "zone", "Bonjour"),
        ],
    },
    "hachage": {
        "champs": [
            _champ("texte", "Texte à hacher", defaut="bonjour"),
            _champ("fichier", "Ou fichier", "fichier", ""),
            _champ("algo", "Algorithme", "choix", "tous",
                   options=["tous", "md5", "sha1", "sha256", "sha512"]),
        ],
    },
    "minitodo": {
        "champs": [
            _champ("action", "Action", "choix", "liste",
                   options=["liste", "ajouter", "finir", "supprimer", "tout-fini", "aide"]),
            _champ("parametres", "Tâche ou numéro", defaut=""),
        ],
    },
    "morse": {
        "champs": [_champ("texte", "Texte ou code Morse", "zone", "SOS")],
    },
    "mots": {
        "champs": [
            _champ("texte", "Texte à analyser", "zone", "Bonjour le monde."),
            _champ("mots_cles", "Afficher les mots-clés", "case", False),
        ],
    },
    "mots-de-passe": {
        "champs": [
            _champ("longueur", "Longueur", defaut="20"),
            _champ("nombre", "Nombre", defaut="3"),
            _champ("sans_symboles", "Sans symboles", "case", False),
            _champ("sans_chiffres", "Sans chiffres", "case", False),
            _champ("sans_majuscules", "Sans majuscules", "case", False),
        ],
    },
    "poids-dossiers": {
        "champs": [
            _champ("dossier", "Dossier à analyser", "dossier", "~"),
            _champ("profond", "Profondeur", defaut="2"),
            _champ("top", "Nombre de résultats", defaut="10"),
        ],
    },
    "pomodoro": {
        "champs": [
            _champ("travail", "Concentration (minutes)", defaut="25"),
            _champ("pause", "Pause (minutes)", defaut="5"),
            _champ("cycles", "Cycles", defaut="4"),
            _champ("silencieux", "Mode silencieux", "case", True),
        ],
    },
    "renomme": {
        "champs": [
            _champ("dossier", "Dossier", "dossier", "~"),
            _champ("mode", "Mode", "choix", "numeroter", options=["trouver", "numeroter"]),
            _champ("trouver", "Texte à trouver", defaut=""),
            _champ("remplacer", "Remplacer par", defaut=""),
            _champ("prefixe", "Préfixe de numérotation", defaut="fichier"),
            _champ("appliquer", "Appliquer réellement", "case", False),
        ],
    },
    "sauvegarde": {
        "champs": [
            _champ("dossier", "Dossier à sauvegarder", "dossier", "~/Documents"),
            _champ("destination", "Dossier de destination (optionnel)", "dossier", ""),
            _champ("liste", "Lister les sauvegardes", "case", False),
        ],
    },
    "tri-fichiers": {
        "champs": [
            _champ("dossier", "Dossier à ranger", "dossier", "~"),
            _champ("appliquer", "Appliquer réellement", "case", False),
        ],
    },
}


def _chemin(valeur: str) -> str:
    return str(Path(valeur).expanduser()) if valeur else ""


def construire(projet: str, v: dict) -> list[str]:
    """Transforme les valeurs du formulaire en arguments du moteur."""
    if projet == "calculette":
        return [v["expression"]]
    if projet == "chrono":
        return [v["action"]]
    if projet == "compare":
        args = [v["fichier1"], v["fichier2"]]
        if v.get("contexte"):
            args += ["--contexte", str(v["contexte"])]
        return args
    if projet == "convertisseur":
        return v["expression"].split()
    if projet == "dates":
        return [v["action"], *decouper(v.get("parametres", ""))]
    if projet == "depenses":
        return [v["action"], *decouper(v.get("parametres", ""))]
    if projet == "depotscore":
        args = [v["cible"], "--format", v["format"], "--plateforme", v["plateforme"]]
        if v.get("details"):
            args.append("--details")
        if v.get("sans_couleur"):
            args.append("--sans-couleur")
        return args
    if projet == "des":
        return decouper(v.get("parametres", ""))
    if projet == "doublons":
        args = [_chemin(v["dossier"])]
        if v.get("pas_profond"):
            args.append("--pas-profond")
        if v.get("minimum"):
            args += ["--min", str(v["minimum"])]
        return args
    if projet == "encodeur":
        return [v["type"], v["action"], v["texte"]]
    if projet == "hachage":
        if v.get("fichier"):
            return [v["fichier"], "--algo", v["algo"]]
        return ["--texte", v["texte"], "--algo", v["algo"]]
    if projet == "minitodo":
        return [v["action"], *decouper(v.get("parametres", ""))]
    if projet == "morse":
        return [v["texte"]]
    if projet == "mots":
        args = [v["texte"]]
        if v.get("mots_cles"):
            args.append("--mots-cles")
        return args
    if projet == "mots-de-passe":
        args = ["--longueur", str(v["longueur"]), "--nombre", str(v["nombre"])]
        for identifiant, option in (
            ("sans_symboles", "--sans-symboles"),
            ("sans_chiffres", "--sans-chiffres"),
            ("sans_majuscules", "--sans-majuscules"),
        ):
            if v.get(identifiant):
                args.append(option)
        return args
    if projet == "poids-dossiers":
        return [_chemin(v["dossier"]), "--profond", str(v["profond"]), "--top", str(v["top"])]
    if projet == "pomodoro":
        args = [
            "--travail", str(v["travail"]),
            "--pause", str(v["pause"]),
            "--cycles", str(v["cycles"]),
        ]
        if v.get("silencieux"):
            args.append("--silencieux")
        return args
    if projet == "renomme":
        args = [_chemin(v["dossier"])]
        if v["mode"] == "numeroter":
            args += ["--numeroter", v["prefixe"]]
        else:
            if v.get("trouver"):
                args += ["--trouver", v["trouver"]]
            if v.get("remplacer"):
                args += ["--remplacer", v["remplacer"]]
        if v.get("appliquer"):
            args.append("--appliquer")
        return args
    if projet == "sauvegarde":
        args = [_chemin(v["dossier"])]
        if v.get("destination"):
            args += ["--vers", _chemin(v["destination"])]
        if v.get("liste"):
            args.append("--liste")
        return args
    if projet == "tri-fichiers":
        args = [_chemin(v["dossier"])]
        if v.get("appliquer"):
            args.append("--appliquer")
        return args
    raise ValueError(f"Interface sans constructeur d'arguments : {projet}")


def decouper(texte: str) -> list[str]:
    from interfaces.noyau import decouper as _decouper
    return _decouper(texte)
