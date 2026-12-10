# Message pour reprendre le début du jeu (à coller dans une nouvelle conversation)

*Préparé le 11 décembre 2026, à la fin de la première ébauche en 640 × 360. À tenir à jour en fin de série.*

---

On continue **le tout début du jeu** : le premier écran, la cabane du héros à l'orée de la gorge, à l'aube. Une
première ébauche existe. Elle est bien, mais **il y a beaucoup à retravailler**. On l'améliore **pas à pas**, comme mon
jeu Ninja, qui n'était pas beau au début et l'est devenu à force de petites passes validées. Le but : **un rendu beau,
simple et propre**, des aplats unis, des formes franches, rien qui « fasse IA ».

Je travaille sur mon PC (Claude Code dans l'appli de bureau) pour profiter de Godot. **Mon PC est faible** et l'appli
a déjà gelé : jamais deux tâches lourdes en même temps, et **préviens-moi avant toute commande longue** (export,
film, gros build). Réponses, documents et commits en français.

## 1. À lire et à regarder d'abord
1. `CLAUDE.md` (décisions du projet), puis la section « Le début peint par code » de `docs/premier-monde.md`.
2. Le skill **`atelier-decors`** (`.claude/skills/atelier-decors/SKILL.md`) : la méthode, les briques, les pièges.
3. Les images : `art/decors/debut/debut.png` (le décor composé, héros au départ), `capture-godot-depart.png` et
   `capture-godot-droite.png` (le jeu dans Godot), `ambiance-reference.png` (l'ambiance que je vise : **s'en
   inspirer, ne jamais la recopier**). L'ancienne version en 960 × 540 : `capture-960-*.png`.
4. Pour comprendre d'où vient la méthode : mon jeu Ninja, `C:\Jeux\ninja-video-game` (décors peints par code dans
   `src/game/potager/` : `paint.js` pour les outils, `backdrop.js` pour les plans, `palette.js` ; la lumière dans
   `src/game/daylight.js`).

## 2. Où en est-on
- **Image du jeu : 640 × 360** (décidé le 11 décembre), agrandie ×3 en 1080p, pixels nets. Le héros fait **55 px**
  (15 % de la hauteur), les tuiles 16 px. Sur ces deux tailles on ne revient pas.
- Le début : **un seul écran de 640 × 360**, `apercu-jeu/debut.tscn`, **scène principale** (F5 dans Godot). Script
  partagé avec l'ancien lieu de départ : `apercu-jeu/depart.gd` (réglage `dossier` = `res://decors/debut/`).
- Le décor est **peint entièrement par code** : `art/decors/debut/debut.py` écrit dans `apercu-jeu/decors/debut/` les
  plans (`fond.png`, `milieu.png`, `premier.png`, `devant.png`), les bandes animées (`cascade.png`, `ruisseau.png`,
  8 images chacune), `plans.json` et `lieu.json` (tracé du sol, départ, lumières, cheminée, soleil, lucioles).
  **On corrige le code, jamais les PNG.**
- **Plans** : fond (ciel, soleil, montagnes, forêts lointaines, brume de la gorge ; glisse de ±7 px selon la place
  du héros), milieu (paroi de la gorge, cascade, sapins ; ±3 px), premier plan (sol, cabane, chemin, réverbère, pont,
  rebord, grands troncs ; fixe), devant (feuillages du haut, fougères, champignons, lupins du bas ; devant le héros).
- **Tracé** (constante `TRACE`) : perron y 292 de x 32 à 236, chemin y 300 de 236 à 505, rebord y 292 de 505 à 600.
  Départ devant la porte (179, 292). Des murs aux deux bouts (les grands troncs).
- **Ce qui vit** (dans `depart.gd`) : cascade et filet d'eau sous le pont (bandes animées), fumée de la cheminée,
  lueurs des fenêtres et des lanternes et cinq rais de soleil (**mélange additif**), lucioles, poussière sous les pas,
  parallaxe douce, caméra qui suit le héros (immobile ici : la salle fait la taille de l'écran).
- Branche git : `decors/debut-peint` (commits locaux, rien de poussé ; `main` et le site ne sont pas touchés).

## 3. Ce qu'il y a à retravailler (je choisirai l'ordre ; une chose à la fois)
- **Le sol** : la ligne du sol est une droite d'un bout à l'autre et la tranche de terre en dessous est sombre et
  vide ; le chemin se voit à peine.
- **La cabane** : le toit est un grand aplat de mousse vert, un peu uniforme ; détails du perron, de la porte.
- **La paroi de la gorge** : elle ressemble encore à un bloc posé sur la brume ; la brume de la gorge est une
  nappe plate ; la cascade est raide et blanche.
- **Les forêts** : rangées de sapins régulières et répétitives, surtout la masse sombre derrière la cabane.
- **Les feuillages du haut** : corrects mais encore un peu « en grappes » ; le raccord avec les troncs.
- **Le devant** : fougères, champignons et lupins tout petits, presque invisibles.
- **La lumière** : les lueurs sont des disques par paliers ; les rais du soleil à doser.
- **La vie** : oiseaux, brume qui dérive, herbes qui bougent, feuilles qui tombent (à proposer, pas à imposer).
- Plus tard seulement : la version web et le site (`apercu-jeu/web/`) sont restés en 960 × 540 ; la suite du
  monde à droite viendra quand ce premier écran sera vraiment beau.

## 4. La méthode (celle du Ninja, c'est elle qui marche)
- Chaque matière a sa **rampe de couleurs** (de l'ombre à la lumière, 4 à 8 tons) ; la valeur d'un pixel se
  **calcule sur la forme** (le soleil se lève à droite : faces de droite et dessus éclairés) ; les passages d'un ton
  à l'autre sont **tramés sur une bande étroite** (fonction `choisir`, Bayer 4×4) ; **liseré** clair côté soleil ;
  **brume au pied** de chaque plan ; **chaque plan est peint séparément** dès le départ (jamais une image plate
  découpée après coup : c'est ce qui cassait la parallaxe).
- **Simple d'abord** : peu d'éléments, bien dessinés ; des aplats unis ; peu de bruit dans les textures (en 640 × 360
  chaque pixel compte) ; pas de pixel isolé sans raison. Assombrir le premier plan donne la profondeur.
- La lumière vivante se pose dans Godot en **mélange additif** (comme le calque de lumière du Ninja), pas dans les PNG.
- À l'échelle du héros (portes, marches, pont, rambardes) : garder des tailles justes pour 55 px. Le lointain, lui,
  peut être aussi petit et simple qu'il faut.
- **Une petite passe à la fois** : changer peu de choses, régénérer, regarder de près, vérifier en jeu, me montrer,
  **attendre mon avis** avant la passe suivante. Dire à chaque fois ce qui manque encore.

## 5. Les outils et la boucle de travail
- **Régénérer le décor** (≈ 10 s) :
  `uv run --with pillow --with numpy python art/decors/debut/debut.py < /dev/null`
  Le script affiche le nombre de couleurs et écrit `art/decors/debut/debut.png`.
- **Regarder de près** : agrandir au plus proche (×2 ou ×3) une zone de `debut.png` avec un petit script Pillow,
  puis lire l'image. La vignette entière trompe : juger sur les zooms.
- **Piège** : ne jamais lancer `python -` sans fichier ni entrée (il attend au clavier et bloque) ; toujours un script
  ou un heredoc, et `< /dev/null`.
- **Godot** : l'éditeur doit être **ouvert et lancé par Claude** (sinon le connecteur godot-ai ne s'y attache pas) :
  `C:\Users\Raphael\Desktop\Godot_v4.7.2-stable_win64.exe --editor --path C:\Jeux\new-game-test\apercu-jeu`
  (Start-Process en PowerShell). Le connecteur **godot-ai** (47 outils) met environ 20 s à démarrer avec l'appli.
- **Boucle godot-ai** après chaque régénération :
  1. `filesystem_manage` op `reimport` (les six PNG de `res://decors/debut/`) ou op `scan` ;
  2. `project_run` mode `custom`, scène `res://debut.tscn`, `autosave` false ;
  3. `editor_screenshot` source `game` (640 × 360 natif) ;
  4. pour jouer : `game_manage` op `input_sequence` (actions `droite`, `gauche`, `saut`, `courir`, `ruee`, `bas`) ;
  5. pour vérifier les pieds : `game_manage` op `get_scene_tree`, puis `get_node_info` du CharacterBody2D
     (position y = celle du tracé, au pixel) ;
  6. `project_manage` op `stop` avant de relancer.
- **Me montrer** : agrandir les captures ×3 au plus proche (comme en 1080p) et me les envoyer.
- Le skill `atelier-personnages` sert pour le héros (ne pas toucher au héros sans que je le demande).

## 6. Les briques du générateur (`debut.py`, à réutiliser plutôt que réécrire)
Outils : `rampe`, `mix`, `bruit1/2`, `fbm1/2`, `bayer`, `choisir`, `peindre_rampe`, `bords`, `decale`, `voronoi`,
classe `Plan` (`peint`, `rect`, `pixel`). Ciel : `ciel_niveau`, `peindre_ciel`, `trainee` (nuages en traînées
éclairées par dessous). Relief : `SOMMETS`, `hauteur_sommet`, `peindre_sommet`. Arbres : `sapin`, `rangee`,
`bande_brume`, `tronc`, `branche`, `houppier`. Gorge : `falaise`, `cascade_images`, `ruisseau_lit`,
`ruisseau_images`. Sol : `sol`, `tranche_terre`, `rocher`, `roches`. Objets : `cabane`, `pont`, `reverbere`,
`rebord_droit`. Plantes : `touffes`, `fougere`, `lupin`, `amanite`. Assemblage : `composer`, `sauver`, `apercu`.

## 7. Pièges déjà rencontrés (ne pas les refaire)
Pierres en pavés ou en pois réguliers ; feuillages en mosaïque de petits carrés ou en bulles ; nuages en
« pilules » ; nappes de brume plates qui font des aplats pâles ; eau vue de face qui fait un tapis ; cascade en
colonne blanche ; mousse de toit en camouflage ; lueurs grises (il faut le mélange additif) ; cadre sombre qui dépasse
sous une cascade ; trop de bruit dans les textures (rendu « IA »). Et côté projet : ne jamais construire une région
entière d'un coup, un petit morceau validé à la fois.
