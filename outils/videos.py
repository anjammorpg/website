"""Met à jour donnees/videos.json avec les dernières vidéos de la chaîne YouTube.

Lu par construire.py à chaque construction. Sans réseau (ou si YouTube ne répond pas),
le fichier existant est gardé tel quel : le site se construit quand même.

On peut aussi tenir donnees/videos.json à la main : une ligne par vidéo
(id = les 11 caractères après « v= » ou « shorts/ » dans l'adresse).
"""
import json
import re
import urllib.request
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
FICHIER = RACINE / "donnees" / "videos.json"


def lire_chaine() -> str:
    site = json.loads((RACINE / "donnees" / "site.json").read_text(encoding="utf-8"))
    return site["liens"]["youtube_chaine_id"]


def lire_flux(adresse: str, format_force: str = "") -> list:
    """Vidéos d'un flux RSS de YouTube (15 au plus), de la plus récente à la plus ancienne."""
    with urllib.request.urlopen(adresse, timeout=10) as reponse:
        flux = reponse.read().decode("utf-8")
    videos = []
    for entree in re.findall(r"<entry>(.*?)</entry>", flux, re.S):
        identifiant = re.search(r"<yt:videoId>(.*?)<", entree).group(1)
        titre = re.search(r"<title>(.*?)<", entree).group(1)
        publie = re.search(r"<published>(.*?)<", entree).group(1)
        lien = re.search(r'<link rel="alternate" href="(.*?)"', entree).group(1)
        titre = (titre.replace("&amp;", "&").replace("&#39;", "'")
                 .replace("&quot;", '"').replace("&lt;", "<").replace("&gt;", ">"))
        videos.append({
            "id": identifiant,
            "titre": titre,
            "date": publie[:10],
            "format": format_force or ("short" if "/shorts/" in lien else "video"),
            "_publie": publie,
        })
    return videos


def mettre_a_jour() -> bool:
    """Le flux de la chaîne ne donne que ses 15 dernières vidéos, Shorts et vidéos mêlés.
    On lit donc à part la liste des vidéos (UULF…) et celle des Shorts (UUSH…), 15 chacune,
    et l'on garde les vidéos plus anciennes déjà notées dans donnees/videos.json."""
    chaine = lire_chaine()
    flux = [
        (f"https://www.youtube.com/feeds/videos.xml?playlist_id=UULF{chaine[2:]}", "video"),
        (f"https://www.youtube.com/feeds/videos.xml?playlist_id=UUSH{chaine[2:]}", "short"),
    ]
    lues = []
    try:
        for adresse, format_video in flux:
            lues += lire_flux(adresse, format_video)
    except Exception:
        try:  # repli : le flux de la chaîne seul
            lues = lire_flux(f"https://www.youtube.com/feeds/videos.xml?channel_id={chaine}")
        except Exception as erreur:  # pas de réseau, YouTube indisponible…
            print(f"Vidéos : flux YouTube illisible ({erreur}), liste existante gardée.")
            return False
    if not lues:
        print("Vidéos : flux vide, liste existante gardée.")
        return False

    anciennes = json.loads(FICHIER.read_text(encoding="utf-8")) if FICHIER.exists() else []
    ids_lus = {v["id"] for v in lues}
    gardees = [dict(v, _publie=v["date"]) for v in anciennes if v["id"] not in ids_lus]
    videos = sorted(lues + gardees, key=lambda v: v["_publie"], reverse=True)
    for v in videos:
        del v["_publie"]
    FICHIER.write_text(json.dumps(videos, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    shorts = sum(1 for v in videos if v["format"] == "short")
    print(f"Vidéos : {len(videos)} vidéos lues sur la chaîne, dont {shorts} Shorts.")
    return True


if __name__ == "__main__":
    mettre_a_jour()
