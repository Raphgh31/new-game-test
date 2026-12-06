---
name: atelier-personnages
description: Méthode de travail sur les personnages en pixel art du jeu (héros, peuple) et sur l'aperçu jouable Godot / web. À utiliser pour toute modification d'un sprite, d'une animation, d'une planche, de la tête, des jambes, de la cape, des vitesses ou des transitions de l'animateur ; et pour vérifier un rendu (variantes côte à côte, relevé au pixel, film Godot, test web, vidéo à la vitesse du jeu).
---

# Atelier des personnages

Tout le dessin est **généré par Python** (`art/personnages/outils/`) ; l'aperçu jouable est dans `apercu-jeu/`
(Godot 4.7.2 et page web). Réponses, docs et commits **en français**.

## Avant de commencer
1. Lire `docs/reprise-personnages.md` (état, décisions validées, en suspens), puis le document du sujet :
   `docs/personnages.md` (bible graphique, tête, palette) ou `docs/animations-heros.md` (animations, jeu).
2. Ne jamais revenir sur une décision « validée par Raph » sans qu'il le demande (pose de base 18°, palette,
   960×540, héros 55 px (corps tassé du 6 décembre), tuiles 16 px…).

## Règles (retours de Raph)
- **Ne jamais retoucher un PNG à la main** : changer le générateur, puis `cd art/personnages/outils && python3 planches.py`
  (régénère planches, sprites et `apercu-jeu/personnage/heros_deplacements.{png,json}`). Il doit finir sur
  « 20 couleurs utilisées sur 20 » : aucune couleur hors palette.
- **Plusieurs variantes côte à côte d'abord** (gros plan et taille réelle), puis appliquer la meilleure partout et
  garder les autres dans le code (une ligne pour changer). Toujours dire laquelle est retenue et pourquoi.
- Réglages fins : quelques degrés, un pixel. Un **demi-pixel** ne se fait pas proprement : le dire tout de suite
  et montrer l'alternative.
- Vocabulaire : « face » = pose de base (18°), « trois-quarts » = 45°. Toutes les animations sont à 45° (`VUE_45`).
- Garder les **proportions** : rien qui fasse « ventre » ; la cape reste entière (aucune jambe ne la troue).
- Ce qu'il montre du doigt dans une image : le retrouver au pixel (`outils/pixels.py`) avant de corriger.
- Vitesse = pixels par image × images par seconde. Le pied d'appui ne va pas au-delà de ±10 px dans les poses (avant
  le tassement : jambes de 16,5 px, hanche à 16 px du sol ; × `KF` au dessin) : pour lire plus lentement à vitesse
  égale, **moins d'images par cycle**, pas une glissade.

## Où sont les réglages
| Sujet | Fichier | Constantes |
|---|---|---|
| Proportions du corps (tassement) | `corps.py` | `KL` jambes, `KY` buste, `KX` largeur, `KF` / `KF_COURSE` foulées (et pas du jeu). Tout à 1 = le héros d'avant le 6 décembre |
| Tête, pétales, peau | `orientation.py` | `STYLE_TETE` (et `STYLES_TETE`, `PEAUX`, `TACHES`), `ANGLE_FACE`, `LUMIERE` |
| Capuche (grille, pointe, yeux, états par animation) | `capuche.py` | `GRILLE_45`, `DX, DY`, `YEUX`, `ARRIERE`, `POINTES` |
| Tête fendue (cornes, fente, pousse) | `tete_fendue.py` | `VARIANTE`, `VARIANTES`, `BASE` (dessin : `crane_fendu` dans `orientation.py`) |
| Jambes de la pose complète | `orientation.py` | `STYLES_JAMBES`, `STYLE_JAMBES` (repos en jeu : `repos_jeu`) |
| Gabarit de mouvement | `mouvement.py` | `VUE_45`, `ANGLE_TETE`, `ANGLE_CORPS`, `MEDAILLON_X`, `JAMBE_LOIN_DX`, `LARG_JAMBE`, `BOUT_JAMBE`, `TUNIQUE_CUISSE` (col, hanches, cuisse et mollet : `corps.py`) |
| Poses image par image | `anim_heros.py` | `REPOS`, `REGARD`, `MARCHE`, `COURSE` (`MARCHE_8`, `COURSE_8` : anciens cycles), saut, `ARRET`, `ARRET_MARCHE`… ; `PAS_MARCHE`, `PAS_COURSE`, `ATTENTE_REGARD`, `ENTRE_REGARDS` ; table `ANIMATIONS` |
| Physique et locomotion | `apercu-jeu/heros.gd` (états sol · air · mur · ruee), `reglages_heros.tres` | `MARCHE`, `COURSE`, `VIF` (constantes) ; tout le reste dans le `.tres` (copie `RH` dans la page web) → `docs/locomotion.md` |
| Choix des images | `apercu-jeu/animateur_heros.gd` | seuils, transitions (`_au_sol`, `_reposer`, `_en_l_air`) |
| Taille du héros en jeu | `apercu-jeu/heros.gd` (collision), `sepale.gd` (`zone_active`), `apercu.gd` (repère, salle) | à reporter dans la page web si `corps.py` change la hauteur |
| Page web | `apercu-jeu/web/index.html` | **copie** de la physique et de l'animateur : toute modification de `heros.gd` ou `animateur_heros.gd` s'y reporte |
| Démonstration | `apercu-jeu/apercu.gd` | `_demo()` (minutage ; après un changement de vitesse, vérifier qu'il ne bute pas contre un mur) ; `_demo_sepale()` |
| Le Sépale (arme) | `sepale.py`, `anim_sepale.py` ; `apercu-jeu/sepale.gd`, `reglages_sepale.tres` | `VARIANTE`, `GARDES`, `DOS`, `ARME_PORTEE`, table `plane(b, c, p)` ; réglages de jeu dans le `.tres` (copie dans la page web) |

Une pose qui porte `"vue"` (repos, regard) est dessinée par `orientation.dessiner` ; les autres par `mouvement.dessiner`.

## Outils de vérification (`outils/`, à lancer depuis la racine du dépôt)
| Outil | Pour quoi |
|---|---|
| `python3 outils/cou_vide.py` | aucun vide entre la capuche et le corps, sur toutes les images |
| `python3 outils/comparer.py -i MONTEE:0,marche:2 -v "actuel=" -v "B=mv.TUNIQUE_CUISSE=0.8" -c 26,52,70,96 -z 6` | planche de variantes (réglages `mv.`, `ori.`, `ah.`, `co.` (corps), `tf.` (tête fendue) remis après chaque rangée) |
| `python3 outils/tassement.py /tmp/verif/t.png "moyen,0.8,0.85,1,0.9" 6 vues` | niveaux de tassement du corps côte à côte (vues, jeu, sepale), avec la hauteur |
| `python3 outils/pixels.py REPOS:0,arret_marche:2 -l 56,94 -x 30,62` | relevé au pixel en lettres, côte à côte |
| `python3 outils/animer.py -a "avant=MARCHE_8@6.5" -a "après=marche" -o /tmp/verif/marche.mp4` | animation à la vitesse du jeu sur un sol qui défile (glissades visibles), GIF ou MP4 |
| `outils/journal.sh 1200` | démonstration Godot sans écran : erreurs, suite des états avec x |
| `outils/film.sh 900` puis `python3 outils/images_cles.py /tmp/verif/film 96 229` (ou `--etats arret,regard`, ou `--mp4 60 400`) | vrai rendu du jeu : images clés centrées sur le héros, ou vidéo |
| `godot --headless --path apercu-jeu --script ../outils/test_manette.gd` · `node outils/test_manette_web.js` | manette (DualSense) simulée, dans Godot et sur la page web |
| `godot --headless --path apercu-jeu --script ../outils/test_locomotion.gd` · `node outils/test_locomotion_web.js` | locomotion (coyote, tampon, murs, ruée, chute rapide, coins), dans Godot et sur la page web |
| `node outils/test_web.js` | page web : états, erreurs JS, regard, arrêts, largeur mobile 390 px (captures dans `/tmp/verif`) |

Les sorties vont dans `/tmp/verif` : les montrer à Raph avec SendUserFile (images, MP4), jamais dans le dépôt.

## Boucle de travail
1. Lire les docs, localiser les réglages, relever l'état actuel (`pixels.py`, `comparer.py`).
2. Proposer des variantes (`comparer.py`, `animer.py` pour le mouvement), choisir, appliquer.
3. `python3 planches.py` (palette vérifiée).
4. Vérifier : `outils/journal.sh`, `outils/film.sh` + `images_cles.py`, `node outils/test_web.js`. Regarder les images, pas
   seulement les chiffres.
5. Consigner dans `docs/` (le document du sujet et `docs/reprise-personnages.md`) : ce qui change, pourquoi (avec les mots
   de Raph), les essais écartés. `CLAUDE.md` reste court.
6. Commit en français, poussé sur la branche de la session ; republier l'artefact « Aperçu du Vagabond »
   (slug `c23852c5-5c15-4df8-a47b-d2fa98de798a`) avec `publish_files` : `index.html` ← `apercu-jeu/web/index.html`,
   `heros_deplacements.json` et `.png`, `heros_sepale.json` et `.png` ← `apercu-jeu/personnage/`.
7. Rendre compte : ce qui a changé, la variante retenue, ce qui a été vérifié, ce qui reste imparfait.

## Pièges connus
- Le journal Godot est écrit avant le passage de l'animateur : l'image N du film montre l'état noté à N + 1
  (`images_cles.py` en tient compte). Filmer et journaliser **dans le même passage** (`film.sh` le fait).
- Godot sans écran : `godot --headless --path apercu-jeu …` ; pour des images : `xvfb-run` et `--rendering-driver opengl3`.
- Couches : jambe lointaine, tunique, pan lointain, cape (pan proche), jambe levée, col, médaillon, tête. Ce qui passe
  devant la cape ne doit pas la trouer (`pan_proche` dans `mouvement.dessiner`).
- Les détails de la tête (trame, taches) sont ancrés sur la tête, pas sur l'écran : sinon ils scintillent en mouvement.
