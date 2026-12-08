"""Le Sépale, nouvelle forme (8 décembre 2026, référence de Raph : art/personnages/reference/sepale-lance-reference.jpg).

Retour de Raph : l'aiguille fermée ressemblait trop à l'aiguillon de Hollow Knight. La nouvelle forme, choisie par lui :
une lance d'enfant, hampe de bois sombre cerclée de bagues, et une tête de métal clair en fer de lance, flanquée de
deux lames-sépales qui s'écartent vers l'avant. Au dos, les deux sépales se referment contre la lame : un bouton de
trois feuilles au-dessus d'une boule de laiton.

La référence est en pixels de la même taille que ceux du jeu (1 pixel du jeu = 11 pixels de l'image) : on la
restitue pixel par pixel, en grilles dessinées à la main (comme la capuche), jamais en image retouchée. Pour les
angles qui ne sont pas dessinés, la grille tourne par RotSprite (agrandie ×8 en gardant les formes, tournée, puis
ramenée au pixel) : le dessin garde ses pixels, sans flou.

Repère des grilles : x le long de l'arme (0 : le centre de la main, la pointe vers la droite), y = 0 sur l'axe.
"""
import math
import numpy as np

LEGENDE = {"c": "creme", "I": "ivoire_ch", "o": "ivoire_ch_o", "t": "taupe", "g": "beige", "B": "brun_cl",
           "b": "brun", "f": "brun_f", "O": "or", "r": "rousseur", "K": "contour", "x": "reflet", "P": "pierre_cl",
           "w": "ivoire_fr_o", "W": "ivoire_fr"}


def _grille(lignes, x0):
    """{(x, y): code} d'une grille donnée rangée par rangée : (y, chaîne commençant à x0)."""
    px = {}
    for y, s in lignes:
        for i, ch in enumerate(s):
            if ch not in ". ":
                px[(x0 + i, y)] = ch
    return px


# --- La lance, sépales ouverts (l'estoc), de profil, pointe à droite, longueur nominale --------------------------
# Lue sur la référence (de la main à la pointe) : poignée gainée sous la main, une perle de laiton, la hampe de bois
# (une bague claire, une sombre), le collier (deux bagues), la douille, puis la tête : le fer en losange long, sa
# nervure plus sombre, la pointe de métal ; deux sépales en feuille, au-dessus et au-dessous, s'écartent vers l'avant
# (le haut un pixel plus long : on voit l'arme un peu de trois quarts).
#             x = -4      0         10        20        30      38
LANCE_LIGNES = [
    (-5, ".................................Ic"),
    (-4, ".............................Btoc"),
    (-3, "...........................Bttgcc"),
    (-2, "............Ic............BBBoIcKIIc"),
    (-1, "gIgIgIgI.OOBcIBBgfBBBgcIgcKKKBKoIIcccI"),
    (0,  "tbtbtbtb.OrbIobbtfbbbOIgOItOgtKBBBttttIccc"),
    (1,  "............oB.......BtoBtKKKfKooIIIII"),
    (2,  "..........................BBttIKooo"),
    (3,  "...........................BBtII"),
    (4,  ".............................toI"),
    (5,  "...............................o"),
]
LANCE = _grille(LANCE_LIGNES, -4)


# --- Au dos : le bouton fermé (les deux sépales rabattus contre le fer), vu comme sur la référence ---------------
# Trois feuilles : celle du milieu (le fer) la plus haute, celle de gauche (le sépale proche, au soleil) basse et
# large, celle de droite (le sépale lointain) dans l'ombre ; elles se rejoignent sur la boule de laiton (le
# collier), sous laquelle la perle et la hampe plongent derrière la cape. Dessiné à l'inclinaison de la référence
# (BOUTON_ANGLE, angle du Sépale : 0 la pointe en haut) ; x, y depuis le centre de la boule.
BOUTON_ANGLE = -18
#                  x = -8 ... +2
# 8 décembre (retour de Raph : « le haut un tout petit peu plus fin ») : une colonne de moins à gauche des sépales.
BOUTON_LIGNES = [
    (-15, "...c"),
    (-14, "...Io"),
    (-13, "...IoB"),
    (-12, "...IoB.c"),
    (-11, "...IotBo"),
    (-10, "...IotBIt"),
    (-9, "...KotBot"),
    (-8, "...oKtBot"),
    (-7, "..IooKBtB"),
    (-6, "..IootKtB"),
    (-5, "...IootBB"),
    (-4, "....IotBf"),
    (-3, ".....otBf"),
    (-2, "......tB"),
    (-1, ".......gc"),
    (0, "......gcIt"),
    (1, "......tgoB"),
    (2, ".......tB"),
    (3, "........Bb"),
    (4, "........gIo"),
    (5, ".........oB"),
    (6, ".........bf"),
]
# la version d'avant (plus large en haut), gardée :
BOUTON_LIGNES_LARGE = [
    (-15, "...c"),
    (-14, "...Io"),
    (-13, "...IoB"),
    (-12, "...IoB.c"),
    (-11, "...IotBo"),
    (-10, "...IotBIt"),
    (-9,  "..cKotBot"),
    (-8,  "..IoKtBot"),
    (-7,  ".cIooKBtB"),
    (-6,  ".IIootKtB"),
    (-5,  "..IIootBB"),
    (-4,  "...cIotBf"),
    (-3,  ".....otBf"),
    (-2,  "......tB"),
    (-1,  ".......gc"),
    (0,   "......gcIt"),
    (1,   "......tgoB"),
    (2,   ".......tB"),
    (3,   "........Bb"),
    (4,   "........gIo"),
    (5,   ".........oB"),
    (6,   ".........bf"),
]
BOUTON = _grille(BOUTON_LIGNES, -8)


# --- La lance aux sépales refermés, de profil (le rangement, et le départ de l'ouverture) --------------------------
# Les deux sépales rabattus contre le fer : une seule tête en bouton, plus étroite, qui garde la pointe.
LANCE_FERME_LIGNES = [
    (-3, "...........................cIIc"),
    (-2, "..........................BoIIccIIc"),
    (-1, "..........................KBtoIcccccIo"),
    (0,  "......................OIgOItoBttttttoIccc"),
    (1,  "..........................KBBtooIIIoot"),
    (2,  "..........................BtooIIoo"),
    (3,  "...........................toIo"),
]
_FERME_TETE = _grille(LANCE_FERME_LIGNES, -4)
LANCE_FERME = {k: v for k, v in LANCE.items() if k[0] < 22 and -1 <= k[1] <= 1 or k[0] < 22 and k[1] in (-2, 2) and k[0] < 15}
LANCE_FERME.update(_FERME_TETE)

# --- Longueur : la hampe est télescopique (les bagues sont ses joints) -----------------------------------------
HAMPE = (10, 16)          # colonnes de hampe nue entre la perle et le collier, qu'on allonge ou raccourcit
NOMINAL = 41              # x de la pointe à allonge 0 (sepale.MOYEU + sepale.POINTE)


def allonger(px, d):
    """La lance avec d px de hampe en plus (d < 0 : en moins, jusqu'à la perle comprise)."""
    d = int(round(d))
    a, b = HAMPE
    if d >= 0:
        out = {}
        for (x, y), ch in px.items():
            if x <= b:
                out[(x, y)] = ch
            else:
                out[(x + d, y)] = ch
        for i in range(d):                          # la hampe ajoutée : bois sombre, une bague claire tous les 7 px
            x = b + 1 + i
            out[(x, -1)] = "g" if i % 7 == 3 else "B"
            out[(x, 0)] = "t" if i % 7 == 3 else "b"
        return out
    # plus court : on retire d'abord la hampe nue, puis la perle et l'anneau
    enlever = list(range(b, a - 1, -1)) + [9, 8, 7, 6, 5, 4]
    enlever = enlever[:min(-d, len(enlever))]
    out = {}
    for (x, y), ch in px.items():
        if x in enlever:
            continue
        dec = sum(1 for e in enlever if e < x)
        out[(x - dec, y)] = ch
    return out


# --- RotSprite : tourner une grille sans perdre ses pixels ----------------------------------------------------------
def _scale2x(a):
    h, w = a.shape
    p = np.pad(a, 1, mode="edge")
    P = p[1:-1, 1:-1]
    A, D = p[:-2, 1:-1], p[2:, 1:-1]
    C, B = p[1:-1, :-2], p[1:-1, 2:]
    o = np.empty((2 * h, 2 * w), a.dtype)
    o[0::2, 0::2] = np.where((C == A) & (C != D) & (A != B), A, P)
    o[0::2, 1::2] = np.where((A == B) & (A != C) & (B != D), B, P)
    o[1::2, 0::2] = np.where((D == C) & (D != B) & (C != A), C, P)
    o[1::2, 1::2] = np.where((B == D) & (B != A) & (D != C), D, P)
    return o


CODES = list(LEGENDE)


def tourner(px, phi, k=1.0, miroir=False):
    """La grille tournée de phi degrés (sens des aiguilles d'une montre à l'écran), raccourcie de k le long de
    l'axe (vue en fuite), retournée haut-bas si miroir. Rend {(x, y): code}, (0, 0) restant la main."""
    if miroir:
        px = {(x, -y): c for (x, y), c in px.items()}
    xs = [x for x, _ in px]
    ys = [y for _, y in px]
    x0, y0 = min(xs) - 1, min(ys) - 1
    w, h = max(xs) - x0 + 2, max(ys) - y0 + 2
    a = np.zeros((h, w), np.int16)
    for (x, y), c in px.items():
        a[y - y0, x - x0] = CODES.index(c) + 1
    if abs(phi) < 1e-6 and k == 1.0:
        return dict(px)
    S = 8
    g = _scale2x(_scale2x(_scale2x(a)))
    f = math.radians(phi)
    cs, sn = math.cos(f), math.sin(f)
    R = int(math.hypot(w, h)) + 2
    out = {}
    for ty in range(-R + y0, R + y0 + h):
        for tx in range(-R + x0, R + x0 + w):
            # centre du pixel visé, ramené dans la grille d'origine (rotation inverse, puis on rallonge l'axe)
            X, Y = tx + 0.5 - 0.5, ty + 0.5 - 0.5
            u = (X * cs + Y * sn) / k
            v = -X * sn + Y * cs
            sx, sy = (u - x0 + 0.5) * S, (v - y0 + 0.5) * S
            ix, iy = int(math.floor(sx)), int(math.floor(sy))
            if 0 <= ix < g.shape[1] and 0 <= iy < g.shape[0] and g[iy, ix]:
                out[(tx, ty)] = CODES[g[iy, ix] - 1]
    return out


def peindre(t, G, px):
    """Pose la grille sur la toile, la main (0, 0) au pixel G. Rend le masque peint."""
    m = t.vide()
    gx, gy = int(math.floor(G[0])), int(math.floor(G[1]))
    for (x, y), c in px.items():
        X, Y = gx + x, gy + y
        if 0 <= X < t.w and 0 <= Y < t.h:
            t.c[Y, X] = LEGENDE[c]
            m[Y, X] = True
    return m


# --- Les sépales mobiles : ils basculent en arrière à l'ouverture (le déverrouillage) ---------------------------
PIVOTS = {"haut": (23, -2), "bas": (23, 2)}


def _sepale_px(px, cote):
    """Les pixels d'un sépale (et de la fente sombre qui le sépare de la douille) dans une grille de lance."""
    if cote == "haut":
        return {(x, y): c for (x, y), c in px.items() if x >= 22 and (y <= -2 or (y == -1 and x <= 26))}
    return {(x, y): c for (x, y), c in px.items() if x >= 22 and (y >= 2 or (y == 1 and x <= 26))}


# Les sépales dessinés à la main dans leurs trois positions (une rotation au pixel les réduisait en miettes) :
# écartés vers l'avant (la grille LANCE), dressés à angle droit (le verrou saute), rabattus contre la hampe, la
# pointe vers la main (ouvert : ils tiennent la corolle par en dessous). x, y comme LANCE ; haut, le bas en miroir.
SEPALE_DRESSE = _grille([(-8, "..c"), (-7, ".cI"), (-6, ".cIo"), (-5, "cIoB"), (-4, "cIot"), (-3, ".IoB"),
                         (-2, ".otB"), (-1, "KKBK")], 21)
SEPALE_RABATTU = _grille([(-4, ".cII"), (-3, "cIIoot"), (-2, ".ootBBB"), (-1, "....KK")], 17)


def avec_sepales(px, bascule):
    """La lance, ses deux sépales basculés de « bascule » degrés vers l'arrière (0 : écartés vers l'avant comme
    à l'estoc ; 60 à 100 : dressés ; au-delà : rabattus contre la hampe)."""
    if bascule < 30:
        return dict(px)
    out = {k: v for k, v in px.items() if k not in _sepale_px(px, "haut") and k not in _sepale_px(px, "bas")}
    for x in range(22, 27):
        out[(x, 0)] = out.get((x, 0), "t")
    forme = SEPALE_DRESSE if bascule < 100 else SEPALE_RABATTU
    for (x, y), c in forme.items():
        if c == "K" and (x, y) in out:
            continue
        out[(x, y)] = c
        if c != "K":
            # le sépale du dessous, en miroir, dans l'ombre
            out[(x, -y)] = {"c": "I", "I": "o", "o": "t", "t": "B", "B": "b"}.get(c, c)
        elif (x, -y) not in out:
            out[(x, -y)] = c
    return out


def orienter(px, ang, dessous=0.0):
    """La grille (pointe à droite) tournée à l'angle du Sépale (0 en haut, 90 à droite), en fuite si dessous."""
    k = max(0.25, math.cos(math.radians(dessous)))
    a = ((ang % 360) + 360) % 360
    if a > 180:                          # pointe vers la gauche : retournée, le dessus reste en haut
        px = {(-x, y): c for (x, y), c in px.items()}
        phi = a - 270
    else:
        phi = a - 90
    if abs(phi) < 3 and k > 0.97:
        return px
    return tourner(px, phi, k)


def bascule_de(o):
    """Bascule des sépales selon l'ouverture : ils partent les premiers et ont fini au tiers de l'ouverture."""
    x = min(1.0, max(0.0, o / 0.3))
    return 125.0 * x * x * (3 - 2 * x)


def dessiner(t, G, E):
    """Le Sépale fermé, nouvelle forme : la lance (sépales ouverts, E['sepales'] 1) ou refermés (0), ou au dos le
    bouton (E['dos']). L'angle suit sepale.py : 0 la pointe en haut, 90 vers la droite."""
    ang = E.get("angle", 0.0)
    if E.get("dos"):
        phi = ang - BOUTON_ANGLE
        px = BOUTON if abs(phi) < 4 else tourner(BOUTON, phi)
        return peindre(t, G, px)
    base = LANCE if E.get("sepales", 1.0) >= 0.5 else LANCE_FERME
    o = E.get("ouverture", 0.0)
    o = max(o) if isinstance(o, (list, tuple)) else o
    if base is LANCE and o > 0.001:
        base = avec_sepales(LANCE, bascule_de(o))
    px = allonger(base, E.get("allonge", 0.0))
    return peindre(t, G, orienter(px, ang, E.get("dessous", 0.0)))


def hampe_ouverte(t, G, E, o):
    """La lance quand la corolle est sortie : hampe, perle, collier, fer ; les sépales rabattus."""
    px = allonger(avec_sepales(LANCE, bascule_de(o)), E.get("allonge", 0.0))
    return peindre(t, G, orienter(px, E.get("angle", 0.0), E.get("dessous", 0.0)))


# --- L'ouverture, dessinée dans le plan de l'arme (premier retour : le modèle 3D, aux étapes intermédiaires, donnait
# des nervures en antennes et des petits bras invisibles) ---------------------------------------------------------
# Trois temps, chacun lisible à la taille du jeu (et chacun un bruit plus tard) :
#   1. le verrou (f < 0,12) : les sépales se dressent puis se rabattent contre la hampe — « clac » ;
#   2. les bras (0,12 à 0,5) : le curseur de laiton remonte la hampe ; ses petits bras clairs, articulés d'un point
#      doré, poussent six nervures sombres qui sortent du collier et s'écartent — cliquetis ;
#   3. la corolle (au-delà) : la toile se tend entre les nervures, d'abord en plis étroits, puis pleine — « froup ».
# Les nervures partent vers la main : la corolle est creuse de son côté (elle prend les coups, et l'air en vol).
NERVURES_PROFIL = [(1.0, 1.0), (0.68, 0.94), (0.38, 0.86)]     # (part de l'angle, part de la longueur), du bord vers l'axe
ALPHA_FIN = 46    # angle atteint à la fin du dessin à plat : la corolle 3D prend le relais à mi-ouverture, de même forme


def _lisse01(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def mecanisme(t, G, E, f):
    """Le Sépale en train de s'ouvrir (f de 0 à 1) : lance, sépales, curseur, petits bras, nervures, toile."""
    a = math.radians(E.get("angle", 0.0))
    d = (math.sin(a), -math.cos(a))
    n = (d[1], -d[0])                       # le côté « haut » quand la pointe est à droite
    gx, gy = G
    al = E.get("allonge", 0.0)
    uh = 26 + al                            # le collier, d'où sortent les nervures (base du fer)

    def P(u, v):
        return (gx + d[0] * u + n[0] * v + 0.5, gy + d[1] * u + n[1] * v + 0.5)

    m = hampe_ouverte(t, G, E, f)
    g = _lisse01((f - 0.12) / 0.88)
    ur = uh - 13 + 9 * _lisse01(f / 0.6)    # le curseur remonte (il a fini aux trois cinquièmes)
    if g <= 0:
        mm = t.trait([P(ur, 0), P(ur + 1, 0)], 2)
        t.c[mm] = "or"
        return m | mm
    lmax = 17.0 * E.get("taille", 1.3)
    L = lmax * (0.35 + 0.65 * g)            # les nervures sortent du collier (télescopiques)
    alpha = 9 + ALPHA_FIN * g               # angle avec la hampe, côté main
    pointes, bras = {}, []
    for cote in (1, -1):
        for k, (fa, fl) in enumerate(NERVURES_PROFIL):
            ang = math.radians(alpha * fa)
            vx, vy = -math.cos(ang), cote * math.sin(ang)
            l = L * fl
            mil = (uh + vx * l * 0.5, cote * (abs(vy) * l * 0.5 + 1.2 * g))   # elle ploie (la toile tire)
            bout = (uh + vx * l, vy * l)
            pointes[(cote, k)] = [(uh, 0.0), mil, bout]
            bras.append(((ur + 0.5, cote * 0.6), (uh + vx * l * 0.45, vy * l * 0.45 + cote * 0.6 * g)))
    # 3. la toile : entre deux nervures voisines d'un même côté, et entre les deux nervures intérieures ; pliée, le
    # creux entre deux bouts remonte vers le collier, puis elle se tend
    tg = _lisse01((g - 0.25) / 0.6)
    if tg > 0:
        paires = [((c, 0), (c, 1)) for c in (1, -1)] + [((c, 1), (c, 2)) for c in (1, -1)] + [((1, 2), (-1, 2))]
        for p1, p2 in paires:
            b1, b2 = pointes[p1][2], pointes[p2][2]
            cx, cy = (b1[0] + b2[0]) / 2, (b1[1] + b2[1]) / 2
            creux = (uh + (cx - uh) * (0.45 + 0.5 * tg), cy * (0.45 + 0.5 * tg))
            mp = t.poly([P(uh, 0), P(*pointes[p1][1]), P(*b1), P(*creux), P(*b2), P(*pointes[p2][1])])
            haut = p1[0] > 0 and p2[0] > 0
            bas = p1[0] < 0 and p2[0] < 0
            t.c[mp] = "ivoire_ch" if haut else "beige" if bas else "ivoire_ch_o"
            mb = t.trait([P(*b1), P(*creux), P(*b2)])
            t.c[mb & mp] = "creme" if haut else "ivoire_ch_o" if bas else "beige"
            m |= mp
    # les nervures (bois sombre), leur bout doré
    for (cote, k), pts in pointes.items():
        mm = t.trait([P(*q) for q in pts])
        t.c[mm] = "brun_f" if k == 0 else "brun"
        m |= mm
        bx, by = (int(c) for c in P(*pts[2]))
        if 0 <= bx < t.w and 0 <= by < t.h:
            t.c[by, bx] = "or"
            m[by, bx] = True
    # 2. les petits bras, clairs, par-dessus, avec leur articulation dorée
    for c, j in bras:
        mm = t.trait([P(*c), P(*j)])
        t.c[mm] = "beige"
        m |= mm
        jx, jy = (int(v) for v in P(*j))
        if 0 <= jx < t.w and 0 <= jy < t.h:
            t.c[jy, jx] = "or"
    mm = t.trait([P(ur, 0), P(ur + 1, 0)], 2)
    t.c[mm] = "or"
    # le fer par-dessus tout (il est devant la corolle)
    fer = {k: v for k, v in allonger(avec_sepales(LANCE, bascule_de(f)), al).items() if k[0] >= 27 + round(al) and abs(k[1]) <= 2}
    m |= peindre(t, G, orienter(fer, E.get("angle", 0.0), E.get("dessous", 0.0)))
    return m | mm
