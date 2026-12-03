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
- **Le héros** : tête-bulbe 22 × 22, couronne de pétales décolorés (dorés à la racine, crème à la pointe), yeux 6 × 8 assez bas, **rousseurs très discrètes**, col roulé (capuche jamais portée), cape brune croisée, tunique claire, médaillon doré.
- **Le peuple** : tête nue et pâle, comme les Silencieux et les variations d'âge (les capuches ont été abandonnées) ; **la silhouette de la tête distingue chacun** (ronde, goutte, flamme, pousses, mèche balayée, éclats, oignon, pointe tombante) ; un seul patron de manteau à col roulé ouvert devant. Huit individus types : 2 enfants, 2 adolescents, 2 adultes, 2 anciens.
- **Expressions** (12) : dessinées à la main d'après la référence ; l'œil change de forme (ovale, goutte, demi-lune, arc) ; jamais de bouche ni de sourcil.
- **Pose de base** : tête tournée de **18°** (validée, ne plus y toucher), corps à 28°, jambes à 36°. Orientations : 18°, 45°, 90°, 135°, 172° (vers la droite ; retourner l'image pour la gauche). Gabarit : `outils/orientation.py`.
- **Jambes** : héros, adolescents, adultes et anciens : cuisse et genou 4 px, 3 px sous le genou, bout resserré à 2 px (petit pied) ; enfants : 3 px / 2 px et jambe visible plus courte (trapue). Légèrement triangulaires, sans genou saillant.
- Adulte « oignon » : col ouvert en V, plus clair que la tête.

## En cours : expressions du héros (3 décembre 2026)
- Raph veut les yeux du panneau « Expressions (yeux) » de la référence repris **fidèlement** sur le héros, avant les poses.
- Planche `planches/planche-C2-expressions-heros.png` : neuf expressions (neutre, content, apaisé, inquiet, triste, curieux, surpris avec « ! », déterminé, émerveillé), chacune sous la tête de la référence dont elle vient (réf. 2 à 10) ; trois variantes : **A fidèle**, **B accentuée** (lisible à ×1, la tête penche), **C = A + un pixel de reflet**.
- Grilles dans `outils/yeux.py` (`HEROS_A`, `HEROS_B`) : chaque œil est dessiné tel qu'il paraît à 18° (œil lointain déjà plus étroit, pas de miroir automatique). **En attente du choix de Raph** : ensuite, régler `VARIANTE_HEROS` (aujourd'hui `None` = anciennes expressions) et remplacer la liste des expressions du héros dans les sprites et la planche C.

## En suspens (Raph a demandé de ne pas s'en occuper pour l'instant)
- Poses d'action : marche, course, accroupi, assis, attaque, parade, vol plané, éblouir (planches A et E). Elles utilisent encore l'ancien dessin du héros (`heros.py`, `poses.py`) : **à refaire sur le gabarit `orientation.py`** quand on les reprendra, en s'appuyant sur la rangée « Poses et animations » de la référence (tête portée en avant, cape qui flotte derrière comme un drapeau, jambes fléchies ; accroupi en dôme ; allongé).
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
2. Animations de base : marche et course (4 à 6 images), attente (respiration, pétales qui bougent).
3. Intégration d'essai dans Godot : une salle grise 960 × 540 avec le héros en pose de base et quelques habitants.
