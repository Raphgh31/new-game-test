# Passation : finir le personnage principal

Point de départ pour la prochaine conversation (1er décembre 2026). Objectif :
**finir la création du personnage principal**, à commencer par ses habits.

## Où on en est
- **Histoire** : voir `histoire.md`. Le héros est un **enfant du peuple d'en
  bas**, élevé à la surface par des créatures amies ; un sérum de son père
  (grand médecin) le protège du virus qui rend son peuple mortellement sensible
  à la lumière. Il découvre le monde souterrain, le référendum sur le
  Mange-Soleil, rejoint la résistance, apprend ses origines.
- **Le peuple** (`art/personnage/peuple/peuple.png`) : pas humain ; grosse tête
  ronde, grands yeux sombres qui renvoient la lumière, longues oreilles tendues
  vers l'arrière, ni nez ni bouche, petites **taches lumineuses** sur les joues
  et les oreilles. Peau gris-bleu, tissus bleu nuit. **Toujours voilés ou
  capuchés** (décision de Raph) : pas de cheveux à dessiner pour eux.
  Adultes ≈ 50 px, enfants ≈ 35 px.

## L'état actuel du héros (validé)
Image de référence : **`art/personnage/peuple/reference-heros-chapeau.png`**.
Rendu exact : `peuple.enfant_surface()` (réglages par défaut).
- **Le chapeau, retenu tel quel** : feutre noir trop grand, penché vers l'avant
  (forme `feutre` de `CHAPEAUX` dans `tools/personnage/peuple.py`, angle 12°),
  qui cache le crâne ; son bord fait une ombre sur le haut du visage, les deux
  yeux brillent dessous. **Il le porte toujours.** Ne pas le modifier.
- Peau hâlée, **taches de rousseur** (ses taches lumineuses éteintes par le
  soleil), cheveux courts décolorés, cachés par le chapeau (les essais de
  coiffures sont abandonnés).
- Longue oreille tendue vers l'arrière, sous le bord du chapeau.
- **L'ombrelle de son père** dans le dos (toile noire, doublure claire qui
  renvoie la lumière, poignée en os gravée). Ses mécaniques sont gardées :
  planer, estoc avec « bouffée », parade qui tourne (voir `combat.py`).
- Taille : **40 px** avec le chapeau.

## À faire maintenant : les habits (« encore à revoir » selon Raph)
Actuellement : manteau d'adulte brun trop grand (trouvé dans une ville
abandonnée), manche retroussée, écharpe d'herbes tressées (cadeau de ses amis
créatures), jambes courtes bandées. Pistes à explorer en planches :
- autre coupe que le manteau (cape courte, veste rapiécée, poncho, salopette…),
  en restant **sobre et lisible à 40 px** ;
- garder la règle de couleur : **la surface est chaude** (le héros), **le monde
  d'en bas est froid** ;
- le cadeau des créatures (écharpe, collier, plume…) ;
- vérifier la silhouette en noir avec le chapeau et l'ombrelle.
Ensuite : animations (repos, marche, course, saut, plané, attaque, parade)
avec le nouveau personnage, et mise à jour de l'aperçu (`apercu-jeu/`).

## Avancement (1er décembre, suite)
Neuf coupes nouvelles, le bas du corps et le petit détail sont en planches
(`habits-*.png`, voir `personnage.md`). Reste : le choix de Raph, puis affiner.
Le 2 décembre, Raph a demandé un grand manteau noir des années 1980, trop grand,
mal mis, aux manches qui cachent les mains et traînent en course :
`manteau-noir.png` (voir `personnage.md`).

## Point du 2 décembre (fin de conversation)
- **Habit retenu en cours : le grand manteau noir trop grand** (troisième
  version, `manteau3()` dans `tools/personnage/manteau.py`) : mêmes quatre
  noirs que le chapeau, étroit (≈ 18 px), tenu par l'épaule arrière (col
  relevé), glisse de l'épaule avant, ouvert avec une ouverture en diagonale
  (vers l'intérieur jusqu'à la taille puis vers l'extérieur), petite tunique
  ocre sombre dedans, manches vides plus longues que les bras, jambes en
  bandes de lin usé. Planche : `art/personnage/peuple/manteau-noir.png`.
- **Aperçu jouable** mis à jour avec ce héros (artefact « Aperçu du Vagabond »,
  https://claude.ai/artifact/Qz2CaKGeKHy9BZDLJ3Trqw ; on republie
  `apercu-jeu/web/index.html` et `apercu-jeu/personnage/sprites.*`). Feuille
  produite par `python3 tools/personnage/heros_anim.py` (17 animations,
  mêmes noms que l'ancienne feuille ; l'aperçu Godot la lit aussi).
- **Validé par Raph** : marche (10 images à 55 ms, pas de 12 px, pied planté,
  MARCHE = 44 px/s, jambes fines) et course (8 images à 55 ms, corps penché,
  manteau plaqué, deux manches qui partent des épaules, presque horizontales,
  la lointaine en partie cachée sous la proche, ondulation légère ;
  COURSE = 90 px/s). Physique : élan progressif, animations jouées à la
  vitesse réelle du corps (pieds qui ne patinent pas).
- **À faire ensuite** : saut et plané (jugés « pas assez poussés »), puis
  attaque, parade, repos, soupir à reprendre dans le même esprit. Raph veut
  du naturel, de la cohérence, de la fluidité ; il juge en jouant à
  l'artefact : publier après chaque réglage.
- Leçons de la conversation : pas de petits traits décoratifs, des volumes par
  grandes masses ; mesurer les manches depuis l'épaule (sinon elles
  s'allongent quand le corps penche) ; éviter l'onde forte (« effet
  écharpe ») ; deux manches doivent rester lisibles (décalées, l'une un peu
  cachée par l'autre).

## Fichiers utiles
- `tools/personnage/peuple.py` : dessin du peuple et du héros (tête, oreille,
  chapeau, habits, ombrelle).
- `tools/personnage/planches_peuple.py` : planches dans `art/personnage/peuple/`
  (`peuple.png`, `heros.png`, `heros-variantes.png`, `chapeaux.png`, `cranes.png`).
- `tools/personnage/combat.py` : rendu de l'ombrelle à tout angle et ouverture,
  attaque et parade image par image (faites pour l'ancien personnage).
- `apercu-jeu/` : projet Godot d'aperçu (salle grise 640×360) et sa version
  web ; encore avec l'ancien personnage (le Vagabond).
- Façon de travailler qui a marché : tout le pixel art à l'échelle du jeu
  (planche 640×360 agrandie ×3), loupes signalées comme telles, une planche
  de variantes pour choisir, puis on affine.
