"""Proportions du corps du héros : le réglage du tassement (4 décembre 2026, demande de Raph).

« Il est un peu trop grand et fin, ce qui le rend un peu moins mignon et agréable à jouer » : jambes un peu
plus courtes, buste et tunique tassés. Deux facteurs, lus par tout le dessin du héros (animations de
mouvement.py, poses « vue » et planches d'orientation.py, Sépale d'anim_sepale.py) :
  KL : les jambes (hanche au-dessus du sol, cuisse et mollet, lever des pieds, genoux imposés) ;
  KY : le buste (col au-dessus de la hanche, cape, tunique, plis, médaillon, ourlet) ;
  KX : la largeur du vêtement (cape et tunique), 1 = inchangée.
La tête, les yeux, les bras et l'arme ne changent pas (les poses du Sépale sont réglées près de la tête).
La foulée (x des pieds) ne change qu'avec KF, et le pas du jeu (px par image) avec elle : le pied d'appui recule
toujours de la distance que parcourt le corps, sans glissade.
Les mesures (16, 17, 24…) sont celles du héros avant le tassement, pieds en (48, 93).
"""
import math

KL = 1.0          # jambes (1 = avant le 4 décembre)
KY = 1.0          # buste
KX = 1.0          # largeur de la cape et de la tunique
# La foulée : x des pieds × KF. Le jeu avance l'image tous les PAS_MARCHE × KF (ou PAS_COURSE × KF) pixels : le
# pied d'appui recule toujours de la distance que parcourt le corps (pas de glissade), à la même vitesse ; des pas
# plus courts se lisent un peu plus vite (plus d'images par seconde).
KF = 1.0

HANCHE = 16       # hanches au-dessus du sol
BUSTE = 17        # centre du col au-dessus des hanches
VETEMENT = 24     # du col à l'ourlet de la cape
CUISSE, MOLLET = 8.0, 8.5


def r(v):
    return int(math.floor(v + 0.5))


def hanche(sol):
    """y des hanches, debout."""
    return sol - r(HANCHE * KL)


def col(sol):
    """y du centre du col, debout."""
    return hanche(sol) - r(BUSTE * KY)


def vetement():
    """Longueur du col à l'ourlet (pixels entiers)."""
    return r(VETEMENT * KY)
