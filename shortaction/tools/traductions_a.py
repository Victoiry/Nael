# -*- coding: utf-8 -*-
"""Fragment A : navigation, tableau de bord, création, premier lancement, tutoriel."""

TRADUCTIONS = {
    # -- barre latérale --
    "nav.tableau": ("Tableau de bord", "Dashboard"),
    "nav.creer": ("Créer une combinaison", "Create a shortcut"),
    "nav.test": ("Test", "Test"),
    "nav.parametres": ("Paramètres", "Settings"),
    "nav.capture_active": ("Capture active", "Capture active"),
    "nav.capture_arretee": ("Capture arrêtée", "Capture stopped"),
    "nav.capture_aide": ("Cliquer pour démarrer ou arrêter la capture des raccourcis",
                         "Click to start or stop shortcut capture"),
    # -- tableau de bord --
    "dashboard.titre": ("Tableau de bord", "Dashboard"),
    "dashboard.combinaisons_creees": ("Combinaisons créées", "Shortcuts created"),
    "dashboard.utilisees_aujourdhui": ("Utilisées aujourd'hui", "Used today"),
    "dashboard.combinaisons_disponibles": ("Combinaisons disponibles", "Available shortcuts"),
    "dashboard.derniere_utilisee": ("Dernière utilisée", "Last used"),
    "dashboard.dernieres_utilisees": ("Dernières utilisées", "Recently used"),
    "dashboard.modifiees_recemment": ("Modifiées récemment", "Recently modified"),
    "dashboard.graphe_titre": ("Utilisations des 7 derniers jours", "Last 7 days usage"),
    "dashboard.vos_combinaisons": ("Vos combinaisons", "Your shortcuts"),
    "dashboard.aucune": ("Aucune pour l'instant", "None yet"),
    "dashboard.utilisees_fois": ("utilisée {nombre} fois", "used {nombre} times"),
    # -- page création --
    "creer.aide_titre": ("Nouvelle combinaison", "New shortcut"),
    "creer.aide_texte": (
        "L'assistant vous guide en 5 étapes : nombre de touches, conditions "
        "d'utilisation, choix des touches, nom et action, puis enregistrement. "
        "Vos combinaisons sont conservées, même après un redémarrage.",
        "The assistant guides you through 5 steps: number of keys, usage conditions, "
        "key selection, name and action, then saving. Your shortcuts persist across restarts."),
    "creer.nouvelle": ("Créer ma combinaison", "Create my shortcut"),
    "creer.tutoriel_titre": ("Besoin d'aide ?", "Need help?"),
    "creer.tutoriel_texte": (
        "Le tutoriel présente l'interface et chaque étape de création, "
        "en quelques images et en quelques mots.",
        "The tutorial walks you through the interface and every creation step, "
        "in a few pictures and words."),
    "creer.voir_tutoriel": ("Voir le tutoriel", "View the tutorial"),
    # -- premier lancement --
    "premier.lancement_titre": ("Bienvenue sur ShortAction !", "Welcome to ShortAction!"),
    "premier.lancement_texte": (
        "ShortAction est conçu d'abord pour macOS.\n\n"
        "Voulez-vous aussi utiliser ShortAction sur Windows ?",
        "ShortAction is designed primarily for macOS.\n\n"
        "Do you also want to use ShortAction on Windows?"),
    "premier.windows_titre": ("ShortAction sur Windows", "ShortAction on Windows"),
    "premier.windows_texte": (
        "Sur Windows :\n"
        "1. installez la dépendance optionnelle : pip install -r requirements-windows.txt\n"
        "2. dans Paramètres → Clavier, choisissez « Windows (keyboard) ».\n\n"
        "Vous pouvez aussi télécharger la version Windows sur la page GitHub du projet.",
        "On Windows:\n"
        "1. install the optional dependency: pip install -r requirements-windows.txt\n"
        "2. in Settings → Keyboard, choose \"Windows (keyboard)\".\n\n"
        "You can also download the Windows build from the project's GitHub page."),
    "premier.tutoriel_titre": ("Tutoriel", "Tutorial"),
    "premier.tutoriel_proposition": (
        "Voulez-vous découvrir ShortAction avec le tutoriel ?",
        "Would you like to discover ShortAction with the tutorial?"),
    # -- tutoriel --
    "tutoriel.titre": ("Tutoriel ShortAction", "ShortAction tutorial"),
    "tutoriel.precedent": ("Précédent", "Previous"),
    "tutoriel.suivant": ("Suivant", "Next"),
    "tutoriel.commencer": ("C'est parti !", "Let's go!"),
    "tutoriel.fermer": ("Fermer", "Close"),
    "tutoriel.bienvenue_titre": ("Bienvenue 👋", "Welcome 👋"),
    "tutoriel.bienvenue_texte": (
        "ShortAction transforme n'importe quelle combinaison de touches en action : "
        "ouvrir une application, lancer une URL, taper du texte…\n\n"
        "100 % gratuit, 100 % open source, et compatible avec tous les claviers.",
        "ShortAction turns any key combination into an action: open an app, "
        "launch a URL, type text…\n\n"
        "100% free, 100% open source, and compatible with every keyboard."),
    "tutoriel.tableau_titre": ("Le tableau de bord 📊", "The dashboard 📊"),
    "tutoriel.tableau_texte": (
        "Dès le lancement, vous voyez vos statistiques : combinaisons créées, "
        "dernières utilisées, statistiques de la semaine.\n\n"
        "Toute votre liste de combinaisons est juste en dessous, avec recherche, "
        "tri, filtres et colonnes configurables.",
        "From launch you see your stats: shortcuts created, recently used, "
        "weekly statistics.\n\n"
        "Your whole shortcut list is right below, with search, sorting, filters "
        "and configurable columns."),
    "tutoriel.creer_titre": ("Créer une combinaison ✨", "Create a shortcut ✨"),
    "tutoriel.creer_titre_": None,
    "tutoriel.creer_texte": (
        "Cliquez sur « Créer une combinaison » dans la barre latérale : "
        "l'assistant vous pose 5 questions simples.\n\n"
        "Vous pouvez à tout moment modifier ou supprimer une combinaison.",
        "Click \"Create a shortcut\" in the sidebar: the assistant asks you "
        "5 simple questions.\n\n"
        "You can edit or delete a shortcut at any time."),
    "tutoriel.conditions_titre": ("Les conditions 🎯", "Conditions 🎯"),
    "tutoriel.conditions_texte": (
        "Chaque combinaison peut se limiter : à toutes les applications, "
        "à certaines seulement (Safari, Mail…), ou uniquement quand ShortAction "
        "est actif. Vous décidez.",
        "Each shortcut can be limited: to all apps, to specific ones only "
        "(Safari, Mail…), or only when ShortAction is active. You decide."),
    "tutoriel.touches_titre": ("Le choix des touches ⌨️", "Choosing keys ⌨️"),
    "tutoriel.touches_texte": (
        "Appuyez sur les touches que vous voulez : elles s'affichent instantanément "
        "(⇧⌘F8…). Pas à clavier sous la main ? Saisie manuelle, clavier à l'écran "
        "et signalement « cette touche ne fonctionne pas » sont prévus.",
        "Press the keys you want: they appear instantly (⇧⌘F8…). No keyboard handy? "
        "Manual entry, an on-screen keyboard and a \"this key doesn't work\" report "
        "are available."),
    "tutoriel.test_titre": ("Tester 🧪", "Testing 🧪"),
    "tutoriel.test_texte": (
        "L'onglet Test affiche vos touches en temps réel et confirme quand une "
        "combinaison enregistrée est reconnue. Idéal pour vérifier avant d'utiliser.",
        "The Test tab shows your keys in real time and confirms when a saved "
        "shortcut is recognized. Perfect to check before using."),
    "tutoriel.parametres_titre": ("Personnaliser ⚙️", "Customize ⚙️"),
    "tutoriel.parametres_texte": (
        "Thème clair ou sombre, couleur d'accent, taille, densité, langue, "
        "profils, export/import : tout est réglable dans Paramètres.\n\n"
        "Bonne utilisation de ShortAction ! 🎉",
        "Light or dark theme, accent color, size, density, language, profiles, "
        "export/import: everything is adjustable in Settings.\n\n"
        "Enjoy ShortAction! 🎉"),
}

# retire les clés techniques de test
TRADUCTIONS = {k: v for k, v in TRADUCTIONS.items() if v is not None and not k.endswith("_")}
