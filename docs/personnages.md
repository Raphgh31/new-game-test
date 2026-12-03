# Personnages : bible graphique

*Version 2, 2 décembre 2026 (retours de Raph : rousseurs discrètes, yeux remontés, expressions d'après la référence, peuple simplifié). Planches dans `art/personnages/planches/`, sprites dans `art/personnages/sprites/`, générateur dans `art/personnages/outils/`.*

## Cadre technique
- Image de jeu **960 × 540**, agrandie en nombre entier, au plus proche (×2 en 1080p, ×4 en 4K).
- **Héros : 64 px** de haut, pétales compris. Le peuple : de 50 px (enfant) à 73 px (adulte). Tuiles de 16 px (le héros = 4 tuiles).
- Vrai pixel art : chaque pixel est posé sur la grille par le générateur ; ni flou, ni anticrénelage, ni dégradé.
- **Palette fermée de 20 couleurs** pour tout le casting (le générateur refuse toute autre couleur). Voir la planche 0 et `outils/moteur.py`.
- Lumière unique en haut à gauche, trois tons par matière (ombre, base, lumière), contour extérieur d'un pixel `#262027`.

## L'espèce (commun au héros et au peuple)
- **Tête-bulbe** volumineuse, presque ronde, un peu plus pleine en haut et vers l'arrière. C'est l'identité de l'espèce.
- **Deux yeux noirs** ovales, sans pupille, **posés bas** sur le crâne. Ni bouche, ni nez, ni sourcil.
- Corps compact sans cou visible (un pixel d'ombre), membres fins de 2 px.
- Peau mate : ivoire chaud pour le héros (soleil), ivoire froid pour le peuple.
- Pas de museau, d'oreilles, d'antennes, de cornes, de fourrure.

## Le héros
Proportions relevées sur l'image de référence (vue de face mesurée à 169 px, ramenée à 64) :

| Partie | Hauteur | Remarque |
|---|---|---|
| Pétales au-dessus du crâne | 6 px | ils rayonnent aussi de 6 à 8 px sur les côtés |
| Tête | 22 × 22 px | ≈ 34 % de la hauteur ; avec les pétales ≈ 40 px de large |
| Yeux | 6 × 8 px | écart de 5 px, dans le bas du crâne (remontés d'un cran à la demande de Raph) |
| Col + cape | ≈ 26 px | col épais = la capuche rabattue, jamais portée |
| Jambes visibles | ≈ 8 px | cuisse et genou 4 px, 3 px dessous, bout resserré à 2 px (petit pied) |

- **Pétales décolorés par le soleil** : 8 en éventail, partant de derrière le crâne. **Ils font partie du crâne** (option 6 retenue le 3 décembre, planche C4), comme sur la référence :
  - un crâne **mat**, beige plutôt que blanc, avec seulement un petit reflet de 2 à 4 px pour le volume ;
  - un **fondu** de 3 px autour des racines : rousseur au contact, puis une trame qui s'éclaircit (elle est attachée à la tête : elle ne glisse pas en mouvement) ;
  - **dix taches dorées** posées sur la sphère, surtout vers l'arrière et le haut ; elles tournent avec la tête ;
  - les racines **débordent d'un pixel** sur le bord du crâne : les pétales poussent dessus au lieu d'être posés derrière ;
  - des pétales « doux » : racine dorée qui prolonge le fondu, corps fauve, pointe décolorée.

  Essais précédents :
  - l'ancienne couronne (racine dorée et liseré doré) paraissait collée ;
  - la variante A (racine couleur de peau ; deuxième rangée de la planche C4) laissait les pétales ressortir ;
  - un mouchetage pixel par pixel faisait du bruit et aurait scintillé en mouvement.

  Front plus petit (3 décembre, quatrième retour) : la zone claire du front commençait trop tôt au pied des
  racines. Option **6c** : un anneau plein d'ombre (`plein`) s'ajoute entre la rousseur et la trame, et l'ombre du
  crâne monte un peu (peau `reflet_b`). Les petits reflets crème ne bougent pas (vérifié au pixel près).
  Essais : 6a (anneau seul), 6b (ombre seule), 6c (les deux, retenu), 6d et 6e (plus marqués).
  Le réglage tient dans `STYLE_TETE` (`orientation.py`) ; toutes les options de la planche C4 y restent.
- **Rousseurs discrètes** : cinq ou six points à peine plus foncés que l'ombre de la peau, sur le haut du crâne et les joues (trop visibles dans la première version).
- **Cape courte brune**, croisée, ouverte sur une **tunique claire** ; **médaillon doré** pendu au col (l'unique détail précieux).
- On n'a **pas repris la fine « queue »** visible derrière le grand dessin de la référence : le brief exclut les traits animaux évidents.

## Le peuple
D'après les « Silencieux » et les « Variations d'âge et de silhouette » de la référence (les capuches de la première version ont été abandonnées : trop chargées).
- **Tête nue et pâle**, deux yeux noirs. **La silhouette de la tête distingue chaque individu** : ronde, goutte d'eau, flamme (pointe qui file sur le côté), pointe tombante, pousses, mèche balayée, éclats, oignon (évasé à la base). On reconnaît chacun en ombre chinoise.
- **Un seul patron de manteau** : col roulé, deux pans ouverts devant sur un dessous sombre, pointes à l'ourlet. Il varie seulement en longueur (pèlerine, aux genoux, long, qui traîne) et en couleur (taupe, beige, pierre, gris).
- Âges (planche B), chacun avec sa silhouette :
  - **enfants** (51 px) : tête énorme, corps minuscule, pèlerine courte, grands yeux ;
  - **adolescents** (60–61 px) : corps plus long, manteau aux genoux ;
  - **adultes** (68–71 px) : silhouette verticale, manteau long à pointes ;
  - **anciens** (65–70 px) : voûtés, tête étirée ou qui retombe, manteau qui traîne, bâton ou hampe, yeux plus petits.
- Grammaire (planche D) : silhouettes de tête, taille / écart / hauteur des yeux, longueurs de manteau, proportions, asymétries (tête penchée, un œil plus haut, pointe à gauche ou à droite).

## Expressions (planches C et C2)
Sans bouche ni sourcil : tout passe par la **forme des yeux**, leur taille, leur hauteur et la tête qui penche.

### Le héros : d'après le panneau « Expressions (yeux) » de la référence (retenu le 3 décembre 2026)
Neuf expressions, chacune reprise **fidèlement** d'une tête de la référence (variante A de la planche C2 ; B « accentuée » et C « avec reflet » gardées pour mémoire). Chaque œil est dessiné tel qu'il paraît dans la pose de base à 18° : l'œil lointain est plus étroit et les deux yeux n'ont pas toujours la même forme. Grilles dans `outils/yeux.py` (`HEROS_A`, `VARIANTE_HEROS = "A"`).

| Expression | Réf. | Yeux |
|---|---|---|
| neutre | 2 | ovales, l'œil lointain plus étroit |
| content | 3 | arcs ^ ^, la jambe gauche de chaque arc plus longue |
| apaisé | 4 | yeux fermés en bol ‿, la pointe intérieure plus haute ; bas sur le visage |
| inquiet | 5 | œufs à petite pointe en haut, un peu plus bas |
| triste | 6 | gouttes plus longues qui descendent ; la tête penche |
| curieux | 7 | ronds ; l'œil lointain plus petit et plus haut |
| surpris | 8 | l'œil proche plissé en dôme ◠, l'autre ouvert ; un « ! » à côté (effet à part en jeu, absent des sprites) |
| déterminé | 9 | gouttes à pointe vers l'extérieur : le bord haut plonge vers le milieu du visage (\ /) ; la tête penche en avant |
| émerveillé | 10 | un œil étroit, l'autre très grand et rond (à droite, comme sur la référence) ; les deux remontent |

Les têtes 1 et 11 de la référence sont des variantes du neutre. À d'autres angles que la pose de base, chaque œil est raccourci (ou élargi à 0°) à partir de son dessin à 18°.

### Le peuple
Douze expressions dessinées d'après la référence (panneau de droite de la planche C) : neutre, curieux, intrigué, triste, inquiet, effrayé, étonné, fatigué, déterminé, concentré, content, endormi. Deux jeux de grilles : 6 px de large (enfants, adolescents, adultes) et 5 px (anciens). Voir `outils/yeux.py` (`EXPR`).

## Orientations de la pose de base (planche G)
- **La « face » n'est jamais tout à fait de face** : comme sur la référence, la pose de base est tournée de **18°** vers la droite (décidé avec Raph : 5° ne se voyait pas assez ; la fourchette voulue est 15 à 20°, réglable par `ANGLE_FACE` dans `outils/orientation.py`). C'est la pose de référence de chaque personnage. **Dans cette pose, le corps tourne un peu plus que la tête (manteau et col à 28°) et les jambes plus encore (36°)** (`ANGLE_CORPS`, `ANGLE_JAMBES`). La tête à 18° est validée : ne plus y toucher.
- Cinq orientations, toujours tournées vers la droite (pour la gauche, on retourne l'image) : face 18°, trois-quarts 45°, profil 90°, trois-quarts dos 135°, dos 172°.
- Chaque personnage est décrit une seule fois « en volume » (`outils/orientation.py`) puis pivote d'un bloc, ce qui garde tout cohérent :
  - les **yeux** sont posés à ±30° du milieu du visage ; l'œil lointain se raccourcit puis disparaît ; de profil, un seul œil près du bord avant ;
  - les **pétales** du héros forment une couronne inclinée vers l'arrière : soleil de face, éventail qui fuit derrière la tête de profil, couronne de dos ; ils passent toujours derrière le crâne ;
  - les **pointes** du peuple tournent avec la tête (la flamme et la mèche filent vers l'arrière de profil) ; l'évasement de la tête en oignon, en anneau, ne tourne pas ;
  - le **manteau** est un cône qui traîne un peu derrière ; son ouverture suit le devant ; le **col** garde son rabat en V ; de dos, on voit la capuche rabattue du héros ;
  - les **jambes** se décalent (l'une devant l'autre de profil) ;
  - la **canne** de l'ancien reste dans sa main droite : devant lui de profil, derrière lui de dos.
- Adulte « oignon » : tête reposée sur un col plus clair, **ouvert en V** sur le dessous sombre, pour qu'on ne confonde plus le col et l'évasement de la tête.

## Jambes (planches H à H4)
- **Retenue (2 décembre 2026)**, pour toutes les orientations et toutes les poses, jambes légèrement triangulaires, sans genou saillant :
  - **héros, adolescents, adultes, anciens** : cuisse et genou **4 px**, **3 px** sous le genou, dernière ligne resserrée à **2 px** (un petit pied lisible, comme la première option C) — style `triangle4` ;
  - **enfants** : la même forme un pixel plus fine (**3 px / 2 px**) et une jambe visible plus courte (pèlerine plus basse, genou plus bas) : elle paraît trapue — style `triangle`.
  - Réglages dans `outils/orientation.py` (`STYLES_JAMBES`, `STYLE_JAMBES`, `style_jambes` par personnage) ; même dessin dans les poses (`heros.jambe`) et les études (`peuple.py`).
- Essais écartés (planches H à H4 gardées pour mémoire) : capsule, fuseau, mollet galbé, genou souple, bandées, en A, guêtres ; cuisse affinée d'un « demi-pixel » (impossible proprement sur la grille).

## L'arme : le Sépale mécanique (planches J et K, 3 décembre)
Fleur mécanique repliable, dans la palette de 20 (sans ajout) : voir `docs/sepale-mecanique.md`. Elle remplace,
comme arme, l'ombrelle ébauchée ci-dessous ; son lien avec l'ombrelle du père dans l'histoire reste à décider.

## L'ombrelle du père (planche E)
- Un **vrai parapluie** compact : toile ivoire, baleines et crosse en bois brun, embout gris chaud ; fermée 33 px, ouverte 38 px de large.
- **Doublure claire et réfléchissante** (gris très clair, éclats crème) : elle renvoie la lumière.
- Usages : fermée, portée sur l'épaule, ouverte, parade (toile en bouclier), attaque d'estoc (la pointe), éblouir (doublure tournée vers l'ennemi), vol plané.

## Sprites (planche F)
- Cellules **96 × 96**, origine aux pieds **(48, 93)**, fond transparent, une rangée par feuille.
- Feuilles : `heros_orientations` (5 angles), une feuille `<habitant>_orientations` par habitant, `heros_marche` (4 images, 8 im/s), `heros_course` (4 images, 12 im/s), `heros_attitudes`, `heros_ombrelle`, `heros_expressions` (9, d'après la référence), `peuple`. Les poses d'attaque et de vol plané sont des ébauches, mises de côté pour l'instant. Détail dans `sprites/feuilles.json` ; chaque image existe aussi seule dans `sprites/individuels/`.
- Les cycles de marche et de course sont des **propositions** : ils se règlent en salle grise, avec les sensations de jeu.
- **Animations de déplacement (planche I)** : `heros_deplacements.png` et `.json` (repos, marche, course, saut, chute, réception, arrêt, demi-tour), dessinées par `mouvement.py` d'après `anim_heros.py`. Détail dans `docs/animations-heros.md`.

## Points à surveiller
- **Valeurs des décors** : les têtes pâles ressortent partout, mais les manteaux pierre se fondent dans un mur gris moyen. Les décors souterrains devront garder des valeurs distinctes.
- **Steam Deck (1280 × 800)** : 960 × 540 n'y tombe pas juste (voir `essai-steam-deck.png`). À trancher dans Godot : ×1 avec bandes, ou léger zoom de caméra.
- Nombre de pétales et de rousseurs : à valider en jeu, en mouvement.
