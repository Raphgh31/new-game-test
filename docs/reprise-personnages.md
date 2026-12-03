# Reprise : création des personnages (état au 2 décembre 2026)

À lire en premier par la conversation qui reprend le travail sur le héros et le peuple.
La bible graphique complète est dans `docs/personnages.md` ; l'univers dans `docs/univers.md`.

## Sources
- **Image de référence de Raph** : `art/personnages/reference/planche-reference.webp` (Silencieux, Graines, Ombres voilées, Éclats, le héros, variations d'âge, expressions, poses, ambiance). La consulter en gros plan avant toute décision : Raph veut qu'on s'en approche fidèlement (proportions, expressions, poses).
- Planches produites : `art/personnages/planches/` (0, A à H4, comparaison, salle d'essai, Steam Deck).
- Sprites : `art/personnages/sprites/` (cellules 96 × 96, pieds en 48, 93, `feuilles.json`).
- Tout se régénère : `cd art/personnages/outils && python3 planches.py` (Python, Pillow, NumPy). Ne jamais retoucher un PNG à la main.

## Décisions validées par Raph (ne pas y revenir sans lui)
- Image de jeu 960 × 540 ; héros 64 px (pétales compris) ; tuiles 16 px ; palette fermée de 20 couleurs.
- **Le héros** : tête-bulbe 22 × 22, couronne de pétales décolorés (crâne mat moucheté de doré, fondu autour des racines qui débordent sur le crâne : planche C4), yeux 6 × 8 assez bas, **rousseurs très discrètes**, col roulé (capuche jamais portée), cape brune croisée, tunique claire, médaillon doré.
- **Le peuple** : tête nue et pâle, comme les Silencieux et les variations d'âge (les capuches ont été abandonnées) ; **la silhouette de la tête distingue chacun** (ronde, goutte, flamme, pousses, mèche balayée, éclats, oignon, pointe tombante) ; un seul patron de manteau à col roulé ouvert devant. Huit individus types : 2 enfants, 2 adolescents, 2 adultes, 2 anciens.
- **Expressions** : jamais de bouche ni de sourcil, l'œil change de forme. Héros : 9 expressions reprises fidèlement du panneau de la référence (variante A, planche C2). Peuple : 12 expressions (planche C).
- **Pose de base** : tête tournée de **18°** (validée, ne plus y toucher), corps à 28°, jambes à 36°. Orientations : 18°, 45°, 90°, 135°, 172° (vers la droite ; retourner l'image pour la gauche). Gabarit : `outils/orientation.py`.
- **Jambes** : héros, adolescents, adultes et anciens : cuisse et genou 4 px, 3 px sous le genou, bout resserré à 2 px (petit pied) ; enfants : 3 px / 2 px et jambe visible plus courte (trapue). Légèrement triangulaires, sans genou saillant.
- Adulte « oignon » : col ouvert en V, plus clair que la tête.

## Fait le 3 décembre 2026 : expressions du héros
- Les yeux du panneau « Expressions (yeux) » de la référence repris fidèlement sur le héros : **variante A retenue par Raph** (planche C2 ; B et C gardées pour mémoire). Neuf expressions : neutre, content, apaisé, inquiet, triste, curieux, surpris (« ! »), déterminé, émerveillé. Appliquées aux sprites (`heros_expressions`) et à la planche C. Détail dans `docs/personnages.md`.

## Fait le 3 décembre 2026 : animations de déplacement
- Repos, marche (8 images), course (8), saut en quatre temps (élan, décollage, montée, sommet, descente) en deux variantes (sur place, en mouvement), chute, réception, réception en courant, arrêt, demi-tour. Planche I ; aperçu jouable `apercu-jeu/` (Godot et web). Détail et points à juger en jouant : `docs/animations-heros.md`.

## Fait le 3 décembre 2026 : repos à 45°, regard, pétales, jambe du saut
- À l'arrêt, le héros prend la pose **trois-quarts (45°)**. (L'image pivot du début a été supprimée quand toutes les animations sont passées à 45°.)
- Au bout de **2,5 s** de repos (5 s au début), il lève la tête (émerveillé), regarde le sol (yeux fermés un instant, apaisé), puis vers nous (curieux). Cela recommence toutes les 4,5 s ; toute commande l'interrompt. Le regard au loin (65°, un seul œil) a été retiré.
- Pétales fondus dans le crâne : variante A, remplacée le jour même par l'option 6 de la planche C4 (voir plus bas).
- Au saut, la tunique tombe sur la cuisse levée et en prend la forme (70 %) ; la jambe n'en sort qu'au genou, la cape reste entière (`TUNIQUE_CUISSE`).
- Jambes en mouvement plus larges d'un pixel (5/4 px, pied à 2 px).
- Détail dans `docs/animations-heros.md`.

## Fait le 3 décembre 2026 (deuxième retour) : tête, marche, orientation
- Tête : crâne mat et moucheté, relié aux pétales par la couleur (option 6, planche C4 ; réglage `STYLE_TETE`).
- Marche : le buste penche (3 à 4 px, vêtement incliné, tête en avance d'un pixel), entre le repos et la course.
- **Toutes les animations à 45°**, comme le repos (`VUE_45`) : même silhouette, sans ventre ; cape ouverte en V sur la tunique, pan lointain qui dépasse de 2 px. L'essai à mi-chemin (col à 64°) faisait un ventre.
- Repos en jeu : cuisses à 3 px, les jambes ne se touchent plus.

## Fait le 3 décembre 2026 (quatrième retour) : lecture, front, arrêt de marche
- Marche lue ×0,7 et course ×0,8 : cycles de 6 images au lieu de 8, même vitesse, pas de glissade.
- Front : zone claire plus petite au pied des racines (option 6c ; reflets crème inchangés).
- Arrêt après la marche : l'arrêt de course aux deux tiers (`arret_marche`).
- Plus rapide : marche 125 px/s (99 avant), course 215 px/s (180 avant), pas allongé ; toujours bien moins vite que le Knight.

## En suspens (Raph a demandé de ne pas s'en occuper pour l'instant)
- Poses d'action : accroupi, assis, attaque, parade, vol plané, éblouir (planches A et E). Elles utilisent encore l'ancien dessin du héros (`heros.py`, `poses.py`) : **à refaire sur le gabarit `orientation.py`** quand on les reprendra, en s'appuyant sur la rangée « Poses et animations » de la référence (tête portée en avant, cape qui flotte derrière comme un drapeau, jambes fléchies ; accroupi en dôme ; allongé).
- Steam Deck (1280 × 800) : bandes ou zoom de caméra, à trancher dans Godot.
- Valeurs des décors : les manteaux pierre se perdent sur un mur gris moyen.

## Comment travailler avec Raph sur ce sujet (retours de cette conversation)
- Toujours **comparer à la référence en gros plan** avant de proposer ; il préfère une reconstruction fidèle à une interprétation libre.
- Proposer **plusieurs variantes côte à côte** sur une planche (avec gros plan ×8 sur fond clair et taille réelle), puis appliquer partout celle qu'il choisit.
- Il veut des réglages fins (quelques degrés, un pixel) : garder les paramètres centralisés (`ANGLE_FACE`, `ANGLE_CORPS`, `ANGLE_JAMBES`, `STYLE_JAMBES`, palette).
- Un « demi-pixel » ne se fait pas proprement sur la grille : le dire tout de suite, montrer l'alternative.
- Faire attention au vocabulaire des vues : « face » = la pose de base (18°), « trois-quarts » = 45°.

## Pistes pour la suite
1. Refaire les poses du héros sur le gabarit d'orientation, d'après la référence.
2. Jouer l'aperçu et régler les sensations (vitesses, saut) puis les animations qui en dépendent.
3. Poses d'action sur le gabarit de mouvement (`mouvement.py`) : attaque, parade, ombrelle, vol plané.
