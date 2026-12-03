"""Animations du héros avec le Sépale mécanique : planage, parade, estoc, et l'arme portée dans le dos.

Comme anim_heros.py, chaque image est une POSE écrite à la main (dictionnaire lu par mouvement.dessiner),
avec en plus :
  bras       : le bras armé (main lointaine) : main (dx, dy) depuis le centre du col, coude (+1 / -1) ;
  bras_libre : la main proche ; seul_poing=True : le bras reste sous la cape, la main en retient le bord ;
  sepale     : l'état du mécanisme (voir sepale.etat) : ouverture (une valeur par nervure), angle, allonge
               (la hampe télescopique), dessous, gonfle, flexion, bouts (flottement des pétales)… ;
               plan : "milieu" (derrière la tête), "devant" (devant tout : la parade), "fond" (derrière tout) ;
  effets     : quelques pixels peints après le contour (éclats, vent, trait de vitesse).
Le Sépale est recalculé à chaque image : les nervures ne bougent jamais toutes ensemble.

Le planage n'est pas une boucle unique : c'est une TABLE de poses (inclinaison du corps × inclinaison du
Sépale × phase), parmi lesquelles le jeu choisit avec deux ressorts amortis (le corps, puis l'arme qui le
suit avec retard). Les mouvements secondaires (respiration, jambes, main libre, pétales un à un) ont des
périodes et des phases différentes : la boucle de 8 images ne se voit pas.

Cellules de 160 × 128, pieds en (80, 117) : l'arme ouverte dépasse au-dessus de la tête, l'estoc loin devant.
"""
import math

import anim_heros as ah

CELLULE = (160, 128, 32, 24)          # largeur, hauteur, décalage du gabarit 96 × 96 (pieds en 80, 117)

# --- Le Sépale dans le dos (porté) ---------------------------------------------------------------------
# Rangé, il est sanglé dans le dos sous la cape, pointe en haut : on voit l'aiguille dépasser derrière les
# pétales ; quand la cape se soulève (course, saut), on découvre le bouton. Il suit le buste (penché, tassé),
# avec un pixel de retard à la course (il ballotte). Il se dessine DERRIÈRE chaque image existante, sans en
# changer une seule pose (demande de Raph : ne pas toucher aux animations validées).
DOS = dict(prise=(-5, 15), angle=-40, allonge=-6)      # depuis le centre du col (essais : -24°, trop caché ; -52°)
ARME_PORTEE = True


def col_de(pose):
    """Centre du col d'une pose (dans le gabarit 96 × 96), et l'inclinaison du buste."""
    if "vue" in pose:
        ep = pose["vue"].get("epaules")
        return 48, 60 - (1 if ep else 0), 0
    return (48 + pose.get("x", 0) + pose.get("penche", 0), 60 + pose.get("bob", 0) + pose.get("cou_dy", 0),
            pose.get("incline", 0))


def porte_dos(pose, retard=0):
    """L'état du Sépale rangé dans le dos, pour une pose de déplacement."""
    nx, ny, inc = col_de(pose)
    a, b = DOS["prise"]
    return dict(prise=(nx - 48 + a - inc * b / 24, ny - 60 + b + retard), angle=DOS["angle"] + inc * 2.4,
                allonge=DOS["allonge"], ouverture=0, dessous=0)


# --- Outils ------------------------------------------------------------------------------------------
def _s(p, n=8, dec=0.0):
    return math.sin(2 * math.pi * p / n + dec)


def nervures(base, ampl=0.0, phase=0.0, n=12, pas=1.7):
    """Une ouverture par nervure : base ± ampl, décalées (chaque nervure a son temps)."""
    return [round(base + ampl * math.sin(phase + pas * k), 3) for k in range(n)]


def echelonne(debut, fin, f, n=12, ordre=(0, 4, 1, 5, 2, 6, 3, 7, 8, 9, 10, 11), etal=0.45):
    """Ouverture échelonnée : les nervures partent l'une après l'autre (f de 0 à 1 pour l'ensemble)."""
    r = []
    for k in range(n):
        rang = ordre.index(k) / (n - 1)
        g = min(1.0, max(0.0, (f - rang * etal) / (1 - etal)))
        g = g * g * (3 - 2 * g)          # ease-in-out : le mécanisme démarre doucement et se cale
        r.append(round(debut + (fin - debut) * g, 3))
    return r


def bouts(p, ampl=5.0, n=12, periode=8):
    """Flottement des pétales : chacun a sa phase, et une harmonique rend le mouvement irrégulier."""
    w = 2 * math.pi * p / periode
    return [round(ampl * math.sin(w + 2.4 * k) + ampl * 0.45 * math.sin(2 * w + 1.3 * k + 0.6), 2)
            for k in range(n)]


# --- Planage -----------------------------------------------------------------------------------------
# Posture : le Sépale tenu d'une main au-dessus de lui, hampe allongée ; le poing devant le menton, coude
# fléchi ; buste un peu penché, jambes détendues et décalées ; la main libre retient le bord de la cape.
# b : inclinaison du corps (-2 il se redresse, freine ; +2 il se penche, accélère) ;
# c : inclinaison du Sépale (il suit le corps avec retard) ; p : phase (0 à 7).
PHASES_PLANE = 8
BOB = [0, 0, 1, 1, 1, 1, 0, 0]                 # le corps descend sous l'arme et remonte (l'arme ne bouge pas)
RESPIRE = [0, 1, 1, 1, 0, 0, 0, 0]             # le buste se tasse un instant (période décalée du balancement)
PIED_PROCHE = [(0, 0), (0, 0), (0, -1), (1, -1), (1, -1), (1, 0), (0, 0), (0, 1)]
PIED_LOIN = [(0, 0), (-1, 1), (-1, 1), (0, 1), (0, 0), (0, 0), (0, -1), (0, -1)]
MAIN_ARMEE = [0, 0, 0, 0, 1, 1, 1, 0]          # le coude se plie d'un pixel, en retard sur le corps
POING_CAPE = [(0, 0), (0, 0), (0, 1), (0, 1), (-1, 1), (-1, 0), (0, 0), (0, 0)]
ONDE = [-1, -1.5, -1, 0, 0.5, 0, -0.5, -1]
OURLET = [(0, 0), (-1, 0), (-1, 1), (0, 1), (1, 0), (1, -1), (0, -1), (0, 0)]


def plane(b=0, c=0, p=0, ouverture=1.08, descente=0.0):
    """Une pose de planage. descente (0 … 1) : on se laisse descendre, jambes plus basses, plus détendu."""
    p %= PHASES_PLANE
    bob = BOB[p]
    near, far = PIED_PROCHE[p], PIED_LOIN[p]
    dxp = -2 * b                                       # les pieds traînent derrière quand il accélère
    dyd = round(2 * descente)                          # longue descente : les jambes pendent, se rapprochent
    pieds = [(-7 + dxp + far[0] - (1 if b > 0 else 0) + dyd, -5 + far[1] + dyd),
             (0 + dxp + near[0], -3 + near[1] + dyd)]
    # le bras armé : la main reste où est l'arme ; le corps descend sous elle (le bras s'allonge d'un pixel)
    mx = 15 + (1 if c > 0 else 0) + (1 if c > 1 else 0) - (1 if c < -1 else 0) - (1 if b < 0 else 0)
    my = -1 - bob + MAIN_ARMEE[p] + (1 if abs(c) == 2 else 0)
    pc = POING_CAPE[p]
    pose = dict(
        pieds=pieds, bob=bob, cou_dy=RESPIRE[p], penche=2 + b, incline=1 + b,
        tete=(1 if b >= 0 else 0, round(descente)),    # en longue descente, il regarde en bas
        cape=dict(leve=36 + 6 * b + (2 if bob else 0) + round(14 * descente), devant=6 + b, long=0, onde=ONDE[p], gonfle=2,
                  ourlet=OURLET[p], avant=(1, -1)),
        vent=(8 + 2 * abs(b), -90 if b <= 0 else -120),
        bras=dict(main=(mx, my), coude=-1),
        bras_libre=dict(main=(5 - (1 if b > 0 else 0) + pc[0], 9 + pc[1] + round(descente)), seul_poing=True),
        sepale=dict(ouverture=nervures(ouverture, 0.035, 0.9 * p, pas=1.7), angle=-4 + 6 * c + 1.5 * _s(p, dec=-1.2),
                    dessous=16, gonfle=0.75 + 0.25 * _s(p, dec=0.7) + 0.35 * descente, flexion=-3 - abs(c), allonge=18,
                    bouts=bouts(p, 5 + 1.5 * abs(c))),
    )
    return pose


def table_planage():
    """Les cases (b, c) jouables : le Sépale ne s'écarte jamais de plus d'un cran du corps."""
    return [(b, c) for b in range(-2, 3) for c in range(-2, 3) if abs(b - c) <= 1]


# --- Déploiement en vol ------------------------------------------------------------------------------
# Il lève le bras (l'arme encore fermée), la hampe sort ses segments, le fermoir glisse, les nervures pivotent
# l'une après l'autre, les membranes se tendent ; à la prise d'air la corolle se gonfle au-delà (les nervures
# ploient), le corps tombe encore un peu sous elle et les jambes partent en avant, puis tout se cale.
def _chute_pieds(k=0):
    return [[(-4, -1), (4, 0)], [(-4, 0), (4, -1)]][k % 2]


DEPLOIEMENT = [
    # le bras monte en tirant l'arme du dos, fermée, encore courte
    (dict(pieds=_chute_pieds(0), tete=(0, -1), cou_dy=1, cape=dict(leve=70, devant=10, long=-1, onde=-2, gonfle=3, avant=(2, -2)),
          vent=(16, -90), bras=dict(main=(9, 2), coude=-1),
          sepale=dict(ouverture=0, angle=10, allonge=-4)), 45),
    # hampe dressée ; les segments coulissent (« shhk »)
    (dict(pieds=_chute_pieds(1), tete=(0, -1), cou_dy=1, cape=dict(leve=66, devant=10, long=-1, onde=1, gonfle=3, avant=(2, -2)),
          vent=(16, -90), bras=dict(main=(14, -2), coude=-1),
          sepale=dict(ouverture=0, angle=-2, allonge=12)), 45),
    # déverrouillage : le fermoir glisse vers la main, les pointes se décollent
    (dict(pieds=_chute_pieds(0), tete=(0, -1), cou_dy=1, cape=dict(leve=62, devant=9, long=-1, onde=-1, gonfle=3, avant=(2, -2)),
          vent=(14, -90), bras=dict(main=(15, -2), coude=-1),
          sepale=dict(ouverture=echelonne(0, 0.3, 0.25), fermoir=1, angle=-3, allonge=18)), 40),
    # les nervures pivotent, chacune à son rythme ; le curseur monte
    (dict(pieds=_chute_pieds(1), tete=(0, -1), cape=dict(leve=56, devant=8, long=0, onde=0, gonfle=3, avant=(1, -2)),
          vent=(12, -90), bras=dict(main=(15, -2), coude=-1),
          sepale=dict(ouverture=echelonne(0, 1.0, 0.45), fermoir=1, angle=-4, allonge=18, gonfle=0.3)), 40),
    # les membranes se tendent
    (dict(pieds=[(-5, -2), (3, -2)], tete=(0, -1), cape=dict(leve=50, devant=8, long=0, onde=-1, gonfle=3, avant=(1, -2)),
          vent=(10, -90), bras=dict(main=(15, -1), coude=-1), bras_libre=dict(main=(6, 8), seul_poing=True),
          sepale=dict(ouverture=echelonne(0, 1.08, 0.8), angle=-5, allonge=18, gonfle=0.6)), 40),
    # PRISE D'AIR : la corolle se gonfle au-delà, les nervures ploient ; le corps, lancé, descend encore sous
    # elle (le bras s'étire), les jambes partent en avant, la cape retombe d'un coup
    (dict(pieds=[(-2, -1), (5, -1)], bob=2, cou_dy=1, tete=(0, 1), penche=1,
          cape=dict(leve=22, devant=2, long=1, onde=1, gonfle=1, avant=(1, 0), ourlet=(1, 1)),
          bras=dict(main=(15, -3), coude=-1), bras_libre=dict(main=(5, 10), seul_poing=True),
          sepale=dict(ouverture=nervures(1.22, 0.03, 0.4), angle=-6, allonge=18, gonfle=1.3, flexion=-12,
                      bouts=[6] * 12, dessous=16),
          effets=[("pixels", [(-26, -50, "creme"), (32, -48, "creme"), (-22, -54, "reflet"), (28, -53, "reflet")])]), 70),
    # rebond : les nervures se redressent un peu trop, le corps remonte, les jambes repartent en arrière
    (dict(pieds=[(-6, -4), (1, -3)], bob=0, tete=(1, 0), penche=2, incline=1,
          cape=dict(leve=32, devant=5, long=0, onde=-1, gonfle=2, avant=(1, -1)),
          bras=dict(main=(15, -1), coude=-1), bras_libre=dict(main=(5, 9), seul_poing=True),
          sepale=dict(ouverture=nervures(1.04, 0.03, 1.4), angle=-3, allonge=18, gonfle=0.6, flexion=3,
                      bouts=[-4] * 12, dessous=16)), 80),
]
DEPLOIEMENT.append((plane(0, 0, 0), 90))      # il trouve sa position de planage


# --- Fermeture en vol --------------------------------------------------------------------------------
# Les nervures se replient l'une après l'autre (l'air relève d'abord les bords), le bras redescend avec
# l'arme qui se raccourcit ; les jambes réagissent à la chute qui reprend, la cape remonte.
FERMETURE_VOL = [
    (dict(pieds=[(-6, -4), (1, -3)], bob=0, tete=(1, -1), penche=2, incline=1,
          cape=dict(leve=44, devant=6, long=0, onde=-1, gonfle=2, avant=(1, -1)),
          bras=dict(main=(15, -1), coude=-1), bras_libre=dict(main=(5, 9), seul_poing=True),
          sepale=dict(ouverture=echelonne(1.08, 0.45, 0.5), angle=-3, allonge=18, flexion=8, dessous=16)), 40),
    (dict(pieds=[(-5, -2), (2, -2)], tete=(0, -1), penche=1,
          cape=dict(leve=56, devant=8, long=0, onde=1, gonfle=3, avant=(1, -2)), vent=(12, -90),
          bras=dict(main=(15, -1), coude=-1),
          sepale=dict(ouverture=echelonne(1.08, 0.0, 0.85), angle=-2, allonge=16, flexion=4, dessous=10)), 40),
    (dict(pieds=_chute_pieds(0), tete=(0, -1), cou_dy=1,
          cape=dict(leve=66, devant=10, long=-1, onde=-2, gonfle=3, avant=(2, -2)), vent=(16, -90),
          bras=dict(main=(13, 0), coude=-1),
          sepale=dict(ouverture=0, fermoir=0.4, angle=4, allonge=8)), 45),
    (dict(pieds=_chute_pieds(1), tete=(0, -1), cou_dy=1,
          cape=dict(leve=72, devant=11, long=-1, onde=1, gonfle=3, avant=(2, -2)), vent=(18, -90),
          bras=dict(main=(9, 3), coude=-1),
          sepale=dict(ouverture=0, angle=20, allonge=-4)), 55),
]

# --- Atterrissage après le planage ---------------------------------------------------------------------
# Le contact écrase le corps ; la corolle, encore ouverte, continue un instant vers le bas (les nervures
# ploient) puis rebondit ; elle se referme pendant que le corps se relève, et le bras range l'arme.
ATTERRISSAGE_PLANE = [
    (dict(pieds=[(-5, 0), (5, 0)], bob=4, cou_dy=2, tete=(0, 1), penche=1,
          cape=dict(leve=30, devant=8, long=-1, gonfle=1, avant=(1, -1)),
          bras=dict(main=(14, 1), coude=-1), bras_libre=dict(main=(5, 9), seul_poing=True),
          sepale=dict(ouverture=nervures(1.1, 0.03, 0.2), angle=2, allonge=18, flexion=-10, gonfle=1.1, dessous=16)), 60),
    (dict(pieds=[(-5, 0), (5, 0)], bob=3, cou_dy=1, tete=(0, 2), penche=1,
          cape=dict(leve=12, devant=3, long=-1, onde=-1, avant=(1, 0)),
          bras=dict(main=(14, 0), coude=-1), bras_libre=dict(main=(5, 9), seul_poing=True),
          sepale=dict(ouverture=echelonne(1.08, 0.6, 0.4), angle=-2, allonge=18, flexion=6, dessous=14)), 60),
    (dict(pieds=[(-4, 0), (4, 0)], bob=2, cou_dy=0, tete=(0, 1), penche=1,
          cape=dict(leve=4, devant=-1, long=1, ourlet=(1, 1), avant=(0, 1)),
          bras=dict(main=(13, 1), coude=-1),
          sepale=dict(ouverture=echelonne(1.0, 0.0, 0.9), angle=0, allonge=14, flexion=2, dessous=10)), 55),
    (dict(pieds=[(-3, 0), (4, 0)], bob=1, tete=(0, 0),
          cape=dict(leve=3, devant=1, long=1, avant=(0, 1)),
          bras=dict(main=(11, 3), coude=-1),
          sepale=dict(ouverture=0, fermoir=0.5, angle=6, allonge=4)), 55),
    (dict(pieds=[(-3, 0), (4, 0)], bob=0, tete=(0, 0),
          cape=dict(leve=2, devant=0, long=0),
          bras=dict(main=(6, 8), coude=-1),
          sepale=dict(ouverture=0, angle=-20, allonge=-6)), 70),
]

# --- Demi-tour en vol ----------------------------------------------------------------------------------
# On change de sens sous le Sépale : le corps se redresse et freine, l'arme penche encore vers l'ancien
# sens ; puis il se retourne (tête vers nous) et la corolle, en retard, bascule de l'autre côté.
DEMI_TOUR_VOL = [
    (plane(-2, -1, 2), 70),
    (dict(plane(-1, -2, 4), angle_tete=30, tete=(0, 0)), 80),
    (plane(0, -1, 6), 70),
]

# --- Parade ------------------------------------------------------------------------------------------
# Le Sépale tenu devant, à deux mains, la corolle tournée vers l'ennemi (son dos bombé reçoit les coups) ;
# hampe rentrée pour garder l'arme près du corps ; genoux fléchis, le poids sur la jambe arrière.
# Tenue de la garde (planche de variantes du 3 décembre) : B retenue, le dôme est assez loin pour dégager le visage
# et couvre de la tête à la taille. A : l'essai d'avant (le dôme mangeait la face) ; C : plus bas, devant le buste ;
# D : avancé et bas.
GARDES = {"A": dict(main=(10, 4), coude=-1, libre=(7, 5), angle=84, allonge=-9),
          "B": dict(main=(13, 4), coude=-2, libre=(9, 5), angle=84, allonge=-5),
          "C": dict(main=(12, 6), coude=-2, libre=(9, 7), angle=92, allonge=-6),
          "D": dict(main=(14, 5), coude=-2, libre=(10, 6), angle=90, allonge=-4)}
GARDE_TENUE = "B"


def _garde(p=0, **k):
    g = GARDES[GARDE_TENUE]
    pose = dict(pieds=[(-6, 0), (5, 0)], bob=2, cou_dy=1 if p in (1, 2) else 0,
                penche=1, incline=0, tete=(1, 0),
                cape=dict(leve=10, devant=2, long=0, onde=0.5 * _s(p, 4), avant=(1, 0)),
                bras=dict(main=g["main"], coude=g["coude"]), bras_libre=dict(main=g["libre"], seul_poing=True, plan="devant"),
                sepale=dict(ouverture=nervures(1.02, 0.015, 1.3 * p), angle=g["angle"], allonge=g["allonge"], dessous=-20,
                            gonfle=0.2, bouts=bouts(p, 1.5, periode=4), plan="devant"))
    for cle, v in k.items():
        if isinstance(v, dict) and isinstance(pose.get(cle), dict):
            pose[cle] = dict(pose[cle], **v)
        else:
            pose[cle] = v
    return pose


OUVERTURE_PARADE = [
    # le bras ramène l'arme devant (tirée du dos), fermée ; les genoux se fléchissent
    (_garde(0, bob=1, sepale=dict(ouverture=0, angle=60, allonge=-6, plan="milieu"), bras=dict(main=(8, 5)),
            bras_libre=dict(main=(4, 9), seul_poing=True, plan="milieu")), 25),
    # déverrouillage, les nervures partent
    (_garde(0, sepale=dict(ouverture=echelonne(0, 1.0, 0.35), fermoir=1, angle=80)), 25),
    (_garde(0, sepale=dict(ouverture=echelonne(0, 1.08, 0.75), angle=84)), 25),
    # calé, un peu au-delà
    (_garde(0, sepale=dict(ouverture=nervures(1.12, 0.03, 0.5), angle=85, flexion=3)), 30),
]
GARDE = [(_garde(p), 150) for p in range(4)]
IMPACT_PARADE = [
    # le coup : les nervures ploient vers lui, la corolle se creuse ; il recule d'un pas, le buste encaisse
    (_garde(0, pieds=[(-7, 0), (3, 0)], bob=3, penche=-1, incline=-1, tete=(0, 1),
            cape=dict(leve=4, devant=-6, avant=(3, -1), ourlet=(2, 0)), bras=dict(main=(11, 4)),
            sepale=dict(ouverture=nervures(0.96, 0.04, 0.3), flexion=-14, gonfle=1.2, angle=88),
            effets=[("pixels", [(37, -2, "creme"), (38, 1, "ivoire_ch"), (36, 4, "creme")])]), 50),
    (_garde(1, pieds=[(-7, 0), (3, 0)], bob=2, penche=0, cape=dict(leve=6, devant=-3, avant=(2, -1)),
            bras=dict(main=(12, 4)), sepale=dict(ouverture=nervures(1.07, 0.03, 1.1), flexion=6, angle=83)), 60),
    (_garde(2, pieds=[(-7, 0), (4, 0)], sepale=dict(ouverture=nervures(1.0, 0.02, 2.0), flexion=-3, angle=85)), 60),
    (_garde(3, pieds=[(-6, 0), (5, 0)], sepale=dict(flexion=1)), 60),
]
# Parade parfaite : les nervures se verrouillent net (corolle tendue, à plat) ; une couronne d'éclats crème
# part du bord ; le corps ne bouge presque pas : il était prêt.
_eclats1 = [(33, -18, "creme"), (41, -10, "creme"), (45, 2, "reflet"), (42, 14, "creme"), (34, 22, "creme"),
            (29, -21, "reflet"), (47, -3, "creme"), (30, 25, "reflet")]
_eclats2 = [(31, -24, "creme"), (44, -15, "reflet"), (50, 1, "creme"), (46, 18, "reflet"), (32, 28, "creme")]
PARADE_PARFAITE = [
    (_garde(0, sepale=dict(ouverture=nervures(1.14, 0.0, 0), flexion=2, angle=85, gonfle=0),
            effets=[("pixels", _eclats1)]), 40),
    (_garde(1, sepale=dict(ouverture=nervures(1.1, 0.02, 0.6), flexion=-2, angle=86, tour=4),
            effets=[("pixels", _eclats2)]), 60),
    (_garde(2, sepale=dict(ouverture=nervures(1.05, 0.02, 1.6), flexion=1, angle=85, tour=-3),
            effets=[("pixels", _eclats2[::2])]), 60),
    (_garde(3), 60),
]
FERMETURE_PARADE = [
    (_garde(0, sepale=dict(ouverture=echelonne(1.0, 0.4, 0.6), angle=80)), 40),
    (_garde(0, bob=1, sepale=dict(ouverture=echelonne(1.0, 0.0, 1.0), angle=70, fermoir=0.4)), 40),
    # refermée, pointe en bas devant lui comme une canne : l'image suivante la rend au dos
    (_garde(0, bob=0, pieds=[(-4, 0), (4, 0)], bras=dict(main=(9, 7), coude=-1),
            bras_libre=dict(main=(3, 9), seul_poing=True, plan="milieu"),
            sepale=dict(ouverture=0, angle=135, allonge=-8, plan="devant")), 50),
]


# --- Estoc -------------------------------------------------------------------------------------------
# Premier coup : sec. L'épaule recule et le poids passe sur la jambe arrière (anticipation, l'arme tirée du
# dos), puis tout le corps pousse : la hampe sort ses segments et l'aiguille file devant ; un temps tenu, puis
# l'arme vibre en revenant, le bouton se desserre un instant (inertie), et il la range.
# Deuxième coup : une fente. Plus d'anticipation, un pas en avant, l'aiguille plus loin.
def _estoc(main, angle, allonge, penche, pieds, bob=1, cape=None, ouv=0.0, effets=None, **k):
    pose = dict(pieds=pieds, bob=bob, penche=penche, incline=max(-2, min(5, penche)), tete=(1 if penche > 2 else 0, 0),
                cape=cape or dict(leve=20, devant=4, long=0, avant=(1, 0)),
                bras=dict(main=main, coude=-1), bras_libre=dict(main=(4, 9), seul_poing=True),
                sepale=dict(ouverture=nervures(ouv, ouv * 0.4, 0.5) if ouv else 0, angle=angle, allonge=allonge,
                            plan="devant"))
    if effets:
        pose["effets"] = effets
    pose.update(k)
    return pose


def _trait(y, x0, x1):
    return ("trait", [(x0, y), (x1, y)], "ivoire_fr_o")


ESTOC_1 = [
    (_estoc((-1, 6), 92, -6, -1, [(-6, 0), (5, 0)], bob=2, cape=dict(leve=8, devant=-4, avant=(2, -1), ourlet=(1, 0))), 70),
    (_estoc((16, 5), 90, 10, 4, [(-8, 0), (8, 0)], bob=1, cape=dict(leve=34, devant=8, long=1, onde=1, avant=(1, -1)),
            effets=[_trait(5, -4, 8)]), 60),
    (_estoc((16, 5), 90, 12, 4, [(-8, 0), (8, 0)], bob=1, cape=dict(leve=38, devant=9, long=1, onde=-1, avant=(1, -1))), 40),
    (_estoc((13, 5), 92, 6, 3, [(-7, 0), (7, 0)], bob=1, ouv=0.08, cape=dict(leve=28, devant=6, avant=(1, -1))), 60),
    (_estoc((10, 5), 88, 0, 1, [(-6, 0), (6, 0)], bob=1, ouv=0.03, cape=dict(leve=14, devant=2, avant=(1, 0))), 60),
    (_estoc((6, 7), 40, -6, 0, [(-4, 0), (5, 0)], bob=0, cape=dict(leve=6, devant=0, avant=(0, 0))), 60),
]
ESTOC_2 = [
    (_estoc((-3, 7), 94, -6, -2, [(-8, 0), (5, 0)], bob=3, cou_dy=1,
            cape=dict(leve=4, devant=-8, avant=(3, -1), ourlet=(2, 0))), 90),
    (_estoc((18, 3), 89, 14, 6, [(-10, 0), (12, 0)], bob=2, x=3, cape=dict(leve=50, devant=11, long=1, onde=2, gonfle=1, avant=(2, -1)),
            effets=[_trait(3, -6, 10), _trait(5, 0, 12)]), 80),
    (_estoc((18, 3), 89, 15, 6, [(-10, 0), (12, 0)], bob=2, x=3, cape=dict(leve=54, devant=12, long=1, onde=-1, gonfle=1, avant=(2, -1))), 40),
    (_estoc((15, 4), 91, 8, 4, [(-9, 0), (11, 0)], bob=2, x=3, ouv=0.1, cape=dict(leve=36, devant=8, avant=(1, -1))), 80),
    (_estoc((11, 5), 89, 0, 2, [(-7, 0), (9, 0)], bob=1, x=2, ouv=0.04, cape=dict(leve=16, devant=2, avant=(1, 0))), 80),
    (_estoc((6, 7), 40, -6, 0, [(-5, 0), (6, 0)], bob=0, x=1, cape=dict(leve=6, devant=0)), 80),
]
# En l'air : le même geste, jambes repliées ; la récupération est plus courte (on retombe).
_air = [(-4, -3), (5, -4)]
ESTOC_AIR = [
    (_estoc((-1, 5), 94, -6, -1, _air, bob=0, cape=dict(leve=30, devant=0, avant=(2, -1))), 60),
    (_estoc((16, 4), 91, 10, 4, [(-7, -4), (4, -6)], bob=-1, cape=dict(leve=50, devant=9, long=1, onde=1, avant=(1, -1)),
            effets=[_trait(4, -4, 8)]), 60),
    (_estoc((16, 4), 91, 12, 4, [(-7, -4), (4, -6)], bob=-1, cape=dict(leve=52, devant=10, long=1, avant=(1, -1))), 40),
    (_estoc((12, 5), 92, 4, 2, _air, bob=0, ouv=0.06, cape=dict(leve=44, devant=7, avant=(1, -1))), 60),
    (_estoc((7, 6), 50, -6, 1, _air, bob=0, cape=dict(leve=40, devant=5, avant=(1, -1))), 60),
]
# Riposte (après une parade parfaite) : sans anticipation, l'arme part de la garde, plus loin.
RIPOSTE = [
    (_estoc((10, 4), 86, -2, 2, [(-7, 0), (6, 0)], bob=2, ouv=0.3, cape=dict(leve=12, devant=2, avant=(1, 0))), 30),
] + ESTOC_2[1:]
# Estoc plongeant (depuis le planage) : la corolle se referme d'un coup, l'aiguille pointe devant et un peu
# vers le bas, le corps se couche derrière elle.
ESTOC_PLONGEANT = [
    (dict(plane(1, 1, 0), sepale=dict(ouverture=echelonne(1.08, 0.2, 0.7), angle=10, allonge=18, dessous=12)), 40),
    (_estoc((2, 4), 100, 0, 1, [(-6, -4), (2, -3)], bob=0, cape=dict(leve=46, devant=6, avant=(2, -1))), 40),
    (_estoc((17, 6), 104, 12, 6, [(-10, -5), (0, -6)], bob=-1, cape=dict(leve=62, devant=12, long=1, onde=1, avant=(2, -1)),
            effets=[_trait(5, -6, 8), _trait(8, -2, 10)]), 70),
    (_estoc((16, 6), 104, 12, 6, [(-10, -5), (0, -6)], bob=-1, cape=dict(leve=64, devant=12, long=1, onde=-1, avant=(2, -1))), 60),
    (_estoc((12, 5), 96, 4, 3, _air, bob=0, ouv=0.06, cape=dict(leve=50, devant=8, avant=(1, -1))), 60),
    (_estoc((7, 6), 50, -6, 1, _air, bob=0, cape=dict(leve=44, devant=5, avant=(1, -1))), 60),
]
# Repères pour le jeu : image (0-indexée) où la zone active commence et sa durée en images
ACTIF = {"estoc_1": (1, 2), "estoc_2": (1, 2), "estoc_air": (1, 2), "riposte": (1, 2), "estoc_plongeant": (2, 2)}

ANIMATIONS = {
    "deploiement": dict(images=DEPLOIEMENT, boucle=False),
    "fermeture_vol": dict(images=FERMETURE_VOL, boucle=False),
    "atterrissage_plane": dict(images=ATTERRISSAGE_PLANE, boucle=False),
    "demi_tour_vol": dict(images=DEMI_TOUR_VOL, boucle=False),
    "ouverture_parade": dict(images=OUVERTURE_PARADE, boucle=False),
    "garde": dict(images=GARDE, boucle=True),
    "impact_parade": dict(images=IMPACT_PARADE, boucle=False),
    "parade_parfaite": dict(images=PARADE_PARFAITE, boucle=False),
    "fermeture_parade": dict(images=FERMETURE_PARADE, boucle=False),
    "estoc_1": dict(images=ESTOC_1, boucle=False),
    "estoc_2": dict(images=ESTOC_2, boucle=False),
    "estoc_air": dict(images=ESTOC_AIR, boucle=False),
    "riposte": dict(images=RIPOSTE, boucle=False),
    "estoc_plongeant": dict(images=ESTOC_PLONGEANT, boucle=False),
}
# longue descente : on lâche la direction et on se laisse porter ; boucle plus lente
ANIMATIONS["plane_descente"] = dict(images=[(plane(0, 0, p, descente=1.0), 150) for p in range(PHASES_PLANE)],
                                    boucle=True)
for _b, _c in table_planage():
    ANIMATIONS[f"plane_{_b:+d}_{_c:+d}"] = dict(images=[(plane(_b, _c, p), 130) for p in range(PHASES_PLANE)],
                                               boucle=True)


def dessiner(pose):
    import mouvement as mv
    with mv.cellule(*CELLULE):
        return mv.dessiner(pose)


def dessiner_porte(pose, retard=0):
    """Une image de déplacement (96 × 96) avec le Sépale rangé dans le dos, derrière elle."""
    import mouvement as mv
    import sepale as sp
    from moteur import Toile
    t = mv.dessiner(pose)
    if not ARME_PORTEE:
        return t
    d = Toile(mv.W, mv.H)
    e = porte_dos(pose, retard)
    prise = e.pop("prise")
    sp.dessiner(d, (48 + prise[0], 60 + prise[1]), sp.etat(**e))
    d.contour()
    vide = t.c == None  # noqa: E711
    t.c[vide] = d.c[vide]
    return t


def exporter(dossier, nom="heros_sepale"):
    """Écrit la feuille des animations du Sépale (<nom>.png et .json) ; rend les toiles."""
    import json
    import os
    from PIL import Image
    w, h, dx, dy = CELLULE
    n = max(len(a["images"]) for a in ANIMATIONS.values())
    feuille = Image.new("RGBA", (w * n, h * len(ANIMATIONS)), (0, 0, 0, 0))
    doc = {"taille_image": [w, h], "axe_x": 48 + dx, "sol_y": 93 + dy,
           "note": "Le héros avec le Sépale mécanique : une rangée par animation, tourné vers la droite. Pieds en "
                   "(axe_x, sol_y). Planage : plane_<corps>_<sépale>, inclinaisons de -2 à +2, 8 phases.",
           "phases_planage": PHASES_PLANE, "actif": ACTIF, "animations": []}
    toiles = []
    for ligne, (an, a) in enumerate(ANIMATIONS.items()):
        for i, (pose, _) in enumerate(a["images"]):
            t = dessiner(pose)
            toiles.append(t)
            feuille.paste(t.image(), (i * w, ligne * h))
        doc["animations"].append({"nom": an, "ligne": ligne, "images": len(a["images"]), "boucle": a["boucle"],
                                  "durees_ms": [d for _, d in a["images"]]})
    os.makedirs(dossier, exist_ok=True)
    feuille.save(os.path.join(dossier, nom + ".png"))
    with open(os.path.join(dossier, nom + ".json"), "w", encoding="utf-8") as fh:
        json.dump(doc, fh, ensure_ascii=False, indent=1)
    return toiles
