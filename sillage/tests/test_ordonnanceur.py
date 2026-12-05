# -*- coding: utf-8 -*-
"""Tests du moteur de répétition espacée (fonctions pures, hors ligne)."""

import sys
import unittest
from datetime import timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from sillage.modeles import Carte, depuis_iso, maintenant_utc
from sillage.ordonnanceur import NOTES, libelle_echeance, planifier, previsualiser


class TestOrdonnanceur(unittest.TestCase):
    def setUp(self):
        self.maintenant = maintenant_utc()
        self.carte = Carte(paquet_id="p_test", recto="Question", verso="Réponse")

    def test_nouvelle_carte_bien(self):
        carte = planifier(self.carte, 2, self.maintenant)
        self.assertEqual(carte.intervalle, 1.0)
        self.assertEqual(carte.repetitions, 1)
        self.assertEqual(carte.total_revisions, 1)
        self.assertEqual(carte.facteur, 2.5)
        self.assertFalse(carte.nouvelle)
        delta = depuis_iso(carte.echeance) - self.maintenant
        self.assertAlmostEqual(delta.total_seconds() / 86400, 1.0, places=3)

    def test_nouvelle_carte_facile_plus_longue(self):
        bien = planifier(self.carte, 2, self.maintenant)
        facile = planifier(self.carte, 3, self.maintenant)
        self.assertGreater(facile.intervalle, bien.intervalle)
        self.assertEqual(facile.intervalle, 2.0)

    def test_progression_classique(self):
        carte = planifier(self.carte, 2, self.maintenant)
        carte = planifier(carte, 2, self.maintenant)
        self.assertEqual(carte.intervalle, 6.0)
        carte = planifier(carte, 2, self.maintenant)
        self.assertEqual(carte.intervalle, 15.0)  # 6 × 2,5

    def test_difficile_reduit_facteur_et_augmente_peu(self):
        carte = planifier(self.carte, 2, self.maintenant)
        carte = planifier(carte, 1, self.maintenant)
        self.assertAlmostEqual(carte.facteur, 2.36)
        self.assertEqual(carte.intervalle, 1.0)

    def test_facile_augmente_facteur(self):
        carte = planifier(self.carte, 3, self.maintenant)
        self.assertAlmostEqual(carte.facteur, 2.6)

    def test_a_revoir_reinitialise(self):
        carte = planifier(self.carte, 2, self.maintenant)
        carte = planifier(carte, 2, self.maintenant)
        carte = planifier(carte, 0, self.maintenant)
        self.assertEqual(carte.intervalle, 0.0)
        self.assertEqual(carte.repetitions, 0)
        self.assertEqual(carte.lapses, 1)
        self.assertEqual(carte.total_revisions, 3)
        delta = depuis_iso(carte.echeance) - self.maintenant
        self.assertAlmostEqual(delta.total_seconds() / 60, 10.0, places=2)
        self.assertFalse(carte.nouvelle)

    def test_facteur_borne(self):
        carte = self.carte
        for _ in range(30):
            carte = planifier(carte, 1, self.maintenant)
        self.assertGreaterEqual(carte.facteur, 1.3)
        for _ in range(30):
            carte = planifier(carte, 3, self.maintenant)
        self.assertLessEqual(carte.facteur, 3.0)

    def test_previsualisation_quatre_delais(self):
        delais = previsualiser(self.carte, self.maintenant)
        self.assertEqual(set(delais), set(NOTES))
        self.assertEqual(delais[0], "10 min")
        self.assertTrue(all(delais[n] for n in (1, 2, 3)))

    def test_note_invalide(self):
        with self.assertRaises(ValueError):
            planifier(self.carte, 9, self.maintenant)

    def test_libelle_echeance(self):
        self.assertEqual(libelle_echeance(self.carte, self.maintenant), "nouvelle")
        carte = planifier(self.carte, 2, self.maintenant)
        self.assertEqual(libelle_echeance(carte, self.maintenant), "dans 1 jour")


if __name__ == "__main__":
    unittest.main()