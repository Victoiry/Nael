# -*- coding: utf-8 -*-
"""Tests du magasin JSON : persistance, quotas, révisions, import/export."""

import json
import sys
import tempfile
import unittest
from datetime import timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from sillage.magasin import ErreurMagasin, Introuvable, Magasin, Validation
from sillage.modeles import maintenant_utc


class TestMagasin(unittest.TestCase):
    def setUp(self):
        self.dossier = tempfile.TemporaryDirectory()
        self.chemin = Path(self.dossier.name) / "sillage.json"
        self.magasin = Magasin(self.chemin)
        self.maintenant = maintenant_utc()

    def tearDown(self):
        self.dossier.cleanup()

    def _paquet(self, nom="Python"):
        return self.magasin.creer_paquet(nom, "Description", "#2a9d8f", "🐍")

    def _carte(self, paquet_id, recto="Question", verso="Réponse"):
        return self.magasin.creer_carte(paquet_id, recto, verso, "Astuce", ["tag"]) 

    def test_creation_et_persistance(self):
        paquet = self._paquet()
        carte = self._carte(paquet.id)
        self.assertTrue(self.chemin.exists())
        recharge = Magasin(self.chemin)
        self.assertEqual(recharge.obtenir_paquet(paquet.id).nom, "Python")
        self.assertEqual(recharge.obtenir_carte(carte.id).recto, "Question")
        self.assertEqual(recharge.obtenir_carte(carte.id).tags, ["tag"])

    def test_validation(self):
        with self.assertRaises(Validation):
            self.magasin.creer_paquet("")
        paquet = self._paquet()
        with self.assertRaises(Validation):
            self.magasin.creer_carte(paquet.id, "", "Réponse")
        with self.assertRaises(Introuvable):
            self.magasin.creer_carte("p_inconnu", "Q", "R")

    def test_revision_et_session(self):
        paquet = self._paquet()
        carte = self._carte(paquet.id)
        self.assertEqual(
            [c.id for c in self.magasin.cartes_a_reviser(maintenant=self.maintenant)],
            [carte.id],
        )
        nouvelle, revision = self.magasin.enregistrer_revision(
            carte.id, 2, duree_ms=1200, maintenant=self.maintenant
        )
        self.assertEqual(nouvelle.intervalle, 1.0)
        self.assertEqual(revision.note, 2)
        self.assertEqual(revision.duree_ms, 1200)
        self.assertEqual(self.magasin.lister_revisions()[0].id, revision.id)
        self.assertEqual(
            self.magasin.cartes_a_reviser(maintenant=self.maintenant), []
        )
        plus_tard = self.maintenant + timedelta(days=2)
        self.assertEqual(
            [c.id for c in self.magasin.cartes_a_reviser(maintenant=plus_tard)],
            [carte.id],
        )

    def test_quota_nouvelles_par_jour(self):
        paquet = self._paquet()
        premiere = self._carte(paquet.id, "Q1", "R1")
        self._carte(paquet.id, "Q2", "R2")
        self.magasin.modifier_parametres(nouvelles_par_jour=1)
        session = self.magasin.cartes_a_reviser(maintenant=self.maintenant)
        self.assertEqual(len(session), 1)
        self.magasin.enregistrer_revision(premiere.id, 2, maintenant=self.maintenant)
        self.assertEqual(
            self.magasin.cartes_a_reviser(maintenant=self.maintenant), []
        )

    def test_due_avant_nouvelles(self):
        paquet = self._paquet()
        ancienne = self._carte(paquet.id, "Ancienne", "R")
        self._carte(paquet.id, "Nouvelle", "R")
        hier = self.maintenant - timedelta(days=2)
        self.magasin.enregistrer_revision(ancienne.id, 2, maintenant=hier)
        session = self.magasin.cartes_a_reviser(maintenant=self.maintenant)
        self.assertEqual(session[0].id, ancienne.id)
        self.assertEqual(session[1].recto, "Nouvelle")

    def test_suppression_en_cascade(self):
        paquet = self._paquet()
        carte = self._carte(paquet.id)
        self.magasin.enregistrer_revision(carte.id, 2, maintenant=self.maintenant)
        self.magasin.supprimer_paquet(paquet.id)
        self.assertEqual(self.magasin.lister_paquets(), [])
        self.assertEqual(self.magasin.lister_cartes(), [])
        self.assertEqual(self.magasin.lister_revisions(), [])

    def test_export_import_remplacement(self):
        paquet = self._paquet()
        self._carte(paquet.id)
        export = self.magasin.exporter()
        self.assertEqual(export["application"], "Sillage")
        self.assertEqual(len(export["paquets"]), 1)
        autre = Magasin(Path(self.dossier.name) / "autre.json")
        resultat = autre.importer(export)
        self.assertEqual(resultat["cartes"], 1)
        self.assertEqual(autre.lister_paquets()[0].nom, "Python")

    def test_import_fusion_conserve_les_deux(self):
        premier = self._paquet("Premier")
        self._carte(premier.id, "Q1", "R1")
        export = self.magasin.exporter()
        deuxieme = self._paquet("Deuxième")
        self._carte(deuxieme.id, "Q2", "R2")
        resultat = self.magasin.importer(export, mode="fusionner")
        self.assertEqual(resultat["paquets"], 3)
        self.assertEqual(resultat["cartes"], 3)
        self.assertEqual(len({p.id for p in self.magasin.lister_paquets()}), 3)

    def test_import_invalide(self):
        with self.assertRaises(Validation):
            self.magasin.importer({"paquets": [{"nom": ""}]})

    def test_parametres(self):
        parametres = self.magasin.modifier_parametres(
            theme="sombre", objectif_quotidien=42, nouvelles_par_jour=5
        )
        self.assertEqual(parametres.theme, "sombre")
        self.assertEqual(Magasin(self.chemin).obtenir_parametres().objectif_quotidien, 42)
        self.assertEqual(self.magasin.modifier_parametres(theme="bizarre").theme, "auto")

    def test_compter_par_paquet(self):
        paquet = self._paquet()
        self._carte(paquet.id)
        compteurs = self.magasin.compter_par_paquet(self.maintenant)[paquet.id]
        self.assertEqual(compteurs, {"total": 1, "nouvelles": 1, "dues": 0})

    def test_fichier_corrompu_sauvegarde(self):
        self.chemin.write_text("{pas du json", encoding="utf-8")
        with self.assertRaises(ErreurMagasin):
            Magasin(self.chemin)
        self.assertTrue(self.chemin.with_suffix(".corrompu.json").exists())

    def test_sauvegarde_de_securite(self):
        self._paquet("Un")
        self._paquet("Deux")
        self.assertTrue(self.chemin.with_suffix(".bak").exists())


if __name__ == "__main__":
    unittest.main()