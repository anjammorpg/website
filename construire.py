"""Construit le site dans public/ à partir des données.

Usage (depuis le dossier website) :
    python -X utf8 construire.py              met aussi à jour la liste des vidéos YouTube
    python -X utf8 construire.py --hors-ligne garde la liste des vidéos telle quelle

Sources :
    donnees/site.json        textes communs (menu, accueil, méthode, collaborer…)
    donnees/jeux/*.json      un fichier par jeu (format : GAME_PAGE_FORMAT.md)
    donnees/videos.json      dernières vidéos de la chaîne
    donnees/journal.json     devlogs
    donnees/jams.json        participations et résultats publics des jams
    donnees/agenda.json      inscriptions sans jeu publié
    donnees/suggestions.json liste d'attente des jeux proposés (sans rien sur les demandeurs)
    assets/                  styles, scripts, images
    pages_fixes/             pages écrites à la main (Corayne), recopiées telles quelles ;
                             seuls leur menu et leur pied de page sont remplacés

Le script n'utilise que Python, sans bibliothèque à installer.
Il écrit aussi TODO.md : la liste de tous les textes à remplir.
"""
import html
import json
import re
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

RACINE = Path(__file__).resolve().parent
PUBLIC = RACINE / "public"
DONNEES = RACINE / "donnees"
LANGUES = ("en", "fr")

SITE: dict = {}
JEUX: list = []
JAMS: list = []
VIDEOS: list = []
JOURNAL: dict = {}
TODOS: list = []          # (page, texte) — pour TODO.md
PAGES: list = []          # chemins publiés — pour le sitemap
PAGE_COURANTE = [""]      # page en cours de construction (pour situer les TODO)


# ------------------------------------------------------------------ outils de texte

def lire_json(chemin: Path):
    return json.loads(chemin.read_text(encoding="utf-8"))


def e(texte) -> str:
    """Échappe un texte pour le HTML."""
    return html.escape(str(texte), quote=True)


def est_todo(valeur) -> bool:
    return isinstance(valeur, str) and valeur.strip().startswith("TODO")


def tr(valeur, lang: str):
    """Renvoie la version de la langue voulue d'un champ {en, fr} (ou le champ tel quel)."""
    if isinstance(valeur, dict) and ("en" in valeur or "fr" in valeur):
        return valeur.get(lang) or valeur.get("en") or ""
    return valeur if valeur is not None else ""


def lib(cle: str, lang: str) -> str:
    return tr(SITE["libelles"][cle], lang)


def todo(valeur: str, lang: str) -> str:
    texte = valeur.strip()
    if lang == "en":  # chaque TODO n'est listé qu'une fois
        TODOS.append((PAGE_COURANTE[0], texte))
    texte = re.sub(r"^TODO\s*:?\s*", "", texte)
    return f'<div class="todo"><strong>TODO :</strong> {e(texte)}</div>'


def en_ligne(texte: str) -> str:
    """Échappe puis autorise **gras** et [lien](adresse)."""
    texte = e(texte)
    texte = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", texte)
    texte = re.sub(r"\[(.+?)\]\((https?://[^)\s]+|/[^)\s]*)\)", r'<a href="\2">\1</a>', texte)
    return texte


def bloc(valeur, lang: str, classe: str = "") -> str:
    """Texte rédigé → paragraphes, ou bloc TODO visible."""
    texte = tr(valeur, lang)
    if not texte:
        return ""
    if est_todo(texte):
        return todo(texte, lang)
    attribut = f' class="{classe}"' if classe else ""
    sortie = ""
    for paragraphe in texte.split("\n\n"):
        texte_courant, puces = [], []
        for ligne in paragraphe.split("\n"):
            ligne = ligne.strip()
            if ligne.startswith("- "):  # une ligne qui commence par « - » devient une puce
                puces.append(f"<li>{en_ligne(ligne[2:])}</li>")
            elif ligne:
                texte_courant.append(ligne)
        if texte_courant:
            sortie += f"<p{attribut}>{en_ligne(' '.join(texte_courant))}</p>"
        if puces:
            sortie += f'<ul class="puces">{"".join(puces)}</ul>'
    return sortie


def court(valeur, lang: str) -> str:
    """Texte court en ligne (cellule de tableau…), ou TODO visible."""
    texte = tr(valeur, lang)
    if est_todo(texte):
        return todo(texte, lang)
    return en_ligne(texte)


def url(lang: str, chemin: str) -> str:
    return f"/{lang}/{chemin}"


# ------------------------------------------------------------------ icônes

ICONE_ITCH = ('<svg width="20" height="20" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">'
              '<path d="M3.13 1.338C2.08 1.96 1 3.03 1 4.37v1.263c0 1.12.753 2.265 1.912 2.722 1.327.52 2.486.34 3.4-.1.456-.22.893-.54 1.188-.92.148-.19.277-.4.385-.61.108.21.237.42.385.61.295.38.732.7 1.188.92.914.44 2.073.62 3.4.1C14.017 7.898 14.77 6.753 14.77 5.633V4.37c0-1.34-1.08-2.41-2.13-3.032C11.05.44 9.03 0 7 0S2.95.44 1.338 1.338h1.792zM4 13v6h4v-3c0-1.105.895-2 2-2s2 .895 2 2v3h4v-6H4z"/></svg>')
ICONE_YOUTUBE = ('<svg width="22" height="22" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">'
                 '<path d="M23.5 6.2a3 3 0 0 0-2.1-2.1C19.5 3.6 12 3.6 12 3.6s-7.5 0-9.4.5A3 3 0 0 0 .5 6.2 31 31 0 0 0 0 12a31 31 0 0 0 .5 5.8 3 3 0 0 0 2.1 2.1c1.9.5 9.4.5 9.4.5s7.5 0 9.4-.5a3 3 0 0 0 2.1-2.1A31 31 0 0 0 24 12a31 31 0 0 0-.5-5.8zM9.6 15.6V8.4l6.3 3.6-6.3 3.6z"/></svg>')


# ------------------------------------------------------------------ gabarit commun

def entrees_menu() -> list:
    menu = [("", "accueil"), ("workflow/", "workflow"), ("ai/", "ia"), ("games/", "jeux"),
            ("jams/", "jams"), ("suggest/", "proposer"), ("artists/", "collaborer"), ("journal/", "journal")]
    if SITE.get("toolbox_visible"):
        menu.append(("toolbox/", "toolbox"))
    return menu


def rubrique_de(chemin: str) -> str:
    if chemin.startswith("games/") or chemin.startswith("projects/"):
        return "games/"
    return chemin.split("/")[0] + "/" if "/" in chemin else ""


def entete(lang: str, chemin: str) -> str:
    actif = rubrique_de(chemin)
    liens = "".join(
        f'<li><a href="{url(lang, c)}" class="nav__link{" is-active" if c == actif else ""}">'
        f'{e(tr(SITE["menu"][cle], lang))}</a></li>'
        for c, cle in entrees_menu())
    autre = "fr" if lang == "en" else "en"
    return f"""<header class="header">
    <div class="header__inner">
      <a href="{url(lang, '')}" class="header__logo">
        <img src="{SITE['images']['avatar']}" alt="" class="header__avatar" width="36" height="36">
        <span>{e(SITE['nom'])}</span>
      </a>
      <nav class="nav">
        <button class="nav__toggle" aria-label="Menu" aria-expanded="false"><span></span><span></span><span></span></button>
        <ul class="nav__menu">
          {liens}
          <li class="nav__social">
            <a href="{SITE['liens']['itch']}" target="_blank" rel="noopener" class="nav__icon" aria-label="itch.io">{ICONE_ITCH}<span>itch.io</span></a>
            <a href="{SITE['liens']['youtube']}" target="_blank" rel="noopener" class="nav__icon" aria-label="YouTube">{ICONE_YOUTUBE}<span>YouTube</span></a>
          </li>
        </ul>
        <div class="lang-switcher">
          <a href="{url('fr', chemin)}" class="lang-switcher__btn{' is-active' if lang == 'fr' else ''}" data-lang="fr" hreflang="fr">FR</a>
          <a href="{url('en', chemin)}" class="lang-switcher__btn{' is-active' if lang == 'en' else ''}" data-lang="en" hreflang="en">EN</a>
        </div>
      </nav>
    </div>
  </header>"""


def pied(lang: str) -> str:
    liens = "".join(f'<a href="{url(lang, c)}" class="footer__link">{e(tr(SITE["menu"][cle], lang))}</a>'
                    for c, cle in entrees_menu())
    return f"""<footer class="footer">
    <div class="container">
      <div class="footer__inner">
        <span class="footer__logo"><img src="{SITE['images']['avatar']}" alt="" class="footer__avatar" width="44" height="44">{e(SITE['nom'])}</span>
        <nav class="footer__links">{liens}</nav>
        <div class="footer__social">
          <a href="{SITE['liens']['itch']}" target="_blank" rel="noopener" class="footer__social-link" aria-label="itch.io">{ICONE_ITCH}</a>
          <a href="{SITE['liens']['youtube']}" target="_blank" rel="noopener" class="footer__social-link" aria-label="YouTube">{ICONE_YOUTUBE}</a>
        </div>
        <p class="footer__copyright">© {SITE['annee']} {e(SITE['nom'])} — {e(tr(SITE['pied']['droits'], lang))}</p>
      </div>
    </div>
  </footer>"""


def page(lang: str, chemin: str, titre: str, description: str, contenu: str,
         image: str = "", favicon: str = "", body: str = "", style: str = "") -> None:
    titre_complet = titre if SITE["nom"] in titre else f"{titre} — {SITE['nom']}"
    image = image or SITE["images"]["bandeau_haut"]
    favicon = favicon or SITE["images"]["favicon"]
    document = f"""<!DOCTYPE html>
<html lang="{lang}">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{e(titre_complet)}</title>
  <meta name="description" content="{e(description)}">
  <meta property="og:title" content="{e(titre_complet)}">
  <meta property="og:description" content="{e(description)}">
  <meta property="og:type" content="website">
  <meta property="og:image" content="{SITE['adresse']}{image}">
  <meta property="og:locale" content="{'fr_FR' if lang == 'fr' else 'en_US'}">
  <link rel="icon" href="{favicon}">
  <link rel="alternate" hreflang="en" href="{url('en', chemin)}">
  <link rel="alternate" hreflang="fr" href="{url('fr', chemin)}">
  <link rel="alternate" hreflang="x-default" href="{url('en', chemin)}">
  <link rel="stylesheet" href="/assets/css/main.css">
  <link rel="stylesheet" href="/assets/css/atelier.css">{style}
</head>
<body{body or ' class="page-atelier"'}>
  {entete(lang, chemin)}
  <main>
{contenu}
  </main>
  {pied(lang)}
  <script src="/assets/js/main.js"></script>
  <script src="/assets/js/atelier.js"></script>
</body>
</html>
"""
    cible = PUBLIC / lang / chemin
    if chemin == "" or chemin.endswith("/"):
        cible = cible / "index.html"
    cible.parent.mkdir(parents=True, exist_ok=True)
    cible.write_text(document, encoding="utf-8")
    if lang == "en":
        PAGES.append(chemin)


# ------------------------------------------------------------------ morceaux réutilisés

def video(identifiant: str, titre: str, lang: str, format_video: str = "video") -> str:
    """Miniature cliquable : le lecteur YouTube ne se charge qu'au clic."""
    if not identifiant:
        return ""
    # Adapter les légendes du site sans modifier les titres du flux YouTube.
    titre = (titre.replace(" (free browser game)", "")
                  .replace("Play Free in Your Browser", "Play in Your Browser")
                  .replace(", Free in Your Browser", " in Your Browser")
                  .replace(" – Free ", " – ")
                  .replace(" | Free ", " | "))
    classe = " video--short" if format_video == "short" else ""
    return f"""<figure class="video{classe}" data-id="{e(identifiant)}">
        <button class="video__bouton" type="button" aria-label="{e(lib('lire_video', lang))}{' :' if lang == 'fr' else ':'} {e(titre)}">
          <img src="https://i.ytimg.com/vi/{e(identifiant)}/hqdefault.jpg" alt="" loading="lazy">
          <span class="video__lecture" aria-hidden="true"></span>
        </button>
        <figcaption class="video__titre">{e(titre)}</figcaption>
      </figure>"""


def image_jeu(jeu: dict, nom: str) -> str:
    """Adresse d'une image du dossier du jeu, ou "" si elle n'existe pas."""
    fichier = RACINE / "assets" / "images" / "jeux" / jeu["id"] / nom
    return f"/assets/images/jeux/{jeu['id']}/{nom}" if fichier.exists() else ""


def captures(jeu: dict, dossier: str) -> list:
    chemin = RACINE / "assets" / "images" / "jeux" / jeu["id"] / dossier
    if not chemin.is_dir():
        return []
    return [f"/assets/images/jeux/{jeu['id']}/{dossier}/{p.name}"
            for p in sorted(chemin.iterdir()) if p.suffix.lower() in (".jpg", ".png", ".webp")]


def galerie(images: list, titre: str, legendes=None, lang="en") -> str:
    if not images:
        return ""
    def description(src, index):
        texte = (legendes or {}).get(Path(src).name)
        return tr(texte, lang) if texte else f"{titre} {index + 1}"

    vignettes = "".join(
        f'<a href="{src}" class="galerie__item" data-galerie="{e(titre)}"><img src="{src}" alt="{e(description(src, i))}" loading="lazy"></a>'
        for i, src in enumerate(images))
    return f'<div class="galerie">{vignettes}</div>'


def plateformes(jeu: dict, lang: str) -> str:
    return " · ".join(lib(p, lang) for p in jeu.get("plateformes", []))


def carte_jeu(jeu: dict, lang: str) -> str:
    badges = ""
    if jeu.get("editeur"):
        badges += f'<span class="badge badge--editeur">{e(lib("avec_editeur", lang))}</span>'
    if jeu.get("statut") != "complet":
        badges += f'<span class="badge badge--attente">{e(lib("a_completer", lang))}</span>'
    image = image_jeu(jeu, "carte.jpg")
    return f"""<article class="carte-jeu">
        <a href="{url(lang, 'games/' + jeu['id'] + '/')}" class="carte-jeu__lien">
          <img src="{image}" alt="" class="carte-jeu__image" loading="lazy" width="630" height="500">
          <div class="carte-jeu__corps">
            <h3 class="carte-jeu__titre">{e(jeu['titre'])}</h3>
            <p class="carte-jeu__genre">{e(tr(jeu['genre'], lang))}</p>
            <p class="carte-jeu__badges">{badges}</p>
          </div>
        </a>
      </article>"""


# Deux dés (bouton « relancer » des trois jeux au hasard de l'accueil)
ICONE_DES = (
    '<svg viewBox="0 0 48 40" width="40" height="34" aria-hidden="true">'
    '<g transform="rotate(-12 15 22)"><rect x="3" y="10" width="24" height="24" rx="5" fill="#fff" stroke="currentColor" stroke-width="2.5"/>'
    '<circle cx="10" cy="17" r="2.4" fill="currentColor"/><circle cx="15" cy="22" r="2.4" fill="currentColor"/><circle cx="20" cy="27" r="2.4" fill="currentColor"/></g>'
    '<g transform="rotate(14 34 18)"><rect x="22" y="5" width="22" height="22" rx="5" fill="#fff" stroke="currentColor" stroke-width="2.5"/>'
    '<circle cx="28" cy="11" r="2.2" fill="currentColor"/><circle cx="38" cy="11" r="2.2" fill="currentColor"/>'
    '<circle cx="28" cy="21" r="2.2" fill="currentColor"/><circle cx="38" cy="21" r="2.2" fill="currentColor"/></g>'
    '</svg>')


def titre_section(texte: str, ancre: str = "") -> str:
    attribut = f' id="{ancre}"' if ancre else ""
    return f'<h2 class="section-title"{attribut}>{e(texte)}</h2>'


def jeu_par_id(identifiant: str):
    return next((j for j in JEUX if j["id"] == identifiant), None)


# ------------------------------------------------------------------ pages

def style_couverture(jeu: dict, accueil: bool = False) -> str:
    """Conserver les bords des illustrations 21:9 dont le titre est excentré."""
    if not jeu.get("theme", {}).get("couverture_entiere"):
        return ""
    # Sur téléphone les règles communes placent déjà les boutons sous l'image.
    cible, largeur, hauteur = (".sortie", 601, 320) if accueil else (".tete-jeu", 769, 425)
    return f"""
  <style>
    @media (min-width: {largeur}px) {{
      {cible} {{
        background: var(--jeu-sombre, var(--color-bg-dark)) center top / 100% auto no-repeat;
        width: 100%;
        aspect-ratio: 21 / 9;
        min-height: {hauteur}px;
      }}
    }}
  </style>"""


def page_accueil(lang: str) -> None:
    PAGE_COURANTE[0] = "Accueil"
    A = SITE["accueil"]
    sorties = sorted((j for j in JEUX if j.get("date_sortie")), key=lambda j: j["date_sortie"], reverse=True)
    derniere = ""
    if sorties:
        j = sorties[0]
        fond = image_jeu(j, "wide_cover.jpg") or image_jeu(j, "carte.jpg")
        logo = image_jeu(j, "logo.png")
        if image_jeu(j, "wide_cover.jpg"):  # le logo est déjà dans l'image
            logo_html = f'<h3 class="sr-only">{e(j["titre"])}</h3>'
        elif logo:
            logo_html = f'<img src="{logo}" alt="{e(j["titre"])}" class="sortie__logo">'
        else:
            logo_html = f'<h3>{e(j["titre"])}</h3>'
        derniere = f"""<section class="section">
      <div class="container">
        {titre_section(tr(A['titre_derniere_sortie'], lang))}
        <a href="{url(lang, 'games/' + j['id'] + '/')}" class="sortie" style="background-image:url('{fond}')">
          <div class="sortie__contenu">
            {logo_html}
            <p class="sortie__genre">{e(tr(j['genre'], lang))}{' · ' + e(lib('version', lang)) + ' ' + e(j['version']) if j.get('version') else ''}</p>
            <span class="btn btn--primary">{e(lib('voir_la_page', lang))}</span>
          </div>
        </a>
      </div>
    </section>"""
    # Tous les jeux sauf la dernière sortie ; atelier.js en tire trois au hasard à chaque ouverture
    # (sans JavaScript, les trois premiers restent affichés).
    au_hasard = [j for j in JEUX if not sorties or j["id"] != sorties[0]["id"]]
    cartes = "".join(carte_jeu(j, lang) for j in au_hasard)
    dernieres = [v for v in VIDEOS if v["format"] == "video"][:3]
    videos = "".join(video(v["id"], v["titre"], lang, "video") for v in dernieres)
    contenu = f"""    <section class="hero hero--atelier" style="background-image:url('{SITE['images']['bandeau_haut']}')">
      <div class="hero__content">
        <img src="{SITE['images']['avatar']}" alt="" class="hero__avatar" width="140" height="140">
        <h1 class="hero__title">{e(SITE['nom'])}</h1>
        <p class="hero__subtitle">{e(tr(A['accroche'], lang))}</p>
        {todo(A['accroche_todo'], lang) if est_todo(A.get('accroche_todo', '')) else ''}
        <div class="hero__actions">
          <a href="{url(lang, 'workflow/')}" class="btn btn--primary btn--large">{e(tr(A['bouton_workflow'], lang))}</a>
          <a href="{url(lang, 'artists/')}" class="btn btn--clair btn--large">{e(tr(A['bouton_collaborer'], lang))}</a>
        </div>
      </div>
    </section>
    {derniere}
    <section class="section section--gray">
      <div class="container">
        <h2 class="section-title">{e(tr(A['titre_jeux'], lang))}
          <button type="button" class="relancer-des" data-relancer=".grille-jeux--hasard" aria-label="{e(lib('relancer_des', lang))}" title="{e(lib('relancer_des', lang))}">{ICONE_DES}</button></h2>
        <div class="grille-jeux grille-jeux--hasard" data-hasard="3">{cartes}</div>
        <p class="text-center suite"><a href="{url(lang, 'games/')}" class="btn btn--secondary">{e(lib('tous_les_jeux', lang))} ({len(JEUX)})</a></p>
      </div>
    </section>
    <section class="section">
      <div class="container">
        {titre_section(tr(A['titre_videos'], lang))}
        <div class="grille-videos">{videos}</div>
        <p class="text-center suite"><a href="{url(lang, 'journal/')}" class="btn btn--secondary">{e(lib('toutes_les_videos', lang))}</a></p>
      </div>
    </section>"""
    style = style_couverture(sorties[0], accueil=True) if sorties else ""
    page(lang, "", tr(A["titre_page"], lang), tr(A["accroche"], lang), contenu, style=style)


def page_workflow(lang: str) -> None:
    PAGE_COURANTE[0] = "Workflow"
    W = SITE["workflow"]
    exemple = jeu_par_id(W.get("jeu_exemple", ""))
    etapes = ""
    for numero, etape in enumerate(W["etapes"], start=1):
        outils = "".join(f'<li class="puce-outil">{e(o)}</li>' for o in etape["outils"])
        ex = ""
        if exemple:
            fab = next((f for f in exemple.get("fabrication", []) if f["etape"] == etape["id"]), None)
            if fab:
                ex = f"""<div class="etape__exemple">
              <h4>{e(lib('exemple', lang))}{' :' if lang == 'fr' else ':'} <a href="{url(lang, 'games/' + exemple['id'] + '/')}">{e(exemple['titre'])}</a></h4>
              {bloc(fab['texte'], lang)}
            </div>"""
        etapes += f"""<li class="etape" id="{e(etape['id'])}">
          <span class="etape__numero">{numero}</span>
          <div class="etape__corps">
            <h3 class="etape__titre">{e(tr(etape['titre'], lang))}</h3>
            <ul class="puces-outils" aria-label="{e(lib('outils', lang))}">{outils}</ul>
            <div class="etape__colonnes">
              <div><h4>{e(lib('ce_que_fait_ia', lang))}</h4>{bloc(etape['ia'], lang)}</div>
              <div><h4>{e(lib('ce_que_je_decide', lang))}</h4>{bloc(etape['moi'], lang)}</div>
            </div>
            {ex}
          </div>
        </li>"""
    contenu = f"""    <section class="page-titre"><div class="container"><h1>{e(tr(W['titre'], lang))}</h1></div></section>
    <section class="section section--serree">
      <div class="container container--narrow">
        {bloc(W['intro'], lang, 'intro')}
        <ol class="frise">{etapes}</ol>
      </div>
    </section>"""
    page(lang, "workflow/", tr(W["titre"], lang), tr(W["titre"], lang), contenu)


def cellule_ia(jeu: dict, domaine: str, lang: str) -> str:
    info = jeu.get("ia", {}).get(domaine)
    if not info:
        return '<td class="vide">—</td>'
    return f"""<td><strong>{e(info.get('outil', ''))}</strong>
              <span class="cellule__ligne">{court(info.get('part_ia', ''), lang)}</span></td>"""


def page_ia(lang: str) -> None:
    PAGE_COURANTE[0] = "How I use AI"
    I = SITE["ia"]
    domaines = SITE["domaines_ia"]
    tete = "".join(f"<th scope=\"col\">{e(tr(v, lang))}</th>" for v in domaines.values())
    lignes = ""
    for jeu in JEUX:
        if jeu.get("ia"):
            cellules = "".join(cellule_ia(jeu, d, lang) for d in domaines)
        else:
            cellules = f'<td colspan="{len(domaines)}" class="vide">{e(lib("a_completer", lang))}</td>'
        lignes += f"""<tr><th scope="row"><a href="{url(lang, 'games/' + jeu['id'] + '/')}">{e(jeu['titre'])}</a></th>{cellules}</tr>"""
    contenu = f"""    <section class="page-titre"><div class="container"><h1>{e(tr(I['titre'], lang))}</h1></div></section>
    <section class="section section--serree">
      <div class="container container--narrow">{bloc(I['position'], lang, 'intro')}</div>
      <div class="container">
        <h2 class="sous-titre">{e(tr(I['titre_tableau'], lang))}</h2>
        <div class="tableau-defile">
          <table class="tableau-ia">
            <thead><tr><th scope="col">{e(lib('jeu', lang))}</th>{tete}</tr></thead>
            <tbody>{lignes}</tbody>
          </table>
        </div>
        <p class="note">{e(tr(I['note_tableau'], lang))}</p>
      </div>
    </section>"""
    page(lang, "ai/", tr(I["titre"], lang), tr(I["titre_tableau"], lang), contenu)


def page_jeux(lang: str) -> None:
    PAGE_COURANTE[0] = "Games"
    J = SITE["jeux"]
    cartes = "".join(carte_jeu(j, lang) for j in JEUX)
    corayne = {"en": "Corayne: Songs of the Depths — visual novel RPG", "fr": "Corayne : Songs of the Depths — visual novel RPG"}
    contenu = f"""    <section class="page-titre"><div class="container"><h1>{e(tr(J['titre'], lang))}</h1>
      <p>{e(tr(J['intro'], lang))}</p></div></section>
    <section class="section section--serree">
      <div class="container">
        {todo(J['intro_todo'], lang) if est_todo(J.get('intro_todo', '')) else ''}
        <div class="grille-jeux">{cartes}</div>
        <div class="appel">
          <p>{e(tr(SITE['proposer']['appel'], lang))}</p>
          <a href="{url(lang, 'suggest/')}" class="btn btn--primary">{e(tr(SITE['menu']['proposer'], lang))}</a>
        </div>
        <h2 class="sous-titre">{e(lib('aussi', lang))}</h2>
        <a href="{url(lang, 'projects/corayne.html')}" class="lien-corayne">
          <img src="/assets/images/projects/corayne/hero.jpg" alt="" loading="lazy">
          <span>{e(tr(corayne, lang))}</span>
        </a>
      </div>
    </section>"""
    page(lang, "games/", tr(J["titre"], lang), tr(J["intro"], lang), contenu)


def place(rang: int, lang: str) -> str:
    if lang == "fr":
        suffixe = "er" if rang == 1 else "e"
    else:
        suffixe = "th" if 11 <= rang % 100 <= 13 else {1: "st", 2: "nd", 3: "rd"}.get(rang % 10, "th")
    return f"{rang}<sup>{suffixe}</sup>"


def ancre_jam(jam: dict) -> str:
    return f"{jam['jam']}-{jam['jeu']}"


def renvois_jams(jeu: dict, lang: str) -> str:
    liens = []
    for jam in JAMS:
        if jam["jeu"] == jeu["id"]:
            r = jam.get("resultat")
            infos = (f'{place(r["rang"], lang)} {tr(SITE["jams"]["sur"], lang)} {r["total"]}'
                     if r else tr(SITE["jams"]["attente"], lang))
            liens.append(f'<a href="{url(lang, "jams/#" + ancre_jam(jam))}">'
                         f'{e(jam["nom"])} · {infos} <span aria-hidden="true">→</span></a>')
    return f'<div class="liens-jams">{"".join(liens)}</div>' if liens else ""


def carte_jam(jam: dict, lang: str) -> str:
    J = SITE["jams"]

    def label(cle):
        return e(tr(J[cle], lang))

    def note(valeur):
        nombre = f"{valeur:.3f}"
        if nombre.endswith("0"):
            nombre = nombre[:-1]
        return nombre.replace(".", ",") if lang == "fr" else nombre

    jeu = jeu_par_id(jam["jeu"])
    fiche = url(lang, "games/" + jeu["id"] + "/")
    adresse = "https://itch.io/jam/" + jam["jam"]
    themes = " + ".join(e(t) for t in jam["themes"])
    if themes:
        themes = label("themes" if len(jam["themes"]) > 1 else "theme") + " · " + themes
    date = date_lisible(jam["fin_votes"], lang)
    date_html = f'<time datetime="{jam["fin_votes"]}">{e(date)}</time>' if date else ""
    r = jam.get("resultat")
    tableau = ""
    if r:
        image = image_jeu(jeu, "carte.jpg")
        lien, action = adresse + "/results", label("classement")
        nb = r["notes"]
        bilan = f"""<div class="jam__bilan">
            <div><strong>{place(r['rang'], lang)}</strong> {label('sur')} {r['total']}</div>
            <div><strong>{note(r['score'])}</strong> / 5 <span>({nb} {label('note' if nb == 1 else 'notes')})</span></div>
          </div>"""
        lignes = ""
        for critere in r["criteres"]:
            nom = critere["nom"]
            if lang == "fr":
                nom = J["criteres_fr"].get(nom, nom)
            lignes += (f'<tr><th scope="row">{e(nom)}</th><td>{note(critere["score"])}</td>'
                       f'<td>{place(critere["rang"], lang)}</td></tr>')
        if lignes:
            tableau = f"""<div class="jam__details"><table>
            <caption class="sr-only">{e(jeu['titre'])} — {e(jam['nom'])}</caption>
            <thead><tr><th scope="col">{label('critere')}</th><th scope="col">{label('score')} / 5</th>
              <th scope="col">{label('rang')}</th></tr></thead>
            <tbody>{lignes}</tbody>
          </table></div>"""
    else:
        image = image_jeu(jeu, "wide_cover.jpg") or image_jeu(jeu, "carte.jpg")
        lien = jam.get("soumission") or adresse
        action = label("soumission" if jam.get("soumission") else "lien")
        bilan = f'<p class="jam__fin">{label("fin")} · {date_html}</p>' if date else ""
    meta = " · ".join(t for t in (themes, date_html if r else "") if t)
    return f"""<article id="{ancre_jam(jam)}" class="jam {'jam--resultat' if r else 'jam--attente'}">
        <a class="jam__image" href="{fiche}" aria-label="{e(jeu['titre'])}">
          <img src="{image}" alt="" loading="lazy">
        </a>
        <div class="jam__corps">
          <p class="jam__meta">{meta}</p>
          <h3><a href="{fiche}">{e(jeu['titre'])}</a></h3>
          <p class="jam__nom">{e(jam['nom'])}</p>
          {bilan}
          <div class="jam__actions">
            <a href="{fiche}">{label('fiche')} <span aria-hidden="true">→</span></a>
            <a href="{e(lien)}">{action} <span aria-hidden="true">↗</span></a>
          </div>
        </div>{tableau}
      </article>"""


def agenda_jams(lang: str, maintenant: datetime) -> str:
    labels = SITE["jams"]
    def label(cle):
        return e(tr(labels[cle], lang))

    deja_affichees = {j["jam"] for j in JAMS}
    cartes = []
    for jam in lire_json(DONNEES / "agenda.json"):
        debut, fin = (datetime.fromisoformat(jam[cle]) for cle in ("debut", "fin"))
        slug = jam["jam"]
        if not re.fullmatch(r"[a-z0-9-]+", slug) or fin <= debut:
            raise ValueError(f"Vérifier la fiche de la jam {slug}")
        if slug in deja_affichees or maintenant >= fin:
            continue
        deja_affichees.add(slug)
        mois = MOIS[lang][debut.month - 1]
        date_fin = date_lisible(fin.date().isoformat(), lang)
        etat = "encours" if maintenant >= debut else "avenir"
        carte = f"""<li id="{slug}" class="agenda-jam" data-etat="{etat}">
          <time class="agenda-date" datetime="{debut.isoformat()}">
            <strong>{debut.day}</strong> {mois} {debut.year}
            <span>{debut:%H:%M}</span>
          </time>
          <div class="agenda-fiche">
            <span class="agenda-etat">{label(etat)}</span>
            <h3><a href="https://itch.io/jam/{slug}">{e(jam["nom"])}&nbsp;<span aria-hidden="true">↗</span></a></h3>
            <p>{e(tr(jam["texte"], lang))}</p>
            <p class="agenda-fin">{label("cloture")} <time datetime="{fin.isoformat()}">{date_fin} · {fin:%H:%M}</time></p>
          </div>
        </li>"""
        cartes.append((debut, carte))
    if not cartes:
        return ""
    return f"""<section id="agenda" data-ouvert="{label('encours')}">
        <h2>{label("agenda")}</h2>
        <p>{label("inscriptions")}</p>
        <ul class="agenda-liste">{''.join(c for _, c in sorted(cartes))}</ul>
      </section>"""


def page_jams(lang: str) -> None:
    PAGE_COURANTE[0] = "Jams"
    J = SITE["jams"]
    titre, intro = tr(J["titre"], lang), tr(J["intro"], lang)
    contenu = f"""    <section class="page-titre"><div class="container">
      <h1>{e(titre)}</h1><p>{e(intro)}</p></div></section>
    <div class="container palmares">"""
    agenda = agenda_jams(lang, datetime.now(timezone.utc))
    contenu += agenda
    for publie, cle in ((True, "resultats"), (False, "attente")):
        entrees = [j for j in JAMS if bool(j.get("resultat")) == publie]
        if entrees:
            entrees.sort(key=lambda j: j["fin_votes"] or ("0000" if publie else "9999"), reverse=publie)
            cartes = "".join(carte_jam(j, lang) for j in entrees)
            contenu += f"""<section>
        <h2>{e(tr(J[cle], lang))}</h2>
        <div class="jams-{cle}">{cartes}</div>
      </section>"""
    style = """
  <link rel="stylesheet" href="/assets/css/agenda.css">
  <script defer src="/assets/js/agenda.js"></script>""" if agenda else ""
    page(lang, "jams/", titre, intro, contenu + "</div>", style=style)


def page_jeu(jeu: dict, lang: str) -> None:
    PAGE_COURANTE[0] = f"Page du jeu {jeu['titre']}"
    S = SITE["sections_jeu"]
    chemin = f"games/{jeu['id']}/"
    fond = image_jeu(jeu, "wide_cover.jpg") or image_jeu(jeu, "carte.jpg")
    logo = image_jeu(jeu, "logo.png")
    liens = jeu.get("liens", {})

    # 1. En-tête
    infos = [e(tr(jeu["genre"], lang))]
    if jeu.get("version"):
        infos.append(f"{e(lib('version', lang))} {e(jeu['version'])}")
    if jeu.get("plateformes"):
        deux_points = " :" if lang == "fr" else ":"
        infos.append(f"{e(lib('ou_jouer', lang))}{deux_points} {e(plateformes(jeu, lang))}")
    boutons = ""
    if liens.get("itch"):
        boutons += f'<a href="{e(liens["itch"])}" target="_blank" rel="noopener" class="btn btn--primary btn--large">{ICONE_ITCH} {e(lib("jouer_itch", lang))}</a>'
    # Une vidéo choisie à la main (vidéo de gameplay) passe avant la bande-annonce reprise de la chaîne.
    video_choisie = liens.get("video_presentation")
    libelle_video = lib("video_presentation" if video_choisie else "bande_annonce", lang)
    if video_choisie and liens.get("libelle_video"):
        libelle_video = tr(liens["libelle_video"], lang)
    if video_choisie or liens.get("bande_annonce"):
        boutons += f'<a href="#bande-annonce" class="btn btn--clair btn--large">{e(libelle_video)}</a>'
    # La wide_cover d'itch.io porte déjà le logo : on ne le répète pas par-dessus.
    if image_jeu(jeu, "wide_cover.jpg"):
        titre_html = f'<h1 class="sr-only">{e(jeu["titre"])}</h1>'
    elif logo:
        titre_html = f'<h1 class="tete-jeu__logo"><img src="{logo}" alt="{e(jeu["titre"])}"></h1>'
    else:
        titre_html = f'<h1 class="tete-jeu__titre">{e(jeu["titre"])}</h1>'
    cadrage = " tete-jeu--haut" if jeu.get("theme", {}).get("titre_en_haut") else ""
    contenu = f"""    <section class="tete-jeu{cadrage}" style="background-image:url('{fond}')">
      <div class="container tete-jeu__contenu">
        {titre_html}
        <p class="tete-jeu__infos">{' · '.join(infos)}</p>
        <div class="hero__actions">{boutons}</div>
      </div>
    </section>"""

    sections = ""
    video_principale = video_choisie or liens.get("bande_annonce") or liens.get("short")
    format_v = "video" if (video_choisie or liens.get("bande_annonce")) else "short"
    lecteur = video(video_principale, jeu['titre'] + ' — ' + libelle_video, lang, format_v)

    if jeu.get("statut") != "complet":
        if lecteur:
            sections += f"""<section class="section section--serree" id="bande-annonce">
      <div class="container container--narrow">{lecteur}</div>
    </section>"""
        sections += f"""<section class="section section--serree"><div class="container container--narrow">
        {bloc(jeu.get('a_completer', 'TODO : page à compléter.'), lang)}
      </div></section>"""
    else:
        # 2. En bref : le résumé, et la bande-annonce à côté
        if lecteur:
            classe = " bref--short" if format_v == "short" else ""
            bref = f"""<div class="bref{classe}">
          <div class="bref__texte">{bloc(jeu.get('resume', ''), lang, 'intro')}</div>
          <div class="bref__video" id="bande-annonce">{lecteur}</div>
        </div>"""
        else:
            bref = bloc(jeu.get('resume', ''), lang, 'intro')
        sections += f"""<section class="section section--serree"><div class="container">
        {titre_section(tr(S['en_bref'], lang))}
        {bref}{renvois_jams(jeu, lang)}
        {galerie(captures(jeu, 'captures'), jeu['titre'], jeu.get('legendes'), lang)}
      </div></section>"""

        # 3. Fabrication
        noms_etapes = {et["id"]: tr(et["titre"], lang) for et in SITE["workflow"]["etapes"]}
        items = ""
        for fab in jeu.get("fabrication", []):
            outils = "".join(f'<li class="puce-outil">{e(o)}</li>' for o in fab.get("outils", []))
            items += f"""<li class="etape etape--courte">
            <div class="etape__corps">
              <h3 class="etape__titre"><a href="{url(lang, 'workflow/#' + fab['etape'])}">{e(noms_etapes.get(fab['etape'], fab['etape']))}</a></h3>
              <ul class="puces-outils">{outils}</ul>
              {bloc(fab.get('texte', ''), lang)}
            </div></li>"""
        sections += f"""<section class="section section--gray section--serree"><div class="container container--narrow">
        {titre_section(tr(S['fabrication'], lang))}
        <ol class="frise frise--courte">{items}</ol>
      </div></section>"""

        # 4. IA
        lignes = ""
        for domaine, libelle in SITE["domaines_ia"].items():
            info = jeu.get("ia", {}).get(domaine)
            if not info:
                continue
            lignes += f"""<tr><th scope="row">{e(tr(libelle, lang))}</th>
              <td>{e(info.get('outil', ''))}</td>
              <td>{court(info.get('part_ia', ''), lang)}</td>
              <td>{court(info.get('mon_role', ''), lang)}</td></tr>"""
        sections += f"""<section class="section section--serree"><div class="container">
        {titre_section(tr(S['ia'], lang))}
        <div class="tableau-defile"><table class="tableau-ia tableau-ia--jeu">
          <thead><tr><th scope="col"></th><th scope="col">{e(lib('outil', lang))}</th><th scope="col">{e(lib('part_ia', lang))}</th><th scope="col">{e(lib('mon_role', lang))}</th></tr></thead>
          <tbody>{lignes}</tbody>
        </table></div>
      </div></section>"""

        # 5. Éditeur
        if jeu.get("editeur") and jeu.get("editeur_details"):
            puces = "".join(f"<li>{en_ligne(p)}</li>" for p in tr(jeu["editeur_details"], lang))
            demo = ""
            if liens.get("video_customisation"):
                titre_demo = tr(liens["libelle_customisation"], lang)
                demo = video(liens["video_customisation"], titre_demo, lang) + "\n        "
            sections += f"""<section class="section section--gray section--serree"><div class="container container--narrow">
        {titre_section(tr(S['editeur'], lang))}
        {demo}<ul class="liste-editeur">{puces}</ul>
        <p class="avertissement">{e(tr(S['editeur_windows'], lang))}</p>
        {galerie(captures(jeu, 'captures_editeur'), jeu['titre'] + ' — ' + tr(S['editeur'], lang), jeu.get('legendes'), lang)}
      </div></section>"""

        # 6. Leçons
        if jeu.get("lecons"):
            cartes = ""
            for lecon in jeu["lecons"]:
                # Seules les colonnes remplies s'affichent (essai, solution et suite sont facultatifs).
                colonnes = "".join(
                    f"<div><h4>{e(lib(champ, lang))}</h4>{bloc(lecon[champ], lang)}</div>"
                    for champ in ("probleme", "essai", "solution", "suite") if lecon.get(champ))
                cartes += f'<article class="lecon">{colonnes}</article>'
            sections += f"""<section class="section section--serree"><div class="container">
        {titre_section(tr(S['lecons'], lang))}
        <div class="lecons">{cartes}</div>
      </div></section>"""

        # 7. Collaborateurs
        if jeu.get("collaborateurs"):
            sections += f"""<section class="section section--dark section--serree"><div class="container container--narrow text-center">
        {titre_section(tr(S['collaborateurs'], lang))}
        {bloc(jeu['collaborateurs'], lang)}
        <p><a href="{url(lang, 'artists/')}" class="btn btn--primary">{e(lib('voir_collaborer', lang))}</a></p>
      </div></section>"""

    description = tr(jeu.get("resume", ""), lang) or f"{jeu['titre']} — {tr(jeu['genre'], lang)}"
    if est_todo(description):
        description = f"{jeu['titre']} — {tr(jeu['genre'], lang)}"
    body, style = theme_jeu(jeu)
    style += style_couverture(jeu)
    feuille = f"/assets/css/jeux/{jeu['id']}.css"
    if (RACINE / feuille.lstrip("/")).is_file():
        style += f'\n  <link rel="stylesheet" href="{e(feuille)}">'
    if body:
        sections = f"""<div class="corps-jeu"><div class="feuille-jeu">
{sections}
    </div></div>"""
    page(lang, chemin, jeu["titre"], description.split("\n")[0].replace("**", "")[:300], contenu + sections,
         image=image_jeu(jeu, "social.jpg"), favicon=image_jeu(jeu, "favicon.png"),
         body=body, style=style)


def theme_jeu(jeu: dict) -> tuple:
    """Couleurs, police et fond peint du jeu (champ "theme") : attributs de la balise body et style de l'en-tête."""
    theme = jeu.get("theme")
    if not theme:
        return "", ""
    variables = [f"--jeu-fond: {theme.get('fond', '#1a1a2e')}", f"--jeu-accent: {theme.get('accent', '#c9a227')}"]
    fond = image_jeu(jeu, "fond.jpg")
    if fond:
        variables.append(f"--jeu-image: url('{fond}')")
    style = ""
    police = theme.get("police")
    if police and (RACINE / "assets" / "fonts" / "jeux" / police["fichier"]).exists():
        famille = police["famille"]
        variables.append(f"--jeu-police: '{famille}'")
        style = f"""
  <style>@font-face {{ font-family: '{e(famille)}'; src: url('/assets/fonts/jeux/{e(police['fichier'])}') format('woff'); font-style: {e(police.get('style', 'normal'))}; font-display: swap; }}</style>"""
    return f' class="page-jeu" style="{e("; ".join(variables))}"', style


def liste_attente(lang: str) -> str:
    """Tableau des jeux proposés : type de jeu et état du projet. Rien sur les demandeurs."""
    L = lire_json(DONNEES / "suggestions.json")
    if not L["demandes"]:
        return ""
    lignes = "".join(
        f'<tr><td>{e(tr(d["type"], lang))}</td><td>{e(tr(L["etats"][d["etat"]], lang))}</td></tr>'
        for d in L["demandes"])
    return f"""
    <section class="section section--gray section--serree">
      <div class="container container--narrow">
        {titre_section(tr(L['titre'], lang))}
        <table class="tableau-ia tableau-ia--attente">
          <thead><tr><th scope="col">{e(tr(L['colonne_type'], lang))}</th><th scope="col">{e(tr(L['colonne_etat'], lang))}</th></tr></thead>
          <tbody>{lignes}</tbody>
        </table>
      </div>
    </section>"""


def page_proposer(lang: str) -> None:
    """Formulaire où les visiteurs proposent un type de jeu (Netlify Forms, formulaire « proposition »)."""
    PAGE_COURANTE[0] = "Suggest"
    P = SITE["proposer"]
    genres = "".join(f'<option value="{e(tr(g, "en"))}">{e(tr(g, lang))}</option>' for g in P["genres"])
    contenu = f"""    <section class="page-titre"><div class="container"><h1>{e(tr(P['titre'], lang))}</h1>
      <p>{e(tr(P['intro'], lang))}</p></div></section>
    <section class="section section--serree">
      <div class="container container--narrow">
        {bloc(P.get('texte', ''), lang)}
        <form name="proposition" method="POST" action="{url(lang, 'suggest/thanks/')}" data-netlify="true" netlify-honeypot="champ-piege" class="formulaire">
          <input type="hidden" name="form-name" value="proposition">
          <input type="hidden" name="langue" value="{lang}">
          <p class="piege" aria-hidden="true"><label>Ne pas remplir : <input name="champ-piege" tabindex="-1" autocomplete="off"></label></p>
          <label>{e(tr(P['champ_genre'], lang))}<select name="genre" required><option value="">—</option>{genres}</select></label>
          <label>{e(tr(P['champ_references'], lang))}<input type="text" name="references" placeholder="{e(tr(P['exemple_references'], lang))}"></label>
          <label>{e(tr(P['champ_idee'], lang))}<textarea name="idee" rows="6" required></textarea></label>
          <label class="case"><input type="checkbox" name="editeur" value="oui"> {e(tr(P['champ_editeur'], lang))}</label>
          <label>{e(tr(P['champ_pseudo'], lang))}<input type="text" name="pseudo" autocomplete="nickname"></label>
          <label>{e(tr(P['champ_email'], lang))}<input type="email" name="email" autocomplete="email"></label>
          <button type="submit" class="btn btn--primary btn--large">{e(tr(P['envoyer'], lang))}</button>
        </form>
      </div>
    </section>"""
    page(lang, "suggest/", tr(P["titre"], lang), tr(P["intro"], lang), contenu + liste_attente(lang))

    merci = f"""    <section class="page-titre"><div class="container"><h1>{e(tr(P['merci_titre'], lang))}</h1>
      <p>{e(tr(P['merci_texte'], lang))}</p>
      <p><a href="{url(lang, 'games/')}" class="btn btn--primary">{e(tr(P['retour'], lang))}</a></p></div></section>"""
    page(lang, "suggest/thanks/", tr(P["merci_titre"], lang), tr(P["merci_texte"], lang), merci)


def page_collaborer(lang: str) -> None:
    PAGE_COURANTE[0] = "Collaborate"
    C = SITE["collaborer"]
    engagements = "".join(
        f'<article class="engagement"><h3>{e(tr(g["titre"], lang))}</h3>{bloc(g["texte"], lang)}</article>'
        for g in C["engagements"])
    options = f'<option value="">{e(tr(C["choix_aucun"], lang))}</option>' + "".join(
        f'<option value="{e(j["titre"])}">{e(j["titre"])}</option>' for j in JEUX)
    contenu = f"""    <section class="page-titre"><div class="container"><h1>{e(tr(C['titre'], lang))}</h1>
      <p>{e(tr(C['intro'], lang))}</p></div></section>
    <section class="section section--serree">
      <div class="container container--narrow">
        <h2 class="sous-titre">{e(tr(C['titre_cherche'], lang))}</h2>
        {bloc(C['cherche'], lang)}
        <h2 class="sous-titre">{e(tr(C['titre_engagements'], lang))}</h2>
        <div class="engagements">{engagements}</div>
        <h2 class="sous-titre">{e(tr(C['titre_conditions'], lang))}</h2>
        {bloc(C['conditions'], lang)}
      </div>
    </section>
    <section class="section section--gray section--serree">
      <div class="container container--narrow">
        {titre_section(tr(C['titre_formulaire'], lang), 'formulaire')}
        <form name="contact" method="POST" action="{url(lang, 'artists/thanks/')}" data-netlify="true" netlify-honeypot="champ-piege" class="formulaire">
          <input type="hidden" name="form-name" value="contact">
          <input type="hidden" name="langue" value="{lang}">
          <p class="piege" aria-hidden="true"><label>Ne pas remplir : <input name="champ-piege" tabindex="-1" autocomplete="off"></label></p>
          <label>{e(tr(C['champ_nom'], lang))}<input type="text" name="nom" required autocomplete="name"></label>
          <label>{e(tr(C['champ_email'], lang))}<input type="email" name="email" required autocomplete="email"></label>
          <label>{e(tr(C['champ_portfolio'], lang))}<input type="url" name="portfolio" placeholder="https://"></label>
          <label>{e(tr(C['champ_jeu'], lang))}<select name="jeu">{options}</select></label>
          <label>{e(tr(C['champ_message'], lang))}<textarea name="message" rows="6" required></textarea></label>
          <button type="submit" class="btn btn--primary btn--large">{e(tr(C['envoyer'], lang))}</button>
        </form>
      </div>
    </section>"""
    page(lang, "artists/", tr(C["titre"], lang), tr(C["intro"], lang), contenu)

    merci = f"""    <section class="page-titre"><div class="container"><h1>{e(tr(C['merci_titre'], lang))}</h1>
      <p>{e(tr(C['merci_texte'], lang))}</p>
      <p><a href="{url(lang, '')}" class="btn btn--primary">{e(tr(C['retour'], lang))}</a></p></div></section>"""
    page(lang, "artists/thanks/", tr(C["merci_titre"], lang), tr(C["merci_texte"], lang), merci)


MOIS = {"en": ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"],
        "fr": ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre", "octobre", "novembre", "décembre"]}


def date_lisible(date: str, lang: str) -> str:
    """2026-11-29 → « 29 November 2026 » ou « 29 novembre 2026 »."""
    try:
        annee, mois, jour = (int(x) for x in date.split("-"))
        return f"{jour} {MOIS[lang][mois - 1]} {annee}"
    except (ValueError, IndexError):
        return date


def page_journal(lang: str) -> None:
    PAGE_COURANTE[0] = "Journal"
    J = SITE["journal"]
    def label(cle):
        return e(tr(J[cle], lang))

    billets = sorted(JOURNAL.get("devlogs", []), key=lambda d: d["date"], reverse=True)
    jeux = {}
    devlogs = ""
    for d in billets:
        jeu = d.get("jeu", "")
        if jeu:
            jeux[jeu] = jeu_par_id(jeu)["titre"]
        titre = e(tr(d["titre"], lang))
        lien = ""
        if d.get("lien"):
            titre = f'<a href="{e(d["lien"])}" target="_blank" rel="noopener">{titre}</a>'
            lien = f'<span class="billet-lien">{label("lire")} <span aria-hidden="true">↗</span></span>'
        image = f'<img src="{e(d["image"])}" alt="" width="720" height="405" loading="lazy">' if d.get("image") else ""
        devlogs += f"""<article class="billet" data-jeu="{e(jeu)}">{image}
          <div class="billet-corps">
            <time datetime="{e(d["date"])}">{e(date_lisible(d["date"], lang))}</time>
            <h3>{titre}</h3>{bloc(d.get("resume", ""), lang)}
            {lien}
          </div>
        </article>"""
    options = "".join(f'<option value="{e(ident)}">{e(nom)}</option>'
                      for ident, nom in sorted(jeux.items(), key=lambda item: item[1].casefold()))
    pagination = f"""<nav class="pages-journal" aria-label="{label('pages')}" hidden
      data-precedent="{label('precedent')}" data-suivant="{label('suivant')}"></nav>"""
    if not devlogs:
        devlogs = todo("TODO : aucun devlog pour l'instant. Lesquels veux-tu publier ici (des devlogs itch.io existants, des articles écrits pour le site) ?", lang)
    videos = "".join(video(v["id"], v["titre"], lang, v["format"]) for v in VIDEOS if v["format"] == "video")
    shorts = "".join(video(v["id"], v["titre"], lang, v["format"]) for v in VIDEOS if v["format"] == "short")
    contenu = f"""    <section class="page-titre"><div class="container"><h1>{e(tr(J['titre'], lang))}</h1></div></section>
    <section class="section section--serree journal">
      <div id="billets" class="container">
        <div class="journal-barre">
          <h2>{label("titre_devlogs")}</h2>
          <span class="journal-compte" role="status" data-sur="{label('sur')}">{len(billets)}</span>
          <select id="jeu-journal" aria-label="{label('filtrer')}" hidden>
            <option value="">{label('tous')}</option>{options}
          </select>
          <a href="#videos">{label("vers_videos")} ↓</a>
        </div>
        <div class="journal-grille">{devlogs}</div>
        {pagination}
      </div>
    </section>
    <section id="videos" class="section section--gray section--serree">
      <div class="container">
        <a class="journal-retour" href="#billets">↑ {label("vers_billets")}</a>
        {titre_section(tr(J['titre_videos'], lang))}
        <div class="grille-videos">{videos}</div>
        <div class="grille-shorts">{shorts}</div>
        <p class="text-center suite"><a href="{SITE['liens']['youtube']}" target="_blank" rel="noopener" class="btn btn--secondary">{ICONE_YOUTUBE} YouTube</a></p>
      </div>
    </section>"""
    style = """
  <link rel="stylesheet" href="/assets/css/journal.css">
  <script defer src="/assets/js/journal.js"></script>"""
    page(lang, "journal/", tr(J["titre"], lang), tr(J["intro"], lang), contenu, style=style)


def page_toolbox(lang: str) -> None:
    PAGE_COURANTE[0] = "Toolbox (cachée)"
    T = SITE["toolbox"]
    contenu = f"""    <section class="page-titre"><div class="container"><h1>{e(tr(T['titre'], lang))}</h1></div></section>
    <section class="section section--serree"><div class="container container--narrow">{bloc(T['intro'], lang)}</div></section>"""
    page(lang, "toolbox/", tr(T["titre"], lang), tr(T["titre"], lang), contenu)


# ------------------------------------------------------------------ pages fixes (Corayne)

def recopier_pages_fixes() -> None:
    source = RACINE / "pages_fixes"
    for fichier in source.rglob("*"):
        if fichier.is_dir():
            continue
        relatif = fichier.relative_to(source)
        cible = PUBLIC / relatif
        cible.parent.mkdir(parents=True, exist_ok=True)
        if fichier.suffix != ".html" or len(relatif.parts) < 2:
            shutil.copy2(fichier, cible)
            continue
        lang = relatif.parts[0]
        chemin = "/".join(relatif.parts[1:])
        texte = fichier.read_text(encoding="utf-8")
        texte = re.sub(r"<header class=\"header\">.*?</header>", lambda _: entete(lang, chemin), texte, count=1, flags=re.S)
        texte = re.sub(r"<footer class=\"footer\">.*?</footer>", lambda _: pied(lang), texte, count=1, flags=re.S)
        if "atelier.css" not in texte:
            texte = texte.replace('<link rel="stylesheet" href="/assets/css/main.css">',
                                  '<link rel="stylesheet" href="/assets/css/main.css">\n  <link rel="stylesheet" href="/assets/css/atelier.css">', 1)
        cible.write_text(texte, encoding="utf-8")
        if lang == "en":
            PAGES.append(chemin)


# ------------------------------------------------------------------ fichiers annexes

def ecrire_sitemap() -> None:
    lignes = []
    for chemin in PAGES:
        if "thanks" in chemin or chemin.startswith("toolbox"):
            continue
        for lang in LANGUES:
            alternatives = "".join(
                f'\n    <xhtml:link rel="alternate" hreflang="{l}" href="{SITE["adresse"]}{url(l, chemin)}"/>' for l in LANGUES)
            lignes.append(f"  <url>\n    <loc>{SITE['adresse']}{url(lang, chemin)}</loc>{alternatives}\n  </url>")
    (PUBLIC / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
        + "\n".join(lignes) + "\n</urlset>\n", encoding="utf-8")


def ecrire_todos() -> None:
    lignes = ["# TODO", "",
              "Liste fabriquée par `construire.py` à chaque construction : chaque ligne est un texte à écrire.",
              "Remplace le texte qui commence par « TODO » dans le fichier indiqué, puis relance la construction.", ""]
    page_prec = None
    for page_nom, texte in TODOS:
        if page_nom != page_prec:
            lignes += ["", f"## {page_nom}", ""]
            page_prec = page_nom
        texte = re.sub(r"^TODO\s*:?\s*", "", texte)
        lignes.append(f"- [ ] {texte}")
    lignes += ["", "Où sont ces textes : `donnees/site.json` pour les pages communes, `donnees/jeux/<jeu>.json` pour les pages de jeux.", ""]
    (RACINE / "TODO.md").write_text("\n".join(lignes), encoding="utf-8")


def reprendre_bandes_annonces() -> None:
    """Une vidéo de la chaîne intitulée « <Titre du jeu> – Trailer … » remplace la bande-annonce de la fiche.

    La plus récente l'emporte : publier une nouvelle bande-annonce sur YouTube suffit à mettre la page à jour.
    """
    for jeu in JEUX:
        for v in VIDEOS:  # du plus récent au plus ancien
            titre = v["titre"].lower()
            if v["format"] == "video" and titre.startswith(jeu["titre"].lower()) and "trailer" in titre:
                if jeu.setdefault("liens", {}).get("bande_annonce") != v["id"]:
                    print(f"Bande-annonce de {jeu['titre']} : {v['id']} ({v['titre']})")
                jeu["liens"]["bande_annonce"] = v["id"]
                break


def proteger_vie_privee() -> None:
    """Retire les métadonnées des images publiées, puis cherche les mots privés dans public/.

    Les mots privés sont listés, un par ligne, dans .mots_prives.txt : ce fichier reste
    sur le PC (il n'est jamais commité ni publié). Si l'un d'eux apparaît, la construction échoue.
    """
    sys.path.insert(0, str(RACINE / "outils"))
    import nettoyer_metadonnees
    nettoyer_metadonnees.nettoyer(PUBLIC)

    liste = RACINE / ".mots_prives.txt"
    if not liste.exists():
        print("Vie privée : pas de .mots_prives.txt, aucune vérification des mots.")
        return
    mots = [m.strip() for m in liste.read_text(encoding="utf-8").splitlines() if m.strip() and not m.startswith("#")]
    trouves = []
    for fichier in PUBLIC.rglob("*"):
        if fichier.is_file():
            contenu = fichier.read_bytes().lower()
            for mot in mots:
                if mot.lower().encode("utf-8") in contenu:
                    trouves.append(f"  {fichier.relative_to(PUBLIC)} : « {mot} »")
    if trouves:
        print("VIE PRIVÉE : mots privés trouvés dans le site, à retirer avant de publier :")
        print("\n".join(trouves))
        sys.exit(1)
    print(f"Vie privée : aucun des {len(mots)} mots privés dans le site, métadonnées des images retirées.")


# ------------------------------------------------------------------ principal

def numeroter_styles_et_scripts() -> None:
    """Ajoute ?v=<empreinte du fichier> aux feuilles de style et aux scripts de chaque page.

    Netlify les fait garder un an par le navigateur (netlify.toml) : sans ce numéro, un visiteur
    revenu sur le site verrait la nouvelle page avec l'ancien style. Le numéro change dès que
    le fichier change, et seulement alors."""
    import hashlib
    empreintes = {}

    def numero(m):
        chemin = m.group(1)
        if chemin not in empreintes:
            fichier = PUBLIC / chemin.lstrip("/")
            empreintes[chemin] = hashlib.md5(fichier.read_bytes()).hexdigest()[:10] if fichier.exists() else ""
        v = empreintes[chemin]
        return f'"{chemin}?v={v}"' if v else m.group(0)

    motif = re.compile(r'"(/assets/(?:css|js)/(?:[\w-]+/)*[\w.-]+\.(?:css|js))"')
    for page_html in PUBLIC.rglob("*.html"):
        texte = page_html.read_text(encoding="utf-8")
        nouveau = motif.sub(numero, texte)
        if nouveau != texte:
            page_html.write_text(nouveau, encoding="utf-8")


def charger_jams() -> None:
    # Sur le PC de l'atelier, utiliser le même environnement que l'importateur itch.io.
    # Une copie autonome du site reste constructible avec Python seul.
    source = RACINE.parent / "Godot" / "itch" / "jams"
    if source.is_dir():
        python = Path.home() / ".cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe"
        if python.is_file():
            subprocess.run([str(python), "-B", "-X", "utf8", str(RACINE / "outils" / "importer_jams.py"),
                            str(source)], check=True)
        else:
            print("Jams : environnement d’import absent, données enregistrées conservées.")
    JAMS[:] = [j for j in lire_json(DONNEES / "jams.json") if jeu_par_id(j["jeu"])]


def main() -> None:
    global SITE, VIDEOS, JOURNAL
    if "--hors-ligne" not in sys.argv:
        sys.path.insert(0, str(RACINE / "outils"))
        import videos as module_videos
        module_videos.mettre_a_jour()

    SITE = lire_json(DONNEES / "site.json")
    VIDEOS = lire_json(DONNEES / "videos.json")
    JOURNAL = lire_json(DONNEES / "journal.json")
    JEUX.clear()
    JEUX.extend(sorted((lire_json(p) for p in (DONNEES / "jeux").glob("*.json")),
                       key=lambda j: (j.get("ordre", 999), j["titre"])))
    reprendre_bandes_annonces()
    charger_jams()

    if PUBLIC.exists():
        shutil.rmtree(PUBLIC)
    PUBLIC.mkdir()
    shutil.copytree(RACINE / "assets", PUBLIC / "assets")

    for lang in LANGUES:
        page_accueil(lang)
        page_workflow(lang)
        page_ia(lang)
        page_jeux(lang)
        page_jams(lang)
        for jeu in JEUX:
            page_jeu(jeu, lang)
        page_proposer(lang)
        page_collaborer(lang)
        page_journal(lang)
        if SITE.get("toolbox_visible"):
            page_toolbox(lang)
    recopier_pages_fixes()
    numeroter_styles_et_scripts()
    ecrire_sitemap()
    ecrire_todos()
    proteger_vie_privee()
    print(f"Site construit dans public/ : {len(PAGES) * 2} pages, {len(JEUX)} jeux, {len(TODOS)} TODO.")


if __name__ == "__main__":
    main()
