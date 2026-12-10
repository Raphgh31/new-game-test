# Aperçu du jeu

Salle grise de 960×540 (tuiles de 16 px) pour tester les déplacements du héros.
Ouvrir `project.godot` avec Godot 4.7, puis F5.

Clavier : flèches ou Q/D marcher, Maj courir, Espace sauter (relâcher tôt : saut plus court),
J ou X estoc, K ou C (tenir) Sépale : parade au sol, planage en l'air ; H promontoire, L lance-graines,
1 à 0 jouer une animation telle quelle, Tab ralenti ×0,25, G quadrillage, R retour, F11 plein écran.
En l'air, ↓ (ou S) + Espace ou + J : attaque plongeante (l'ordre importe peu).
E (manette : L1) : ruée. En l'air, ↓ tenu : chute rapide. Contre un grand mur, pousser vers lui : glissade, puis
saut mural. Réglages de la locomotion : `reglages_heros.tres` (docs/locomotion.md). Test :
`godot --headless --path apercu-jeu --script ../outils/test_locomotion.gd`.
Manette (DualSense ou autre) : croix sauter, carré estoc, rond ou L2 (tenir) Sépale, joystick gauche ou croix
directionnelle, R2 ou R1 courir, en l'air bas + croix ou carré : plongeante, Options retour, Créer ralenti ; elle vibre
quand un coup touche. Test sans manette : `godot --headless --path apercu-jeu --script ../outils/test_manette.gd`.

- `heros.gd` : la physique seule (valeurs de l'ancien aperçu ×1,5).
- `animateur_heros.gd` : choisit les images d'après l'état physique réel ; ne bloque jamais une commande.
- `personnage/heros_deplacements.png` et `.json` : produits par `python3 planches.py`
  (dans `art/personnages/outils/`, d'après `anim_heros.py`) ; ne pas les retoucher à la main.
- `sepale.gd` : la machine d'états de l'arme ; `reglages_sepale.tres` : ses réglages (inspecteur de Godot).
- `personnage/heros_sepale.png` et `.json` : les animations de l'arme (cases de 208 × 128 ; `V` montre la zone de dégâts des coups).
- `--demo` (après `--`) joue une démonstration automatique, pour les captures ; `--demo-sepale`, celle de l'arme.

## Version web
`web/index.html` reprend l'aperçu dans le navigateur (mêmes images, durées, physique et commandes),
publié en artefact privé « Aperçu du Vagabond ». Pour le republier, envoyer `web/index.html`,
`personnage/heros_deplacements.png` et `.json`, `personnage/heros_sepale.png` et `.json` côte à côte.

## Site provisoire « The Sun Shadow »
L'écran de jeu seul (sans les panneaux de l'aperçu), plein écran, agrandi en nombre entier : `python3 outils/site.py`
le construit dans `_site/` à partir de `web/index.html` ; le workflow `.github/workflows/site.yml` le publie sur
GitHub Pages à chaque poussée qui touche `apercu-jeu/` (source de Pages : « GitHub Actions »). Adresse :
https://raphgh31.github.io/new-game-test/ . Manette (DualSense) reconnue après un premier appui sur un bouton.

## Le lieu de départ (10 décembre)
`depart.tscn` (scène principale) : la cabane au bord de la gorge, un écran, trois plans de parallaxe discrète (`decors/depart/`, produits par
`art/decors/depart/plans.py` et `animations.py`), la caméra qui suit, le tracé praticable (`lieu.json`), sans le Sépale.
`-- --salle-grise` (ou `--demo`) ouvre la salle grise ; `-- --promenade` fait marcher le héros seul. Page web :
`web/index.html?salle=depart`. → `docs/premier-monde.md`.
