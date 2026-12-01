# new-game-test (nom provisoire)

Metroidvania 2D en pixel art, ambition de qualité « Hollow Knight », taille réaliste pour environ un an de travail. Répondre en français ; commits et documents en français.

## Décisions prises (ne pas remettre en cause sans que Raph le demande)
- **Moteur : Godot 4** (version 4.7.2 essayée le 30 novembre 2026). GDScript ; scènes et ressources en texte (`.tscn`, `.tres`). Consulter la documentation de Godot 4 à jour (Context7) : ne pas confondre avec Godot 3.
- **Style : pixel art**, définitif.
- **Image de jeu : 640×360**, agrandie en nombre entier seulement (×2 en 720p, ×3 en 1080p, ×4 en 1440p, ×6 en 4K), filtre « au plus proche », jamais de flou.
- **Personnage : environ 40 px de haut, chapeau compris** (un enfant ; les adultes font environ 50 px). Le monde et le décor priment.
- **Tuiles de 16 px** (le personnage fait environ 3 tuiles de haut).
- Sortie visée : Steam d'abord, téléphones ensuite.

## Le personnage (décidé le 1er décembre 2026, habits encore à revoir)
- Histoire → `docs/histoire.md`. Passation pour finir le héros → `docs/passation-personnage.md`.
- **Le héros : un enfant du peuple d'en bas, élevé à la surface.** Peuple non humain : grosse tête ronde, grands yeux sombres qui renvoient la lumière, longues oreilles vers l'arrière, ni nez ni bouche, petites taches lumineuses. Les gens d'en bas sont **toujours voilés ou capuchés**.
- Le héros : peau hâlée, **taches de rousseur** (ses taches lumineuses éteintes par le soleil), **chapeau de feutre noir trop grand, penché, toujours porté**, qui cache le crâne (référence : `art/personnage/peuple/reference-heros-chapeau.png`, ne pas le modifier). Environ **40 px**.
- **L'ombrelle de son père** dans le dos ; mécaniques gardées (planer, estoc avec bouffée, parade qui tourne).
- Couleurs : la surface et le héros sont chauds, le monde d'en bas est froid ; l'ensemble reste sobre.
- Détail et anciennes pistes (Vagabond silencieux, cornes) → `docs/personnage.md`.
- **Aperçu du jeu** : projet Godot `apercu-jeu/` (salle grise 640×360, personnage jouable, encore l'ancien) ; il accueillera plus tard les réglages (zone, date du jeu…).

## Façon de travailler
- **Décider avant de produire** : sur le jeu précédent, trop de décisions ont été prises trop vite. On fixe l'univers, l'histoire, les piliers, les capacités et la carte du monde avant de coder ; on règle les sensations de jeu dans des salles grises avant le dessin.
- Nouveau personnage, ennemi ou décor : **planche de design d'abord**, intégration ensuite.
- **Ce fichier reste court** (une centaine de lignes au plus) : le détail va dans `docs/`, un document par sujet, avec un renvoi d'une ligne ici.
- Une conversation par sujet ; en fin de conversation, consigner les décisions dans les documents.

## Godot dans le cloud
L'environnement cloud **new-game-test** installe Godot 4.7.2 à chaque démarrage de session (commande `godot`, dans `~/.local/bin`) et autorise Context7. On s'en sert sans écran (`godot --headless`) pour les tests et les exports, ou avec un écran virtuel (`xvfb-run`, pilote `opengl3`) pour les captures et les vidéos (`--write-movie`). Le connecteur Godot MCP ne sert que dans Claude Code sur le PC de Raph.
