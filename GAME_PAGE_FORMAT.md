# Format d'une page de jeu

Un jeu = **un fichier** `donnees/jeux/<id>.json` + **un dossier d'images** `assets/images/jeux/<id>/`.
La liste *Games*, le tableau *How I use AI*, la page du jeu et la « dernière sortie » de l'accueil se construisent tout seuls avec `python -X utf8 construire.py`.

Exemple complet : `donnees/jeux/surge.json`. Exemple minimal : `donnees/jeux/phalanx.json`.

## Règles communes

- **Texte rédigé** = un objet `{"en": "…", "fr": "…"}`. L'anglais est la langue principale : s'il manque le français, l'anglais s'affiche.
- Dans un texte rédigé : une ligne vide (`\n\n`) commence un nouveau paragraphe, `**gras**` met en gras, `[texte](https://…)` fait un lien.
- **Texte à écrire plus tard** = une chaîne qui commence par `TODO` (une seule, pas d'objet en/fr), par exemple `"TODO : ton rôle sur la musique ?"`. Elle s'affiche dans un cadre orange sur le site et s'ajoute à `TODO.md`.
- Les noms de valeurs itch.io (commandes, durée, langues, tags…) restent **en anglais, tels qu'itch.io les affiche** : ils se recopient depuis la `fiche_itch.md` sans traduction.

## Champs

| Champ | Obligatoire | Type | Rôle | Exemple |
|---|---|---|---|---|
| `id` | oui | texte | Identifiant, en minuscules et tirets. Donne l'adresse de la page (`/en/games/<id>/`) et le nom du dossier d'images. | `"surge"` |
| `statut` | oui | `"complet"` ou `"a_completer"` | Une page `a_completer` affiche seulement l'en-tête, la vidéo et le champ `a_completer`. | `"complet"` |
| `titre` | oui | texte | Nom international du jeu (celui d'itch.io), identique en EN et en FR. | `"Surge"` |
| `nom_projet` | non | texte | Nom du projet Godot, pour s'y retrouver. Pas affiché. | `"Déferlante"` |
| `ordre` | non | nombre | Rang dans la liste des jeux (1 = en premier). | `1` |
| `genre` | oui | texte rédigé | Genre affiché sur les cartes et l'en-tête. | `{"en": "Tower defense", "fr": "Tower defense"}` |
| `genre_itch` | non | texte | Genre choisi sur itch.io (*Classification › Genre* de la fiche). Pas affiché pour l'instant. | `"Strategy"` |
| `version` | non | texte | Affichée « Version 0.1 ». Vide = rien d'affiché. | `"0.1"` |
| `date_sortie` | non | `AAAA-MM-JJ` | Le jeu le plus récent devient la « dernière sortie » de l'accueil. | `"2026-11-29"` |
| `plateformes` | oui | liste | Parmi `"navigateur"` et `"windows"`. | `["navigateur", "windows"]` |
| `editeur` | oui | vrai / faux | Le jeu a-t-il un éditeur sans code ? Pose le badge « Level editor » et permet la section *L'éditeur*. **Vérifier dans le projet avant de mettre `true`.** | `true` |
| `liens.itch` | oui | adresse | Page itch.io du jeu. | `"https://anjao.itch.io/surge"` |
| `liens.bande_annonce` | non | id YouTube | Les 11 caractères après `v=` dans l'adresse de la vidéo. Bouton « Watch the trailer ». Remplacé automatiquement par la vidéo la plus récente de la chaîne dont le titre commence par le titre du jeu et contient « Trailer ». | `"JaQqROz9VBg"` |
| `liens.video_presentation` | non | id YouTube | Vidéo choisie à la main (vidéo de gameplay, par exemple). Elle passe avant la bande-annonce sur la page du jeu, et le bouton devient « Watch the gameplay video ». Jamais remplacée automatiquement : pour revenir à la bande-annonce, retirer la ligne. | `"QZCRgX594tA"` |
| `liens.libelle_video` | non | texte rédigé | Libellé du bouton et de la légende pour une vidéo de présentation particulière. Le libellé de gameplay reste le choix par défaut. | `{"en":"Watch the 0.2 devlog","fr":"Voir le devlog de la 0.2"}` |
| `liens.short` | non | id YouTube | Les 11 caractères après `shorts/`. Affiché si pas de bande-annonce. | `"Y1GrSxRbpfU"` |
| `liens.video_customisation` | non | id YouTube | Démonstration sous le titre de l’atelier sur une fiche complète avec `editeur` et `editeur_details`. La vidéo principale reste en place. | `"epc1Wy86zYo"` |
| `liens.libelle_customisation` | si `video_customisation` | texte bilingue | Légende et nom accessible du lecteur de démonstration. | `{"en":"Akane in Tokyo","fr":"Akane à Tokyo"}` |
| `itch` | non | objet | Recopie de la `fiche_itch.md` (voir plus bas). Pas affiché pour l'instant ; gardé pour la future skill et pour des filtres. | |
| `a_completer` | si `statut` = `a_completer` | texte ou TODO | Ce qui s'affiche sous l'en-tête d'une page minimale. | `"TODO : page minimale…"` |
| `resume` | si complet | texte rédigé | **Le jeu en bref** : 3 à 5 lignes. | |
| `fabrication` | si complet | liste | **How it was made** : une entrée par étape réellement utilisée (voir plus bas). | |
| `ia` | si complet | objet | **AI usage** et ligne du tableau *How I use AI* (voir plus bas). | |
| `editeur_details` | si `editeur` = `true` | `{"en": [..], "fr": [..]}` | **L'éditeur** : une puce par possibilité, sans code. La phrase « ne fonctionne que dans la version Windows » est ajoutée automatiquement. | |
| `lecons` | non | liste | **Lessons learned** : problème → essai → solution, ou problème → suite (voir plus bas). | |
| `collaborateurs` | non | texte rédigé ou TODO | **For artists** : ce que ce jeu offre aux artistes (une ligne qui commence par « - » fait une puce). Un bouton vers la page *Artistes* suit. | |
| `theme` | non | objet | Couleurs, police et fond peint de la page du jeu (voir plus bas). Écrit par `outils/theme_jeu.py` d'après les réglages des pages itch.io ; jamais écrasé ensuite : on le retouche à la main. Sans lui, la page garde les couleurs du site. | |

### `itch` — recopie de la `fiche_itch.md`

| Champ | Ligne de la fiche | Exemple |
|---|---|---|
| `commandes` | *Input methods* | `["Keyboard", "Mouse"]` |
| `duree` | *Average session duration* | `"A few minutes"` |
| `joueurs` | *Player count* | `"1"` |
| `langues` | *Languages* | `["English", "French"]` |
| `tags` | *Tags* | `["tower-defense", "level-editor", …]` |
| `ia_declaree` | *AI generation disclosure* | `["Graphics", "Sound", "Text", "Code"]` |

### `fabrication` — une entrée par étape

```json
{"etape": "assets", "outils": ["OpenAI (Codex)", "Suno"], "texte": {"en": "…", "fr": "…"}}
```

`etape` reprend l'`id` d'une étape de la page *Workflow* (`donnees/site.json` › `workflow.etapes`) : `idee`, `code`, `assets`, `tests`, `publication`. Le titre de l'étape et le lien vers la page *Workflow* sont ajoutés tout seuls. Le jeu choisi dans `workflow.jeu_exemple` fournit les exemples de la page *Workflow*.

### `ia` — un domaine par clé

Clés possibles : `code`, `graphismes`, `sons`, `musique`, `textes` (un domaine absent s'affiche « — » dans le tableau).

```json
"musique": {
  "outil": "Suno",
  "part_ia": {"en": "6 tracks: …", "fr": "6 musiques : …"},
  "mon_role": "TODO : ton rôle sur la musique ?"
}
```

### `lecons` — une entrée par leçon

```json
{"probleme": {"en": "…", "fr": "…"}, "essai": {"en": "…", "fr": "…"}, "solution": {"en": "…", "fr": "…"}}
```

`probleme` est obligatoire ; `essai` (« Ce que j'ai essayé »), `solution` (« Ce qui a marché ») et `suite` (« La suite », pour un problème pas encore réglé) sont facultatifs : seules les colonnes remplies s'affichent.

### `theme` — la page à ses couleurs

| Champ | Rôle | Exemple |
|---|---|---|
| `fond` | Couleur de la page autour de la feuille blanche, sous le fond peint (celle de la page itch.io). Une version assombrie sert à l'en-tête et à *For artists*. | `"#301E12"` |
| `accent` | Bouton « Play on itch.io », titre et bouton de *For artists*. | `"#E2C98A"` |
| `police` | Police des titres de section : `famille` (nom CSS), `fichier` (dans `assets/fonts/jeux/`), `style` (`normal` ou `italic`). Facultatif. | `{"famille": "Cinzel", "fichier": "Cinzel-Variable.woff", "style": "normal"}` |

Le fond peint est `fond.jpg` dans le dossier d'images du jeu ; sans lui, la couleur `fond` suffit.

Pour des ajustements propres à une fiche, la construction charge `assets/css/jeux/<id>.css` après les styles communs si ce fichier existe.

## Dossier d'images `assets/images/jeux/<id>/`

Les noms sont fixes : le site les trouve sans qu'on les liste. `outils/importer_jeu.py` les fabrique depuis le dossier itch.io du jeu.

| Fichier | Vient de | Sert à | Obligatoire |
|---|---|---|---|
| `carte.jpg` | `itch/<jeu>/cover_en.jpg` (630 × 500) | Cartes de la liste des jeux | oui |
| `wide_cover.jpg` | `promo/wide_cover.png`, réduite à 1600 px | Fond de l'en-tête de la page et de la « dernière sortie » (le logo y est déjà) | conseillé |
| `logo.png` | `promo/logo.png`, réduit à 900 px | En-tête, seulement s'il n'y a pas de wide cover | non |
| `social.jpg` | `promo/social.png` (1200 × 630) | Aperçu quand on partage le lien | non |
| `favicon.png` | `promo/favicon.png`, réduit à 128 px | Icône de l'onglet de la page du jeu | non |
| `captures/*.jpg` | `screenshots/` ou `captures/`, 1280 px | Galerie de *Le jeu en bref*, dans l'ordre des noms | non |
| `fond.jpg` | `itch/<jeu>/fond.jpg`, réduit à 1920 px (`outils/theme_jeu.py`) | Fond peint derrière la feuille de la page | non |
| `captures_editeur/*.jpg` | `captures_editeur/`, 1280 px | Galerie de *L'éditeur* | non |

## Du dossier itch.io à la page, sans rien redemander

| Donnée de la page | Où la prendre |
|---|---|
| `titre` | Titre de la `fiche_itch.md` (`# Surge — fiche itch.io`) |
| `genre_itch`, `itch.*` | Lignes de la `fiche_itch.md` |
| `liens.itch` | Page https://anjao.itch.io/ (le lien de la carte du jeu) |
| `liens.bande_annonce`, `liens.short` | `donnees/videos.json` (titre de la vidéo qui contient le nom du jeu) |
| `version` | Titre de la bande-annonce (« V0.1 ») ou numéro affiché sur l'accueil du jeu |
| `plateformes` | Présence de `<Nom>_web.zip` et `<Nom>_windows.zip` dans le dossier itch.io |
| `editeur` | Dossier d'éditeur dans le projet (`jeu/edition`, `jeu/atelier`, `studio`…) ; dans le zip web, l'atelier est grisé |
| `resume`, `editeur_details` | Cahier des charges et `docs/JALONS.md` du projet Godot |
| `fabrication`, `ia.*.part_ia`, `lecons` | `docs/JALONS.md` et manifestes d'assets du projet |
| `ia.*.mon_role`, `collaborateurs` | Toujours un `TODO` : c'est à l'auteur de l'écrire |
| Images | `promo/`, `cover_en.jpg`, `screenshots/`, `captures_editeur/` |
