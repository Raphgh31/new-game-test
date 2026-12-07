class_name ReglagesSepale
extends Resource
## Tous les réglages de jeu du Sépale mécanique (docs/sepale-mecanique.md, section 6).
## Les valeurs vivent dans reglages_sepale.tres (modifiable dans l'inspecteur) ;
## la page web (web/index.html) en garde une copie : la modifier aussi.

@export_group("Planage")
@export var gravite_planage := 260.0        ## px/s² sous le Sépale ouvert, en descente
@export var chute_max_planage := 62.0       ## vitesse de chute plafonnée (px/s)
@export var vitesse_planage := 172.0        ## vitesse horizontale visée (plus que la marche, moins que la course)
@export var accel_planage := 552.0      ## 7 décembre : ×1,15 comme la marche (150 et 480 avant)
@export var frein_planage := 300.0          ## sans commande
@export var frein_elan := 120.0             ## au-delà de vitesse_planage (élan de course gardé)
@export var prise_d_air := -40.0            ## vitesse verticale donnée à la prise d'air (une fois par saut)
@export var temps_deploiement := 0.21       ## de l'appui à la prise d'air (s) ; la gravité normale avant
@export var frein_ouverture := 1600.0       ## sans prise d'air (déjà prise), la chute est freinée jusqu'au plafond
@export var delai_fermeture := 0.18         ## fermeture en vol : durée avant la chute libre
@export var delai_reouverture := 0.25       ## après une fermeture en vol
@export var raideur_inclinaison := 60.0     ## ressort du corps (suit la commande)
@export var amorti_inclinaison := 11.0
@export var raideur_sepale := 28.0          ## ressort du Sépale (suit le corps, avec retard)
@export var amorti_sepale := 7.0
@export var courant_montee := 820.0         ## poussée d'une colonne d'air (px/s²)
@export var courant_vitesse_max := 150.0    ## vitesse de montée plafonnée dans une colonne d'air
@export var attente_descente := 1.0         ## sans commande, après ce temps : la pose de longue descente

@export_group("Parade")
@export var temps_ouverture := 0.10
@export var protege_des := 0.05             ## protégé dès la moitié de l'ouverture
@export var fenetre_parfaite := 0.13        ## appui moins de 130 ms avant le coup
@export var recul_parade := 110.0
@export var blocage_impact := 0.20
@export var duree_parfaite := 0.24
@export var temps_fermeture := 0.11
@export var vitesse_garde := 52.0
@export var riposte_prete := 0.5            ## après une parade parfaite, la riposte reste prête (s)
@export var rebond_parfaite_air := -160.0   ## parade parfaite en l'air : petit rebond vers le haut

@export_group("Estoc")
@export var anticipation_1 := 0.07
@export var coup_1 := 0.06
@export var recuperation_1 := 0.18
@export var portee_1 := 76.0              ## de l'avant du corps (+6 px) à la pointe : +82 px (64 et +70 avant le retour de Raph du 7 décembre)
@export var anticipation_air := 0.10       ## estoc aérien : il se ramasse en boule (deux images), puis se déplie
@export var coup_air := 0.06
@export var recuperation_air := 0.20
@export var portee_air := 64.0
@export var anticipation_2 := 0.13          ## la fente s'annonce : deux images (il se ramasse, l'aiguille brille)
@export var coup_2 := 0.10
@export var recuperation_2 := 0.24
@export var portee_2 := 86.0              ## la fente : pointe à +92 px
@export var fente_2 := 110.0                ## le pas en avant du deuxième coup (px/s)
@export var anticipation_3 := 0.15          ## le balayage : il ramène l'arme sur le côté, derrière (deux images)
@export var coup_3 := 0.12                  ## l'arc, qui accélère (quatre images)
@export var recuperation_3 := 0.26
@export var portee_3 := 84.0              ## de 14 px derrière lui à 84 px devant (74 avant le retour de Raph du 7 décembre), de la tête aux genoux
@export var pas_3 := 70.0                  ## le demi-pas du balayage (px/s)
@export var attente_combo := 0.30           ## après le balayage (fin de sa récupération), le souffle avant un nouveau jab
@export var temps_rangement := 0.18         ## un coup au sol fini sans enchaîner : il range l'arme (interruptible)
@export var anticipation_plonge := 0.24     ## attaque plongeante (estoc en redescente) : en l'air, ça flotte
@export var coup_plonge := 0.08             ## durée des images du piqué ; le piqué lui-même dure jusqu'au contact
@export var recuperation_plonge := 0.52     ## perché sur l'arme, la chute sur les pieds, l'amorti, l'arme rangée
@export var portee_plonge := 26.0          ## (pour mémoire : la zone du piqué suit aiguille_plonge)
## 7 décembre : le piqué en diagonale raide (25° depuis la verticale, anim_sepale.PLONGE_BIAIS), du côté où il
## regarde ou de celui où penche le joystick. La pointe : 26 px sous les pieds et 32 px devant (relevé sur la feuille ;
## 31 et 6 quand il piquait à la verticale).
@export var aiguille_plonge := 26.0         ## la pointe sous les pieds pendant le piqué
@export var pointe_plonge_x := 32.0         ## la pointe devant lui pendant le piqué
@export var pente_plonge := 0.466           ## vitesse horizontale / verticale du piqué (tan 25°)
@export var choix_cote_plonge := 0.15       ## joystick penché au-delà : il pique de ce côté (sous la zone morte de la marche)
@export var sursaut_plonge := 70.0          ## la chute s'arrête : un petit sursaut (px/s vers le haut)
@export var gravite_plonge := 520.0         ## la gravité douce du temps en l'air
@export var depart_plonge := 200.0          ## la vitesse du piqué à son départ…
@export var accel_plonge := 2600.0          ## … son accélération…
@export var chute_plonge := 460.0           ## … et sa vitesse la plus grande (aussi pour se laisser tomber après)
@export var plante_plonge := 0.07           ## perché sur l'arme plantée, avant de se laisser tomber
@export var impact_plonge := 0.06           ## l'onde de choc touche pendant ce temps
@export var anticipation_riposte := 0.03
@export var coup_riposte := 0.10
@export var recuperation_riposte := 0.24
@export var portee_riposte := 86.0
@export var anticipation_plongeant := 0.08
@export var coup_plongeant := 0.13
@export var recuperation_plongeant := 0.20
@export var impulsion_plongeant := 90.0
@export var chute_plongeant := 120.0
@export var portee_plongeant := 68.0
@export var arret_sur_image := 0.055       ## coup léger (premier coup, en l'air) : environ 3 images
@export var arret_sur_image_fort := 0.085  ## fente, riposte, plongeant : environ 5 images
@export var secousse := 1.0               ## secousse de l'écran au coup léger (px)
@export var secousse_fort := 3.0
@export var arret_parfaite := 0.09
@export var tampon := 0.15
