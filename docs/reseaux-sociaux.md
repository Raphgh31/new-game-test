# Réseaux sociaux : stratégie Instagram / TikTok et vidéos « Week N » (7 décembre 2026)

Demande de Raph (7 décembre) : poster dès maintenant des vidéos courtes, une à deux par semaine. L'une suit la série
**« Week N of making my video game »**, l'autre est hors série. La première, « Week 1 », est montée à partir de son
enregistrement de l'aperçu web (iPad, 44 s, salle grise).

## 1. Ce qui marche pour les devlogs courts (recherche du 7 décembre)
- **Les deux premières secondes décident** : la première image montre déjà le jeu en mouvement et le texte
  d'accroche. Pas de logo, pas de « salut ». Instagram regarde surtout qui dépasse les 3 s et qui revoit la vidéo.
- **Court et revu plutôt que long et quitté** : 12 à 20 s ; une **boucle** (la fin enchaîne sur le début) fait
  revoir la vidéo sans qu'on s'en rende compte.
- **Une vidéo montée pour le vertical**, jamais un recadrage paresseux d'une vidéo horizontale : le héros remplit
  l'écran, la caméra le suit.
- **Le récit vaut plus que l'effet** : une série numérotée donne une raison de revenir (« week 2 ? ») et montre le
  progrès. Le côté « salle grise » de la semaine 1 est un atout : on verra le monde se construire.
- **Le son compte** : coups, élan, parade doivent s'entendre ; une musique qui retombe pendant le moment calme.
- **Inviter à commenter** par une vraie question (le nom du héros, par exemple), pas « like & subscribe ».

## 2. Zones sûres (1080 × 1920)
Le bas de l'écran est couvert par la légende, le nom du compte et la musique ; la droite par les boutons.
Règle retenue, valable pour Instagram et TikTok :
- **textes entre y = 270 et y = 1380**, et entre x = 70 et x = 930 (on laisse 150 px aux boutons à droite) ;
- le héros est cadré **au milieu, un peu au-dessus du centre** ; le bas (sol, bord) ne porte jamais d'information.

## 3. Rythme de publication proposé
| Jour | Vidéo | Contenu |
|---|---|---|
| Mardi ou mercredi, 18 h – 20 h | **Week N** (série) | 12 – 20 s : ce qui est nouveau cette semaine, la même mise en page, toujours « WEEK N » en tête |
| Samedi ou dimanche (facultatif) | **Hors série** | un seul sujet : un avant / après d'animation, une planche de design, un détail (la corolle qui s'ouvre au ralenti), un bug drôle, « How I animate X in pixel art », un sondage sur le nom |

Idées hors série tirées du travail déjà fait : l'ouverture du Sépale image par image ; l'ancien héros à cornes →
le nouveau (avant / après) ; la planche des capuches ; la plongeante au ralenti avec les images numérotées.

Même vidéo sur Instagram Reels, TikTok et YouTube Shorts. Légende courte, 3 à 5 mots-clés (#indiedev
#gamedev #pixelart #metroidvania #godot). Répondre aux commentaires dans l'heure qui suit la publication.

## 4. Plan de montage de « Week 1 » (12,8 s, 60 images/s, 1080 × 1920) — monté le 7 décembre
Source : `ScreenRecording_12-07-2026_16-04-43` (gros plan de la page web ; un pixel du jeu = 2,133 pixels de la
vidéo). Les pixels sont **remis nets** : un échantillon au centre de chaque pixel du jeu, puis agrandissement au
plus proche (×6 à ×8) ; la caméra glisse au pixel de l'écran, sans flou. Le sol est prolongé sous l'image source.

| Temps | Plan (temps source) | Ce qu'on voit | Texte | Son |
|---|---|---|---|---|
| 0,00 – 1,52 | 23,43 – 24,85 (×7) | **Plongeante** qui tombe du haut, impact à 0,50 s (arrêt sur image, éclair, secousse, zoom d'appui), estoc en se relevant | **WEEK 1** / OF MAKING MY VIDEO GAME | sifflement de chute, coup sourd sur l'impact : la musique démarre |
| 1,52 – 3,03 | 19,30 – 20,72 (×8) | **Estocs** : droite, droite, demi-tour, fente avec traits de vitesse (arrêt sur image) | (titre jusqu'à 2,45 s) | sifflements des coups |
| 3,03 – 6,07 | 7,60 – 8,90 puis 10,60 – 12,30 (×6) | **Planage**, puis la **colonne d'air** le soulève | HIS SWORD / OPENS LIKE A FLOWER (tapé à la machine) | la batterie s'arrête ; corolle, vent |
| 6,07 – 7,35 | 28,15 – 28,95 puis 29,10 – 29,55 (×8) | **Parade** des deux côtés | PARRY | la batterie revient ; tintement |
| 7,35 – 8,62 | 18,28 – 18,70 (×7) puis 30,22 – 31,05 (×8) | **Ruée** en l'air (silhouettes), ruée au sol suivie d'un estoc | DASH | souffles |
| 8,62 – 9,50 | 31,08 – 31,80 (×8) | **Trois estocs**, arrêt sur le dernier | POKE / POKE / POKE (un mot par coup) | trois coups |
| 9,50 – 12,82 | 0,00 – 1,35 au ralenti ×0,55, puis 1,36 – 2,20 | Repos, puis **saut** vers le haut : la vidéo reboucle sur la plongeante qui tombe | JUST A GREY ROOM / FOR NOW. / FOLLOW FOR WEEK 2 | la musique retombe, montée qui reboucle |

Effets retenus (sobres) : arrêts sur image de 4 à 6 images sur les coups forts, secousse courte à l'impact,
léger zoom d'appui sur la plongeante et la fente, vignette discrète. Pas de transitions tape-à-l'œil, pas
d'émojis. Textes dans une **police pixel dessinée pour la vidéo** (5 × 7), ivoire chaud avec ombre, comme
les yeux du héros.

Musique : **composée pour la vidéo** (programme `outils/reel/musique.py`, aucune boucle ni échantillon
extérieur) : ré mineur, 120 BPM, arpège pincé, nappe, basse, batterie légère ; les bruitages (impact,
sifflements, parade, ruée) sont synthétisés aussi. Aucun problème de droits.

Deux versions livrées : **avec musique** et **bruitages seuls** (pour mettre un son tendance d'Instagram par-dessus,
volume des bruitages à garder vers 30 %).

## 5. Légende proposée (Week 1)
> Week 1 of making my own metroidvania. One grey room, one kid, one very strange sword.
> What should I call him? 👇
> #indiedev #gamedev #pixelart #metroidvania #godotengine

## 6. Fichiers
- Programme de montage : `outils/reel/` (`montage.py` pour l'image, `musique.py` pour le son, `police.py` pour la
  police pixel) ; `outils/reel/semaine_01.py` décrit les plans de la semaine 1.
- Vidéos rendues : `communication/instagram/semaine-01/` : `week01_musique.mp4` (à publier telle quelle),
  `week01_bruitages.mp4` (bruitages seuls, plus bas, pour un son tendance), `couverture.png` (image de couverture).
- Refaire le rendu : `python3 outils/reel/semaine_01.py <enregistrement.mov> <dossier>` puis
  `python3 outils/reel/musique.py <dossier>/week01_sons.json musique.wav [--sans-musique]` et réunir image et son
  avec ffmpeg (`loudnorm=I=-14:TP=-1.5`). L'enregistrement source n'est pas dans le dépôt (trop lourd).
- Pour une nouvelle semaine : copier `semaine_01.py`, repérer les gestes (temps source) et changer les plans.

## 7. Bilan de Week 1 et « Week 2 » (10 décembre)
Bilan de Week 1 (premier post du compte) : environ **2 000 vues, 70 j'aime, une trentaine d'abonnés**. Recette gardée.

Demande de Raph pour Week 2 : même format, viser le plus de vues, **un tout petit peu plus de sérieux** ; montrer la
**nouvelle arme** (la lance qui s'ouvre), le **rampage** (accroupi qui passe sous les rebords), puis **un peu** du
premier monde à la fin, sans trop le montrer (première ébauche).

Source : `ScreenRecording_12-10-2026_17-04-18` (iPad, 65 s), trois vues : salle grise large (0 – 21,3 s, un pixel du jeu
= 3,705 px), salle grise du rampage (21,6 – 48,8 s, 3,474 px), le monde (49 – 65 s, plan large adouci, pas de grille).

| Temps | Plan (source) | Texte | Son |
|---|---|---|---|
| 0,00 – 1,00 | plongeante à la lance, impact à 0,50 s (9,10 – 10,00) | **WEEK 2** / OF MAKING MY VIDEO GAME (jusqu'à 2,9 s) | montée, impact |
| 1,00 – 1,47 | ruée avec silhouettes (13,72 – 14,17) | (titre) | souffle |
| 1,47 – 2,85 | estoc, parade, fente, grand balayage (11,95 – 13,22) | (titre) | coups, tintement, balayage |
| 2,85 – 5,30 | parade à droite, ralentie ×0,7 (11,05 – 11,62) ; en l'air la lance pointe au ciel et s'ouvre, ×0,75 (43,18 – 44,40) | WEAPON REDESIGN / SAME SPEAR, NEW LOOK | déclics du mécanisme, corolle |
| 5,30 – 7,15 | rampage sous le rebord, ×1,5 (38,85 – 41,60) | NEW MOVE / CRAWL | tissu ; tambours réduits, tic-tac |
| 7,15 – 8,82 | estoc, estoc, balayage (6,62 – 7,22) ; planage (0,00 – 0,95) | | la batterie s'arrête, montée |
| 8,82 – 13,43 | **le monde**, toujours en entier dans la hauteur : ouverture au noir, lent travelling de la cabane vers la montagne et la cascade (49,3 – 53,9) ; 1 s sans texte au début | AND A FIRST LOOK / AT HIS WORLD / STILL A ROUGH SKETCH / FOLLOW FOR WEEK 3 | fa majeur, cloches, cascade et brise |

Retouches de Raph (10 décembre, après la première version de 11,5 s) : vidéo trop rapide → 13,55 s ; titre plus long ;
découverte du monde plus longue, surtout son début ; ce n'est pas une nouvelle arme (elle était déjà dans Week 1) mais
**un nouveau design** de l'arme. Puis (dernière version) : WEAPON REDESIGN passait trop vite pour voir l'arme →
plans ralentis et 2,45 s au lieu de 1,57 s ; le monde raccourci d'une seconde et montré en entier (un recadrage de
hauteur impaire faisait glisser l'image d'une ligne par image : le bas du monde réapparaissait en haut).

Plus sérieux que Week 1 : pas de blague (POKE), textes sobres ; musique en ré mineur à 100 BPM, gros tambours, violoncelle,
puis le monde s'ouvre en fa majeur (`musique.py --sombre`). Fichiers : `outils/reel/semaine_02.py`,
`communication/instagram/semaine-02/`.

Légende proposée :
> Week 2 of making my own metroidvania. I redesigned his spear (it still opens like a flower). He can crawl now. And here's a first rough sketch of his world. Thoughts? 👇
> #indiedev #gamedev #pixelart #metroidvania #godotengine
