"""
🚀 ShortAction — Lancement de l'application.

Séparé de l'interface pour pouvoir tester l'import sans affichage.
"""

import sys


def lancer_application(argv=None) -> int:
    from PySide6.QtWidgets import QApplication

    from .core.i18n import traducteur
    from .core.settings import charger_parametres
    from .ui.fenetre import FenetrePrincipale
    from .ui.theme import construire_qss

    application = QApplication(argv or sys.argv)
    application.setApplicationName("ShortAction")
    application.setOrganizationName("ShortAction")

    parametres = charger_parametres()
    traducteur.changer_langue(parametres.langue)
    application.setStyleSheet(construire_qss(parametres))

    fenetre = FenetrePrincipale(application)
    fenetre.show()
    # petit délai pour laisser la fenêtre s'afficher avant les dialogues
    fenetre.premier_lancement()
    return application.exec()
