"""Attaque et parade au parapluie : les deux gestes clés du Vagabond.

Le parapluie est dessiné par projection inverse : pour chaque pixel, on se
demande où il tombe dans le repère du parapluie (u le long du manche, v en
travers). On peut ainsi l'incliner à n'importe quel angle et l'ouvrir à moitié,
sans trous ni pixels baveux.

Les images sont choisies une à une, avec des durées propres : anticipation
tenue, frappe très brève, dépassement, retour amorti. La capuche suit le corps
avec un temps de retard, la cape avec deux.
"""
from __future__ import annotations

import math

import vagabond as V

# Modèle retenu : toile cirée d'enterrement, sans accroc, à la forme de
# l'ombrelle (plus petite, bordée de dentelle noire).
COULEURS = {"u": "#1d1e25", "U": "#30323c", "z": "#474a56", "Q": "#5d606c", "n": "#6f7176",
            "x": "#3f2f24", "X": "#6a4e39"}
DEMI_LARGEUR = 12
PROFONDEUR = 6
BALEINES = 8
LONGUEUR = 16
CANNE = (26, 32)        # main sur la poignée quand le parapluie lui sert de canne


def _lerp(a, b, t):
    return a + (b - a) * t


def parapluie(main, angle, ouverture=0.0, longueur=LONGUEUR, phase=0.0, etire=0.0):
    """Le parapluie en pièce de dessin.

    main : (x, y) où la main serre le manche ; angle en degrés (0 = vers
    l'avant, 90 = vers le bas) ; ouverture de 0 (fermé) à 1 (ouvert), un peu
    plus pour un dépassement ; phase : rotation des baleines (parapluie qui
    tourne) ; etire : allongement de la toile pendant un geste rapide.
    """
    hx, hy = main
    a = math.radians(angle)
    ax, ay = math.cos(a), math.sin(a)
    px, py = -math.sin(a), math.cos(a)
    o = max(0.0, ouverture)
    sommet = longueur - 2
    prof = _lerp(8.5, PROFONDEUR, min(1.0, o)) + etire
    larg = _lerp(1.05, DEMI_LARGEUR, o)
    piece = {}
    # pointes des baleines sur l'ourlet, et festons entre elles
    pointes = [-larg + 2 * larg * k / BALEINES for k in range(BALEINES + 1)] if larg > 2.5 else []

    def surface(t):
        # profil arrondi du dôme : presque un quart d'ellipse
        return sommet - prof * (1 - math.sqrt(max(0.0, 1 - t * t))) ** 0.8

    def ourlet(v):
        if not pointes or o < 0.5:
            return sommet - prof
        d = min(abs(v - p) for p in pointes) / (larg / BALEINES)
        return sommet - prof + (1.0 if d > 0.45 else 0.0)   # la toile remonte entre deux baleines

    r = int(longueur + DEMI_LARGEUR * 1.3 + 4)
    for Y in range(hy - r, hy + r + 1):
        for X in range(hx - r, hx + r + 1):
            dx, dy = X - hx, Y - hy
            u = dx * ax + dy * ay
            v = dx * px + dy * py
            ch = None
            t = abs(v) / larg if larg else 9
            bord = ourlet(v)
            if t <= 1.0 and bord - 0.5 <= u <= surface(t) + 0.5:
                ch = "U"
                if v < -larg * 0.2 and u > bord + 1.2:
                    ch = "z"                          # côté éclairé
                if u < bord + 0.9 and o > 0.3:
                    ch = "u"                          # ourlet
                if o <= 0.3 and v > 0.2:
                    ch = "u"                          # toile roulée : ombre d'un côté
                if o > 0.3 and pointes:
                    # baleines en éventail, du sommet vers chaque pointe
                    for k, vb in enumerate(pointes[1:-1], 1):
                        vb2 = vb + (2 * larg / BALEINES) * (phase % 1.0)
                        if abs(vb2) >= larg:
                            continue
                        f = (sommet - u) / max(1.0, prof)
                        if 0.15 < f <= 1.05 and abs(v - vb2 * min(1.0, f)) < 0.5:
                            ch = "u" if ch != "z" else "U"
            elif o > 0.55 and t <= 1.0 and bord - 1.5 <= u < bord - 0.5 and round(v) % 2 == 0:
                ch = "Q"                              # dentelle sous l'ourlet
            elif abs(v) <= 0.55 and -0.5 <= u <= sommet:
                ch = "x"
            elif abs(v) <= 0.55 and sommet < u <= longueur + 0.4:
                ch = "n"
            if ch:
                piece.setdefault(Y, []).append((X, ch))
    if o > 0.5:
        for vb in pointes:
            u = sommet - prof - 0.6
            X = round(hx + u * ax + vb * px)
            Y = round(hy + u * ay + vb * py)
            piece.setdefault(Y, []).append((X, "n"))
    # poignée courbée, derrière la main
    for cu, cv, ch in ((-1, 0, "X"), (-2, 0.2, "X"), (-3, 0.9, "X"), (-3.3, 2, "x"), (-2.6, 2.9, "x")):
        X = round(hx + cu * ax + cv * px)
        Y = round(hy + cu * ay + cv * py)
        piece.setdefault(Y, []).append((X, ch))
    return piece


def _main(x, y):
    return {y: [(x, "m"), (x + 1, "M")], y + 1: [(x, "M"), (x + 1, "m")]}


def _vitesse(main, angle, longueur, decalage=5, n=4, ch="S"):
    """Traits de vitesse derrière la pointe, dans l'axe du coup."""
    a = math.radians(angle)
    ax, ay = math.cos(a), math.sin(a)
    px, py = -math.sin(a), math.cos(a)
    out = []
    for k, (v, l) in enumerate(((-3, 4), (3, 3), (-5, 2), (5, 2))[:n]):
        for i in range(l):
            u = longueur - decalage - i - k
            out.append((round(main[0] + u * ax + v * px), round(main[1] + u * ay + v * py), ch))
    return out


def _bouffee(centre, rayon, ch="s"):
    """Bouffée d'air à l'ouverture brusque : un anneau clairsemé."""
    cx, cy = centre
    out = []
    for k in range(10):
        a = 2 * math.pi * k / 10 - math.pi / 2
        if k % 3 == 1:
            continue
        out.append((round(cx + rayon * math.cos(a)), round(cy + rayon * math.sin(a) * 1.3), ch))
    return out


def _choc(x, y):
    """Étincelle d'impact sur la toile."""
    return [(x, y, "L"), (x + 1, y, "s"), (x - 1, y, "s"), (x, y - 1, "s"), (x, y + 1, "s"),
            (x + 2, y - 2, "S"), (x + 2, y + 2, "S"), (x - 2, y - 2, "S")]


def _pose_dos(tete=(0, 0), corps=(0, 0), jambes=((0, 0), (0, 0)), pan="repos", balance=0, angle=0):
    """Parapluie rangé dans le dos, main sur la cape."""
    import parapluie as P
    return V.Pose(tete=tete, corps=corps, jambes=jambes, pan=pan, balance=balance, yeux="proches",
                  objets=P.dos(dx=corps[0], dy=corps[1], angle=angle))


def _pose(main, angle, ouverture=0.0, tete=(0, 0), corps=(0, 0), jambes=((0, 0), (0, 0)),
          pan="repos", balance=0, traces=(), phase=0.0, etire=0.0, yeux="proches", poussiere=0,
          ruban=None, longueur=LONGUEUR):
    p = V.Pose(tete=tete, corps=corps, jambes=jambes, pan=pan if not ruban else "ruban",
               balance=balance, main=False, yeux=yeux, poussiere=poussiere, traces=list(traces),
               ruban=ruban or {})
    p.objets = [(parapluie(main, angle, ouverture, longueur, phase, etire), 0, 0, True),
                (_main(main[0] - 1, main[1] - 1), 0, 0, True)]
    return p


# ------------------------------------------------------------------ attaque
def attaque():
    """Estoc, en 11 images (environ 0,55 s).

    Il le dégaine par-dessus l'épaule, le ramène et se ramasse (anticipation tenue),
    puis se fend : le coup part en deux images à peine. Au bout du geste, le
    parapluie s'ouvre d'un coup sec (une « bouffée ») puis se referme : c'est la
    signature du coup. La capuche arrive après le corps, la cape encore après.
    Renvoie [(pose, durée en ms)].
    """
    L = LONGUEUR
    images = [
        # 0. départ : le parapluie dans le dos
        (_pose_dos(), 50),
        # 1. la main passe par-dessus l'épaule et tire le parapluie hors du dos
        (_pose((15, 30), -118, tete=(0, 0), corps=(-1, 0)), 45),
        # 2. il le fait passer au-dessus de lui vers l'avant ; le corps recule
        (_pose((18, 33), -58, tete=(-1, 0), corps=(-1, 1), pan="repos_b", balance=0), 40),
        # 3. armé : parapluie ramené en arrière, pointe vers l'avant et un peu en haut ;
        #    le corps se tasse, la tête suit en retard
        (_pose((18, 37), -10, tete=(-1, 1), corps=(-1, 1), jambes=((-2, 0), (1, 0)),
               pan="repos_b", balance=1), 60),
        # 4. armé, tenu : la tête finit de descendre (le temps se suspend)
        (_pose((17, 37), -14, tete=(-1, 2), corps=(-1, 1), jambes=((-2, 0), (1, 0)),
               pan="repos_b", balance=1), 100),
        # 5. départ du coup : étiré, la main a déjà fait la moitié du chemin
        (_pose((23, 37), -5, tete=(-1, 2), corps=(1, 1), jambes=((-3, 0), (2, 0)),
               pan="repos_b", balance=-1, etire=2.5,
               traces=_vitesse((23, 37), -5, L, 4, 4)), 30),
        # 6. fendu : bras au bout, pointe au plus loin, la capuche rattrape le corps
        (_pose((29, 37), 0, tete=(1, 1), corps=(2, 0), jambes=((-4, 0), (3, 0)),
               ruban={"angle": 172, "phase": 0.0, "longueur": 13, "amp": 1.0},
               traces=_vitesse((29, 37), 0, L, 6, 3)), 35),
        # 7. la bouffée : le parapluie s'ouvre d'un coup au bout du geste
        (_pose((29, 37), 0, 0.7, tete=(3, 1), corps=(2, 0), jambes=((-4, 0), (3, 0)),
               ruban={"angle": 168, "phase": 0.7, "longueur": 13, "amp": 1.3},
               traces=_bouffee((29 + L - 1, 37), 7)), 40),
        # 8. pleine ouverture, un peu au-delà ; la bouffée s'éloigne
        (_pose((29, 37), 1, 1.08, tete=(3, 1), corps=(2, 0), jambes=((-4, 0), (3, 0)),
               ruban={"angle": 176, "phase": 1.4, "longueur": 12, "amp": 1.2},
               traces=_bouffee((29 + L - 1, 37), 10, "S")), 70),
        # 9. la toile retombe d'elle-même
        (_pose((28, 37), 3, 0.62, tete=(3, 1), corps=(2, 0), jambes=((-4, 0), (3, 0)),
               pan="repos_b", balance=-2), 45),
        # 10. il le referme d'un geste sec en le ramenant
        (_pose((26, 37), 8, 0.2, tete=(2, 1), corps=(1, 0), jambes=((-3, 0), (2, 0)),
               pan="repos_b", balance=-2), 45),
        # 11. il le relève d'un tour de poignet ; le pied avant revient
        (_pose((23, 35), -40, tete=(2, 1), corps=(1, 0), jambes=((-2, 0), (1, 0)),
               pan="repos", balance=-1), 50),
        # 12. il le repasse par-dessus l'épaule
        (_pose((16, 31), -112, tete=(1, 1), corps=(0, 0)), 55),
        # 13. rangé dans le dos ; la capuche est encore en avant
        (_pose_dos(tete=(1, 1), angle=-6), 70),
        # 14. la tête se repose en dernier, le parapluie finit de se caler
        (_pose_dos(tete=(1, 0), angle=2), 80),
        (_pose_dos(), 90),
    ]
    return images


# ------------------------------------------------------------------ parade
def parade():
    """Parade : il ouvre le parapluie devant lui comme un bouclier et le fait
    tourner ; au choc, il recule d'un pas ; puis il le referme.
    Renvoie un dict de séquences [(pose, durée en ms)] : entree, tenue (en
    boucle), choc, sortie.
    """
    entree = [
        # 0. rangé dans le dos
        (_pose_dos(), 45),
        # 1. tiré du dos par-dessus l'épaule
        (_pose((15, 30), -118, tete=(0, 0)), 35),
        # 2. il le rabat vers l'avant, la tête rentre dans les épaules
        (_pose((21, 34), -40, 0.05, tete=(0, 1), corps=(0, 0)), 35),
        # 3. pointé devant lui, il commence à s'ouvrir ; le corps se met en garde
        (_pose((25, 36), 4, 0.45, tete=(0, 1), corps=(-1, 1), jambes=((-2, 0), (2, 0)),
               pan="repos_b", balance=1), 35),
        # 4. grand ouvert, au-delà de l'ouverture normale (le tissu claque)
        (_pose((25, 36), -2, 1.12, tete=(-1, 2), corps=(-1, 1), jambes=((-2, 0), (2, 0)),
               pan="repos_b", balance=1, traces=_bouffee((25 + LONGUEUR - 6, 36), 13, "S")), 55),
        # 5. la toile se stabilise
        (_pose((25, 36), 0, 0.97, tete=(-1, 2), corps=(-1, 1), jambes=((-2, 0), (2, 0)),
               pan="repos", balance=0), 70),
    ]
    tenue = []
    for k in range(4):
        # il fait tourner le parapluie : les baleines défilent, la toile ondule à peine
        tenue.append((_pose((25, 36), [0, 1, 0, -1][k], 1.0 - 0.03 * (k % 2), tete=(-1, 2), corps=(-1, 1),
                            jambes=((-2, 0), (2, 0)), phase=k * 0.5,
                            pan="repos_b" if k % 2 else "repos"), 90))
    choc = [
        # 0. impact : la toile s'enfonce, tout recule d'un coup
        (_pose((23, 36), 3, 0.86, tete=(-2, 2), corps=(-2, 1), jambes=((-3, 0), (1, 0)),
               pan="repos_b", balance=2, traces=_choc(23 + LONGUEUR - 3, 33), poussiere=1, phase=0.5), 45),
        # 1. il encaisse, glisse en arrière
        (_pose((22, 36), 1, 0.92, tete=(-3, 2), corps=(-2, 1), jambes=((-3, 0), (1, 0)),
               pan="repos_b", balance=1, poussiere=2, phase=1.0), 60),
        # 2. il revient en garde
        (_pose((24, 36), 0, 0.99, tete=(-1, 2), corps=(-1, 1), jambes=((-2, 0), (2, 0)),
               poussiere=3, phase=1.5), 80),
    ]
    sortie = [
        # 0. il le referme en le baissant
        (_pose((25, 36), 16, 0.55, tete=(-1, 1), corps=(0, 1), jambes=((-1, 0), (1, 0))), 45),
        # 1. fermé, il le relève
        (_pose((22, 34), -45, 0.12, tete=(0, 1), corps=(0, 0)), 50),
        # 2. par-dessus l'épaule
        (_pose((15, 30), -115, tete=(0, 1)), 55),
        # 3. rangé dans le dos ; la tête se relève en dernier
        (_pose_dos(tete=(0, 1), angle=-5), 70),
        (_pose_dos(), 90),
    ]
    return {"entree": entree, "tenue": tenue, "choc": choc, "sortie": sortie}


def sequence_parade():
    """Toute la parade d'un coup, pour l'aperçu : entrée, tenue, choc, tenue, sortie."""
    p = parade()
    return p["entree"] + p["tenue"] * 2 + p["choc"] + p["tenue"] + p["sortie"]
