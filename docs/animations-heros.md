# Animations de déplacement du héros (3 décembre 2026)

Repos, regard, marche, course, saut, chute, réception et leurs transitions. Planche **I**
(`art/personnages/planches/planche-I-animations-heros.png`), aperçu jouable dans `apercu-jeu/`.

## Principe
- **La capuche (6 décembre)** : à la place de la tête, `capuche.dessiner` ; la pointe change d'état image par image (`capuche.POINTES`, clé « capuche » des poses), avec un temps de retard sur le corps.
- **Fidélité à la planche A** : la tête, les pétales, les yeux et les rousseurs viennent du gabarit
  (`orientation.tete`) et ne sont jamais redessinés ni déformés, seulement placés. Col roulé et médaillon
  de la pose de profil ; cape brune ; tunique claire ; jambes de 5 px à la cuisse, puis 4 px, bout à 2 px (4 et 3 px jusqu'au 3 décembre).
  Palette de 20 couleurs vérifiée à chaque génération.
- **Animation image par image** : chaque image est une pose écrite à la main (`outils/anim_heros.py`).
  Le gabarit `outils/mouvement.py` la dessine au pixel près. Il n'y a ni rotation de sprite, ni oscillation
  calculée, ni demi-pixel.
- La tête reste tournée vers nous (**45°** ; 50° avant le 3 décembre), comme sur la rangée « Poses et animations » de la référence :
  les yeux restent lisibles en mouvement. Elle a un pixel de retard sur le corps aux temps forts.
- La **cape** porte le mouvement :
  - elle traîne derrière les pas ;
  - en course, elle se couche comme un drapeau, ondule et claque ;
  - au décollage, elle est encore tirée vers le bas, puis elle flotte au sommet ;
  - à la descente et dans la chute, elle remonte au-dessus des épaules ;
  - à la réception, elle retombe après le corps ;
  - à l'arrêt, elle continue vers l'avant puis revient.
  Quand elle se soulève, on voit son revers, plus sombre.

## Les animations (vers la droite ; le jeu retourne l'image pour la gauche)
| Animation | Images | Cadence | Notes |
|---|---|---|---|
| repos | 4 | 560/420/560/420 ms | pose **trois-quarts (45°)** de la planche G : à l'arrêt, il se tourne à demi vers nous ; le buste et la tête se soulèvent d'un pixel ; cuisses à 3 px (style `repos_jeu`) pour que les jambes ne se touchent pas et aient la finesse de celles des animations |
| regard | 12 | 6 s en tout | après **2,5 s** de repos, puis toutes les 4,5 s (voir plus bas) |
| marche | 6 | une image tous les 9,19 px (13,6 im./s ; 10,5 px et 11,9 im./s avant le corps tassé) | deux pas de 31 px ; par pas : contact, passage (le plus bas), poussée (le plus haut) ; buste penché (3 px au contact, 4 px pendant la poussée), tête en avance d'un pixel |
| course | 6 | une image tous les 15 px (14,3 im./s) | buste penché, tête en avant ; par foulée : contact, poussée, suspension ; pétales couchés par le vent |
| elan | 1 | 50 ms | accroupi ; le corps décolle déjà (l'impulsion ne l'attend pas) |
| decollage | 2 | 85/95 ms | étirement, jambes tendues |
| montee | 2 (boucle) | 130 ms | genou proche levé devant la cape |
| sommet | 2 | 110 ms | genoux repliés, cape gonflée |
| descente | 2 | 120 ms | jambes qui se déplient, cape qui remonte |
| `*_c` | idem | idem | le même saut lancé en marchant ou en courant : la cape reste couchée par la vitesse |
| chute | 3 (boucle) | 110 ms | chute longue : jambes pendantes, cape qui claque au-dessus |
| reception | 4 | 60/70/90/100 ms | impact écrasé, la cape retombe et dépasse vers le bas ; un petit saut ne joue que la fin |
| reception_course | 1 | 70 ms | un seul tassement, la course reprend |
| arret | 5 | 70 à 120 ms | on lâche en pleine course : pied planté, la cape file devant puis revient |
| arret_marche | 5 | 70 à 120 ms | on lâche en marchant : le même arrêt, aux deux tiers (pied moins loin, cape moins haute) |
| demi_tour | 2 | 60/80 ms | freinage dans l'ancien sens, puis retourné (tête vers nous) |

## Toutes les animations à 45°, comme le repos (3 décembre, dernier retour de Raph)
Le premier essai, à mi-chemin (col à 64°, pan avant reculé), faisait ressortir la tunique : on aurait dit un ventre.
Raph a demandé de tout passer à 45°, comme le repos (`VUE_45` dans `mouvement.py`). La pose de repos a été relevée
au pixel, puis reproduite sur le gabarit de mouvement :
- **même silhouette, mêmes proportions** : la largeur du corps ne change pas, rien ne bombe vers l'avant ;
- la tête et le col sont à **45°** (`ANGLE_TETE`, `ANGLE_CORPS`) ;
- le pan proche de la cape est fermé jusqu'au médaillon, puis s'ouvre en **V** sur la tunique (6 px au plus bas) ;
- le pan lointain dépasse de **2 px** de l'autre côté, au bord avant ; la tunique s'arrête contre lui ;
- la jambe lointaine est décalée d'un pixel vers l'arrière (`JAMBE_LOIN_DX`) ;
- le médaillon est à 4 px du milieu (`MEDAILLON_X`) ;
- l'ombre de la cape est presque nulle (6 %), comme au repos.

Le passage au repos ne change donc presque plus le corps. L'image **pivot** (68°) ne servait plus à rien : elle est
supprimée. Pour revenir à l'ancien profil, mettre `VUE_45 = False`.

Essais précédents, même jour : col à 82° (trop léger, selon Raph), puis 64° avec le pan avant reculé (ventre).

## Marche penchée (3 décembre, deuxième retour de Raph)
« Il ne se penche pas assez : la marche paraît bizarre à côté de la course. » Avant, le buste avançait d'un pixel. Maintenant :
- il avance de 3 px au contact et de 4 px pendant la poussée ;
- le vêtement penche avec lui (`incline` 3) ;
- la tête précède le corps d'un pixel ;
- la cape traîne un peu plus haut.

La marche se place ainsi entre le repos (droit) et la course (penche 5).

## Repos et regard (3 décembre, demande de Raph)
- Le repos et le regard ne viennent pas du gabarit de profil : ils utilisent la pose complète de `orientation.py`. Une pose qui porte `vue` y est dessinée, avec :
  - la tête tournée à part (`a_tete`) ;
  - la tête haussée ou baissée d'un pixel ou deux (`dy_tete`, `dx_tete`) ;
  - les yeux plus haut ou plus bas (`y_yeux`) ;
  - une expression de la planche C2 ;
  - le buste soulevé (`epaules`).
- Les temps du regard :

  | Temps | Pose | Durée |
  |---|---|---|
  | lève la tête | 1 px, puis 2 px ; yeux en haut, émerveillé | 1,8 s |
  | redescend | pas d'un pixel | 170 ms chacun |
  | regarde le sol | tête baissée d'un pixel, yeux en bas | 1,2 s |
  | yeux fermés | apaisé | 0,55 s |
  | regarde encore le sol | tête baissée, yeux en bas | 0,45 s |
  | regarde vers nous | tête à 25°, curieux | 1 s |
  | revient au repos | tête à 35°, puis 45° | 170 ms |

  Le regard « au loin devant » (tête à 65°, un seul œil visible) a été retiré le 3 décembre, à la demande de Raph.

  Chaque mouvement de tête se fait par pas d'un pixel ou de 10 à 15° en 150 à 220 ms : ni saccadé, ni lent.
- Les délais `attente_regard` (**2,5 s** ; 5 s avant) et `entre_regards` (**4,5 s** ; 9 s avant) sont écrits dans le `.json`. L'animateur les lit.
- Toute commande interrompt le regard : le corps repart aussitôt.
- Pour la gauche, l'image est retournée : il regarde à demi vers nous, tourné vers la gauche.

## Marche et course lues plus lentement (3 décembre, quatrième retour de Raph)
- « Lues un tout petit peu trop vite, surtout la marche » : marche ×0,7 (15 → 10,6 images/s), course ×0,8
  (18 → 14,4 images/s), à la même vitesse du corps.
- Ralentir seulement la lecture aurait fait glisser les pieds : le pied d'appui va déjà de +9 à −9 px, au bout de
  ce que la jambe atteint. Les cycles passent donc de **8 à 6 images** (`MARCHE`, `COURSE` ; les anciens restent
  dans `MARCHE_8` et `COURSE_8`) : le pas garde sa longueur, chaque pose reste plus longtemps à l'écran.
  - Marche, par pas : contact, passage, poussée.
  - Course, par foulée : contact, poussée, suspension (aucun pied au sol).
  - Les contacts tombent aux images 0 et 3 dans les deux cycles : passer de l'un à l'autre garde le pas.

## Plus rapide (3 décembre, cinquième retour de Raph)
- « Pas aussi vite que le Knight de Hollow Knight, mais plus vite ; surtout la marche, trop lente. » Le Knight
  court à environ 5 à 6 hauteurs de personnage par seconde (valeur de mémoire, non vérifiée : 8,3 unités/s).
- Marche **99 → 125 px/s** (×1,26 : 2 hauteurs/s, l'écran traversé en 7,7 s) ; course **180 → 215 px/s** (×1,19 :
  3,4 hauteurs/s, 4,5 s).
- Le pas s'allonge jusqu'au bout de la jambe pour que la lecture n'accélère presque pas : marche 10,6 → 11,9 images/s
  (pied d'appui de +10 à −10 px), course inchangée à 14,3 images/s (poussée de +8 à −7 px).
- Accélérations relevées d'autant (`heros.gd`) : la marche est toujours atteinte en 0,12 s. Seuils de l'animateur :
  course au-delà de 160 px/s, demi-tour freiné au-delà de 100 px/s.
- La démonstration (`--demo`) court 0,5 s de moins, pour ne pas buter contre la marche de droite.

## Arrêt après la marche (3 décembre, quatrième retour de Raph)
- La marche n'avait pas d'arrêt : le corps freinait trop vite pour que l'arrêt de course se déclenche.
- `arret_marche` reprend l'arrêt de course aux deux tiers environ : pied avant planté moins loin, corps moins
  redressé, cape qui part moins haut vers l'avant et revient plus tôt. On comprend que l'allure était plus lente.
- Il se joue dès qu'on lâche en marchant, ou en retombant d'un petit saut. Après une réception en pleine course, on
  joue l'arrêt de course.

## Jambe avant du saut : la tunique en prend la forme (3 décembre)
- Avant, la cuisse nue sortait du milieu de la tunique : « on a l'impression qu'elle sort de nulle part, du ventre »
  (Raph). Maintenant, quand le genou proche monte devant (montée, sommet), **la tunique tombe sur la cuisse et en
  prend la forme** jusqu'à 70 % de sa longueur (`TUNIQUE_CUISSE`, `mouvement.py`). La jambe n'en sort qu'au genou.
- Le pli part de la tunique sans trait qui l'en sépare : c'est le même tissu. Son bord inférieur et l'ourlet, au
  genou, sont un ton plus sombres.
- La tunique reste sous la cape : le pan proche n'est jamais troué par la jambe. Le pli sort de l'ouverture en V et
  ne passe que devant le pan lointain.
- Essais : 50, 60, 70 (retenu, variante K), 75 et 80 % ; jusqu'au genou ; 1 px plus large que la jambe ; départ plus
  haut. L'ancien réglage, où la cape cachait 35 % de la cuisse (`CACHE_CUISSE`), est abandonné.

## Jambes plus larges en mouvement (3 décembre)
- La cuisse passe de 4 à **5 px** et le bas de la jambe de 3 à **4 px** (`LARG_JAMBE`). Le pied reste à 2 px
  (`BOUT_JAMBE`), comme au repos.
- En biais, une jambe paraît plus fine qu'à la verticale : ce pixel de plus la rapproche des jambes du repos.
- Essais : 5/4/3, 4/4/3, 5/4/2 (retenu).

## Dans le jeu (`apercu-jeu/`)
- `heros.gd` : la **physique seule**. Réglage du 3 décembre, après le premier essai de Raph (« trop lourd, saut laborieux ») :
  - marche **125 px/s**, course **215 px/s** (99 et 180 jusqu'au quatrième retour, voir « Plus rapide ») ; vitesse de
    marche atteinte en 0,12 s ;
  - saut un peu plus haut (**74 px** au lieu de 64) et surtout plus aérien : gravité 1000 à la montée, **820 à la
    descente** ; il dure 0,8 s au lieu de 0,67 s ; vitesse de chute plafonnée à 520 px/s ;
  - relâcher le saut pendant la montée le coupe (×0,45) : saut à hauteur variable ;
  - boîte de collision 18 × 37 (18 × 45 jusqu'au corps tassé du 6 décembre).
- Vitesse, cadence et longueur du pas sont liées (vitesse = pixels par image × images par seconde). Pour aller
  1,5 fois plus vite avec une cadence un peu plus lente, le pas dessiné est passé de 4 à 6 px par image (marche)
  et de 7 à 9 px (course). Le jeu avance l'image tous les 6,5 et 10 px.
- Lecture plus lente (voir plus bas) : le pied d'appui ne peut pas aller plus loin que ±9 px (longueur des jambes).
  On garde donc le pas, mais en moins d'images : 10 px par image dessinés et une image tous les 10,5 px (marche),
  15 px et 15 px (course). L'écart d'un demi-pixel par image ne se cumule pas : pas de glissade.
- `animateur_heros.gd` : choisit les images d'après l'état **réel** du corps (au sol, vitesse, vitesse verticale,
  saut lancé ou non). Il ne modifie jamais la vitesse ni les commandes.
  - Marche et course avancent d'après la **distance parcourue** : le pied d'appui recule d'autant que le corps
    avance, sans glissade cumulée, au démarrage comme au freinage.
  - Marche et course ont leurs contacts aux mêmes images : passer de l'une à l'autre garde la phase du pas.
  - Toutes les animations non bouclées s'interrompent dès qu'une commande les contredit :
    - réception : l'impact se voit toujours, marcher interrompt la suite ;
    - arrêt : interrompu en repartant ;
    - demi-tour : 140 ms au plus, pendant lesquelles la physique freine de toute façon.
  - En l'air, l'animateur choisit la variante normale ou « en mouvement » d'après la vitesse horizontale. Il en
    change en plein vol sans sauter d'image.
- Images : `apercu-jeu/personnage/heros_deplacements.png` et `.json`, une rangée par animation, produites par
  `python3 planches.py`. Ne pas les retoucher à la main.
- `--demo` joue une démonstration (repos, marche, course, arrêt, demi-tour, sauts, saut court, saut en course,
  longue chute) et `--journal` écrit l'état image par image : c'est ainsi que l'animation a été vérifiée
  (films de Godot sous `xvfb-run`).

## Vérifié
- Boucles : la marche et la course se referment sans à-coup. Le repos respire.
- Repos (film de Godot, page web) : repos, regard au bout de 2,5 s, retour au repos ; marcher l'interrompt.
- Transitions, dans le film de Godot :
  - marche ↔ course ;
  - course → arrêt → repos ;
  - demi-tour en courant ;
  - saut sur place, saut court (commande relâchée), saut en pleine course (la cape ne retombe plus d'un coup) ;
  - réception en courant ;
  - chute depuis la marche haute.
- Aucune couleur hors palette. Les autres planches et sprites sont inchangés.

## En suspens, à juger en jouant
- La glissade dans une image : entre deux images, le corps avance de 6,5 px (marche) ou 10 px (course) pendant que
  le pied reste dessiné au même endroit. Si cela se voit en jeu, on peut caler le dessin sur les images.
  Le corps avancerait alors par sauts de 6 ou 9 px.
- Attaque, parade et vol plané : faits avec le Sépale mécanique (3 décembre, `docs/sepale-mecanique.md`). Les
  bras sortent de la cape seulement dans ces animations ; dans les déplacements, ils restent dessous.

## Le Sépale sur les déplacements (3 décembre)
- L'arme est **rangée dans le dos** sur toutes les images de déplacement. Elle est composée derrière chaque image
  validée (`anim_sepale.dessiner_porte`), sans en changer un pixel ; elle suit le buste avec une image de retard.
  Interrupteur `ARME_PORTEE` (`anim_sepale.py`).
- La démonstration `--demo` est identique, image par image, à celle d'avant l'arme (journal comparé sur 1200
  images) : physique et choix des images inchangés.
- Les animations de l'arme (estoc, parade, planage) sont dans une seconde feuille, `heros_sepale` (cases de
  208 × 152 depuis le 6 décembre) ; l'animateur leur passe la main tant que l'arme est dans un de ses états.

## Corps tassé (6 décembre 2026)
Raph trouvait le héros « un peu trop grand et fin » : jambes ×0,75, buste ×0,78 (`art/personnages/outils/corps.py`,
lu par `mouvement.py`, `orientation.py` et `anim_sepale.py` ; détail dans `docs/personnages.md`). **55 px** au lieu de 63.
- Les poses de `anim_heros.py` n'ont pas été réécrites : elles sont tassées au dessin. Les y du vêtement (cape,
  tunique, plis, médaillon) sont multipliés par `KY` avant que la cape ne pivote ; hanches et col se calculent depuis
  le sol (`co.hanche`, `co.col`) ; le lever des pieds et les genoux imposés suivent `KL`. Le repos et le regard
  donnent `souffle=1` au lieu de `epaules=(59, 84)`.
- **Foulée de marche** : même foulée, les jambes courtes s'écartaient presque à l'horizontale. Le x des pieds est
  multiplié par `KF = 0,875` (pied d'appui de +9 à −9 px) et le jeu avance l'image tous les 10,5 × 0,875 = 9,19 px
  (`anim_heros.px_par_image`, exporté dans le JSON) : même vitesse, pas de glissade cumulée, lecture à 13,6 images/s
  au lieu de 11,9.
- **Course** : foulée inchangée (`KF_COURSE = 1`) : jambes en l'air, l'écart se voit moins, et la lecture reste à
  14,3 images/s comme demandé le 3 décembre (essai à 0,875 : 16,4 images/s).
- Jeu : boîte de collision 18 × 37, repère de la salle à 55 px ; les sprites gardent leurs pieds en (48, 93).

## Carrure (6 décembre, nuit)
Même carrure au repos et en mouvement : épaules de la cape rentrées de 2 px en mouvement (`mouvement.EPAULE_RENTRE`), élargies au repos (`orientation.EPAULES_CAPUCHE`, `EVASE_CAPUCHE`, `BAS_CAPUCHE`). Détail et mesures : `docs/reprise-personnages.md`.
Fins d'animation identiques au repos (plis, médaillon, cape décalée d'un pixel) : `docs/reprise-personnages.md`.

## Plus vif et plus haut (7 décembre 2026)
Déplacements ×1,15 (marche 144 px/s, course 247), saut de 93 px (74 avant), chute plus douce (gravité 780) ;
animations et cadence inchangées (le pas dessiné est étiré à la vitesse du jeu, les pieds glissent un peu) →
`docs/sepale-mecanique.md` § 16.

## La salle de démonstration de la page web (7 décembre 2026)
Demande de Raph : « un espace de test plus propre, parfait pour une démonstration des mécaniques ; supprime le
lance-graines et la cible pour l'instant ». La page web (`apercu-jeu/web/index.html`, l'artefact et le site) n'a plus
la salle de `apercu.gd` : la salle Godot garde mannequin et lance-graines pour ses essais (démonstration du Sépale,
parades).
- De gauche à droite : un **escalier** de trois marches en diagonale (64 px de haut chacune, sans qu'aucune n'en
  surplombe une autre) jusqu'au **promontoire** (y 240, `H` y mène directement) ; le sol dégagé, départ en x 448 ;
  la **colonne d'air** (une grille au sol) ; une **marche basse** ; deux **murs** d'une tuile (16 px), visibles, pour la
  glissade et le saut mural (avant : les bords de l'écran, la glissade était à moitié hors champ).
- Rendu : maçonnerie simple (blocs de 32 × 16 en quinconce, arête du dessus éclairée, joints sombres ; les murs un
  ton plus sombre), mur du fond à peine plus clair en bas, trois piliers lointains.
- Retour suivant (même jour) : « supprime les colonnes noires au fond, et retravaille les courants d'air pour qu'ils
  soient plus visibles » : les trois piliers sont retirés. La colonne d'air (`dessinerCourant`) : 24 filets qui
  montent de la grille, chacun à sa vitesse (120 à 200 px/s) et de sa longueur (10 à 25 px), tête claire et queue qui
  s'efface, ondulant de 1 à 2 px ; 12 grains emportés plus lentement ; un voile à peine visible sur la colonne (plus
  léger aux bords) et une brume au ras de la grille ; tout s'efface vers le haut de la colonne. Quadrillage masqué au départ
  (`G`). Touche `L` retirée.
- Vérifié : chaque marche se prend d'un saut, le planage du promontoire atteint la colonne d'air, tests web
  (`test_locomotion_web.js` ajusté aux nouveaux murs : x 930 et 26), plongeante, manette, aucune erreur.
