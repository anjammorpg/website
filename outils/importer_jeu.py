"""Copie les images d'un jeu depuis son dossier itch.io vers le site, à la bonne taille.

Usage (depuis le dossier website) :
    python -X utf8 outils/importer_jeu.py <id> <dossier itch du jeu> [--captures]

Exemple :
    python -X utf8 outils/importer_jeu.py surge "D:/Programmation/Godot/itch/deferlante" --captures

Ce que le script fabrique dans assets/images/jeux/<id>/ :
    carte.jpg          la cover 630 × 500 (cover_en.jpg)       → cartes de la liste des jeux
    wide_cover.jpg     promo/wide_cover.png réduite à 1600 px  → en-tête de la page du jeu
    logo.png           promo/logo.png réduit à 900 px          → en-tête de la page du jeu
    social.jpg         promo/social.png (1200 × 630)           → aperçu quand on partage le lien
    favicon.png        promo/favicon.png réduit à 128 px       → icône de l'onglet
    captures/          (avec --captures) screenshots/ ou captures/, 1280 px
    captures_editeur/  (avec --captures) captures_editeur/, 1280 px

Il faut la bibliothèque Pillow (déjà installée sur ce PC). Le site lui-même n'en a pas besoin.
"""
import sys
from pathlib import Path

from PIL import Image

RACINE = Path(__file__).resolve().parent.parent


def reduire(source: Path, cible: Path, largeur_max: int, format_sortie: str) -> None:
    image = Image.open(source)
    if image.width > largeur_max:
        hauteur = round(image.height * largeur_max / image.width)
        image = image.resize((largeur_max, hauteur), Image.LANCZOS)
    cible.parent.mkdir(parents=True, exist_ok=True)
    if format_sortie == "jpg":
        if image.mode in ("RGBA", "LA", "P"):
            fond = Image.new("RGB", image.size, (20, 20, 30))
            image = image.convert("RGBA")
            fond.paste(image, mask=image.split()[3])
            image = fond
        image.convert("RGB").save(cible, "JPEG", quality=84, optimize=True, progressive=True)
    else:
        image.save(cible, "PNG", optimize=True)
    print(f"  {cible.relative_to(RACINE)}  ({image.width} × {image.height})")


def copier_dossier(source: Path, cible: Path) -> None:
    fichiers = sorted(p for p in source.iterdir() if p.suffix.lower() in (".jpg", ".jpeg", ".png"))
    for fichier in fichiers:
        reduire(fichier, cible / (fichier.stem + ".jpg"), 1280, "jpg")


def main() -> None:
    if len(sys.argv) < 3:
        print(__doc__)
        sys.exit(1)
    identifiant, dossier_itch = sys.argv[1], Path(sys.argv[2])
    avec_captures = "--captures" in sys.argv
    cible = RACINE / "assets" / "images" / "jeux" / identifiant
    promo = dossier_itch / "promo"
    print(f"Import de {identifiant} depuis {dossier_itch}")

    taches = [
        (dossier_itch / "cover_en.jpg", cible / "carte.jpg", 630, "jpg"),
        (promo / "wide_cover.png", cible / "wide_cover.jpg", 1600, "jpg"),
        (promo / "logo.png", cible / "logo.png", 900, "png"),
        (promo / "social.png", cible / "social.jpg", 1200, "jpg"),
        (promo / "favicon.png", cible / "favicon.png", 128, "png"),
    ]
    for source, destination, largeur, fmt in taches:
        if source.exists():
            reduire(source, destination, largeur, fmt)
        else:
            print(f"  absent : {source}")

    if avec_captures:
        for nom in ("screenshots", "captures", "screenshot"):
            if (dossier_itch / nom).is_dir():
                copier_dossier(dossier_itch / nom, cible / "captures")
                break
        if (dossier_itch / "captures_editeur").is_dir():
            copier_dossier(dossier_itch / "captures_editeur", cible / "captures_editeur")


if __name__ == "__main__":
    main()
