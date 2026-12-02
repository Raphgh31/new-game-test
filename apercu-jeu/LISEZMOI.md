# Aperçu du jeu

Bac à sable pour voir et tester le héros (l'enfant de la surface, chapeau et grand manteau noir) dans une salle grise de 640×360
(tuiles de 16 px). Ouvrir `project.godot` avec Godot 4.7, puis F5.

Clavier : flèches ou Q/D marcher, Maj courir, Espace sauter (tenir en l'air :
planer), X attaque, C parade (tenir ; V : recevoir un coup), 1 à 0 jouer une
animation telle quelle, Tab ralenti ×0,25, G quadrillage, R retour au départ,
F11 plein écran. Manette : A sauter, X attaque, B parade, Y coup reçu.

Les images du personnage (`personnage/`) sont produites par
`python3 tools/personnage/heros_anim.py` (l'ancien Vagabond : `planche.py`) ; ne pas les retoucher à la main.
Plus tard : `parametres.gd` choisira la zone, la date du jeu, etc.

## Version web
`web/index.html` reprend l'aperçu dans le navigateur (mêmes images, durées,
physique et commandes), publié en artefact privé « Aperçu du Vagabond » (titre d'origine, contenu : le nouveau héros). Pour
le republier, envoyer `web/index.html`, `personnage/sprites.png` et
`personnage/sprites.json` côte à côte.
