# new-game-test (nom provisoire)

Metroidvania 2D en pixel art, ambition de qualité « Hollow Knight », taille réaliste pour environ un an de travail. Répondre en français ; commits et documents en français.

## Décisions prises (ne pas remettre en cause sans que Raph le demande)
- **Moteur : Godot 4** (version 4.7.2 essayée le 30 novembre 2026). GDScript ; scènes et ressources en texte (`.tscn`, `.tres`). Consulter la documentation de Godot 4 à jour (Context7) : ne pas confondre avec Godot 3.
- **Style : pixel art**, définitif.
- **Image de jeu : 640×360** (décidé le 11 décembre 2026 par Raph, remplace 960×540 : moins de pixels, rendu plus franc et plus simple à bien faire ; le héros garde ses pixels et paraît plus grand), agrandie en nombre entier (×2 en 720p, ×3 en 1080p, ×4 en 1440p, ×6 en 4K ; Steam Deck : ×2 avec bandes), filtre « au plus proche », jamais de flou. Une salle plus grande que l'écran défile : la caméra suit le héros.
- **Héros : 55 px de haut**, capuche comprise (cornes comprises avant la capuche du 6 décembre) (environ 15 % de la hauteur de l'image depuis le passage en 640×360 ; 64 px jusqu'au 6 décembre 2026, corps tassé à la demande de Raph, réglage `art/personnages/outils/corps.py`). Le peuple : de 51 à 73 px selon l'âge.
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
- L'arme, le **Sépale mécanique** (estoc, parade, planage ; dessin, machine d'états, réglages) → `docs/sepale-mecanique.md`. **Nouvelle forme le 8 décembre** : lance aux deux sépales, bouton au dos, d'après `art/personnages/reference/sepale-lance-reference.jpg` (`outils/lance.py`, § 18) ; vrai mécanisme d'ouverture (sépales, petits bras, toile) et fermeture horizontale le 9.
- **Reprendre le travail sur les personnages : lire d'abord `docs/reprise-personnages.md`** (état, décisions validées, en suspens, image de référence).
- **Site provisoire « The Sun Shadow »** (jeu web, manette DualSense) : https://raphgh31.github.io/new-game-test/, publié depuis `main` seulement (`outils/site.py`, `.github/workflows/site.yml`).
- **Réseaux sociaux** (Reels / TikTok « Week N », rythme, zones sûres, montage automatique `outils/reel/`) → `docs/reseaux-sociaux.md`.
- Méthode et outils de vérification (variantes, relevé au pixel, film Godot, test web) : skill `atelier-personnages` (`.claude/skills/`), scripts dans `outils/`.
- **Décors** peints par code en 960×540 (essais du 10 décembre : forêt et lac d'après référence, rivière inventée, `art/decors/essais/`). **À garder absolument : l'eau au coucher du soleil de `foret_lac.py`, les arbres du fond dans la brume** ; premier plan un peu plus propre, buissons à reprendre → `docs/decors.md` ; méthode et briques : skill `atelier-decors`.
- **Premier monde** (en conception depuis le 10 décembre) : une gorge creusée par une rivière, une heure par zone (matin en haut, soir au fond), le Sépale à gagner, remis par la grande créature qui porte la colonie où le héros a grandi. **Lieu de départ jouable** (cabane au bord de la gorge, à l'aube, un écran, 3 plans de parallaxe discrète, tiré de la référence de Raph par conversion puis allégé ; boîte d'éléments réutilisables `art/decors/boite/aube/`) : `apercu-jeu/depart.tscn`, site → `docs/premier-monde.md`.
- **Début du jeu peint par code** (11 décembre, méthode du Ninja, ébauche gardée par Raph puis refaite en 640×360, à améliorer pas à pas) : `apercu-jeu/debut.tscn`, générateur `art/decors/debut/debut.py`, aussi sur le site (`?salle=debut`) ; passes validées dans `docs/premier-monde.md` ; **pour reprendre : `docs/message-debut.md`**.

## Façon de travailler
- **Décider avant de produire** : sur le jeu précédent, trop de décisions ont été prises trop vite. On fixe l'univers, l'histoire, les piliers, les capacités et la carte du monde avant de coder ; on règle les sensations de jeu dans des salles grises avant le dessin.
- Nouveau personnage, ennemi ou décor : **planche de design d'abord**, intégration ensuite.
- **Ce fichier reste court** (une centaine de lignes au plus) : le détail va dans `docs/`, un document par sujet, avec un renvoi d'une ligne ici.
- Une conversation par sujet ; en fin de conversation, consigner les décisions dans les documents.

## Godot dans le cloud
L'environnement cloud **new-game-test** installe Godot 4.7.2 à chaque démarrage de session (commande `godot`, dans `~/.local/bin`) et autorise Context7. On s'en sert sans écran (`godot --headless`) pour les tests et les exports, ou avec un écran virtuel (`xvfb-run`, pilote `opengl3`) pour les captures et les vidéos (`--write-movie`). Le connecteur Godot MCP ne sert que dans Claude Code sur le PC de Raph.
