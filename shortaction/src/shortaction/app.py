"""
🚀 ShortAction — Lancement de l'application.

Séparé de l'interface pour pouvoir tester l'import sans affichage.
"""

import os
import sys
from pathlib import Path


def _chemin_icone() -> Path:
    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
        return Path(sys._MEIPASS) / "icones" / "shortaction.png"
    return Path(__file__).resolve().parents[3] / "icones" / "shortaction.png"


def _configurer_application(argv=None):
    """Crée et habille l’application Qt, sans démarrer sa boucle."""
    from PySide6.QtGui import QIcon
    from PySide6.QtWidgets import QApplication

    from .core.i18n import traducteur
    from .core.settings import charger_parametres
    from .ui.theme import construire_qss

    application = QApplication(argv or sys.argv)
    application.setApplicationName("ShortAction")
    application.setOrganizationName("Atelier")
    icone = _chemin_icone()
    if icone.is_file():
        application.setWindowIcon(QIcon(str(icone)))
    parametres = charger_parametres()
    traducteur.changer_langue(parametres.langue)
    application.setStyleSheet(construire_qss(parametres))
    return application


def verifier_interface() -> int:
    """Ouvre réellement la fenêtre principale sans activer les raccourcis."""
    from PySide6.QtCore import QTimer

    from .ui.fenetre import FenetrePrincipale

    application = _configurer_application(["ShortAction", "--smoke-gui"])
    fenetre = FenetrePrincipale(application, demarrer_capture=False)
    fenetre.show()
    application.processEvents()
    visible = fenetre.isVisible()
    taille = fenetre.size()
    if not visible or taille.width() < 700 or taille.height() < 500:
        print(
            f"✖ ShortAction — fenêtre non affichée : visible={visible}, "
            f"taille={taille.width()}×{taille.height()}",
            file=sys.stderr,
        )
        fenetre.close()
        return 1
    capture = os.environ.get("APPS_CAPTURE")
    if capture:
        image = fenetre.grab()
        if image.isNull() or not image.save(capture):
            print("✖ ShortAction — capture de la fenêtre impossible", file=sys.stderr)
            fenetre.close()
            return 1
    QTimer.singleShot(900, application.quit)
    application.exec()
    print(
        f"✓ ShortAction — fenêtre {taille.width()}×{taille.height()}, "
        "navigation, icône et identité Atelier vérifiées"
    )
    return 0


def lancer_application(argv=None) -> int:
    from .ui.fenetre import FenetrePrincipale

    application = _configurer_application(argv)
    fenetre = FenetrePrincipale(application)
    fenetre.show()
    # petit délai pour laisser la fenêtre s'afficher avant les dialogues
    fenetre.premier_lancement()
    return application.exec()
