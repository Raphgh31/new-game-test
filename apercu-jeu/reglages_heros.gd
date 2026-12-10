class_name ReglagesHeros
extends Resource
## Tous les réglages de LOCOMOTION du héros (docs/locomotion.md). Les valeurs vivent dans reglages_heros.tres
## (modifiable dans l'inspecteur) ; la page web (web/index.html) en garde une copie : la modifier aussi.
## Les vitesses de marche et de course restent des constantes de heros.gd (MARCHE, COURSE, VIF) : elles sont
## liées à la cadence des images dessinées (une image tous les N pixels).
## Un mécanisme se coupe en mettant sa durée ou sa force à 0, ou son interrupteur à false.

@export_group("Sol")
@export var accel := 1207.5                ## px/s² ; la marche atteinte en 0,12 s (1050 × 1,15)
@export var frein := 1437.5                ## sans commande (1250 × 1,15)
@export var demi_tour := 2760.0            ## commande contraire à la vitesse (2400 × 1,15)

@export_group("Accroupi")
@export var accroupi := true               ## interrupteur ; bas tenu au sol (8 décembre, demande de Raph)
@export var vitesse_accroupi := 72.0       ## px/s : 0,5 × la marche (144), « pour l'instant », dit Raph
@export var hauteur_accroupi := 24.0       ## px de la boîte de collision accroupie (37 debout) : il passe sous 2 tuiles

@export_group("Saut")
@export var impulsion := -424.0            ## 93 px de haut avec les gravités ci-dessous
@export var gravite_montee := 1000.0
@export var gravite_descente := 780.0
@export var chute_max := 520.0             ## vitesse de chute plafonnée
@export var coupe_saut := 0.45             ## relâcher le saut pendant la montée : vitesse × cette valeur (saut court)
@export var coyote := 0.10                 ## s : on peut encore sauter après avoir quitté un rebord
@export var tampon_saut := 0.12            ## s : un saut demandé juste avant de toucher le sol part à l'atterrissage
@export var seuil_suspension := 70.0       ## |vy| sous laquelle on est au sommet (suspension)
@export var gravite_suspension := 0.6      ## × gravité au sommet, bouton tenu, en début de descente seulement
	## (la hauteur du saut ne change pas : 93 px)

@export_group("Air")
@export var accel_air := 1035.0            ## vers la vitesse visée, commande tenue (900 × 1,15)
@export var frein_air := 520.0             ## sans commande : l'élan se garde mieux qu'au sol (accel_air avant)
@export var frein_elan_air := 260.0        ## au-delà de la vitesse visée, dans le même sens (élan d'une ruée, d'un saut mural)
@export var gravite_rapide := 1.6          ## bas tenu en descente : × gravité (chute rapide)
@export var chute_rapide := 700.0          ## vitesse de chute plafonnée en chute rapide
@export var correction_coin := 4           ## px : en montée, un coin de plafond est contourné de 4 px au plus
@export var correction_rebord := 3         ## px : en l'air, un coin de rebord est franchi s'il dépasse de 3 px au plus
@export var marche := 8                   ## px : au sol, une marche aussi haute se monte et se descend en marchant (0 : aucune ; décors du 10 décembre)

@export_group("Réception")
@export var seuil_lourde := 500.0          ## vitesse de chute au-delà de laquelle la réception est lourde
@export var recuperation_lourde := 0.16    ## s au plus (à chute_rapide) : vitesse au sol réduite après une réception lourde
@export var vitesse_recuperation := 0.45   ## × la vitesse visée pendant la récupération

@export_group("Murs")
@export var glissade_murale := true        ## interrupteur : glissade et saut mural
@export var glisse_mur := 95.0             ## vitesse de glissade (px/s)
@export var frein_mur := 1400.0            ## la chute est freinée jusqu'à la glissade
@export var hauteur_mur := 26.0            ## px de mur nécessaires sous les épaules (un rebord de 16 px ne suffit pas)
@export var decroche_mur := 0.10           ## s : commande opposée tenue avant de lâcher le mur
@export var grace_mur := 0.08              ## s : saut mural encore possible après avoir quitté le mur
@export var saut_mural_x := 180.0          ## px/s, à l'opposé du mur
@export var saut_mural_y := -380.0         ## px/s
@export var blocage_mural := 0.10          ## s : la commande vers le mur est presque sans effet (on décolle franchement)
@export var accel_blocage := 260.0         ## px/s² pendant le blocage
@export var sauts_muraux := 1              ## sauts muraux avant de retoucher le sol (7 décembre, retour de Raph : un seul, pas d'enchaînement)
@export var endurance_mur := 2.5           ## s de glissade en tout avant de lâcher (rendue au sol)
@export var fin_glissade := 0.6            ## s de la fin où les mains cèdent : la glissade accélère
@export var glisse_fin := 210.0            ## vitesse de glissade juste avant de lâcher (px/s)

@export_group("Ruée (dash)")
@export var ruee := true                   ## interrupteur
@export var vitesse_ruee := 470.0          ## px/s (430 avant le retour de Raph du 7 décembre)
@export var duree_ruee := 0.17             ## s, gravité coupée
@export var fin_ruee := 0.05               ## s de la fin où la vitesse redescend vers la sortie
@export var sortie_ruee := 1.0             ## × vitesse de course si la commande est tenue, sinon × marche
@export var recharge_ruee := 0.38          ## s entre deux ruées
@export var tampon_ruee := 0.10            ## s
@export var ruees_en_l_air := 1            ## rendues au sol et au mur

@export_group("Sensations")
@export var secousse_lourde := 2.5         ## px de secousse à la réception lourde (1,5 avant le retour de Raph du 7 décembre)
@export var arret_sur_image_lourde := 0.0  ## s (0 : aucun ; une réception n'est pas un coup)
