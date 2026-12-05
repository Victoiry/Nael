# -*- coding: utf-8 -*-
"""Jeu de démonstration : trois paquets pour essayer Sillage immédiatement."""

from datetime import timedelta

from .magasin import Magasin
from .modeles import maintenant_utc

PAQUETS_DEMO = [
    {
        "nom": "Capitales du monde",
        "description": "Un tour du monde, une capitale à la fois.",
        "icone": "🌍",
        "couleur": "#2a9d8f",
        "cartes": [
            ("France", "Paris", "La ville lumière."),
            ("Japon", "Tokyo", "Anciennement Edo."),
            ("Canada", "Ottawa", "Pas Toronto !"),
            ("Australie", "Canberra", "Pas Sydney !"),
            ("Brésil", "Brasília", "Ville planifiée, inaugurée en 1960."),
            ("Maroc", "Rabat", "Sur la côte atlantique."),
            ("Islande", "Reykjavik", "La capitale la plus au nord du monde."),
            ("Nouvelle-Zélande", "Wellington", "La capitale la plus au sud du monde."),
        ],
    },
    {
        "nom": "Python — les essentiels",
        "description": "Les notions qui reviennent dans tous les projets.",
        "icone": "🐍",
        "couleur": "#577590",
        "cartes": [
            ("Quelle est la différence entre une liste et un tuple ?",
             "Une liste est modifiable ; un tuple est immuable.",
             "list = [] et tuple = ()."),
            ("Comment récupérer une clé de dictionnaire sans lever d'erreur ?",
             "Avec d.get(cle, valeur_par_defaut).",
             "dict.get()"),
            ("À quoi sert l'instruction with ?",
             "À gérer automatiquement une ressource avec un gestionnaire de contexte.",
             "Exemple : with open(...) as f."),
            ("Que fait [x * x for x in range(5)] ?",
             "Crée [0, 1, 4, 9, 16] : c'est une compréhension de liste.",
             "range(5) va de 0 à 4."),
            ("Quelle est la différence entre == et is ?",
             "== compare les valeurs ; is compare l'identité des objets.",
             "Utilise is pour None."),
            ("Comment créer un environnement virtuel ?",
             "python -m venv .venv, puis activer .venv.",
             "Une bulle isolée pour les dépendances."),
            ("Que signifie *args dans une fonction ?",
             "Un nombre variable d'arguments positionnels, reçu comme tuple.",
             "args est un nom de convention."),
            ("Quelle est la valeur booléenne d'une liste vide ?",
             "False : les conteneurs vides sont falsy.",
             "bool([]) vaut False."),
        ],
    },
    {
        "nom": "Anglais — conversation",
        "description": "Des phrases utiles pour discuter naturellement.",
        "icone": "💬",
        "couleur": "#9b5de5",
        "cartes": [
            ("Je voudrais un café, s'il vous plaît.",
             "I would like a coffee, please.",
             "Formule plus polie que « I want »."),
            ("Ça dépend de toi.",
             "It depends on you.",
             "It depends on…"),
            ("À tout à l'heure !",
             "See you later!",
             "Pour une personne que vous revoyez dans la journée."),
            ("Je suis en train d'apprendre.",
             "I'm learning. / I'm in the middle of learning.",
             "Present continuous pour une action en cours."),
            ("Pourrais-tu répéter, s'il te plaît ?",
             "Could you repeat that, please?",
             "Could est plus doux que can."),
            ("Je suis d'accord avec toi.",
             "I agree with you.",
             "Agree with + personne."),
        ],
    },
]


def charger_demo(magasin: Magasin, remplacer: bool = False) -> dict:
    """Crée les paquets d'exemple et un peu d'historique pour le tableau de bord."""
    if remplacer:
        magasin.reinitialiser()
    maintenant = maintenant_utc()
    total_cartes = 0
    for index_paquet, definition in enumerate(PAQUETS_DEMO):
        paquet = magasin.creer_paquet(
            definition["nom"],
            definition["description"],
            definition["couleur"],
            definition["icone"],
        )
        cartes = []
        for recto, verso, astuce in definition["cartes"]:
            cartes.append(magasin.creer_carte(
                paquet.id, recto, verso, astuce=astuce, tags=["démo"]
            ))
        total_cartes += len(cartes)
        # Quelques cartes ont déjà un historique : certaines sont dues,
        # d'autres sont planifiées plus tard.
        if len(cartes) >= 3:
            magasin.enregistrer_revision(
                cartes[0].id, 2, duree_ms=4200,
                maintenant=maintenant - timedelta(days=2 + index_paquet),
            )
            magasin.enregistrer_revision(
                cartes[1].id, 3, duree_ms=3100,
                maintenant=maintenant - timedelta(days=1),
            )
            magasin.enregistrer_revision(
                cartes[2].id, 1, duree_ms=6500,
                maintenant=maintenant - timedelta(days=3),
            )
    return {"paquets": len(PAQUETS_DEMO), "cartes": total_cartes}