# -*- coding: utf-8 -*-
"""Tests des statistiques et de la série de jours."""

import sys
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from sillage.magasin import Magasin
from sillage.statistiques import calculer_statistiques


class TestStatistiques(unittest.TestCase):
    def setUp(self):
        self.dossier = tempfile.TemporaryDirectory()
        self.magasin = Magasin(Path(self.dossier.name) / "sillage.json")
        self.maintenant = datetime(2026, 12, 5, 12, 0, tzinfo=timezone.utc)
        self.paquet = self.magasin.creer_paquet("Test", icone="🧪")
        self.magasin.modifier_parametres(objectif_quotidien=2)

    def tearDown(self):
        self.dossier.cleanup()

    def _carte(self, recto="Q", verso="R"):
        return self.magasin.creer_carte(self.paquet.id, recto, verso)

    def test_vide(self):
        stats = calculer_statistiques(self.magasin, self.maintenant)
        self.assertEqual(stats["total_cartes"], 0)
        self.assertEqual(stats["revues_aujourdhui"], 0)
        self.assertEqual(stats["retention_30"], 0)
        self.assertEqual(stats["serie"], 0)
        self.assertEqual(len(stats["activite_7_jours"]), 7)
        self.assertEqual(len(stats["echeances_7_jours"]), 7)

    def test_revision_du_jour_et_objectif(self):
        carte = self._carte()
        self.magasin.enregistrer_revision(
            carte.id, 2, duree_ms=2500, maintenant=self.maintenant
        )
        stats = calculer_statistiques(self.magasin, self.maintenant)
        self.assertEqual(stats["revues_aujourdhui"], 1)
        self.assertEqual(stats["reussies_aujourdhui"], 1)
        self.assertEqual(stats["progression"], 0.5)
        self.assertEqual(stats["temps_aujourdhui_ms"], 2500)
        self.assertEqual(stats["dues"], 0)

    def test_retention_et_serie(self):
        premiere = self._carte("Q1")
        seconde = self._carte("Q2")
        hier = self.maintenant - timedelta(days=1)
        self.magasin.enregistrer_revision(premiere.id, 2, maintenant=hier)
        self.magasin.enregistrer_revision(premiere.id, 2, maintenant=self.maintenant)
        self.magasin.enregistrer_revision(seconde.id, 0, maintenant=self.maintenant)
        stats = calculer_statistiques(self.magasin, self.maintenant)
        self.assertEqual(stats["retention_30"], 67)
        self.assertEqual(stats["serie"], 2)
        self.assertEqual(stats["revues_aujourdhui"], 2)

    def test_echeances_et_paquets(self):
        carte = self._carte()
        self.magasin.enregistrer_revision(
            carte.id, 3, maintenant=self.maintenant - timedelta(days=3)
        )
        stats = calculer_statistiques(self.magasin, self.maintenant)
        self.assertEqual(stats["paquets"][0]["total"], 1)
        self.assertEqual(stats["paquets"][0]["apprises"], 1)
        self.assertEqual(sum(j["compte"] for j in stats["echeances_7_jours"]), 1)


if __name__ == "__main__":
    unittest.main()