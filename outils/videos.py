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


def mettre_a_jour() -> bool:
    adresse = f"https://www.youtube.com/feeds/videos.xml?channel_id={lire_chaine()}"
    try:
        with urllib.request.urlopen(adresse, timeout=10) as reponse:
            flux = reponse.read().decode("utf-8")
    except Exception as erreur:  # pas de réseau, YouTube indisponible…
        print(f"Vidéos : flux YouTube illisible ({erreur}), liste existante gardée.")
        return False

    videos = []
    for entree in re.findall(r"<entry>(.*?)</entry>", flux, re.S):
        identifiant = re.search(r"<yt:videoId>(.*?)<", entree).group(1)
        titre = re.search(r"<title>(.*?)<", entree).group(1)
        date = re.search(r"<published>(.*?)<", entree).group(1)[:10]
        lien = re.search(r'<link rel="alternate" href="(.*?)"', entree).group(1)
        titre = (titre.replace("&amp;", "&").replace("&#39;", "'")
                 .replace("&quot;", '"').replace("&lt;", "<").replace("&gt;", ">"))
        videos.append({
            "id": identifiant,
            "titre": titre,
            "date": date,
            "format": "short" if "/shorts/" in lien else "video",
        })
    if not videos:
        print("Vidéos : flux vide, liste existante gardée.")
        return False
    FICHIER.write_text(json.dumps(videos, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Vidéos : {len(videos)} vidéos lues sur la chaîne.")
    return True


if __name__ == "__main__":
    mettre_a_jour()
