# Le Sépale mécanique : l'arme du héros (conception, 3 décembre 2026)

Demande de Raph (3 décembre) : remplacer l'ombrelle du père, restée à l'état de brouillon, par une arme
originale, organique et mécanique, inspirée de la fleur et de l'aile d'insecte. Elle a trois fonctions :
**l'estoc** (arme fermée), **la parade** (ouverte, au sol) et **le planage** (ouverte, en l'air), qui est la
mécanique principale du jeu. La qualité des animations prime, avant tout celle du héros en vol.

Ce document fixe la forme, le mécanisme, les commandes, les états et les réglages. Ce qui reste à juger en
jouant est signalé.

## 1. L'objet

### Forme et matières (planche J, `sepale.py`)
- Une **hampe** de bois sombre, une **poignée** plus épaisse, un pommeau de laiton. L'**aiguille** de métal
  dépasse de 13 px au-delà du moyeu. Longueur totale : **47 px**, soit les trois quarts de la hauteur du héros
  (64 px). On lit une rapière courte ou une lance d'enfant.
- Un **moyeu** de laiton où pivotent les nervures. Un **curseur** monte le long de la hampe à l'ouverture et
  pousse les nervures par des **entretoises**, qu'on voit par en dessous. Un **fermoir** (anneau de laiton)
  serre les pétales repliés : il glisse vers la main pour les libérer. C'est le premier temps de chaque
  ouverture, et l'anticipation du mécanisme.
- **Fermé**, les pétales retombent le long de la hampe vers la main, renflés au milieu : un bouton de fleur
  tenu à l'envers, avec l'aiguille qui dépasse.
- **Ouvert**, une corolle en cloche dont les pointes se retroussent. Elle est concave du côté de la main :
  par-dessous, elle prend l'air (planage) ; par-dessus, elle reçoit les coups (parade).
- Seulement la palette de 20 couleurs : le dessus des pétales en ivoire chaud, leur base dorée (comme les
  racines des pétales du héros), le dessous en beige. Nervures de bois sombre, laiton éteint, métal gris.

### Trois pistes (planche J), une seule ligne pour changer (`VARIANTE` dans `sepale.py`)
| Piste | Idée | Pour | Contre |
|---|---|---|---|
| **A Corolle** (par défaut) | sept pétales larges qui se recouvrent | fait écho aux pétales du héros ; la silhouette la plus nette | le moins « insecte » des trois |
| B Élytre | trois plaques sombres et rigides alternent avec trois ailes claires ; fermé, les plaques font un fourreau | le plus mécanique ; fermé, on dirait une arme | ouvert par en dessous, il rappelle un parapluie |
| C Double couronne | six sépales effilés dehors, six pétales ronds dedans | le plus riche, le plus « fleur » | chargé à la taille réelle |

### Le mécanisme, dans le code
L'arme est un **modèle articulé calculé en 3D** puis peint au pixel, jamais une image qu'on fait tourner.
Chaque nervure a son propre angle d'ouverture : les nervures ne bougent jamais toutes ensemble, c'est le
décalage qu'on demande. Les rigidités sont hiérarchisées :
- la hampe et le moyeu ne se déforment jamais ;
- les nervures ploient un peu sous la charge (`flexion`) ;
- les membranes se creusent sous l'air (`gonfle`) ;
- le bout des pétales flotte, avec du retard (`bouts`, un angle par pétale).

## 2. Commandes
| Action | Clavier | Manette |
|---|---|---|
| Estoc | `J` ou `X` | X (Ouest) |
| Ouvrir le Sépale (tenir) | `K` ou `C` | B (Est) ou gâchette gauche |

Les commandes existantes ne changent pas : flèches, `Maj` pour courir, `Espace` pour sauter.
**Une seule touche ouvre le Sépale.** Au sol, on pare ; en l'air, on plane. C'est le même geste dans deux
situations : il s'apprend une fois.

## 3. Les trois fonctions

### A. Estoc (arme fermée)
- Une attaque perforante vers l'avant, au sol comme en l'air. Elle **enchaîne deux coups** différents :
  - un coup sec, court et rapide ;
  - une fente plus longue, avec un pas en avant.

  Si l'on appuie pendant la récupération du deuxième, l'enchaînement repart au premier.
- Le temps de chaque coup (60 images par seconde) :

  | Coup | Anticipation | Coup porté (zone active) | Récupération |
  |---|---|---|---|
  | Premier | 70 ms | 60 ms | 180 ms |
  | Deuxième | 130 ms | 100 ms | 240 ms |

  On peut lancer le coup suivant **pendant la récupération** (tampon de 150 ms). La fin de la récupération
  s'annule si l'on bouge.
- Zone active : un rectangle fin le long de l'aiguille, de l'avant du corps (+6 px) **jusqu'à la pointe** :
  60 px au premier coup (pointe à +66 px des pieds), 86 px au deuxième (pointe à +92), 68 px pour le plongeant.
  Un coup léger donne un arrêt sur image de **55 ms**, un coup fort (fente, riposte, plongeant) **85 ms** ; recul
  de 30 px/s si l'on frappe un objet lourd. (Jusqu'au 3 décembre : 38 et 46 px, plus courts que l'aiguille.)
- Le corps porte le coup : épaule et buste reculent à l'anticipation, puis la fente ; la cape s'envole
  derrière. Après le coup, l'aiguille vibre et le bouton se desserre un instant (inertie de l'arme).
- **Riposte** : juste après une parade parfaite, l'estoc part sans anticipation et frappe plus loin.

### B. Parade (ouverte, au sol)
- On tient la touche : le Sépale s'ouvre devant le héros, face à l'ennemi, en **100 ms**. Il est protégé dès
  la moitié de l'ouverture (50 ms). On le tient ouvert tant qu'on tient la touche ; en le tenant, on avance à
  **45 px/s**, sans courir.
- **Parade normale** : elle arrête tout coup venu de devant.
  - Le héros recule (impulsion de 110 px/s, freinée).
  - Le Sépale plie, oscille trois images puis revient.
  - Pendant **200 ms**, on ne peut ni frapper ni refermer : c'est le prix du coup reçu.
- **Parade parfaite** : la touche a été enfoncée moins de **130 ms** avant le coup.
  - Les nervures se verrouillent net, une impulsion part du moyeu, quelques éclats crème jaillissent.
  - L'arrêt sur image dure 90 ms et le héros ne recule presque pas.
  - **La riposte est prête tout de suite.** Un projectile est renvoyé dans l'autre sens.
- La fermeture prend 110 ms. Une demande de fermeture pendant l'impact **attend la fin de l'impact** : elle
  ne le coupe pas.

### C. Planage (ouvert, en l'air) : la mécanique principale
- En l'air, on tient la touche : le Sépale se déploie au-dessus du héros, en une seule main. On plane tant
  qu'on tient la touche ; on lâche, il se referme, on retombe. Toucher le sol le referme aussi.
- **Prise d'air** : ouvert en pleine chute, il freine net. La vitesse de chute est ramenée à **40 px/s vers le
  haut**, une fois par saut. On sent le passage de la chute à la portance. Ouvert pendant la montée, il ne
  donne rien de plus : sauter plus haut grâce à lui n'est pas permis.
- Physique en planage (réglages, voir section 6) :
  - gravité **260** ;
  - chute plafonnée à **62 px/s** ;
  - vitesse horizontale **150 px/s** : plus que la marche, moins que la course ;
  - accélération **480**, freinage **300**.

  On ne peut pas courir sous le Sépale, mais la vitesse acquise en courant se garde : on la perd lentement
  (freinage de 120 quand on va plus vite que 150).
- **L'inclinaison commande** : la poussée horizontale dépend de l'inclinaison de la corolle, qui suit la
  commande avec du retard (un ressort amorti). Changer de sens n'est donc pas instantané : il faut le
  temps de basculer le Sépale. C'est un geste à maîtriser, pas une glissade sur des rails.
- Fermer en vol rend la chute normale. On peut rouvrir après **250 ms**, mais sans nouvelle prise d'air
  avant d'avoir touché le sol.
- **Estoc depuis le planage** : le Sépale se referme d'un coup et l'estoc part avec une impulsion vers
  l'avant (**+90 px/s**). On peut fondre sur une cible.
- **Courants d'air** : dans une colonne d'air, le Sépale ouvert fait monter le héros. La salle d'essai en a
  une. Le décor récompense le planage.

### Ce qui lie les trois
- Parade parfaite → riposte immédiate.
- Planage → estoc plongeant.
- Parade parfaite en l'air (ouvrir au moment d'un coup) → petit rebond vers le haut, et le planage continue.

L'arme récompense le timing et la lecture du décor plutôt que l'enchaînement de coups.

## 4. États et priorités
L'arme est une **machine d'états** (`apercu-jeu/sepale.gd`), séparée de la physique (`heros.gd`) et des
images (`animateur_heros.gd`). Une transition non prévue est refusée : jamais de saut d'image ni de
téléportation de l'arme.

```
                 ┌────────────── estoc 1 ─→ estoc 2 ─┐
   rangé ────────┤                                   ├─→ récupération ─→ rangé
     │           └── riposte (après parade parfaite) ┘
     │ tenir (au sol)
     ├─→ ouverture ─→ garde ─→ impact ─→ garde        (impact et parade parfaite : on ne les interrompt pas)
     │                  │  └─→ parade parfaite ─→ garde / riposte
     │                  └─ lâcher ─→ fermeture ─→ rangé
     │ tenir (en l'air)
     └─→ déploiement ─→ planage ─┬─ lâcher ─→ fermeture en vol ─→ rangé (chute)
                                 ├─ sol ─→ atterrissage plané ─→ rangé
                                 └─ estoc ─→ estoc plongeant
```

Priorités, de la plus forte à la plus faible :
1. impact de parade et parade parfaite ;
2. coup porté (zone active) ;
3. ouverture et déploiement ;
4. anticipation et récupération ;
5. déplacements.

Une commande refusée n'est pas perdue quand elle est utile : elle est gardée **150 ms** en tampon.

## 5. Les animations
Toutes sont des poses dessinées image par image (`anim_heros.py`, gabarit `mouvement.py`), avec le Sépale
calculé à chaque image. Le **bras** qui tient l'arme sort de la cape. C'est nouveau : jusqu'ici, les bras
restaient dessous.
- **Manche de tunique** sur le haut du bras, **avant-bras nu**, **main bandée**.
- L'épaule est cachée sous le pan de la cape, qui ne se troue jamais.

Pour le planage, le dessin et le calcul se combinent :
- une **table de poses** indexée par l'inclinaison du corps, celle de la corolle et la phase du balancement ;
- deux **ressorts amortis** dans le jeu (le corps, puis le Sépale, qui le suit avec retard) choisissent la
  case ;
- un **balancement vertical** au pixel près, qui dépend de la vitesse de chute.

On n'a ni rotation d'image ni sinusoïde uniforme. Les mouvements secondaires ont des périodes différentes,
pour que la boucle ne se voie pas :
- respiration ;
- bras libre ;
- jambes ;
- pétales, chacun avec son retard.

| Groupe | Animations |
|---|---|
| Porté | **rangée dans le dos** (de biais, pointe vers le haut et l'arrière), derrière toutes les images de déplacement validées, sans les toucher ; elle suit le buste avec une image de retard (±1 px). Interrupteur : `ARME_PORTEE` dans `anim_sepale.py`. L'essai « fermée en main » a été écarté : il fallait redessiner tous les cycles validés. |
| Estoc | anticipation, coup, récupération ; deux coups ; en l'air ; riposte ; estoc plongeant |
| Parade | ouverture, garde (vivante), impact, parade parfaite, fermeture |
| Planage | lever du bras, déploiement (prise d'air), planage (13 cases d'inclinaison × 24 phases, balancier compris), longue descente, demi-tour en vol, fermeture en vol, atterrissage plané |

## 6. Réglages
Tous les réglages de jeu sont dans **`apercu-jeu/reglages_sepale.tres`**, une ressource texte qu'on modifie
dans l'inspecteur de Godot. La page web en garde une copie, comme pour la physique.
- Planage :
  - `gravite_planage` ;
  - `chute_max_planage` ;
  - `vitesse_planage` ;
  - `accel_planage` ;
  - `frein_planage` ;
  - `prise_d_air` ;
  - `temps_deploiement` ;
  - `delai_fermeture` ;
  - `delai_reouverture` ;
  - `frein_ouverture` (rouvrir sans prise d'air : la chute est freinée jusqu'au plafond, 1600 px/s²) ;
  - `raideur_inclinaison` et `amorti_inclinaison` (le corps), `raideur_sepale` et `amorti_sepale` (le Sépale, en retard) ;
  - `courant_montee`, `courant_vitesse_max` (colonne d'air) ; `attente_descente` (pose de longue descente).
- Parade :
  - `temps_ouverture` ;
  - `fenetre_parfaite` ;
  - `recul_parade` ;
  - `blocage_impact` ;
  - `vitesse_garde`.
- Estoc :
  - les durées de chaque temps ;
  - les portées ;
  - `arret_sur_image` ;
  - `tampon` ;
  - `impulsion_plongeant`.

## 7. Effets
Ils sont discrets et peints dans la palette :
- quelques pixels de vent le long de la corolle en planage ;
- sur l'estoc, ancrés sur la pointe (section 11) : lueur, traînée, éclat, sillage, anneau ; à l'impact,
  étoile, gerbe, éclair de la cible et secousse ;
- une étincelle au point d'impact de la parade ;
- une couronne d'éclats crème à la parade parfaite.

Le projet n'a **pas de son** : il n'y a pas de système à compléter. Les moments où un son mécanique aurait
sa place (fermoir, verrouillage, impact) sont repérés dans le code par un signal, pour plus tard.

## 8. Salle d'essai (`apercu-jeu/`)
- Un **mannequin** qu'on peut frapper : il tremble et s'éclaire.
- Un **lance-graines** qui tire une graine lente toutes les 2,4 s, pour essayer la parade. Une parade
  parfaite la renvoie.
- Un **promontoire** haut (y = 128), d'où partir en planage (touche `H` pour y aller).
- Une **colonne d'air** qui porte le héros quand il plane (x de 576 à 632).
- `L` arrête ou relance le lance-graines. La démonstration des déplacements (`--demo`) le coupe : elle reste
  identique, image par image, à celle d'avant l'arme.
- **`--demo-sepale`** joue les tests visuels demandés, dans l'ordre : deux estocs sur le mannequin, parade
  normale, parade parfaite et riposte ; depuis le promontoire : ouverture en plein saut, prise d'air, accélération,
  freinage, longue descente, demi-tours répétés, atterrissage plané ; colonne d'air ; fermeture en l'air et
  réouverture ; estoc plongeant.

## 9. À juger en jouant
- Les durées de l'estoc et la fenêtre de parade parfaite.
- La portance : chute de 62 px/s, soit un vol d'environ 6 s depuis le promontoire.
- La force des ressorts d'inclinaison (le temps de basculer le Sépale avant que le vol suive : environ 0,3 s).
- La réouverture sans prise d'air : on perd une bonne centaine de pixels avant de planer de nouveau.

## 10. Mise en œuvre (3 décembre 2026)

### Dessin (`art/personnages/outils/`)
- `sepale.py` : le modèle articulé et la peinture (pistes A, B, C ; `VARIANTE = "A"`).
- `anim_sepale.py` : toutes les poses de l'arme, image par image. Cases de **208 × 128**, pieds en (88, 117)
  (160 × 128 jusqu'au 3 décembre : la fente allongée n'y tenait plus).
  Exportées par `python3 planches.py` dans `heros_sepale.png` et `.json`. Le JSON donne, pour chaque coup, les
  images où la zone est active (`actif`).
- `mouvement.py` : les **bras** (manche de tunique, avant-bras nu, poing bandé), le bras libre qui ne montre que
  son poing sur le bord de la cape, l'arme en trois plans (derrière, entre corps et tête, devant), et des effets
  peints après le contour.
- Planches : **J** (les trois pistes), **K** (toutes les animations, la table du planage, le port au dos).
- **Garde** : quatre tenues essayées (`GARDES` dans `anim_sepale.py`), **B retenue** : main avancée, le dôme
  dégage le visage et couvre de la tête à la taille. A mangeait la face ; C et D, plus basses, couvraient moins
  la tête. Fin de la fermeture de parade : l'arme refermée, pointe en bas, comme une canne.

### Jeu (`apercu-jeu/`)
- `sepale.gd` : la machine d'états (section 4), branchée sur le héros par la salle. Sans elle, `heros.gd` est
  exactement celui d'avant (vérifié : 1200 images de `--demo` identiques au journal d'avant l'arme).
- `heros.gd` : trois points d'accroche seulement : l'arme passe avant la physique, peut remplacer la gravité
  (planage) et la vitesse visée (garde, estoc, planage), et peut refuser le saut (pendant un coup).
- `animateur_heros.gd` : seconde feuille. Les coups et la parade suivent le **minutage du jeu** (chaque phase
  étire ses images à sa durée de réglage) ; le planage lit sa case dans la table d'après les deux ressorts, garde
  la phase de sa boucle d'une case à l'autre et bat plus vite quand on va vite ; demi-tour en vol quand la
  commande s'oppose au regard ; longue descente avec hystérésis (pas de clignotement). Pixels de vent.
- Arrêt sur image : le monde passe à 2 % de sa vitesse, en temps réel (55 ms, 90 ms pour la parade parfaite).
- `web/index.html` : copie de tout cela (machine d'états, réglages, animateur, salle) ; testée par
  `node outils/test_web.js` (planage, demi-tour en vol, longue descente, estoc, garde ; largeur 390 px).

### Ce qui reste imparfait (dit honnêtement)
- Le **demi-tour en vol** dure 220 ms : en changeant de sens toutes les demi-secondes, on le voit beaucoup.
- La **longue descente** se distingue peu du planage droit (jambes plus basses et serrées, regard vers le bas,
  cape plus soulevée) : à pousser si Raph la veut plus marquée.
- La première image de l'ouverture de parade passe l'arme fermée devant le visage (25 ms).
- La **parade parfaite en l'air** donne le rebond et le renvoi, mais pas encore d'animation à elle.
- Le lien entre le Sépale et **l'ombrelle du père** dans l'histoire (`docs/univers.md`) n'est pas décidé.
- Pas de son : les signaux `son` (fermoir, verrou, prise d'air, impact, estoc, touche) sont prêts.

## 11. Premier retour de Raph (3 décembre 2026)
« C'est excellent. » Quatre changements, chacun montré en variantes avant d'être appliqué.

### Taille
« Agrandir d'au moins 1,5 fois la sépale pour le vol, un peu moins pour la parade (environ 1,3 pour qu'on ne
voie pas la différence de taille) ; toutes les pétales doivent rester cohérentes et encore plus lisibles. »
- `sepale.py` : clé `taille` de l'état. Les nervures sont télescopiques comme la hampe : l'échelle croît avec
  l'ouverture de chaque nervure, et **fermé, le Sépale garde ses 47 px**. Pétales plus grands : plus de
  subdivisions (10 × 4 au lieu de 8 × 3) pour garder les bords nets.
- `anim_sepale.py` : `TAILLE_VOL, RALLONGE_VOL = 1.5, 7` (la hampe sort de 7 px de plus pour que la corolle
  dégage les pétales de la tête ; 2 px de plus encore quand il freine) ; `TAILLE_PARADE, RALLONGE_PARADE = 1.3, 3`.
  Éclats de parade et de prise d'air replacés sur le nouveau bord.
- Écartés : 1,5 sans rallonge (la corolle touchait la tête) ; 1,6 (trop large aux inclinaisons ±2) ; 1,3 en
  parade sans rallonge (le dôme frôlait la face).

### Le même parapluie en vol
« Dans la parade, les nervures rejoignent le centre et ça fait très propre ; en vol, elles font une sorte de
clafoutis au milieu. Applique exactement le même parapluie que pour la parade, en changeant juste l'orientation
et la position. »
- Le fouillis venait de la vue par en dessous : le moyeu, la hampe et les entretoises se dessinaient devant la
  corolle. `VUE_VOL = "parade"` : la corolle est vue sous le même angle qu'en garde (`dessous = -20`), et la
  **lumière tourne avec l'arme** (clé `lumiere` de `sepale.py`) : c'est le dessin de la parade, pivoté.
  L'ancienne vue reste disponible (`VUE_VOL = "dessous"`). Essai écarté : même vue avec la lumière naturelle
  (corolle presque blanche, ne ressemblait plus à la parade).

### Balancier en vol
« Le personnage doit se balancer légèrement de gauche à droite pendant le vol, avec un balancier lent, léger
et naturel, pas trop appuyé mais présent ; il doit ajouter de l'harmonie. »
- La boucle de planage passe de 8 à **24 images** (environ 3 s) : le balancier fait une période, le battement
  des pétales (8 images) trois. Le corps pend sous la corolle comme un pendule : la corolle ne bouge pas (la
  hampe pivote sous le moyeu), le col oscille de ±1 px, les hanches de ±2, les pieds et la cape suivent en
  retard. `BALANCIERS` : `leger` (retenu), `appuye` (hanches ±3), `col_seul`, `aucun`.
- Conséquence : la feuille fait 4992 × 3584 px (24 images par rangée).

### Estocs différenciés et effets
« La première un tout petit peu plus courte, la deuxième plus longue en portée ; rajoute des petits effets
blancs d'attaque et de zone de dégâts ; recherche comment les jeux en pixels animent ces attaques. »

Ce que montrent les jeux et les tutoriels (sources ci-dessous) :
- une **seule image de traînée** le long de la ligne du coup, en couleurs simples (blanc) ;
- l'extension complète **tenue plus longtemps**, sans traînée, **un pixel plus loin** (dans la cible), puis
  un rebond ;
- le coup fort s'annonce par une **anticipation plus longue** ;
- à l'impact : **arrêt sur image** qui fige l'attaquant et la cible (2 à 3 images pour un coup léger, plus pour
  un fort) ; la cible **toute blanche** environ deux images ; une **gerbe** de 6 à 12 étincelles en éventail ;
  une **secousse** de 1 à 2 px (léger) ou plus (fort).

Appliqué :
- Premier coup, **jab** : pointe à +66 px (au lieu de +73). Lueur à l'anticipation ; traînée (25 ms) ; tenue
  avec éclat en étoile (45 ms) ; rebond avec un sillage de tirets.
- Deuxième coup, **fente** : pointe à +92 px (au lieu de +82), grand pas, hampe sortie au bout. Deux images
  d'anticipation (il se ramasse, l'aiguille brille plus) ; traînée plus longue et large ; grand éclat ; puis
  l'onde du coup en pointillé et le sillage. Air, riposte et plongeant reçoivent les mêmes effets.
- Effets peints dans la palette (crème, reflet, ivoire froid), sans contour, ancrés sur la pointe de
  l'aiguille : `mouvement._effet` (`traine`, `eclat`, `sillage`, `lueur`, `anneau`).
- Zone de dégâts = l'aiguille (voir section 3.A). `V` l'affiche dans la salle (Godot et web) ; `--zones` aussi.
- À l'impact (salle, `_coup_porte`) : étoile **cernée de sombre** (crème sur une cible blanche ne se lisait
  pas), puis anneau ; gerbe de traits de 1 px vers l'avant (7, ou 12 au coup fort) ; cible blanche deux à trois
  images comptées en temps réel ; secousse de 1 px ou 3 px (`secousse`, `secousse_fort`) ; l'arrêt sur image
  montre l'image tenue avec son éclat, pas la traînée.
- Les estocs d'avant restent dans le code (`ESTOC_1_AVANT`, `ESTOC_2_AVANT`).

Sources : Slynyrd, [Pixelblog 9, Melee Attacks](https://slynyrd.com/blog/2018/9/8/pixelblog-9-melee-attacks) et
[Pixelblog 56](https://www.slynyrd.com/blog/2025/5/23/pixelblog-56-top-down-character-attack-animation) ;
pimen, [Battle VFX, slashes and thrusts](https://pimen.itch.io/battle-vfx-slashes-and-thrusts) ;
GDQuest, [Juicy attack](https://gdquest.com/library/juicy_attack) ;
[Hit flash and damage tint](https://gamedev.net/shaderlab/36-hit-flash-and-damage-tint/) ;
[Pixel art combat FX : hitstop, smear frames](https://gamineai.com/blog/pixel-art-combat-fx-hitstop-smear-frames-impact-timing-2026).

### Ce qui reste imparfait
- Sur un fond clair, les effets blancs se lisent peu (la frange ivoire aide) : à revoir quand les décors
  existeront.
- La fente déplace le corps de 3 à 4 px dans le dessin en plus du pas du jeu ; au retour, ce décalage revient
  sur 240 ms (léger glissement en arrière, peu visible).
- Une image de l'atterrissage plané rapproche encore la corolle de la tête.
- Le balancier ne vaut qu'en planage ; la longue descente le porte aussi, sur 3,6 s.

## 12. Corps tassé (6 décembre 2026)
Le héros passe à 55 px (jambes ×0,75, buste ×0,78 : `art/personnages/outils/corps.py`, `docs/personnages.md`). Les
bras, les mains et l'arme restent placés par rapport au col, donc à la tête : estocs, planage et effets gardent leurs
poses et suivent le corps, 8 px plus bas.
- **Parade** : la corolle ouverte, déjà presque au sol, passait dessous de 4 à 9 px. Dans `ouverture_parade`, `garde`,
  `impact_parade`, `parade_parfaite` et `fermeture_parade`, la main armée garde sa hauteur au-dessus du sol
  (`arme_au_sol`, `mouvement.dessiner`) : le bras se lève de 8 px, la corolle s'arrête 1 à 2 px au-dessus du sol
  comme avant. Le poing est alors à hauteur du menton.
- La main libre qui retient la cape et l'arme portée dans le dos descendent avec le buste (× `KY`).
- **Zone de dégâts** (`sepale.gd`, copie dans la page web) : 8 px plus bas, calée sur l'aiguille relevée au calcul
  (`haut` 28 → 20, estoc plongeant 20 → 12). Vérifié dans la démonstration : l'estoc touche toujours le mannequin.
