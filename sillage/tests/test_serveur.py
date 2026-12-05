# -*- coding: utf-8 -*-
"""Tests d'intégration : API HTTP + fichiers statiques, sur un port éphémère."""

import json
import sys
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from sillage.magasin import Magasin
from sillage.serveur import ServeurSillage


class TestServeur(unittest.TestCase):
    def setUp(self):
        self.dossier = tempfile.TemporaryDirectory()
        self.magasin = Magasin(Path(self.dossier.name) / "sillage.json")
        self.serveur = ServeurSillage(("127.0.0.1", 0), self.magasin)
        self.thread = threading.Thread(target=self.serveur.serve_forever, daemon=True)
        self.thread.start()
        self.base = f"http://127.0.0.1:{self.serveur.server_address[1]}"

    def tearDown(self):
        self.serveur.shutdown()
        self.serveur.server_close()
        self.thread.join(timeout=2)
        self.dossier.cleanup()

    def requete(self, chemin, methode="GET", corps=None):
        donnees = None
        entetes = {}
        if corps is not None:
            donnees = json.dumps(corps).encode("utf-8")
            entetes["Content-Type"] = "application/json"
        requete = urllib.request.Request(
            self.base + chemin, data=donnees, headers=entetes, method=methode
        )
        try:
            with urllib.request.urlopen(requete, timeout=5) as reponse:
                brut = reponse.read()
                type_contenu = reponse.headers.get("Content-Type", "")
                return reponse.status, type_contenu, brut
        except urllib.error.HTTPError as erreur:
            return erreur.code, erreur.headers.get("Content-Type", ""), erreur.read()

    def json(self, chemin, methode="GET", corps=None, attendu=200):
        statut, _, brut = self.requete(chemin, methode, corps)
        self.assertEqual(statut, attendu, brut.decode("utf-8", errors="replace"))
        return json.loads(brut.decode("utf-8"))

    def test_sante(self):
        donnees = self.json("/api/sante")
        self.assertTrue(donnees["ok"])
        self.assertEqual(donnees["application"], "Sillage")

    def test_etat_initial(self):
        donnees = self.json("/api/etat")
        self.assertEqual(donnees["statistiques"]["total_cartes"], 0)
        self.assertEqual(donnees["statistiques"]["session_disponible"], 0)
        self.assertEqual(donnees["paquets"], [])

    def test_crud_paquet_et_carte(self):
        paquet = self.json("/api/paquets", "POST", {
            "nom": "Histoire", "description": "Dates clés", "icone": "🏛️",
        }, attendu=201)
        self.assertEqual(paquet["nom"], "Histoire")
        carte = self.json("/api/cartes", "POST", {
            "paquet_id": paquet["id"], "recto": "1789 ?",
            "verso": "Révolution française", "tags": ["france"],
        }, attendu=201)
        self.assertEqual(carte["tags"], ["france"])
        detail = self.json(f"/api/paquets/{paquet['id']}")
        self.assertEqual(len(detail["cartes"]), 1)
        modifie = self.json(f"/api/cartes/{carte['id']}", "PATCH", {
            "verso": "La Révolution française",
        })
        self.assertEqual(modifie["verso"], "La Révolution française")
        self.json(f"/api/cartes/{carte['id']}", "DELETE")
        self.assertEqual(self.magasin.lister_cartes(), [])

    def test_validation_http(self):
        self.json("/api/paquets", "POST", {"nom": ""}, attendu=400)
        self.json("/api/paquets/inconnu", attendu=404)
        self.json("/api/route-inconnue", attendu=404)

    def test_session_et_revision(self):
        paquet = self.json("/api/paquets", "POST", {"nom": "Test"}, attendu=201)
        carte = self.json("/api/cartes", "POST", {
            "paquet_id": paquet["id"], "recto": "Q", "verso": "R",
        }, attendu=201)
        session = self.json("/api/session")
        self.assertEqual([c["id"] for c in session["cartes"]], [carte["id"]])
        self.assertEqual(session["previsualisations"][carte["id"]]["0"], "10 min")
        resultat = self.json("/api/revisions", "POST", {
            "carte_id": carte["id"], "note": 2, "duree_ms": 1500,
        }, attendu=201)
        self.assertEqual(resultat["carte"]["intervalle"], 1.0)
        self.assertEqual(self.json("/api/session")["cartes"], [])
        stats = self.json("/api/statistiques")
        self.assertEqual(stats["revues_aujourdhui"], 1)
        self.assertEqual(stats["temps_aujourdhui_ms"], 1500)

    def test_demo(self):
        donnees = self.json("/api/demo", "POST", {})
        self.assertEqual(donnees["paquets"], 3)
        self.assertGreaterEqual(donnees["cartes"], 20)
        etat = self.json("/api/etat")
        self.assertEqual(len(etat["paquets"]), 3)
        self.assertGreater(etat["statistiques"]["session_disponible"], 0)

    def test_parametres(self):
        parametres = self.json("/api/parametres", "PATCH", {
            "theme": "sombre", "objectif_quotidien": 12,
        })
        self.assertEqual(parametres["theme"], "sombre")
        self.assertEqual(self.json("/api/parametres")["objectif_quotidien"], 12)

    def test_export_import(self):
        paquet = self.json("/api/paquets", "POST", {"nom": "Export"}, attendu=201)
        self.json("/api/cartes", "POST", {
            "paquet_id": paquet["id"], "recto": "Q", "verso": "R",
        }, attendu=201)
        statut, type_contenu, brut = self.requete("/api/export")
        self.assertEqual(statut, 200)
        self.assertIn("application/json", type_contenu)
        export = json.loads(brut.decode("utf-8"))
        self.assertEqual(export["application"], "Sillage")
        autre = Magasin(Path(self.dossier.name) / "autre.json")
        self.magasin.reinitialiser()
        resultat = self.json("/api/import", "POST", {
            "donnees": export, "mode": "remplacer",
        })
        self.assertEqual(resultat["cartes"], 1)
        self.assertEqual(self.magasin.lister_paquets()[0].nom, "Export")

    def test_export_csv(self):
        paquet = self.json("/api/paquets", "POST", {"nom": "CSV"}, attendu=201)
        self.json("/api/cartes", "POST", {
            "paquet_id": paquet["id"], "recto": "Recto", "verso": "Verso",
        }, attendu=201)
        statut, type_contenu, brut = self.requete("/api/export.csv")
        self.assertEqual(statut, 200)
        self.assertIn("text/csv", type_contenu)
        self.assertIn("Recto", brut.decode("utf-8-sig"))

    def test_reinitialisation_protegee(self):
        self.json("/api/reinitialiser", "POST", {}, attendu=400)
        self.json("/api/reinitialiser", "POST", {"confirmation": "EFFACER"})
        self.assertEqual(self.json("/api/etat")["paquets"], [])

    def test_fichiers_statiques(self):
        statut, type_contenu, brut = self.requete("/")
        self.assertEqual(statut, 200)
        self.assertIn("text/html", type_contenu)
        self.assertIn(b"Sillage", brut)
        statut, type_contenu, brut = self.requete("/app.js")
        self.assertEqual(statut, 200)
        self.assertIn("javascript", type_contenu)
        statut, _, _ = self.requete("/%2e%2e/%2e%2e/etc/passwd")
        self.assertIn(statut, (403, 404))


if __name__ == "__main__":
    unittest.main()