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

Cellules de 208 × 128, pieds en (88, 117) : l'arme ouverte dépasse au-dessus de la tête, l'estoc loin devant.
"""
import math

import anim_heros as ah
import corps as co
import sepale as _sp

CELLULE = (208, 152, 40, 24)          # largeur, hauteur, décalage du gabarit 96 × 96 (pieds en 88, 117)
# (208 × 128 jusqu'au 6 décembre : l'attaque plongeante pointe l'aiguille sous ses pieds)
# (160 × 128 jusqu'au 3 décembre : la fente plus longue et ses effets ne tenaient plus)

# --- Le Sépale dans le dos (porté) ---------------------------------------------------------------------
# Rangé, il est sanglé dans le dos sous la cape, pointe en haut : on voit l'aiguille dépasser derrière les
# pétales ; quand la cape se soulève (course, saut), on découvre le bouton. Il suit le buste (penché, tassé),
# avec un pixel de retard à la course (il ballotte). Il se dessine DERRIÈRE chaque image existante, sans en
# changer une seule pose (demande de Raph : ne pas toucher aux animations validées).
# Retour de Raph (6 décembre au soir) : « un peu trop grande, trop éloignée du dos ; plus collée au dos et un peu
# plus cachée ». Variantes : B près (-3, 14), -42°, -9 ; C collé (retenu) ; D collé bas (0, 15), -40°, -10 (presque
# caché). Avant : prise (-5, 15), -40°, allonge -6.
DOS = dict(prise=(-1, 13), angle=-45, allonge=-12)     # depuis le centre du col (essais : -24°, trop caché ; -52°)
# Retour de Raph (7 décembre, soir) : « raccourcis un tout petit peu l'aiguillon, au repos il ressort un peu trop ».
# Allonge -10 → -12 (essais -11, -12, -13 sur repos, marche, course, saut, réception, ruée, glissade).
ARME_PORTEE = True
# Au repos et au regard (poses « vue », buste droit) : l'arme comme dans la course (retour de Raph, 7 décembre :
# « celui de la course est vraiment bien, applique-le à la position de repos »). La course l'incline à -33° (le buste
# penché la redresse) et la capuche, avancée, la dégage ; au repos, la capuche la cachait à -33° sur place : la prise
# recule de 4 px. Choix de Raph parmi les essais : -36°, reculée de 4 px. Autres essais : -33° reculée de 3, 4 ou
# 5 px (à 5 px, la base se décolle du dos), -30° reculée de 5 px. None : -45°, comme avant.
DOS_REPOS = dict(angle=-36, dx=-4)
# Une seule règle pour toutes les poses (7 décembre, soir : le saut, la chute, la réception gardaient l'ancienne
# arme à -45°) : buste droit, -36° reculée de 4 px (le repos) ; le buste qui penche la redresse et l'avance, jusqu'à
# la course (penchée de 5) : -33°, sans recul, comme avant. Au-delà (ruée), le recul reste à 0.
DOS_PENTE = dict(angle=0.6, dx=0.8)


# Nouvelle forme (8 décembre, lance.py) : au dos, le bouton de trois feuilles se tient comme sur la référence de
# Raph, presque droit (lance.BOUTON_ANGLE), à gauche de la capuche ; la boule de laiton (« noeud ») à hauteur de
# l'épaule, 14 px derrière le col ; la hampe plonge derrière la cape. Le buste penché l'avance et la redresse un peu.
DOS_BOUTON = dict(noeud=(-12, 0), pente=(0.8, 0.6))   # 8 déc. : 2 px plus près du dos (était -14)


def _dos_bouton(nx, ny, inc, ex=0, ey=0, ea=0, retard=0):
    import lance
    kx, ky = DOS_BOUTON["noeud"]
    px, pa = DOS_BOUTON["pente"]
    return dict(prise=(nx - 48 + kx + px * inc + ex, ny - co.col(93) + ky + retard + ey),
                angle=lance.BOUTON_ANGLE + pa * inc + ea, allonge=DOS["allonge"], ouverture=0, dessous=0, dos=True)


def angle_dos(inc):
    """L'angle et le recul de l'arme au dos, selon l'inclinaison du buste."""
    if not DOS_REPOS:   # l'ancienne règle (-45°, redressée de 2,4° par pixel de penché)
        return DOS["angle"] + inc * 2.4, 0
    return DOS_REPOS["angle"] + DOS_PENTE["angle"] * inc, min(0, DOS_REPOS["dx"] + DOS_PENTE["dx"] * inc)


def col_de(pose):
    """Centre du col d'une pose (dans le gabarit 96 × 96), et l'inclinaison du buste."""
    if "vue" in pose:
        return 48, co.col(93) - pose["vue"].get("souffle", 0), 0
    return (48 + pose.get("x", 0) + pose.get("penche", 0), co.col(93) + pose.get("bob", 0) + pose.get("cou_dy", 0),
            pose.get("incline", 0))


def porte_dos(pose, retard=0):
    """L'état du Sépale rangé dans le dos, pour une pose de déplacement."""
    nx, ny, inc = col_de(pose)
    a, b = DOS["prise"]
    # la sangle est sur le dos : elle descend avec le buste tassé (corps.KY)
    angle, dx = angle_dos(inc)
    # « dos » (facultatif) : le rebond de l'arme sanglée, dessiné pose par pose (réception lourde) : (dx, dy, degrés)
    ex, ey, ea = pose.get("dos", (0, 0, 0))
    import sepale as sp
    if sp.FERME_STYLE == "lance":
        return _dos_bouton(nx, ny, inc, ex, ey, ea, retard)
    angle, dx = angle + ea, dx + ex
    return dict(prise=(nx - 48 + a + dx - inc * b / 24, ny - co.col(93) + b * co.KY + retard + ey), angle=angle,
                allonge=DOS["allonge"], ouverture=0, dessous=0, dos=True)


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


# Les étapes du mécanisme d'ouverture (ouverture moyenne : sous sepale.SEUIL_OUVERT, l'arme est dessinée à plat)
MECA = dict(verrou=0.06, bras=0.14, nervures=0.24, toile=0.4)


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
PHASES_PLANE = 24            # la boucle de planage : le balancier (24 images) porte trois battements (8 images)
BATTEMENT = 8
# Balancier (retour de Raph, 3 décembre : « se balancer légèrement de gauche à droite pendant le vol, lent,
# léger et naturel, pas trop appuyé mais présent ») : le corps pend sous la corolle comme un pendule. La
# corolle ne bouge pas (la hampe pivote autour du moyeu) ; le col oscille d'un pixel, les hanches de deux, les
# pieds et la cape suivent en retard (retard : radians). Une période : 24 images, environ 3 s.
BALANCIERS = {"leger": dict(col=1, hanches=2, pieds=1.5, cape=1.0, retard=0.9),
              "appuye": dict(col=1, hanches=3, pieds=2.0, cape=1.5, retard=0.9),
              "col_seul": dict(col=1, hanches=1, pieds=1.0, cape=0.5, retard=0.9),
              "aucun": dict(col=0, hanches=0, pieds=0.0, cape=0.0, retard=0.0)}
BALANCIER = "leger"
# Taille de la corolle (retour de Raph, 3 décembre : « au moins 1,5 fois pour le vol, environ 1,3 pour la parade
# pour qu'on ne voie pas la différence »). Les nervures sont télescopiques : l'échelle croît avec l'ouverture,
# fermé le Sépale garde ses 47 px. La hampe sort d'autant plus pour que la corolle dégage la tête.
# Essais (planche du 3 décembre) : 1,5 avec la hampe d'avant (la corolle touchait les pétales de la tête),
# 1,6 (trop large pour la cellule à ±2), 1,3 en parade sans rallonge (le dôme frôlait la face).
TAILLE_VOL, RALLONGE_VOL = 1.5, 7
TAILLE_PARADE, RALLONGE_PARADE = 1.3, 3
# Vue de la corolle en vol (retour de Raph, 3 décembre) : « exactement le même parapluie que pour la parade, en
# changeant juste l'orientation et la position ». Vue par en dessous (essai d'avant, "dessous"), le moyeu, la
# hampe et les entretoises passaient devant la corolle (un fouillis au centre). "parade" : la corolle vue
# comme en garde (un peu par l'extérieur), la lumière tournant avec l'arme : le même dessin, pivoté.
VUES_VOL = {"parade": dict(dessous=-20, lumiere=True), "dessous": dict(dessous=16, lumiere=False)}
VUE_VOL = "parade"


def vue_vol(sp):
    """Règle la vue de la corolle d'une image de vol (sp : le dictionnaire « sepale » de la pose)."""
    v = VUES_VOL[VUE_VOL]
    sp["dessous"] = v["dessous"]
    if v["lumiere"]:
        sp["lumiere"] = sp.get("angle", 0) - 84         # 84 : l'angle de la garde (GARDES), éclairée comme elle
    return sp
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
    ph = p % PHASES_PLANE
    p = ph % BATTEMENT                                 # le battement (pétales, souffle, pieds) : 8 images
    B = BALANCIERS[BALANCIER]
    sw = math.sin(2 * math.pi * ph / PHASES_PLANE)
    sr = math.sin(2 * math.pi * ph / PHASES_PLANE - B["retard"])
    bx, cx_ = round(B["hanches"] * sw), round(B["col"] * sw)   # hanches et col (le col bouge moins : il pend)
    bob = BOB[p]
    near, far = PIED_PROCHE[p], PIED_LOIN[p]
    dxp = -2 * b                                       # les pieds traînent derrière quand il accélère
    dyd = round(2 * descente)                          # longue descente : les jambes pendent, se rapprochent
    dxb = round(B["pieds"] * sr)                       # les pieds suivent le balancier en retard
    pieds = [(-7 + dxp + far[0] - (1 if b > 0 else 0) + dyd + dxb, -5 + far[1] + dyd),
             (0 + dxp + near[0] + dxb, -3 + near[1] + dyd)]
    # le bras armé : la main reste où est l'arme ; le corps descend sous elle (le bras s'allonge d'un pixel)
    mx = 15 + (1 if c > 0 else 0) + (1 if c > 1 else 0) - (1 if c < -1 else 0) - (1 if b < 0 else 0)
    my = -1 - bob + MAIN_ARMEE[p] + (1 if abs(c) == 2 else 0)
    pc = POING_CAPE[p]
    L = _sp.MOYEU + 18 + RALLONGE_VOL                 # de la main au moyeu
    pose = dict(
        x=bx, pieds=pieds, bob=bob, cou_dy=RESPIRE[p], penche=2 + b + cx_ - bx, incline=1 + b,
        tete=(1 if b >= 0 else 0, round(descente)),    # en longue descente, il regarde en bas
        cape=dict(leve=36 + 6 * b + (2 if bob else 0) + round(14 * descente), devant=6 + b, long=0, onde=ONDE[p] - B["cape"] * sr, gonfle=2,
                  ourlet=OURLET[p], avant=(1, -1)),
        vent=(8 + 2 * abs(b), -90 if b <= 0 else -120),
        bras=dict(main=(mx, my), coude=-1),
        bras_libre=dict(main=(5 - (1 if b > 0 else 0) + pc[0], 9 + pc[1] + round(descente)), seul_poing=True),
        sepale=dict(ouverture=nervures(ouverture, 0.035, 0.9 * p, pas=1.7), angle=-4 + 6 * c + 1.5 * _s(p, dec=-1.2)
                    - math.degrees(math.atan2(cx_, L)),      # le moyeu reste : la hampe pivote sous lui
                    dessous=16, gonfle=0.75 + 0.25 * _s(p, dec=0.7) + 0.35 * descente, flexion=-3 - abs(c),
                    allonge=18 + RALLONGE_VOL + 2 * max(0, -c), taille=TAILLE_VOL,
                    bouts=bouts(p, 5 + 1.5 * abs(c))),       # freiné (c < 0) : la hampe sort plus, la corolle dégage la tête
    )
    vue_vol(pose["sepale"])
    return pose


def en_vol(images):
    """Agrandit la corolle des images de vol (déploiement, fermeture, atterrissage) : TAILLE_VOL, et la hampe
    sort de RALLONGE_VOL au prorata de sa sortie (18 = toute sortie). Les poses déjà réglées sont laissées."""
    for pose, _ in images:
        sp = pose.get("sepale")
        if sp is None or "taille" in sp:
            continue
        vue_vol(sp)
        sp["taille"] = TAILLE_VOL
        sp["allonge"] = sp.get("allonge", 0) + round(RALLONGE_VOL * max(0.0, min(1.0, sp.get("allonge", 0) / 18)))
    return images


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
          sepale=dict(ouverture=0, angle=10, allonge=-4)), 35),
    # hampe dressée ; les segments coulissent (« shhk »)
    (dict(pieds=_chute_pieds(1), tete=(0, -1), cou_dy=1, cape=dict(leve=66, devant=10, long=-1, onde=1, gonfle=3, avant=(2, -2)),
          vent=(16, -90), bras=dict(main=(14, -2), coude=-1),
          sepale=dict(ouverture=0, angle=-2, allonge=12)), 35),
    # 8 décembre : le mécanisme a ses propres images (lance.mecanisme), assez longues pour se lire.
    # déverrouillage : les sépales se dressent
    (dict(pieds=_chute_pieds(0), tete=(0, -1), cou_dy=1, cape=dict(leve=62, devant=9, long=-1, onde=-1, gonfle=3, avant=(2, -2)),
          vent=(14, -90), bras=dict(main=(15, -2), coude=-1),
          sepale=dict(ouverture=MECA["verrou"], fermoir=1, angle=-3, allonge=18)), 40),
    # les petits bras sortent les nervures du collier ; le curseur monte
    (dict(pieds=_chute_pieds(1), tete=(0, -1), cou_dy=1, cape=dict(leve=60, devant=9, long=-1, onde=0, gonfle=3, avant=(2, -2)),
          vent=(13, -90), bras=dict(main=(15, -2), coude=-1),
          sepale=dict(ouverture=MECA["bras"], fermoir=1, angle=-3, allonge=18)), 40),
    # les nervures s'écartent
    (dict(pieds=_chute_pieds(0), tete=(0, -1), cape=dict(leve=58, devant=8, long=0, onde=0, gonfle=3, avant=(1, -2)),
          vent=(12, -90), bras=dict(main=(15, -2), coude=-1),
          sepale=dict(ouverture=MECA["nervures"], angle=-4, allonge=18)), 40),
    # la toile se déplie
    (dict(pieds=_chute_pieds(1), tete=(0, -1), cape=dict(leve=55, devant=8, long=0, onde=0, gonfle=3, avant=(1, -2)),
          vent=(12, -90), bras=dict(main=(15, -2), coude=-1),
          sepale=dict(ouverture=MECA["toile"], angle=-4, allonge=18)), 40),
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
          effets=[("pixels", [(-36, -57, "creme"), (44, -55, "creme"), (-31, -62, "reflet"), (39, -61, "reflet")])]), 70),
    # rebond : les nervures se redressent un peu trop, le corps remonte, les jambes repartent en arrière
    (dict(pieds=[(-6, -4), (1, -3)], bob=0, tete=(1, 0), penche=2, incline=1,
          cape=dict(leve=32, devant=5, long=0, onde=-1, gonfle=2, avant=(1, -1)),
          bras=dict(main=(15, -1), coude=-1), bras_libre=dict(main=(5, 9), seul_poing=True),
          sepale=dict(ouverture=nervures(1.04, 0.03, 1.4), angle=-3, allonge=18, gonfle=0.6, flexion=3,
                      bouts=[-4] * 12, dessous=16)), 80),
]
DEPLOIEMENT.append((plane(0, 0, 0), 90))      # il trouve sa position de planage
en_vol(DEPLOIEMENT)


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
en_vol(FERMETURE_VOL)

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
en_vol(ATTERRISSAGE_PLANE)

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
                sepale=dict(ouverture=nervures(1.02, 0.015, 1.3 * p), angle=g["angle"], allonge=g["allonge"] + RALLONGE_PARADE,
                            taille=TAILLE_PARADE, dessous=-20,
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
            bras_libre=dict(main=(4, 9), seul_poing=True, plan="milieu")), 30),
    # 8 décembre (retour de Raph : « on ne voit jamais le dépliement ») : le mécanisme a ses propres images, assez
    # longues pour se lire (lance.mecanisme) : déverrouillage (les sépales se dressent), petits bras, nervures, toile
    (_garde(0, sepale=dict(ouverture=MECA["verrou"], fermoir=1, angle=74)), 35),
    (_garde(0, sepale=dict(ouverture=MECA["bras"], fermoir=1, angle=80)), 35),
    (_garde(0, sepale=dict(ouverture=MECA["nervures"], angle=83)), 35),
    (_garde(0, sepale=dict(ouverture=MECA["toile"], angle=84)), 35),
    # calé, un peu au-delà
    (_garde(0, sepale=dict(ouverture=nervures(1.12, 0.03, 0.5), angle=85, flexion=3)), 30),
]
GARDE = [(_garde(p), 150) for p in range(4)]
IMPACT_PARADE = [
    # le coup : les nervures ploient vers lui, la corolle se creuse ; il recule d'un pas, le buste encaisse
    (_garde(0, pieds=[(-7, 0), (3, 0)], bob=3, penche=-1, incline=-1, tete=(0, 1),
            cape=dict(leve=4, devant=-6, avant=(3, -1), ourlet=(2, 0)), bras=dict(main=(11, 4)),
            sepale=dict(ouverture=nervures(0.96, 0.04, 0.3), flexion=-14, gonfle=1.2, angle=88),
            effets=[("pixels", [(40, -2, "creme"), (41, 1, "ivoire_ch"), (39, 4, "creme")])]), 50),
    (_garde(1, pieds=[(-7, 0), (3, 0)], bob=2, penche=0, cape=dict(leve=6, devant=-3, avant=(2, -1)),
            bras=dict(main=(12, 4)), sepale=dict(ouverture=nervures(1.07, 0.03, 1.1), flexion=6, angle=83)), 60),
    (_garde(2, pieds=[(-7, 0), (4, 0)], sepale=dict(ouverture=nervures(1.0, 0.02, 2.0), flexion=-3, angle=85)), 60),
    (_garde(3, pieds=[(-6, 0), (5, 0)], sepale=dict(flexion=1)), 60),
]
# Parade parfaite : les nervures se verrouillent net (corolle tendue, à plat) ; une couronne d'éclats crème
# part du bord ; le corps ne bouge presque pas : il était prêt.
_eclats1 = [(35, -24, "creme"), (46, -14, "creme"), (51, 2, "reflet"), (47, 18, "creme"), (36, 28, "creme"), (30, -28, "reflet"), (53, -4, "creme"), (31, 32, "reflet")]
_eclats2 = [(32, -32, "creme"), (49, -20, "reflet"), (57, 1, "creme"), (52, 23, "reflet"), (34, 36, "creme")]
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
    # 9 décembre (retour de Raph : « l'arme plonge vers le bas, on ne retient que cette image ») : la fermeture reste
    # horizontale, dans l'axe de la hampe, et rejoue le mécanisme à l'envers (toile, nervures, petits bras, verrou)
    (_garde(0, sepale=dict(ouverture=0.48, angle=84)), 30),
    (_garde(0, sepale=dict(ouverture=0.3, angle=85)), 30),
    (_garde(0, sepale=dict(ouverture=MECA["bras"], fermoir=1, angle=86)), 30),
    (_garde(0, sepale=dict(ouverture=MECA["verrou"], fermoir=1, angle=87)), 30),
    # refermée, toujours à l'horizontale devant lui : l'image suivante la rend au dos
    (_garde(0, bob=1, sepale=dict(ouverture=0, angle=88, allonge=-4)), 40),
]
# l'ancienne fermeture (pointe plongée vers le bas, comme une canne), gardée :
FERMETURE_PARADE_CANNE = [
    (_garde(0, sepale=dict(ouverture=echelonne(1.0, 0.4, 0.6), angle=80)), 40),
    (_garde(0, bob=1, sepale=dict(ouverture=echelonne(1.0, 0.0, 1.0), angle=70, fermoir=0.4)), 40),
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


# Estocs différenciés (retour de Raph, 3 décembre : « la première un tout petit peu plus courte, la deuxième
# plus longue », avec « des petits effets blancs d'attaque et de zone de dégâts »). Ce que montrent les jeux en
# pixels (Slynyrd, Pixelblog 9 et 56 ; pimen, « Battle VFX » ; GDQuest, « juicy attack ») : une seule image de
# traînée le long de la ligne du coup, en couleurs simples ; l'extension complète tenue plus longtemps, sans la
# traînée, un pixel plus loin (dans la cible) ; un éclat à la pointe ; un sillage qui se dissipe ; le coup fort
# s'annonce par une anticipation plus longue. Les effets sont ancrés sur la pointe (mouvement._effet).
# Premier coup : un jab, court et sec (pointe à +66 px des pieds, contre +73 avant).
ESTOC_1 = [
    (_estoc((-1, 6), 92, -6, -1, [(-6, 0), (5, 0)], bob=2, cape=dict(leve=8, devant=-4, avant=(2, -1), ourlet=(1, 0)),
            effets=[("lueur", 1)]), 70),
    # extension : la traînée (une image)
    (_estoc((15, 5), 90, 4, 4, [(-8, 0), (8, 0)], bob=1, cape=dict(leve=34, devant=8, long=1, onde=1, avant=(1, -1)),
            effets=[("traine", 30, 3.0)]), 25),
    # tenue, un pixel plus loin : l'éclat de la pointe
    (_estoc((16, 5), 90, 5, 4, [(-8, 0), (8, 0)], bob=1, cape=dict(leve=38, devant=9, long=1, onde=-1, avant=(1, -1)),
            effets=[("eclat", 4)]), 45),
    # rebond : l'arme revient d'un coup, le sillage se dissipe
    (_estoc((13, 5), 92, 2, 3, [(-7, 0), (7, 0)], bob=1, ouv=0.08, cape=dict(leve=28, devant=6, avant=(1, -1)),
            effets=[("sillage", 16, 7)]), 60),
    (_estoc((10, 5), 88, -1, 1, [(-6, 0), (6, 0)], bob=1, ouv=0.03, cape=dict(leve=14, devant=2, avant=(1, 0))), 60),
    (_estoc((6, 7), 40, -6, 0, [(-4, 0), (5, 0)], bob=0, cape=dict(leve=6, devant=0, avant=(0, 0))), 60),
]
# Deuxième coup : une fente, plus longue (pointe à +92 px). Deux images d'anticipation (il se ramasse, l'aiguille
# brille), le grand pas, la hampe sortie jusqu'au bout ; traînée plus longue et plus large, grand éclat, puis
# l'onde du coup en pointillé.
ESTOC_2 = [
    (_estoc((-3, 7), 94, -6, -2, [(-8, 0), (5, 0)], bob=3, cou_dy=1,
            cape=dict(leve=4, devant=-8, avant=(3, -1), ourlet=(2, 0)), effets=[("lueur", 1)]), 60),
    (_estoc((-5, 8), 96, -7, -3, [(-9, 0), (4, 0)], bob=4, cou_dy=1,
            cape=dict(leve=2, devant=-9, avant=(3, -1), ourlet=(2, 0)), effets=[("lueur", 2)]), 70),
    (_estoc((19, 3), 89, 20, 7, [(-12, 0), (14, 0)], bob=2, x=3, cape=dict(leve=52, devant=12, long=1, onde=2, gonfle=1, avant=(2, -1)),
            effets=[("traine", 50, 4.0)]), 30),
    (_estoc((19, 3), 89, 22, 7, [(-12, 0), (14, 0)], bob=2, x=4, cape=dict(leve=56, devant=12, long=1, onde=-1, gonfle=1, avant=(2, -1)),
            effets=[("eclat", 7)]), 45),
    (_estoc((19, 3), 89, 22, 7, [(-12, 0), (14, 0)], bob=2, x=4, cape=dict(leve=54, devant=12, long=1, onde=0, gonfle=1, avant=(2, -1)),
            effets=[("eclat", 2), ("anneau", 6), ("sillage", 30, 8)]), 35),
    (_estoc((16, 4), 91, 12, 5, [(-11, 0), (13, 0)], bob=2, x=3, ouv=0.1, cape=dict(leve=38, devant=8, avant=(1, -1)),
            effets=[("sillage", 20, 9)]), 80),
    (_estoc((11, 5), 89, 2, 2, [(-8, 0), (10, 0)], bob=1, x=2, ouv=0.04, cape=dict(leve=16, devant=2, avant=(1, 0))), 80),
    (_estoc((6, 7), 40, -6, 0, [(-5, 0), (6, 0)], bob=0, x=1, cape=dict(leve=6, devant=0)), 80),
]
# --- Fente éclair (6 décembre, ligne 1 de la planche de Raph) -------------------------------------------
# Le deuxième coup refait d'après la référence : il ramène l'arme en arrière et s'assoit sur la jambe arrière
# (deux images d'anticipation, le buste recule), puis tout part d'un coup : le buste se jette en avant, la jambe
# arrière se tend, la hampe sort jusqu'au bout. L'extension complète est tenue un instant (suspension à
# l'impact), la cape arrive en retard (elle se lève encore pendant la tenue, puis dépasse en avant au retour).
# Le retour est court mais souple : la hampe rentre, il se redresse, glisse l'arme dans son dos, et la dernière
# image est la pose de repos elle-même (l'arme sanglée), pour que le passage au repos ne saute pas.
def _au_dos(pose, retard=0):
    """Le Sépale sanglé dans le dos, pour une pose de profil (même place que porte_dos)."""
    a, b = DOS["prise"]
    inc = pose.get("incline", 0)
    import sepale as sp
    if sp.FERME_STYLE == "lance":
        e = _dos_bouton(48, co.col(93), inc, retard=retard)
        e["plan"] = "fond"
        return e
    angle, dx = angle_dos(inc)
    return dict(prise=(a + dx - inc * b / 24, b * co.KY + retard), angle=angle,
                allonge=DOS["allonge"], ouverture=0, plan="fond", dos=True)


def _rangee(duree=90):
    """La première image du repos, l'arme au dos : la fin des coups (la pose de repos elle-même)."""
    import anim_heros as ah
    return (dict(ah.REPOS[0][0], porte=True), duree)


_FENTE_PIEDS = [(-18, 0), (17, 0)]          # essais : (-15, 16), buste penché de 8 (moins étiré)
FENTE_ECLAIR = [
    # anticipation : l'arme ramenée en arrière, le poids sur la jambe arrière, le buste recule
    (_estoc((-5, 7), 96, -8, -2, [(-8, 0), (5, 0)], bob=2, cou_dy=1,
            cape=dict(leve=6, devant=-7, avant=(3, -1), ourlet=(2, 0))), 60),
    (_estoc((-8, 8), 99, -9, -4, [(-10, 0), (5, 0)], bob=4, cou_dy=1,
            cape=dict(leve=2, devant=-10, avant=(3, -1), ourlet=(2, 0)), effets=[("lueur", 2)]), 80),
    # le départ : le buste se jette, la hampe sort, la cape n'a pas encore suivi (traînée, une image)
    (_estoc((20, 4), 90, 20, 9, [(-16, 0), (17, 0)], bob=4, x=3, cape=dict(leve=24, devant=4, long=1, avant=(2, -1)),
            effets=[("traine", 54, 4.0)]), 30),
    # extension complète : la silhouette étirée, l'éclat de la pointe
    (_estoc((22, 5), 90, 23, 10, _FENTE_PIEDS, bob=5, x=4, cape=dict(leve=46, devant=11, long=1, onde=2, gonfle=1, avant=(2, -1)),
            effets=[("eclat", 7)]), 45),
    # suspension à l'impact : le corps tient, la cape arrive encore (elle se lève tout en haut)
    (_estoc((22, 5), 90, 23, 10, _FENTE_PIEDS, bob=5, x=4, cape=dict(leve=58, devant=13, long=1, onde=-1, gonfle=1, avant=(2, -1)),
            effets=[("eclat", 2), ("anneau", 6), ("sillage", 30, 8)]), 40),
    # retour : la hampe rentre, le buste se relève, la cape retombe et dépasse
    (_estoc((15, 5), 91, 8, 5, [(-14, 0), (15, 0)], bob=3, x=3, ouv=0.08, cape=dict(leve=40, devant=8, avant=(1, -1)),
            effets=[("sillage", 20, 9)]), 70),
    (_estoc((9, 6), 88, -2, 1, [(-8, 0), (9, 0)], bob=1, x=2, ouv=0.03, cape=dict(leve=14, devant=1, avant=(0, 0))), 70),
    # en garde (6 décembre, nuit) : l'arme reste en main pour enchaîner ; le rangement est l'animation « rangement »
    (_estoc((8, 6), 90, -8, 1, [(-6, 0), (6, 0)], bob=1, x=1, cape=dict(leve=8, devant=1, avant=(0, 0))), 70),
]
FENTE_ECLAIR_RANGEE = FENTE_ECLAIR[:-1] + [
    (_estoc((-1, -1), -20, -10, 0, [(-5, 0), (6, 0)], bob=0, x=1, cape=dict(leve=4, devant=-2, ourlet=(1, 0)),
            sepale=_au_dos({}, -4)), 70),
    _rangee(90),
]
# --- Le jab (premier coup), 6 décembre au soir : demande de Raph, « pas d'animation, juste la lame qui avance et
# repart ». Le corps ne bouge pas d'un pixel (pose, cape, pieds) : seule la hampe télescopique sort, tient un
# instant (petit éclat à la pointe), et rentre. « geste » : le jab du 3 décembre (épaule, poids, cape).
_JAB_CORPS = dict(pieds=[(-5, 0), (6, 0)], bob=0, cape=dict(leve=6, devant=0, avant=(0, 0)))


def _jab(allonge, effets=None, ouv=0.0):
    return _estoc((9, 6), 90, allonge, 0, effets=effets, ouv=ouv, **_JAB_CORPS)


JAB_LAME = [
    (_jab(-12), 60),
    (_jab(12), 25),
    (_jab(16, effets=[("eclat", 3)]), 50),     # pointe à +65 px des pieds, comme avant (portee_1)
    (_jab(2), 50),
    (_jab(-12), 60),
    _rangee(80),
]
# Jab engagé (6 décembre, nuit : « qu'il se baisse un peu, se plie un peu, plus investi ») : la lame reste le
# geste principal (elle sort de la hampe), mais tout le corps l'accompagne : il charge le poids sur la jambe
# arrière en se tassant, puis se plie en avant et descend pendant que la lame part ; la cape suit en retard. La fin
# reste EN GARDE, l'arme en main, pour enchaîner (le rangement est une animation à part, « rangement »).
# Aucun effet lumineux sur ce coup (demande de Raph) : ni traînée, ni éclat, ni lueur. Pointe à +70 px des pieds.
# 7 décembre, retour de Raph (le jab « un peu plus long, portée + ») : la lame sort de 12 px de plus au coup porté
# (pointe à +82 px des pieds au lieu de +70 ; portee_1 76 au lieu de 64). 0 rend le jab du 6 décembre.
JAB_PLUS = 12


def _jab_engage(k, plus=None):
    """k : amplitude du corps (1 : modéré, 1,4 : engagé) ; plus : px de lame en plus au coup porté."""
    plus = JAB_PLUS if plus is None else plus

    def c(v):
        return int(round(v * k))
    return [
        # il charge : le poids en arrière, il se tasse, la lame rentrée contre lui
        (_estoc((3, 7), 92, -10, -c(2), [(-7, 0), (5, 0)], bob=c(2), cou_dy=1,
                cape=dict(leve=6, devant=-5, avant=(2, -1), ourlet=(1, 0))), 70),
        # départ : il se plie en avant et descend, le pied avant glisse ; la cape n'a pas suivi
        (_estoc((14 + c(1), 5), 90, 1 + plus, c(5), [(-9, 0), (8, 0)], bob=c(3), x=1,
                cape=dict(leve=14, devant=2, avant=(2, -1))), 25),
        # tenue : plié, la lame au bout ; la cape arrive
        (_estoc((15 + c(1), 5), 90, 4 + plus, c(6), [(-9, 0), (8, 0)], bob=c(3), x=1,
                cape=dict(leve=30, devant=7, long=1, onde=1, avant=(1, -1))), 50),
        # la lame rentre, il se relève à moitié, la cape dépasse
        (_estoc((12, 5), 91, -4 + plus // 2, c(4), [(-8, 0), (7, 0)], bob=c(2), x=1,
                cape=dict(leve=28, devant=8, onde=-1, avant=(1, -1))), 50),
        # en garde : un peu fléchi, l'arme pointée devant
        (_estoc((9, 6), 90, -6, c(2), [(-7, 0), (6, 0)], bob=1, cape=dict(leve=14, devant=3, avant=(1, 0))), 60),
        (_estoc((8, 6), 90, -8, 1, [(-6, 0), (6, 0)], bob=1, cape=dict(leve=8, devant=1, avant=(0, 0))), 70),
    ]


# La lame du jab : au-delà de cette longueur, la hampe de bois sombre apparaît entre la poignée et la lame
# (None : sepale.LAME_MAX, 34 px, comme les autres coups). 7 décembre (retour de Raph : « le manche est un tout
# petit peu trop long pour la première attaque ») : 38, la hampe raccourcit de 4 px, la portée reste (+82 px).
# Essais : lame 42 (hampe presque absente), portée réduite à +78 (JAB_PLUS 8, lame 34 ou 38) ou +76 (6, lame 40).
JAB_LAME_MAX = 38


def _lame_jab(images):
    if JAB_LAME_MAX is None:
        return images
    return [(dict(p, sepale=dict(p["sepale"], lame_max=JAB_LAME_MAX)) if "sepale" in p else p, d) for p, d in images]


JAB_MODERE = _lame_jab(_jab_engage(1.0))
JAB_ENGAGE = _lame_jab(_jab_engage(1.4))
JAB = "engage"          # "lame" : la lame seule (6 décembre au soir) ; "modere" : corps moins engagé
ESTOC_1_GESTE = ESTOC_1
ESTOC_1 = {"lame": JAB_LAME, "modere": JAB_MODERE, "engage": JAB_ENGAGE, "geste": ESTOC_1}[JAB]

# « eclair » : la fente de la planche (6 décembre) ; « avant » : celle du 3 décembre
FENTE = "eclair"
ESTOC_2_AVANT_ECLAIR = ESTOC_2
if FENTE == "eclair":
    ESTOC_2 = FENTE_ECLAIR

# --- Balayage horizontal (6 décembre, ligne 3 de la planche) : le troisième coup de l'enchaînement ----------
# L'arme part de derrière lui, sur le côté, et la pointe décrit une large ellipse horizontale (mouvement.balai) :
# derrière et loin de nous, puis devant lui en passant de notre côté, plus bas, et finit loin devant, un peu
# relevée. L'arc s'accélère (peu d'écart entre les deux premières images de préparation, beaucoup ensuite).
# Chaque partie a son retard : les épaules partent d'abord, le buste suit, les jambes pivotent (le pied avant
# se soulève un instant), la cape s'ouvre en dernier, gonfle, et retombe pendant que lui est déjà en garde.
# 7 décembre, retour de Raph (la portée du balayage « augmente aussi un peu ») : la hampe sort de 10 px de plus pendant l'arc
# (portee_3 84 au lieu de 74). 0 rend le balayage du 6 décembre.
BALAI_PLUS = 10


def _balai(main, theta, penche, pieds, bob=2, allonge=14, cape=None, effets=None, **k):
    if allonge >= 12:
        allonge += BALAI_PLUS          # l'arc et la fin ; la préparation (arme courte, derrière lui) ne change pas
    sp_ = dict(mv_.balai(theta, allonge), ouverture=0,
               plan="devant" if 0 <= theta % 360 <= 180 else "fond")
    return _estoc(main, 0, 0, penche, pieds, bob, cape, effets=effets, sepale=sp_, **k)


import mouvement as mv_
BALAYAGE = [
    # passage (6 décembre, nuit) : il vient de la garde (jab, fente ou riposte), l'arme pointée devant ; il la
    # relève en la ramenant vers l'arrière pendant que les épaules tournent déjà (essais : _balai à 280°, l'arme
    # vue par la pointe, illisible ; droite devant le visage, qu'elle cache)
    (_estoc((0, 3), -55, -6, -1, [(-7, 0), (6, 0)], bob=2, cape=dict(leve=10, devant=-2, avant=(1, -1)),
            sepale=dict(ouverture=0, angle=-55, allonge=-6, plan="fond")), 50),
    # préparation : l'arme ramenée sur le côté, derrière, le poids en arrière, les épaules tournées
    (_balai((-7, 3), 200, -3, [(-9, 0), (6, 0)], bob=2, allonge=4, cape=dict(leve=6, devant=-6, avant=(2, -1), ourlet=(1, 0))), 70),
    (_balai((-9, 2), 212, -4, [(-10, 0), (6, 0)], bob=3, allonge=6, cou_dy=1, cape=dict(leve=4, devant=-9, avant=(3, -1), ourlet=(2, 0)),
            effets=[("lueur", 1)]), 90),
    # l'arc : il passe de notre côté, bas, le buste suit, la cape n'a pas encore bougé
    (_balai((1, 2), 130, 3, [(-11, 0), (10, 0)], bob=3, allonge=12, cape=dict(leve=12, devant=0, avant=(2, -1)),
            effets=[("arc", 215, 130, 5)]), 30),
    (_balai((10, 1), 55, 7, [(-14, 0), (13, -1)], bob=4, x=2, cape=dict(leve=30, devant=8, long=1, onde=1, avant=(2, -1)),
            effets=[("arc", 190, 55, 8)]), 30),
    # pleine amplitude, l'arme droit devant : l'éclat
    (_balai((16, 1), 0, 8, [(-15, 0), (14, 0)], bob=4, x=3, cape=dict(leve=50, devant=12, long=1, onde=2, gonfle=1, avant=(2, -1)),
            effets=[("arc", 125, 0, 7), ("eclat", 5)]), 45),
    # l'élan continue, la pointe file loin de nous ; la cape s'ouvre tout en haut
    (_balai((15, 0), -35, 6, [(-13, 0), (14, 0)], bob=3, x=3, cape=dict(leve=58, devant=13, long=1, onde=-1, gonfle=1, avant=(2, -1)),
            effets=[("arc", 60, -35, 4)]), 45),
    # fin équilibrée, puis l'arme rangée
    (_balai((11, 3), -70, 3, [(-10, 0), (11, 0)], bob=2, x=2, cape=dict(leve=34, devant=7, avant=(1, -1))), 70),
    # en garde, la cape retombe encore (le rangement est l'animation « rangement »)
    (_estoc((8, 6), 90, -8, 1, [(-6, 0), (6, 0)], bob=1, x=1, cape=dict(leve=16, devant=3, avant=(1, 0))), 80),
]

# --- Rangement (6 décembre, nuit) : après un coup au sol, s'il n'enchaîne pas, il range l'arme depuis la garde.
# Animation à part, pour que l'enchaînement passe de garde en garde sans jamais revenir au repos.
RANGEMENT = [
    # la main remonte, l'aiguille se relève
    (_estoc((5, 3), 30, -10, 0, [(-6, 0), (6, 0)], bob=1, x=1, cape=dict(leve=6, devant=0, avant=(0, 0))), 50),
    # il glisse l'arme dans son dos, par-dessus l'épaule
    (_estoc((-1, -1), -20, -10, 0, [(-5, 0), (6, 0)], bob=0, x=1, cape=dict(leve=4, devant=-2, ourlet=(1, 0)),
            sepale=_au_dos({}, -4)), 60),
    _rangee(80),
]

# --- Attaque plongeante (6 décembre, ligne 6 de la planche) : bas + estoc, au sol comme en l'air ---------------
# Deux temps : en l'air, tout flotte (il bondit, replie les jambes, lève l'arme en l'armant et pivote pour la
# pointer vers le bas) ; puis la chute, rapide, l'aiguille droit sous lui, la cape tirée vers le haut. La pointe
# frappe le sol (éclat, poussière), il amortit en se ramassant, arrache l'arme et la range.
def _pointe_au_sol(main, angle, bob=0, cou_dy=0, enfonce=1):
    """L'allonge qui pose la pointe sur le sol (enfoncée de quelques pixels), la main en main (depuis le col)."""
    sol = 93 + CELLULE[3]
    ny = co.col(sol) + bob + cou_dy
    gy = ny + main[1]
    lon = (sol - 1 + enfonce - gy) / max(0.2, -math.cos(math.radians(angle)))
    return lon - _sp.MOYEU - _sp.POINTE + 1.0


_PLONGE_AIR = [(-5, -6), (3, -7)]
_PLONGE_CHUTE = [(-6, -9), (1, -11)]
# 6 décembre au soir (retour de Raph) : elle part d'un estoc en redescente (saut ou chute), jamais du sol, et
# l'aiguille ne traverse jamais le sol. Le piqué s'arrête dès que la POINTE touche (sepale.gd) : il reste un
# instant perché sur son arme plantée (onde de choc, éclat, éclats de sol), puis se laisse tomber sur ses pieds
# pendant que la hampe rentre, amortit (poussière), arrache l'arme et la range.
_CHUTE = dict(leve=70, devant=-4, long=1, avant=(0, -2))
# 7 décembre (Raph) : la plongeante n'est jamais verticale, toujours en diagonale raide, du côté où il regarde (ou
# celui où penche le joystick) : « plus verticale que horizontale ». BIAIS : l'écart à la verticale, en degrés
# (0 : la plongeante verticale du 6 décembre). Le jeu suit la même pente (sepale.gd, pente_plonge).
PLONGE_BIAIS = 25


def _plongee(b):
    a = 180 - b                      # l'aiguille vers le bas, inclinée vers l'avant
    m = (4 + round(b / 8), 9)        # la main avance un peu avec la pente
    pc = 2 + round(b / 10)           # le buste se penche derrière l'aiguille
    return [
        # en l'air, ça flotte : un sursaut, les jambes se replient, l'arme levée et armée derrière la tête
        (_estoc((0, -1), -25, -6, -1, _PLONGE_AIR, bob=-2, cape=dict(leve=30, devant=-4, avant=(2, -1), ourlet=(1, 0)),
                sepale=dict(ouverture=0, angle=-25, allonge=-6, plan="fond")), 90),
        # il pivote : la pointe vers le bas et vers l'avant, le buste au-dessus
        (_estoc((6, 5), 160 - b // 2, -4, 3, _PLONGE_AIR, bob=-2, cape=dict(leve=38, devant=2, avant=(2, -1))), 90),
        # dernier armé : il se ramasse sur l'arme (7 décembre, soir : plus de lueur au bout de l'aiguille, « la boule
        # lumineuse fait bizarre » ; aucun effet lumineux sur ce coup)
        (_estoc((5, 4), a - 4, -2, 2, [(-5, -8), (2, -9)], bob=-3, cape=dict(leve=46, devant=0, avant=(1, -1))), 60),
        # le piqué : l'aiguille sortie jusqu'au bout, dans la pente ; traînée, traits de vitesse
        (_estoc(m, a, 10, pc, _PLONGE_CHUTE, bob=-3, cape=dict(_CHUTE, onde=1),
                effets=[("traine", 26, 2.5), ("vitesse", 0, b)]), 40),
        (_estoc(m, a, 10, pc, _PLONGE_CHUTE, bob=-3, cape=dict(_CHUTE, leve=74, devant=-6, onde=-1),
                effets=[("sillage", 22, 7), ("vitesse", 1, b)]), 40),
        # la pointe touche : il reste perché sur l'arme plantée (même pose, la cape continue de monter) ; l'onde part
        (_estoc(m, a, 10, pc, _PLONGE_CHUTE, bob=-3, cape=dict(_CHUTE, leve=78, devant=-2, onde=1, gonfle=1),
                effets=[("onde", 12, 3), ("debris", 0)]), 70),   # l'éclat en étoile retiré (lumineux) ; la salle ajoute nuages, cailloux, fissures
        # il se laisse tomber sur ses pieds, la hampe rentre ; l'onde s'élargit, les éclats retombent
        (_estoc((7, 6), 164 - b // 2, _pointe_au_sol((7, 6), 164 - b // 2, 2, 0, 0), 3, [(-7, -2), (5, -1)], bob=2,
                cape=dict(leve=52, devant=6, avant=(1, -1)),
                effets=[("sillage", 10, 6)]), 60),         # en l'air : pas d'effet au sol (il tombe encore)
        # l'amorti : accroupi, l'arme plantée devant lui, la cape retombe en avant
        (_estoc((11, 4), 142, _pointe_au_sol((11, 4), 142, 5, 1, 0), 3, [(-7, 0), (7, 0)], bob=5, cou_dy=1,
                cape=dict(leve=30, devant=10, gonfle=1, avant=(1, 0)), effets=[("poussiere", 4, 0), ("onde", 20, 2, True), ("debris", 1)]), 70),
        (_estoc((11, 4), 142, _pointe_au_sol((11, 4), 142, 4, 1, 0), 2, [(-7, 0), (7, 0)], bob=4, cou_dy=1,
                cape=dict(leve=14, devant=7, avant=(1, 0)), effets=[("poussiere", 5, 1), ("onde", 25, 1, True)]), 80),
        # il arrache l'arme, se relève, la range
        (_estoc((8, 1), 140, _pointe_au_sol((8, 1), 140, 2, 0, -3), 1, [(-6, 0), (6, 0)], bob=2,
                cape=dict(leve=8, devant=2, avant=(0, 0))), 70),
        (_estoc((-1, -1), -20, -10, 0, [(-5, 0), (6, 0)], bob=0, cape=dict(leve=4, devant=-2, ourlet=(1, 0)),
                sepale=_au_dos({}, -4)), 70),
        _rangee(90),
    ]


PLONGEE_VERTICALE = _plongee(0)
PLONGEE = _plongee(PLONGE_BIAIS)

# En l'air (6 décembre, nuit : « plus penché, plus plié, mieux décomposé ») : il se ramasse en boule (genoux
# remontés, l'arme tirée contre lui, le buste en arrière), puis se déplie d'un coup : le buste se couche derrière
# l'aiguille, les jambes partent en arrière comme un ressort ; il tient, puis se regroupe en retombant.
# ESTOC_AIR_AVANT : celui d'avant (5 images, le corps presque droit).
_air = [(-4, -3), (5, -4)]
_AIR_BOULE = [(-6, -7), (2, -9)]
_AIR_DEPLIE = [(-11, -2), (0, -4)]
ESTOC_AIR_PLIE = [
    # il se ramasse : genoux remontés, le buste recule, l'arme tirée contre lui
    (_estoc((-5, 6), 98, -9, -3, [(-5, -6), (3, -8)], bob=-2, cou_dy=1,
            cape=dict(leve=36, devant=-5, avant=(2, -1), ourlet=(1, 0))), 50),
    (_estoc((-7, 7), 100, -10, -4, _AIR_BOULE, bob=-3, cou_dy=1,
            cape=dict(leve=40, devant=-7, avant=(3, -1), ourlet=(2, 0)), effets=[("lueur", 1)]), 60),
    # il se déplie : le buste se jette en avant, les jambes partent en arrière ; la cape n'a pas suivi
    (_estoc((17, 5), 92, 3, 7, [(-9, -3), (2, -5)], bob=-1, cape=dict(leve=30, devant=0, long=1, avant=(2, -1)),
            effets=[("traine", 30, 3.0)]), 25),
    # couché derrière l'aiguille : l'éclat ; la cape s'ouvre
    (_estoc((18, 5), 91, 4, 8, _AIR_DEPLIE, bob=-1, cape=dict(leve=52, devant=9, long=1, onde=1, gonfle=1, avant=(1, -1)),
            effets=[("eclat", 4)]), 45),
    (_estoc((17, 5), 91, 3, 8, _AIR_DEPLIE, bob=-1, cape=dict(leve=58, devant=11, long=1, onde=-1, avant=(1, -1)),
            effets=[("sillage", 16, 7)]), 45),
    # il se regroupe : la hampe rentre, les jambes reviennent sous lui
    (_estoc((12, 6), 93, -2, 4, [(-7, -4), (3, -6)], bob=0, ouv=0.06, cape=dict(leve=44, devant=7, avant=(1, -1))), 60),
    (_estoc((7, 6), 70, -7, 1, _air, bob=0, cape=dict(leve=38, devant=4, avant=(1, -1))), 60),
]
ESTOC_AIR_AVANT = [
    (_estoc((-1, 5), 94, -6, -1, _air, bob=0, cape=dict(leve=30, devant=0, avant=(2, -1)), effets=[("lueur", 1)]), 60),
    (_estoc((15, 4), 91, 4, 4, [(-7, -4), (4, -6)], bob=-1, cape=dict(leve=50, devant=9, long=1, onde=1, avant=(1, -1)),
            effets=[("traine", 30, 3.0)]), 25),
    (_estoc((16, 4), 91, 5, 4, [(-7, -4), (4, -6)], bob=-1, cape=dict(leve=52, devant=10, long=1, avant=(1, -1)),
            effets=[("eclat", 4)]), 45),
    (_estoc((12, 5), 92, 1, 2, _air, bob=0, ouv=0.06, cape=dict(leve=44, devant=7, avant=(1, -1)),
            effets=[("sillage", 16, 7)]), 60),
    (_estoc((7, 6), 50, -6, 1, _air, bob=0, cape=dict(leve=40, devant=5, avant=(1, -1))), 60),
]
AIR = "plie"            # "avant" : l'estoc aérien d'avant le 6 décembre au soir
ESTOC_AIR = ESTOC_AIR_PLIE if AIR == "plie" else ESTOC_AIR_AVANT
# Riposte (après une parade parfaite) : sans anticipation, l'arme part de la garde, plus loin.
RIPOSTE = [
    (_estoc((10, 4), 86, -2, 2, [(-7, 0), (6, 0)], bob=2, ouv=0.3, cape=dict(leve=12, devant=2, avant=(1, 0))), 30),
] + ESTOC_2[2:]
# Estoc plongeant (depuis le planage) : la corolle se referme d'un coup, l'aiguille pointe devant et un peu
# vers le bas, le corps se couche derrière elle.
ESTOC_PLONGEANT = [
    en_vol([(dict(plane(1, 1, 0), sepale=dict(ouverture=echelonne(1.08, 0.2, 0.7), angle=10, allonge=18)), 40)])[0],
    (_estoc((2, 4), 100, 0, 1, [(-6, -4), (2, -3)], bob=0, cape=dict(leve=46, devant=6, avant=(2, -1)),
            effets=[("lueur", 1)]), 40),
    (_estoc((17, 6), 104, 12, 6, [(-10, -5), (0, -6)], bob=-1, cape=dict(leve=62, devant=12, long=1, onde=1, avant=(2, -1)),
            effets=[("traine", 40, 3.5)]), 40),
    (_estoc((17, 6), 104, 13, 6, [(-10, -5), (0, -6)], bob=-1, cape=dict(leve=64, devant=12, long=1, onde=-1, avant=(2, -1)),
            effets=[("eclat", 5)]), 70),
    (_estoc((12, 5), 96, 4, 3, _air, bob=0, ouv=0.06, cape=dict(leve=50, devant=8, avant=(1, -1)),
            effets=[("sillage", 22, 8)]), 60),
    (_estoc((7, 6), 50, -6, 1, _air, bob=0, cape=dict(leve=44, devant=5, avant=(1, -1))), 60),
]
# Les estocs d'avant le 3 décembre (pointes à +73 et +82 : trop proches pour se distinguer ; traits gris) :
# ESTOC_1, ESTOC_2 = ESTOC_1_AVANT, ESTOC_2_AVANT pour y revenir.
ESTOC_1_AVANT = [
    (_estoc((-1, 6), 92, -6, -1, [(-6, 0), (5, 0)], bob=2, cape=dict(leve=8, devant=-4, avant=(2, -1), ourlet=(1, 0))), 70),
    (_estoc((16, 5), 90, 10, 4, [(-8, 0), (8, 0)], bob=1, cape=dict(leve=34, devant=8, long=1, onde=1, avant=(1, -1)),
            effets=[_trait(5, -4, 8)]), 60),
    (_estoc((16, 5), 90, 12, 4, [(-8, 0), (8, 0)], bob=1, cape=dict(leve=38, devant=9, long=1, onde=-1, avant=(1, -1))), 40),
    (_estoc((13, 5), 92, 6, 3, [(-7, 0), (7, 0)], bob=1, ouv=0.08, cape=dict(leve=28, devant=6, avant=(1, -1))), 60),
    (_estoc((10, 5), 88, 0, 1, [(-6, 0), (6, 0)], bob=1, ouv=0.03, cape=dict(leve=14, devant=2, avant=(1, 0))), 60),
    (_estoc((6, 7), 40, -6, 0, [(-4, 0), (5, 0)], bob=0, cape=dict(leve=6, devant=0, avant=(0, 0))), 60),
]
ESTOC_2_AVANT = [
    (_estoc((-3, 7), 94, -6, -2, [(-8, 0), (5, 0)], bob=3, cou_dy=1,
            cape=dict(leve=4, devant=-8, avant=(3, -1), ourlet=(2, 0))), 90),
    (_estoc((18, 3), 89, 14, 6, [(-10, 0), (12, 0)], bob=2, x=3, cape=dict(leve=50, devant=11, long=1, onde=2, gonfle=1, avant=(2, -1)),
            effets=[_trait(3, -6, 10), _trait(5, 0, 12)]), 80),
    (_estoc((18, 3), 89, 15, 6, [(-10, 0), (12, 0)], bob=2, x=3, cape=dict(leve=54, devant=12, long=1, onde=-1, gonfle=1, avant=(2, -1))), 40),
    (_estoc((15, 4), 91, 8, 4, [(-9, 0), (11, 0)], bob=2, x=3, ouv=0.1, cape=dict(leve=36, devant=8, avant=(1, -1))), 80),
    (_estoc((11, 5), 89, 0, 2, [(-7, 0), (9, 0)], bob=1, x=2, ouv=0.04, cape=dict(leve=16, devant=2, avant=(1, 0))), 80),
    (_estoc((6, 7), 40, -6, 0, [(-5, 0), (6, 0)], bob=0, x=1, cape=dict(leve=6, devant=0)), 80),
]

# Repères pour le jeu : image (0-indexée) où la zone active commence et sa durée en images
# Image tenue pendant l'arrêt sur image quand le coup touche (l'extension avec son éclat, jamais la traînée) ;
# sans repère : l'image qui suit la première du coup
TENUE = {"balayage": 5, "plongee": 4, "estoc_air": 3}
ACTIF = {"estoc_1": (1, 2), "estoc_2": (2, 3), "balayage": (3, 4), "plongee": (3, 2), "estoc_air": (2, 2), "riposte": (1, 3), "estoc_plongeant": (2, 2)}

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
    "balayage": dict(images=BALAYAGE, boucle=False),
    "plongee": dict(images=PLONGEE, boucle=False),
    "rangement": dict(images=RANGEMENT, boucle=False),
    "estoc_air": dict(images=ESTOC_AIR, boucle=False),
    "riposte": dict(images=RIPOSTE, boucle=False),
    "estoc_plongeant": dict(images=ESTOC_PLONGEANT, boucle=False),
}
# longue descente : on lâche la direction et on se laisse porter ; boucle plus lente
# Parade : la corolle ouverte devant lui descend presque au sol. Avec le corps tassé (corps.py), le col descend et
# elle passait sous le sol : la main armée garde sa hauteur au-dessus du sol (le bras se lève d'autant).
for _n in ("ouverture_parade", "garde", "impact_parade", "parade_parfaite", "fermeture_parade"):
    ANIMATIONS[_n]["images"] = [(dict(_p, arme_au_sol=True), _d) for _p, _d in ANIMATIONS[_n]["images"]]
ANIMATIONS["plane_descente"] = dict(images=[(plane(0, 0, p, descente=1.0), 150) for p in range(PHASES_PLANE)],
                                    boucle=True)
for _b, _c in table_planage():
    ANIMATIONS[f"plane_{_b:+d}_{_c:+d}"] = dict(images=[(plane(_b, _c, p), 130) for p in range(PHASES_PLANE)],
                                               boucle=True)
# la pointe de la capuche, image par image (capuche.POINTES, sinon d'après le mouvement du corps)
import capuche as _cp
_cp.poser(ANIMATIONS)


def dessiner(pose):
    import mouvement as mv
    if pose.get("porte"):
        # une pose de repos (vue à 45°) avec l'arme au dos, posée dans la cellule
        from moteur import Toile
        w, h, dx, dy = CELLULE
        s = dessiner_porte({k: v for k, v in pose.items() if k != "porte"})
        t = Toile(w, h)
        t.c[dy:dy + s.h, dx:dx + s.w] = s.c
        t.sans_contour[dy:dy + s.h, dx:dx + s.w] = s.sans_contour
        return t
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
    sp.dessiner(d, (48 + prise[0], co.col(93) + prise[1]), sp.etat(**e))
    d.contour()
    mv.decaler(d, pose.get("dy", 0))     # le corps est déjà décalé par mv.dessiner
    vide = t.c == None  # noqa: E711
    t.c[vide] = d.c[vide]
    if e.get("dos") and sp.FERME_STYLE == "lance":
        # comme sur la référence : la boule de laiton et la hampe passent devant le bord de la cape (la sangle),
        # les trois feuilles restent derrière la capuche
        gy = int(math.floor(co.col(93) + prise[1])) + pose.get("dy", 0)
        devant = d.occ.copy()
        devant[:gy - 1] = False
        t.c[devant] = d.c[devant]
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
           "phases_planage": PHASES_PLANE, "actif": ACTIF, "tenue": TENUE, "animations": []}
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
