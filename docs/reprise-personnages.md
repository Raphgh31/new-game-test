# Reprise : création des personnages (état au 9 décembre 2026)

À lire en premier par la conversation qui reprend le travail sur le héros et le peuple, avec la skill
`atelier-personnages` (`.claude/skills/`) : méthode, réglages, outils de vérification (`outils/`).
La bible graphique complète est dans `docs/personnages.md` ; l'univers dans `docs/univers.md`.

## Prochaine tâche (à lire en premier)
État au 6 décembre au soir : le héros porte sa capuche dans toutes les animations (déplacements et Sépale), cou fin,
55 px ; validé dans Godot et sur la page web (« Aperçu du Vagabond »). Raph doit encore juger la capuche en jouant.
**Dernier ajout (6 décembre, nuit)** : arme fermée en fuseau lisse, rangée plus près du dos ; trois coups d'après sa
planche (fente éclair, balayage en troisième coup, attaque plongeante) → `docs/sepale-mecanique.md` § 13, puis son
retour du soir (§ 14) : jab réduit à la lame seule, plongeante = estoc en redescente, aiguille qui ne traverse
jamais le sol, onde de choc à l'impact, temps de souffle après le balayage ; puis (§ 15) jab au corps engagé et
sans effet lumineux, enchaînement de garde en garde (nouvel état `rangement`), estoc aérien plié. À lui faire juger
en jouant (`attente_combo`, `temps_rangement`, impact de la plongeante, arc du balayage).
**7 décembre** : déplacements ×1,15 (animations et cadence inchangées), saut de 93 px, jeu à la manette (DualSense),
plongeante tolérante (bas + saut, ou bas + estoc, dans n'importe quel ordre en l'air) et **toujours en diagonale raide**
(25°, du côté du regard ou du joystick) → `docs/sepale-mecanique.md` § 16. Manette confirmée par Raph sur le site.
**Site provisoire « The Sun Shadow »** : https://raphgh31.github.io/new-game-test/ (depuis le 9 décembre, le Hameau des Ronces exporté de Godot à la place de l'écran de jeu de la salle grise ; construit par
`outils/site.py`, publié par `.github/workflows/site.yml` **depuis `main` seulement** : fusionner la PR pour mettre en
ligne). L'artefact « Aperçu du Vagabond » reste l'atelier (la manette n'y marche pas).
**7 décembre (soir) : locomotion** → `docs/locomotion.md`. Audit, deux machines d'états (locomotion :
sol · air · mur · ruée ; arme : `sepale.gd`, qui prime), réglages centralisés (`apercu-jeu/reglages_heros.tres`,
copie `RH` dans la page web), coyote, tampon de saut, sommet suspendu, chute rapide, réception lourde, élan gardé en
l'air, correction des coins, glissade et saut muraux, ruée (E, L1), poussière et traînée. Marche, course, coups,
parade et planage inchangés (démo comparée image par image). **La glissade et la ruée tiennent une image
provisoire** : leurs poses sont à dessiner (liste et ordre : `docs/locomotion.md` § 5). Tests :
`outils/test_locomotion.gd`, `outils/test_locomotion_web.js`.
**7 décembre (retour de Raph sur le site)** → `docs/locomotion.md` § 10 et `docs/sepale-mecanique.md` § 17 :
ruée et saut mural sont des capacités de départ, L1 convient ; ruée à 470 px/s, **poses de la ruée** (plus basse)
et **de la glissade murale** (cape tirée vers le haut contre la paroi) dessinées ; glissade limitée à 2,5 s (les
mains cèdent, il lâche) ; **un seul saut mural** avant de retoucher le sol ; réception lourde plus marquée (onde au
sol, poussière) et réception normale sans effet, comme avant ; **enchaînement jab → balayage** (fente du milieu
retirée), jab et balayage plus longs.
**7 décembre (fin)** → `docs/sepale-mecanique.md` § 17 (fin) et `docs/animations-heros.md` (dernière section) :
fuseau du Sépale fermé plus doux ; **arme au dos** : une seule règle pour toutes les poses (`anim_sepale.angle_dos` :
-36° et reculée de 4 px buste droit, course à -33°), allonge -12 ; **réception lourde** avec nuages de poussière ;
**plongeante sans aucune lueur**, impact joué par la salle (ondes, nuages, cailloux, fissures) ; **page web** : salle
de démonstration propre (escalier jusqu'au promontoire, colonne d'air lisible, deux vrais murs ; sans mannequin ni
lance-graines, que la salle Godot garde). Tout est sur la PR n° 8 (branche `site-web/charming-goodall-viidz9`) et dans
l'artefact.
**8 et 9 décembre : nouvelle arme, la lance aux sépales** (d'après `art/personnages/reference/sepale-lance-reference.jpg`,
pour ne plus ressembler à l'aiguillon de Hollow Knight) : lance des coups, bouton au dos (2 px plus près du dos, haut
affiné), **vrai mécanisme d'ouverture** (déverrouillage des sépales, petits bras, nervures, toile) visible en jeu
(parade 0,20 s, déploiement 0,27 s), fermeture de parade horizontale (0,16 s) ; bout de pied sous l'accroupi
→ `docs/sepale-mecanique.md` § 18 et `docs/locomotion.md` § 12.
**9 décembre : PR n° 8 et n° 11 fusionnées dans `main` à la demande de Raph** : le site montre cette version.
À faire ensuite, dans l'ordre que Raph choisira :
0. Juger en jouant la nouvelle arme (ouverture, fermeture, repos au dos) ; bruitages du mécanisme à imaginer.
   **8 décembre : accroupi** (bas tenu au sol, 0,5 × la marche, passe sous 2 tuiles ; version « carapace »
   choisie par Raph, relevée d'un pixel ; `docs/locomotion.md` § 12) : à juger en jouant.
   **8 décembre : réception lourde dessinée** (la réception normale pliée de 2 px de plus, choix de Raph après trois
   variantes ; `docs/locomotion.md` § 11) : à juger en jouant. Ensuite : le saut mural dessiné ; la même salle propre dans Godot s'il
   le veut ; remettre une cible et des graines quand il le demandera.
1. Recueillir son avis en jouant : `attente_combo`, `temps_rangement`, pente de la plongeante (`PLONGE_BIAIS`,
   `pente_plonge`), hauteur et durée du saut, capuche en mouvement (pointe : `capuche.POINTES` ; yeux ; cou).
2. Défauts connus : l'étincelle de touche de la salle apparaît encore sur le jab ; pieds qui glissent un peu
   (cadence gardée, vitesse ×1,15) ; plongeante perchée sur un rebord plus haut ou au bord du vide sans glissade ;
   l'aiguille peut entrer dans un mur. Pas encore essayé avec une vraie DualSense dans Godot sur PC.
3. Écrire à la main les états de la pointe pour les animations du Sépale (aujourd'hui une règle automatique,
   `capuche._auto`), en les regardant à la vitesse du jeu (`outils/animer.py`).
4. Redessiner la capuche de face (18°) et de dos (135°, 172°) : pour l'instant la grille de 45°, pointe toujours à
   gauche (planches seulement, rien en jeu).
5. Puis les « Pistes pour la suite » plus bas (sensations de jeu, peuple, animations restantes).
Vérifier tout changement : `python3 outils/cou_vide.py` (aucun vide entre la capuche et le corps), planches 20/20, `outils/journal.sh`, démo du Sépale, `outils/test_web.js`, `outils/test_plongeante_web.js`, manette (`outils/test_manette.gd`, `outils/test_manette_web.js`), `python3 outils/site.py /tmp/site`, film avant / après.

## Sources
- **Image de référence de Raph** : `art/personnages/reference/planche-reference.webp` (Silencieux, Graines, Ombres voilées, Éclats, le héros, variations d'âge, expressions, poses, ambiance). La consulter en gros plan avant toute décision : Raph veut qu'on s'en approche fidèlement (proportions, expressions, poses).
- **Planche des huit capuches** (6 décembre) : `art/personnages/reference/planche-concepts-capuches.webp` ; le concept **le plus à gauche** est celui du héros (capuche portée, en jeu).
- **Planche de design des têtes** (4 décembre) : `art/personnages/reference/planche-concepts-tetes.webp` ; le 4e concept (tête fendue par une pousse) est à l'essai sur le héros.
- Planches produites : `art/personnages/planches/` (0, A à H4, C4 pétales, I animations, J et K le Sépale, L tête fendue, comparaison, salle d'essai, Steam Deck).
- Sprites : `art/personnages/sprites/` (cellules 96 × 96, pieds en 48, 93, `feuilles.json`).
- Tout se régénère : `cd art/personnages/outils && python3 planches.py` (Python, Pillow, NumPy). Ne jamais retoucher un PNG à la main.

## Décisions validées par Raph (ne pas y revenir sans lui)
- Image de jeu 960 × 540 ; héros **55 px** (capuche comprise, depuis le 6 décembre ; 64 px avant) ; tuiles 16 px ; palette fermée de 20 couleurs.
- **Le héros, depuis le 6 décembre** : **capuche portée** à la place de la tête (concept de gauche de la planche des capuches ; `outils/capuche.py`), deux petits yeux crème 2 × 3 dans l'ouverture sombre, **cou fin** (col fin de 11 px, épaules de la cape resserrées à 12 px), corps tassé (`corps.py`), cape brune, tunique claire, médaillon doré. Ce qui suit décrit la tête d'avant, gardée à une ligne (`STYLE_TETE`).
- **Le héros (avant la capuche)** : tête-bulbe 22 × 22, couronne de pétales décolorés (crâne mat moucheté de doré, fondu autour des racines qui débordent sur le crâne, front clair resserré : option 6c, planche C4), yeux 6 × 8 assez bas, **rousseurs très discrètes**, col roulé (capuche jamais portée), cape brune croisée, tunique claire, médaillon doré.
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
- Marche **125 px/s**, cycle de 6 images (11,9 im./s ; 13,6 depuis le corps tassé du 6 décembre) ; course **215 px/s**,
  6 images (14,3 im./s, inchangé) ; pas de glissade.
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
  calée sur l'aiguille (`V` l'affiche). Cases de la feuille : 208 × 128 (208 × 152 depuis le 6 décembre).

## Fait le 4 décembre 2026 : la tête fendue par une pousse (à l'essai)
- Le 4e concept de la planche de design est **dans le jeu pour test** : crâne rond qui s'effile en deux petites
  cornes de part et d'autre d'une fente étroite, tige et deux feuilles qui en sortent ; mêmes yeux, mêmes
  expressions. Réglages : `STYLE_TETE` (`orientation.py`, `"6c"` pour revenir aux pétales) et `VARIANTE`
  (`tete_fendue.py`). Planche L ; détail, retours de Raph et variantes dans `docs/personnages.md`.
- Deux retours de Raph appliqués le jour même : fente plus étroite et pics penchés vers elle, 1 px plus hauts ;
  puis « mix entre corne et fente » (référence : Hornet de Silksong, en bien plus court) → variante A.
- Hauteur : 72 px feuilles comprises au lieu de 64 → Raph a tranché : tête h1 **sans plante** et corps plus compact
  (fait le 6 décembre, voir plus bas). La tête fendue n'est pas encore validée comme design définitif (les pétales restent à
  une ligne).

## Fait le 6 décembre 2026 : tête h1 sans plante, corps tassé (demande de Raph du 4)
Raph : « retrouve la version H1F10 corner R3,6 H 7.5 raccord 3.5 et mets-la dans le jeu. Pour remédier au problème
de taille, supprime la plante […] et baisse un peu le personnage, notamment au niveau de ses jambes […] et de son corps
et de sa tunique […] car là il est un peu trop grand et fin, ce qui le rend un peu moins mignon et agréable à jouer. »
- **Tête** : `tete_fendue.VARIANTE = "h1"`, sans tige ni feuilles. Sans la tige, le fond doré de la fente faisait une
  traînée sur le front (« fissure ») : la paroi prend les tons de la peau (`paroi="peau"`). Variantes gardées : `h1_or`,
  `h1_f7`, `h1_pousse`, `A` et les autres (`docs/personnages.md`).
- **Corps** : réglage centralisé dans `art/personnages/outils/corps.py` : `KL` jambes, `KY` buste, `KX` largeur,
  `KF` foulée de marche, `KF_COURSE` foulée de course. Variantes montrées à Raph (léger 59 px, moyen 57 px, fort 54 px) ; **retenu : un entre-deux entre moyen
  et fort**, `KL = 0,75`, `KY = 0,78`, `KF = 0,875` → **55 px** au lieu de 63 (contour compris). Le col descend de 8 px.
- **Foulée de marche** : avec la même foulée, les jambes courtes s'écartaient presque à l'horizontale ; elle est
  raccourcie (`KF` ×0,875) et le jeu avance l'image d'autant plus souvent : 9,19 px par image (13,6 images/s au lieu de
  11,9), **même vitesse (125 px/s), sans glissade**. La course garde sa foulée (`KF_COURSE = 1`, jambes en l'air :
  l'écart se voit moins) et sa lecture à 14,3 images/s (essai à 0,875 : 16,4 images/s, plus vite que demandé).
- **Sépale** : estocs et planage inchangés par rapport à la tête ; en parade, la main armée garde sa hauteur au-dessus
  du sol (`arme_au_sol`) sinon la corolle passait sous le sol ; l'arme portée dans le dos suit le buste tassé.
- **Jeu** (Godot et page web) : boîte de collision 18 × 37 (18 × 45 avant), zone de dégâts de l'estoc 8 px plus bas
  (calée sur l'aiguille), milieu du corps pour la colonne d'air à −18, repère de taille de la salle à 55 px.
- Vérifié : feuilles identiques au pixel près avec tous les facteurs à 1 (avant de régler), 20 couleurs sur 20,
  import Godot, démonstrations (déplacements et Sépale : l'estoc touche le mannequin, la parade arrête les graines),
  film et images clés, `test_web.js` (états, aucune erreur, 390 px).
- **Reste imparfait** : la marche se lit un peu plus vite (13,6 images/s) ; les jambes tendues du pas s'étirent un peu
  plus qu'avant (≈ 3 %) ; en garde, la main qui tient l'arme est à hauteur du menton ; `KX` (cape plus large) n'a pas
  été essayé. À juger en jouant.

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

## Fait le 6 décembre 2026 (soir) : la capuche portée remplace la tête
Demande de Raph : remplacer toute la tête par une capuche, en reprenant le concept le plus à gauche de sa planche de
huit capuches (`art/personnages/reference/planche-concepts-capuches.webp`).
- **Dessin** (`outils/capuche.py`) : la capuche à 45° est une grille écrite à la main, calquée pixel par pixel sur le
  concept ramené à la grille du jeu (≈ 1 px du jeu pour 4 px de l'image). Palette du héros seulement : brun clair et
  brun dehors, brun foncé pour les ombres et le dessous de la pointe, beige et taupe pour le dessus de la pointe et le
  bord de l'ouverture, noir dans l'ouverture, yeux crème de 2 × 3 px. La pointe est un peu moins longue que sur le concept.
- **Axe** (retour de Raph) : posée d'abord trop en avant (« comme coupée et décalée »), elle est reculée de 5 px : les
  yeux sont au-dessus du fermoir, comme sur la référence, et la capuche déborde vers l'arrière. Abaissée de 2 px, elle
  repose sur les épaules ; le héros garde ses 55 px.
- **Cou fin, tête détachée** (retours de Raph : le « gros rondin » épaississait le cou ; sans col, du vide entre la
  tête et le corps ; puis des pixels qui dépassaient de chaque côté du col et la capuche qui « pendait » derrière
  dans la course) : `orientation.col_fin`, une bande droite de 12 px (rien ne dépasse à gauche ni à droite) qui
  remonte sous la capuche et descend jusqu'au haut de la cape (jamais de vide dans l'axe du cou, `outils/cou_vide.py`
  sur les 478 images), aux quatre coins arrondis (`COINS_COL`) ; **le cou montre 2 rangées au plus**, au repos aussi (le
  haut de la cape y descend d'un pixel) (`COU_MAX`) : quand la tête se soulève et que
  la cape est basse (marche), la capuche descend d'autant (« longueur » du col = largeur du cou, sa « largeur » =
  longueur du cou, vocabulaire de Raph) ; le bas de la capuche se resserre (le menton rentre, deux dernières
  rangées) ; sous la capuche, les épaules de la cape des poses de face passent de 17 à 12 px (`heros_tasse`) et la
  cape s'évase ensuite. Le comblement des creux sous la capuche par de l'ombre a été retiré : il faisait un pan
  sombre qui pendait derrière le col. Comme sur la référence, la capuche est plus large que le cou.
- **La pointe vit** : états entiers (arrière −1 à 3 px, soulevée ou abaissée d'un pixel), choisis image par image dans
  `capuche.POINTES` (repos, regard, marche, course, saut, chute, réception, arrêts, demi-tour, planage) ; les autres
  animations du Sépale suivent une règle automatique (retard d'une image sur le buste). Jamais plus d'un pixel d'une
  image à l'autre en hauteur ; les boucles se referment.
- **Regard et expressions** : la capuche ne bouge que d'un pixel ; les yeux glissent dans l'ouverture (ciel, sol,
  vers nous) et changent de forme (fermés : un trait ; émerveillés : une rangée de plus). Ils ne mordent jamais sur le bord.
- **Autres angles** (planches seulement) : 18° et 25 à 35° gardent la grille de 45° (yeux recentrés) ; 90° a une
  fente et un œil ; de dos, plus d'ouverture. À redessiner si l'on s'en sert en jeu (le dos garde la pointe à gauche).
- Retour en arrière : `STYLE_TETE = "fendue"` (`orientation.py`) rend la tête fendue et le col roulé.
- Originaux d'avant la capuche : commit 2da7e3b.

## Fait le 6 décembre 2026 (nuit) : même carrure au repos et en mouvement
Retour de Raph : en animation, les épaules étaient larges et bombées ; au repos, fines et plaquées au corps ; au
passage au repos, « le changement de dimension des épaules et du buste se voit beaucoup trop ». Il veut un
entre-deux appliqué à toutes les animations, « beau, pertinent, pas trop lourd », mignon et pas trop fin.
- Mesure (largeur de la silhouette rangée par rangée sous le cou) : repos 14 14 16 16 17 17 19 19 20 ; arrêt
  18 19 19 23 24 25 26 26 27. La cape des animations s'évasait d'un coup sous le col (patron de profil : épaules à
  −8 / +7 puis bosse à −10), celle du repos partait de 12 px et s'évasait lentement.
- **Retenu : variante C « milieu »** (planche de quatre variantes : avant, B léger, C milieu, D trapu) :
  - en mouvement, `mouvement.EPAULE_RENTRE = (2, 2)` : les points du haut de la cape (dos, devant, tunique)
    rentrent de 2 px vers le cou, effet effacé sur `EPAULE_FONDU = 18` px ; plus de bosse d'épaule ;
  - au repos et au regard, `orientation.EPAULES_CAPUCHE = 14` (12 avant), `EVASE_CAPUCHE = 0,7` (0,85 : les
    épaules s'arrondissent plus vite sous le cou), `BAS_CAPUCHE = 29` (27 : le buste rejoint celui du mouvement) ;
  - `OUVERTURE_CAPUCHE = 5` : l'ouverture en V commence sous le haut du médaillon (sinon deux pointes de tunique
    claire dépassaient au-dessus avec les épaules élargies).
  - Résultat : repos 15 16 16 18 19 21 21 23 23 24 ; arrêt après la marche 14 14 15 17 20 21 22 23 24 25 ;
    réception 14 16 17 18 20 21 22 22 23 23. B était trop timide (la bosse restait), D rendait le repos plus
    large que le mouvement.
- Vérifié : 20 couleurs sur 20, `cou_vide.py` (0 sur 478), journal Godot et démo du Sépale sans erreur,
  `test_web.js` (0 erreur, 390 px), film avant / après. Pour revenir en arrière : `EPAULE_RENTRE = (0, 0)` et
  12 / 0,85 / 27 / 4 dans `orientation.py`.
- Reste imparfait : le bas de la cape de l'arrêt reste plus ample que celui du repos (c'est le tissu qui retombe,
  pas les épaules) ; en garde du Sépale, la manche sort de la cape un pixel plus tôt à l'avant.
  Raph : le bas de la cape « n'est pas trop visible en jeu », on le laisse.

## Fait le 6 décembre 2026 (nuit, suite) : fins d'animation = repos, capuche moins large
Retours de Raph : « il faut que chaque fin d'animation soit quasiment identique à la position de repos ».
- **Plis** : deux traits sombres sur la cape en mouvement, un seul au milieu au repos ; au passage au repos, « ces 2
  traits disparaissent pour en faire apparaître un […] ça fait un peu mal aux yeux ». Variantes : A, les deux plis
  des animations aussi au repos ; B, un seul pli partout (`mouvement.PLIS = "un"`). **Retenu : A**
  (`orientation.PLIS_CAPUCHE`, traits imposés depuis le haut de la cape) : les animations validées ne changent pas
  et la cape garde du mouvement.
- **Médaillon** : au repos, 2 px plus bas qu'en mouvement ; remonté (`MEDAILLON_CAPUCHE = (1, 4)`, (0, 6) avant).
- **Cape du repos décalée d'un pixel vers l'arrière** (`DX_CAPUCHE = −1`), comme celle de la fin des animations.
  Haut du corps (au-dessus de l'ourlet) : 95 pixels différents entre la fin de l'arrêt et le repos au lieu de 128
  (150 → 92 pour la réception). Restent : les jambes du repos (3 px, décision validée), l'ourlet un pixel plus bas et
  le haut de l'épaule d'un pixel plus large au repos.
- **Capuche moins large** (« légèrement trop large par rapport à sa hauteur […] un peu aplatie ») : derrière le
  crâne, à hauteur des yeux et devant les yeux. `capuche.RETRAITS` (pixels retirés par rangée, derrière / devant,
  bords gardés, yeux et bas inchangés), `capuche.LARGEUR` : large (avant), léger (1 px), **moyen (retenu, 2 px de
  chaque côté au plus large : 25 px au lieu de 29)**, fort (3 px : les yeux touchent presque le bord de
  l'ouverture). La grille d'origine reste écrite à la main (`GRILLE_45_LARGE`) ; 90° et dos suivent.
- Vérifié : 20 couleurs sur 20, `cou_vide.py` 0 / 478, journal Godot, démo du Sépale, `test_web.js`, film.

## Fait le 6 décembre 2026 (nuit, fin) : arme simplifiée, trois coups de la planche de combat
Détail, réglages et ce qui reste imparfait : `docs/sepale-mecanique.md` § 13. Référence :
`art/personnages/reference/planche-animations-combat.webp` (lignes 1, 3 et 6 seulement).
- Arme fermée : fuseau lisse sans stries (`sepale.FERME_STYLE`, `FUSEAU = "fin"`), au dos variante C « collé ».
- Fente éclair (deuxième coup), balayage horizontal (troisième coup, nouvel effet d'arc), attaque plongeante
  (bas + estoc) ; chaque coup finit sur la pose de repos, arme au dos.
- La feuille du Sépale passe à des cases de 208 × 152 ; après une régénération, lancer
  `godot --headless --path apercu-jeu --import` avant un film (sinon Godot montre l'ancienne feuille).
