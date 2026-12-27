"""Habille la page d'un jeu à ses couleurs, d'après les réglages des pages itch.io.

Usage (depuis le dossier website) :
    python -X utf8 outils/theme_jeu.py <id> <dossier itch du jeu>
    python -X utf8 outils/theme_jeu.py --tous

Exemple :
    python -X utf8 outils/theme_jeu.py scrapjackers "D:/Programmation/Godot/itch/ferrailleurs"

Ce que le script fait :
    - copie itch/<jeu>/fond.jpg (le fond de la page itch.io), réduit à 1920 px,
      dans assets/images/jeux/<id>/fond.jpg ;
    - lit la ligne banniere_fine du jeu dans D:/Programmation/Godot/tools/itch/reglages.json
      (couleur de fond, couleur d'accent, police) ;
    - copie la police (allégée aux lettres latines) et sa licence OFL dans assets/fonts/jeux/ ;
    - écrit le champ "theme" du jeu dans donnees/jeux/<id>.json, s'il n'y est pas déjà.
      Un champ "theme" existant n'est jamais écrasé : on le retouche à la main.

Il faut Pillow et fontTools (déjà installés sur ce PC). Le site lui-même n'en a pas besoin.
"""
import json
import shutil
import sys
from pathlib import Path

from PIL import Image

RACINE = Path(__file__).resolve().parent.parent
GODOT = Path("D:/Programmation/Godot")
REGLAGES = GODOT / "tools" / "itch" / "reglages.json"
POLICES = GODOT / "tools" / "itch" / "polices"

# id du site → dossier itch (et clé de reglages.json)
JEUX = {
    "belfry": "belfry",
    "gatefall": "gatefall",
    "surge": "deferlante",
    "phalanx": "phalange",
    "blacktop": "bitume",
    "glissimo": "glissimo",
    "daedalus": "dedale",
    "the-depths": "trefonds",
    "guildhall": "comptoir",
    "hoardhold": "dernier_etage",
    "scrapjackers": "ferrailleurs",
    "shatterburst": "fracas",
    "corayne-act-1": "corayne-act1",
    "last-crest-of-mu": "last-crest-of-mu",
    "late-arrivals": "late-arrivals",
    "swarmdrill": "swarmdrill",
    "penumbra": "penumbra",
}

# fichier de police → (nom de famille CSS, licence, style)
FAMILLES = {
    "Cinzel-Variable.ttf": ("Cinzel", "OFL-Cinzel.txt", "normal"),
    "EBGaramond-Italic.ttf": ("EB Garamond", "OFL-EBGaramond.txt", "italic"),
    "EBGaramond-Regular.ttf": ("EB Garamond", "OFL-EBGaramond.txt", "normal"),
    "Fredoka.ttf": ("Fredoka", "Fredoka-OFL.txt", "normal"),
    "Marcellus-Regular.ttf": ("Marcellus", "Marcellus-OFL.txt", "normal"),
    "VT323-Regular.ttf": ("VT323", "VT323-OFL.txt", "normal"),
    "Bangers-Regular.ttf": ("Bangers", "OFL-Bangers.txt", "normal"),
    "GermaniaOne-Regular.ttf": ("Germania One", "OFL_GermaniaOne.txt", "normal"),
    "Rajdhani-Bold.ttf": ("Rajdhani", "OFL-Rajdhani.txt", "normal"),
}

# Latin de base, Latin-1, Latin étendu A, ponctuation typographique, €
UNICODES = "U+0020-007E,U+00A0-00FF,U+0100-017F,U+2010-2027,U+2030-203A,U+20AC,U+2122"


def copier_police(fichier: str) -> None:
    from fontTools import subset
    cible_dir = RACINE / "assets" / "fonts" / "jeux"
    cible_dir.mkdir(parents=True, exist_ok=True)
    cible = cible_dir / (Path(fichier).stem + ".woff")
    if not cible.exists():
        subset.main([str(POLICES / fichier), f"--unicodes={UNICODES}", "--flavor=woff",
                     "--layout-features=*", f"--output-file={cible}"])
        print(f"  {cible.relative_to(RACINE)}  ({cible.stat().st_size // 1024} Ko)")
    licence = FAMILLES[fichier][1]
    if not (cible_dir / licence).exists():
        shutil.copy(POLICES / licence, cible_dir / licence)


def habiller(identifiant: str, dossier_itch: Path) -> None:
    print(f"Thème de {identifiant} depuis {dossier_itch}")
    fond = dossier_itch / "fond.jpg"
    if fond.exists():
        image = Image.open(fond).convert("RGB")
        if image.width > 1920:
            image = image.resize((1920, round(image.height * 1920 / image.width)), Image.LANCZOS)
        cible = RACINE / "assets" / "images" / "jeux" / identifiant / "fond.jpg"
        cible.parent.mkdir(parents=True, exist_ok=True)
        image.save(cible, "JPEG", quality=80, optimize=True, progressive=True)
        print(f"  {cible.relative_to(RACINE)}  ({image.width} × {image.height})")
    else:
        print(f"  absent : {fond}")

    reglages = json.loads(REGLAGES.read_text(encoding="utf-8"))["jeux"].get(dossier_itch.name, {})
    fine = reglages.get("banniere_fine", {})
    police = fine.get("police", "")
    if police in FAMILLES:
        copier_police(police)

    chemin_json = RACINE / "donnees" / "jeux" / f"{identifiant}.json"
    jeu = json.loads(chemin_json.read_text(encoding="utf-8"))
    if "theme" in jeu:
        print("  champ theme déjà présent : gardé tel quel")
        return
    theme = {
        "fond": fine.get("fond", "#1a1a2e"),
        "accent": fine.get("couleur", "#c9a227"),
    }
    if police in FAMILLES:
        famille, _, style = FAMILLES[police]
        theme["police"] = {"famille": famille, "fichier": Path(police).stem + ".woff", "style": style}
    jeu["theme"] = theme
    chemin_json.write_text(json.dumps(jeu, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"  theme écrit : {json.dumps(theme, ensure_ascii=False)}")


def main() -> None:
    if "--tous" in sys.argv:
        for identifiant, dossier in JEUX.items():
            habiller(identifiant, GODOT / "itch" / dossier)
    elif len(sys.argv) >= 3:
        habiller(sys.argv[1], Path(sys.argv[2]))
    else:
        print(__doc__)
        sys.exit(1)


if __name__ == "__main__":
    main()
