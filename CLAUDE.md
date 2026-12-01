# new-game-test (nom provisoire)

Metroidvania 2D en pixel art, ambition de qualité « Hollow Knight », taille réaliste pour environ un an de travail. Répondre en français ; commits et documents en français.

## Décisions prises (ne pas remettre en cause sans que Raph le demande)
- **Moteur : Godot 4** (version 4.7.2 essayée le 30 novembre 2026). GDScript ; scènes et ressources en texte (`.tscn`, `.tres`). Consulter la documentation de Godot 4 à jour (Context7) : ne pas confondre avec Godot 3.
- **Style : pixel art**, définitif.
- **Image de jeu : 640×360**, agrandie en nombre entier seulement (×2 en 720p, ×3 en 1080p, ×4 en 1440p, ×6 en 4K), filtre « au plus proche », jamais de flou.
- **Personnage : environ 46 px de haut, cornes comprises** (environ 13 % de la hauteur de l'image : le monde et le décor priment). Taille à confirmer par une planche de comparaison 40 / 46 / 52 px dans une vraie salle.
- **Tuiles de 16 px** (le personnage fait environ 3 tuiles de haut).
- Sortie visée : Steam d'abord, téléphones ensuite.

## Le personnage (grandes lignes, planches à refaire)
- Un **petit humain** (pas une créature, pas un bébé monstre), au style de **mendiant**.
- **Une seule cape, avec une grande capuche**, qui couvre presque tout le corps. **Tête volontairement grosse.**
- **Visage jamais visible** : le rebord de la capuche avance nettement au-dessus de l'ouverture, et c'est son ombre qui cache la tête. Seules deux petites lueurs rapprochées laissent deviner les yeux (décidé le 1er décembre 2026).
- **Deux cornes qui transpercent la capuche** (accroc dans le tissu à leur base). Cornes originales de petite créature, pas de monstre ; **vues de profil**, dans l'axe du personnage. Forme encore à choisir : spirale (peu lisible de profil à cette taille), rameaux, croissant.
- **Pas de pieds** : sous la cape, seulement le bas des jambes, après le genou, aux bouts arrondis (bandés de chiffons).
- Une petite main bandée peut retenir la cape ; tissu rapiécé, ourlet effiloché.
- **Couleurs sobres** pour l'instant : une seule palette neutre, sans teintes vives.
- Se démarquer nettement du héros de Hollow Knight (pas de masque blanc, pas de cornes claires et droites sur une silhouette noire).

- **Nouvelle piste en cours** : l'enfant de la surface, du peuple d'en bas (`docs/histoire.md`, `docs/personnage.md`). Ancienne piste : **le Vagabond silencieux** (cape « toile usée », yeux rapprochés, **parapluie d'enterrement** porté dans le dos) → `docs/personnage.md`.
- **Aperçu du jeu** : projet Godot `apercu-jeu/` (salle grise 640×360, personnage jouable) ; il accueillera plus tard les réglages (zone, date du jeu…).

## Façon de travailler
- **Décider avant de produire** : sur le jeu précédent, trop de décisions ont été prises trop vite. On fixe l'univers, l'histoire, les piliers, les capacités et la carte du monde avant de coder ; on règle les sensations de jeu dans des salles grises avant le dessin.
- Nouveau personnage, ennemi ou décor : **planche de design d'abord**, intégration ensuite.
- **Ce fichier reste court** (une centaine de lignes au plus) : le détail va dans `docs/`, un document par sujet, avec un renvoi d'une ligne ici.
- Une conversation par sujet ; en fin de conversation, consigner les décisions dans les documents.

## Godot dans le cloud
L'environnement cloud **new-game-test** installe Godot 4.7.2 à chaque démarrage de session (commande `godot`, dans `~/.local/bin`) et autorise Context7. On s'en sert sans écran (`godot --headless`) pour les tests et les exports, ou avec un écran virtuel (`xvfb-run`, pilote `opengl3`) pour les captures et les vidéos (`--write-movie`). Le connecteur Godot MCP ne sert que dans Claude Code sur le PC de Raph.
