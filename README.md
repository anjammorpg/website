# Site « Anja's Vibe Workshop » (anjao.netlify.app)

Site statique bilingue (EN / FR). Les pages sont **fabriquées sur le PC** par `construire.py` (Python, sans bibliothèque à installer) à partir des fichiers de `donnees/`, puis commitées. Netlify publie le dossier `public/` tel quel.

| Dossier ou fichier | Contenu |
|---|---|
| `donnees/site.json` | Tous les textes communs : menu, accueil, méthode, usage de l'IA, collaborer, journal |
| `donnees/jeux/*.json` | Un fichier par jeu (format : `GAME_PAGE_FORMAT.md`) |
| `donnees/jams.json` | Participations et résultats publics, extraits des classements mensuels |
| `donnees/videos.json` | Dernières vidéos de la chaîne (mis à jour à chaque construction) |
| `donnees/journal.json` | Devlogs du Journal |
| `donnees/suggestions.json` | Liste d'attente de la page *Proposer un jeu* : type de jeu et état, sans rien sur les demandeurs |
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

## Actualiser les jams

### Avant la publication du jeu

Ajouter une entrée dans `donnees/agenda.json` pour chaque inscription à annoncer. Le champ `jam` est la dernière partie du lien itch.io. Utiliser les horaires de dépôt en heure de Paris, avec le décalage ISO correspondant à chaque date (+01:00 en hiver, +02:00 en été). Renseigner le nom et les deux descriptions publiques. Les notes privées et les crédits restent dans le dossier de préparation.

Après construction et publication, la page affiche les inscriptions dans l’ordre des ouvertures. Le navigateur marque les dépôts ouverts puis retire les lignes à la clôture. Dès qu’une participation avec un jeu est publiée pour cette jam, le générateur la remplace dans le calendrier par sa fiche dans les participations. Les entrées expirées peuvent être retirées du fichier.

### Après la publication du jeu

Sur le PC de l’atelier, `python -X utf8 construire.py` relit les fichiers `../Godot/itch/jams/AAAA_MM/classement.xlsx` avec le Python de Codex et openpyxl. Le classeur reste intact. Le script utilise les onglets **Classement** et **Critères** et les thèmes des fichiers `jam.json`. Chaque jeu doit avoir une fiche sur le site portant son titre itch.io.

Une ligne par couple jeu et jam suffit. La colonne E peut pointer vers la jam ou la soumission itch.io. La colonne O donne la fin des votes en heure de Paris. Quand les colonnes H à K sont renseignées, le jeu passe dans les résultats, avec les notes et les rangs par critère disponibles. Les fiches des jeux renvoient à leur participation.

Les autres machines peuvent construire le site à partir de `donnees/jams.json` sans les classeurs. Pour actualiser ce fichier séparément avec un Python équipé d’openpyxl, utiliser `python -X utf8 outils/importer_jams.py "chemin/vers/itch/jams"`. Une participation archivée reste dans ce fichier même si son mois n’est plus disponible. Pour la retirer, la supprimer aussi de ce fichier.

Vérifier `/fr/jams/` et `/en/jams/` avant de publier comme ci-dessous. L’actualisation d’Excel seule ne déclenche aucun déploiement.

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
