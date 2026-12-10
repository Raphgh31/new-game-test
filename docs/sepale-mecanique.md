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
| Estoc | `J` ou `X` | carré (X, Ouest) |
| Ouvrir le Sépale (tenir) | `K` ou `C` | rond (B, Est) ou L2 |
| Attaque plongeante (en l'air) | `↓` ou `S` + `Espace` | bas + croix (7 décembre, § 16) |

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
- `anim_sepale.py` : toutes les poses de l'arme, image par image. Cases de **208 × 152** (128 de haut jusqu'au 6 décembre), pieds en (88, 117)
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

## 13. Arme fermée simplifiée et trois coups d'après la planche de Raph (6 décembre 2026)
Référence : `art/personnages/reference/planche-animations-combat.webp`. Seules les lignes 1 (fente éclair),
3 (balayage horizontal) et 6 (attaque plongeante) comptent ; les lignes 2, 4 et 5 sont à oublier. L'arme de la
planche est plus courte que la nôtre : on garde la longueur du jeu, les gestes sont un peu plus amples.

### Arme fermée (avant les coups)
Retour de Raph : au repos et dans l'estoc, l'arme était « trop détaillée, avec les stries, un clafoutis, trop
lourde » ; au repos un peu trop grande et trop éloignée du dos.
- **Fuseau lisse** (`sepale.py`, `FERME_STYLE = "fuseau"`, `"fleur"` pour revenir au bouton en 3D) : poignée brune,
  pommeau et bague dorés, puis une lame conique crème lisse, sans bandes, qui s'effile en ligne droite jusqu'à une
  pointe de métal clair de 3 px. Largeurs impaires seulement (3 puis 1 px) : une largeur paire ne se centre pas sur
  l'axe. Variantes dans `FUSEAUX` (`fin` retenu, `moyen`, `bandes`). Le bouton 3D ne revient qu'au-delà d'une
  ouverture de 0,16 (`SEUIL_FUSEAU`) : les images où l'arme commence à s'ouvrir (déploiement, fermeture en vol,
  première image de la riposte) gardent le dessin 3D, une image chacune.
- **Hampe sortie** : au-delà de 34 px de lame (`LAME_MAX`), la hampe télescopique apparaît en bois sombre entre la
  poignée et la lame (sinon, à pleine allonge, un long bâton crème uniforme).
- **Au dos** (`anim_sepale.DOS`) : prise (-1, 13), -45°, allonge -10 (variante C « collé » ; B près, D collé bas et
  l'ancienne valeur sont notées dans le code) : plus courte, contre le dos, en partie cachée par la capuche.

### Fente éclair : le deuxième coup (`FENTE_ECLAIR`, `FENTE = "eclair"` ; `"avant"` rend la fente du 3 décembre)
Deux images d'anticipation (il ramène l'arme en arrière, s'assoit sur la jambe arrière, le buste recule, l'aiguille
brille), le départ (traînée, une image : le buste se jette, la cape n'a pas encore suivi), l'extension complète
(pieds écartés de 35 px, buste penché de 10, corps abaissé de 5 : la silhouette s'étire ; éclat), la suspension à
l'impact (le corps tient, la cape arrive encore tout en haut ; onde et sillage), puis un retour court mais souple :
la hampe rentre, il se redresse, glisse l'arme dans son dos par-dessus l'épaule, et la dernière image est la pose de
repos elle-même, l'arme sanglée (`_rangee`). Même logique de jeu que la fente d'avant (`fente_2`, `portee_2`).

### Balayage horizontal : le troisième coup de l'enchaînement (`BALAYAGE`)
Vu de profil, un coup horizontal fait décrire à la pointe une ellipse aplatie autour de la main
(`mouvement.balai(theta)`, `APLAT` = 0,22) : derrière lui et loin de nous (plus haut, l'arme passe derrière le
corps), de notre côté (plus bas, raccourcie, devant le corps), puis loin devant. L'arme se raccourcit d'elle-même
(clé `dessous` du Sépale, que la pointe suit aussi). Préparation sur deux images (l'arme sur le côté, derrière, le
poids en arrière, la hampe encore courte), l'arc sur quatre images qui accélèrent (215° → 130° → 55° → 0° → -35°),
fin équilibrée, l'arme rangée, le repos. Chaque partie a son retard : épaules d'abord, buste, jambes (le pied avant
se soulève un instant), la cape en dernier, qui s'ouvre, gonfle, et retombe quand lui est déjà en garde.
Effet nouveau `("arc", theta0, theta1, épaisseur)` (`mouvement._arc`) : un croissant le long de l'ellipse,
effilé vers la queue, crème au bord, la partie qui passe derrière lui peinte seulement dans le vide.
- **Jeu** : l'enchaînement au sol devient jab → fente éclair → balayage → jab (`SUITE` dans `sepale.gd` ; une
  riposte enchaîne sur le balayage). Réglages `anticipation_3` 0,15, `coup_3` 0,12, `recuperation_3` 0,26,
  `pas_3` 70 px/s ; zone de dégâts de 14 px derrière lui à 74 px devant (`portee_3`), de la tête aux genoux (28 px).
  Coup fort (arrêt sur image et secousse forts).

### Attaque plongeante (`PLONGEE`) — commande et impact revus au § 14
Deux temps. En l'air, tout flotte : un bond (`bond_plonge` 190 px/s ; en l'air, un sursaut de 70 px/s), une gravité
douce (`gravite_plonge` 520), jambes repliées, l'arme levée et armée derrière la tête, puis il pivote, la pointe
vers le bas (`anticipation_plonge` 0,26 s). Puis le piqué, droit, qui part à 200 px/s et accélère (2 600 px/s²)
jusqu'à 460 px/s ; il dure jusqu'au sol (1,5 s au plus), l'aiguille sous les pieds (zone de 16 × 34 px), la cape
tirée vers le haut. À l'impact, la pointe plantée devant lui (calculée pour toucher le sol, `_pointe_au_sol`),
éclat, poussière en deux petits nuages (effet `("poussiere", rayon, étape)`), la zone touche encore 0,06 s autour de
la pointe ; il amortit, arrache l'arme, la range, et finit au repos (`recuperation_plonge` 0,34 s). Commande `bas`
ajoutée (flèche bas, S, croix bas et stick de la manette ; bouton ↓ sur la page web). L'estoc plongeant depuis le
planage (§ 11) ne change pas.
- La case de la feuille passe de 208 × 128 à **208 × 152** (pieds toujours en 88, 117) : l'aiguille du piqué
  dépasse sous les pieds.
- Nouveau repère `tenue` dans la description de la feuille : l'image tenue pendant l'arrêt sur image quand le coup
  touche (l'extension avec son éclat, jamais l'arc ni la traînée) ; sans repère, l'image qui suit la première du coup.

### Vérifié
Planches 20/20, `cou_vide.py` (0 sur 499), `outils/journal.sh` (déplacements inchangés), démonstration du Sépale
(enchaînement des trois coups sur le mannequin, plongeante au sol puis en l'air, sans erreur), `outils/test_web.js`
(mêmes coups et plongeante, aucune erreur, 390 px en mobile), film Godot.

### Ce qui reste imparfait
- Depuis le sol, le bond de la plongeante monte d'une trentaine de pixels : le piqué ne dure que 4 images. C'est
  surtout en l'air (depuis un saut) qu'elle se lit bien ; à régler en jouant (`bond_plonge`, `anticipation_plonge`).
- L'image d'arc du balayage la plus large (55°) couvre une bonne part du corps : elle ne dure que 30 ms en jeu et
  n'est jamais tenue, mais en gros plan elle se voit.
- En chute, la cape levée (`leve` 70) se lit plus comme une aile tendue derrière lui que comme un tissu tiré vers le
  haut ; la vue de profil du générateur de cape ne sait pas la relever à la verticale.
- Le passage du dernier coup (profil) à la pose de repos (vue à 45°) reste un changement d'angle, comme pour les
  autres animations ; l'arme au dos est à la même place des deux côtés.

## 14. Deuxième retour de Raph sur les coups (6 décembre 2026, soir)
- **Jab** (premier coup) : « pas d'animation, juste la lame qui avance et repart ». Le corps ne bouge plus d'un
  pixel (pose, cape, pieds) ; seule la hampe sort (pointe à +65 px des pieds, comme avant), tient avec un petit
  éclat, rentre, et la dernière image est le repos (`JAB_LAME` ; `JAB = "geste"` rend le jab du 3 décembre).
  Réglages de jeu inchangés.
- **Attaque plongeante** : elle ne se déclenche plus avec bas + estoc (commande `bas` retirée), mais avec un
  **estoc classique pendant la redescente** d'un saut ou d'une chute (vitesse verticale vers le bas) ; en montée,
  c'est toujours l'estoc en l'air. Un estoc en l'air enchaîné pendant la redescente part aussi en plongeante.
  Plus de bond depuis le sol : un sursaut (70 px/s), puis le temps en l'air qui flotte (`anticipation_plonge` 0,24).
- **L'aiguille ne traverse jamais le sol.** Deux garde-fous :
  1. Physique (`sepale.gd`, `sol_sous`, copie web `solSous`) : pendant le piqué, on regarde un pas plus loin que
     l'aiguille (31 px sous les pieds, `aiguille_plonge`, relevée sur la feuille). Dès que la POINTE touche, le corps
     s'arrête pile (la pointe sur le sol), perché sur l'arme plantée 0,07 s (`plante_plonge`), puis se laisse tomber
     sur ses pieds (à 460 px/s, environ 0,07 s) pendant que la hampe rentre.
  2. Dessin (`animateur_heros._afficher`, copie web) : pendant tous les coups, rien ne se dessine sous le sol qui
     est sous les pieds (2 px de marge pour la semelle).
- **Impact travaillé** : traits de vitesse au-dessus de lui pendant le piqué (effet `vitesse`) ; au contact, éclat,
  **onde de choc** au sol (effet `onde` : la moitié haute d'une ellipse aplatie, crème, qui s'élargit sur trois
  images et passe en pointillé), éclats de sol projetés en cloche (effet `debris`), puis poussière quand ses pieds
  touchent. Pendant la chute courte qui suit le contact, aucun effet au sol (ils flottaient). La zone de dégâts de
  l'impact suit l'onde : 44 × 14 px, centrée sous la pointe. `recuperation_plonge` 0,52 s.
- **Souffle après le balayage** : le balayage n'enchaîne plus sur un nouveau jab (`SUITE` sans « 3 »). Au sol, un
  nouvel estoc n'est accepté qu'après `recuperation_3` + `attente_combo` (0,26 + 0,30 s depuis le début de la
  récupération du balayage, environ 0,3 s de plus qu'avant) ; la riposte et les coups en l'air n'attendent pas.

### Vérifié
Planches 20/20, `cou_vide.py` (0 sur 501), `outils/journal.sh` (sans erreur), démonstration du Sépale (enchaînement,
souffle, plongeante en redescente : perchée à 30,4 px pour une aiguille de 31, puis au sol), film Godot recadré
sur l'impact, `outils/test_web.js` (le 4ᵉ appui juste après le balayage ne relance rien, le suivant si ; la
plongeante en redescente ; aucune erreur ; 390 px).

### Ce qui reste imparfait
- Le temps de souffle (0,3 s) est un premier réglage : à juger en jouant (`attente_combo`).
- Pendant les 0,07 s de chute après le contact, l'arme est déjà raccourcie et vue de biais : une seule image.
- Une plongeante déclenchée tout près du sol (moins de 31 px) n'a pas le temps de piquer : il se pose perché aussi
  bas que possible ; le dessin coupé au sol garantit seulement que rien ne passe dessous.

## 15. Troisième retour de Raph : corps engagé et enchaînement fluide (6 décembre 2026, nuit)
Demande : « il reste debout, l'estoc est une sorte de bâton dépliable » (jab et estoc aérien) ; « entre chaque coup,
il ne faut pas que le personnage retourne à sa position de repos » ; puis, en cours de travail : sur le premier coup,
toujours **aucun effet lumineux** ; le corps plus engagé lui convient.
- **Jab engagé** (`JAB = "engage"`, `_jab_engage(1.4)` ; `"modere"` : amplitude 1,0 ; `"lame"` : la lame seule du
  § 14 ; `"geste"` : le jab du 3 décembre). Il charge le poids en arrière en se tassant, puis se plie en avant
  (buste penché de 7, bassin plus bas de 4) pendant que la lame sort ; la cape suit en retard ; il se relève à
  moitié et finit **en garde**. Ni traînée, ni éclat, ni lueur. La lame sort moins (allonge 4 au lieu de 16) : le
  corps fait le reste ; pointe à +70 px des pieds, 3 px plus bas (`portee_1` 64, zone haute de 10 px au lieu de 8).
- **Enchaînement de garde en garde** : jab, fente éclair et balayage finissent l'arme en main, en garde ; plus
  d'image de rangement ni de repos dans les coups. Le balayage commence par une image de passage (l'arme repart par
  le haut, derrière l'épaule ; `ACTIF` (3, 4), `TENUE` 5). Si l'on n'enchaîne pas, un nouvel état **`rangement`**
  (`sepale.gd` et copie web) joue l'animation `rangement` (la main remonte, l'arme glisse dans le dos, la pose de
  repos ; `temps_rangement` 0,18 s). Il reste interruptible : un estoc y continue l'enchaînement (ou repart du jab
  après le souffle), la touche du Sépale ouvre la garde, bouger ou sauter le coupe. La fente d'avant, rangement
  compris, reste dans `FENTE_ECLAIR_RANGEE`.
- **Estoc aérien plié** (`AIR = "plie"`, `ESTOC_AIR_PLIE`, 7 images ; `"avant"` : celui d'avant). Il se ramasse en
  boule (genoux remontés, buste en arrière, l'arme tirée contre lui, deux images), puis se déplie d'un coup : le
  buste se couche derrière l'aiguille (penché de 8), les jambes partent en arrière comme un ressort ; il tient, puis
  se regroupe en retombant. Réglages propres (`anticipation_air` 0,10, `coup_air` 0,06, `recuperation_air` 0,20,
  `portee_air` 64) pour que le ramassé se voie ; `ACTIF` (2, 2), `TENUE` 3.

### Vérifié
Planches 20/20, `cou_vide.py` (0 sur 504), `outils/journal.sh`, démonstration du Sépale (jab → fente → balayage →
rangement → repos, sans image de repos entre les coups), film Godot, `outils/test_web.js` (relevé image par image :
« repos > estoc 1 > estoc 2 > balayage > rangement » ; estoc aérien ; aucune erreur ; 390 px).

### Ce qui reste imparfait
- Quand le jab touche une cible, l'étincelle de la salle (l'effet de touche, pas l'animation) apparaît encore : à
  retirer pour le jab si Raph la compte parmi les effets lumineux.
- L'image de passage du balayage ne dure que 50 ms ; en jeu elle est étirée avec l'anticipation (0,15 s).
- Le rangement part toujours de la même garde : après le balayage, la cape retombe encore pendant qu'il range.

## 16. Plus vif, plus haut, et la manette (7 décembre 2026)
Demande de Raph : accélérer un peu tous les déplacements **sans changer les animations ni leur cadence**, sauter un
peu plus haut (chute plus longue), jouer à la manette (DualSense de PS5 par exemple).
- **Déplacements ×1,15** (`Heros.VIF`) : marche 144 px/s (125), course 247 (215), accélérations, freins, demi-tour
  et contrôle en l'air d'autant ; planage 172 px/s (150), son accélération 552 (480) ; marche en garde 52 (45). Les
  coups (pas de la fente, du balayage) ne changent pas : ils vont avec leurs images.
- **Cadence inchangée** : marche et course avancent d'une image tous les N pixels ; l'animateur étire ce pas
  d'autant (`Heros.RYTHME_DESSIN`), donc la même cadence en images par seconde (mesuré dans le journal : environ
  13 et 14 images/s avant comme après). La rançon : les pieds glissent un peu (le corps avance de 12 px par image
  de marche, le pas en dessine 10,5). Le battement du planage garde aussi sa cadence. Seuil de course de
  l'animateur ×1,15 (184 px/s).
- **Saut** : 93 px mesurés au lieu de 74 (1,7 fois sa taille), `IMPULSION` −424 ; descente un peu plus douce
  (gravité 780 au lieu de 820) : 0,92 s en l'air au lieu de 0,8.
- **Manette** (`apercu.gd`, `_touches` ; boutons nommés par leur place dans Godot : A en bas, B à droite, X à
  gauche) : croix sauter · carré estoc · rond ou L2 (tenir) le Sépale · joystick gauche ou croix directionnelle se
  déplacer · R2 ou R1 courir · Options retour au départ · Créer ralenti. Zones mortes : 0,3 pour gauche / droite,
  0,55 pour bas (une diagonale franche passe, un joystick à peine poussé non). Le joystick est tout ou rien (même
  vitesse que les touches). La barre lumineuse prend la couleur de la cape ; la manette vibre quand un coup touche
  (plus fort pour les coups forts), à l'impact de la plongeante et quand une parade encaisse.
- **Attaque plongeante : nouvelle commande.** En l'air, **bas + saut** (joystick vers le bas puis croix ; au
  clavier ↓ ou S + Espace), en montée comme en descente, depuis un saut, une chute, un estoc aérien ou le planage.
  Un estoc en redescente redevient un simple estoc aérien (§ 14 remplacé).
- **Copie web** à l'identique, manette comprise (API Gamepad du navigateur, disposition standard, vibration si le
  navigateur la permet), bouton ↓ sur l'écran tactile.

### Vérifié
`outils/journal.sh`, démonstration du Sépale (estoc aérien, puis plongeante par bas + saut), Godot sans erreur ni
plantage à la fermeture, `outils/test_manette.gd` (vrais événements de manette injectés dans Godot : marche,
course R2, zone morte, saut, estoc, garde, plongeante, bas à peine poussé sans plongeante),
`outils/test_manette_web.js` (la même chose sur la page web avec une fausse manette), `outils/test_web.js`
(clavier, 390 px), film Godot.

### Ce qui reste imparfait
- Pas essayé avec une vraie DualSense ici (pas de manette dans le cloud) : boutons, vibration et barre lumineuse
  sont à confirmer sur le PC de Raph. Sur Windows, une DualSense branchée en USB ou Bluetooth est reconnue par
  Godot sans Steam ; si Steam Input est actif, il peut la présenter comme une manette Xbox (mêmes places).
- Les pieds glissent un peu en marche et en course (le prix de la cadence inchangée).
- La démonstration automatique a été écrite pour l'ancien saut : ses minutages restent bons, mais certains sauts
  vont plus haut qu'avant.

### Retour de Raph sur le site (7 décembre) : « le coup vers le sol ne marche plus »
La commande ne partait que si bas était DÉJÀ tenu à l'instant exact de l'appui sur saut : bas poussé une fraction de
seconde après (le geste naturel), un appui bref sur bas, ou bas + attaque ne donnaient rien. Elle est maintenant
tolérante (`sepale.gd`, `plonge_demandee`, copie web) : en l'air, **bas + saut ou bas + estoc**, dans un ordre ou
l'autre, à 0,15 s près (`tampon`) ; un estoc aérien qui vient de partir se change en plongeante si bas arrive
pendant son anticipation. Sans bas, l'estoc en l'air reste l'estoc aérien ; bas tenu au sol puis saut donne un saut
normal. Vérifié par `outils/test_plongeante_web.js` (neuf gestes au clavier), `outils/test_manette.gd` et
`outils/test_manette_web.js` (croix puis bas, bas + carré, carré seul).

### La plongeante en diagonale (7 décembre)
Demande de Raph : jamais verticale, toujours en diagonale raide, « plus verticale que horizontale », du côté où il
regarde ou de celui où penche le joystick.
- **Dessin** (`anim_sepale._plongee(biais)`, `PLONGE_BIAIS = 25` ; `PLONGEE_VERTICALE` garde l'ancienne) :
  l'aiguille à 25° de la verticale, vers l'avant, la main un peu plus en avant, le buste penché derrière l'aiguille ;
  le pivot et le dernier armé suivent la même pente ; les traits de vitesse sont inclinés dans la pente (effet
  `vitesse`, troisième valeur). Essais côte à côte : 18°, 25° (retenu), 32°.
- **Jeu** (`sepale.gd`, copie web) : pendant le piqué, la vitesse horizontale suit la verticale dans la même pente
  (`pente_plonge` 0,466 = tan 25°). Le côté est choisi au départ du piqué : celui où penche le joystick, même un
  peu (au-delà de 0,15, `choix_cote_plonge`, sous la zone morte de la marche), ou la flèche tenue ; sinon devant
  lui. L'image se tourne de ce côté. La pointe est 26 px sous les pieds et 32 px devant (`aiguille_plonge`,
  `pointe_plonge_x`, relevés sur la feuille) : le contact se cherche sous la POINTE (`sol_pointe`, un rayon
  vertical), la zone de dégâts suit l'aiguille en biais, l'onde de choc est centrée sur la pointe plantée.
- Mesuré dans Godot : 49 px de descente pour 20 à 24 px d'avancée pendant le piqué ; perché à 26 px du sol.

### Ce qui reste imparfait
- Si la pointe arrive sur un rebord plus haut que le sol sous ses pieds (ou au bord d'un vide), il reste perché
  sur la pointe : rien ne le fait glisser.
- Pendant le piqué, l'aiguille peut entrer un peu dans un mur (le corps s'arrête au mur, l'aiguille dépasse).

## 17. L'enchaînement en deux coups, jab et balayage plus longs (7 décembre, retour de Raph sur le site)
Demande : « supprime l'attaque du milieu (après le jab et avant le balayage), le premier coup (jab) un peu plus
long (portée +), et le dernier (balayage) que sa portée augmente aussi un peu ».
- **Enchaînement au sol : jab → balayage** (`SUITE` dans `sepale.gd` et la page web : `{"1": "3", "riposte": "3"}`).
  La fente éclair n'est plus jouée, mais reste dessinée et réglée (`"1": "2", "2": "3"` la remet). Le souffle
  après le balayage ne change pas (`attente_combo`) ; la riposte enchaîne toujours sur le balayage.
- **Jab** : la lame sort de 12 px de plus au coup porté (`anim_sepale.JAB_PLUS`, 0 rend celui d'avant) : pointe à
  +82 px des pieds au lieu de +70 ; la hampe sombre apparaît entre la poignée et la lame. `portee_1` 76 (64). Le
  corps, la cadence et les fenêtres (`anticipation_1`, `coup_1`, `recuperation_1`) ne changent pas.
- **Balayage** : la hampe sort de 10 px de plus pendant l'arc et la fin (`BALAI_PLUS`, 0 rend celui d'avant ; la
  préparation, arme courte derrière lui, ne change pas) : pointe à +98 px au lieu de +88, l'arc d'effet la suit.
  `portee_3` 84 (74), zone toujours de 14 px derrière lui, de la tête aux genoux. Fenêtres inchangées.

### Vérifié
Planches 20/20 ; feuille mesurée (bout du jab 70 → 82 px, du balayage 88 → 98 px) ; `outils/test_web.js`
(« repos > estoc 1 > balayage > rangement », le 3ᵉ appui pendant le souffle ne relance rien, puis un nouveau jab) ;
démonstration Godot (enchaînement en deux coups) ; manette et plongeante inchangées.

### Ce qui reste imparfait
- Le mannequin de la salle est placé pour l'ancienne portée : le jab plus long le touche de plus loin, sans autre
  effet.
- La fente éclair, dessinée et réglée, n'est plus utilisée ; à garder pour une capacité ou une attaque chargée
  plus tard (à décider).

### Retour suivant (7 décembre) : un fuseau plus doux, une hampe de jab un peu plus courte
- « Au repos, l'aiguillon derrière le dos fait un peu trop penser à une antenne car il passe directement de 3 pixels
  à 1 pixel ; remets-lui une forme triangulaire plus douce et plus naturelle. » Le fuseau fermé (`sepale.FUSEAU`)
  passe à **`"doux"`** : la largeur passe par 2 px (décalée d'un demi-pixel vers l'ombre, le côté éclairé garde son
  bord) et le profil reste plein un peu plus longtemps avant de se refermer (`courbe` 0,7) ; base 3,3, pointe de
  métal de 3 px. Il vaut partout où l'arme est fermée (au dos, dans les coups). Variantes comparées en gros plan :
  `seuil` long (le 3 px plus long, cassure aussi brutale), ogive seule (un bulbe), `"321"` droit (plus maigre),
  `"4321"` (base de 4 px, trop lourd), pointe de métal de 2 px (moins nette). `"fin"` rend celui d'avant. Nouveaux
  réglages du fuseau : `courbe`, `seuil`, `pair`.
- « Le manche est un tout petit peu trop long pour la première attaque de base. » La lame du jab garde 38 px au lieu
  de 34 (`anim_sepale.JAB_LAME_MAX`) : la hampe de bois sombre raccourcit de 4 px, la pointe reste à +82 px
  (portée de jeu inchangée). Essais : lame de 42 (la hampe disparaît presque), portée ramenée à +78 ou +76 px.
- Vérifié : planches 20/20, `cou_vide.py`, bouts mesurés sur la feuille (jab +82, balayage +98), `test_web.js`.
- « Pour l'aiguillon dans le dos, celui de la course est vraiment bien : applique-le à la position de repos. » Au
  repos et au regard (poses « vue »), l'arme portée s'incline à **-36°** (au lieu de -45°) et sa prise recule de
  **4 px** (`anim_sepale.DOS_REPOS`, choix de Raph parmi six essais) : plus redressée, la lame dépasse de la capuche
  comme dans la course. Les autres poses ne changent pas. En passant du repos à la marche, l'arme se déplace de
  4 px et pivote de 2° en une image (à surveiller en jouant).

### Retour suivant (7 décembre, soir) : l'arme au dos partout pareille, plus courte ; la plongeante sans lueur
- « Raccourcis un tout petit peu l'aiguillon, au repos il ressort un peu trop » : allonge **-12** au lieu de -10
  (`anim_sepale.DOS`). Essais -11, -12, -13 sur repos, marche, course, saut, chute, réception, ruée et glissade.
- « Pendant le saut et d'autres animations, l'ancienne version a été gardée » : il n'y a plus qu'**une règle**
  (`anim_sepale.angle_dos`) pour toutes les poses et pour les images de rangement (`_au_dos`, qui forçaient -35°) :
  buste droit, -36° et recul de 4 px (le repos) ; chaque pixel de buste penché redresse l'arme de 0,6° et l'avance de
  0,8 px, d'où la course (penchée de 5) à -33° sans recul, comme avant. Saut, sommet, chute et réception (buste
  droit) prennent donc l'arme du repos. `DOS_REPOS = None` rend l'ancienne règle (-45°, +2,4° par pixel).
- Plongeante : « la boule lumineuse au bout de l'aiguillon fait bizarre ; pas d'effet lumineux, mais quand
  l'aiguillon percute le sol, des effets beaux, travaillés et visibles ». Retirés du sprite : la lueur du dernier
  armé et l'éclat en étoile du contact (il garde l'onde et les éclats de pierre). L'impact est maintenant joué par la
  salle (signal `effet("onde")` de `sepale.gd`, branché sur `apercu._effet_arme` ; événement `plonge_impact` dans la
  page web) : deux ondes au sol (52 px, puis une plus courte 0,1 s après), onze à treize nuages de poussière (plus
  loin du côté du piqué, et une colonne qui monte de la pointe), 14 grains, **dix cailloux** de 1 à 2 px (trois gris
  de pierre) qui partent en cloche, surtout vers l'avant, retombent et rebondissent une fois, **des fissures** dans
  la pierre autour de la pointe (un petit cratère et quatre traits brisés, sombres, 1,3 s), et la secousse forte.
  Aucune lumière.
- Vérifié : planches 20/20, `cou_vide.py`, tests Godot et web, film Godot de la réception lourde et de la plongeante
  regardé image par image.

## 18. Nouvelle forme : la lance aux sépales (8 décembre 2026)
Retour de Raph après la vidéo « Week 1 » : l'aiguille fermée ressemblait trop à l'aiguillon (le « nail ») de Hollow Knight. Il a choisi
un nouveau dessin : `art/personnages/reference/sepale-lance-reference.jpg` (en haut l'estoc, en bas le repos). Consigne :
restituer la référence pixel par pixel, quasiment sans différence ; si la référence est trop fine pour le jeu, privilégier
la ressemblance de loin. Les gestes des coups ne changent pas, seulement l'arme.

### La lecture de la référence
- Ses pixels ont la taille de ceux du jeu : **1 pixel du jeu = 11 pixels de l'image** (mesuré par autocorrélation, puis
  la grille calée par la plus faible variance dans chaque case). Le héros de la référence a la même taille que le nôtre.
- La lance (de la main à la pointe, 41 px à allonge 0) : poignée gainée sous la main, un anneau de laiton, une perle
  claire, la hampe de bois (une bague claire, une sombre), le collier (deux bagues), la douille, puis la tête : le fer en
  losange, nervure sombre, pointe claire ; **deux sépales en feuille** au-dessus et au-dessous, écartés vers l'avant (celui
  du haut un pixel plus long : vue de trois quarts). Tête : 16 px de long, 11 de haut.
- Au repos : les deux sépales refermés contre le fer font **un bouton de trois feuilles** (le fer au milieu, le plus haut ;
  le sépale proche à gauche, au soleil ; le lointain à droite, dans l'ombre), sur une boule de laiton (le collier) ; la
  perle et la hampe plongent derrière la cape. Presque droit (-18°), à gauche de la capuche, la boule à hauteur d'épaule.

### Le dessin (`art/personnages/outils/lance.py`, `sepale.FERME_STYLE = "lance"`, `"fuseau"` rend l'ancienne)
- Grilles dessinées à la main, comme la capuche : `LANCE` (l'estoc), `LANCE_FERME` (sépales refermés, de profil),
  `BOUTON` (au dos). Comparées à la référence échantillonnée, en gros plan et à taille réelle, à chaque retouche.
- **Hampe télescopique** : les bagues sont ses joints ; `allonger` ajoute ou retire des colonnes de hampe nue (une bague
  claire tous les 7 px). Les portées de jeu ne changent pas (jab +82 px, balayage +98 px).
- **Rotation au pixel (RotSprite)** pour les angles des coups : la grille agrandie ×8 par Scale2x (les formes gardent leurs
  angles), tournée, ramenée au pixel ; raccourcie le long de l'axe quand l'arme fuit (`dessous`, le balayage). Pointe vers
  la gauche : la grille est retournée pour que le dessus reste en haut.
- **Au dos** (`anim_sepale.DOS_BOUTON`) : la boule 14 px derrière le col, à hauteur d'épaule ; le buste penché l'avance et
  la redresse un peu. Comme sur la référence, la boule et la hampe passent **devant** le bord de la cape, les feuilles
  restent derrière. Variantes du bouton essayées : trop large (feuille de gauche couchée), trop claire (« éventail ») ; le
  retenu suit les pointes mesurées sur la référence.

### L'ouverture : le mécanisme à plat (parade, planage)
Demande de Raph : un vrai système d'ouverture « avec des petits bras qui s'ouvrent », qui paraisse complexe mais se lise
simplement (on imaginera plus tard les bruits d'un parapluie mécanique). Tant que l'ouverture moyenne reste sous
`sepale.SEUIL_OUVERT` (0,5), l'arme est dessinée à plat dans son propre plan (`lance.mecanisme`) ; au-delà, la corolle 3D
habituelle prend le relais. Trois temps :
1. **déverrouillage** : les deux sépales se dressent à angle droit, puis se rabattent contre la hampe (dessinés à la main
   dans ces positions, `SEPALE_DRESSE`, `SEPALE_RABATTU` : tournés au pixel, ils tombaient en miettes) ;
2. **les petits bras** : le curseur de laiton remonte la hampe ; six entretoises beiges à articulation dorée poussent six
   nervures (trois par côté, `NERVURES_PROFIL`) qui sortent du collier, télescopiques ;
3. **la toile** : elle se déplie entre les nervures, d'abord en creux vers le collier, puis se tend ; l'angle atteint
   `ALPHA_FIN` (46°) à la fin du dessin à plat.
**Visible en jeu (retour de Raph, 8 décembre au soir : « on ne voit jamais le dépliement »)** : l'ouverture de parade
durait 0,10 s (4 images de 25 ms, une seule à plat). Le mécanisme a maintenant ses images, aux étapes `anim_sepale.MECA`
(verrou 0,06 · bras 0,14 · nervures 0,24 · toile 0,4) : parade 30 + 4×35 + 30 ms, **`temps_ouverture` 0,10 → 0,20 s**
(protection inchangée, dès 0,05 s) ; déploiement 35 + 35 + 4×40 ms avant les membranes tendues, **`temps_deploiement`
0,21 → 0,27 s** (la prise d'air arrive avec son image ; le déploiement depuis la garde repart de l'image 6). Le fer de
lance reste la pointe de l'ombrelle ouverte.

### Fermeture de parade (9 décembre)
Retour de Raph : l'arme plongeait pointe en bas (« comme une canne ») et on ne retenait que cette image. La fermeture
reste maintenant **horizontale, dans l'axe de la hampe**, et rejoue le mécanisme à l'envers : éventail à plat (0,48),
nervures (0,3), petits bras, verrou, puis refermée devant lui ; 5 images, **`temps_fermeture` 0,11 → 0,16 s**.
L'ancienne est gardée (`FERMETURE_PARADE_CANNE`).

### Repos au dos (8 décembre au soir)
Retour de Raph : un peu trop sur le côté, pas assez derrière le dos ; le haut un peu plus fin. Le bouton est 2 px plus
près du dos (`DOS_BOUTON` noeud −14 → −12) et ses sépales perdent une colonne à gauche (rangées −9 à −4 ;
`BOUTON_LIGNES_LARGE` garde l'ancienne grille).

### Vérifié
Planches 20/20, `cou_vide.py`, tests Godot et web (locomotion, coups, plongeante, manette), film Godot de la démonstration
du Sépale (jab, balayage, plongeante, parade, planage).

### Ce qui reste à faire
- La fermeture (0,77 et 0,93) passe encore par la corolle 3D, un peu hérissée : à reprendre si Raph le souhaite.
- Les bruitages du mécanisme (déverrouillage, bras, toile qui claque).
- Balayage : la lance tournée et en fuite se lit, sans retouche particulière (demande de Raph : qu'on reconnaisse l'arme).
