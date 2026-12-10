# Message pour reprendre le début du jeu (à coller dans une nouvelle conversation)

*Préparé le 11 décembre 2026, à la fin de la première ébauche. Mettre à jour en fin de série.*

---

On continue **le tout début du jeu** : le premier écran, la cabane du héros à l'orée de la gorge, à l'aube. Une
première ébauche existe et me plaît : **on la garde et on l'améliore pas à pas**, comme pour mon jeu Ninja (au
début, le Ninja n'était pas très beau non plus ; il est devenu beau à force de petites passes validées).

**À lire d'abord** : `CLAUDE.md`, puis la section « Le début peint par code » de `docs/premier-monde.md`, puis le
skill `atelier-decors`. Regarder `art/decors/debut/debut.png` et `art/decors/debut/capture-godot-depart.png` (le
résultat actuel), et `art/decors/debut/ambiance-reference.png` (l'ambiance que je vise : **s'en inspirer, ne pas la
recopier**).

**Où en est-on**
- Un seul écran de 960 × 540 où le héros se déplace : `apercu-jeu/debut.tscn` (script partagé `depart.gd`, dossier
  `res://decors/debut/`). Dans Godot : ouvrir la scène, F6.
- Tout le décor est **peint par code** par `art/decors/debut/debut.py` (≈ 10 s :
  `uv run --with pillow --with numpy python art/decors/debut/debut.py < /dev/null`), qui écrit les plans, les bandes
  animées, `plans.json` et `lieu.json` dans `apercu-jeu/decors/debut/`. On corrige le code, jamais les PNG.
- Plans : fond (ciel, soleil, montagnes, forêts lointaines, brume de la gorge ; ±10 px), milieu (paroi de la gorge,
  cascade, sapins ; ±5 px), premier plan (sol, cabane, pont, réverbère, rebord, grands troncs ; fixe), devant
  (feuillages du haut, fougères, champignons, lupins du bas ; devant le héros).
- Ce qui vit : cascade, filet d'eau sous le pont, fumée, lueurs des fenêtres et des lanternes, rais du soleil,
  lucioles, poussière sous les pas.

**La méthode, celle du Ninja (c'est elle qui a marché)**
- Chaque matière a sa **rampe de couleurs** (de l'ombre à la lumière) ; la valeur se **calcule sur la forme**
  (soleil levant à droite) ; passages d'un ton à l'autre **tramés sur une bande étroite** ; **liseré** côté soleil ;
  **brume au pied** de chaque plan ; chaque plan **peint séparément** dès le départ (jamais une image plate découpée).
- La lumière se pose dans Godot en **mélange additif** (calque de lumière du Ninja).
- Simple et propre avant tout : peu d'éléments, bien dessinés ; pas de pixels isolés sans raison.
- **Une petite passe à la fois** : changer peu de choses, regénérer, regarder de près (zooms ×2) et en jeu (capture
  avec godot-ai), me montrer, attendre mon avis avant la passe suivante.

**Pistes possibles (je choisirai)** : la tranche du sol encore un peu vide ; le chemin peu visible ; les feuillages du
haut ; plus de vie (oiseaux, brume qui dérive, herbes qui bougent) ; la cabane (détails, perron) ; la suite à droite
de l'écran plus tard, seulement quand ce premier écran sera vraiment beau.

**Contraintes** : mon PC est faible (il a déjà gelé) : pas de tâches lourdes en parallèle, et préviens-moi avant
toute commande longue (export, film, gros build). Réponses, documents et commits en français.
