# Site « Anja's Vibe Workshop » (anjao.netlify.app)

Site statique bilingue (EN / FR). Les pages sont **fabriquées sur le PC** par `construire.py` (Python, sans bibliothèque à installer) à partir des fichiers de `donnees/`, puis commitées. Netlify publie le dossier `public/` tel quel.

| Dossier ou fichier | Contenu |
|---|---|
| `donnees/site.json` | Tous les textes communs : menu, accueil, méthode, usage de l'IA, collaborer, journal |
| `donnees/jeux/*.json` | Un fichier par jeu (format : `GAME_PAGE_FORMAT.md`) |
| `donnees/videos.json` | Dernières vidéos de la chaîne (mis à jour à chaque construction) |
| `donnees/journal.json` | Devlogs du Journal |
| `assets/` | Styles, scripts, images (`images/site/` : bandeau du haut, avatar) |
| `pages_fixes/` | Pages écrites à la main (Corayne) : recopiées telles quelles, seuls le menu et le pied de page sont remplacés |
| `public/` | **Le site fabriqué.** Ne pas le modifier à la main : il est effacé à chaque construction |
| `TODO.md` | Liste des textes à écrire, refaite à chaque construction |

## Ajouter un jeu

1. **Images** : depuis le dossier `website`, lance l'import depuis le dossier itch.io du jeu (`--captures` ajoute les captures) :
   ```powershell
   python -X utf8 outils/importer_jeu.py mon-jeu "D:/Programmation/Godot/itch/mon_jeu" --captures
   ```
2. **Fiche** : copie `donnees/jeux/phalanx.json` (fiche minimale) ou `surge.json` (page complète) sous le nom `donnees/jeux/mon-jeu.json`, et remplis-la (aide : `GAME_PAGE_FORMAT.md`).
3. **Construction** :
   ```powershell
   python -X utf8 construire.py
   ```
4. **Aperçu** : ouvre la prévisualisation « site-atelier » (ou `python -m http.server 8780 --directory public`, puis http://localhost:8780/en/).

## Modifier un texte

Tous les textes sont dans `donnees/` : change-les, puis relance `construire.py`. Un texte qui commence par `TODO` s'affiche en cadre orange et apparaît dans `TODO.md`.

Les images du haut de page ont des noms fixes : remplace `assets/images/site/bandeau_haut.jpg` (1920 × 1080, centre sombre) et `avatar_elara.jpg` (carré, avec `favicon_elara.png` en 64 × 64) par tes fichiers.

## Déployer

Netlify publie automatiquement la branche `main` du dépôt GitHub `anjammorpg/website` dès qu'elle reçoit un `git push`.

1. Construis le site (`python -X utf8 construire.py`) et vérifie l'aperçu.
2. Commit : `git add -A` puis `git commit -m "…"`.
3. Pousse : `git push`. Le site est en ligne une minute plus tard.

Les formulaires des pages *Artistes* (« contact ») et *Proposer un jeu* (« proposition ») utilisent **Netlify Forms** : les messages arrivent dans l'interface Netlify (*Forms*), où l'on peut activer une notification par e-mail. Ils ne fonctionnent pas dans l'aperçu local.

## Choix techniques

- **Pas de générateur externe** : `construire.py` remplace Eleventy ou Hugo, pour ne rien installer et que Netlify n'ait rien à construire.
- **Vidéos** : la liste est relue sur le flux public de la chaîne YouTube à chaque construction. Sans réseau, l'ancienne liste est gardée (`--hors-ligne` force ce cas). Les pages n'affichent qu'une miniature ; le lecteur YouTube ne se charge qu'au clic.
- **Anti-spam du formulaire** : un champ piège invisible (*honeypot*) que seuls les robots remplissent ; Netlify écarte ces messages.
- La page *Toolbox* existe mais reste cachée : `"toolbox_visible": true` dans `site.json` l'ajoute au menu.
