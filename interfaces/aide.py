"""Mode d’emploi affiché dans chaque fenêtre.

Chaque notice explique à quoi sert l’application, ce qu’il faut faire dans sa
fenêtre et donne un exemple. Elle est accessible par le bouton « Guide ».
"""

from __future__ import annotations

GUIDES = {
    "calculette": {
        "resume": "Calcule des expressions mathématiques sans utiliser le terminal. Le clavier est déjà affiché dans la fenêtre.",
        "etapes": [
            "Clique sur les touches ou écris directement une expression dans la zone du haut.",
            "Utilise les parenthèses, les puissances, la racine, les fonctions et les constantes proposées.",
            "Appuie sur = ou sur la touche Entrée pour obtenir le résultat. C efface et ⌫ recule d’un caractère.",
        ],
        "exemple": "2 + 3 * (4 - 1)  →  11",
        "astuce": "L’historique conserve les derniers calculs. Le clavier physique fonctionne aussi : Entrée calcule et Échap efface.",
    },
    "chrono": {
        "resume": "Chronomètre persistant avec temps intermédiaires. Son état est conservé même si tu fermes la fenêtre.",
        "etapes": [
            "Laisse demarrer puis clique sur Exécuter pour lancer le chronomètre.",
            "Choisis tour pour enregistrer un temps intermédiaire, ou statut pour consulter le temps écoulé.",
            "Choisis arret pour afficher le bilan, ou reset pour tout effacer.",
        ],
        "exemple": "demarrer  →  tour  →  arret",
        "astuce": "Les boutons agissent sur un seul chrono local, partagé entre les ouvertures de l’application.",
    },
    "compare": {
        "resume": "Compare deux fichiers texte et montre les lignes ajoutées, supprimées et le taux de similarité.",
        "etapes": [
            "Sélectionne le premier fichier avec le bouton Parcourir.",
            "Sélectionne le second fichier, puis règle éventuellement le nombre de lignes de contexte.",
            "Clique sur Exécuter pour lire les différences dans la zone Résultat.",
        ],
        "exemple": "ancien.txt  ↔  nouveau.txt",
        "astuce": "L’analyse ne modifie aucun des deux fichiers.",
    },
    "convertisseur": {
        "resume": "Convertit les longueurs, masses, températures, durées, données numériques et vitesses.",
        "etapes": [
            "Écris la valeur, son unité, le mot en, puis l’unité d’arrivée.",
            "La virgule décimale est acceptée. Plusieurs catégories d’unités sont reconnues.",
            "Clique sur Exécuter pour afficher la conversion et son détail.",
        ],
        "exemple": "5 km en mi  →  3,106855961 mi",
        "astuce": "Autres exemples : 100 c en f, 2,5 go en mo ou 90 km/h en m/s.",
    },
    "dates": {
        "resume": "Calcule une différence entre deux dates, un âge, un compte à rebours ou une date future/passée.",
        "etapes": [
            "Choisis l’opération : maintenant, difference, age, rebours ou ajout.",
            "Saisis les paramètres au format indiqué dans l’exemple.",
            "Clique sur Exécuter pour obtenir le résultat détaillé.",
        ],
        "exemple": "age 15/06/1990",
        "astuce": "Les dates s’écrivent JJ/MM/AAAA. Un ajout peut utiliser +100j, +3m ou +2a selon le moteur.",
    },
    "depenses": {
        "resume": "Note les dépenses, consulte l’historique, calcule les totaux et supprime une ligne.",
        "etapes": [
            "Pour ajouter, choisis ajouter et saisis le montant puis une description.",
            "Choisis liste pour voir les dépenses, total pour les récapitulatifs, ou supprimer avec un numéro.",
            "Les données sont enregistrées localement sur cet appareil.",
        ],
        "exemple": "ajouter 12,50 courses au marché",
        "astuce": "La virgule et le point décimal sont acceptés pour le montant.",
    },
    "depotscore": {
        "resume": "Audite un dépôt GitHub et affiche un score de qualité avec des conseils : documentation, licence, tests, CI et releases.",
        "etapes": [
            "Saisis un dépôt sous la forme proprietaire/depot, une URL GitHub, ou le nom d’un compte.",
            "Choisis le format de sortie et la plateforme de téléchargement à contrôler.",
            "Clique sur Exécuter. Une connexion Internet est nécessaire pour interroger GitHub.",
        ],
        "exemple": "Victoiry/Projet  →  score et recommandations",
        "astuce": "Le mode détails affiche le contrôle point par point.",
    },
    "des": {
        "resume": "Lance des dés, joue à pile ou face, tire un nombre ou choisis au hasard parmi plusieurs propositions.",
        "etapes": [
            "Saisis un tirage dans la notation de jeu, par exemple 2d6+3.",
            "Utilise pile, choix suivi de plusieurs mots, ou tirage suivi de deux bornes.",
            "Clique sur Exécuter pour obtenir le résultat.",
        ],
        "exemple": "2d6+3  ou  choix pizza burger sushi",
        "astuce": "Les tirages utilisent le module secrets de Python pour un aléatoire de qualité cryptographique.",
    },
    "doublons": {
        "resume": "Retrouve les fichiers strictement identiques dans un dossier, sans jamais les supprimer.",
        "etapes": [
            "Choisis le dossier à analyser. Les sous-dossiers sont inclus par défaut.",
            "Règle si besoin la taille minimale et l’option d’analyse non récursive.",
            "Clique sur Exécuter : les groupes de doublons et l’espace récupérable sont affichés.",
        ],
        "exemple": "Analyse de ~/Images  →  groupes de fichiers identiques",
        "astuce": "L’outil est en lecture seule : aucune suppression n’est effectuée.",
    },
    "encodeur": {
        "resume": "Encode ou décode du Base64 ou des chaînes destinées à une URL.",
        "etapes": [
            "Choisis b64 pour Base64 ou url pour les URL.",
            "Choisis enc pour encoder ou dec pour décoder, puis saisis le texte.",
            "Clique sur Exécuter pour afficher le résultat.",
        ],
        "exemple": "b64 + enc + Bonjour  →  Qm9uam91cg==",
        "astuce": "Le décodage attend une entrée valide dans le format choisi.",
    },
    "garcon-runner": {
        "resume": "Petit jeu d’arcade : fais sauter le personnage par-dessus les arbres et ramasse les objets.",
        "etapes": [
            "Appuie sur Espace pour sauter. Le jeu démarre immédiatement.",
            "Évite les arbres et ramasse les pièces, billets et donuts.",
            "Après un game over, appuie sur R pour recommencer.",
        ],
        "exemple": "Espace = saut  ·  R = recommencer",
        "astuce": "La fenêtre du jeu ne demande ni pygame ni installation supplémentaire.",
    },
    "hachage": {
        "resume": "Calcule les empreintes MD5, SHA-1, SHA-256 et SHA-512 d’un texte ou d’un fichier.",
        "etapes": [
            "Saisis un texte, ou choisis un fichier avec Parcourir.",
            "Sélectionne un algorithme ou tous pour obtenir toutes les empreintes.",
            "Clique sur Exécuter pour afficher les valeurs hexadécimales.",
        ],
        "exemple": "Texte bonjour  →  empreinte SHA-256",
        "astuce": "Une empreinte sert à vérifier qu’un contenu n’a pas changé ; ce n’est pas un chiffrement.",
    },
    "minitodo": {
        "resume": "Gère une liste de tâches locale : ajout, consultation, validation et suppression.",
        "etapes": [
            "Choisis ajouter et saisis le texte de la tâche, puis Exécuter.",
            "Choisis liste pour l’afficher, finir avec son numéro pour la cocher, ou supprimer avec son numéro.",
            "L’action tout-fini marque toutes les tâches comme terminées.",
        ],
        "exemple": "ajouter Préparer la présentation",
        "astuce": "Les tâches sont conservées dans le dossier de données de l’application.",
    },
    "morse": {
        "resume": "Convertit un texte en code Morse, ou un code Morse en texte.",
        "etapes": [
            "Saisis un texte ou un code Morse dans la zone prévue.",
            "Le sens de conversion est détecté automatiquement.",
            "Clique sur Exécuter pour afficher la conversion.",
        ],
        "exemple": "SOS  →  ... --- ...",
        "astuce": "En Morse, sépare les lettres par des espaces et les mots par une barre oblique /.",
    },
    "mots": {
        "resume": "Compte les mots, caractères, lignes et phrases, puis estime le temps de lecture.",
        "etapes": [
            "Colle ou écris le texte à analyser dans la grande zone.",
            "Active l’option des mots-clés si tu veux les termes les plus fréquents.",
            "Clique sur Exécuter pour lire les statistiques.",
        ],
        "exemple": "Bonjour le monde.  →  3 mots",
        "astuce": "Les mots vides courants sont ignorés dans l’extraction des mots-clés.",
    },
    "mots-de-passe": {
        "resume": "Génère des mots de passe aléatoires avec longueur et types de caractères réglables.",
        "etapes": [
            "Choisis la longueur et le nombre de propositions.",
            "Décoche les chiffres, majuscules ou symboles si un service les refuse.",
            "Clique sur Exécuter et copie un mot de passe affiché.",
        ],
        "exemple": "Longueur 20, nombre 3  →  trois propositions",
        "astuce": "La génération utilise le module secrets. Évite de réutiliser le même mot de passe sur plusieurs sites.",
    },
    "poids-dossiers": {
        "resume": "Montre les sous-dossiers les plus volumineux et les plus gros fichiers d’un emplacement.",
        "etapes": [
            "Choisis le dossier à analyser.",
            "Règle la profondeur et le nombre de résultats à afficher.",
            "Clique sur Exécuter pour obtenir le classement et les barres de proportion.",
        ],
        "exemple": "Dossier personnel, profondeur 2, top 10",
        "astuce": "L’analyse peut prendre un peu de temps sur un dossier contenant beaucoup de fichiers.",
    },
    "pomodoro": {
        "resume": "Lance une session de concentration découpée en périodes de travail et de pause.",
        "etapes": [
            "Règle la durée de concentration, la durée de pause et le nombre de cycles.",
            "Le mode silencieux évite le signal sonore de fin de phase.",
            "Clique sur Exécuter. Le bilan apparaît dans la zone Résultat à la fin de la session.",
        ],
        "exemple": "25 minutes de travail, 5 minutes de pause, 4 cycles",
        "astuce": "Ferme la fenêtre pour interrompre une session en cours.",
    },
    "renomme": {
        "resume": "Renomme plusieurs fichiers par remplacement de texte ou par numérotation automatique.",
        "etapes": [
            "Choisis le dossier et le mode : trouver/remplacer ou numeroter.",
            "Laisse « Appliquer réellement » décoché pour simuler et vérifier les nouveaux noms.",
            "Coche l’option seulement si la simulation est correcte, puis relance.",
        ],
        "exemple": "Mode numeroter, préfixe photo  →  photo-001.jpg…",
        "astuce": "La simulation est volontairement le réglage par défaut pour éviter les renommages accidentels.",
    },
    "sauvegarde": {
        "resume": "Crée une archive ZIP d’un dossier ou liste les sauvegardes déjà présentes.",
        "etapes": [
            "Choisis le dossier à sauvegarder.",
            "Choisis éventuellement un dossier de destination, ou laisse le réglage automatique.",
            "Clique sur Exécuter. Le mode liste affiche les archives sans rien écrire.",
        ],
        "exemple": "Sauvegarde de ~/Documents  →  archive ZIP datée",
        "astuce": "Vérifie l’espace disque disponible avant de sauvegarder un gros dossier.",
    },
    "shortaction": {
        "resume": "Crée des raccourcis clavier personnalisés et associe-les à des actions, avec tableau de bord et statistiques.",
        "etapes": [
            "Au premier lancement, suis l’assistant pour créer une combinaison.",
            "Choisis les touches, les conditions éventuelles, puis l’action à exécuter.",
            "Utilise la page Test pour vérifier la détection et Paramètres pour régler l’application.",
        ],
        "exemple": "Ctrl + Alt + N  →  ouvrir une application ou un texte",
        "astuce": "Sur macOS, la capture globale nécessite l’autorisation de surveillance de la saisie dans les réglages de confidentialité.",
    },
    "sillage": {
        "resume": "Application de mémorisation par répétition espacée : paquets, cartes, révisions, statistiques et import/export.",
        "etapes": [
            "Ouvre Sillage depuis le tableau de bord : l’interface principale s’affiche dans le navigateur.",
            "Crée un paquet et des cartes, ou explore la démo fournie.",
            "Lance une session de révision : Sillage planifie les prochaines échéances.",
        ],
        "exemple": "Question au recto, réponse au verso, puis notation de la révision",
        "astuce": "Les données restent locales. Le tableau de bord permet aussi de quitter proprement le serveur local.",
    },
    "tri-fichiers": {
        "resume": "Range un dossier dans des sous-dossiers par catégorie : Images, Documents, Vidéos, Musiques, Archives, Code, Exécutables et Autres.",
        "etapes": [
            "Choisis le dossier à ranger.",
            "Laisse « Appliquer réellement » décoché pour voir la simulation.",
            "Coche l’option puis Exécuter pour déplacer réellement les fichiers.",
        ],
        "exemple": "Téléchargements  →  Images, Documents, Vidéos…",
        "astuce": "Les conflits de noms sont gérés automatiquement avec un numéro, par exemple photo(1).jpg.",
    },
}


def guide(projet: str) -> dict:
    """Renvoie la notice d’un projet, avec un texte de secours lisible."""
    return GUIDES.get(projet, {
        "resume": "Application de l’Atelier.",
        "etapes": ["Renseigne les paramètres puis clique sur Exécuter."],
        "exemple": "",
        "astuce": "",
    })
