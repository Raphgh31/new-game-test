# Aperçu du jeu

Salle grise de 960×540 (tuiles de 16 px) pour tester les déplacements du héros.
Ouvrir `project.godot` avec Godot 4.7, puis F5.

Clavier : flèches ou Q/D marcher, Maj courir, Espace sauter (relâcher tôt : saut plus court),
J ou X estoc, K ou C (tenir) Sépale : parade au sol, planage en l'air ; H promontoire, L lance-graines,
1 à 0 jouer une animation telle quelle, Tab ralenti ×0,25, G quadrillage, R retour, F11 plein écran.
Manette : stick ou croix, gâchette droite pour courir, A pour sauter, X estoc, B ou gâchette gauche Sépale.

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
