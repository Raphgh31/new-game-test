# new-game-test (nom provisoire)

Metroidvania 2D en pixel art, ambition de qualité « Hollow Knight », taille réaliste pour environ un an de travail. Répondre en français ; commits et documents en français.

## Décisions prises (ne pas remettre en cause sans que Raph le demande)
- **Moteur : Godot 4** (version 4.7.2 essayée le 30 novembre 2026). GDScript ; scènes et ressources en texte (`.tscn`, `.tres`). Consulter la documentation de Godot 4 à jour (Context7) : ne pas confondre avec Godot 3.
- **Style : pixel art**, définitif.
- **Image de jeu : 960×540** (décidé le 2 décembre 2026, remplace 640×360), agrandie en nombre entier (×2 en 1080p, ×4 en 4K), filtre « au plus proche », jamais de flou. 720p, 1440p et Steam Deck (1280×800) ne tombent pas juste : solution (bandes ou zoom de caméra) à essayer dans Godot.
- **Héros : 55 px de haut**, capuche comprise (cornes comprises avant la capuche du 6 décembre) (environ 10 % de la hauteur de l'image ; 64 px jusqu'au 6 décembre 2026, corps tassé à la demande de Raph, réglage `art/personnages/outils/corps.py`). Le peuple : de 51 à 73 px selon l'âge.
- **Tuiles de 16 px** (le héros fait environ 3,5 tuiles de haut).
- Sortie visée : Steam d'abord, téléphones ensuite.

## Univers et personnages (détail dans `docs/`)
- Univers : surface végétale et presque déserte ; sous terre, un peuple non humain réfugié depuis trois siècles à cause d'un virus mortel sensible à la lumière → `docs/univers.md`.
- Le héros : enfant de ce peuple, abandonné à la surface par son père médecin, résistant au virus. Tête-bulbe, deux yeux noirs, ni bouche ni nez, rousseurs discrètes, pétales décolorés par le soleil ; cape courte brune ; l'ombrelle du père (doublure réfléchissante) → `docs/personnages.md`.
- Ce design remplace celui du « petit humain mendiant à cornes » (abandonné le 2 décembre 2026).
- **En jeu depuis le 6 décembre** : corps tassé (jambes ×0,75, buste ×0,78) et **capuche portée** à la place de toute la tête (calquée sur le concept de gauche de la planche des capuches : pointe qui repart en arrière, ouverture sombre, deux petits yeux blanc cassé ; col fin à la place du col roulé ; `outils/capuche.py`). Tête fendue et pétales restent à une ligne (`STYLE_TETE`) → `docs/reprise-personnages.md`.
- Bible graphique (proportions, palette de 20 couleurs, règles) : `docs/personnages.md` ; sprites et générateur : `art/personnages/`.
- Animations de déplacement du héros et aperçu jouable (`apercu-jeu/`, Godot et web) → `docs/animations-heros.md`.
- **Locomotion** (7 décembre) : états sol · air · mur · ruée, coyote, tampon de saut, glissade et saut muraux, ruée (E, L1), chute rapide, réception lourde (onde, poussière), correction des coins ; réglages centralisés (`apercu-jeu/reglages_heros.tres`). Capacités de départ ; un seul saut mural avant le sol, glissade de 2,5 s puis il lâche ; poses de la ruée et de la glissade dessinées ; réception lourde et **accroupi** (bas au sol, passe sous 2 tuiles) le 8 décembre → `docs/locomotion.md`.
- **Région « Le Hameau des Ronces »** (9 décembre) : 30 salles jouables dans Godot (scène principale), décor généré en Python (`art/decor/outils/`), salles construites par `outils/construire_region.gd`, testées par `outils/test_region.gd` ; carte, architecture, écologie, provisoire → `docs/hameau-des-ronces.md`.
- L'arme, le **Sépale mécanique** (estoc, parade, planage ; dessin, machine d'états, réglages) → `docs/sepale-mecanique.md`. **Nouvelle forme le 8 décembre** : lance aux deux sépales, bouton au dos, d'après `art/personnages/reference/sepale-lance-reference.jpg` (`outils/lance.py`, § 18) ; vrai mécanisme d'ouverture (sépales, petits bras, toile) et fermeture horizontale le 9.
- **Reprendre le travail sur les personnages : lire d'abord `docs/reprise-personnages.md`** (état, décisions validées, en suspens, image de référence).
- **Site provisoire « The Sun Shadow »** : https://raphgh31.github.io/new-game-test/, publié depuis `main` seulement (`outils/site.py`, `.github/workflows/site.yml`). Depuis le 9 décembre : le Hameau des Ronces, export web du jeu Godot (plus la salle grise de test, qui reste dans l'artefact « Aperçu du Vagabond »).
- Méthode et outils de vérification (variantes, relevé au pixel, film Godot, test web) : skill `atelier-personnages` (`.claude/skills/`), scripts dans `outils/`.

## Façon de travailler
- **Décider avant de produire** : sur le jeu précédent, trop de décisions ont été prises trop vite. On fixe l'univers, l'histoire, les piliers, les capacités et la carte du monde avant de coder ; on règle les sensations de jeu dans des salles grises avant le dessin.
- Nouveau personnage, ennemi ou décor : **planche de design d'abord**, intégration ensuite.
- **Ce fichier reste court** (une centaine de lignes au plus) : le détail va dans `docs/`, un document par sujet, avec un renvoi d'une ligne ici.
- Une conversation par sujet ; en fin de conversation, consigner les décisions dans les documents.

## Godot dans le cloud
L'environnement cloud **new-game-test** installe Godot 4.7.2 à chaque démarrage de session (commande `godot`, dans `~/.local/bin`) et autorise Context7. On s'en sert sans écran (`godot --headless`) pour les tests et les exports, ou avec un écran virtuel (`xvfb-run`, pilote `opengl3`) pour les captures et les vidéos (`--write-movie`). Le connecteur Godot MCP ne sert que dans Claude Code sur le PC de Raph.
