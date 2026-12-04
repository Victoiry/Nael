"""Tests du module models (normalisation, combinaisons, conditions)."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from shortaction.core.models import (  # noqa: E402
    Combinaison, Condition, decomposer_combinaison,
    normaliser_combinaison, normaliser_touche,
)


class TestNormalisation(unittest.TestCase):

    def test_alias_modificateurs(self):
        self.assertEqual(normaliser_touche("⌘"), "cmd")
        self.assertEqual(normaliser_touche("Command"), "cmd")
        self.assertEqual(normaliser_touche("WIN"), "cmd")
        self.assertEqual(normaliser_touche("Option"), "alt")
        self.assertEqual(normaliser_touche("⇧"), "shift")
        self.assertEqual(normaliser_touche("Maj"), "shift")

    def test_touches_speciales(self):
        self.assertEqual(normaliser_touche("Return"), "enter")
        self.assertEqual(normaliser_touche("Escape"), "esc")
        self.assertEqual(normaliser_touche("Delete"), "backspace")
        self.assertEqual(normaliser_touche("F8"), "f8")
        self.assertEqual(normaliser_touche(" Page Up "), "pageup")

    def test_combinaison_canonique(self):
        self.assertEqual(normaliser_combinaison(["F8", "⇧", "⌘"]), "cmd+shift+f8")
        self.assertEqual(normaliser_combinaison(["cmd", "cmd", "a"]), "cmd+a")

    def test_decomposition(self):
        self.assertEqual(decomposer_combinaison("cmd+shift+f8"), ["cmd", "shift", "f8"])
        self.assertEqual(decomposer_combinaison("⌥⌘Q".replace("⌥⌘", "alt+cmd+")), ["alt", "cmd", "q"])


class TestConditions(unittest.TestCase):

    def test_toutes(self):
        condition = Condition(type="toutes")
        self.assertTrue(condition.verifier(""))
        self.assertTrue(condition.verifier("Safari", False))

    def test_applications(self):
        condition = Condition(type="applications", applications=["safari", "Mail"])
        self.assertTrue(condition.verifier("Safari"))
        self.assertTrue(condition.verifier("Mail"))
        # sous-chaîne insensible à la casse : « Safari » ∈ « Safari 17 »
        self.assertTrue(condition.verifier("Safari 17"))
        self.assertFalse(condition.verifier("Google Chrome"))
        self.assertFalse(condition.verifier("Notes"))
        self.assertFalse(condition.verifier(""))

    def test_shortaction_actif(self):
        condition = Condition(type="shortaction")
        self.assertTrue(condition.verifier("", True))
        self.assertFalse(condition.verifier("", False))

    def test_aller_retour_dict(self):
        condition = Condition(type="applications", applications=["X"], expression="")
        copie = Condition.from_dict(condition.to_dict())
        self.assertEqual(copie.applications, ["X"])
        self.assertEqual(copie.type, "applications")


class TestCombinaison(unittest.TestCase):

    def test_aller_retour_dict(self):
        combinaison = Combinaison(
            nom="Ouvrir Safari",
            touches=["cmd", "shift", "s"],
            description="test",
            action_type="ouvrir_app",
            action_params={"application": "Safari"},
            condition=Condition(type="applications", applications=["Finder"]),
        )
        copie = Combinaison.from_dict(combinaison.to_dict())
        self.assertEqual(copie.nom, "Ouvrir Safari")
        self.assertEqual(copie.combo, "cmd+shift+s")
        self.assertEqual(copie.action_params, {"application": "Safari"})
        self.assertEqual(copie.condition.applications, ["Finder"])
        self.assertEqual(copie.id, combinaison.id)

    def test_affichage(self):
        combinaison = Combinaison(nom="x", touches=["cmd", "shift", "f8"])
        self.assertEqual(combinaison.touches_affichage, "⇧⌘F8")
        combinaison2 = Combinaison(nom="y", touches=["alt", "enter"])
        self.assertEqual(combinaison2.touches_affichage, "⌥↩")

    def test_verification_conditions_etat(self):
        combinaison = Combinaison(nom="x", touches=["cmd", "a"], active=False)
        self.assertFalse(combinaison.verifier_conditions())
        combinaison.active = True
        self.assertTrue(combinaison.verifier_conditions())


if __name__ == "__main__":
    unittest.main()
