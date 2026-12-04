"""Tests des modules settings et stats."""

import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from shortaction.core.settings import Parametres  # noqa: E402
from shortaction.core.stats import Statistiques  # noqa: E402


class TestParametres(unittest.TestCase):

    def test_valeurs_par_defaut(self):
        parametres = Parametres()
        self.assertEqual(parametres.langue, "fr")
        self.assertEqual(parametres.theme, "clair")
        self.assertIn("nom", parametres.colonnes_visibles)

    def test_aller_retour_dict(self):
        parametres = Parametres(langue="en", theme="sombre", taille_interface=120)
        copie = Parametres.from_dict(parametres.to_dict())
        self.assertEqual(copie.langue, "en")
        self.assertEqual(copie.theme, "sombre")
        self.assertEqual(copie.taille_interface, 120)

    def test_cles_inconnues_ignorees(self):
        copie = Parametres.from_dict({"langue": "de", "cle_futur": 42})
        self.assertEqual(copie.langue, "de")
        self.assertFalse(hasattr(copie, "cle_futur"))


class TestStatistiques(unittest.TestCase):

    def setUp(self):
        self._dossier = tempfile.TemporaryDirectory()
        self.stats = Statistiques(dossier=Path(self._dossier.name))

    def tearDown(self):
        self._dossier.cleanup()

    def test_comptage(self):
        self.assertEqual(self.stats.total_aujourdhui(), 0)
        self.stats.enregistrer("abc")
        self.stats.enregistrer("abc")
        self.stats.enregistrer("def")
        self.assertEqual(self.stats.utilisations_aujourdhui("abc"), 2)
        self.assertEqual(self.stats.utilisations_aujourdhui("def"), 1)
        self.assertEqual(self.stats.total_aujourdhui(), 3)
        self.assertEqual(self.stats.total_historique("abc"), 2)

    def test_recents(self):
        self.stats.enregistrer("un")
        self.stats.enregistrer("deux")
        self.stats.enregistrer("un")
        self.assertEqual(self.stats.derniers_utilises(), ["un", "deux"])

    def test_par_jour(self):
        self.stats.enregistrer("x")
        historique = self.stats.par_jour(7)
        self.assertEqual(len(historique), 7)
        self.assertEqual(historique[-1][1], 1)  # aujourd'hui

    def test_persistance(self):
        self.stats.enregistrer("persiste")
        reouvert = Statistiques(dossier=Path(self._dossier.name))
        self.assertEqual(reouvert.utilisations_aujourdhui("persiste"), 1)


if __name__ == "__main__":
    unittest.main()
