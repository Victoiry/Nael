# -*- coding: utf-8 -*-
"""Tests de DepotScore — aucune connexion Internet requise."""

import json
import sys
import unittest
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import depotscore as ds


MAINTENANT = datetime(2026, 12, 5, 12, 0, tzinfo=timezone.utc)


def faux_depot(**modifications):
    depot = {
        "full_name": "exemple/projet",
        "html_url": "https://github.com/exemple/projet",
        "description": "Un outil de démonstration complet et utile.",
        "language": "Python",
        "license": {"spdx_id": "MIT"},
        "stargazers_count": 12,
        "fork": False,
        "archived": False,
        "size": 120,
        "topics": ["cli", "demo"],
        "default_branch": "main",
        "pushed_at": "2026-11-01T10:00:00Z",
    }
    depot.update(modifications)
    return depot


README_COMPLET = """# Projet

Un outil de démonstration qui sert à vérifier que le scoring fonctionne
correctement, avec une présentation suffisamment longue pour obtenir le
maximum de points au critère de documentation.

## Installation

```bash
pip install exemple
```

## Utilisation

```bash
exemple --aide
```
""" + ("Du contenu utile et détaillé. " * 15)


def arbre(*chemins):
    return [{"path": chemin, "type": "blob"} for chemin in chemins]


class FauxClient:
    """Remplace les appels réseau par des réponses préparées."""

    def __init__(self, depot=None, chemins=None, readme="", release=None):
        self._depot = depot or faux_depot()
        self._chemins = chemins if chemins is not None else []
        self._readme = readme
        self._release = release

    def depot(self, nom_complet):
        return self._depot

    def arbre(self, nom_complet, branche):
        return self._chemins

    def readme(self, nom_complet):
        return self._readme

    def derniere_release(self, nom_complet):
        return self._release


class TestCibles(unittest.TestCase):
    def test_compte(self):
        self.assertEqual(ds.normaliser_cible("Victoiry"), ("compte", "Victoiry"))

    def test_depot(self):
        self.assertEqual(
            ds.normaliser_cible("Victoiry/Projet"), ("depot", "Victoiry/Projet")
        )

    def test_url_avec_git(self):
        self.assertEqual(
            ds.normaliser_cible("https://github.com/Victoiry/Projet.git"),
            ("depot", "Victoiry/Projet"),
        )

    def test_url_externe_refusee(self):
        with self.assertRaises(ValueError):
            ds.normaliser_cible("https://example.com/a/b")

    def test_nom_invalide(self):
        with self.assertRaises(ValueError):
            ds.normaliser_cible("mauvais nom")


class TestNotation(unittest.TestCase):
    def test_depot_complet_obtient_100(self):
        release = {
            "tag_name": "v1.0",
            "html_url": "https://github.com/exemple/projet/releases/tag/v1.0",
            "assets": [{
                "name": "projet-windows.exe",
                "browser_download_url": "https://github.com/exemple/projet/releases/download/v1.0/projet-windows.exe",
            }],
        }
        analyse = ds.evaluer(
            faux_depot(),
            arbre(
                "README.md", "LICENSE", "src/main.py", "tests/test_main.py",
                ".github/workflows/ci.yml",
            ),
            README_COMPLET,
            release,
            maintenant=MAINTENANT,
        )
        self.assertEqual(analyse.score, 100)
        self.assertEqual(analyse.note, "A")
        self.assertEqual(analyse.manquants, [])
        self.assertIn("démonstration", analyse.utilite)
        self.assertIn("cli", analyse.utilite)

    def test_depot_vide_est_signale(self):
        depot = faux_depot(
            description="", license=None, pushed_at=None, topics=[], language=None,
            size=0,
        )
        analyse = ds.evaluer(depot, [], "", None, maintenant=MAINTENANT)
        self.assertLessEqual(analyse.score, 10)
        self.assertEqual(analyse.note, "E")
        self.assertIn("pousser le code", " ".join(analyse.manquants))
        self.assertIsNone(analyse.telechargement)

    def test_readme_absent_ne_casse_pas(self):
        analyse = ds.evaluer(
            faux_depot(description=""),
            arbre("README.md", "script.py"),
            "",
            None,
            maintenant=MAINTENANT,
        )
        self.assertIn("Aucune description", analyse.utilite)

    def test_maintenance_ancienne(self):
        analyse = ds.evaluer(
            faux_depot(pushed_at="2020-01-01T00:00:00Z"),
            arbre("main.py"),
            "",
            None,
            maintenant=MAINTENANT,
        )
        maintenance = [c for c in analyse.criteres if c.nom == "Maintenance"][0]
        self.assertEqual(maintenance.points, 0)

    def test_release_sans_asset_donne_partiel(self):
        analyse = ds.evaluer(
            faux_depot(),
            arbre("main.py"),
            "",
            {"tag_name": "v1", "assets": []},
            maintenant=MAINTENANT,
        )
        release = [c for c in analyse.criteres if c.nom == "Release"][0]
        self.assertEqual(release.points, 10)
        self.assertIn("joindre", release.conseil)


class TestTelechargements(unittest.TestCase):
    RELEASE = {
        "tag_name": "v2.0",
        "html_url": "https://github.com/exemple/projet/releases/tag/v2.0",
        "assets": [
            {"name": "projet.dmg", "browser_download_url": "https://exemple/projet.dmg"},
            {"name": "projet-setup.exe", "browser_download_url": "https://exemple/projet-setup.exe"},
            {"name": "projet.AppImage", "browser_download_url": "https://exemple/projet.AppImage"},
            {"name": "checksums.sha256", "browser_download_url": "https://exemple/checksums.sha256"},
        ],
    }

    def test_choix_windows(self):
        lien, autres = ds.choisir_telechargements(
            faux_depot(), self.RELEASE, plateforme="windows"
        )
        self.assertIn("setup.exe", lien.url)
        self.assertEqual(lien.type, "release")
        self.assertTrue(all(a.url for a in autres))

    def test_choix_macos(self):
        lien, _ = ds.choisir_telechargements(
            faux_depot(), self.RELEASE, plateforme="macos"
        )
        self.assertIn(".dmg", lien.url)

    def test_choix_linux(self):
        lien, _ = ds.choisir_telechargements(
            faux_depot(), self.RELEASE, plateforme="linux"
        )
        self.assertIn("AppImage", lien.url)

    def test_linux_refuse_un_zip_mac(self):
        release = {
            "tag_name": "v1",
            "html_url": "https://github.com/exemple/projet/releases/tag/v1",
            "assets": [{
                "name": "projet-mac.zip",
                "browser_download_url": "https://exemple/projet-mac.zip",
            }],
        }
        lien, autres = ds.choisir_telechargements(
            faux_depot(), release, plateforme="linux"
        )
        self.assertEqual(lien.type, "release")
        self.assertIn("/releases/tag/v1", lien.url)
        self.assertEqual(autres[0].url, "https://exemple/projet-mac.zip")

    def test_aucune_release_donne_zip_source(self):
        lien, _ = ds.choisir_telechargements(faux_depot(), None, plateforme="auto")
        self.assertIn("/archive/refs/heads/main.zip", lien.url)
        self.assertEqual(lien.type, "source")

    def test_release_sans_asset_donne_source_du_tag(self):
        lien, _ = ds.choisir_telechargements(
            faux_depot(), {"tag_name": "v1.0", "assets": []}, plateforme="windows"
        )
        self.assertIn("/archive/refs/tags/v1.0.zip", lien.url)

    def test_plateforme_source_force_l_archive_du_tag(self):
        lien, autres = ds.choisir_telechargements(
            faux_depot(), self.RELEASE, plateforme="source"
        )
        self.assertIn("/archive/refs/tags/v2.0.zip", lien.url)
        self.assertEqual(lien.type, "source")
        self.assertTrue(autres)

    def test_depot_vide_sans_branche_n_a_pas_de_lien(self):
        lien, _ = ds.choisir_telechargements(
            faux_depot(default_branch=""), None, plateforme="auto"
        )
        self.assertIsNone(lien)


class TestUtilite(unittest.TestCase):
    def test_description_prioritaire(self):
        self.assertEqual(
            ds.extraire_utilite("Une super description.", "# Titre\n\nAutre texte."),
            "Une super description.",
        )

    def test_repli_sur_readme_sans_badges(self):
        readme = (
            "# Projet\n\n"
            "![build](https://img.shields.io/build.svg)\n\n"
            "Ce projet sert à transformer des fichiers texte en rapports lisibles."
        )
        self.assertIn("transformer des fichiers", ds.extraire_utilite("", readme))

    def test_texte_long_raccourci(self):
        texte = ds.extraire_utilite("Mot " * 200, "")
        self.assertLessEqual(len(texte), 301)
        self.assertTrue(texte.endswith("…"))


class TestRendus(unittest.TestCase):
    def _analyse(self, depot=None, chemins=None, readme=README_COMPLET, release=None):
        return ds.evaluer(
            depot or faux_depot(),
            chemins if chemins is not None else arbre("main.py", "README.md"),
            readme,
            release,
            maintenant=MAINTENANT,
        )

    def test_texte_contient_score_utilite_lien(self):
        analyse = self._analyse()
        sortie = ds.rendu_texte([analyse])
        self.assertIn("/100", sortie)
        self.assertIn("À quoi ça sert", sortie)
        self.assertIn("Téléchargement", sortie)
        self.assertIn("Moyenne", sortie)

    def test_details_affiche_les_criteres(self):
        analyse = self._analyse()
        sortie = ds.rendu_texte([analyse], details=True)
        self.assertIn("Présentation :", sortie)
        self.assertIn("Intégration continue :", sortie)

    def test_json_est_valide(self):
        analyse = self._analyse()
        donnees = json.loads(ds.rendu_json([analyse]))
        self.assertEqual(donnees["resume"]["total"], 1)
        self.assertEqual(donnees["depots"][0]["depot"], "exemple/projet")
        self.assertIn("telechargement", donnees["depots"][0])

    def test_markdown_contient_tableau(self):
        analyse = self._analyse()
        sortie = ds.rendu_markdown([analyse])
        self.assertIn("| Dépôt | Score |", sortie)
        self.assertIn("https://github.com/exemple/projet/archive", sortie)


class TestAnalyseAvecClient(unittest.TestCase):
    def test_analyser_depot_appelle_les_bonnes_donnees(self):
        client = FauxClient(
            chemins=arbre("main.py", "tests/test_main.py"),
            readme="# Projet\n\nUne description assez longue pour être comptée.",
            release=None,
        )
        analyse = ds.analyser_depot(
            client, faux_depot(), plateforme="windows", maintenant=MAINTENANT
        )
        self.assertEqual(analyse.nom_complet, "exemple/projet")
        self.assertIsNotNone(analyse.telechargement)
        self.assertIn("exemple/projet", analyse.telechargement.url)


if __name__ == "__main__":
    unittest.main()