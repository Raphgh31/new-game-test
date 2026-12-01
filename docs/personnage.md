# Personnage : le Vagabond silencieux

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
- **Capuche en bloc, penchée vers l'avant** : il marche tête basse
  (mélancolie). Le rebord avance au-dessus de l'ouverture ; dessous, un vide
  noir arrondi. **Aucun visage, jamais.**
- **Cornes en U** : chacune s'écarte de la capuche, remonte, et sa pointe se
  recourbe vers l'autre. Couleur os rosé, stries pour qu'elles se lisent comme
  des cornes et pas comme des oreilles. (Variante « croissant » de CLAUDE.md.)
- **Corps fin et sombre** (bleu nuit) sous la cape, jambes minces de 2 px,
  bouts arrondis, une bande de chiffon sur la jambe avant.
- **Pan de cape** qui tombe dans le dos et s'effiloche ; il flotte à
  l'horizontale en course.
- Détails de mendiant : pièce cousue sur la capuche, **écharpe** vert-de-gris,
  **broche** en os, main bandée qui retient le bord de la cape, quelques points
  de broderie dorée usée.
- Touche de vie : une **pousse verte** a germé sur la corne arrière ; elle
  frémit quand il bouge.

## Palette (16 couleurs)
Tissu kaki (`#3e3a2f` → `#cbc2a0`), corne os rosé (`#8d6f69` → `#e3c9ba`),
dessous bleu nuit (`#23242c`, `#363844`), écharpe (`#363a31` → `#6a705c`),
broderie `#c4a458`, feuille `#5d6b3c` / `#8f9e5a`, contour `#110d10`, vide
`#060508`. Le détail est dans `PALETTE` de `vagabond.py`.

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
- `tools/personnage/essai-godot/` : petit projet Godot qui charge la feuille de
  sprites dans des AnimatedSprite2D, dans une salle grise de 640×360. Capture :
  `xvfb-run -a godot --path tools/personnage/essai-godot --rendering-driver opengl3 --write-movie /tmp/capture/i.png --fixed-fps 30 --quit-after 90`
  (le dossier de sortie doit exister).

## Questions ouvertes
- Taille : 47 px. La comparaison 40 / 46 / 52 px dans une vraie salle reste à faire.
- Capuche plus ou moins penchée ? Plus penchée = plus mélancolique, moins lisible.
- Garder la broderie dorée, ou rester encore plus sobre ?
- Le saut du concept est plus acrobatique (corps basculé) ; à revoir une fois
  la physique du saut réglée en salle grise.
