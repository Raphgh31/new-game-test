# Le Hameau des Ronces : première région jouable (9 décembre 2026)

Demande de Raph : construire, dans le projet Godot existant, la première grande région du jeu — 30 salles
reliées (boucles, raccourcis, secrets, verticalité), une écologie végétale originale, des plans de parallaxe,
une lumière sobre, des plantes vivantes — et la tester pour de vrai. Ni la mine, ni le monde souterrain, ni le
Mange-Soleil ne sont montrés. Ce document dit ce qui a été fait, comment, ce qui reste provisoire.

![Carte générale](hameau-carte.png)

*Carte générale, dessinée d'après les grilles réelles (`art/decor/outils/carte.py`) : salles extérieures à leur
place dans le repère commun, intérieurs en bas, portes en ocre, souvenirs en mauve.*

## 1. État des lieux (avant le travail)

| Sujet | Ce qui existait |
|---|---|
| Moteur | Godot 4.7.2 (vérifié : `4.7.2.stable.official`), rendu « Compatibilité », image 960 × 540 en mode d'étirement `viewport` (agrandie en nombre entier, filtre au plus proche), `snap_2d_transforms_to_pixel`, physique à 60 Hz |
| Scènes | une seule : `apercu.tscn` (salle grise), scène principale ; pas d'autoload |
| Héros | `heros.gd` (CharacterBody2D 18 × 37, états sol · air · mur · ruée, réglages `reglages_heros.tres`), `animateur_heros.gd`, `sepale.gd` (l'arme) ; saut ≈ 90 px, marche 144 px/s, course 247 px/s |
| Caméra | aucune (la salle tenait dans l'écran) |
| Commandes | dans `apercu.gd` (`_touches`) |
| Décor | aucun : seul le héros était dessiné (générateur Python `art/personnages/outils/`) |
| Documentation de Godot | Context7 a refusé (quota du mois épuisé) : l'API a été vérifiée sur la référence de 4.7.2 elle-même (`godot --doctool`) et par des essais (Parallax2D mesuré) |

Rien de cela n'a été retiré. Les commandes sont sorties d'`apercu.gd` vers `commandes.gd` **sans rien y changer**
(deux actions ajoutées) ; l'aperçu marche comme avant (`res://apercu.tscn`), ses tests aussi.

## 2. Architecture technique

**Tout le dessin et toute la description des salles sont générés en Python** (même règle que pour le héros : on
ne retouche jamais un PNG, on change le générateur). Godot fabrique ensuite de vraies scènes `.tscn`.

```
art/decor/outils/            (Python : numpy + PIL)
  toile.py       moteur de dessin : formes, traits épais à largeur variable, ombrage volumique automatique
                 (distance au bord + lumière en haut à gauche), contour sélectif, tramage de Bayer, bruit périodique
  palette_decor.py   rampes de couleurs faites main ; ambiance, brume, ciel et soleil de chaque secteur
  flore.py       les 10 familles végétales          pierres.py   ruines (vertèbres, côtes, plaques, tour, arche)
  habitat.py     nids-racines, coques, troncs creux, l'arbre du héros, mobilier
  tuiles.py      10 matériaux de tuiles « blob » 47 cas, plateformes traversables, pentes douces, herbes
  fonds.py       plans de parallaxe (ciel, cimes, forêts), premier plan, murs des intérieurs
  region.py      disposition des 30 salles, jonctions, petit langage de description (Salle)
  salles.py      les 30 salles, une fonction chacune (s01 … s30)
  generer.py     produit images et descriptions → apercu-jeu/monde/
  carte.py       la carte générale (docs/hameau-carte.png)
outils/construire_region.gd  (Godot sans écran) descriptions → TileSet .tres + salle_XX.tscn
outils/test_region.gd        test de toute la région
apercu-jeu/monde/
  scripts/region.gd   la région : héros, caméra, passages, portes, textes, carte, captures
  scripts/salle.gd    une salle : sorties, limites de caméra, coups et vibrations transmis aux plantes
  scripts/camera_salle.gd   caméra
  scripts/plantes/    souffle, feuille-pont, bulbe, lianes dormantes, clochettes, interactions (porte, observer, souvenir)
  shaders/            ondulation (végétation), sève, eau (reflet), cascade, brume
  images/decor/ (157 dessins + catalogue.json)   images/tuiles/ (10 atlas + tuiles.json)
  hameau/fonds/ (plans de chaque salle)   hameau/salles/ (salle_XX.json → salle_XX.tscn)
  hameau/tuiles/ (TileSet)   hameau/region.json   hameau/region.tscn (scène principale)
```

Refaire la région après un changement : `cd art/decor/outils && python3 generer.py` (tout ; `--salles 17,18`
pour quelques salles, `--decor` pour les seuls dessins), puis
`godot --headless --path apercu-jeu --import` et
`godot --headless --path apercu-jeu --script ../outils/construire_region.gd` (`-- --salles=17`).
Les `.tscn` sont des scènes ordinaires (on peut les ouvrir et les retoucher dans l'éditeur) mais **une nouvelle
construction les écrase** : une retouche durable se fait dans `salles.py`.

**Repère commun.** Les salles extérieures sont posées dans un même repère (en tuiles) ; deux voisines partagent un
bord et la « jonction » est la portion de ce bord où l'on passe. Le passage garde exactement la position et la
vitesse du héros (`local_B = local_A + origine_A − origine_B`) : aucun écran noir entre deux salles extérieures,
seulement un voile de 0,18 s. Les intérieurs (04, 08, 12, 14, 18, 21, 28) s'ouvrent par une porte (↑), avec un
fondu. Le héros n'appartient à aucune salle : la région le garde et change la salle sous lui.

**Une salle** (`salle_XX.tscn`), de l'arrière vers l'avant (z) :

| Couche | Nœud | z |
|---|---|---|
| P0 ciel | Parallax2D 0,03 × 0,02 | −100 |
| P1 cimes lointaines | Parallax2D 0,15 × 0,08 | −90 |
| P2 forêt lointaine (repères : l'arbre du héros, la tour, l'est) | Parallax2D 0,30 × 0,16 | −80 |
| P3 forêt intermédiaire, ou **Mur** des intérieurs | Parallax2D 0,55 × 0,32 (mur : 0,92) | −70 |
| Décor loin · fond · milieu (Sprite2D posés, échelle 1) | DecorLoin, DecorFond, DecorMilieu | −40, −20, −6 |
| P4 plan jouable : Terrain (TileMapLayer, collisions), Habillage (herbes, radicelles, sans collision) | | 0, 1 |
| Plantes vivantes, interactions | Plantes, Interactions | 2, 4 |
| décor « sol » (herbes animées devant le terrain) | DecorSol | 3 |
| **le héros** | (région) | 5 |
| eaux, cascades, décor devant, particules, brumes de devant | | 8 à 12 |
| P5 premier plan (silhouettes sombres, en bas seulement) | Parallax2D 1,15 × 1,08 | 50 |
| P6 atmosphère : brumes (shader, deux sens de défilement), particules, CanvasModulate « Ambiance » | | |

Le décalage vertical des plans est plus faible que l'horizontal (le regard monte moins qu'il ne voyage). Taille
d'une image de plan : 960 + (L − 960) × échelle (mesuré dans Godot : un point du plan apparaît à
x − gauche_caméra × échelle). Les salles plus étroites que l'écran (04, 21, 29 : 640 px) sont centrées ; leurs
plans sont dessinés pour 960 px et décalés d'autant.

**Collisions.** Une seule couche physique. Tuiles pleines : carré ; plateformes traversables : bande de 6 px,
`one_way` ; pentes 1 pour 2 (quatre tuiles a b c d, polygones). Bords de salle : murs invisibles partout sauf sur
les jonctions ; pas de fond (une chute sans issue ramène, en fondu, au dernier appui sûr).

**Caméra** (`camera_salle.gd`). Suit le héros avec un regard de 38 px vers l'avant et le héros un peu sous le
centre ; horizontale rapide (5), verticale lente (3,2) qui ignore les petits sauts et ne suit franchement que les
chutes ou un nouveau sol ; bornée à la salle (centrée si la salle est plus petite) ; **posée sur des pixels
entiers** (le héros, lui, garde sa position exacte : rien ne tremble). Au passage d'une jonction, elle garde son
cadrage (même repère) et se laisse borner par la nouvelle salle.

**Pentes.** `floor_snap_length = 6` pour le héros dans la région : il reste collé au sol en descendant une pente.

## 3. Écologie et dessin

Palette de base (de la demande) : #263F37, #9BBE9B, #D4BD82, #9BBCC0, #927B9E, #B7A58B, déclinée en rampes
(`palette_decor.py`) ; chaque secteur a son ciel, sa brume et son ambiance : lisière (vert clair), bassin
(bleu-vert), pierres (gris chaud), Nœud (ocre), foyer (doré), verger (rose poudré), hauteurs (bleu pâle),
bois (vert sombre), est (mauve doré), intérieurs (brun chaud).

Les dix familles (`flore.py`), chacune avec son rôle :

| Famille | Rôle | En jeu |
|---|---|---|
| Arbres-parapluies (grands, moyens, petits, dorés) | **commun**, structure les silhouettes | cimes plates en étages, dessous sombre lobé ; balancement lent |
| Arbres de verre | **rare**, bassin et hauteurs | branches cristallines translucides, sève lumineuse qui monte par paliers (shader) |
| Arbres-racines | **monumental**, Nœud et bois profond | racines aériennes en arches, cime dense |
| Arbres à lanternes | **interactif-lumineux** | tiges arquées, capsules pendues qui oscillent, halos |
| Clochettes | **interactif** | tintent (trois images) quand on passe |
| Voiles | **décoratif** | membranes tendues, ondulation |
| Vrilles | **discret** | buissons de crosses, « ronces » sans épines |
| Souffles | **interactif** | capsules au sol : bousculées ou frappées, elles éclatent en nuage de graines et repoussent (12 s) |
| Feuilles-ponts | **interactif** | se déploient à l'approche (0,45 s), portent le héros, se replient après 1,1 s |
| Bulbes d'appel + lianes dormantes | **interactif** | les bulbes s'allument en chaîne (0,16 s d'un à l'autre) ; les lianes dormantes ne se rétractent qu'à une vibration (réception lourde, plongeante) ou un coup, et parfois d'un seul côté (raccourci) |

Hiérarchie du détail : le plan jouable a les contours, les ombres et les détails ; plus un plan est loin, moins il a
de contraste et de détail, plus il prend la couleur de la brume. Lisibilité d'abord : le terrain est une matière
sombre, chaude, à contour net, devant des fonds clairs ; le héros (brun, crème) passe toujours devant le décor et
derrière l'eau seulement.

Architecture organique, jamais de fenêtre carrée, de porte standard ni de toit en pente : nids de racines tressées,
coques suspendues, troncs creux, chambres rondes, ouvertures en goutte avec rideau de fibres ; ruines faites de
« vertèbres » et de « côtes » de pierre (rempart en écailles, arche, tour).

Animations végétales : **au pixel près** (shader `ondulation` : déplacement entier de texels, phase tirée de la
position dans le monde, donc jamais deux plantes en même temps), lentes (≈ 0,3 cycle/s), au plus 2 px.

## 4. Lumière : douce ou en paliers

La lumière est d'abord **peinte** (ombrage dans les dessins, halos en addition, ambiance par `CanvasModulate`
qui varie de ± 3 % très lentement, comme un nuage). Quelques `PointLight2D` seulement (entrées, lanternes,
champignons), sans ombres portées.

Comparaison demandée (salle 17 près des lanternes, où l'écart se voit le mieux ; partout avec **F3**) :
- **en paliers** (retenue par défaut) : la texture de la lumière a quatre paliers tramés (Bayer) ; elle tombe en
  anneaux nets, au pixel, comme le reste du dessin ;
- **douce** : dégradé continu. Comme le jeu est rendu à 960 × 540 puis agrandi, même la lumière douce reste
  calculée par pixel de jeu (pas de flou entre deux pixels) ; mais le dégradé continu fait des marches de
  couleur irrégulières, qui lisent « filtre » plutôt que « dessin ».

Lancer en douce : `-- --lumiere-douce`. Aucun shader de pixellisation n'a été nécessaire : le mode d'étirement
`viewport` le fait déjà.

## 5. Les 30 salles

| Salle | Nom | Secteur | Taille (tuiles) | Liens | Ce qu'on y trouve |
|---|---|---|---|---|---|
| 01 | La lisière | lisière | 60 × 34 | → 02 | le départ ; terrier sous une butte (accroupi), branches d'où l'on voit loin |
| 02 | Le sentier des ronces | lisière | 75 × 34 | 01, → 03, ↓ 06 | cuvette percée vers 06 ; galerie haute **visible, hors d'atteinte** (capacité future) |
| 03 | Le bassin des souffles | bassin | 60 × 34 | 02, ↓ 05, porte 04 | bassin peu profond, souffles ; cache sous les racines (fente derrière les herbes) |
| 04 | La chambre de la source | intérieur | 40 × 34 | 03 | source sous un rayon de lumière |
| 05 | La cascade basse | bassin | 75 × 44 | ↑ 03, ← 07 | cascade dans une vasque ; **passage caché derrière la cascade** ; gorge ouverte |
| 06 | Le mur effondré | pierres | 60 × 34 | ↑ 02, ↓ 07 | rempart d'écailles éboulé, escalier d'éboulis |
| 07 | La cour des ruines | pierres | 75 × 34 | ↑ 06, → 05 (corniche), → 09, porte 08 | grande roue de pierre, tour |
| 08 | La chambre sans toit | pierres | 50 × 34 | 07 | pilier en spirale, ciel ouvert |
| 09 | L'arche aux racines | pierres | 60 × 44 | 07, → 10 | arche monumentale de vertèbres ; souvenir au sommet |
| 10 | L'entrée du Nœud | Nœud | 60 × 34 | 09, → 11 | premiers nids ; fossé et feuille-pont ; chaîne de bulbes |
| 11 | La place organique | Nœud | 75 × 44 | 10, → 13, porte 12 | place ronde, terrasses, coque suspendue |
| 12 | La coque suspendue | intérieur | 60 × 44 | 11 | hamac, cercles tracés au doigt |
| 13 | Les passerelles vivantes | Nœud | 88 × 34 | 11, → 15, porte 14 | ravin, piliers de racines, trois feuilles-ponts |
| 14 | La chambre des habitants | intérieur | 50 × 34 | 13 | lits ronds, bols retournés |
| 15 | Le jardin des racines | Nœud | 60 × 34 | 13, → 16 | jardin abandonné, pont de racine |
| 16 | Le chemin du grand arbre | foyer | 60 × 34 | 15, → 17 | chemin qui monte ; l'arbre du héros au loin (P2) |
| **17** | **La clairière du héros** (salle de référence) | foyer | 75 × 44 | 16, → 19, porte 18 | le grand arbre-maison, potager, banc, branches en spirale jusqu'à la cime |
| 18 | L'intérieur du foyer | intérieur | 50 × 34 | 17 | lit dans la soupente, support de l'ombrelle (vide), dessin |
| 19 | Le jardin secret | foyer | 60 × 34 | 17, → 20 | caché par des voiles ; alcôve (accroupi) |
| 20 | Les rangées suspendues | verger | 88 × 34 | 19, → 22, porte 21 | terrasses de fruitiers, passerelles vers le haut |
| 21 | La chambre des graines | intérieur | 40 × 34 | 20 | graines triées, qui luisent |
| 22 | Le verger haut | verger | 60 × 44 | 20, ↑ 23, ← 25 (arrivée) | escalier de branches jusqu'au trou du plafond |
| 23 | La mare des hauteurs | hauteurs | 60 × 44 | ↓ 22, ← 25, → 24 | mare qui reflète le ciel |
| 24 | Le grand arbre creux | hauteurs | 75 × 44 | 23, → 26 (haut), → 29 (lianes) | rayons, étagères de champignons ; lianes dormantes |
| 25 | Le belvédère | hauteurs | 60 × 34 | 23, ↓ 22 | la vue sur tout le hameau ; brèche vers le verger haut |
| 26 | Le bois profond | bois | 88 × 44 | 24, → 27, ↓ 29 (caché) | chemin surélevé ; caverne (fente accroupie, cachée par les herbes) et son trou |
| 27 | La tour oubliée | bois | 60 × 50 | 26, porte 28 | tour de vertèbres, corniche |
| 28 | L'intérieur de la tour | intérieur | 50 × 44 | 27, porte 30 | mécanisme de pierre, galerie haute |
| 29 | Le refuge des racines | bois | 40 × 34 | ↑ 26 (chute), ← 24 (lianes) | nid pour une personne |
| 30 | Le vieux chemin de l'est | est | 75 × 34 | porte 28 | le chemin s'arrête sur un éboulis : « pas aujourd'hui » |

**Boucles et raccourcis.** 02 → 03 → 05 → 07 et 02 → 06 → 07 (deux chemins vers la cour, qui se rejoignent) ;
22 ↑ 23 → 25 ↓ 22 (boucle des hauteurs) ; 24 → 26 ↓ 29 → 24 : en bas de 24, des lianes dormantes ferment le passage
vers 29 ; elles ne se réveillent que de **l'autre côté** (raccourci à sens unique, gardé ouvert ensuite).
**Remonter** : les quatre passages verticaux (06 → 02, 05 → 03, 07 → 06, 22 → 23) se remontent en sautant depuis
une marche placée juste sous le trou, le sol du dessus étant mince autour du trou. 25 → 22 et 26 → 29 sont des
chutes (on ne remonte pas). 

**Textes.** 26 choses à observer (↑), 26 souvenirs à ramasser (compteur en haut à gauche) — le souvenir de la
galerie de 02 ne s'atteint pas encore. Les textes parlent du peuple absent, du père (sans le nommer), de la
lumière et de l'est, sans rien révéler du Mange-Soleil ni du monde souterrain.

## 6. Commandes (en plus de celles du héros, `apercu-jeu/LISEZMOI.md`)

↑ / W (manette : croix haut) entrer par une ouverture, observer, ramasser — devant une porte ou une chose à
voir, ↑ ne fait plus sauter (seulement quand le héros est posé et ne tient pas le saut : retirer une touche
d'une action tenue la relâcherait, et couperait le saut). M (triangle) carte des salles visitées. Mise au point :
F1 / F2 salle précédente / suivante, F3 lumière douce / en paliers, F4 position et images par seconde.
Ligne de commande : `-- --salle 17` (commencer ailleurs), `-- --captures=/dossier` (une image par vue de chaque
salle, avec les mesures de dessin, puis quitte ; `--seulement=17,18`), `-- --lumiere-douce`.

## 7. Tests

`godot --headless --path apercu-jeu --script ../outils/test_region.gd` : **78 vérifications, toutes réussies**
le 9 décembre — 33 points d'arrivée (le héros s'y pose sur un sol), 37 passages de jonction (marcher jusqu'au
bord, tomber dans un trou, sauter dans un trou du plafond depuis sa marche ; dans les deux sens, sauf les sens
uniques voulus), 8 portes. Les tests de l'aperçu (`test_locomotion.gd`, `test_manette.gd`) passent toujours.
Captures de toutes les salles regardées une à une (`/tmp/verif`, hors dépôt).

Deux défauts trouvés par le test et corrigés : (1) la région ignorait les sorties 0,3 s après chaque entrée : un
saut vers le haut fait tout de suite passait au-dessus de la salle ; seule la sortie **vers la salle qu'on vient de
quitter** est maintenant bloquée ce temps-là ; (2) le retrait de ↑ coupait un saut en cours (voir § 6).

**Atteignabilité** (`python3 outils/atteignable.py`, ajouté le 9 décembre) : sur la grille, avec un modèle prudent du
saut (5 tuiles), il cherche les souvenirs, portes, sorties et choses à voir hors d'atteinte, et les pièges (fosses
sans retour). `test_region.gd` ne le voyait pas : il pose le héros directement devant chaque passage. Corrigé dans
`salles.py` : terrier de 01 muré, plateformes trop hautes de 6 px (04, 30), passage de la cascade (05) fermé par un
mur (toute la gorge et la remontée vers 03 étaient inaccessibles), piliers de 08 infranchissables, rebord de 20
trop bas au-dessus du dernier souvenir, fosses sans retour (05, 06, 13). Restent, voulus : la galerie de 02, et
29 → 26 (on y tombe). Petit guide salle par salle, avec plans : `docs/hameau-guide.md` (`art/decor/outils/guide.py`).

**Performances** (mesurées pendant les captures, 39 vues) : de 18 à 120 appels de dessin par image (médiane
≈ 43 ; les plus chargées : 16, 20, 22, 17, où les plantes animées ont chacune leur matériau), de 137 à 987 objets
dessinés, de 55 à 219 nœuds par salle. Une seule salle est chargée à la fois (une à deux en passant une jonction).
Les images par seconde n'ont pas été mesurées : le conteneur n'a pas de carte graphique (rendu logiciel) ; à
mesurer sur le PC (F4) et sur un téléphone. Piste si besoin : regrouper les plantes d'un même matériau (le shader
`ondulation` est déjà partagé par mode et amplitude).

## 8. Ce qui reste provisoire

- **Tout le dessin est une première passe générée** : à reprendre salle par salle après le regard de Raph
  (planche de design d'abord, comme le veut la méthode). En particulier : les plateformes (de simples branches
  plates), le mobilier des intérieurs, le mur des intérieurs « fibres », le cœur des tuiles (motif de 16 px qui se
  répète), la roue de pierre.
- **Pas de son** (aucun : ni ambiance, ni pas, ni plantes).
- **Pas d'ennemis**, pas de dégâts, pas de sauvegarde (l'état — lianes ouvertes, souvenirs — vit le temps de la
  partie).
- La galerie haute de 02 (et son souvenir) attend une capacité future.
- Les sensations de jeu n'ont **pas** été réglées en salle grise avant le dessin (la demande allait droit à la
  région) : distances de saut prudentes (au plus 4 à 5 tuiles de haut entre deux appuis).
- **Le site « The Sun Shadow » montre la région** (demande de Raph, 9 décembre : « mets le Web à jour et supprime
  la chambre de test ») : `outils/site.py` exporte le vrai jeu Godot pour le web (préréglage « Web »
  d'`apercu-jeu/export_presets.cfg`, sans fils d'exécution, donc sans en-tête spécial ; titre réglé par
  `config/name.web`), à la place de la salle grise en JavaScript. Le modèle d'export web s'installe par
  `python3 outils/modeles_web.py` (il lit seulement 10 Mo dans l'archive de 1,3 Go des modèles) ; le workflow
  installe Godot 4.7.2 puis exporte. À charger : ≈ 44 Mo (moteur 39,5 Mo, données 3,9 Mo), moins si GitHub Pages les
  compresse. **Sur téléphone, pas de boutons tactiles** (le jeu Godot n'en a pas encore) : clavier ou manette.
  L'artefact « Aperçu du Vagabond » (salle grise, `apercu-jeu/web`) ne change pas ; un essai d'y mettre la région a
  été abandonné (le serveur d'artefacts refuse les fichiers `.pck` et les fichiers de plus de 32 Mio).
- **La scène principale du projet est maintenant la région** ; l'aperçu
  s'ouvre par `res://apercu.tscn` (F6 dans l'éditeur ; `outils/film.sh` et `journal.sh` le nomment).
- 720p, 1440p, Steam Deck : la question des bandes reste ouverte (inchangé).

## 9. Fichiers

Créés : `art/decor/` (tout), `apercu-jeu/commandes.gd`, `apercu-jeu/monde/` (tout : scripts, shaders, images,
salles, région), `outils/construire_region.gd`, `outils/test_region.gd`, `docs/hameau-des-ronces.md`,
`docs/hameau-carte.png`.
Modifiés : `apercu-jeu/apercu.gd` (`_touches()` appelle `Commandes.installer()`), `apercu-jeu/project.godot`
(scène principale), `outils/film.sh` et `outils/journal.sh` (nomment `res://apercu.tscn`), `CLAUDE.md` (une
ligne), `apercu-jeu/LISEZMOI.md`.
