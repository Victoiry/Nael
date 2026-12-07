# 🧰 Atelier — le guide des 23 applications

Bienvenue dans **Atelier**. Chaque programme possède sa propre fenêtre graphique, son icône et un bouton **Guide** ou **Comment ça marche ?**. Aucune commande de terminal n’est demandée pour utiliser les applications.

## Installation

- **Windows** : télécharge le fichier `<Application>1.0.exe` dans la [release Atelier 1.0](https://github.com/Victoiry/Projet/releases/tag/programmes-v1.0), puis double-clique dessus.
- **macOS** : télécharge le fichier `<Application>1.0.pkg`. Le paquet est **universel** (Mac Intel et Apple Silicon) et installe l’application dans **Applications**.
- Au premier lancement sur macOS, si un avertissement apparaît : clic droit sur l’application → **Ouvrir** → **Ouvrir**.

Les fichiers de version inclus dans chaque dossier du dépôt portent aussi le nom `<Application>1.0`.

## Les applications en bref

| Application | À quoi elle sert |
|---|---|
| 🧮 **Calculette** | Calcule des expressions mathématiques sans utiliser le terminal. Le clavier est déjà affiché dans la fenêtre. |
| ⏱️ **Chrono** | Chronomètre persistant avec temps intermédiaires. Son état est conservé même si tu fermes la fenêtre. |
| 🔎 **Compare** | Compare deux fichiers texte et montre les lignes ajoutées, supprimées et le taux de similarité. |
| 📐 **Convertisseur** | Convertit les longueurs, masses, températures, durées, données numériques et vitesses. |
| 📅 **Dates** | Calcule une différence entre deux dates, un âge, un compte à rebours ou une date future/passée. |
| 💶 **Dépenses** | Note les dépenses, consulte l’historique, calcule les totaux et supprime une ligne. |
| 🩺 **DepotScore** | Audite un dépôt GitHub et affiche un score de qualité avec des conseils : documentation, licence, tests, CI et releases. |
| 🎲 **Dés** | Lance des dés, joue à pile ou face, tire un nombre ou choisis au hasard parmi plusieurs propositions. |
| 🔍 **Doublons** | Retrouve les fichiers strictement identiques dans un dossier, sans jamais les supprimer. |
| 🔗 **Encodeur** | Encode ou décode du Base64 ou des chaînes destinées à une URL. |
| 🏃 **Petit Garçon Runner** | Petit jeu d’arcade : fais sauter le personnage par-dessus les arbres et ramasse les objets. |
| 🔑 **Hachage** | Calcule les empreintes MD5, SHA-1, SHA-256 et SHA-512 d’un texte ou d’un fichier. |
| 📝 **Mini To-Do** | Gère une liste de tâches locale : ajout, consultation, validation et suppression. |
| 📯 **Morse** | Convertit un texte en code Morse, ou un code Morse en texte. |
| 📝 **Mots** | Compte les mots, caractères, lignes et phrases, puis estime le temps de lecture. |
| 🔐 **Mots de passe** | Génère des mots de passe aléatoires avec longueur et types de caractères réglables. |
| 📏 **Poids-dossiers** | Montre les sous-dossiers les plus volumineux et les plus gros fichiers d’un emplacement. |
| ⏱️ **Pomodoro** | Lance une session de concentration découpée en périodes de travail et de pause. |
| 🏷️ **Renomme** | Renomme plusieurs fichiers par remplacement de texte ou par numérotation automatique. |
| 🗃️ **Sauvegarde** | Crée une archive ZIP d’un dossier ou liste les sauvegardes déjà présentes. |
| ⌨️ **ShortAction** | Crée des raccourcis clavier personnalisés et associe-les à des actions, avec tableau de bord et statistiques. |
| 🌊 **Sillage** | Application de mémorisation par répétition espacée : paquets, cartes, révisions, statistiques et import/export. |
| 🗂️ **Tri-fichiers** | Range un dossier dans des sous-dossiers par catégorie : Images, Documents, Vidéos, Musiques, Archives, Code, Exécutables et Autres. |

---

## Mode d’emploi détaillé

### 🧮 Calculette

Calcule des expressions mathématiques sans utiliser le terminal. Le clavier est déjà affiché dans la fenêtre.

**Dans la fenêtre :**

1. Clique sur les touches ou écris directement une expression dans la zone du haut.
2. Utilise les parenthèses, les puissances, la racine, les fonctions et les constantes proposées.
3. Appuie sur = ou sur la touche Entrée pour obtenir le résultat. C efface et ⌫ recule d’un caractère.

**Exemple :** `2 + 3 * (4 - 1)  →  11`

**À retenir :** L’historique conserve les derniers calculs. Le clavier physique fonctionne aussi : Entrée calcule et Échap efface.

### ⏱️ Chrono

Chronomètre persistant avec temps intermédiaires. Son état est conservé même si tu fermes la fenêtre.

**Dans la fenêtre :**

1. Laisse demarrer puis clique sur Exécuter pour lancer le chronomètre.
2. Choisis tour pour enregistrer un temps intermédiaire, ou statut pour consulter le temps écoulé.
3. Choisis arret pour afficher le bilan, ou reset pour tout effacer.

**Exemple :** `demarrer  →  tour  →  arret`

**À retenir :** Les boutons agissent sur un seul chrono local, partagé entre les ouvertures de l’application.

### 🔎 Compare

Compare deux fichiers texte et montre les lignes ajoutées, supprimées et le taux de similarité.

**Dans la fenêtre :**

1. Sélectionne le premier fichier avec le bouton Parcourir.
2. Sélectionne le second fichier, puis règle éventuellement le nombre de lignes de contexte.
3. Clique sur Exécuter pour lire les différences dans la zone Résultat.

**Exemple :** `ancien.txt  ↔  nouveau.txt`

**À retenir :** L’analyse ne modifie aucun des deux fichiers.

### 📐 Convertisseur

Convertit les longueurs, masses, températures, durées, données numériques et vitesses.

**Dans la fenêtre :**

1. Écris la valeur, son unité, le mot en, puis l’unité d’arrivée.
2. La virgule décimale est acceptée. Plusieurs catégories d’unités sont reconnues.
3. Clique sur Exécuter pour afficher la conversion et son détail.

**Exemple :** `5 km en mi  →  3,106855961 mi`

**À retenir :** Autres exemples : 100 c en f, 2,5 go en mo ou 90 km/h en m/s.

### 📅 Dates

Calcule une différence entre deux dates, un âge, un compte à rebours ou une date future/passée.

**Dans la fenêtre :**

1. Choisis l’opération : maintenant, difference, age, rebours ou ajout.
2. Saisis les paramètres au format indiqué dans l’exemple.
3. Clique sur Exécuter pour obtenir le résultat détaillé.

**Exemple :** `age 15/06/1990`

**À retenir :** Les dates s’écrivent JJ/MM/AAAA. Un ajout peut utiliser +100j, +3m ou +2a selon le moteur.

### 💶 Dépenses

Note les dépenses, consulte l’historique, calcule les totaux et supprime une ligne.

**Dans la fenêtre :**

1. Pour ajouter, choisis ajouter et saisis le montant puis une description.
2. Choisis liste pour voir les dépenses, total pour les récapitulatifs, ou supprimer avec un numéro.
3. Les données sont enregistrées localement sur cet appareil.

**Exemple :** `ajouter 12,50 courses au marché`

**À retenir :** La virgule et le point décimal sont acceptés pour le montant.

### 🩺 DepotScore

Audite un dépôt GitHub et affiche un score de qualité avec des conseils : documentation, licence, tests, CI et releases.

**Dans la fenêtre :**

1. Saisis un dépôt sous la forme proprietaire/depot, une URL GitHub, ou le nom d’un compte.
2. Choisis le format de sortie et la plateforme de téléchargement à contrôler.
3. Clique sur Exécuter. Une connexion Internet est nécessaire pour interroger GitHub.

**Exemple :** `Victoiry/Projet  →  score et recommandations`

**À retenir :** Le mode détails affiche le contrôle point par point.

### 🎲 Dés

Lance des dés, joue à pile ou face, tire un nombre ou choisis au hasard parmi plusieurs propositions.

**Dans la fenêtre :**

1. Saisis un tirage dans la notation de jeu, par exemple 2d6+3.
2. Utilise pile, choix suivi de plusieurs mots, ou tirage suivi de deux bornes.
3. Clique sur Exécuter pour obtenir le résultat.

**Exemple :** `2d6+3  ou  choix pizza burger sushi`

**À retenir :** Les tirages utilisent le module secrets de Python pour un aléatoire de qualité cryptographique.

### 🔍 Doublons

Retrouve les fichiers strictement identiques dans un dossier, sans jamais les supprimer.

**Dans la fenêtre :**

1. Choisis le dossier à analyser. Les sous-dossiers sont inclus par défaut.
2. Règle si besoin la taille minimale et l’option d’analyse non récursive.
3. Clique sur Exécuter : les groupes de doublons et l’espace récupérable sont affichés.

**Exemple :** `Analyse de ~/Images  →  groupes de fichiers identiques`

**À retenir :** L’outil est en lecture seule : aucune suppression n’est effectuée.

### 🔗 Encodeur

Encode ou décode du Base64 ou des chaînes destinées à une URL.

**Dans la fenêtre :**

1. Choisis b64 pour Base64 ou url pour les URL.
2. Choisis enc pour encoder ou dec pour décoder, puis saisis le texte.
3. Clique sur Exécuter pour afficher le résultat.

**Exemple :** `b64 + enc + Bonjour  →  Qm9uam91cg==`

**À retenir :** Le décodage attend une entrée valide dans le format choisi.

### 🏃 Petit Garçon Runner

Petit jeu d’arcade : fais sauter le personnage par-dessus les arbres et ramasse les objets.

**Dans la fenêtre :**

1. Appuie sur Espace pour sauter. Le jeu démarre immédiatement.
2. Évite les arbres et ramasse les pièces, billets et donuts.
3. Après un game over, appuie sur R pour recommencer.

**Exemple :** `Espace = saut  ·  R = recommencer`

**À retenir :** La fenêtre du jeu ne demande ni pygame ni installation supplémentaire.

### 🔑 Hachage

Calcule les empreintes MD5, SHA-1, SHA-256 et SHA-512 d’un texte ou d’un fichier.

**Dans la fenêtre :**

1. Saisis un texte, ou choisis un fichier avec Parcourir.
2. Sélectionne un algorithme ou tous pour obtenir toutes les empreintes.
3. Clique sur Exécuter pour afficher les valeurs hexadécimales.

**Exemple :** `Texte bonjour  →  empreinte SHA-256`

**À retenir :** Une empreinte sert à vérifier qu’un contenu n’a pas changé ; ce n’est pas un chiffrement.

### 📝 Mini To-Do

Gère une liste de tâches locale : ajout, consultation, validation et suppression.

**Dans la fenêtre :**

1. Choisis ajouter et saisis le texte de la tâche, puis Exécuter.
2. Choisis liste pour l’afficher, finir avec son numéro pour la cocher, ou supprimer avec son numéro.
3. L’action tout-fini marque toutes les tâches comme terminées.

**Exemple :** `ajouter Préparer la présentation`

**À retenir :** Les tâches sont conservées dans le dossier de données de l’application.

### 📯 Morse

Convertit un texte en code Morse, ou un code Morse en texte.

**Dans la fenêtre :**

1. Saisis un texte ou un code Morse dans la zone prévue.
2. Le sens de conversion est détecté automatiquement.
3. Clique sur Exécuter pour afficher la conversion.

**Exemple :** `SOS  →  ... --- ...`

**À retenir :** En Morse, sépare les lettres par des espaces et les mots par une barre oblique /.

### 📝 Mots

Compte les mots, caractères, lignes et phrases, puis estime le temps de lecture.

**Dans la fenêtre :**

1. Colle ou écris le texte à analyser dans la grande zone.
2. Active l’option des mots-clés si tu veux les termes les plus fréquents.
3. Clique sur Exécuter pour lire les statistiques.

**Exemple :** `Bonjour le monde.  →  3 mots`

**À retenir :** Les mots vides courants sont ignorés dans l’extraction des mots-clés.

### 🔐 Mots de passe

Génère des mots de passe aléatoires avec longueur et types de caractères réglables.

**Dans la fenêtre :**

1. Choisis la longueur et le nombre de propositions.
2. Décoche les chiffres, majuscules ou symboles si un service les refuse.
3. Clique sur Exécuter et copie un mot de passe affiché.

**Exemple :** `Longueur 20, nombre 3  →  trois propositions`

**À retenir :** La génération utilise le module secrets. Évite de réutiliser le même mot de passe sur plusieurs sites.

### 📏 Poids-dossiers

Montre les sous-dossiers les plus volumineux et les plus gros fichiers d’un emplacement.

**Dans la fenêtre :**

1. Choisis le dossier à analyser.
2. Règle la profondeur et le nombre de résultats à afficher.
3. Clique sur Exécuter pour obtenir le classement et les barres de proportion.

**Exemple :** `Dossier personnel, profondeur 2, top 10`

**À retenir :** L’analyse peut prendre un peu de temps sur un dossier contenant beaucoup de fichiers.

### ⏱️ Pomodoro

Lance une session de concentration découpée en périodes de travail et de pause.

**Dans la fenêtre :**

1. Règle la durée de concentration, la durée de pause et le nombre de cycles.
2. Le mode silencieux évite le signal sonore de fin de phase.
3. Clique sur Exécuter. Le bilan apparaît dans la zone Résultat à la fin de la session.

**Exemple :** `25 minutes de travail, 5 minutes de pause, 4 cycles`

**À retenir :** Ferme la fenêtre pour interrompre une session en cours.

### 🏷️ Renomme

Renomme plusieurs fichiers par remplacement de texte ou par numérotation automatique.

**Dans la fenêtre :**

1. Choisis le dossier et le mode : trouver/remplacer ou numeroter.
2. Laisse « Appliquer réellement » décoché pour simuler et vérifier les nouveaux noms.
3. Coche l’option seulement si la simulation est correcte, puis relance.

**Exemple :** `Mode numeroter, préfixe photo  →  photo-001.jpg…`

**À retenir :** La simulation est volontairement le réglage par défaut pour éviter les renommages accidentels.

### 🗃️ Sauvegarde

Crée une archive ZIP d’un dossier ou liste les sauvegardes déjà présentes.

**Dans la fenêtre :**

1. Choisis le dossier à sauvegarder.
2. Choisis éventuellement un dossier de destination, ou laisse le réglage automatique.
3. Clique sur Exécuter. Le mode liste affiche les archives sans rien écrire.

**Exemple :** `Sauvegarde de ~/Documents  →  archive ZIP datée`

**À retenir :** Vérifie l’espace disque disponible avant de sauvegarder un gros dossier.

### ⌨️ ShortAction

Crée des raccourcis clavier personnalisés et associe-les à des actions, avec tableau de bord et statistiques.

**Dans la fenêtre :**

1. Au premier lancement, suis l’assistant pour créer une combinaison.
2. Choisis les touches, les conditions éventuelles, puis l’action à exécuter.
3. Utilise la page Test pour vérifier la détection et Paramètres pour régler l’application.

**Exemple :** `Ctrl + Alt + N  →  ouvrir une application ou un texte`

**À retenir :** Sur macOS, la capture globale nécessite l’autorisation de surveillance de la saisie dans les réglages de confidentialité.

### 🌊 Sillage

Application de mémorisation par répétition espacée : paquets, cartes, révisions, statistiques et import/export.

**Dans la fenêtre :**

1. Ouvre Sillage depuis le tableau de bord : l’interface principale s’affiche dans le navigateur.
2. Crée un paquet et des cartes, ou explore la démo fournie.
3. Lance une session de révision : Sillage planifie les prochaines échéances.

**Exemple :** `Question au recto, réponse au verso, puis notation de la révision`

**À retenir :** Les données restent locales. Le tableau de bord permet aussi de quitter proprement le serveur local.

### 🗂️ Tri-fichiers

Range un dossier dans des sous-dossiers par catégorie : Images, Documents, Vidéos, Musiques, Archives, Code, Exécutables et Autres.

**Dans la fenêtre :**

1. Choisis le dossier à ranger.
2. Laisse « Appliquer réellement » décoché pour voir la simulation.
3. Coche l’option puis Exécuter pour déplacer réellement les fichiers.

**Exemple :** `Téléchargements  →  Images, Documents, Vidéos…`

**À retenir :** Les conflits de noms sont gérés automatiquement avec un numéro, par exemple photo(1).jpg.

---

Les applications sont indépendantes : tu peux installer uniquement celles dont tu as besoin. Les fichiers `.exe` et `.pkg` sont déjà compilés ; il n’est pas nécessaire d’installer Python.
