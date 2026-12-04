# -*- coding: utf-8 -*-
"""Fragment B : assistant, capture de touches, page test, actions."""

TRADUCTIONS = {
    # -- assistant --
    "assistant.titre": ("Créer une combinaison", "Create a shortcut"),
    "assistant.titre_modifier": ("Modifier la combinaison", "Edit shortcut"),
    "assistant.annuler": ("Annuler", "Cancel"),
    "assistant.precedent": ("Précédent", "Previous"),
    "assistant.suivant": ("Suivant", "Next"),
    "assistant.enregistrer": ("Enregistrer", "Save"),
    "assistant.enregistre": ("Combinaison enregistrée ✔", "Shortcut saved ✔"),
    "assistant.etape1_titre": ("Étape 1 — Nombre de touches", "Step 1 — Number of keys"),
    "assistant.etape1_intro": (
        "Combien de touches voulez-vous utiliser pour votre combinaison ? "
        "Choisissez un nombre entre 1 et 8.",
        "How many keys do you want to use for your shortcut? Choose a number between 1 and 8."),
    "assistant.etape1_aide": (
        "Exemple : ⌘ + F8 compte pour 2 touches. Plus il y a de touches, "
        "moins votre combinaison risque d'entrer en conflit avec le système.",
        "Example: ⌘ + F8 counts as 2 keys. The more keys, the less likely "
        "your shortcut conflicts with the system."),
    "assistant.etape2_titre": ("Étape 2 — Conditions", "Step 2 — Conditions"),
    "assistant.etape2_intro": (
        "Quand votre combinaison doit-elle fonctionner ?",
        "When should your shortcut work?"),
    "assistant.condition_toutes": ("Toutes les applications", "All applications"),
    "assistant.condition_applications": ("Uniquement certaines applications", "Only certain applications"),
    "assistant.condition_applications_exemple": ("Safari, Mail, Notes (séparées par des virgules)",
                                                 "Safari, Mail, Notes (comma separated)"),
    "assistant.condition_shortaction": ("Uniquement quand ShortAction est actif", "Only when ShortAction is active"),
    "assistant.condition_personnalisee": ("Condition personnalisée", "Custom condition"),
    "assistant.condition_personnalisee_exemple": (
        "Décrivez votre condition (ex. « seulement pendant une réunion »). "
        "Elle est enregistrée et pourra être évaluée dans une future version.",
        "Describe your condition (e.g. \"only during a meeting\"). It is saved "
        "and can be evaluated in a future version."),
    "assistant.etape3_titre": ("Étape 3 — Touches", "Step 3 — Keys"),
    "assistant.etape3_intro": (
        "Appuyez sur les touches de votre combinaison : elles apparaissent ici. "
        "Vous pouvez aussi saisir manuellement ou utiliser le clavier à l'écran.",
        "Press the keys of your shortcut: they appear here. You can also type "
        "manually or use the on-screen keyboard."),
    "assistant.etape4_titre": ("Étape 4 — Détails", "Step 4 — Details"),
    "assistant.etape4_nom": ("Nom de la combinaison", "Shortcut name"),
    "assistant.etape4_nom_exemple": ('Ouvrir Safari', 'Open Safari'),
    "assistant.etape4_description": ("Description (facultatif)", "Description (optional)"),
    "assistant.etape4_action": ("Action à effectuer", "Action to perform"),
    "assistant.etape4_active": ("Activer cette combinaison", "Enable this shortcut"),
    "assistant.etape5_titre": ("Étape 5 — Récapitulatif", "Step 5 — Summary"),
    "assistant.etape5_intro": (
        "Vérifiez les informations, puis enregistrez. Tout est conservé, "
        "même après un redémarrage de l'ordinateur.",
        "Check the details, then save. Everything persists, even after a restart."),
    "assistant.recap_applications": ("Applications : {liste}", "Applications: {liste}"),
    "assistant.recap_nom": ("Nom", "Name"),
    "assistant.recap_description": ("Description", "Description"),
    "assistant.recap_touches": ("Touches", "Keys"),
    "assistant.recap_action": ("Action", "Action"),
    "assistant.recap_condition": ("Conditions", "Conditions"),
    "assistant.recap_active": ("Active", "Active"),
    "assistant.choisir_chemin": ("Choisir un fichier ou dossier", "Choose a file or folder"),
    "assistant.touches_manquantes": ("Touches manquantes", "Missing keys"),
    "assistant.touches_manquantes_texte": (
        "Choisissez au moins une touche à l'étape précédente.",
        "Pick at least one key in the previous step."),
    "assistant.nombre_inhabituel": ("Nombre de touches inhabituel", "Unusual key count"),
    "assistant.nombre_inhabituel_texte": (
        "Vous avez annoncé {annonce} touche(s), mais en avez pressé {reel}.\n\n"
        "Continuer quand même ?",
        "You said {annonce} key(s), but pressed {reel}.\n\nContinue anyway?"),
    "assistant.nom_manquant": ("Nom manquant", "Missing name"),
    "assistant.nom_manquant_texte": ("Donnez un nom à votre combinaison.", "Give your shortcut a name."),
    "assistant.conflit": ("Conflit détecté", "Conflict detected"),
    "assistant.conflit_texte": (
        "Attention : « {nom} » utilise déjà cette combinaison.\n"
        "Les deux resteront actives ; la première trouvée sera déclenchée.",
        "Warning: \"{nom}\" already uses this shortcut.\n"
        "Both stay active; the first one found will trigger."),
    # -- capture --
    "capture.aide": ("Cliquez ici puis appuyez sur vos touches… (Échap pour effacer)",
                     "Click here then press your keys… (Esc to clear)"),
    "capture.vide": ("Aucune touche…", "No keys yet…"),
    "capture.clavier_ecran": ("🖱️  Clavier à l'écran (souris)", '🖱️  On-screen keyboard (mouse)'),
    "capture.manuel_exemple": ('ou saisissez manuellement : cmd+shift+f8', 'or type manually: cmd+shift+f8'),
    "capture.manuel_ajouter": ('Ajouter', 'Add'),
    "capture.manuel_inconnu": ("Touche inconnue : {touches}. Vérifiez l'orthographe (ex. cmd, f8, enter, up…).", 'Unknown key: {touches}. Check the spelling (e.g. cmd, f8, enter, up…).'),
    "capture.effacer": ('Tout effacer', 'Clear all'),
    "capture.signaler": ('🚩 Cette touche ne fonctionne pas ?', "🚩 This key doesn't work?"),
    "capture.signaler_titre": ('Touche non détectée', 'Key not detected'),
    "capture.signaler_texte": (
        "Certaines touches sont réservées par le système (ex. ⌘ Espace pour Spotlight) "
        "ou gérées au matériel (rétroéclairage, volume sur certains claviers).\n\n"
        "Essayez une autre touche, ou signalez-le au projet GitHub pour que "
        "nous ajoutions le support :\ngithub.com/Victoiry/Nael → ShortAction → Issues.",
        "Some keys are reserved by the system (e.g. ⌘ Space for Spotlight) or "
        "handled at hardware level (backlight, volume on some keyboards).\n\n"
        "Try another key, or report it on the GitHub project so we can add support:\n"
        "github.com/Victoiry/Nael → ShortAction → Issues."),
    # -- page test --
    "test.demarrer": ("▶  Démarrer la capture", "▶  Start capture"),
    "test.arreter": ("⏹  Arrêter la capture", "⏹  Stop capture"),
    "test.statut_actif": ('Capture en cours via {backend}. Appuyez sur une combinaison !', 'Capturing via {backend}. Press a shortcut!'),
    "test.statut_arrete": ('Capture arrêtée ({message}).', 'Capture stopped ({message}).'),
    "test.statut_inactif": ('Capture arrêtée. Backend disponible : {backend}.', 'Capture stopped. Available backend: {backend}.'),
    "test.touche_courante": ('Touches détectées', 'Detected keys'),
    "test.reconnue": ('✅ Combinaison reconnue : {nom}  ({touches})', '✅ Shortcut recognized: {nom}  ({touches})'),
    "test.evenements": ('Derniers événements :', 'Recent events:'),
    "test.entree_securisee": ('🔒 Entrée sécurisée active (mot de passe…) : ShortAction est en pause pour votre sécurité.', '🔒 Secure input is active (password…): ShortAction is paused for your security.'),
    # -- actions --
    "actions.rien": ("Aucune action (test seulement)", "No action (testing only)"),
    "actions.ouvrir_app": ("Ouvrir une application", "Open an application"),
    "actions.ouvrir_url": ("Ouvrir une URL", "Open a URL"),
    "actions.ouvrir_chemin": ("Ouvrir un fichier ou dossier", "Open a file or folder"),
    "actions.lancer_commande": ("Lancer une commande", "Run a command"),
    "actions.ecrire_texte": ("Taper du texte", "Type text"),
    "actions.notification": ("Afficher une notification", "Show a notification"),
    "actions.param_application": ("Nom de l'application (ex. Safari)", 'Application name (e.g. Safari)'),
    "actions.param_url": ('Adresse web (ex. https://github.com)', 'Web address (e.g. https://github.com)'),
    "actions.param_chemin": ('Chemin du fichier ou dossier', 'File or folder path'),
    "actions.param_commande": ('Commande (ex. open -a Safari)', 'Command (e.g. open -a Safari)'),
    "actions.param_texte": ('Texte à taper', 'Text to type'),
    "actions.param_message": ('Message de la notification', 'Notification message'),
}
