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
- **Salle** : 1200 × 540. À l'arrivée, l'écran montre exactement le cadrage de la référence ; la caméra suit le héros
  à l'horizontale (un peu en avance du côté où il va) jusqu'au bout. Départ devant la porte, sur le perron.
- **Six plans** (vitesse par rapport à la caméra) : ciel et montagnes 0,05 · château et colline 0,12 · vallée (sapins,
  brume) 0,3 · forêt sombre et gorge 0,55 · le plan du héros 1 · devant le héros 1 (feuillages éclairés des deux
  grands arbres, hautes fleurs de droite).
- **La suite à droite** (960 à 1200, hors de la référence) : composée avec les éléments de l'image, recopiés et
  décalés, jamais retournés (Raph : « pas d'axe de symétrie, prolonge-la toi-même avec les mêmes éléments ») : l'autre
  moitié du tronc du grand arbre, le rebord, ses roches moussues, un bout de barrière, des fleurs ; la forêt sombre
  s'y referme. Le chemin continue au-delà : la suite de la gorge, plus tard.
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
2. `decoupe.py` : une **carte des profondeurs** (formes tracées sur la grille de 16 px, affinées par la couleur :
   le ciel vu entre les feuilles reste du ciel, les feuilles éclairées passent devant).
3. `plans.py` : un PNG par plan ; ce que cachent les plans plus proches est **comblé** là seulement où il peut se
   découvrir (juste à gauche des objets qui glissent devant) : le ciel et la montagne en miroir à gauche (un second
   sommet), la vallée et la forêt en recopiant de grands blocs de leur propre matière ; puis la suite à droite.
4. `animations.py` : les cascades animées et `lieu.json` (tracé, départ, lumières, cheminée).
Captures : `art/decors/depart/apercu-0.png`, `apercu-120.png`, `apercu-240.png` (caméra au départ, au milieu, au bout).

### Jouer
- Godot : `apercu-jeu/depart.tscn` (scène principale ; `depart.gd`). La salle grise reste `apercu.tscn`
  (`-- --salle-grise`, et `--demo` pour les outils). `-- --promenade` : le héros se promène seul (films).
- Web et site : `apercu-jeu/web/index.html?salle=depart` ; le site s'ouvre sur le lieu de départ
  (`?salle=grise` pour la salle de démonstration).

### Imparfait, à reprendre
- Le château et la montagne restent ceux de l'image : le château n'est pas encore une ruine.
- Caméra au bout : la montagne prolongée en miroir fait deux sommets presque jumeaux ; sous le pont, la gorge
  recopiée montre une seconde chute. Discret, mais visible si on cherche.
- Le haut du tronc complété du grand arbre de droite est un peu droit.

## Questions encore ouvertes
- La grande créature : quelle espèce, quelle silhouette ; reste-t-elle, part-elle, meurt-elle ?
- La colonie : quelles créatures, combien, que font-elles pour le héros ?
- Ruée et saut mural : disponibles dès le départ, ou gagnés dans la gorge ?
- La faune hostile et le gardien : liés au virus, à la lumière, ou simples bêtes ?
- Place sur la carte du monde : où mène le fond de la gorge, qu'y a-t-il au-dessus ?
- Taille : combien de salles environ (à fixer avant la carte de la région).
