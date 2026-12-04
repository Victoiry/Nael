"""
🎨 ShortAction — Thème de l'interface (QSS).

Construit une feuille de style à partir des réglages : thème clair/sombre,
couleur d'accent personnalisée, taille de l'interface et densité.
"""

from PySide6.QtGui import QColor


def _melanger(couleur_a: str, couleur_b: str, proportion: float) -> str:
    """Mélange deux couleurs hex (proportion = part de A)."""
    a = QColor(couleur_a)
    b = QColor(couleur_b)
    r = round(a.red() * proportion + b.red() * (1 - proportion))
    v = round(a.green() * proportion + b.green() * (1 - proportion))
    bl = round(a.blue() * proportion + b.blue() * (1 - proportion))
    return f"#{r:02x}{v:02x}{bl:02x}"


def _assombrir(couleur: str, factor: float) -> str:
    return _melanger(couleur, "#000000", factor)


def _eclaircir(couleur: str, factor: float) -> str:
    return _melanger(couleur, "#ffffff", factor)


PALETTES = {
    "clair": {
        "fond": "#f4f5f7",
        "carte": "#ffffff",
        "texte": "#1c1e21",
        "texte_doux": "#6b7280",
        "bordure": "#e2e4e8",
        "survol": "#eceef1",
        "selection": None,      # rempli avec l'accent
        "barre_laterale": "#ffffff",
    },
    "sombre": {
        "fond": "#191b1f",
        "carte": "#22252a",
        "texte": "#e8eaed",
        "texte_doux": "#9aa0a6",
        "bordure": "#33373d",
        "survol": "#2b2f35",
        "selection": None,
        "barre_laterale": "#1f2226",
    },
}


def couleur_selection(palette: dict, accent: str, sombre: bool) -> str:
    """Couleur de sélection lisible selon le thème."""
    if sombre:
        return _assombrir(accent, 0.55)
    return _eclaircir(accent, 0.82)


def construire_qss(parametres) -> str:
    """Génère la feuille de style complète d'après les réglages."""
    sombre = parametres.theme == "sombre"
    palette = dict(PALETTES["sombre" if sombre else "clair"])
    accent = parametres.couleur_accent or "#4f8cff"
    palette["selection"] = couleur_selection(palette, accent, sombre)

    # Taille de l'interface (80 % à 150 %)
    echelle = max(80, min(150, int(parametres.taille_interface))) / 100.0
    police = round(13 * echelle)
    # Densité
    compacte = parametres.densite == "compacte"
    pad_carte = "14px" if compacte else "20px"
    pad_bouton_v = f"{round(5 * echelle)}px"
    pad_bouton_h = f"{round(12 * echelle)}px"
    hauteur_ligne = "30px" if compacte else "38px"
    rayons = "10px"

    accent_sur_texte = "#ffffff" if QColor(accent).lightness() < 140 else "#1c1e21"
    survol_doux = _melanger(palette["survol"], palette["carte"], 0.5)

    return f"""
* {{
    font-size: {police}px;
    color: {palette["texte"]};
}}
QWidget {{
    background: {palette["fond"]};
}}
QLabel {{ background: transparent; }}

/* -- Barre latérale -- */
#BarreLaterale {{
    background: {palette["barre_laterale"]};
    border-right: 1px solid {palette["bordure"]};
}}
#BarreLaterale QLabel {{ color: {palette["texte_doux"]}; }}
QPushButton#NavBouton {{
    background: transparent;
    border: none;
    border-radius: 8px;
    padding: {pad_bouton_v} {pad_bouton_h};
    text-align: left;
    font-size: {round(police * 1.05)}px;
    color: {palette["texte"]};
}}
QPushButton#NavBouton:hover {{ background: {survol_doux}; }}
QPushButton#NavBouton[actif="true"] {{
    background: {palette["selection"]};
    color: {accent if not sombre else _eclaircir(accent, 0.75)};
    font-weight: 600;
}}
#EtatCapture {{
    background: transparent;
    border: none;
    border-radius: 8px;
    padding: 8px {pad_bouton_h};
    text-align: left;
    color: {palette["texte_doux"]};
}}
#EtatCapture:hover {{ background: {survol_doux}; }}

/* -- Cartes -- */
QFrame#Carte {{
    background: {palette["carte"]};
    border: 1px solid {palette["bordure"]};
    border-radius: {rayons};
}}
QFrame#Carte QLabel#CarteTitre {{
    color: {palette["texte_doux"]};
    font-size: {round(police * 0.92)}px;
    font-weight: 600;
}}
QLabel#GrandChiffre {{
    font-size: {round(police * 2.3)}px;
    font-weight: 700;
    color: {accent};
    background: transparent;
}}
QLabel#PetitTexte {{ color: {palette["texte_doux"]}; background: transparent; }}

/* -- Boutons -- */
QPushButton#Principal {{
    background: {accent};
    color: {accent_sur_texte};
    border: none;
    border-radius: 8px;
    padding: {pad_bouton_v} {round(18 * echelle)}px;
    font-weight: 600;
}}
QPushButton#Principal:hover {{ background: {_eclaircir(accent, 0.12)}; }}
QPushButton#Principal:disabled {{ background: {palette["bordure"]}; color: {palette["texte_doux"]}; }}
QPushButton#Secondaire {{
    background: transparent;
    border: 1px solid {palette["bordure"]};
    border-radius: 8px;
    padding: {pad_bouton_v} {round(14 * echelle)}px;
}}
QPushButton#Secondaire:hover {{ background: {survol_doux}; }}
QPushButton#Lien {{
    background: transparent;
    border: none;
    color: {accent};
    text-align: left;
    padding: 2px 4px;
}}
QPushButton#Lien:hover {{ text-decoration: underline; }}
QPushButton#Danger {{
    background: transparent;
    border: 1px solid #d9534f;
    color: #d9534f;
    border-radius: 8px;
    padding: {pad_bouton_v} {round(14 * echelle)}px;
}}
QPushButton#Danger:hover {{ background: {_melanger("#d9534f", palette["carte"], 0.15)}; }}

/* -- Champs -- */
QLineEdit, QPlainTextEdit, QSpinBox, QComboBox {{
    background: {palette["carte"]};
    border: 1px solid {palette["bordure"]};
    border-radius: 8px;
    padding: {pad_bouton_v} {pad_bouton_h};
    selection-background-color: {accent};
    selection-color: {accent_sur_texte};
}}
QLineEdit:focus, QPlainTextEdit:focus, QSpinBox:focus, QComboBox:focus {{
    border: 1.5px solid {accent};
}}
QComboBox::drop-down {{ border: none; width: 22px; }}
QComboBox QAbstractItemView {{
    background: {palette["carte"]};
    border: 1px solid {palette["bordure"]};
    selection-background-color: {palette["selection"]};
    selection-color: {palette["texte"]};
}}
QCheckBox, QRadioButton {{ background: transparent; spacing: 8px; }}
QCheckBox::indicator, QRadioButton::indicator {{ width: 16px; height: 16px; }}

/* -- Table -- */
QTableWidget {{
    background: {palette["carte"]};
    border: 1px solid {palette["bordure"]};
    border-radius: {rayons};
    gridline-color: {palette["bordure"]};
}}
QTableWidget::item {{
    padding: {round(6 * echelle)}px {round(10 * echelle)}px;
    border: none;
}}
QTableWidget::item:selected {{ background: {palette["selection"]}; color: {palette["texte"]}; }}
QHeaderView::section {{
    background: {palette["fond"]};
    border: none;
    border-bottom: 1px solid {palette["bordure"]};
    padding: {round(8 * echelle)}px {round(10 * echelle)}px;
    font-weight: 600;
    color: {palette["texte_doux"]};
}}
QTableCornerButton::section {{ background: {palette["fond"]}; border: none; }}

/* -- Listes -- */
QListWidget {{
    background: {palette["carte"]};
    border: 1px solid {palette["bordure"]};
    border-radius: {rayons};
}}
QListWidget::item {{ padding: 6px 10px; border: none; }}
QListWidget::item:selected {{ background: {palette["selection"]}; color: {palette["texte"]}; }}

/* -- Onglets -- */
QTabWidget::pane {{ border: none; }}
QTabBar::tab {{
    background: transparent;
    padding: {round(8 * echelle)}px {round(14 * echelle)}px;
    border-bottom: 2px solid transparent;
    color: {palette["texte_doux"]};
}}
QTabBar::tab:selected {{
    color: {accent};
    border-bottom: 2px solid {accent};
    font-weight: 600;
}}

/* -- Divers -- */
QScrollBar:vertical {{ background: transparent; width: 10px; margin: 2px; }}
QScrollBar::handle:vertical {{ background: {palette["bordure"]}; border-radius: 5px; min-height: 30px; }}
QScrollBar::handle:vertical:hover {{ background: {palette["texte_doux"]}; }}
QScrollBar::add-line, QScrollBar::sub-line {{ height: 0; width: 0; }}
QToolTip {{
    background: {palette["carte"]};
    color: {palette["texte"]};
    border: 1px solid {palette["bordure"]};
    border-radius: 6px;
    padding: 6px;
}}
QSlider::groove:horizontal {{ height: 5px; border-radius: 2px; background: {palette["bordure"]}; }}
QSlider::handle:horizontal {{
    background: {accent}; width: 16px; height: 16px;
    margin: -6px 0; border-radius: 8px;
}}
#ChampTouches {{
    background: {palette["carte"]};
    border: 2px dashed {palette["bordure"]};
    border-radius: {rayons};
    padding: {round(14 * echelle)}px;
    font-size: {round(police * 1.5)}px;
    font-weight: 600;
}}
#ChampTouches:focus, #ChampTouches[capture="true"] {{ border-color: {accent}; }}
#BandeauReconnue {{
    background: {palette["selection"]};
    border: 1px solid {accent};
    border-radius: {rayons};
    padding: {pad_carte};
    font-weight: 600;
}}
"""
