# Personnage

## Nouvelle piste (1er décembre, en cours) : l'enfant de la surface
Après le récit de l'histoire (`histoire.md`), le héros devient **un enfant du
peuple d'en bas, élevé à la surface**. Planches dans `art/personnage/peuple/`,
dessin dans `tools/personnage/peuple.py` (`planches_peuple.py` pour les planches).
- **Le peuple** (pas humain) : grosse tête ronde, grands yeux sombres qui
  renvoient la lumière, longues oreilles tendues vers l'arrière, ni nez ni
  bouche ; de petites **taches lumineuses** sur les joues et les oreilles pour
  se voir dans le noir. Peau gris-bleu, tissus bleu nuit, capuches fendues pour
  les oreilles et voiles. Adultes ≈ 50 px, enfants ≈ 35 px.
- **Le héros** (37 px) : même corps, mais le soleil a **hâlé sa peau**,
  **décoloré ses cheveux** et **éteint ses taches en taches de rousseur**.
  Visage découvert. Manteau d'adulte trouvé dans une ville abandonnée, écharpe
  d'herbes tressée par ses amis créatures, **l'ombrelle de son père** dans le dos.
- **Règle de couleur** : la surface est chaude, le monde d'en bas est froid.
- Variantes à départager (`heros-variantes.png`) : couleur du manteau et de
  l'écharpe, regard (amande, las, ronds), forme d'oreille, plume ou collier.
- **Retour de Raph** : le peuple plaît, mais « un peu trop hobbit ». D'où :
  - **un chapeau de feutre noir trop grand, penché**, qui cache le crâne et une
    bonne partie de la tête ; son bord jette une ombre sur le haut du visage,
    seuls les yeux y brillent (`chapeaux.png` : feutre, feutre très bas, melon,
    haut-de-forme cabossé) ;
  - **des crânes moins dégarnis** (`cranes.png`) : cheveux longs dans la
    nuque, crinière, frange épaisse, duvet ras, pour le héros et pour le peuple.
  **Décision** : feutre penché retenu tel quel (`reference-heros-chapeau.png`), toujours porté ; coiffures abandonnées (cheveux courts cachés sous le chapeau) ; les gens d'en bas toujours voilés ou capuchés. Habits encore à revoir : voir `passation-personnage.md`.

### Les habits (1er décembre, propositions)
Raph : l'ancienne forme (manteau-bloc) est « trop peu travaillée » ; on repart
de zéro. Dessin dans `tools/personnage/habits.py` (le corps seul : la tête, le
chapeau et l'ombrelle validés ne bougent pas), planches par
`tools/personnage/planches_habits.py` :
- `habits-coupes.png` : l'actuel et neuf coupes, chacune avec son idée :
  1 manteau taillé au couteau (pans dans le dos), 2 gros tricot (manches qui
  pendent), 3 couverture rayée drapée, 4 pèlerine de cocher (la coupe des
  siens, en drap chaud), 5 ciré à capuche rabattue (les siens se cachent
  dessous, lui la laisse tomber), 6 gilet et culotte bouffante, 7 manteau de
  jonc tressé par ses amis, 8 salopette rapiécée, 9 tunique et ceinture dont
  les bouts flottent ;
- `habits-en-situation.png` : toutes à l'échelle du jeu, à la surface, sous
  terre, et en ombre chinoise ;
- `habits-bas-details.png` : jambes et chaussures (bandes, genoux nus,
  chaussettes tombantes, bottes trop grandes, pieds nus, sabots, mocassins) et
  détail au cou (écharpe d'herbes, **lange du berceau bleu nuit au sceau du
  père** : seule touche froide, qui le relie aux siens, collier, besace, grelot).
Proportions tenues : corps jusqu'à y = 41, jambes courtes (5 px), 40 px en tout.
**Choix à faire par Raph** (coupe, bas, détail), puis on affine la coupe
retenue (couleurs, plis) avant les animations.

### Le grand manteau noir (2 décembre, demande de Raph)
Piste demandée par Raph : un grand manteau noir des années 1980, beaucoup trop
grand, « à la manière du chapeau ». Dessin dans `tools/personnage/manteau.py`,
planche `manteau-noir.png` (repos, surface et sous terre, silhouette, loupe,
une esquisse de course, sept variantes).
- **Coupe** (d'après les références : manteau long noir, trench sur cintre) :
  col relevé qui ressort entre l'oreille et la mâchoire, revers crantés en V,
  double rangée de boutons, épaulettes, coupe droite en boîte.
- **Trop grand** : les coutures d'épaule tombent loin de ses épaules, d'où des
  épaules carrées qui débordent des deux côtés ; manches vides plus longues que
  ses bras, tassées en plis au poignet, doublure bordeaux passé au bout ; on ne
  voit jamais ses mains.
- **De travers** : boutonné dans la mauvaise boutonnière (une rangée de boutons
  plus haute que l'autre) ; l'épaule avant tombe, l'ourlet penche, sous le
  genou derrière, au genou devant.
- **Course** : bras en arrière, les manches vides traînent à l'horizontale
  derrière lui, le pan s'ouvre (esquisse d'une image).
- **Couleur** : noir chaud (brun-noir), qui se détache du noir froid du feutre.
- **Retour de Raph (2 décembre)** : s'inspirer surtout de la première
  référence ; **manteau ouvert**, et **penché aux épaules** pour qu'on comprenne
  qu'il flotte dedans. Version proposée (`PENCHE` dans `manteau.py`) : le
  manteau glisse de l'épaule avant (épaule arrière haute à y = 27, avant
  tombée à y = 31), l'ourlet penche du même côté ; ouvert du col à l'ourlet, on
  voit sa petite tunique ocre et le vide sombre de l'intérieur, où ses jambes
  apparaissent. Variantes : penché léger, penché fort (même dessin, cisaillé),
  lange du berceau, ceinture défaite, bottes ; l'ancienne version boutonnée de
  travers reste pour comparer.
- **Troisième version, repartie de zéro (2 décembre)**, après le retour de
  Raph (« trop large, posé sans naturel, petits traits inutiles, pas assez
  noir, un bloc au lieu d'un habit qui respire ») : `manteau3()` dans
  `manteau.py`, dessiné par contours rangée par rangée.
  - mêmes quatre noirs que le chapeau, même lumière en haut à gauche ;
    volumes par grandes masses, aucun trait ;
  - étroit (≈ 18 px contre 25) : en trois quarts, la manche du bras proche
    pend devant le corps, la lointaine dépasse à peine ; il flotte dedans par
    la longueur et le vide ;
  - tenu par l'épaule arrière (col relevé derrière la mâchoire), il glisse de
    l'épaule avant ; dos qui se gonfle puis s'évase, coins avant qui pendent ;
  - ouverture en diagonale vers l'intérieur jusqu'à la taille puis vers
    l'extérieur ; dedans, sa petite tunique puis le vide noir où passent ses
    jambes ;
  - manches vides plus longues que l'ourlet ; en course (`course3()`), elles
    flottent loin derrière lui.
- **Animations provisoires** (`tools/personnage/heros_anim.py`, 2 décembre) :
  les 17 animations de l'aperçu refaites pour ce héros, assemblées à partir de
  pièces (tête validée, manteau dont le bas suit le mouvement, jambes, manches
  en tubes qui flottent, ombrelle à tout angle), mêmes noms et durées que
  l'ancienne feuille. Aperçu web et Godot mis à jour ; à affiner à la main.
- **Marche retravaillée** (2 décembre, demande de Raph : « pas naturel, pas
  bizarres ») : 10 images à 50 ms (deux pas en 0,5 s, il trottine) ; jambes à
  genou (cuisse et tibia de 5 px), petit pied vers l'avant ; le pied d'appui
  reste planté et recule de 10 px par pas, soit exactement la vitesse de marche
  (**MARCHE = 40 px/s**, au lieu de 58) ; le pied qui passe monte en arc ;
  rebond calculé par les jambes (bas quand elles s'écartent), tête en retard
  d'une image, bas du manteau qui traîne et ondule, manche vide à contretemps.
  Bandes des jambes éclaircies (lin usé, chaud) pour qu'elles se lisent sous le
  manteau noir. Physique : élan progressif (accélération 300, freinage 420,
  demi-tour 900 px/s²) ; marche et course jouées à la vitesse réelle du corps,
  pour que les pieds ne patinent jamais.
- **Retours suivants (2 décembre)** : marche un peu plus vive (45 ms par image,
  **MARCHE = 44 px/s**). **Course** retravaillée (« le manteau pendouille trop,
  trop loin et trop haut ; on doit plus voir les manches derrière les épaules
  que le dos ») : 8 images à 55 ms, appui court puis phase en l'air, jambes à
  genou ; le manteau reste sur lui (le vent plaque le dos, seul l'ourlet bat) ;
  les deux manches vides partent des épaules et pendent en biais derrière lui,
  une onde les parcourt jusqu'au bout vide (proche claire, lointaine plus
  sombre et plus basse). Pour que les pieds restent plantés avec des jambes de
  10 px : **COURSE = 90 px/s** (au lieu de 120).
- Puis (« manches beaucoup trop longues, pas assez à l'horizontale ; marche
  trop rapide, jambes trop lourdes ») : en course, manches raccourcies
  (≈ 14 px) et presque horizontales derrière les épaules ; marche à 55 ms par
  image avec des pas de 12 px (même vitesse, 44 px/s, cadence plus calme),
  jambes fines (2 px, pied de 3), pied levé moins haut, rebond d'un pixel.
  Manches ensuite rallongées d'environ 3 px (« un peu trop courtes »).
  Corps penché vers l'avant à la course : le manteau s'incline depuis les
  hanches (pente 0,4 px par rangée), tête, épaules, manches et ombrelle suivent.
  Longueur des manches mesurée depuis l'épaule (≈ 17 px pour la proche, 14 pour
  la lointaine) : on lit qu'elles sont trop grandes, sans exagération.
  Puis relevées (« un poil trop basses, ça fait écharpe ») : elles partent du
  haut de l'épaule, racine épaisse fondue dans l'épaule du manteau, tube
  horizontal. Ensuite (« ça ondule trop, ça fait écharpe ; on ne voit qu'une
  manche ») : plus d'onde, les tubes restent droits et seul le bout vide
  bouge d'un pixel ; la manche lointaine passe trois rangs sous la proche (une
  ligne de fond entre leurs contours), plus courte, avec un bord éclairé.
  Enfin (« elle ressort trop bas ; un peu trop rigide ») : la manche lointaine
  remonte juste sous la proche, qui la cache en partie par le haut ; une onde
  légère revient, plus faible près de l'épaule (entre-deux), puis adoucie
  d'un tiers.
  Restent : saut, plané.
- Variantes de la première version : ouvert col relevé, épaule qui glisse, ceinture défaite qui pend,
  avec le lange du berceau, bottes trop grandes, gris anthracite.


Travail en cours (1er décembre 2026). Sur les quatre pistes du concept
(`art/personnage/references/concepts-prototypes.webp`), Raph a demandé de se
concentrer pour l'instant sur la quatrième, **le Vagabond silencieux**. Les trois
autres sont mises de côté, pas abandonnées.

## Méthode retenue
- **Échelle de référence : les cinq petites images du concept** (repos, marche,
  course, saut, atterrissage). Les grandes illustrations et la vue de face/dos
  ne servent qu'à lire les détails (forme des cornes, écharpe, broche).
- **Décalque, puis nettoyage à la main.** Les petites images, réduites à 0,64,
  font environ 46 px : on relève les pixels, on les ramène à une palette, puis
  on redessine proprement chaque pièce, lettre par lettre, dans
  `tools/personnage/vagabond.py`.
- Première tentative abandonnée : un personnage construit à partir de formes
  géométriques. Il donnait une « créature ronde » sans charme.

## Morphologie (à l'échelle du jeu, 47 px cornes comprises)
Retours de Raph du 1er décembre (version de référence : celle d'avant l'étude
de la grande illustration).
- **Capuche en bloc, penchée vers l'avant** : il marche tête basse
  (mélancolie). Elle est **longue et cache le haut du corps**. Le rebord avance
  au-dessus de l'ouverture, avec un coin avant arrondi (raccourci de 2 px) ;
  dessous, un grand vide noir. **Aucun visage, jamais.**
- **Cornes effilées et striées** : l'une part vers l'arrière et recourbe sa
  pointe, l'autre monte de l'avant de la capuche. Os rosé. La version « en U »
  calquée sur la grande illustration a été écartée.
- **Entre les bords de la cape** : dessous bleu nuit, écharpe sombre, petite
  broche en os, main bandée qui retient le bord. Le pan avant de la cape est
  assez large pour cacher le ventre : on ne voit qu'une bande sombre.
- **Jambes courtes et rondes**, 3 px de large, emmaillotées de chiffons gris-brun :
  pas des bâtons. On n'en voit que le bas, sous la cape.
- **Pan de cape** qui tombe dans le dos et s'effiloche ; il flotte à
  l'horizontale en course. Longueur d'origine.
- **Sobriété** : plus de broderie dorée ; une pièce rapiécée discrète sur la
  capuche ; une pousse verte sur la corne arrière, seule touche de couleur vive.

## Décisions du 1er décembre (suite)
- Coloris de la cape et de la capuche : **toile usée**.
- Yeux : **deux lueurs rapprochées** dans l'ombre de la capuche ; fermées pendant le soupir.
- Arme et attribut : **le parapluie**.

## Le parapluie
**Retenu (1er décembre)** : la **toile cirée noire des enterrements**, sans
accroc, à la **forme de l'ombrelle** (plus petite, bordée de dentelle noire).
Modèle « enterrement » dans `parapluie.py` ; couleurs et rendu dans `combat.py`.

Il ne le quitte jamais : **porté en travers du dos**, sans attache visible
(comme l'arme du chevalier de Hollow Knight), au repos, en marche, en course ;
**il l'ouvre en sautant pour planer** ; il le dégaine par-dessus l'épaule pour
frapper d'estoc, fermé, ou l'ouvrir devant lui pour parer, puis le range. Rien de moderne :
poignée en bois courbée, baleines apparentes, toile rapiécée.
- `parapluie.py` : générateur de toile (dôme vu de profil, baleines, festons,
  pièces, accrocs), poses et animations ; `parapluies.png` (prototypes) et
  `parapluie-en-jeu.png` (animations).
- **Deux façons de l'ouvrir, à trancher** : *sur les cornes* (ses cornes ont
  percé la toile, le parapluie y reste accroché : silhouette unique, mains
  libres, mais il peut faire chapeau) ou *à bout de bras* (plus lisible, plus
  classique).
- **Six prototypes** : toile cirée (noir), sang-de-bœuf rapiécé (proposé :
  la seule couleur franche du personnage), papier huilé (plat, plane mieux),
  chiffons cousus, ombrelle de dentelle, baleines nues. Modèle à choisir.
- Animations ajoutées : **Planer** (8 im.) et **Attaque** (4 im.).

## Attaque et parade (`combat.py`, `attaque-parade.png`)
Le parapluie est dessiné par projection inverse : on peut l'incliner à
n'importe quel angle et l'ouvrir à moitié. Chaque image est posée à la main,
**avec sa propre durée** (le fichier `sprites.json` donne `durees_ms`, que
l'essai Godot utilise). Principes : anticipation tenue, frappe en deux images
étirées, dépassement, retour amorti ; la capuche suit le corps avec un temps de
retard, la cape encore après.

- **Attaque, l'estoc et la bouffée** (16 images) : il
  le dégaine par-dessus l'épaule, le ramène et se tasse ; un temps suspendu (100 ms) ; le coup part en deux
  images très brèves (30 et 35 ms) avec traits de vitesse ; au bout du geste,
  le parapluie **s'ouvre d'un coup sec** (bouffée d'air), dépasse, retombe, se
  referme et le range dans son dos. La bouffée est la signature du coup ; elle
  pourrait repousser les ennemis ou les projectiles.
- **Parade** (entrée 6, tenue 4 en boucle, choc 3, sortie 4) : la toile claque
  en s'ouvrant devant lui ; pendant la tenue **il fait tourner le parapluie**
  (les baleines défilent) ; au choc, étincelle, poussière, il glisse d'un pas
  en arrière puis revient en garde.
- **À régler manette en main** : l'impact arrive à l'image 6 de l'attaque
  (≈ 0,33 s après l'appui). Si c'est trop lent, on raccourcit le dégainer
  et le temps suspendu.

## Coloris
La cape et la capuche changent de couleur ; le reste ne bouge pas. Planche
`art/personnage/vagabond/coloris.png`. Le kaki du concept tirait trop vers le
vert. Coloris proposés : toile écrue (défaut provisoire), gris cendre, bleu
ardoise, rouille passée, prune fanée, brun de terre. **Choix à faire par Raph.**
Les couleurs sont dans `COLORIS` de `vagabond.py`.

### Autour de la toile écrue
`ecrus.png` : toile écrue, lin gris, sable, chanvre rosé, parchemin, toile
usée, écru froid, sur fond sombre et sur fond clair.

## Yeux (essai)
`yeux.png` et `apercu-yeux.gif`. Deux petites lueurs dans le vide de la
capuche : on devine des yeux, le visage reste caché. Variantes : deux points,
rapprochés, avec halo, fentes, un seul (profil), regard bas. Dans le noir, seules
les lueurs restent. Idées : clignement au repos, yeux fermés pendant le soupir,
éteints quand il est blessé. **Assouplit la règle « visage jamais visible » :
à valider par Raph.**

## Armes (concepts)
`armes.png`, dans `tools/personnage/armes.py` ; chaque arme portée puis en frappe.
1. **Aiguille de raccommodage** : il recoud sa cape avec ; pique vite et loin,
   le fil s'accroche aux murs.
2. **Bâton à clochette** : coups larges ; le son étourdit et révèle les passages.
3. **Crochet de berger** : frappe en avant, s'accroche aux rebords pour se hisser.
4. **Parapluie troué** (ses cornes l'ont percé) : fermé il frappe, ouvert il plane et pare.
5. **Bol de mendiant** : lancé, il revient comme un boomerang ; au repos, on y laisse une aumône.
6. **Branche vivante** : sa pousse a grandi ; elle fleurit ou fane avec sa santé.

## Test de silhouette
Sur la planche des coloris, le personnage est aussi montré tout en noir. Ce que
la silhouette garde : les cornes, le bloc de la capuche, le pan de cape. Ce
qu'elle perd : le vide noir du visage, qui fait pourtant le mystère.

## Pistes pour l'identité (à décider)
1. **Une silhouette signature** : donner à la capuche une pointe qui retombe
   dans le dos, ou un rebord plus pointu, pour qu'on le reconnaisse en ombre
   chinoise même sans les cornes.
2. **Proportions plus « mignonnes »** : capuche encore un peu plus grosse par
   rapport au corps (tête ≈ la moitié de la hauteur hors cornes).
3. **Un objet à lui** (comme l'aiguillon du chevalier de Hollow Knight) :
   bâton noueux, clochette, lanterne éteinte, baluchon. Il servirait aussi en jeu.
4. **Une seule touche de lumière** : un détail clair et unique (la broche, la
   pousse, ou une petite flamme dans l'ombre de la capuche qui ne s'allume que
   rarement) pour que l'œil le retrouve à l'écran.
5. **Des gestes à lui** : il s'assoit si on ne le touche pas, regarde sa pousse,
   secoue la poussière de sa cape après un atterrissage dur.
6. **La pousse qui grandit** avec la progression du jeu : identité et récit en un seul détail.

## Animations
| Animation | Images | Im/s | Notes |
|---|---|---|---|
| Repos | 8 | 6 | respiration ; la capuche suit le corps avec un temps de retard |
| Marche | 8 | 10 | genoux pliés, ourlet qui balance |
| Course | 8 | 12 | cape à l'horizontale qui ondule, tête en avant |
| Saut | 6 | 10 | accroupi, montée, sommet, descente (joué une fois) |
| Atterrissage | 4 | 12 | tassement et petits nuages de poussière |
| Soupir | 12 | 8 | **signature** : il baisse la tête, un souffle pâle sort de l'ombre de la capuche |

## Fichiers
- `tools/personnage/vagabond.py` : les pièces dessinées et les animations.
- `tools/personnage/planche.py` : produit la planche, la feuille de sprites et
  les aperçus (`python3 tools/personnage/planche.py`).
- `art/personnage/vagabond/` : `planche.png` (640×360 agrandie ×3),
  `sprites.png` + `sprites.json` (images 56×56, axe et sol indiqués),
  `apercu.gif` (×4), `apercu-x1.gif` (taille réelle), `godot-capture.*`.
- `apercu-jeu/` : le projet Godot d'aperçu (voir son `LISEZMOI.md`). Capture
  automatique : `xvfb-run -a godot --path apercu-jeu --rendering-driver opengl3 --write-movie /tmp/capture/i.png --fixed-fps 30 --quit-after 330 -- --demo`
  (le dossier de sortie doit exister).

## Questions ouvertes
- Taille : 47 px. La comparaison 40 / 46 / 52 px dans une vraie salle reste à faire.
- Capuche plus ou moins penchée ? Plus penchée = plus mélancolique, moins lisible.
- Quel coloris pour la cape et la capuche ?
- Le saut du concept est plus acrobatique (corps basculé) ; à revoir une fois
  la physique du saut réglée en salle grise.
