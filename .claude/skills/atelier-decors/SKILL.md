---
name: atelier-decors
description: Méthode pour peindre un décor ou un paysage en pixel art au format du jeu (960×540) de A à Z, par un générateur Python, d'après une image de référence ou une description : ciel, soleil, nuages, plans de forêt dans la brume, eau et reflets, buissons, troncs et feuillages de premier plan. À utiliser dès que Raph demande un décor, un fond, un paysage, une salle vue de loin, un parallaxe, ou de « refaire cette image en pixel art », même sans dire « décor ».
---

# Atelier des décors

Méthode trouvée le 10 décembre 2026 sur l'essai « forêt et lac au coucher du soleil »
(`art/decors/essais/foret_lac.py`, référence `foret-lac-reference.png`), jugé « vraiment excellent » par Raph
après une dizaine de passes. Repartir de ce générateur : il contient toutes les fonctions décrites ici.
Réponses, docs et commits **en français**.

## D'abord : peindre ou convertir ?
**Quand Raph donne une image de référence à reproduire fidèlement** (10 décembre, lieu de départ : « recopie
vraiment la végétation, les roches… ») : **ne pas tout repeindre par code**. Un premier essai repeint a été jugé
bien moins fidèle qu'une conversion (roches en pavés, feuillages en bulles). Méthode qui marche, dans
`art/decors/depart/` (à recopier pour un autre lieu) :
1. `convertir.py` : palette (médiane, ~96 tons + ~24 tons chauds à part pour les lumières), puis la couleur
   **majoritaire** de chaque zone → 960 × 540 net, sans flou.
2. `decoupe.py` : carte des profondeurs (formes à la main sur une grille de 16 px + tests de couleur), vérifiée en
   superposition colorée.
2 bis. `alleger.py` : **alléger les éléments** (Raph, 10 décembre au soir : retirer ce qui encombre, fleurs semées,
   petits objets, ornements « IA », sans toucher au rendu des pixels ni à la palette) ; chaque trou **recousu par
   morceaux** de 16 px pris à côté (le morceau dont les bords ressemblent le plus) : les petites recopies répétées font
   des rayures et des quadrillages.
3. **Trois plans nets, chaque objet entier dans le sien** : fond (ciel, montagne, château : ±10 px), milieu (arbres
   entre : ±5 px), premier plan fixe (le sol, la maison, le pont, les grands arbres). Le premier plan et les grandes
   zones se tracent **à la main** ; la couleur ne sert qu'à détourer des silhouettes nettes (sapins sombres sur brume
   claire), puis on nettoie (arbres pleins). Ne jamais couper un même objet entre deux plans par un seuil de couleur
   (le château s'est déchiré ainsi). Petite amplitude : il n'y a presque rien à combler.
4. `boite.py` : **boîte d'éléments** découpés (chacun avec son plan), pour recomposer d'autres salles autrement.
Écarté : réduire la palette et le grain des plans (ce n'est pas la simplification voulue) ; repeindre la scène par
code avec peu d'éléments (trop pauvre). Prolonger hors de l'image : **sans symétrie**, avec les éléments de l'image.
Peindre par code reste la méthode pour ce qui bouge (cascades, fumée).

## Créer un lieu par code : la méthode du Ninja (11 décembre, la bonne voie)
Pour un lieu **inventé** (pas la restitution fidèle d'une image) : `art/decors/debut/debut.py` (en **640 × 360**, l'image
du jeu depuis le 11 décembre), jugé « très bien » par Raph, qui veut l'améliorer **pas à pas** comme son jeu Ninja. Règles : rampe par matière, valeur calculée sur la
forme (lumière d'un côté), passages tramés étroits (`choisir`), liseré côté soleil, brume au pied de chaque plan,
**chaque plan peint séparément** (fond ±10, milieu ±5, premier plan et devant fixes) ; lumière additive dans Godot.
Briques à réutiliser dans ce script : `rangee`/`sapin`, `peindre_sommet`, `trainee`, `rocher`, `houppier` (feuilles en
cellules, joints seulement entre grappes), `branche`, `tronc`, `tranche_terre`, `fougere`, `lupin`, `amanite`,
bandes animées (`cascade_images`, `ruisseau_images`). Pièges vus : pierres en pavés ou en pois réguliers, feuillages
en mosaïque, nuages en pilules, nappes de brume plates, eau vue de face qui fait un tapis.

Reprise du début : `docs/message-debut.md` (état, boucle de travail avec godot-ai, ce qui reste à retravailler).

## Principe
Tout est **peint par code** dans un tableau numpy à la taille de l'image du jeu (**640 × 360** depuis le 11 décembre ;
les essais de forêt et de rivière sont en 960 × 540), en pixels entiers, couleurs choisies dans des
palettes par plan, sans anticrénelage ni flou ni fondu. Une graine fixe par élément : le même script redonne la
même image, et on corrige en changeant le code, jamais le PNG. Rendu en 10 s environ sur le PC de Raph.

Pour un vrai décor du jeu (pas un essai), la règle du projet tient : **planche de design d'abord**.

## Verdict de Raph (10 décembre) : ce qu'il faut garder tel quel
Détail dans `docs/decors.md`. Par ordre d'importance :
1. **L'eau au coucher du soleil de `foret_lac.py`** (section « lac ») : recette à reprendre **à l'identique**,
   c'est ce que Raph tient le plus à garder (« elle fait de beaux reflets »).
2. **Les arbres du fond** ombragés et tamisés dans la brume : « vraiment excellent ».
3. **Les arbres de premier plan** : précision à garder, mais pixels **un peu plus propres et simples**.
4. **Les buissons de devant** : « un peu bizarres », pas naturels : à reprendre (voir plus bas).

## Déroulé
1. **Ranger la référence** dans `art/decors/<sujet>/` (copie du fichier donné par Raph).
2. **L'analyser avant de dessiner** (`.claude/skills/atelier-decors/scripts/analyse.py <référence> <dossier>`) :
   palette réduite à ~28 couleurs avec leurs fréquences, couleurs relevées par colonnes tous les 10 px, et
   quatre zones agrandies ×3 à regarder (gauche, centre, droite, bas). Noter la composition en coordonnées
   de la référence, puis la convertir (× `S = 960 / largeur_ref`).
3. **Peindre du fond vers l'avant**, un plan par section du script : ciel → soleil et halos → nuages → rangées
   de sapins de la plus lointaine à la plus proche → eau (reflet) → îlots → buissons → troncs et feuillages
   du premier plan → touffes du bas.
4. **Comparer après chaque passe** : le script écrit `…-comparaison.png` (référence | rendu) ; pour juger,
   regarder surtout les **vues rapprochées par zone à ×2** (`scripts/comparer.py` du skill) : la vignette
   entière trompe.
   Quand l'œil hésite sur une couleur, relever les valeurs au pixel plutôt que deviner.
5. **Corriger par ordre d'importance** : valeurs (clair/sombre) et masses d'abord, formes ensuite, détails
   (liserés, ombres d'étages, texture) à la fin. Dire à Raph, à chaque passe, ce qui manque encore.

## Ce qui marche (et pourquoi)
- **Ciel en bandes** : 8 couleurs du plus sombre (haut) au plus clair (horizon), limites ondulées de ±2 px.
  Le soleil = un disque clair ; ses **halos** = mêmes bandes décalées de +1 et +2 crans dans deux cercles.
  Travailler en « niveau de bande » permet d'éclaircir ou assombrir n'importe quoi relativement au ciel.
- **Traits de nuages** : bande du ciel local assombrie de 3 crans, épaisse de 6 à 10 px, plusieurs traits
  empilés et décalés. Devant le soleil : une couleur beige rosé à part.
- **Nuages gonflés** : il leur faut **leur propre palette** (corps mauve, dessus crème sur 2-3 px, reflet sur
  1 px, dessous plus sombre), sinon ils se fondent dans le ciel. Forme : un socle large et plat, puis des
  bosses plus petites posées dessus, coins arrondis à la main (3-2-1-1 px).
- **Sapins** : enveloppe triangulaire découpée en étages en dents de scie (largeur qui repart à ~40 % à
  chaque étage), bords qui marchent au hasard de ±2 px, une pointe de 4 px. Largeur au pied ≈ 0,42 à 0,55 ×
  la hauteur : plus fin, ils ont l'air de cyprès.
- **Forêt dense** : des rangées serrées (pas plus petit que la largeur des arbres) et, sous chaque arbre, une
  **butte** de la même couleur pour qu'aucun ciel ne passe entre les pieds. Pas de rectangle : il se voit en
  bout de rangée.
- **Perspective aérienne** : chaque plan plus clair et moins contrasté vers le lointain, et encore plus clair
  près du soleil (couleur choisie selon la distance horizontale au soleil). **Brume au pied** : le bas de
  chaque silhouette prend la couleur du plan derrière, limite en marches irrégulières.
- **Volume des sapins moyens** : ombre sous chaque étage (haut de l'étage suivant, au centre) et **liseré
  clair du côté du soleil** (contre-jour).
- **Sapins squelettes** (fût fin, branches en biais qui tombent) dans la brume, au bord de l'eau.
- **Eau** : recopier la scène en miroir autour de la ligne de rive, décaler les rangées de ±2 px toutes les
  3 lignes, assombrir (≈ 0,76 × couleur + teinte d'eau) puis ramener à la palette de l'eau ; ajouter des tirets
  clairs, plus nombreux sous le soleil. Les îlots ont leur propre reflet en pointillés.
- **Premier plan très sombre** : c'est lui qui donne la profondeur. **Troncs presque noirs** (#16141c,
  #1c1922) avec seulement une **bande brun-rouge de 2 à 4 px du côté du soleil**, des taches d'écorce et
  quelques branches mortes ; leur côté gauche/droit éclairé dépend de leur position par rapport au soleil.
- **Aiguilles de premier plan** (`branchage`) : union de petites touffes hérissées + aiguilles qui pendent du
  bord bas, peinte presque noire, texture en petits traits gris-noir, et **lumière seulement en plaques
  irrégulières sur le dessus, du côté du soleil**. Pour un grand sapin : une silhouette sombre d'abord, puis
  des étages `branchage` par-dessus.
- **Buissons** : beaucoup de petites touffes posées du haut vers le bas ; teinte selon la profondeur
  (ocre éclairé en haut, puis olive, vert, presque noir), lumière sur 1-2 px du dessus de chaque touffe.

## Créer sans calquer (exemples d'ambiance, pas de référence)
La forêt a été restituée d'après une image ; un décor du jeu sera **inventé** à partir d'exemples. Démarche :
1. **Extraire des exemples des règles, pas des positions** : palette par plan, nombre de plans et leur valeur
   (clair/sombre), sens de la lumière, densité, rythme des silhouettes, style des nuages et feuillages.
2. **Écrire la composition soi-même, en mots puis en croquis de valeurs** : où est la lumière, ce qui encadre
   (masses sombres sur les côtés), où va l'œil (zone la plus claire et la plus contrastée), lignes d'horizon.
   Un croquis en 4-5 gris à 960×540 avant toute couleur, validé par Raph.
3. **Peindre avec les mêmes briques** (fonctions de `foret_lac.py`), en changeant les paramètres et les graines.
4. Sans image à comparer, **se comparer aux exemples par zone** (même plan, même valeur ?) et au croquis.
La qualité tient surtout aux règles ci-dessous (valeurs, perspective aérienne, premier plan sombre, lumière sur
le dessus) : elles restent vraies sans référence. Le risque est la composition, d'où le croquis validé d'abord.
Pour le jeu, penser aussi aux **plans séparés** (parallaxe : un PNG par plan, transparents) et aux **raccords**
(un fond qui défile doit pouvoir se répéter ou se prolonger).

### Ce que la scène inventée a appris (`riviere.py`, 3 passes)
- La composition se décide **en mots avant le code** : où est le soleil, où va l'œil (le plus clair et le plus
  contrasté : soleil + sa colonne de scintillement), ce qui encadre (masses sombres asymétriques), une diagonale
  (rivière en S). Inverser volontairement les choix de l'exemple (soleil à gauche et bas, cadre asymétrique,
  une branche qui entre au lieu d'un mur de troncs) suffit à faire une autre image.
- **`crete(profil)`** : sapins plantés le long d'un profil de colline + la colline pleine dessous. Une crête
  qui monte vers un bord donne tout de suite de la profondeur. Son remplissage ne doit **jamais** couvrir
  l'eau (`sol &= ~EAU_M`) ni descendre en aplat jusqu'en bas : aplats pâles visibles.
- **Eau de forme libre** : masque défini par ses bords gauche/droit interpolés selon y (+ petite ondulation).
  Reflet du ciel et du fond en miroir autour de l'horizon ; **plus on approche, plus sombre** (mélange vers
  une teinte d'eau sombre de 24 % à l'horizon à ~66 % en bas), sinon l'eau proche est un grand aplat pâle.
- **Colonne de scintillement** sous le soleil : tirets clairs (2 tons) tirés autour de l'axe du soleil,
  plus larges et plus longs vers le bas, seulement sur l'eau. C'est le point focal.
- Objets posés au bord de l'eau (îlot, sapins squelettes) : leur **reflet propre** = masque en miroir autour
  de leur pied, une ligne sur trois sautée.
- Le **haut d'une berge à droite de l'eau est au-dessus de l'eau** dans chaque colonne : buissons et terre se
  peignent entre le haut du talus et le bord de l'eau (`massif(..., fond=)`), pas vers le bas.
- **Grand sapin seul en une fois** : silhouette sombre, puis étages `branchage` de largeur croissante vers le
  bas, alternés gauche/droite et olive/ocre ; tronc visible seulement sous les étages.
- Petits détails qui donnent de la vie : 4-5 oiseaux en « v » de 2-3 px, un arbre mort penché à contre-jour.

### Pixels plus propres (demande de Raph, à essayer en priorité)
- **Buissons** : moins de touffes, plus grandes et plus simples ; formes de feuilles lisibles (frondes de
  fougère en arcs, touffes en éventail) plutôt que des amas de petits nuages ; lumière seulement sur la crête
  de la masse, pas sur chaque touffe ; 3 tons par masse au plus.
- **Feuillages de premier plan** : garder la silhouette hérissée, mais éviter les pixels isolés (nettoyer
  les pixels seuls d'une couleur entourés d'une autre), regrouper la texture en traits de 2-4 px alignés sur
  le sens des aiguilles, plaques de lumière moins nombreuses et plus nettes.
- Règle générale : un pixel isolé doit avoir une raison (reflet, étoile, tirets de l'eau). Sinon, le retirer.

## Pièges rencontrés (à ne pas refaire)
- Une seule forme à lobes pour un feuillage donne des **étoiles** ou des **bonsaïs** : toujours des amas de
  petites touffes, et des aiguilles qui dépassent.
- Feuillages et troncs trop clairs ou trop rouges : le premier plan perd sa profondeur. Assombrir d'abord.
- Lumière posée sur chaque touffe : tout scintille. La réserver au dessus de la masse.
- `np.roll` **reboucle** : le bord du haut de l'image devient un « dessus » éclairé (ligne claire en y = 0).
  Mettre `haut[0] = False` et `bas[-1] = False`.
- **Coupes nettes** : silhouette coupée à une hauteur fixe, remplissage sombre à bord vertical, butte
  rectangulaire. Toujours déchirer les limites (sinus de petite période, hasard).
- Tramage en damier et ligne pointillée sur la rive : à cette résolution, ça fait du bruit, pas de la matière.
- Couleur de nuage définie relativement au ciel (± 1 cran) : invisible.
- Lancer Python sans fichier (`python -`) bloque la commande : toujours un script, et `< /dev/null`.

## Pratique
- Lancer : `uv run --with pillow --with numpy python art/decors/<sujet>/<script>.py` (Python officiel du PC ;
  pas de Pillow installé en dehors de uv).
- Sorties : `<sujet>.png` (960×540), `<sujet>-comparaison.png`, et une copie dans `apercu-jeu/essais/`
  pour l'afficher dans Godot (étape pas encore faite pour la forêt : scène Sprite2D à 960×540, filtre « au
  plus proche », capture avec godot-ai `editor_screenshot` ou le contrôle de l'écran).
- Nombre de couleurs : ~60 pour une scène complète. La palette des décors n'est pas encore fixée (celle des
  personnages est de 20 couleurs) : à décider avec Raph avant les vrais décors.
- Une passe = changer peu de choses, regénérer, regarder la comparaison et les zooms, recommencer.
  Environ 10 passes ont suffi pour la forêt, 3 pour la scène inventée.
- **Raph préfère des essais courts** : il interrompt quand c'est assez bien pour juger. Montrer tôt, viser
  « assez bien pour décider », ne pas passer des heures sur un essai.
- Les fonctions sont pour l'instant recopiées de `foret_lac.py` dans chaque script ; pour les vrais décors,
  les sortir dans un module commun `art/decors/briques.py` (non fait).
