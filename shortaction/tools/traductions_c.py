# -*- coding: utf-8 -*-
"""Fragment C : paramètres et liste des combinaisons."""

TRADUCTIONS = {
    # -- liste des combinaisons --
    "liste.rechercher": ("Rechercher (nom, description, touches…)", "Search (name, description, keys…)"),
    "liste.filtre_toutes": ("Toutes", "All"),
    "liste.filtre_actives": ("Actives", "Active"),
    "liste.filtre_inactives": ("Inactives", "Inactive"),
    "liste.filtre_avec_action": ("Avec action", "With action"),
    "liste.filtre_sans_action": ("Sans action", "Without action"),
    "liste.tri_modifie": ("Tri : modification", "Sort: modified"),
    "liste.tri_nom": ("Tri : nom", "Sort: name"),
    "liste.tri_touches": ("Tri : touches", "Sort: keys"),
    "liste.tri_utilisations": ("Tri : utilisations", "Sort: usage"),
    "liste.ordre_inverto": ("Inverser l'ordre de tri", "Toggle sort direction"),
    "liste.colonnes": ("Colonnes", "Columns"),
    "liste.colonne_nom": ("Nom", "Name"),
    "liste.colonne_description": ("Description", "Description"),
    "liste.colonne_touches": ("Touches", "Keys"),
    "liste.colonne_utilisations": ("Aujourd'hui", "Today"),
    "liste.colonne_action": ("Action", "Action"),
    "liste.colonne_conditions": ("Conditions", "Conditions"),
    "liste.colonne_modifie_le": ("Modifiée le", "Modified on"),
    "liste.modifier": ("Modifier", "Edit"),
    "liste.supprimer": ("Supprimer", "Delete"),
    "liste.supprimer_confirmation": ("Supprimer définitivement « {nom} » ?",
                                     "Permanently delete \"{nom}\"?"),
    "liste.vide": ("Aucune combinaison ne correspond. Cliquez sur « Créer une combinaison » "
                   "pour commencer !",
                   "No matching shortcut. Click \"Create a shortcut\" to start!"),
    "liste.condition_toutes": ("Toutes les applications", "All applications"),
    "liste.condition_applications": ("Applications : {liste}", "Apps: {liste}"),
    "liste.condition_shortaction": ("ShortAction actif", "ShortAction active"),
    "liste.condition_personnalisee": ("Personnalisée", "Custom"),
    # -- paramètres --
    "reglages.titre": ("Paramètres", "Settings"),
    "reglages.onglet_general": ("Général", "General"),
    "reglages.onglet_apparence": ("Apparence", "Appearance"),
    "reglages.onglet_langue": ("Langue", "Language"),
    "reglages.onglet_clavier": ("Clavier", "Keyboard"),
    "reglages.onglet_combinaisons": ("Combinaisons", "Shortcuts"),
    "reglages.onglet_tutoriel": ("Tutoriel", "Tutorial"),
    "reglages.onglet_donnees": ("Données", "Data"),
    "reglages.onglet_avance": ("Avancé", "Advanced"),
    # général
    "reglages.profil": ("Profil actif", "Active profile"),
    "reglages.profil_nouveau": ("Nouveau profil", "New profile"),
    "reglages.profil_aide": (
        "Un profil est un ensemble complet de combinaisons (ex. « Maison », « Travail »). "
        "Vous pouvez en créer autant que voulu et les exporter/importer.",
        "A profile is a complete set of shortcuts (e.g. \"Home\", \"Work\"). "
        "Create as many as you want and export/import them."),
    "reglages.profil_nom_demande": ("Nom du nouveau profil :", "Name of the new profile:"),
    "reglages.profil_invalide": ("Profil invalide", "Invalid profile"),
    "reglages.profil_invalide_texte": (
        "Choisissez un nom de profil différent de « défaut » et sans espace au début.",
        "Pick a profile name other than \"default\", without leading spaces."),
    "reglages.notifications": ("Autoriser les notifications de ShortAction",
                               "Allow ShortAction notifications"),
    "reglages.lancement_auto_macos": (
        "Pour lancer ShortAction automatiquement à l'ouverture de session : "
        "Réglages Système → Général → Ouverture de session → ajoutez ShortAction.",
        "To launch ShortAction automatically at login: System Settings → General → "
        "Login Items → add ShortAction."),
    # apparence
    "reglages.theme": ("Thème", "Theme"),
    "reglages.theme_clair": ("Clair", "Light"),
    "reglages.theme_sombre": ("Sombre", "Dark"),
    "reglages.couleur_accent": ("Couleur d'accent", "Accent color"),
    "reglages.couleur_choisir": ("Choisir…", "Choose…"),
    "reglages.taille": ("Taille de l'interface", "Interface size"),
    "reglages.densite": ("Densité d'affichage", "Display density"),
    "reglages.densite_compacte": ("Compacte", "Compact"),
    "reglages.densite_confortable": ("Confortable", "Comfortable"),
    "reglages.animations": ("Animations de l'interface", "Interface animations"),
    # langue
    "reglages.langue": ("Langue de l'application", "Application language"),
    "reglages.langue_aide": (
        "L'interface se met à jour immédiatement. Une nouvelle langue s'ajoute "
        "facilement : un simple fichier JSON dans translations/.",
        "The interface updates immediately. Adding a language is easy: "
        "a single JSON file in translations/."),
    "reglages.langue_appliquee": ("Langue appliquée ✔", "Language applied ✔"),
    "reglages.reglages_importes": ("Paramètres importés ✔", "Settings imported ✔"),
    # clavier
    "reglages.backend": ("Méthode de détection des touches", "Key detection method"),
    "reglages.backend_auto": ("Automatique (recommandé)", "Automatic (recommended)"),
    "reglages.backend_simulation": ("Simulation (tests sans capture système)",
                                    "Simulation (testing without system capture)"),
    "reglages.backend_aide": (
        "macOS utilise CGEventTap (écoute seule, aucune touche n'est bloquée). "
        "Windows nécessite la bibliothèque optionnelle « keyboard ».",
        "macOS uses CGEventTap (listen-only, no key is blocked). "
        "Windows requires the optional \"keyboard\" library."),
    "reglages.avertir_entree_securisee": (
        "M'averdir quand l'entrée sécurisée est active (champs de mot de passe)",
        "Warn me when secure input is active (password fields)"),
    # combinaisons
    "reglages.tri_defaut": ("Tri par défaut de la liste", "Default list sorting"),
    "reglages.colonnes": ("Colonnes visibles par défaut", "Default visible columns"),
    # tutoriel
    "reglages.tutoriel_revoir": ("📖  Revoir le tutoriel", "📖  View the tutorial again"),
    "reglages.tutoriel_reafficher": ("Me proposer le tutoriel au prochain lancement",
                                     "Offer the tutorial at next launch"),
    # données
    "reglages.donnees_emplacement": ("Dossier de données", "Data folder"),
    "reglages.ouvrir_dossier": ("Ouvrir", "Open"),
    "reglages.profil_exporter": ("Exporter le profil…", "Export profile…"),
    "reglages.profil_importer": ("Importer un profil…", "Import profile…"),
    "reglages.reglages_exporter": ("Exporter les paramètres…", "Export settings…"),
    "reglages.reglages_importer": ("Importer les paramètres…", "Import settings…"),
    "reglages.exporte": ("Export réussi", "Export successful"),
    "reglages.exporte_texte": ("Profil exporté vers :\n{chemin}", "Profile exported to:\n{chemin}"),
    "reglages.importe": ("Import réussi", "Import successful"),
    "reglages.importe_texte": ("{nombre} combinaison(s) importée(s).",
                               "{nombre} shortcut(s) imported."),
    "reglages.fichier_invalide": ("Fichier invalide (JSON attendu).", "Invalid file (JSON expected)."),
    "reglages.tout_reinitialiser": ("Tout réinitialiser", "Reset everything"),
    "reglages.tout_reinitialiser_confirmation": (
        "Cela va supprimer TOUTES vos combinaisons, statistiques et paramètres.\n\n"
        "Penser à exporter vos profils avant. Continuer ?",
        "This will delete ALL your shortcuts, statistics and settings.\n\n"
        "Consider exporting your profiles first. Continue?"),
    "reglages.tout_reinitialiser_confirmation_2": (
        "Dernière confirmation : cette action est irréversible.",
        "Final confirmation: this action cannot be undone."),
    "reglages.reinitialise": ("Réinitialisation terminée", "Reset complete"),
    "reglages.reinitialise_texte": ("ShortAction est revenu à son état initial.",
                                    "ShortAction is back to its initial state."),
    # avancé
    "reglages.infos_techniques": ("Informations techniques", "Technical information"),
    'reglages.plateforme': ('Plateforme', 'Platform'),
    'reglages.backend_courant': ('Backend clavier', 'Keyboard backend'),
    'reglages.donnees': ('Dossier de données', 'Data folder'),
    "reglages.combinaisons_count": ("{nombre} combinaison(s) dans ce profil",
                                    "{nombre} shortcut(s) in this profile"),
    "reglages.profil_courant": ("Profil courant", "Current profile"),
    "reglages.aucun": ("aucun", "none"),
    'reglages.permissions_macos': ('Permissions macOS', 'macOS permissions'),
    'reglages.permission_verifier': ('Vérifier la permission', 'Check permission'),
    'reglages.permission_demander': ('Demander la permission', 'Request permission'),
    'reglages.permission_ouvrir': ('Ouvrir les réglages…', 'Open settings…'),
    'reglages.permission_ok': ('Permission « Suivi de la saisie » accordée ✔', '"Input Monitoring" permission granted ✔'),
    "reglages.permission_manque_aide": (
        "ShortAction a besoin de la permission « Suivi de la saisie » "
        "(Réglages Système → Confidentialité et sécurité). "
        "Voir Paramètres → Avancé.",
        "ShortAction needs the \"Input Monitoring\" permission "
        "(System Settings → Privacy & Security). See Settings → Advanced."),
    "reglages.permission_demandee": ("Demande envoyée : autorisez ShortAction dans la fenêtre système.",
                                     "Request sent: allow ShortAction in the system window."),
    "reglages.permission_indisponible": ("Disponible uniquement sur macOS.", "macOS only."),
    'reglages.journal': ('Journal des événements', 'Event log'),
    'reglages.journal_effacer': ('Effacer le journal', 'Clear log'),
}

TRADUCTIONS = {k: v for k, v in TRADUCTIONS.items() if v is not None and not k.endswith("_")}
