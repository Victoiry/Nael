"""Tests du module store (persistance JSON, profils, conflits, export/import)."""

import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from shortaction.core.models import Combinaison  # noqa: E402
from shortaction.core.store import Magasin  # noqa: E402


class TestMagasin(unittest.TestCase):

    def setUp(self):
        self._dossier = tempfile.TemporaryDirectory()
        self.dossier = Path(self._dossier.name)
        self.magasin = Magasin(dossier=self.dossier)

    def tearDown(self):
        self._dossier.cleanup()

    def test_vide_au_depart(self):
        self.assertEqual(self.magasin.liste(), [])

    def test_ajouter_obtenir_supprimer(self):
        combinaison = Combinaison(nom="Test", touches=["cmd", "t"])
        self.magasin.ajouter(combinaison)
        self.assertEqual(len(self.magasin.liste()), 1)
        obtained = self.magasin.obtenir(combinaison.id)
        self.assertIsNotNone(obtained)
        self.assertEqual(obtained.nom, "Test")
        self.assertTrue(self.magasin.supprimer(combinaison.id))
        self.assertFalse(self.magasin.supprimer("inexistant"))
        self.assertEqual(self.magasin.liste(), [])

    def test_modifier_met_a_jour(self):
        combinaison = Combinaison(nom="Avant", touches=["cmd", "t"])
        self.magasin.ajouter(combinaison)
        ancien = combinaison.modifie_le
        combinaison.nom = "Après"
        self.magasin.modifier(combinaison)
        obtained = self.magasin.obtenir(combinaison.id)
        self.assertEqual(obtained.nom, "Après")
        self.assertGreaterEqual(obtained.modifie_le, ancien)

    def test_persistance_entre_deux_ouvertures(self):
        self.magasin.ajouter(Combinaison(nom="Persistante", touches=["cmd", "p"]))
        reouvert = Magasin(dossier=self.dossier)
        self.assertEqual(len(reouvert.liste()), 1)
        self.assertEqual(reouvert.liste()[0].nom, "Persistante")

    def test_conflits(self):
        a = Combinaison(nom="A", touches=["cmd", "f8"])
        b = Combinaison(nom="B", touches=["⌘", "F8"])  # même combo après normalisation
        c = Combinaison(nom="C", touches=["cmd", "f9"])
        for item in (a, b, c):
            self.magasin.ajouter(item)
        conflits = self.magasin.conflits()
        self.assertEqual(conflits, {a.id, b.id})

    def test_profils(self):
        self.magasin.ajouter(Combinaison(nom="Défaut", touches=["cmd", "d"]))
        autre = Magasin(dossier=self.dossier, profil="bureau")
        autre.ajouter(Combinaison(nom="Bureau", touches=["cmd", "b"]))
        self.assertEqual(self.magasin.profils_disponibles(), ["bureau", "default"])
        self.assertEqual(len(Magasin(dossier=self.dossier).liste()), 1)
        self.assertEqual(len(Magasin(dossier=self.dossier, profil="bureau").liste()), 1)

    def test_export_import(self):
        self.magasin.ajouter(Combinaison(nom="Originale", touches=["cmd", "o"]))
        export = self.dossier / "export.json"
        self.magasin.exporter(export)
        nouveau_dossier = tempfile.TemporaryDirectory()
        try:
            cible = Magasin(dossier=Path(nouveau_dossier.name))
            ajoutes = cible.importer(export)
            self.assertEqual(ajoutes, 1)
            self.assertEqual(cible.liste()[0].nom, "Originale")
            # ré-import : fusion = pas de doublon
            self.assertEqual(cible.importer(export), 0)
        finally:
            nouveau_dossier.cleanup()

    def test_fichier_corrompu(self):
        self.magasin.ajouter(Combinaison(nom="X", touches=["cmd", "x"]))
        self.magasin.fichier.write_text("{pas du json", encoding="utf-8")
        self.assertEqual(self.magasin.liste(), [])  # ne plante pas


if __name__ == "__main__":
    unittest.main()
