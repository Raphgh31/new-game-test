# Reprise : création des personnages (état au 4 décembre 2026)

À lire en premier par la conversation qui reprend le travail sur le héros et le peuple, avec la skill
`atelier-personnages` (`.claude/skills/`) : méthode, réglages, outils de vérification (`outils/`).
La bible graphique complète est dans `docs/personnages.md` ; l'univers dans `docs/univers.md`.

## Sources
- **Image de référence de Raph** : `art/personnages/reference/planche-reference.webp` (Silencieux, Graines, Ombres voilées, Éclats, le héros, variations d'âge, expressions, poses, ambiance). La consulter en gros plan avant toute décision : Raph veut qu'on s'en approche fidèlement (proportions, expressions, poses).
- **Planche de design des têtes** (4 décembre) : `art/personnages/reference/planche-concepts-tetes.webp` ; le 4e concept (tête fendue par une pousse) est à l'essai sur le héros.
- Planches produites : `art/personnages/planches/` (0, A à H4, C4 pétales, I animations, J et K le Sépale, L tête fendue, comparaison, salle d'essai, Steam Deck).
- Sprites : `art/personnages/sprites/` (cellules 96 × 96, pieds en 48, 93, `feuilles.json`).
- Tout se régénère : `cd art/personnages/outils && python3 planches.py` (Python, Pillow, NumPy). Ne jamais retoucher un PNG à la main.

## Décisions validées par Raph (ne pas y revenir sans lui)
- Image de jeu 960 × 540 ; héros 64 px (pétales compris) ; tuiles 16 px ; palette fermée de 20 couleurs.
- **Le héros** : tête-bulbe 22 × 22, couronne de pétales décolorés (crâne mat moucheté de doré, fondu autour des racines qui débordent sur le crâne, front clair resserré : option 6c, planche C4), yeux 6 × 8 assez bas, **rousseurs très discrètes**, col roulé (capuche jamais portée), cape brune croisée, tunique claire, médaillon doré.
- **Le peuple** : tête nue et pâle, comme les Silencieux et les variations d'âge (les capuches ont été abandonnées) ; **la silhouette de la tête distingue chacun** (ronde, goutte, flamme, pousses, mèche balayée, éclats, oignon, pointe tombante) ; un seul patron de manteau à col roulé ouvert devant. Huit individus types : 2 enfants, 2 adolescents, 2 adultes, 2 anciens.
- **Expressions** : jamais de bouche ni de sourcil, l'œil change de forme. Héros : 9 expressions reprises fidèlement du panneau de la référence (variante A, planche C2). Peuple : 12 expressions (planche C).
- **Pose de base** : tête tournée de **18°** (validée, ne plus y toucher), corps à 28°, jambes à 36°. Orientations : 18°, 45°, 90°, 135°, 172° (vers la droite ; retourner l'image pour la gauche). Gabarit : `outils/orientation.py`.
- **Jambes** : héros, adolescents, adultes et anciens : cuisse et genou 4 px, 3 px sous le genou, bout resserré à 2 px (petit pied) ; enfants : 3 px / 2 px et jambe visible plus courte (trapue). Légèrement triangulaires, sans genou saillant. En jeu : repos à 3 px (`repos_jeu`), animations à 5 / 4 px avec pied à 2 px (`LARG_JAMBE`).
- Adulte « oignon » : col ouvert en V, plus clair que la tête.

## Fait le 3 décembre 2026 : expressions du héros
- Les yeux du panneau « Expressions (yeux) » de la référence repris fidèlement sur le héros : **variante A retenue par Raph** (planche C2 ; B et C gardées pour mémoire). Neuf expressions : neutre, content, apaisé, inquiet, triste, curieux, surpris (« ! »), déterminé, émerveillé. Appliquées aux sprites (`heros_expressions`) et à la planche C. Détail dans `docs/personnages.md`.

## Fait le 3 décembre 2026 : animations de déplacement
- Repos, marche (8 images, 6 depuis), course (8, 6 depuis), saut en quatre temps (élan, décollage, montée, sommet, descente) en deux variantes (sur place, en mouvement), chute, réception, réception en courant, arrêt, demi-tour. Planche I ; aperçu jouable `apercu-jeu/` (Godot et web). Détail et points à juger en jouant : `docs/animations-heros.md`.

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

## État du héros en jeu (fin du 3 décembre)
- Toutes les animations à **45°** ; repos qui respire ; regard après 2,5 s puis toutes les 4,5 s.
- Marche **125 px/s**, cycle de 6 images (11,9 im./s) ; course **215 px/s**, 6 images (14,3 im./s) ; pas de glissade.
- Arrêt après la course, arrêt après la marche (plus doux), demi-tour, saut en cinq temps (sur place ou en
  mouvement), chute, réceptions. Au saut, la tunique couvre la cuisse levée (la jambe ne sort plus du ventre).
- Aperçu jouable : `apercu-jeu/` (Godot, `--demo` et `--journal`) et la page web publiée en artefact
  « Aperçu du Vagabond » (republier après chaque changement : voir la skill).
- Petits défauts connus, jugés acceptables : un pixel de tunique isolé possible sur la première image de la chute,
  pan lointain un peu long sur la troisième image de la réception. À revoir si Raph les remarque.

## Fait le 3 décembre 2026 (soir) : le Sépale mécanique, l'arme du héros
- Une fleur mécanique repliable : hampe, aiguille, nervures articulées, membranes. **Piste A « Corolle »** par
  défaut (planche J ; B et C gardées, `VARIANTE` dans `sepale.py`). Modèle calculé en 3D puis peint au pixel.
- Trois fonctions : **estoc** (deux coups enchaînés, en l'air, riposte, estoc plongeant), **parade** (normale,
  parfaite avec riposte), **planage** (prise d'air, inclinaison par deux ressorts amortis, colonne d'air).
- Les bras sortent de la cape pour ces animations ; dans les déplacements, l'arme est rangée dans le dos, sans
  toucher aux images validées. Garde : tenue B retenue (planche de variantes, `GARDES`).
- Planche K (toutes les animations), feuille `heros_sepale`, aperçu Godot (`sepale.gd`, `reglages_sepale.tres`,
  salle d'essai, `--demo-sepale`) et page web. Tout est dans `docs/sepale-mecanique.md`, avec ce qui reste
  imparfait.
- **À faire valider par Raph** : la piste A, la tenue de garde B, le port au dos, les sensations du planage.
- **Premier retour de Raph (« C'est excellent »)**, appliqué le même soir (`docs/sepale-mecanique.md`,
  section 11) : corolle ×1,5 en vol et ×1,3 en parade (nervures télescopiques, fermé inchangé) ; en vol, **le
  même parapluie que la parade**, pivoté (plus de fouillis au centre) ; **balancier** lent en vol (boucle de
  24 images, ~3 s) ; estocs différenciés (jab +66 px, fente +92 px) avec effets blancs ancrés sur la pointe
  et effets d'impact (étoile, gerbe, éclair, secousse, arrêt sur image plus long au coup fort). Zone de dégâts
  calée sur l'aiguille (`V` l'affiche). Cases de la feuille : 208 × 128.

## Fait le 4 décembre 2026 : la tête fendue par une pousse (à l'essai)
- Le 4e concept de la planche de design est **dans le jeu pour test** : crâne rond qui s'effile en deux petites
  cornes de part et d'autre d'une fente étroite, tige et deux feuilles qui en sortent ; mêmes yeux, mêmes
  expressions. Réglages : `STYLE_TETE` (`orientation.py`, `"6c"` pour revenir aux pétales) et `VARIANTE`
  (`tete_fendue.py`). Planche L ; détail, retours de Raph et variantes dans `docs/personnages.md`.
- Deux retours de Raph appliqués le jour même : fente plus étroite et pics penchés vers elle, 1 px plus hauts ;
  puis « mix entre corne et fente » (référence : Hornet de Silksong, en bien plus court) → variante A.
- Hauteur : 72 px feuilles comprises au lieu de 64 → Raph a tranché : tête h1 **sans plante** et corps plus compact
  (voir « Prochaine tâche »). La tête fendue n'est pas encore validée comme design définitif (les pétales restent à
  une ligne).

## PROCHAINE TÂCHE (demandée par Raph le 4 décembre, pas encore faite)
Raph : « retrouve la version H1F10 corner R3,6 H 7.5 raccord 3.5 et mets-la dans le jeu. Pour remédier au problème
de taille, supprime la plante qui sort de la tête du personnage et baisse un peu le personnage, notamment au niveau
de ses jambes que tu peux faire un peu plus courtes et au niveau de son corps et de sa tunique que tu peux un peu
plus compacter, car là il est un peu trop grand et fin, ce qui le rend un peu moins mignon et agréable à jouer.
Prends ton temps pour bien remédier à ces problèmes et faire cela bien. »

**Déjà fait (préparation, rien n'a changé en jeu)** :
- la tête h1 existe : `tete_fendue.VARIANTES["h1"]` (sans plante) et `"h1_pousse"` (avec). L'étiquette du balayage
  disait « H 7.5 » mais la valeur réelle était `pic_h=7.0` ; les cornes culminent à 15 px au-dessus du centre de la tête ;
- réglage `pousse` (`False` = ni tige ni feuilles), respecté par `orientation.crane_fendu`. Gros plan :
  `cd /tmp/verif/fendue && python3 zoom.py sortie.png h1 18,45,90` (scripts de brouillon, à recréer s'ils ont disparu).

**À faire** :
1. `VARIANTE = "h1"` dans `tete_fendue.py` (garder A et les autres). Vérifier le fond de la fente sans la tige : il
   reste un ou deux pixels brun / or au fond (c'est la paroi de la fente, `brun_cl` au fond) ; juger si c'est joli.
2. Compacter le corps, **variantes d'abord** (2 ou 3 niveaux côte à côte, gros plan ×8 sur fond clair + taille réelle,
   aux angles 18 / 45 / 90 et sur les images de jeu : repos, regard, marche, course, saut, chute, Sépale en garde,
   estoc, planage). Piste : deux facteurs centralisés dans `mouvement.py` :
   - `KL` (jambes) : `CUISSE`, `MOLLET` × KL, `HANCHE_Y = SOL − 16·KL` ; mettre aussi à l'échelle `fy` des pieds et les
     genoux explicites, **jamais la foulée `fx`** (sinon les pieds glissent) ;
   - `KY` (buste, tunique, cape) : les y relatifs au col dans `rel()`, la longueur et l'ourlet de la cape (`L=24+long`,
     points du dos et de l'avant), la tunique, les plis, `col(... epaules=(ny, ny+24·KY))`, le médaillon ;
     `COU_y = HANCHE_Y − 17·KY`, la tête reste à `COU − 12` ;
   - éventuellement `KX` un peu plus large pour une silhouette plus trapue (**pas de ventre**, cape jamais trouée) ;
   - bras et mains restent relatifs au col (les poses du Sépale sont réglées près de la tête : les revérifier) ;
   - reporter les mêmes valeurs dans `orientation.HEROS` (`hy`, `epaules`, `bas_vetement`) et ses jambes (`SOL`,
     `une_jambe`), qui dessinent les poses « vue » (repos, regard) et les planches ;
   - la classe `cellule` de `mouvement.py` recopie `SOL=93`, `COU=(48, 60)`, `HANCHE_Y=77` en dur : les dériver des
     constantes ;
   - Godot : forme de collision et décalage du sprite (`apercu-jeu/heros.gd`, scène du héros) et leur **copie dans
     `apercu-jeu/web/index.html`** si la hauteur change.
   Ordre de grandeur : aujourd'hui, tête h1 sans plante = 61 px ; KL = KY = 0,85 ≈ 56 px.
3. Appliquer la variante choisie partout, `python3 planches.py` (20 couleurs sur 20), puis les vérifications
   habituelles (skill `atelier-personnages`) : import Godot, `outils/journal.sh`, démonstration du Sépale sans erreur,
   film + images clés, `test_web.js`.
4. Documents : nouvelle hauteur du héros (CLAUDE.md « Héros : 64 px » à corriger **si Raph valide**),
   `docs/personnages.md` (h1, plante retirée), ce fichier. Commit, push, republier « Aperçu du Vagabond ».
   Envoyer à Raph les planches et les vidéos avant / après ; dire ce qui reste imparfait.

## Outils (depuis le 3 décembre)
- Skill `atelier-personnages` : règles, où sont les réglages, boucle de travail, pièges connus.
- `outils/` : `comparer.py` (variantes côte à côte), `pixels.py` (relevé au pixel), `animer.py` (vidéo à la vitesse
  du jeu), `journal.sh`, `film.sh` + `images_cles.py` (Godot), `test_web.js` (page web, mobile).

## En suspens (Raph a demandé de ne pas s'en occuper pour l'instant)
- Poses d'action : accroupi, assis, éblouir (planches A et E). (Attaque, parade et vol plané : faits avec le Sépale.) Elles utilisent encore l'ancien dessin du héros (`heros.py`, `poses.py`) : **à refaire sur le gabarit `orientation.py`** quand on les reprendra, en s'appuyant sur la rangée « Poses et animations » de la référence (tête portée en avant, cape qui flotte derrière comme un drapeau, jambes fléchies ; accroupi en dôme ; allongé).
- Steam Deck (1280 × 800) : bandes ou zoom de caméra, à trancher dans Godot.
- Valeurs des décors : les manteaux pierre se perdent sur un mur gris moyen.

## Comment travailler avec Raph sur ce sujet (retours de cette conversation)
- Toujours **comparer à la référence en gros plan** avant de proposer ; il préfère une reconstruction fidèle à une interprétation libre.
- Proposer **plusieurs variantes côte à côte** sur une planche (avec gros plan ×8 sur fond clair et taille réelle), puis appliquer partout celle qu'il choisit.
- Il veut des réglages fins (quelques degrés, un pixel) : garder les paramètres centralisés (`ANGLE_FACE`, `ANGLE_CORPS`, `ANGLE_JAMBES`, `STYLE_JAMBES`, palette).
- Un « demi-pixel » ne se fait pas proprement sur la grille : le dire tout de suite, montrer l'alternative.
- Faire attention au vocabulaire des vues : « face » = la pose de base (18°), « trois-quarts » = 45°.
- Il réagit sur des images : lui **envoyer les planches et vidéos** (avant / après, variantes) à chaque étape, et
  dire ce qui reste imparfait.
- **Proportions sacrées** : pas de ventre, cape jamais trouée, silhouette inchangée quand on change d'angle.
- **Lisibilité avant tout** : animations pas trop rapides à lire, mais vitesse cohérente (pas de glissade) ; il ne
  veut pas un héros aussi rapide que le Knight de Hollow Knight.
- Il apprécie les petites animations de transition (arrêt où la cape continue, regard au repos) : elles rendent le
  personnage naturel.

## Pistes pour la suite
1. Jouer l'aperçu (Godot sur le PC, ou la page web) et finir de régler les sensations : saut (hauteur, portée avec
   les nouvelles vitesses), accélérations ; puis les animations qui en dépendent.
2. Le Sépale : faire juger la piste, la garde et le planage en jouant ; décider de son lien avec l'ombrelle du père
   (`docs/univers.md`). Poses accroupi, assis, allongé sur le gabarit d'orientation, d'après la rangée « Poses et
   animations » de la référence.
3. Le peuple : passer les huit individus types sur le même niveau de finition que le héros (tête, peau, jambes).
4. Animations restantes du héros : atterrissage dur, glissade contre un mur, dégâts, mort, interaction.
