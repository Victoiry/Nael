"""Tests du module i18n (traductions, langue de repli, changement de langue)."""

import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from shortaction.core.i18n import Traducteur  # noqa: E402


class TestTraducteur(unittest.TestCase):

    def setUp(self):
        self._dossier = tempfile.TemporaryDirectory()
        dossier = Path(self._dossier.name)
        (dossier / "en.json").write_text(json.dumps({
            "bonjour": "Hello",
            "salut": {
                "bonjour": "Hi {nom}",
            },
            "seul_anglais": "only english",
        }, ensure_ascii=False), encoding="utf-8")
        (dossier / "fr.json").write_text(json.dumps({
            "bonjour": "Bonjour",
            "salut.bonjour": "Salut {nom} !",
        }, ensure_ascii=False), encoding="utf-8")
        self.dossier = dossier

    def tearDown(self):
        self._dossier.cleanup()

    def test_traduction_francaise(self):
        trad = Traducteur(langue="fr", dossier=self.dossier)
        self.assertEqual(trad("bonjour"), "Bonjour")

    def test_repli_anglais(self):
        trad = Traducteur(langue="fr", dossier=self.dossier)
        self.assertEqual(trad("seul_anglais"), "only english")

    def test_repli_cle(self):
        trad = Traducteur(langue="fr", dossier=self.dossier)
        self.assertEqual(trad("cle.inexistante"), "cle.inexistante")

    def test_parametres(self):
        trad = Traducteur(langue="fr", dossier=self.dossier)
        self.assertEqual(trad("salut.bonjour", nom="Léa"), "Salut Léa !")

    def test_changement_de_langue(self):
        trad = Traducteur(langue="fr", dossier=self.dossier)
        trad.changer_langue("en")
        self.assertEqual(trad("bonjour"), "Hello")
        trad.changer_langue("zz")  # langue inconnue : ignoré
        self.assertEqual(trad.langue, "en")

    def test_dossier_absent(self):
        trad = Traducteur(langue="fr", dossier=self.dossier / "absent")
        self.assertEqual(trad("bonjour"), "bonjour")


if __name__ == "__main__":
    unittest.main()
