# Personnages : bible graphique

*Version 2, 2 décembre 2026 (retours de Raph : rousseurs discrètes, yeux remontés, expressions d'après la référence, peuple simplifié). Planches dans `art/personnages/planches/`, sprites dans `art/personnages/sprites/`, générateur dans `art/personnages/outils/`.*

## Cadre technique
- Image de jeu **960 × 540**, agrandie en nombre entier, au plus proche (×2 en 1080p, ×4 en 4K).
- **Héros : 55 px** de haut, cornes comprises (64 px pétales compris jusqu'au 6 décembre 2026 : voir « Corps tassé »). Le peuple : de 50 px (enfant) à 73 px (adulte). Tuiles de 16 px (le héros = 4 tuiles).
- Vrai pixel art : chaque pixel est posé sur la grille par le générateur ; ni flou, ni anticrénelage, ni dégradé.
- **Palette fermée de 20 couleurs** pour tout le casting (le générateur refuse toute autre couleur). Voir la planche 0 et `outils/moteur.py`.
- Lumière unique en haut à gauche, trois tons par matière (ombre, base, lumière), contour extérieur d'un pixel `#262027`.

## L'espèce (commun au héros et au peuple)
- **Tête-bulbe** volumineuse, presque ronde, un peu plus pleine en haut et vers l'arrière. C'est l'identité de l'espèce.
- **Deux yeux noirs** ovales, sans pupille, **posés bas** sur le crâne. Ni bouche, ni nez, ni sourcil.
- Corps compact sans cou visible (un pixel d'ombre), membres fins de 2 px.
- Peau mate : ivoire chaud pour le héros (soleil), ivoire froid pour le peuple.
- **Depuis le 6 décembre, le héros porte sa capuche** : elle remplace toute la tête (calque du concept de gauche de la planche des capuches ; pointe qui repart en arrière, ouverture sombre, deux petits yeux blanc cassé de 2 × 3 px, ni nez ni bouche ; col fin de 12 px à la place du col roulé, cou de 2 rangées au plus). Détail : `outils/capuche.py` et `docs/reprise-personnages.md`. Ce qui suit sur la tête-bulbe, les pétales et la tête fendue reste valable pour ces styles, gardés à une ligne.
- Pas de museau, d'oreilles, d'antennes, de cornes, de fourrure. (Exception à l'essai : les petites cornes de la tête fendue du héros, voir plus bas.)

## Le héros
Proportions relevées sur l'image de référence (vue de face mesurée à 169 px, ramenée à 64) :

| Partie | Hauteur | Remarque |
|---|---|---|
| Pétales au-dessus du crâne | 6 px | ils rayonnent aussi de 6 à 8 px sur les côtés |
| Tête | 22 × 22 px | ≈ 34 % de la hauteur ; avec les pétales ≈ 40 px de large |
| Yeux | 6 × 8 px | écart de 5 px, dans le bas du crâne (remontés d'un cran à la demande de Raph) |
| Col + cape | ≈ 26 px | col épais = la capuche rabattue (sans objet depuis la capuche portée du 6 décembre : plus de col) |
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
- **À l'essai depuis le 4 décembre : la tête fendue par une pousse** (4e concept de la planche de design de Raph,
  `art/personnages/reference/planche-concepts-tetes.webp` ; planche L). Elle remplace les pétales dans le jeu
  pour qu'on puisse juger cette version ; la tête à pétales reste à une ligne (`STYLE_TETE = "6c"`).
  - **Construction** (`outils/tete_fendue.py`) : le crâne est décrit en volume et « lancé de rayons » pixel par
    pixel : un œuf de 22 px de large (épaules pleines, `carre_haut`), deux lobes qui s'effilent en **petites cornes**
    de part et d'autre d'une **fente** en coin qui traverse le haut du crâne d'avant en arrière, une **tige** qui
    sort du fond de la fente et **deux feuilles** (la gauche plus grande). Ombrage d'après la vraie normale ;
    parois de la fente dorées ou dans l'ombre, brun au fond. Les yeux, les expressions et les rousseurs ne changent
    pas (mêmes grilles, même place).
  - **Une triche de dessinateur** : sur le concept, de côté, la fente n'était qu'une petite ligne. Raph veut deux
    pics nets sous tous les angles : la fente suit en partie le regard (`suivi = 0,85`), si bien qu'on la voit
    presque de face à 18° et encore ouverte en profil et de dos. En jeu la tête ne tourne que de 25 à 45° : cela
    ne se voit pas. La variante E (sans triche) montre le problème du concept.
  - **Exagération de côté** : les pics grandissent et s'effilent un peu quand la tête tourne (`profil_h`, `profil_pointe`,
    `profil_inc`), comme demandé (« exagérer sur les poses de profil »).
  - **Premier retour de Raph** : fente trop ouverte en haut (un triangle qui écartait les pics) → fente plus étroite
    (`ouvre` 0,34 → 0,22), pics plus proches et **penchés vers la fente** (`pic_inc` +8° → −10°), 1 px plus hauts ;
    profondeur de la fente inchangée.
  - **Deuxième retour** (« un mix entre corne et fente », avec Hornet de Silksong comme autre référence, en bien plus
    court) : la fente faisait « crâne rond coupé au milieu » → le crâne garde des épaules rondes, les pics deviennent
    de **petites cornes qui partent du dessus de la tête** (pointe 0,8, flancs légèrement creusés `galbe = 0,7`),
    fente étroite dès sa base (`ouvre` 0,14). Variante **A** retenue ; gardées : `A_cone` (flancs droits),
    `A_corne` (plus fines, font « oreilles de chat »), `A1` (après le 1er retour), `D` (fente bouchée),
    `E` (sans triche), `compacte`, `avant` (1re proposition).
  - **Feuilles** : elles naissent 2 à 3 px au-dessus des cornes (posées dessus, la tête faisait « sac noué ») ;
    un liseré brun sépare les deux feuilles ; elles se couchent avec le vent de la course comme les pétales.
    La **tige** n'a pas de contour hors du crâne (sinon elle faisait 3 px de noir) et y est brun clair pour rester
    lisible sur fond sombre (`Toile.sans_contour`, dans `moteur.py`).
  - **Hauteur : le héros passe à 72 px feuilles comprises** (61 px jusqu'à la pointe des cornes) au lieu de 64.
    La variante `compacte` descend à 69 px, mais les feuilles se posent sur les cornes.
  - **Tranché par Raph (4 décembre), appliqué le 6** : la tête **h1** de son balayage (pics plus proches et plus fins,
    raccord doux), **sans la plante** (`pousse=False`, `VARIANTE = "h1"`), et un corps plus compact (voir « Corps
    tassé ») : « un peu trop grand et fin, ce qui le rend un peu moins mignon et agréable à jouer ».
  - **Fond de la fente sans la tige** : la paroi dorée et le fond brun, faits pour accompagner la tige, descendaient
    en traînée de 2 à 3 px sur le front à 45° et 90° (on aurait dit une fissure). La paroi prend maintenant les tons
    de la peau (`paroi="peau"`) : un pli d'ombre, même profondeur et mêmes cornes. Gardées : `h1_or` (paroi
    d'origine), `h1_f7` (fente moins profonde, `fond` −7 : propre aussi, mais cornes moins séparées), `h1_pousse`.

### Corps tassé (6 décembre 2026)
Demande de Raph : « baisse un peu le personnage, notamment au niveau de ses jambes […] et de son corps et de sa
tunique […] car là il est un peu trop grand et fin ». Retenu : **un entre-deux entre les niveaux « moyen » et
« fort »** de la planche de variantes.
- Réglage unique : `art/personnages/outils/corps.py`, lu par tout le dessin du héros (animations, poses de repos et
  de regard, planches, Sépale). `KL = 0,75` (jambes : hanches à 12 px du sol au lieu de 16, cuisse et mollet, lever
  des pieds, genoux imposés), `KY = 0,78` (buste : col à 13 px au-dessus des hanches au lieu de 17, cape de 19 px au
  lieu de 24, tunique, plis, médaillon), `KX = 1` (largeur inchangée), `KF = 0,875` et `KF_COURSE = 1`
  (foulées de marche et de course, voir `docs/animations-heros.md`). Tout à 1 redonne les images d'avant au pixel près.
- La tête, les yeux, les bras et l'arme ne changent pas : la tête paraît plus grande, la silhouette plus ronde et
  trapue, sans ventre ; la cape reste entière.
- **Hauteur : 55 px** contour compris (54 du sommet des cornes à la semelle) au lieu de 63 avec la tête h1 ; jambe
  visible au repos : 5 px au lieu de 7. Le col descend de 8 px.
- Niveaux essayés (pose de repos, contour compris) : léger 0,9 / 0,9 (59 px, se voit à peine), moyen 0,8 / 0,85
  (57 px), fort 0,7 / 0,75 (54 px : jambes de 4 px, médaillon serré sous le col, main de garde à hauteur des
  yeux) ; 0,75 / 0,8 ne donnait que 56 px (arrondi au pixel), d'où le buste à 0,78.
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
