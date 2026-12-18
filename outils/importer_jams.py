"""Extrait uniquement les participations publiques des classements mensuels, sans écrire dans Excel."""
import json
import re
import sys
import warnings
from datetime import date
from pathlib import Path

SITE = Path(__file__).resolve().parents[1]
DONNEES = SITE / "donnees"
SOURCE = SITE.parent / "Godot" / "itch" / "jams"
DESTINATION = DONNEES / "jams.json"
LIEN = re.compile(r"(https://itch\.io/jam/([a-z0-9-]+))(/rate/\d+)?/?")


def lire(fichier):
    return json.loads(fichier.read_text(encoding="utf-8-sig"))


def cle(nom):
    return " ".join(str(nom).split()).casefold()


def participations(classeur, jeux):
    from openpyxl import load_workbook

    fiches = [lire(p) for p in classeur.parent.glob("*/jam.json")]
    par_url = {f["source"].rstrip("/"): f for f in fiches}
    par_nom = {cle(f["jam"]["nom"]): f for f in fiches}
    # Les extensions des barres de temps sont sans effet ici. Le classeur n'est jamais enregistré.
    with warnings.catch_warnings():
        warnings.filterwarnings("ignore", message=".*extension is not supported and will be removed")
        livre = load_workbook(classeur, data_only=True)
    try:
        details = {}
        for jeu, jam, critere, note, rang in livre["Critères"].iter_rows(
                min_row=6, min_col=2, max_col=6, values_only=True):
            if jeu and jam and critere and note is not None and rang is not None:
                details.setdefault((cle(jeu), cle(jam)), []).append(
                    {"nom": critere, "score": note, "rang": rang})

        for ligne in livre["Classement"].iter_rows(min_row=6, max_col=15):
            jeu, jam = ligne[2], ligne[4]
            if not jeu.value or not jam.value:
                continue
            identifiant = jeux.get(cle(jeu.value))
            if not identifiant:
                print(f"Jams : {jeu.value} sans fiche sur le site, ligne ignorée.")
                continue
            fiche = par_nom.get(cle(jam.value), {})
            lien = jam.hyperlink.target if jam.hyperlink else str(jam.value)
            match = LIEN.fullmatch(lien) or LIEN.fullmatch(fiche.get("source", ""))
            if not match:
                print(f"Jams : lien itch.io manquant pour {jam.value}, ligne ignorée.")
                continue
            adresse, slug, soumission = match.groups()
            fiche = par_url.get(adresse, {})
            themes = fiche.get("theme") or {}
            textes = [themes.get("texte")] + [v.get("texte") for k, v in themes.items()
                                             if k.startswith("theme_") and isinstance(v, dict)]
            fin = ligne[14].value
            entree = {
                "jeu": identifiant, "jam": slug,
                "nom": fiche.get("jam", {}).get("nom") or (slug if str(jam.value).startswith("https:") else jam.value),
                "themes": [t for t in textes if isinstance(t, str) and t],
                "fin_votes": fin.strftime("%Y-%m-%d") if isinstance(fin, date) else "",
                "soumission": adresse + soumission if soumission else "",
            }
            notes, score, rang, total = [c.value for c in ligne[7:11]]
            if all(v is not None for v in (notes, score, rang, total)):
                if not (0 <= score <= 5 and 1 <= rang <= total and notes >= 0):
                    raise ValueError(f"{classeur} : résultat incohérent pour {jeu.value}")
                criteres = details.get((cle(jeu.value), cle(jam.value)), [])
                entree["resultat"] = {"notes": notes, "score": score, "rang": rang,
                                      "total": total, "criteres": sorted(criteres, key=lambda x: x["rang"])}
            yield entree
    finally:
        livre.close()


def importer(source):
    jeux = {cle(j["titre"]): j["id"] for j in map(lire, (DONNEES / "jeux").glob("*.json"))}
    donnees = {}
    for classeur in sorted(source.glob("????_??/classement.xlsx")):
        for entree in participations(classeur, jeux):
            identite = (entree["jam"], entree["jeu"])
            if identite in donnees:
                raise ValueError(f"Participation en double : {identite}")
            donnees[identite] = entree
    if not donnees:
        return
    # Un ancien mois archivé, un classeur incomplet ou des votes encore ouverts
    # ne doivent pas faire disparaître un résultat déjà publié.
    if DESTINATION.exists():
        for ancienne in lire(DESTINATION):
            identite = (ancienne["jam"], ancienne["jeu"])
            actuelle = donnees.setdefault(identite, ancienne)
            # Le classeur peut encore pointer vers la jam après publication de la soumission.
            if not actuelle.get("soumission") and ancienne.get("soumission"):
                actuelle["soumission"] = ancienne["soumission"]
            if "resultat" in ancienne and "resultat" not in actuelle:
                actuelle["resultat"] = ancienne["resultat"]
    texte = json.dumps(list(donnees.values()), ensure_ascii=False, indent=2) + "\n"
    if not DESTINATION.exists() or DESTINATION.read_text(encoding="utf-8") != texte:
        DESTINATION.write_text(texte, encoding="utf-8")
    print(f"Jams : {len(donnees)} participations.")


if __name__ == "__main__":
    importer(Path(sys.argv[1]) if len(sys.argv) > 1 else SOURCE)
