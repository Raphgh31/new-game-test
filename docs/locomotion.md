# Locomotion du héros : audit, architecture, mécaniques (7 décembre 2026)

Demande de Raph : un système de locomotion et d'animation « professionnel ». Les références sont Hollow Knight
(précision, sobriété), Ori (souplesse), Dead Cells (impacts), Celeste (contrôle aérien) et Nine Sols
(transitions). Il faut **préserver** ce qui est validé : marche, course, coups du Sépale, planage, parade.
Ce document fait d'abord l'audit, puis décrit ce qui a été fait le 7 décembre. Il dit aussi ce qui reste
provisoire et ce qui n'a pas été fait, avec la raison.

Vocabulaire : le « parapluie » ou la « lame-parapluie » de la demande est **le Sépale mécanique**, la fleur
repliable (`docs/sepale-mecanique.md`). Son lien avec l'ombrelle du père n'est pas encore décidé
(`docs/univers.md`).

## 1. Audit (état avant le 7 décembre, soir)

| Sujet | Ce qui existe | Fichiers |
|---|---|---|
| Moteur | Godot 4.7.2, GDScript ; aperçu jouable = une salle grise de 960 × 540 ; **copie web** à l'identique (JavaScript, même physique, même animateur) | `apercu-jeu/`, `apercu-jeu/web/index.html` |
| Corps | `CharacterBody2D`, boîte 18 × 37, `move_and_slide` ; vitesses en constantes | `heros.gd` |
| Collisions | `StaticBody2D` rectangulaires (sol, deux murs d'écran, trois rebords de 16 px, promontoire) ; la page web refait les mêmes boîtes à la main | `apercu.gd` (`_murs`), web `solides` |
| Animation | **image par image, générée en Python** (aucun PNG retouché) ; deux feuilles : déplacements (96 × 96) et Sépale (208 × 152) ; un animateur qui **regarde** l'état physique et choisit l'image, sans jamais toucher aux commandes | `art/personnages/outils/anim_heros.py`, `anim_sepale.py` ; `animateur_heros.gd` |
| Animations de déplacement | repos (respiration), regard, marche, course, élan, décollage, montée, sommet, descente (et leurs variantes « en mouvement »), chute, réception, réception en courant, arrêt, arrêt après la marche, demi-tour | `docs/animations-heros.md` |
| Animations du Sépale | jab, fente éclair, balayage, rangement, estoc aérien plié, plongeante en diagonale, riposte, estoc plongeant, parade (ouverture, garde, impact, parfaite, fermeture), planage (table 5 × 5 d'inclinaisons, descente, demi-tour en vol), déploiement, fermeture en vol, atterrissage plané | `docs/sepale-mecanique.md` |
| États | locomotion **implicite** (au sol ou non) ; l'arme a sa machine d'états explicite, avec priorités et tampon (`sepale.gd`) | `heros.gd`, `sepale.gd` |
| Entrées | clavier et manette (DualSense), dans `apercu.gd` (`_touches`) et dans la page web | |
| Caméra | **aucune** : la salle tient dans l'écran ; la page web a un gros plan ×2 et ×3 qui suit le héros | |
| Effets | arrêt sur image, secousse, vibration, gerbe, étoile, anneau, onde de choc, traits de vitesse, vent du planage ; aucun son (seulement des signaux `son`) | `apercu.gd`, `sepale.gd` |
| Saut déjà présent | hauteur variable (relâcher coupe ×0,45), gravité plus douce en descente, chute plafonnée | |
| « Capture du vent » déjà présente | la **colonne d'air** de la salle porte le Sépale ouvert (`courant`, `courant_montee`, `courant_vitesse_max`) | `sepale.gd` (`vertical_plane`), `apercu.gd` |

Ce qui manquait : coyote, tampon de saut, sommet suspendu, chute rapide, réception lourde, élan gardé en l'air,
correction des coins, murs, ruée, réglages centralisés, poussière.

## 2. Architecture

Deux couches d'états, chacune avec sa machine. Elles ne se contredisent pas, car **l'arme prime** :

1. **Locomotion** (`heros.gd`, variable `etat`) : `sol` · `air` · `mur` · `ruee`.
2. **Arme** (`sepale.gd`, variable `etat`) : `range` · `rangement` · `estoc` · `ouverture`, `garde`, `impact`,
   `parfaite`, `fermeture` · `deploiement`, `planage`, `fermeture_vol`, `atterrissage`.

`Heros._libre()` est vrai quand l'arme est rangée (`range` ou `rangement`). Sinon, aucune mécanique de
locomotion nouvelle ne commence (glissade, saut mural, ruée, chute rapide). Une parade ou un coup ne peut donc pas
être interrompu par la locomotion, et le planage ne s'accroche pas aux murs.

L'animateur reste un **observateur** : il lit `corps.etat`, la vitesse et l'état de l'arme, puis choisit l'image.
Ordre de priorité de l'affichage :

1. une animation de l'arme ;
2. la vitrine (touches 1 à 0) ;
3. la glissade ou la ruée (image provisoire tenue) ;
4. au sol / en l'air (logique d'avant, inchangée).

La marche ou la course ne peuvent pas prendre le dessus en l'air : `_au_sol` n'est appelé que si le corps touche
réellement le sol.

### Les états de locomotion

| État | Entrée | Sortie | Physique | Image |
|---|---|---|---|---|
| `sol` | le corps touche le sol (`is_on_floor`) | quitter le sol, ruée | accélération, frein et demi-tour au sol ; vitesse réduite un instant après une réception lourde | repos, marche, course, arrêts, demi-tour, réceptions (inchangés) |
| `air` | quitter le sol, saut, saut mural, fin de ruée en l'air | sol, mur, ruée | gravités montée / descente, sommet suspendu, chute rapide, contrôle aérien, élan gardé, correction des coins | élan, décollage, montée, sommet, descente, chute (inchangés) |
| `mur` | en l'air, arme rangée, commande **vers** un mur assez haut (26 px sous les épaules), vitesse verticale > −40 | sol ; mur perdu ; arme sortie ; commande opposée tenue 0,10 s ; saut mural ; ruée | chute freinée jusqu'à 95 px/s, plaqué au mur ; ruée rendue | **provisoire** : descente, image 2, tournée à l'opposé du mur |
| `ruee` | appui ruée (tampon 0,10 s), recharge finie, au sol ou ruée en l'air restante, arme rangée | durée écoulée ; mur touché ; saut (au sol ou pendant le coyote) | 430 px/s en ligne droite, gravité coupée, 0,17 s ; les 0,05 dernières secondes redescendent vers la vitesse de sortie | **provisoire** : course, image 3 (suspension), tenue ; traînée de silhouettes |

### Priorités et transitions particulières
- Saut : en l'air, **bas + saut** reste la plongeante (`sepale.gd` passe avant). La plongeante « oublie » le saut
  demandé (`oublier_saut`) : pas de rebond parasite à l'atterrissage.
- Saut demandé en l'air (tampon) : il part à l'atterrissage s'il est encore frais (0,12 s). Il part aussitôt contre
  un mur ou pendant le coyote.
- Ruée : interdite pendant les coups, la garde et le planage. Elle termine un `rangement` en cours. Un estoc demandé
  pendant la ruée attend dans le tampon de l'arme (0,15 s) et part juste après.
- Saut mural : il regarde où il part (pas vers le mur) pendant le blocage, même si la commande pousse encore vers
  le mur.

## 3. Mécaniques (toutes dans `reglages_heros.tres`, copie dans la page web)

| Mécanique | Réglage | Valeur | Commentaire |
|---|---|---|---|
| Coyote | `coyote` | 0,10 s | saut encore possible après avoir quitté un rebord |
| Tampon de saut | `tampon_saut` | 0,12 s | demandé avant de toucher le sol ; déjà relâché → **saut court** (20 px) |
| Hauteur variable | `coupe_saut` | ×0,45 | une seule coupe par saut (avant, un saut tamponné pouvait être coupé deux fois) |
| Sommet suspendu | `seuil_suspension`, `gravite_suspension` | 70 px/s, ×0,6 | bouton tenu, **en début de descente seulement** : la hauteur reste 93 px, le sommet dure 3 images de plus |
| Contrôle aérien | `accel_air` | 1035 px/s² | inchangé |
| Élan gardé en l'air | `frein_air`, `frein_elan_air` | 520, 260 px/s² | sans commande, l'élan se perd deux fois moins vite qu'avant ; au-delà de la vitesse visée (course, ruée, saut mural), il se garde |
| Chute rapide | `gravite_rapide`, `chute_rapide` | ×1,6, 700 px/s | bas tenu en descente ; deux traits de vitesse très discrets |
| Réception lourde | `seuil_lourde`, `recuperation_lourde`, `vitesse_recuperation` | 500 px/s, 0,16 s au plus, ×0,45 | poussière plus forte, secousse de 1,5 px, vibration ; vitesse au sol réduite proportionnellement à l'impact |
| Correction des coins | `correction_coin`, `correction_rebord` | 4 px, 3 px | la tête qui accroche le coin d'un plafond glisse de côté ; le pied qui bute sur un coin de rebord monte ; jamais à travers (tests de déplacement avant) |
| Glissade murale | `glissade_murale`, `glisse_mur`, `frein_mur`, `hauteur_mur`, `decroche_mur` | oui, 95 px/s, 1400, 26 px, 0,10 s | le flanc d'un rebord de 16 px n'est pas un mur |
| Saut mural | `saut_mural_x`, `saut_mural_y`, `blocage_mural`, `accel_blocage`, `grace_mur` | 180, −380 px/s, 0,10 s, 260, 0,08 s | un seul mur se grimpe (essai : 314 px jusque sous le promontoire ; 215 px/s et 0,14 s l'éloignaient de 43 px et il ne montait que de 260 px) |
| Ruée | `ruee`, `vitesse_ruee`, `duree_ruee`, `fin_ruee`, `sortie_ruee`, `recharge_ruee`, `ruees_en_l_air` | oui, 430 px/s, 0,17 s, 0,05 s, ×1 la course, 0,38 s, 1 | environ 78 px ; horizontale seulement (la plongeante couvre déjà la diagonale vers le bas) ; sauter pendant la ruée garde l'élan |

**Commandes** : ruée = **E** au clavier, **L1** à la manette (le seul bouton libre : R1 et R2 courent déjà) ;
chute rapide = **bas** tenu en l'air ; glissade = pousser vers le mur ; saut mural = saut contre le mur.

**Effets** (`apercu.gd`, `_evenement` ; page web `evenementSalle`). Le héros émet `evenement(nom, ou, force)`.
La salle en tire de la poussière (grains de 1 à 2 px, couleur de la pierre) au saut, à la réception (à partir
d'un tiers de la vitesse lourde), à la réception lourde, au dérapage (arrêt de course, demi-tour), au saut mural,
contre le mur en glissade et au départ de la ruée. Ajoutons la secousse et la vibration de la réception lourde,
les traits de la chute rapide et la traînée de la ruée (trois silhouettes unies couleur crème, derrière le héros,
0,14 s). Tous sont réglés pour ne jamais cacher les pieds ni la silhouette.

## 4. Ce qui est PROVISOIRE (à dire à Raph, à remplacer)
- ~~Glissade murale et ruée sans poses dessinées~~ : dessinées le 7 décembre (§ 10). `PROVISOIRE` ne sert plus que
  de secours si la feuille n'a pas leurs rangées.
- Le saut mural joue l'élan et la montée du saut normal.

## 5. Assets à dessiner (générateur Python, planche de variantes d'abord)
Par ordre de priorité. Chaque animation passe par la méthode habituelle : variantes côte à côte, choix de Raph,
puis intégration.
1. ~~**Glissade murale**~~ (fait le 7 décembre, § 10). Reste l'**entrée** (1 image de contact qui écrase).
2. **Saut mural** (3 à 4 images) : compression contre la paroi, poussée des jambes, rotation du buste, extension.
3. ~~**Ruée**~~ (fait le 7 décembre, § 10, sans *smear*).
4. ~~**Réception lourde**~~ (fait le 8 décembre, § 11 : la réception normale, pliée de 2 px de plus).
5. **Chute rapide** (2 images) : corps groupé, pointe vers le bas (aujourd'hui : la chute normale, plus deux traits).
6. **Dérapage** (2 images) en plus de l'arrêt et du demi-tour existants : seulement si Raph trouve l'arrêt actuel
   trop doux après une ruée.
7. Le **Sépale porté** qui suit avec retard en ruée et en saut mural : il suit déjà le buste avec une image de
   retard (`anim_sepale.dessiner_porte`) ; il faudra ses images sur les nouvelles poses.

## 6. Étudié et pas fait (raison)
- **Salto** : rien dans les contrôles actuels ne le réclame. Il demanderait une rotation dessinée (une rotation de
  sprite est exclue : jamais de demi-pixel ni de rotation dans ce projet). À reprendre si un double saut existe.
- **Accrochage aux rebords** : il change le *level design* (hauteurs de saut, rebords « accrochables »). Raph veut
  fixer les capacités et la carte avant de coder (`CLAUDE.md`). Le test de mur (deux rayons) en est la base.
- **Rebond du Sépale (pogo)** : la plongeante existe déjà (piqué, impact, onde). Un rebond sur un ennemi
  demande des ennemis. À décider : la plongeante rebondit-elle, ou un coup vers le bas distinct ?
- **Rotation offensive (spin)** et **appui sur le Sépale (vault)** : nouvelles capacités, donc décision de
  game design et planche d'abord ; aucune géométrie de la salle ne les exige.
- **Capture du vent** : l'architecture existe déjà (colonne d'air, `courant`). Rien n'a été inventé de plus.
- **Smear frames** : à dessiner sur une image au plus (départ de la ruée) ; pas de déformation automatique.
- **Squash & stretch** : déjà dessiné dans les poses (élan, réceptions) ; aucune déformation d'échelle du sprite
  (elle casserait la grille de pixels).
- **Ruée verticale ou diagonale** : non. La plongeante couvre le bas ; vers le haut, elle doublerait le saut mural
  et le planage. À rediscuter si une capacité le demande.
- **Arrêt sur image à la réception lourde** : réglage prêt (`arret_sur_image_lourde`), laissé à 0 (une réception
  n'est pas un coup).
- Caméra : aucune dans l'aperçu (salle fixe). Pas de caméra inventée.

## 7. Vérifié (7 décembre)
- `outils/test_locomotion.gd` (Godot, 24 cas) et `outils/test_locomotion_web.js` (page web, 12 cas) : coyote,
  tampon (entier et court), saut de 93,5 px, glissade et regard opposé au mur, saut mural, escalade d'un mur,
  flanc de rebord refusé, ruée (départ, distance, une seule en l'air, gravité coupée), saut pendant la ruée (élan
  gardé), chute rapide, réception lourde, correction de coin (2 px oui, 8 px non), plongeante intacte et sans saut
  parasite, Sépale ouvert qui ne s'accroche pas ; 390 px sans débordement ; aucune erreur JavaScript.
- Démonstration des déplacements (`outils/journal.sh`) : mêmes états, mêmes positions au sol, même saut (93,5 px) ;
  le sommet dure 3 images de plus (suspension). Démonstration du Sépale : identique image par image jusqu'au
  dernier planage, où l'élan gardé change un peu la trajectoire.
- `test_manette.gd`, `test_manette_web.js`, `test_web.js`, `test_plongeante_web.js` : inchangés, sauf un point.
  Dans `test_plongeante_web.js`, un appui instantané (appui et relâchement dans la même image) donnait un saut
  entier sur la page web. Il donne désormais le saut court, comme dans Godot. Le test tient donc le saut pour
  mesurer le piqué : 24 px, perché à 26 px, comme avant.
- Rendu réel (film Godot sous `xvfb-run`, captures web ×3) : traînée derrière le héros, poussière visible sans
  cacher les pieds.

## 8. Retour en arrière
- Tout est dans `reglages_heros.tres`. Pour retrouver le héros d'avant : `coyote` 0, `tampon_saut` 0,
  `gravite_suspension` 1, `frein_air` = `accel_air`, `frein_elan_air` = `accel_air`, `gravite_rapide` 1,
  `chute_rapide` 520, `correction_coin` 0, `correction_rebord` 0, `recuperation_lourde` 0,
  `glissade_murale` false, `ruee` false (et la même chose dans `RH`, page web).
- Version d'avant : commit da6fcf2.

## 9. À juger en jouant (Raph)
Retours du 7 décembre : voir § 10. Reste à juger :
Vitesse et durée de la ruée (78 px, est-ce assez ?) ; vitesse de glissade (95 px/s) ; force et blocage du saut
mural ; chute rapide (700 px/s) ; coyote et tampon (perceptibles seulement quand ils manquent) ; élan gardé en
l'air (sauts en course plus longs si l'on lâche la direction) ; quantité de poussière ; L1 pour la ruée.

## 10. Retour de Raph (7 décembre)
Raph a joué sur le site. Ses mots, puis ce qui a été fait.
- **Ruée et saut mural : capacités de départ** (pas à débloquer). **L1 pour la ruée** lui va pour l'instant.
- « Le dash un tout petit peu plus rapide » : `vitesse_ruee` 470 px/s (430) ; durée inchangée, 84 px parcourus au
  sol au lieu de 78.
- « Le personnage un peu plus bas ; les animations du dash sont bien mais trop légères » : **poses de ruée
  dessinées** (`anim_heros.RUEE`, rangée `ruee`). Le corps descend de 7 px, le buste se couche (penché de 10), la
  jambe lointaine file tendue derrière, le genou proche remonte devant, la cape à l'horizontale. Départ (30 ms, il
  se tasse), deux images de tenue (60 ms chacune, la cape ondule), sortie (60 ms, la dernière tenue jusqu'à la fin
  de la ruée). Variantes comparées : « fente » (fente basse, moins basse), « ramasse » (jambes repliées, illisible
  en petit), « plonge » **retenue** (la plus basse et la plus tendue) ; `RUEE_STYLE` pour changer.
- Glissade : « elle ressemble trop au personnage debout ; plus travaillée et plus cohérente » : **poses dessinées**
  (`GLISSADE_MUR`, 3 images en boucle de 110 ms). Il tourne le dos au mur, le pied lointain plaqué contre la paroi,
  genou plié, l'autre jambe pendante, le corps tassé de 4 px ; **le frottement tire la cape vers le haut**, à plat
  contre la paroi (`leve` 120). Essais écartés : la cape couchée en arrière (elle entrait dans le mur), relevée à
  145° et plus (elle disparaît derrière la capuche), une main au mur (le bras se lit comme un bâton), accroupi
  genou devant (le corps devient un paquet).
- « Il faut une fin : au bout de 2-3 secondes, il lâche et tombe » : **endurance** de 2,5 s de glissade
  (`endurance_mur`, cumulée jusqu'au retour au sol : lâcher et se raccrocher ne la remet pas à zéro). Pendant les
  0,6 dernières secondes (`fin_glissade`), les mains cèdent : la glissade accélère jusqu'à 210 px/s (`glisse_fin`)
  et l'animation passe à `glissade_cede` (2 images serrées de 60 ms : le pied glisse plus bas, il se tasse, la cape
  tremble). Puis il lâche (événement `lache` : un peu de poussière contre la paroi, une petite vibration), sans saut
  mural possible ni nouvelle glissade avant le sol.
- « Un saut mural au plus, qu'on ne puisse pas les enchaîner » : `sauts_muraux` 1, rendu au sol. Après le saut
  mural, il ne s'accroche plus à aucun mur avant de retoucher le sol (on ne grimpe plus un mur, et pas de
  rebond entre deux murs). Choix fait plutôt que « il glisse mais ne peut pas sauter », qui donnerait une
  commande sans effet.
- Réception lourde : « augmente un peu les effets (onde, poussière) » : 16 à 22 grains plus rapides (au lieu de 8 à
  12) et une seconde bouffée basse, une **onde au sol** (la moitié haute d'une ellipse aplatie, crème, qui
  s'élargit en 0,3 s jusqu'à 30 à 44 px de rayon, s'efface et passe en pointillé ; `ondes` dans `apercu.gd` et la
  page web), secousse de 2,5 px (1,5).
- « Le saut normal est presque le même qu'en réception lourde : remets la réception d'avant » : la réception
  normale ne soulève plus de poussière (c'était le seul ajout du 7 décembre au soir ; l'animation n'avait pas
  changé). Seule la réception lourde (chute de plus de 500 px/s, en pratique une chute rapide ou une longue chute)
  a ses effets.
- Retour suivant (7 décembre, soir) : « on ne voit encore quasiment rien des halos de poussière ». En plus des grains
  et de l'onde, la réception lourde soulève des **nuages** (`nuages` et `_bouffer` dans `apercu.gd`, copie web) :
  six à huit bouffées rondes et pleines, couleur de la pierre (le haut plus clair, le bas plus sombre), qui partent
  des deux côtés au ras du sol, gonflent de 2 à 6 ou 8 px de rayon en roulant, freinent, et s'effacent en tramé en
  une demi-seconde ; deux plus lentes près des pieds. Dessinées devant le héros (elles voilent un peu ses pieds).
  Connu : sur le bord d'un rebord, les nuages qui dépassent flottent dans le vide (ils gardent la hauteur du sol).
- L'enchaînement au sol (jab, balayage, et la longueur des coups) : `docs/sepale-mecanique.md` § 17.

### Vérifié
`outils/test_locomotion.gd` 31 cas (dont : un seul saut mural entre deux passages au sol, lâcher au bout de 2,52 s,
glissade accélérée à 206 px/s avant, pas de nouvelle glissade avant le sol, les poses dessinées jouées) ;
`outils/test_locomotion_web.js` 14 cas ; `test_web.js`, `test_plongeante_web.js`, `test_manette.gd`,
`test_manette_web.js` sans erreur ; film Godot regardé (ruée, glissade jusqu'au lâcher, réception lourde et son
onde) ; planches 20/20.

### Ce qui reste imparfait
- Dans la salle d'essai, les grands murs sont les bords de l'écran : la glissade y est à moitié hors champ. Une
  vraie paroi dans la salle aiderait à juger la pose (à décider).
- En glissade, le Sépale porté au dos dépasse en diagonale vers le mur (il entre de quelques pixels dans la
  paroi) : il garde sa place sanglée ; à revoir avec le Sépale porté sur les nouvelles poses (§ 5, point 7).
- Le saut mural joue toujours l'élan et la montée du saut normal.

## 11. Réception lourde : sa propre animation (8 décembre)
Elle jouait la réception normale : « ça fait comme un saut normal ». Rangée `reception_lourde` de la feuille, jouée
quand la chute dépasse `seuil_lourde` (500 px/s : une chute rapide ou une longue chute), avant la réception de
course ; les effets (onde, nuages, secousse, vibration) ne changent pas.
- **Variantes montrées** (`anim_heros.RECEPTIONS_LOURDES`, gardées dans le code) : « accroupi » (tassé sur place,
  buste droit), « plonge » (buste et tête qui plongent en avant), « genou » (genou arrière presque au sol), toutes
  sur quatre images (impact, fond, rebond, relevé) avec la cape étalée derrière jusqu'au sol et le Sépale qui
  rebondit au dos. Retour de Raph en cours de route : « les genoux ne sont pas obligés d'apparaître pour la position
  accroupie, la tunique est plus longue ; il faut cependant qu'on lise bien la posture ». D'où la **tunique basse**
  (`_tunique_basse`) : accroupi, elle s'évase et se pose juste au-dessus des pieds au lieu de pendre comme un sac.
- **Choix de Raph** : « garde l'actuel mais plie un tout petit peu plus les jambes et le corps sous l'effet de la
  chute ». `RECEPTION_LOURDE_STYLE = "actuel_plie"` : les quatre images de la réception normale, enfoncées de
  `PLI_LOURDE` = 2 px (jambes : `bob` +2, buste : `cou_dy` +1) à l'impact et au fond, +1 au rebond, rien au relevé.
  La cape se raccourcit d'autant (sinon elle cache les pieds), la tunique est la tunique basse, resserrée.
  Essayés côte à côte : +1 (à peine visible), +2 retenu, +3 (il commence à s'écraser).
- Commande : l'impact et le fond (deux premières images) se voient toujours ; ensuite marcher interrompt, comme la
  réception normale ; lâcher les touches mène à l'arrêt de marche.
- Le Sépale au dos peut maintenant suivre un rebond dessiné (clé facultative `dos` : dx, dy, degrés, dans
  `anim_sepale.porte_dos`) ; seules les variantes écartées s'en servent, la retenue suit le buste comme avant.
- Démonstration Godot : une chute rapide (bas tenu, de tout en haut) à la fin de `_demo()`, pour le film.

### Vérifié
`outils/test_locomotion.gd` (la vérification « l'animation de réception entière » devient « sa propre animation ») et
`outils/test_locomotion_web.js` (même vérification ajoutée) sans échec ; `test_web.js`, `test_plongeante_web.js`,
`test_manette.gd`, `test_manette_web.js`, `journal.sh` sans erreur ; `cou_vide.py` 0 vide ; planches 20/20 ;
film Godot regardé (images 916 à 960 : chute à 700 px/s, quatre images, poussière, relevé).

## 12. Accroupi (8 décembre)
Demande de Raph : « les animations accroupies, quand le personnage doit passer sous des obstacles un peu trop bas :
il va un peu plus lentement et il est tassé sur lui-même, recroquevillé […] analyse bien les mouvements et la
physionomie du personnage ».

### Physionomie
La capuche, rigide, fait près de la moitié de sa hauteur (26 px sur 55) : c'est le corps dessous qui se replie.
Les hanches descendent presque au sol (`bob` 8 : les jambes de 12 px sont pliées à fond), le buste se tasse
(`cou_dy` 5) et se penche (5), la capuche s'enfonce dans les épaules (`tete` dy 4) et avance : le dos s'arrondit.
39 px de haut, capuche et contour compris (34 sous un plafond bas, pointe pliée).

### Ce que Raph a choisi
- Trois styles montrés côte à côte (`anim_heros.ACCROUPIS`, gardés dans le code) : « coque » (dos rond, cape en
  carapace), « bas » (plus écrasé, pointe couchée, 34 px), « redresse » (moins penché, cape drapée, 40 px), puis
  « coque_courte » (cape raccourcie pour montrer les pieds).
- Raph : la version où **on ne voit absolument pas les jambes** (« coque », cape jusqu'au sol, tunique basse) ;
  **relevé d'un pixel** (« enfoncé de quelques pixels dans le sol, c'est bien, mais un peu trop ») : `dy` -1 sur
  tout le dessin (corps et Sépale, `mouvement.decaler`) ; le bas du dessin est maintenant à la même rangée que les
  pieds debout. Vitesse **0,5 × la marche** (72 px/s) « pour l'instant », à rejuger en jouant.
- Pour que rien ne dépasse : la tunique basse descend jusqu'au sol et s'élargit (elle est dessinée par-dessus les
  jambes), sans pli à l'ourlet (le pli faisait une encoche où passait un pied) ; les pieds dessinés sont resserrés
  (de +5 à -5 px). Vérifié image par image : aucun pixel de jambe ni de pied, aucun trou dans la silhouette.

- **Le bas fermé** (retour de Raph : « on a l'impression qu'il est coupé en bas, il n'y a pas de pixel noir ») :
  le tissu touchait le bas de la case avant le contour, et le décalage d'un pixel vers le haut venait après : la
  dernière rangée n'avait pas de trait. Maintenant (pose `au_sol`, `mouvement.dessiner`), rien ne passe sous la
  rangée du sol, et le contour ferme le bas comme sous les pieds debout : la cape et la tunique sont **posées**
  au sol, on comprend que le corps continue dessous. Essai écarté : un bout de pied qui dépasse sous l'ourlet
  (`orteils`, gardé dans le code), détaché et peu lisible.
- **La pointe de la capuche pliée sous un plafond bas** : à découvert, il garde sa pointe levée (39 px de haut) ;
  quand un plafond passe sous elle (`heros.plafond_bas`, 40 px), elle se plie contre lui en deux temps de 0,07 s
  (`capuche.PLIS` : -2, à moitié, 37 px ; -3, écrasée et rabattue sur la nuque, la capuche enfoncée d'un pixel de
  plus, 34 px), et se relève de même. L'animateur passe d'une rangée à l'autre (`accroupi_pli1`, `_pli2`,
  `accroupi_marche_pli1`, `_pli2`) à la même image : le pas et la respiration continuent. Pressée, la pointe ne bat
  plus. Variantes montrées : pointe basse (38 px), rabat (37), rabat long, écrasée.

### Les animations (`accroupi_entree`, `accroupi`, `accroupi_marche`, `accroupi_sortie`)
Règle : d'une image à la suivante, rien ne bouge de plus d'un pixel (hors entrée et sortie) ; chaque mouvement
secondaire suit celui qui le cause avec une image de retard : le corps, puis la capuche, puis sa pointe et la cape.
- **Entrée** (4 images, 270 ms) : il plie d'un coup ; la cape, restée en l'air, se soulève par rapport au corps
  qui descend ; il descend un pixel trop bas, puis se pose.
- **Repos** (4 images, 1,88 s, en boucle) : l'inspiration soulève le buste d'un pixel ; la pointe de la capuche
  reste en arrière d'une image ; la cape se gonfle à peine.
- **Marche** (8 images, deux pas, au pas : une image tous les 7 px, 10 images/s à 72 px/s) : on ne voit pas les
  jambes, alors tout passe par le corps : il descend d'un pixel à l'appui, le buste avance d'un pixel à la poussée ;
  la capuche suit le corps avec une image de retard ; la cape avec deux (elle se soulève quand le corps vient de
  descendre, l'ourlet traîne pendant la poussée, une onde court le long du pan) ; la pointe se relève quand la
  capuche descend.
- **Sortie** (2 images, 130 ms) : le buste se relève, la cape reste basse un instant, puis la pose debout.

### Le jeu (`heros.gd`, copie dans la page web)
- Bas tenu **au sol**, l'arme rangée : il s'accroupit (en l'air, bas garde la chute rapide et la plongeante).
- Boîte de collision de `hauteur_accroupi` = 24 px (37 debout), la base aux pieds : il passe sous 2 tuiles.
- Il se relève dès que bas est lâché ou qu'il quitte le sol, **seulement si la boîte debout tient** : sous un
  plafond trop bas, il reste accroupi (et ne saute pas : le saut reste en tampon).
- Ni course ni ruée accroupi ; l'arme reste rangée (un estoc demandé attend).
- La marche basse de droite des deux salles (32 px sous elle) ne se passe qu'accroupi. Démonstration Godot : il
  bute contre elle, s'accroupit, passe dessous et se relève de l'autre côté (fin de `_demo()`).
- Réglages : `accroupi`, `vitesse_accroupi`, `hauteur_accroupi` (`reglages_heros.tres`, copie `RH`).

### Vérifié
`test_locomotion.gd` (11 cas d'accroupi) et `test_locomotion_web.js` (8 cas) : 0 échec ; `test_web.js`,
`test_plongeante_web.js`, `test_manette.gd`, `test_manette_web.js`, `journal.sh` sans erreur ; `cou_vide.py` 0 ;
planches 20/20 ; film Godot regardé (images 1020 à 1190) ; capture de la page web sous la marche basse.
Piège : après un changement de feuille, Godot sans écran garde l'ancienne image importée (les nouvelles rangées
sont vides) : `godot --headless --path apercu-jeu --import` avant de filmer.

### À juger en jouant
La vitesse (0,5 × la marche) ; si la pointe de la capuche qui effleure le plafond gêne ; frapper accroupi (non pour
l'instant) ; faut-il pouvoir se laisser glisser accroupi après une course (glissade au sol) ?

**Bas de l'accroupi, suite (8 décembre au soir)** : retour de Raph, « on a un peu l'impression qu'il est coupé ». Le bout
du pied avant dépasse de l'ourlet, posé au sol (3 px, 2 au-dessus) : `mouvement.BAS_ACCROUPI = "gros_pied"`, variantes
gardées (plat, arrondi, pied, pied_arrondi, gros_pied_arrondi).
