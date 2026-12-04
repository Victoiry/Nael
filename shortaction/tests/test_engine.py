"""Tests du moteur de raccourcis avec un faux backend clavier."""

import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from shortaction.core.engine import MoteurRaccourcis  # noqa: E402
from shortaction.core.models import Combinaison, Condition  # noqa: E402
from shortaction.core.settings import Parametres  # noqa: E402
from shortaction.core.stats import Statistiques  # noqa: E402
from shortaction.core.store import Magasin  # noqa: E402
from shortaction.input.base import BackendClavier, EvenementClavier  # noqa: E402


class FauxBackend(BackendClavier):
    """Backend de test : on lui envoie des événements à la main."""

    nom = "faux"

    def __init__(self):
        self.rappel = None

    def disponible(self):
        return True

    def demarrer(self, rappel):
        self.rappel = rappel
        return True

    def arreter(self):
        self.rappel = None

    def envoyer(self, touche, etat="pressed", application=""):
        if self.rappel:
            self.rappel(EvenementClavier(touche=touche, etat=etat, application=application))


class TestMoteur(unittest.TestCase):

    def setUp(self):
        self._dossier = tempfile.TemporaryDirectory()
        dossier = Path(self._dossier.name)
        self.magasin = Magasin(dossier=dossier)
        self.stats = Statistiques(dossier=dossier)
        self.parametres = Parametres()
        self.backend = FauxBackend()
        self.moteur = MoteurRaccourcis(self.magasin, self.stats, self.parametres,
                                       backend=self.backend)
        self.evenements = []
        self.moteur.sur_evenement = lambda type_e, message: self.evenements.append((type_e, message))

    def tearDown(self):
        self._dossier.cleanup()

    def test_demarrage_arret(self):
        self.assertTrue(self.moteur.demarrer())
        self.assertTrue(self.moteur.actif)
        self.moteur.arreter()
        self.assertFalse(self.moteur.actif)

    def test_combinaison_reconnue_et_stat(self):
        self.magasin.ajouter(Combinaison(nom="Tester", touches=["cmd", "shift", "f8"],
                                         action_type="rien"))
        self.moteur.demarrer()
        self.backend.envoyer("cmd")
        self.backend.envoyer("shift")
        self.backend.envoyer("f8")
        self.assertEqual(self.stats.total_aujourdhui(), 1)
        types = [type_e for type_e, _ in self.evenements]
        self.assertIn("reconnue", types)

    def test_conditon_applications(self):
        self.magasin.ajouter(Combinaison(
            nom="Safari seulement", touches=["cmd", "s"], action_type="rien",
            condition=Condition(type="applications", applications=["Safari"])))
        self.moteur.demarrer()
        # Dans Mail : ignoré
        self.backend.envoyer("cmd")
        self.backend.envoyer("s", application="Mail")
        self.assertEqual(self.stats.total_aujourdhui(), 0)
        # Dans Safari : reconnu
        self.backend.envoyer("s", application="Safari")
        self.assertEqual(self.stats.total_aujourdhui(), 1)

    def test_conditon_shortaction_actif(self):
        self.magasin.ajouter(Combinaison(
            nom="Si actif", touches=["cmd", "k"], action_type="rien",
            condition=Condition(type="shortaction")))
        self.moteur.demarrer()
        self.backend.envoyer("cmd")
        self.backend.envoyer("k")
        self.assertEqual(self.stats.total_aujourdhui(), 1)
        # En pause : plus reconnu
        self.moteur.basculer_mode_actif()
        self.backend.envoyer("cmd")
        self.backend.envoyer("k")
        self.assertEqual(self.stats.total_aujourdhui(), 1)

    def test_relachement_des_touches(self):
        self.magasin.ajouter(Combinaison(nom="X", touches=["cmd", "x"], action_type="rien"))
        self.moteur.demarrer()
        self.backend.envoyer("cmd")
        self.backend.envoyer("x")
        self.backend.envoyer("x", etat="released")
        self.backend.envoyer("cmd", etat="released")
        self.assertEqual(self.moteur.combinaison_courante(), "")

    def test_combinaison_inconnue(self):
        self.moteur.demarrer()
        self.backend.envoyer("cmd")
        self.backend.envoyer("z")
        self.assertEqual(self.stats.total_aujourdhui(), 0)
        types = [type_e for type_e, _ in self.evenements]
        self.assertNotIn("reconnue", types)


if __name__ == "__main__":
    unittest.main()
