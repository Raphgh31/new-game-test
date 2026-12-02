# Personnages : bible graphique

*Première version, 2 décembre 2026. Planches dans `art/personnages/planches/`, sprites dans `art/personnages/sprites/`, générateur dans `art/personnages/outils/`.*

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
| Yeux | 6 × 9 px | écart de 5 px, presque au ras du menton |
| Col + cape | ≈ 26 px | col épais = la capuche rabattue, jamais portée |
| Jambes visibles | ≈ 9 px | 2 px de large, petit pied pointu |

- **Pétales décolorés par le soleil** : 8 en éventail, partant de derrière le crâne ; **dorés à la racine, crème à la pointe**. La référence les montre dorés, le brief les veut presque blancs : ce dégradé garde les deux et les détache du crâne clair.
- **Rousseurs** brun doré, irrégulières, surtout sur le haut du crâne et les joues.
- **Cape courte brune**, croisée, ouverte sur une **tunique claire** ; **médaillon doré** pendu au col (l'unique détail précieux).
- On n'a **pas repris la fine « queue »** visible derrière le grand dessin de la référence : le brief exclut les traits animaux évidents.

## Le peuple
- Même crâne, mêmes yeux ; **la capuche épouse le crâne**, donc sa silhouette raconte la forme de la tête.
- **Visage dans l'ombre du rebord** : une bande d'ombre qui suit l'arc de l'ouverture ; plus le rebord est profond, plus le visage s'assombrit (jusqu'au gris pierre, yeux toujours lisibles).
- Vêtements en **cloche** (étroits au cou, larges en bas), **ourlets effilochés**, plus sombres que la peau ; gris pierre, anthracite, taupe, beige ; aucun décor.
- Âges (planche B), chacun avec sa silhouette :
  - **enfants** (50–53 px) : tête énorme, capuche disproportionnée, corps minuscule, yeux 6 × 9 ;
  - **adolescents** (61–64 px) : corps plus long, capuche moins enveloppante, capuche rabattue possible ;
  - **adultes** (70–73 px) : silhouette verticale, tête plus étroite, capuche structurée, robe jusqu'au sol, yeux 5 × 8 ;
  - **anciens** (64–69 px) : voûtés, crâne allongé ou de travers, vêtements longs, bâton, voile.
- Grammaire (planche D) : crânes rond / bulbe / allongé / graine / large ; capuches ronde, structurée à pointe couchée, tombante, asymétrique, voilée, rabattue ; asymétries légères (crâne penché, œil plus haut, capuche de travers).

## Expressions (planche C)
Onze expressions : neutre, curieux, intrigué, triste, inquiet, effrayé, étonné, fatigué, déterminé, concentré, endormi. Elles passent uniquement par :
- la **coupe de la paupière** (droite = fatigue, inclinée vers l'extérieur = tristesse, vers l'intérieur = détermination) ;
- la **taille** de l'œil (étroit et haut = peur, grand = étonnement) ;
- l'**écart** et la **hauteur relative** (un œil plus haut = tête inclinée, curiosité) ;
- l'œil fermé en arc (sommeil).

## L'ombrelle du père (planche E)
- Un **vrai parapluie** compact : toile ivoire, baleines et crosse en bois brun, embout gris chaud ; fermée 33 px, ouverte 38 px de large.
- **Doublure claire et réfléchissante** (gris très clair, éclats crème) : elle renvoie la lumière.
- Usages : fermée, portée sur l'épaule, ouverte, parade (toile en bouclier), attaque d'estoc (la pointe), éblouir (doublure tournée vers l'ennemi), vol plané.

## Sprites (planche F)
- Cellules **96 × 96**, origine aux pieds **(48, 93)**, fond transparent, une rangée par feuille.
- Feuilles : `heros_vues`, `heros_marche` (4 images, 8 im/s), `heros_course` (4 images, 12 im/s), `heros_attitudes`, `heros_ombrelle`, `heros_expressions`, `peuple`. Détail dans `sprites/feuilles.json` ; chaque image existe aussi seule dans `sprites/individuels/`.
- Les cycles de marche et de course sont des **propositions** : ils se règlent en salle grise, avec les sensations de jeu.

## Points à surveiller
- **Peuple sombre sur fond sombre** : dans la salle d'essai, les robes anthracite se perdent sur un mur gris foncé. Les décors souterrains devront garder des valeurs distinctes (ou une lumière de contour).
- **Steam Deck (1280 × 800)** : 960 × 540 n'y tombe pas juste (voir `essai-steam-deck.png`). À trancher dans Godot : ×1 avec bandes, ou léger zoom de caméra.
- Nombre de pétales et de rousseurs : à valider en jeu, en mouvement.
