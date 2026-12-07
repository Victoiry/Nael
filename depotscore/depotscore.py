#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""🩺 DepotScore — vérifie la complétude de dépôts GitHub.

Pour chaque dépôt, l'outil attribue un score sur 100, explique à quoi il sert,
signale ce qui manque et donne un lien de téléchargement (release ou code
source). Il fonctionne avec la bibliothèque standard de Python, sans
installation.

Exemples :
    python depotscore.py Victoiry                  # tous les dépôts publics
    python depotscore.py Victoiry/Projet             # un seul dépôt
    python depotscore.py --moi --format markdown -o rapport.md
    python depotscore.py --moi --details           # tous les critères
"""

import argparse
import base64
import json
import os
import re
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

__version__ = "1.0.0"

API = "https://api.github.com"
URL_GITHUB = "https://github.com"
NOM_OUTIL = "DepotScore"
REGEX_NOM = re.compile(r"^[A-Za-z0-9_.-]+$")


class ErreurDepotScore(Exception):
    """Erreur attendue, affichée proprement à l'utilisateur."""


# ---------------------------------------------------------------------------
# Cibles et client GitHub
# ---------------------------------------------------------------------------


def normaliser_cible(brut: str) -> Tuple[str, str]:
    """Transforme une saisie en ('depot', 'proprietaire/nom') ou ('compte', nom)."""
    texte = brut.strip()
    if not texte:
        raise ValueError("cible vide")
    if texte.startswith(("http://", "https://")):
        analyse = urllib.parse.urlparse(texte)
        if analyse.netloc.lower() not in {"github.com", "www.github.com"}:
            raise ValueError("l'URL doit être une URL github.com")
        morceaux = [m for m in analyse.path.split("/") if m]
    else:
        morceaux = [m for m in texte.split("/") if m]
    if not morceaux:
        raise ValueError("cible GitHub invalide")
    if len(morceaux) == 1:
        nom = morceaux[0]
        if not REGEX_NOM.match(nom):
            raise ValueError(f"nom de compte invalide : {nom}")
        return "compte", nom
    proprietaire, depot = morceaux[0], morceaux[1]
    if depot.endswith(".git"):
        depot = depot[:-4]
    if not REGEX_NOM.match(proprietaire) or not REGEX_NOM.match(depot):
        raise ValueError(f"dépôt invalide : {texte}")
    return "depot", f"{proprietaire}/{depot}"


def trouver_jeton() -> Optional[str]:
    """Jeton depuis l'environnement ou `gh auth token`, sans jamais l'afficher."""
    for variable in ("GITHUB_TOKEN", "GH_TOKEN"):
        jeton = os.environ.get(variable, "").strip()
        if jeton:
            return jeton
    if shutil.which("gh"):
        try:
            resultat = subprocess.run(
                ["gh", "auth", "token"],
                capture_output=True, text=True, timeout=8, check=False,
            )
            if resultat.returncode == 0 and resultat.stdout.strip():
                return resultat.stdout.strip()
        except (OSError, subprocess.SubprocessError):
            pass
    return None


def _lien_suivant(entete_link: str) -> Optional[str]:
    for morceau in entete_link.split(","):
        parties = morceau.split(";")
        if len(parties) < 2:
            continue
        if any(p.strip() == 'rel="next"' for p in parties[1:]):
            url = parties[0].strip().strip("<>")
            if url.startswith(API + "/"):
                return url
    return None


class ClientGitHub:
    """Petit client de l'API REST GitHub (timeouts, erreurs et pagination)."""

    def __init__(self, jeton: Optional[str] = None, timeout: int = 20):
        self.jeton = jeton
        self.timeout = timeout

    def _entetes(self) -> Dict[str, str]:
        entetes = {
            "Accept": "application/vnd.github+json",
            "User-Agent": f"{NOM_OUTIL}/{__version__}",
            "X-GitHub-Api-Version": "2022-11-28",
        }
        if self.jeton:
            entetes["Authorization"] = f"Bearer {self.jeton}"
        return entetes

    def requete(self, url: str, facultatif: bool = False) -> Tuple[Optional[object], object]:
        if not url.startswith(API + "/"):
            raise ErreurDepotScore("URL d'API non autorisée.")
        derniere_erreur = ""
        for tentative in range(3):
            requete = urllib.request.Request(url, headers=self._entetes())
            try:
                with urllib.request.urlopen(requete, timeout=self.timeout) as reponse:
                    return json.loads(reponse.read().decode("utf-8")), reponse.headers
            except urllib.error.HTTPError as erreur:
                if erreur.code == 404 and facultatif:
                    return None, erreur.headers
                if erreur.code in (500, 502, 503, 504) and tentative < 2:
                    time.sleep(0.6 * (tentative + 1))
                    continue
                restant = erreur.headers.get("X-RateLimit-Remaining", "")
                if erreur.code in (403, 429) and restant == "0":
                    reset = erreur.headers.get("X-RateLimit-Reset", "")
                    moment = ""
                    if reset.isdigit():
                        moment = datetime.fromtimestamp(
                            int(reset), timezone.utc
                        ).astimezone().strftime(" à %H:%M")
                    raise ErreurDepotScore(
                        "quota de l'API GitHub épuisé"
                        f"{moment}. Connectez-vous avec `gh auth login` ou "
                        "définissez GITHUB_TOKEN pour augmenter la limite."
                    ) from None
                if erreur.code == 401:
                    raise ErreurDepotScore(
                        "authentification GitHub refusée : vérifiez votre session "
                        "`gh auth login` ou votre variable GITHUB_TOKEN."
                    ) from None
                if erreur.code == 404:
                    raise ErreurDepotScore(
                        "dépôt introuvable (ou privé sans authentification)."
                    ) from None
                if erreur.code == 409:
                    # dépôt vide : les appels facultatifs sont déjà interceptés
                    return None, erreur.headers
                detail = ""
                try:
                    contenu = json.loads(erreur.read().decode("utf-8"))
                    detail = str(contenu.get("message", ""))[:180]
                except (ValueError, UnicodeDecodeError):
                    pass
                derniere_erreur = f"HTTP {erreur.code}" + (f" : {detail}" if detail else "")
                if erreur.code < 500:
                    break
            except urllib.error.URLError as erreur:
                derniere_erreur = f"réseau indisponible ({erreur.reason})"
                if tentative < 2:
                    time.sleep(0.6 * (tentative + 1))
                    continue
        raise ErreurDepotScore(f"impossible de contacter GitHub ({derniere_erreur}).")

    def json(self, url: str, facultatif: bool = False) -> Optional[object]:
        return self.requete(url, facultatif=facultatif)[0]

    def paginer(self, url: str) -> List[dict]:
        resultats: List[dict] = []
        while url:
            donnees, entetes = self.requete(url)
            if not isinstance(donnees, list):
                break
            resultats.extend(d for d in donnees if isinstance(d, dict))
            lien = entetes.get("Link", "") if hasattr(entetes, "get") else ""
            url = _lien_suivant(lien) if lien else None
        return resultats

    def utilisateur(self) -> Optional[str]:
        if not self.jeton:
            return None
        donnees = self.json(f"{API}/user")
        if isinstance(donnees, dict):
            return donnees.get("login")
        return None

    def depots_du_compte(self, compte: str, limite: int = 0) -> List[dict]:
        moi = self.utilisateur()
        if moi and moi.casefold() == compte.casefold():
            url = (
                f"{API}/user/repos?affiliation=owner&visibility=all"
                "&sort=updated&per_page=100"
            )
        else:
            url = f"{API}/users/{urllib.parse.quote(compte)}/repos?type=owner&sort=updated&per_page=100"
        depots = self.paginer(url)
        if limite > 0:
            depots = depots[:limite]
        return depots

    def depot(self, nom_complet: str) -> dict:
        donnees = self.json(f"{API}/repos/{nom_complet}")
        if not isinstance(donnees, dict):
            raise ErreurDepotScore(f"réponse inattendue pour {nom_complet}.")
        return donnees

    def arbre(self, nom_complet: str, branche: str) -> List[dict]:
        if not branche:
            return []
        branche_url = urllib.parse.quote(branche, safe="")
        donnees = self.json(
            f"{API}/repos/{nom_complet}/git/trees/{branche_url}?recursive=1",
            facultatif=True,
        )
        if isinstance(donnees, dict) and isinstance(donnees.get("tree"), list):
            return [e for e in donnees["tree"] if isinstance(e, dict)]
        return []

    def readme(self, nom_complet: str) -> str:
        donnees = self.json(f"{API}/repos/{nom_complet}/readme", facultatif=True)
        if not isinstance(donnees, dict):
            return ""
        contenu = donnees.get("content", "")
        if not contenu:
            return ""
        try:
            return base64.b64decode("".join(contenu.split())).decode("utf-8", errors="replace")
        except (ValueError, TypeError):
            return ""

    def derniere_release(self, nom_complet: str) -> Optional[dict]:
        donnees = self.json(
            f"{API}/repos/{nom_complet}/releases/latest", facultatif=True
        )
        return donnees if isinstance(donnees, dict) else None


# ---------------------------------------------------------------------------
# Analyse et notation
# ---------------------------------------------------------------------------


@dataclass
class Critere:
    nom: str
    points: int
    maximum: int
    conseil: str

    @property
    def reussi(self) -> bool:
        return self.points >= self.maximum

    def vers_dict(self) -> dict:
        return {
            "nom": self.nom,
            "points": self.points,
            "maximum": self.maximum,
            "reussi": self.reussi,
            "conseil": "" if self.reussi else self.conseil,
        }


@dataclass
class Lien:
    url: str
    libelle: str
    type: str

    def vers_dict(self) -> dict:
        return {"url": self.url, "libelle": self.libelle, "type": self.type}


@dataclass
class Analyse:
    nom_complet: str
    url: str
    utilite: str
    langage: str
    licence: str
    etoiles: int
    fork: bool
    archive: bool
    activite: str
    criteres: List[Critere] = field(default_factory=list)
    telechargement: Optional[Lien] = None
    autres_liens: List[Lien] = field(default_factory=list)

    @property
    def score(self) -> int:
        return sum(c.points for c in self.criteres)

    @property
    def note(self) -> str:
        if self.score >= 90:
            return "A"
        if self.score >= 75:
            return "B"
        if self.score >= 60:
            return "C"
        if self.score >= 40:
            return "D"
        return "E"

    @property
    def manquants(self) -> List[str]:
        return [c.conseil for c in self.criteres if not c.reussi]

    def vers_dict(self) -> dict:
        return {
            "depot": self.nom_complet,
            "url": self.url,
            "a_quoi_ca_sert": self.utilite,
            "langage": self.langage,
            "licence": self.licence,
            "etoiles": self.etoiles,
            "fork": self.fork,
            "archive": self.archive,
            "derniere_activite": self.activite,
            "score": self.score,
            "note": self.note,
            "criteres": [c.vers_dict() for c in self.criteres],
            "a_completer": self.manquants,
            "telechargement": self.telechargement.vers_dict() if self.telechargement else None,
            "autres_liens": [lien.vers_dict() for lien in self.autres_liens],
        }


def _texte_lisible(markdown: str) -> str:
    """Retire les éléments Markdown pour mesurer/extraire le vrai texte."""
    texte = re.sub(r"<!--.*?-->", " ", markdown, flags=re.S)
    texte = re.sub(r"!\[[^\]]*\]\([^)]*\)", " ", texte)
    texte = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", texte)
    texte = re.sub(r"<[^>]+>", " ", texte)
    texte = re.sub(r"[`*_>#|]", " ", texte)
    texte = re.sub(r"\s+", " ", texte)
    return texte.strip()


def extraire_utilite(description: str, readme: str) -> str:
    """Donne une phrase utile : description GitHub, sinon début du README."""
    if description and description.strip():
        return _raccourcir(description.strip())
    for bloc in re.split(r"\n\s*\n", readme):
        lignes = []
        for ligne in bloc.splitlines():
            propre = ligne.strip()
            if not propre or propre.startswith(("#", "!", "[", "```", "|", "<")):
                continue
            if re.match(r"^(pip|npm|git|python|cd|yarn|brew|sudo)\s", propre):
                continue
            lignes.append(propre)
        texte = _texte_lisible(" ".join(lignes))
        if len(texte) >= 30:
            return _raccourcir(texte)
    return "Aucune description ni README exploitable : ajoutez une courte présentation."


def _raccourcir(texte: str, limite: int = 300) -> str:
    texte = re.sub(r"\s+", " ", texte).strip()
    if len(texte) <= limite:
        return texte
    coupe = texte[:limite]
    for separateur in (". ", " ! ", " ? ", " ; "):
        position = coupe.rfind(separateur)
        if position >= limite // 2:
            return coupe[: position + 1]
    return coupe.rsplit(" ", 1)[0] + "…"


def _fichiers(chemins: Sequence[dict]) -> List[str]:
    return [str(c.get("path", "")) for c in chemins if c.get("path")]


def _a_des_tests(fichiers: Sequence[str]) -> bool:
    motif_dossier = re.compile(r"(^|/)(tests?|spec|__tests__)(/|$)", re.I)
    motif_fichier = re.compile(
        r"(^|/)(test_[^/]+\.py|[^/]+_test\.py|[^/]+\.test\.[^/]+|"
        r"[^/]+\.spec\.[^/]+|test_[^/]+\.(js|ts|rb|go))$"
        r"|(^|/)test[^/]*\.(py|js|ts)$",
        re.I,
    )
    return any(motif_dossier.search(f) or motif_fichier.search(f) for f in fichiers)


def _a_une_ci(fichiers: Sequence[str]) -> bool:
    return any(
        f.lower().startswith(".github/workflows/")
        and f.lower().endswith((".yml", ".yaml"))
        for f in fichiers
    )


def _a_un_contenu(fichiers: Sequence[str]) -> bool:
    ignores = {
        "readme", "readme.md", "readme.txt", "license", "license.md",
        "license.txt", "licence", "licence.md", "copying", ".gitignore",
        ".gitattributes", ".editorconfig",
    }
    for fichier in fichiers:
        bas = fichier.rsplit("/", 1)[-1].lower()
        if bas in ignores or bas.startswith("readme."):
            continue
        if fichier.lower().startswith(".github/"):
            continue
        return True
    return False


def _a_une_licence(depot: dict, fichiers: Sequence[str]) -> bool:
    if depot.get("license"):
        return True
    return any(
        f.rsplit("/", 1)[-1].lower().startswith(("license", "licence", "copying"))
        for f in fichiers
    )


def _jours_depuis(date_iso: str, maintenant: datetime) -> Optional[int]:
    if not date_iso:
        return None
    try:
        date = datetime.fromisoformat(date_iso.replace("Z", "+00:00"))
    except ValueError:
        return None
    if date.tzinfo is None:
        date = date.replace(tzinfo=timezone.utc)
    return (maintenant - date).days


def evaluer(
    depot: dict,
    chemins: Sequence[dict],
    readme: str,
    release: Optional[dict],
    maintenant: Optional[datetime] = None,
    plateforme: str = "auto",
) -> Analyse:
    maintenant = maintenant or datetime.now(timezone.utc)
    fichiers = _fichiers(chemins)
    nom_complet = depot.get("full_name") or "?/?"
    description = str(depot.get("description") or "").strip()

    criteres = [
        Critere(
            "Présentation",
            10 if len(description) >= 20 else (5 if description else 0),
            10,
            "ajouter une description claire sur GitHub",
        ),
        Critere(
            "README",
            20 if len(_texte_lisible(readme)) >= 250 else (10 if readme.strip() else 0),
            20,
            "étoffer le README (présentation, exemples, captures)",
        ),
        Critere(
            "Licence",
            15 if _a_une_licence(depot, fichiers) else 0,
            15,
            "ajouter une licence (MIT, Apache-2.0…)",
        ),
        Critere(
            "Contenu",
            10 if _a_un_contenu(fichiers) else 0,
            10,
            "pousser le code ou les fichiers du projet (dépôt vide)",
        ),
    ]

    texte_readme = readme.lower()
    section_installation = bool(re.search(
        r"^#{1,6}\s+.*(install|setup|getting started|quickstart|démarrage|prerequis|prérequis)",
        texte_readme, re.M,
    ))
    section_usage = bool(re.search(
        r"^#{1,6}\s+.*(usage|utilisation|exemple|example|use|comment)",
        texte_readme, re.M,
    )) or "```" in readme
    criteres.append(Critere(
        "Documentation d'usage",
        (5 if section_installation else 0) + (5 if section_usage else 0),
        10,
        "documenter l'installation et l'utilisation dans le README",
    ))
    criteres.append(Critere(
        "Tests",
        10 if _a_des_tests(fichiers) else 0,
        10,
        "ajouter des tests automatisés",
    ))
    criteres.append(Critere(
        "Intégration continue",
        5 if _a_une_ci(fichiers) else 0,
        5,
        "ajouter un workflow GitHub Actions",
    ))

    assets = [a for a in (release or {}).get("assets", []) if isinstance(a, dict)]
    if release is None:
        points_release, conseil_release = 0, "publier une release téléchargeable"
    elif assets:
        points_release, conseil_release = 15, ""
    else:
        points_release, conseil_release = 10, "joindre un binaire ou une archive à la release"
    criteres.append(Critere("Release", points_release, 15, conseil_release))

    jours = _jours_depuis(str(depot.get("pushed_at") or ""), maintenant)
    if jours is None:
        points_activite = 0
    elif jours <= 365:
        points_activite = 5
    elif jours <= 730:
        points_activite = 3
    else:
        points_activite = 0
    criteres.append(Critere(
        "Maintenance",
        points_activite,
        5,
        "mettre le dépôt à jour (dernier envoi ancien ou inconnu)",
    ))

    utilite = extraire_utilite(description, readme)
    sujets = [str(s) for s in depot.get("topics") or [] if s]
    if sujets:
        utilite = f"{utilite} (thèmes : {', '.join(sujets[:4])})"
    licence = ""
    if isinstance(depot.get("license"), dict):
        licence = str(depot["license"].get("spdx_id") or depot["license"].get("name") or "")
    if not licence:
        licence = "oui" if _a_une_licence(depot, fichiers) else "non"

    analyse = Analyse(
        nom_complet=nom_complet,
        url=str(depot.get("html_url") or f"{URL_GITHUB}/{nom_complet}"),
        utilite=utilite,
        langage=str(depot.get("language") or ""),
        licence=licence,
        etoiles=int(depot.get("stargazers_count") or 0),
        fork=bool(depot.get("fork")),
        archive=bool(depot.get("archived")),
        activite=str(depot.get("pushed_at") or ""),
        criteres=criteres,
    )
    analyse.telechargement, analyse.autres_liens = choisir_telechargements(depot, release)
    return analyse


def _score_asset(nom: str, plateforme: str) -> int:
    nom = nom.lower()
    if nom.endswith((".blockmap", ".sha256", ".sha512", ".sig", ".asc", ".json", ".yml", ".yaml")):
        return -100

    def mot(motif: str) -> bool:
        return bool(re.search(rf"(^|[-. _]){motif}([-. _]|$)", nom))

    est_mac = (
        "macos" in nom or "darwin" in nom or "osx" in nom
        or mot("mac") or mot("osx")
    )
    est_windows = (
        "windows" in nom or mot("win") or mot("win32") or mot("win64")
        or nom.endswith((".exe", ".msi"))
    )
    est_linux = "linux" in nom or nom.endswith(".appimage")

    if plateforme == "windows":
        if nom.endswith((".exe", ".msi")):
            return 100
        if est_windows:
            return 70
        if est_mac or est_linux:
            return -50
        return 10 if nom.endswith(".zip") else 0
    if plateforme == "macos":
        if nom.endswith((".dmg", ".pkg")):
            return 100
        if est_mac or "universal" in nom:
            return 75
        if est_windows or est_linux:
            return -50
        return 10 if nom.endswith((".zip", ".tar.gz")) else 0
    if plateforme == "linux":
        if nom.endswith(".appimage"):
            return 100
        if nom.endswith((".deb", ".rpm")):
            return 90
        if est_linux:
            return 70
        if est_windows or est_mac:
            return -50
        return 10 if nom.endswith((".tar.gz", ".zip")) else 0
    return 0


def _plateforme_auto() -> str:
    if sys.platform.startswith("win"):
        return "windows"
    if sys.platform == "darwin":
        return "macos"
    return "linux"


def choisir_telechargements(
    depot: dict, release: Optional[dict], plateforme: str = "auto"
) -> Tuple[Optional[Lien], List[Lien]]:
    """Choisit le meilleur lien et garde les autres assets en réserve."""
    nom_complet = depot.get("full_name") or "?/?"
    if depot.get("size") == 0:
        return None, []
    if plateforme == "auto":
        plateforme = _plateforme_auto()

    if release:
        tag = str(release.get("tag_name") or release.get("name") or "version")
        assets = [a for a in release.get("assets", []) if isinstance(a, dict)]
        liens = [
            Lien(
                url=str(a.get("browser_download_url") or ""),
                libelle=str(a.get("name") or tag),
                type="release",
            )
            for a in assets
            if a.get("browser_download_url")
        ]
        source_tag = f"{URL_GITHUB}/{nom_complet}/archive/refs/tags/{urllib.parse.quote(tag)}.zip"
        if plateforme == "source":
            return Lien(source_tag, f"code source de la version {tag} (ZIP)", "source"), liens
        if liens:
            candidats = sorted(
                ((_score_asset(lien.libelle, plateforme), i, lien)
                 for i, lien in enumerate(liens)),
                key=lambda x: (-x[0], x[1]),
            )
            if candidats and candidats[0][0] > 0:
                meilleur = candidats[0][2]
                autres = [lien for lien in liens if lien is not meilleur]
                return (
                    Lien(meilleur.url, f"{tag} · {meilleur.libelle}", "release"),
                    autres,
                )
        page_release = str(release.get("html_url") or f"{URL_GITHUB}/{nom_complet}/releases")
        lien_page = Lien(page_release, f"page de la version {tag} (choisir un fichier)", "release")
        if liens:
            return lien_page, liens
        return Lien(source_tag, f"code source de la version {tag} (ZIP)", "source"), []

    branche = str(depot.get("default_branch") or "")
    if not branche:
        return None, []
    source = (
        f"{URL_GITHUB}/{nom_complet}/archive/refs/heads/"
        f"{urllib.parse.quote(branche, safe='/')}.zip"
    )
    return Lien(source, f"code source (ZIP, branche {branche})", "source"), []


def analyser_depot(
    client: ClientGitHub,
    depot: dict,
    plateforme: str = "auto",
    maintenant: Optional[datetime] = None,
) -> Analyse:
    nom_complet = str(depot.get("full_name") or "")
    if not nom_complet:
        raise ErreurDepotScore("réponse GitHub sans nom de dépôt.")
    branche = str(depot.get("default_branch") or "")
    chemins = client.arbre(nom_complet, branche)
    readme = client.readme(nom_complet)
    release = client.derniere_release(nom_complet)
    analyse = evaluer(
        depot, chemins, readme, release, maintenant=maintenant, plateforme=plateforme
    )
    return analyse


# ---------------------------------------------------------------------------
# Rendus
# ---------------------------------------------------------------------------


def _couleur(texte: str, code: str, actif: bool) -> str:
    return f"\033[{code}m{texte}\033[0m" if actif else texte


def _couleur_score(score: int, actif: bool) -> str:
    if score >= 75:
        return _couleur(str(score), "32", actif)
    if score >= 50:
        return _couleur(str(score), "33", actif)
    return _couleur(str(score), "31", actif)


def rendu_texte(
    analyses: Sequence[Analyse], couleur: bool = False, details: bool = False
) -> str:
    lignes = [f"🔎 {len(analyses)} dépôt(s) analysé(s) par {NOM_OUTIL}"]
    for analyse in analyses:
        etiquettes = []
        if analyse.fork:
            etiquettes.append("fork")
        if analyse.archive:
            etiquettes.append("archivé")
        if analyse.langage:
            etiquettes.append(analyse.langage)
        suffixe = f"  [{', '.join(etiquettes)}]" if etiquettes else ""
        score = f"{_couleur_score(analyse.score, couleur)}/100"
        lignes.append("")
        lignes.append(f"{analyse.note} · {score}  {analyse.nom_complet}{suffixe}")
        lignes.append(f"   À quoi ça sert : {analyse.utilite}")
        lignes.append(f"   GitHub : {analyse.url} · ★ {analyse.etoiles}")
        if analyse.telechargement:
            lignes.append(
                f"   Téléchargement : {analyse.telechargement.url}"
                f"  ({analyse.telechargement.libelle})"
            )
        else:
            lignes.append("   Téléchargement : aucun (dépôt vide ?)")
        if details:
            for critere in analyse.criteres:
                marque = "✔" if critere.reussi else "·"
                lignes.append(
                    f"      {marque} {critere.nom} : {critere.points}/{critere.maximum}"
                    + ("" if critere.reussi else f" — {critere.conseil}")
                )
        elif analyse.manquants:
            lignes.append(f"   À compléter : {'; '.join(analyse.manquants)}")
        else:
            lignes.append("   ✅ Rien à signaler : dépôt complet.")
        if analyse.autres_liens:
            lignes.append("   Autres fichiers :")
            for lien in analyse.autres_liens[:4]:
                lignes.append(f"      - {lien.libelle} : {lien.url}")
    if analyses:
        moyenne = round(sum(a.score for a in analyses) / len(analyses))
        complets = sum(1 for a in analyses if a.score == 100)
        lignes.append("")
        lignes.append(
            f"Moyenne : {moyenne}/100 · {complets}/{len(analyses)} dépôt(s) complet(s)"
        )
    return "\n".join(lignes)


def _md(texte: str) -> str:
    return texte.replace("|", "\\|").replace("\n", " ").strip()


def rendu_markdown(analyses: Sequence[Analyse]) -> str:
    maintenant = datetime.now().astimezone().strftime("%d/%m/%Y à %H:%M")
    lignes = [
        f"# 🩺 Rapport DepotScore",
        "",
        f"Généré le {maintenant} — {len(analyses)} dépôt(s).",
        "",
        "| Dépôt | Score | À quoi ça sert | Téléchargement | À compléter |",
        "|---|---:|---|---|---|",
    ]
    for analyse in analyses:
        if analyse.telechargement:
            lien = f"[{_md(analyse.telechargement.libelle)}]({analyse.telechargement.url})"
        else:
            lien = "—"
        manquants = "; ".join(analyse.manquants) if analyse.manquants else "✅ complet"
        lignes.append(
            f"| [{_md(analyse.nom_complet)}]({analyse.url}) "
            f"| **{analyse.score}/100 ({analyse.note})** "
            f"| {_md(analyse.utilite)} | {lien} | {_md(manquants)} |"
        )
    if analyses:
        moyenne = round(sum(a.score for a in analyses) / len(analyses))
        lignes.extend(["", f"**Moyenne : {moyenne}/100.**"])
    return "\n".join(lignes) + "\n"


def rendu_json(analyses: Sequence[Analyse]) -> str:
    moyenne = round(sum(a.score for a in analyses) / len(analyses)) if analyses else 0
    return json.dumps(
        {
            "outil": NOM_OUTIL,
            "version": __version__,
            "genere_le": datetime.now(timezone.utc).isoformat(),
            "resume": {
                "total": len(analyses),
                "moyenne": moyenne,
                "complets": sum(1 for a in analyses if a.score == 100),
            },
            "depots": [a.vers_dict() for a in analyses],
        },
        ensure_ascii=False,
        indent=2,
    ) + "\n"


# ---------------------------------------------------------------------------
# Ligne de commande
# ---------------------------------------------------------------------------


def construire_parseur() -> argparse.ArgumentParser:
    parseur = argparse.ArgumentParser(
        prog="depotscore",
        description="🩺 Vérifie des dépôts GitHub : score de complétude, "
                    "utilité, points à améliorer et lien de téléchargement.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""exemples :
  python depotscore.py Victoiry                    tous les dépôts publics
  python depotscore.py https://github.com/Victoiry/Projet
  python depotscore.py --moi --format markdown -o rapport.md
  python depotscore.py --moi --details --sans-forks
""",
    )
    parseur.add_argument("cibles", nargs="*", help="compte, proprietaire/depot ou URL GitHub")
    parseur.add_argument("--moi", action="store_true", help="analyser tous les dépôts du compte authentifié")
    parseur.add_argument("-f", "--fichier", help="fichier texte de cibles (une par ligne, # = commentaire)")
    parseur.add_argument("--format", choices=("texte", "json", "markdown"), default="texte")
    parseur.add_argument("-o", "--sortie", help="écrire le rapport dans un fichier")
    parseur.add_argument(
        "--plateforme", choices=("auto", "windows", "macos", "linux", "source"),
        default="auto", help="lien de téléchargement privilégié (défaut : auto)",
    )
    parseur.add_argument("--details", action="store_true", help="afficher le détail des 9 critères")
    parseur.add_argument(
        "--tri", choices=("score", "nom", "activite"), default="score",
        help="tri du rapport (défaut : score décroissant)",
    )
    parseur.add_argument("--sans-forks", action="store_true", help="ignorer les forks")
    parseur.add_argument("--sans-archives", action="store_true", help="ignorer les dépôts archivés")
    parseur.add_argument("--limite", type=int, default=0, metavar="N", help="limiter à N dépôts par compte (0 = tous)")
    parseur.add_argument("--sans-couleur", action="store_true", help="désactiver les couleurs du terminal")
    parseur.add_argument("--version", action="version", version=f"{NOM_OUTIL} {__version__}")
    return parseur


def _charger_cibles(args: argparse.Namespace) -> List[str]:
    brutes = list(args.cibles)
    if args.moi:
        brutes.append("--moi")
    if args.fichier:
        try:
            contenu = Path(args.fichier).read_text(encoding="utf-8")
        except OSError as erreur:
            raise ErreurDepotScore(f"impossible de lire {args.fichier} : {erreur}") from None
        brutes.extend(
            ligne.strip() for ligne in contenu.splitlines()
            if ligne.strip() and not ligne.lstrip().startswith("#")
        )
    if not brutes:
        raise ErreurDepotScore(
            "indiquez un compte ou un dépôt, par exemple : "
            "python depotscore.py Victoiry"
        )
    return brutes


def main(argv: Optional[Sequence[str]] = None) -> int:
    args = construire_parseur().parse_args(argv)
    try:
        brutes = _charger_cibles(args)
        jeton = trouver_jeton()
        client = ClientGitHub(jeton=jeton)
        depots: List[dict] = []
        vus = set()
        erreurs = []
        for brut in brutes:
            try:
                if brut == "--moi":
                    if not jeton:
                        raise ErreurDepotScore(
                            "--moi nécessite une session : lancez `gh auth login` "
                            "ou définissez GITHUB_TOKEN."
                        )
                    compte = client.utilisateur()
                    if not compte:
                        raise ErreurDepotScore("impossible de connaître le compte authentifié.")
                    liste = client.depots_du_compte(compte, limite=max(0, args.limite))
                else:
                    type_cible, valeur = normaliser_cible(brut)
                    if type_cible == "compte":
                        liste = client.depots_du_compte(
                            valeur, limite=max(0, args.limite)
                        )
                    else:
                        liste = [client.depot(valeur)]
                for depot in liste:
                    nom = str(depot.get("full_name") or "")
                    if not nom or nom.casefold() in vus:
                        continue
                    if args.sans_forks and depot.get("fork"):
                        continue
                    if args.sans_archives and depot.get("archived"):
                        continue
                    vus.add(nom.casefold())
                    depots.append(depot)
            except (ErreurDepotScore, ValueError) as erreur:
                erreurs.append(f"{brut} : {erreur}")

        if not depots:
            if erreurs:
                for message in erreurs:
                    print(f"❌ {message}", file=sys.stderr)
                return 1
            print("Aucun dépôt à analyser.", file=sys.stderr)
            return 1

        analyses = []
        for depot in depots:
            nom = depot.get("full_name", "?")
            try:
                analyses.append(
                    analyser_depot(client, depot, plateforme=args.plateforme)
                )
            except ErreurDepotScore as erreur:
                erreurs.append(f"{nom} : {erreur}")

        if not analyses:
            for message in erreurs:
                print(f"❌ {message}", file=sys.stderr)
            return 1

        if args.tri == "nom":
            analyses.sort(key=lambda a: a.nom_complet.casefold())
        elif args.tri == "activite":
            analyses.sort(key=lambda a: a.activite, reverse=True)
        else:
            analyses.sort(key=lambda a: (-a.score, a.nom_complet.casefold()))

        if args.format == "json":
            sortie = rendu_json(analyses)
        elif args.format == "markdown":
            sortie = rendu_markdown(analyses)
        else:
            couleur = (
                not args.sans_couleur
                and sys.stdout.isatty()
                and not args.sortie
                and os.environ.get("NO_COLOR") is None
            )
            sortie = rendu_texte(analyses, couleur=couleur, details=args.details) + "\n"

        if args.sortie:
            try:
                Path(args.sortie).write_text(sortie, encoding="utf-8")
            except OSError as erreur:
                print(f"❌ impossible d'écrire {args.sortie} : {erreur}", file=sys.stderr)
                return 1
            print(f"📄 Rapport écrit dans {args.sortie} ({len(analyses)} dépôt(s)).")
        else:
            sys.stdout.write(sortie)

        for message in erreurs:
            print(f"⚠️  {message}", file=sys.stderr)
        if not jeton:
            print(
                "ℹ️  Mode non authentifié (60 requêtes/h). Pour un compte complet : "
                "`gh auth login` ou GITHUB_TOKEN.",
                file=sys.stderr,
            )
        return 0
    except ErreurDepotScore as erreur:
        print(f"❌ {erreur}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print("\nInterrompu.", file=sys.stderr)
        return 130


if __name__ == "__main__":
    sys.exit(main())