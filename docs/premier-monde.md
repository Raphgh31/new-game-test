# Le premier monde : la gorge

*Ouvert le 10 décembre 2026. Conception d'abord : on fixe les décisions, puis une planche d'ambiance, puis un seul
petit morceau à la fois (salle grise, puis habillée), montré à Raph et validé avant le suivant. Jamais une région
entière d'un coup (le « Hameau des Ronces », 30 salles d'un coup, a été retiré le 9 décembre).*

## Décisions de Raph (10 décembre)
| Question | Décision |
|---|---|
| Région qui ouvre le jeu | **Une gorge creusée par une rivière**, qui descend vers les profondeurs : verticalité, falaises, cascades |
| Qui a élevé le héros | **Une grande créature, lente et ancienne, avec une petite colonie qui vit sur son dos** : un foyer qui se déplace |
| Lumière | **La journée passe en descendant**, une heure fixe par zone : le haut de la gorge au matin, le milieu à midi, le fond au soir |
| Capacités au départ | **Le Sépale est à gagner** : on commence sans arme, donc sans estoc, parade ni planage |
| Comment on obtient le Sépale | **La grande créature le gardait** depuis la naissance du héros et le lui remet (ou le laisse en partant) |
| Dangers | **Les deux, en crescendo** : le décor seul au début, sans arme (courant, chutes, pierres, vent) ; la faune hostile une fois le Sépale obtenu ; un gardien à la fin |

## Ce qui en découle (à confirmer)
- **Ordre de la région** : matin en haut, sans arme, on apprend à se déplacer (saut, mur, ruée ?) ; à midi, la
  remise du Sépale ; le soir au fond, les combats, le gardien, puis l'entrée vers le monde souterrain.
- **Palette** : trois lumières à peindre (matin, midi, soir). Le soir peut reprendre l'eau et les arbres dans la
  brume des essais de `foret_lac.py` (à garder absolument, `docs/decors.md`).
- **Planche d'ambiance** proposée : trois paysages courts de la gorge, un par heure, avec la méthode
  `atelier-decors` (composition en mots, croquis de valeurs validé, puis couleur).

## Le lieu de départ : la cabane au bord de la gorge (10 décembre, première ébauche jouable)
Demande de Raph : partir de sa référence (`art/decors/depart/reference.webp`, image générée par IA : la cabane du
héros à gauche, la gorge, le pont, le château au loin), la rendre un peu moins artificielle mais la garder telle
quelle dans l'idée, et en faire le tout début du jeu, **jouable**, avec une parallaxe qui donne de la profondeur. Le
héros ne marche que sur le **tracé** : le perron, ses petites marches, le chemin, le petit pont, le rebord de droite.

- **Heure** : on lit le ciel rose et violet comme l'**aube** (le haut de la gorge est au matin : décision ci-dessus).
- **Un seul écran** (960 × 540), exactement le cadrage de la référence ; pas de caméra. Départ devant la porte, sur le
  perron ; mur à gauche (la barrière) et à droite (le tronc du grand arbre, x 918). La suite à droite composée le
  10 décembre (1200 px, caméra qui suit) a été **retirée** à la demande de Raph (« oublie la partie après l'arbre »).
- **Trois plans nets**, chaque objet entier dans le sien (retour de Raph du soir : des morceaux du château passaient
  au dernier plan ; « le château et les montagnes, c'est le second plan ; tout devant, c'est le premier plan, ça ne
  bouge pas ; les arbres entre bougent un peu ») :
  - **fond** : ciel, montagne, château, colline, brume ; décalé de **±10 px** selon la place du héros ;
  - **milieu** : sapins, forêt sombre derrière la cabane, fond de la gorge ; **±5 px** ;
  - **premier plan** : cabane, sol, chemin, pont, rebord, barrière, réverbère, les deux grands arbres ; **fixe** ;
  - et, fixes aussi, les hautes fleurs de droite, dessinées devant le héros.
  Le décalage suit le héros en douceur ; il va à droite, le lointain glisse un peu avec lui. « Pas flagrant ».
- **Allégée** (Raph : « ne supprime pas le travail de restitution, allège les éléments, rends les choses moins
  lourdes ») : les fleurs claires semées partout, le tas de bûches, la plaque sculptée du pignon, les grandes
  marguerites de droite sont retirés (comblés avec la matière d'à côté) ; les lupins mauves et les champignons restent.
- **Boîte d'éléments** (`art/decors/boite/aube/`, `boite.json`, `planche.png`) : 19 éléments découpés de l'image
  allégée, chacun avec son plan (cabane, grands arbres, pont, réverbère, barrière, corde à linge, rochers moussus,
  champignons, lupins, sapins, forêt sombre, gorge et chute, montagne, château sur sa colline). Pour d'autres salles
  de la gorge à l'aube : recomposer ces éléments autrement plutôt que repartir d'une image.
- **Ce qui vit** : les deux cascades (l'eau défile), la fumée de la cheminée, la lueur vacillante des lanternes et des
  fenêtres, seize lucioles, la poussière sous les pas.
- **Pas encore de Sépale** : estoc, parade et planage sont coupés ici (il le reçoit plus loin). Saut, course, ruée,
  accroupi restent.
- **Marches** : nouveau réglage `marche` (8 px, `reglages_heros.tres`) : au sol, le héros monte et descend une marche
  de 8 px au plus en marchant (Godot et web). Rien ne change dans la salle grise (ses marches font 16 px et plus).

### Méthode (ce qui a marché, après un premier essai écarté)
Un premier essai repeignait tout par code (briques de `atelier-decors`) : Raph l'a jugé bien moins fidèle qu'un
essai fait dans une autre conversation (roches en pavés, feuillages en bulles, incohérences). On a changé de méthode :
1. `convertir.py` : la référence est **convertie** en pixel art 960 × 540 (palette de 96 tons + 24 tons chauds pour
   les lumières, puis la couleur majoritaire de chaque zone : bords nets, aucun flou).
2. `alleger.py` : retire les éléments en trop et **recoud** chaque trou par morceaux de 16 px pris à côté (le morceau
   dont les bords ressemblent le plus) : pas de rayures ni de quadrillage.
3. `decoupe.py` : la **carte des plans**, tracée à la main (premier plan et grandes zones) ; la seule séparation par la
   couleur est celle des sapins (sombres, luminosité < 56) et de la brume ou de la colline derrière eux, nettoyée
   pour que chaque arbre soit plein ; le ciel vu entre les feuilles reste du fond.
4. `plans.py` : un PNG par plan (avec 16 px de marge de chaque côté s'il bouge) ; seuls les quelques pixels qui peuvent
   se découvrir (amplitude + 3 px derrière chaque objet) sont comblés avec la matière du plan, recopiée de tout près.
5. `animations.py` : les cascades animées et `lieu.json` (tracé, départ, lumières, cheminée).
6. `boite.py` : la boîte d'éléments.
Captures : `art/decors/depart/apercu-gauche.png`, `apercu-milieu.png`, `apercu-droite.png` (héros tout à gauche, au
milieu, tout à droite).

Écartés le 10 décembre au soir : réduire la palette et le grain de chaque plan (Raph : la simplification voulue porte
sur les éléments, pas sur la texture) ; repeindre la scène par code avec peu d'éléments (trop simple, « on perd tout
le travail de restitution »).

### Jouer
- Godot : `apercu-jeu/depart.tscn` (scène principale ; `depart.gd`). La salle grise reste `apercu.tscn`
  (`-- --salle-grise`, et `--demo` pour les outils). `-- --promenade` : le héros se promène seul (films).
- Web et site : `apercu-jeu/web/index.html?salle=depart` ; le site s'ouvre sur le lieu de départ
  (`?salle=grise` pour la salle de démonstration).

### Imparfait, à reprendre
- Le château et la montagne restent ceux de l'image : le château n'est pas encore une ruine.
- Quelques découpes de la boîte sont rudimentaires (la barrière et le réverbère, fins, perdent des pixels ; la gorge
  garde un bout des jambes de force du pont).
- La séparation sapins / colline se fait encore par la couleur sur une petite bande, à droite (x 792 à 816).

## Questions encore ouvertes
- La grande créature : quelle espèce, quelle silhouette ; reste-t-elle, part-elle, meurt-elle ?
- La colonie : quelles créatures, combien, que font-elles pour le héros ?
- Ruée et saut mural : disponibles dès le départ, ou gagnés dans la gorge ?
- La faune hostile et le gardien : liés au virus, à la lumière, ou simples bêtes ?
- Place sur la carte du monde : où mène le fond de la gorge, qu'y a-t-il au-dessus ?
- Taille : combien de salles environ (à fixer avant la carte de la région).

## Le début peint par code (11 décembre, ébauche gardée, refaite en 640 × 360)
Demande de Raph : refaire le tout premier écran **à la manière de The Ninja Adventure** (décors peints par code,
simples, propres), un peu plus précis grâce aux 960 × 540, en s'inspirant de son image d'ambiance
(`art/decors/debut/ambiance-reference.png` : cabane en forêt, ciel violet, montagne enneigée, cascade) sans la
recopier. Un seul écran, le héros s'y déplace.

- **Générateur** : `art/decors/debut/debut.py` (≈ 10 s) → `apercu-jeu/decors/debut/` (plans, bandes animées,
  `plans.json`, `lieu.json`). Aperçu : `art/decors/debut/debut.png` ; captures en jeu : `capture-godot-*.png`.
- **Scène** : `apercu-jeu/debut.tscn` (même script que le lieu de départ, `depart.gd`, avec `dossier` =
  `res://decors/debut/`). **Scène principale** depuis le 11 décembre au soir (choix de Raph).
- **Technique du Ninja** : une rampe de couleurs par matière, valeur calculée sur la forme (soleil levant à droite),
  passages tramés étroits (Bayer 4×4), liseré côté soleil, brume au pied de chaque plan, plans peints séparément
  (fond ±10 px, milieu ±5 px, premier plan et devant fixes). Lumière ajoutée dans Godot en **mélange additif** :
  lueurs des fenêtres et lanternes (disques nets par paliers), cinq rais du soleil très pâles qui s'arrêtent au sol.
- **Composition** : aube ; ciel en traînées éclairées par dessous ; soleil dans le col à droite ; grande montagne
  enneigée au centre ; rangées de sapins dans la brume ; paroi de la gorge et sa cascade à droite ; cabane à gauche
  (rondins, toit moussu, cheminée qui fume, fenêtres allumées) ; chemin, réverbère, petit pont au-dessus d'une fente
  où le ruisseau tombe dans l'ombre ; rebord moussu à droite ; grands arbres sombres en cadre ; fougères,
  amanites et lupins tout devant.
- **Tracé** : sol à y 436 ; perron (y 428) de 132 à 372 ; rebord (y 428) de 760 à 900 ; départ devant la porte.
  Vérifié en jeu : marche jusqu'aux deux bouts, marches de 8 px, pont, saut ; pieds au pixel sur le sol.
- `depart.gd` : le dossier du lieu est réglable ; zone des lucioles et soleil lus dans `lieu.json` ; lueurs en
  mélange additif (le lieu de départ en profite aussi).

### Passage en 640 × 360 (11 décembre, le soir)
Raph trouve que le pixel art ressort mieux avec moins de pixels : l'image du jeu passe à **640 × 360** (décision dans
`CLAUDE.md`). Le héros garde ses 55 px (15 % de la hauteur) ; le début est **recomposé** pour cet écran : le fond
(ciel, montagnes, forêts, gorge) aux deux tiers, ce qui est à l'échelle du héros (porte, cabane, pont, réverbère)
gardé à sa taille ; textures moins bruitées (plus uni). La première version en 960 × 540 reste dans l'historique git
(commit a57f774) et dans `art/decors/debut/capture-960-*.png`.
- **Tracé** : perron (y 292) de 32 à 236, puis chemin, pont et herbe (y 300) de 236 à 600 (le rebord surélevé de
  505 à 600 est retiré : voir plus bas) ; départ devant la porte (179, 292). Parallaxe : fond ±7 px, milieu ±3 px (marges de 12 px).
- **Godot** : `display/window/size/viewport_*` = 640 × 360 (fenêtre 1920 × 1080, ×3). `depart.gd` et `apercu.gd`
  ont une **caméra** qui suit le héros, bornée à la salle : immobile dans le début (640 × 360), elle fait défiler la
  salle grise (960 × 540) et l'ancien lieu de départ. Ce dernier défile sans vraie parallaxe (ses plans gardent leur
  ancien décalage) : il est remplacé par le début.
- Vérifié en jeu : bouts gauche et droit (pieds au pixel), marches, pont ; salle grise avec la caméra.

### Premières passes validées par Raph (sol, petits défauts, retouches)
- **Sol** : un essai « propre » (lèvre d'herbe en lobes, liserés sombres, strates nettes) a été **refusé** : moins
  travaillé que l'ancien. On garde l'herbe texturée d'origine et on la fait **déborder** sur la tranche : rideau qui
  pend de 1 à 5 px, langues de 4 à 11 px, frange de brins, léger bourrelet clair au passage du bord, quelques lianes.
  Jamais de trait sombre qui cerne l'herbe.
- **Sol peint ≠ sol où l'on marche** (`sol_vis`) : sous la terrasse sur pilotis, le sol est peint 10 px plus bas et
  dans l'ombre (avant, l'herbe dépassait au-dessus des planches).
- **Rebord de droite retiré** : la marche de 8 px faisait une ligne artificielle (strates décalées, rochers posés
  devant). Tout est au niveau du chemin jusqu'au grand tronc.
- **Petits défauts corrigés** : cheminée qui s'enfonce dans le toit en suivant la pente (collier de mousse, pierres
  en assises) ; ombre des étages de sapins pleine (le damier faisait des « v » répétés) ; liseré des sapins sans
  points semés ; butte en pente au bout des rangées ; nappes de brume qui s'effilent en biais, sans pointillé.
- **Cascade** jusqu'au fond de la gorge (92 px), long dégradé vers la brume. **Toit** : coussinets de mousse, touffes,
  fleurs pâles, brins qui dépassent de la rive. **Nuages** : bancs de traînées épaisses (6 à 10 px) qui se
  chevauchent, dessus bosselé, dessous éclairé sur 2 px.
- **Site** : la page web lit le début (`?salle=debut`, 640 × 360, par défaut sur le site ; `?salle=depart` et
  `?salle=grise` restent), lueurs en mélange additif ; pas encore les rais du soleil de Godot.
- Encore à reprendre : taches sombres du toit, brume plate au pied de la paroi, rangées de sapins régulières, devant
  trop petit, lumière (disques par paliers).

