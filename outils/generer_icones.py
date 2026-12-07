#!/usr/bin/env python3
"""Génère les icônes PNG, ICO et ICNS des applications."""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

RACINE = Path(__file__).resolve().parents[1]
DOSSIER = RACINE / "icones"

ICONES = {
    "calculette": ("CA", "#4f46e5", "#7c3aed"),
    "chrono": ("CH", "#0891b2", "#2563eb"),
    "compare": ("CP", "#0f766e", "#14b8a6"),
    "convertisseur": ("CV", "#7c3aed", "#db2777"),
    "dates": ("DA", "#ea580c", "#f59e0b"),
    "depenses": ("DE", "#15803d", "#65a30d"),
    "depotscore": ("DS", "#0369a1", "#06b6d4"),
    "des": ("DÉ", "#be123c", "#f97316"),
    "doublons": ("DO", "#4338ca", "#8b5cf6"),
    "encodeur": ("EN", "#0e7490", "#22d3ee"),
    "garcon-runner": ("GR", "#c2410c", "#facc15"),
    "hachage": ("HA", "#374151", "#64748b"),
    "minitodo": ("MT", "#0f766e", "#34d399"),
    "morse": ("MO", "#92400e", "#f59e0b"),
    "mots": ("MO", "#1d4ed8", "#60a5fa"),
    "mots-de-passe": ("MP", "#7e22ce", "#c084fc"),
    "poids-dossiers": ("PD", "#a16207", "#fbbf24"),
    "pomodoro": ("PO", "#dc2626", "#fb7185"),
    "renomme": ("RE", "#0369a1", "#38bdf8"),
    "sauvegarde": ("SA", "#475569", "#94a3b8"),
    "shortaction": ("SA", "#6d28d9", "#ec4899"),
    "sillage": ("SI", "#0e7490", "#2dd4bf"),
    "tri-fichiers": ("TF", "#166534", "#4ade80"),
}


def _couleur(hexadecimal: str) -> tuple[int, int, int]:
    valeur = hexadecimal.lstrip("#")
    return tuple(int(valeur[i:i + 2], 16) for i in (0, 2, 4))


def _police(taille: int) -> ImageFont.FreeTypeFont:
    for chemin in (
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
        "C:/Windows/Fonts/arialbd.ttf",
    ):
        if Path(chemin).is_file():
            return ImageFont.truetype(chemin, taille)
    return ImageFont.load_default()


def _icone(initiales: str, debut: str, fin: str) -> Image.Image:
    taille = 512
    image = Image.new("RGBA", (taille, taille), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    haut = _couleur(debut)
    bas = _couleur(fin)
    for y in range(taille):
        ratio = y / (taille - 1)
        couleur = tuple(round(haut[i] * (1 - ratio) + bas[i] * ratio) for i in range(3))
        draw.line((0, y, taille, y), fill=(*couleur, 255))

    masque = Image.new("L", (taille, taille), 0)
    ImageDraw.Draw(masque).rounded_rectangle((8, 8, 504, 504), radius=112, fill=255)
    image.putalpha(masque)

    draw = ImageDraw.Draw(image)
    draw.rounded_rectangle((22, 22, 490, 490), radius=100, outline=(255, 255, 255, 70), width=5)
    draw.ellipse((320, 78, 434, 182), fill=(255, 255, 255, 42))
    draw.ellipse((72, 356, 150, 434), fill=(255, 255, 255, 34))

    police = _police(178 if len(initiales) <= 2 else 140)
    boite = draw.textbbox((0, 0), initiales, font=police)
    largeur = boite[2] - boite[0]
    hauteur = boite[3] - boite[1]
    draw.text(
        ((taille - largeur) / 2, (taille - hauteur) / 2 - 18),
        initiales,
        font=police,
        fill=(255, 255, 255, 255),
    )
    return image


def main() -> None:
    DOSSIER.mkdir(exist_ok=True)
    for identifiant, (initiales, debut, fin) in ICONES.items():
        image = _icone(initiales, debut, fin)
        image.save(DOSSIER / f"{identifiant}.png", "PNG")
        image.save(DOSSIER / f"{identifiant}.ico", "ICO", sizes=[(16, 16), (32, 32), (48, 48), (128, 128), (256, 256)])
        image.save(DOSSIER / f"{identifiant}.icns", "ICNS")
        print(f"✓ icones/{identifiant}.png/.ico/.icns")


if __name__ == "__main__":
    main()
