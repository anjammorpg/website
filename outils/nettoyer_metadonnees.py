"""Retire les métadonnées cachées des images (auteur, logiciel, date, GPS…), sans toucher aux pixels.

JPEG : supprime les blocs EXIF, XMP, IPTC et commentaires (garde JFIF et le profil de couleur ICC).
PNG  : supprime les blocs de texte (tEXt, iTXt, zTXt), EXIF et date.

Usage :
    python -X utf8 outils/nettoyer_metadonnees.py [dossier]   (par défaut : assets/)
construire.py l'applique aussi à chaque construction, sur public/.
"""
import struct
import sys
from pathlib import Path

PNG_A_RETIRER = {b"tEXt", b"iTXt", b"zTXt", b"eXIf", b"tIME"}


def nettoyer_jpeg(donnees: bytes) -> bytes:
    if donnees[:2] != b"\xff\xd8":
        return donnees
    sortie = bytearray(b"\xff\xd8")
    i = 2
    while i < len(donnees):
        if donnees[i] != 0xFF:
            return donnees  # structure inattendue : on ne touche à rien
        marqueur = donnees[i + 1]
        if marqueur == 0xDA:  # début de l'image elle-même : on recopie tout le reste
            sortie += donnees[i:]
            return bytes(sortie)
        longueur = struct.unpack(">H", donnees[i + 2:i + 4])[0]
        segment = donnees[i:i + 2 + longueur]
        garder = True
        if 0xE1 <= marqueur <= 0xEF and marqueur != 0xE2:  # APP1 (EXIF, XMP), APP13 (IPTC)…
            garder = False
        if marqueur == 0xFE:  # commentaire
            garder = False
        if garder:
            sortie += segment
        i += 2 + longueur
    return donnees


def nettoyer_png(donnees: bytes) -> bytes:
    if donnees[:8] != b"\x89PNG\r\n\x1a\n":
        return donnees
    sortie = bytearray(donnees[:8])
    i = 8
    while i < len(donnees):
        longueur = struct.unpack(">I", donnees[i:i + 4])[0]
        type_bloc = donnees[i + 4:i + 8]
        bloc = donnees[i:i + 12 + longueur]
        if type_bloc not in PNG_A_RETIRER:
            sortie += bloc
        i += 12 + longueur
    return bytes(sortie)


def nettoyer(dossier: Path) -> int:
    modifies = 0
    for fichier in dossier.rglob("*"):
        suffixe = fichier.suffix.lower()
        if suffixe not in (".jpg", ".jpeg", ".png"):
            continue
        avant = fichier.read_bytes()
        apres = nettoyer_jpeg(avant) if suffixe in (".jpg", ".jpeg") else nettoyer_png(avant)
        if apres != avant:
            fichier.write_bytes(apres)
            modifies += 1
    return modifies


if __name__ == "__main__":
    racine = Path(__file__).resolve().parent.parent
    cible = Path(sys.argv[1]) if len(sys.argv) > 1 else racine / "assets"
    print(f"Métadonnées retirées de {nettoyer(cible)} image(s) dans {cible}.")
