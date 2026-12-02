"""Le grand manteau noir (années 1980), beaucoup trop grand pour l'enfant.

Analyse des références (manteau long noir, trench sur cintre) :
- col relevé qui monte derrière la tête ; revers crantés en V jusqu'à mi-poitrine ;
- double rangée de boutons ; épaules carrées (épaulettes des années 1980) ;
- manches longues qui pendent un peu à l'écart du corps, patte au poignet ;
- coupe droite, presque en boîte, ourlet sous le genou.

Appliqué à l'enfant, « naturellement mal mis » :
- les coutures d'épaule tombent loin au-delà de ses épaules : les épaulettes
  débordent en marches carrées, des deux côtés ;
- il est **boutonné de travers** (un bouton dans la mauvaise boutonnière) : le
  côté arrière remonte d'un cran, l'épaule avant glisse, l'ourlet descend en
  diagonale, plus bas derrière (sous le genou) que devant ;
- les manches vides pendent plus bas que ses mains, qu'on ne voit jamais ;
  au bout, l'ouverture montre la doublure bordeaux passé ;
- en course, ses bras partent en arrière et les manches traînent derrière lui.

Noir « chaud » (brun-noir) pour rester du côté de la surface et se détacher du
feutre, qui est un noir froid. Lettres comme dans habits.py, plus :
  K   creux le plus sombre (plis profonds, intérieur des manches)
  R   reflet sur l'arête des épaulettes et des plis
"""
from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import habits as Hb  # noqa: E402
import peuple as P  # noqa: E402

XY = (8, 24)    # coin haut-gauche du dessin : col derrière la nuque

NOIR = dict(vK="#0f0b0c", vD="#171213", vA="#221a1a", vB="#2f2523", vC="#43372f", vR="#5c4b40",
            vE="#3e1c20", vF="#5c2a2d", vG="#7a3a3a",            # doublure bordeaux passé
            vH="#58482f", vI="#77633f", vJ="#957d52")            # sa propre tunique, ocre chaud

# Les rangées vont de y = 26 (col) à y = 44 (bas du pan arrière).
# Colonne 0 = x 8 ; manche arrière x 8-11, corps x 13-26, manche avant x 27-31.

BOUTONNE = """.....A..................
....DAB.................
....DABC..............R.
....DABC.............BCK
...DAABRCCKHIKCRBBBBCCK.
..RRRRRBBBCCKIJKCBBBBCC.
.RBBBBBBBBBBCKIKCRRRRRRR
DABBKDABBBBBBCKKCBBBBBBC
DABBKDABBBBBBBBKBBBKDABC
DABBKDABBBBBKRBKBBBKDABC
DABBKDABBKRBBBBBBBBKDABC
DABBKDABBBBBBBBBBBBKDABC
DABBKDABBKRBBBBBBBBKDABC
DRRRKDABBBBBBBBBBBBKDABC
DABBKDABBBBBKRBBBBBKDRRR
DRRRKDAABKRBBBBBBBBKDABC
DABBKDABBBBBBBBBBBBKDRRR
KEFFKDABBBBBBBBBBKKKDABBC
.KKK.DAABBBBBBBK...KDABBC
.....DAABBBBBK.....KEFFFK
.....DAABBK.........KKKK.
.....DAK.................
"""

# Ouvert, col relevé : les deux pans pendent, la chemise se voit au milieu ;
# l'ourlet reste en biais (le manteau tombe plus d'un côté que de l'autre).
OUVERT = """.....A..................
....DAB.................
....DABC..............R.
....DABC.............BCK
...DAABRCCKHIKCRBBBBCCK.
..RRRRRBBBCCKIJKCBBBBCC.
.RBBBBBBBBBBCKIJKCRRRRRR
DABBKDABBBBBCKHIKCBBBBBC
DABBKDABBBBBBKHIKCBBKDBC
DABBKDABBBBBBKHIKBBBKDBC
DABBKDABBBBBBKHIKBBBKDBC
DABBKDABBBBBBKHHIKBBKDBC
DABBKDABBBBBBKHHIKBBKDBC
DRRRKDABBBBBBKHHIKBBKDBC
DABBKDABBBBBBKHHIKBBKRRR
DRRRKDAABBBBBKHHIKBBKDBC
DABBKDABBBBBBKHHIKBBKRRR
KEFFKDABBBBBBKKHIKBKKDBBC
.KKK.DAABBBBBK..KBK.KDBBC
.....DAABBBBBK......KEFFK
.....DAABBK.........KKKK.
.....DAK.................
"""

# Épaule qui glisse : le manteau tombe de l'épaule avant ; la manche avant
# commence plus bas et pend encore plus long, l'ourlet penche davantage.
GLISSE = """.....A..................
....DAB.................
....DABC................
....DABC................
...DAABRCCKHIKCRBBBC....
..RRRRRBBBCCKIJKCBBBBC..
.RBBBBBBBBBBCKIKCBBBBBC.
DABBKDABBBBBBCKKCBBBBBBR
DABBKDABBBBBBBBKBBBRRRRC
DABBKDABBBBBKRBKBBKDABBC
DABBKDABBKRBBBBBBBKDABBC
DABBKDABBBBBBBBBBBKDABBC
DABBKDABBKRBBBBBBBKDABBC
DRRRKDABBBBBBBBBBBKDABBC
DABBKDABBBBBKRBBBBKDABBC
DRRRKDAABKRBBBBBBBKDRRRC
DABBKDABBBBBBBBBBBKDABBC
KEFFKDABBBBBBBBBKKKDRRRC
.KKK.DAABBBBBBBK..KDABBC
.....DAABBBBBK....KDABBC
.....DAABBK.......KEFFFK
.....DAK...........KKKK.
"""


# Ouvert et penché (retenu le 2 décembre, d'après la première référence) :
# le manteau glisse de l'épaule avant. L'épaule arrière reste haute (y 27),
# l'avant tombe (y 31) ; l'ourlet penche du même côté. Ouvert du col à
# l'ourlet : on voit son petit corps (tunique chaude) et, autour, le vide
# sombre de l'intérieur du manteau ; ses jambes y apparaissent en bas.
# Colonnes : manche arrière x 8-11, pan arrière x 13-16, tunique x 18-22,
# pan avant x 24-25, manche avant x 27-32.
PENCHE = """
....DA...................
....DAB..................
...DAABC.................
.RRRDAABC................
RBBBBDAABC...........R...
DABBBDAABKHIIJKCRR..BCK..
DABBKDAABKHIIJKBBBRRBCK..
DABBKDARBKHIIJKBBBBBRRRR.
DABBKDARBEHIIIJKBBBBBBBBR
DABBKDARBEHIIIJEBBKDAABBC
DABBKDABBEHIIIJEBBKDABBBC
DABBKDABBEHIIIJEBRKDABBBC
DRRRKDABBEHIIIJEBRKDABBBC
DABBKDABBEHHIIJEBRKDABBBC
DRRRKDAABEHHIIJEBBKDRRRRC
DABBKDABBEKKKKKEBBKDABBBC
KEFFKDABBEKKKKKEBBKDRRRRC
.KKK.DABBEKKKKKEBBKDABBBC
.....DAABEKKKKKEBBKKEFFFK
.......KKKEKKKKEBBK.KKKK.
...........KKKKEBBK......
................DBK......
"""


def _cisaille(txt, k, pivot=12):
    """Penche davantage (k > 0) ou moins (k < 0) : chaque colonne descend de
    round((i - pivot) * k) rangées. La tunique, près du pivot, ne bouge pas."""
    rows = txt.strip("\n").split("\n")
    w = max(len(r) for r in rows)
    grille = [list(r.ljust(w, ".")) for r in rows]
    h = len(grille) + 4
    out = [["."] * w for _ in range(h)]
    for i in range(w):
        d = round((i - pivot) * k)
        for j in range(len(grille)):
            if grille[j][i] != "." and 0 <= j + d + 2 < h:
                out[j + d + 2][i] = grille[j][i]
    return "\n".join("".join(r) for r in out), -2


def ceinture(t):
    """La ceinture défaite : passée dans un seul passant, elle pend au côté."""
    Hb._dessin(t, """
CRRC
.BC.
.BC.
.B..
.BC.
.B..
..C.
""", 12, 37)


def manteau(forme=PENCHE, avec_ceinture=False, couleurs=NOIR, bas="bandes", penche=0.0):
    def dessiner(t):
        dy = 0
        txt = forme
        if penche:
            txt, dy = _cisaille(forme, penche)
        Hb._dessin(t, txt, XY[0], XY[1] + dy)
        # les jambes passent devant l'intérieur sombre du manteau, derrière les pans
        interieur = ("vK", "vE", "vF", ".")
        for k, x in enumerate(Hb.JAMBES):
            j = P.Toile(t.w, t.h)
            Hb.jambe(j, x, 40, bas, arriere=(k == 0))
            ys, xs = (j.g != ".").nonzero()
            for y, xx in zip(ys, xs):
                if t.g[y, xx] in interieur:
                    t.g[y, xx] = j.g[y, xx]
        if avec_ceinture:
            ceinture(t)
        pal = dict(couleurs)
        pal.update(zip(("b1", "b2", "b3"), Hb.BAS[bas][1]))
        return pal
    return dessiner


def heros(forme=PENCHE, avec_ceinture=False, couleurs=NOIR, bas="bandes", detail_nom="aucun", penche=0.0):
    tenue = manteau(forme, avec_ceinture, couleurs, bas, penche)

    def avec_detail(t):
        pal = tenue(t)
        if detail_nom != "aucun":
            Hb.detail(t, detail_nom)
            pal.update(Hb.DETAILS[detail_nom][1])
        return pal
    return P.enfant_surface(tenue=avec_detail)


# ------------------------------------------------------------------ course (esquisse)
# Une image de course, pour juger l'idée : le corps penche en avant, les bras
# partent en arrière et les deux manches vides flottent à l'horizontale
# derrière lui ; le pan du manteau s'ouvre vers l'arrière. Tête et chapeau du
# repos, avancés de 5 px. Coordonnées absolues (toile de 60 px).
COURSE = """
..................DAABRCCKHIKCRBBCK.....
................RRRRRBBBCKIJKKCBBBBC....
...............RBBBBBBBBBKIJKCBBBBBBC...
.KKKK..KKKDDDAAABBBBBBBBBKHIKBBBBBBBC...
KEFFKDDAAAABBBBRRRBBBBBBBKHIKBBBBBBBC...
KFFFKAABBBRRRBBBBBBBBBBBBKHIKRBBBBBBC...
.KKKKDDDAAAABBBBBBKKKBBBBKHIKBBBBBBC....
....KKKK..KKKDDAAABBBBBBBKHIKBKRBBBC....
...KKKK...KKDDAABBBBBBBBBKKKKBBBBBBC....
..KEFFKDDAAABBBRRBBBBBBBBKKKKBBKRBBC....
..KFFFKAABBRRBBBBBBBBBBBBBBBBBBBBBC.....
...KKKKDDDAAAAKKK..DAABBBBBBBBBBBC......
..............DDDAABBBBBBBBBBBBC........
..........DDDDAAAB.....BBBBBBBK.........
........DDAAK...........................
"""
JAMBES_COURSE = """
....................lmn......lmn........
..................llmn........lmn.......
................llmmn..........lmn......
..............llmn..............lmn.....
..............ll.................lmnn...
..................................llmmn.
"""


def course(dx=5):
    """Esquisse de course : renvoie (grille, palette)."""
    g, pal = P.enfant_surface(tenue=lambda t: {}, ombrelle=True)
    t = P.Toile(60, 60)
    ombrelle = ("u", "U", "z", "Q", "x", "X", "n")
    # 1. l'ombrelle, dans le dos
    for y in range(g.shape[0]):
        for x in range(g.shape[1]):
            if g[y, x] in ombrelle:
                t.put(x + dx, y, g[y, x])
    # 2. jambes en foulée, puis le manteau
    Hb._dessin(t, JAMBES_COURSE, 0, 40, lettres={"l": "b1", "m": "b2", "n": "b3"})
    Hb._dessin(t, COURSE, 0, 28)
    # 3. tête et chapeau du repos
    for y in range(29):
        for x in range(g.shape[1]):
            if g[y, x] not in (".", "o") + ombrelle:
                t.put(x + dx, y, g[y, x])
    t.contour()
    pal = dict(pal)
    pal.update(NOIR)
    pal.update(zip(("b1", "b2", "b3"), Hb.BAS["bandes"][1]))
    return t.g, pal


VARIANTES = [
    ("Ouvert, penché (proposé)", dict()),
    ("Penché léger", dict(penche=-0.12)),
    ("Penché fort", dict(penche=0.12)),
    ("Avec le lange du berceau", dict(detail_nom="lange")),
    ("Ceinture défaite qui pend", dict(avec_ceinture=True)),
    ("Bottes trop grandes", dict(bas="bottes")),
    ("Avant : boutonné de travers", dict(forme=BOUTONNE)),
]


# ======================================================================= troisième version
# Retour de Raph (2 décembre) : le manteau était un bloc trop large, posé
# sans naturel, plein de petits traits. On repart de zéro :
# - noir comme le chapeau (mêmes quatre noirs, même lumière en haut à gauche),
#   volumes par grandes masses, aucun trait décoratif ;
# - étroit : en vue de trois quarts, la manche du bras proche pend DEVANT le
#   corps, la manche lointaine dépasse à peine derrière ; il flotte dedans
#   par la longueur et le vide, pas par la largeur ;
# - tenu par l'épaule arrière (haute, col relevé), il glisse de l'épaule avant ;
# - ouverture en diagonale : vers l'intérieur jusqu'à la taille, puis vers
#   l'extérieur jusqu'à l'ourlet (légère, mais lisible) ;
# - manches qui traînent jusqu'au sol, le bout recourbé vers l'avant ;
# - ourlet souple : pan arrière qui s'évase, coins avant qui pendent.
CHAPEAU_NOIRS = {"m1": "#0e0c10", "m2": "#1b181e", "m3": "#2d2932", "m4": "#3f3a45"}


def _interp(cles, y):
    """Interpolation linéaire entre des clés {y: valeur ou (a, b)}."""
    ys = sorted(cles)
    if y <= ys[0]:
        return cles[ys[0]]
    if y >= ys[-1]:
        return cles[ys[-1]]
    for a, b in zip(ys, ys[1:]):
        if a <= y <= b:
            f = (y - a) / (b - a)
            va, vb = cles[a], cles[b]
            if isinstance(va, tuple):
                return tuple(round(p + (q - p) * f) for p, q in zip(va, vb))
            return round(va + (vb - va) * f)


# Le manteau, rangée par rangée (x absolus dans la toile de 44 px).
GAUCHE = {29: 13, 32: 12, 36: 11, 39: 12, 41: 11, 44: 10}          # bord arrière : s'évase vers le bas
DROITE = {31: 26, 33: 27, 40: 27, 43: 26}                  # bord avant (pan avant, côté lointain)
EPAULE = {12: 31, 13: 29, 14: 28, 18: 28, 24: 29, 25: 30, 27: 31}   # haut du manteau (x → y)
OURLET = {10: 44, 11: 45, 13: 44, 16: 44, 19: 42, 20: 43, 21: 43,  # coin avant gauche qui pend à l'ouverture
          24: 43, 25: 42, 27: 42}
OUVERTURE = {29: (20, 23), 31: (21, 23), 33: (21, 22), 35: (21, 22), 37: (21, 23), 39: (20, 23),
             41: (20, 24), 43: (19, 24)}
MANCHE = {30: (14, 18), 35: (14, 18), 38: (15, 19), 41: (15, 19), 43: (15, 20), 44: (16, 20)}
MANCHE_LOIN = {32: (27, 28), 38: (27, 29), 42: (27, 29), 44: (28, 30)}
COL = {24: (14, 14), 25: (13, 14), 26: (13, 15), 28: (12, 16)}
COL_AVANT = {26: (27, 27), 27: (26, 27), 28: (25, 27)}


def _ourlet(x):
    return _interp(OURLET, x)


def _epaule(x):
    return _interp(EPAULE, x)


def manteau3(t, ouverture=OUVERTURE, manche=MANCHE, tunique=True, penche=0, loin=True):
    """Dessine le manteau dans la toile t (avant la tête). penche : décalage
    vertical de l'épaule avant (0 = proposé, +1 = glisse davantage)."""
    def put(x, y, ch):
        t.put(x, y, ch)

    def ep(x):
        return _epaule(x) + (penche if x >= 22 else 0)

    # 1. manche lointaine (derrière), dans l'ombre
    for y in (range(32, 46) if loin else ()):
        a, b = _interp(MANCHE_LOIN, y)
        if y > 44:
            break
        for x in range(a, b + 1):
            put(x, y + penche, "m1" if x < b or y < 36 else "m2")
        if y == 44:
            put(b, y + penche, "m1")
    # 2. corps du manteau
    for y in range(26, 46):
        g, d = _interp(GAUCHE, y), _interp(DROITE, y)
        oa, ob = _interp(ouverture, y)
        for x in range(g, d + 1):
            if y < ep(x) or y > _ourlet(x):
                continue
            if oa <= x <= ob:
                # l'ouverture : son petit corps, puis le vide noir du manteau
                if tunique and y <= 40 and 19 <= x <= 24:
                    ch = "vH" if x == oa else "vI"
                else:
                    ch = "m0"                    # le vide, où passent les jambes
                put(x, y, ch)
                continue
            ch = "m2"
            if x == g and y < 42:
                ch = "m3"                        # arrière éclairé (lumière en haut à gauche)
            if y <= ep(x) + 1:
                ch = "m3"                        # dessus des épaules
            if x == oa - 1 and y <= 33:
                ch = "m3"                        # revers gauche, qui prend la lumière
            if x == oa - 1 and y > 33:
                ch = "m1"                        # le pan tourne vers l'intérieur
            if x == ob + 1 and y <= 32:
                ch = "m3"                        # revers droit
            if x >= d and y > 32:
                ch = "m1"                        # côté avant, à l'ombre
            put(x, y, ch)
    # 3. col relevé (derrière la mâchoire, et à côté du menton)
    for y in range(24, 29):
        a, b = _interp(COL, y)
        for x in range(a, b + 1):
            put(x, y, "m4" if x == a and y < 28 else "m3")
    for y in range(26, 29):
        a, b = _interp(COL_AVANT, y)
        for x in range(a, b + 1):
            put(x, y + penche, "m2" if x == b else "m3")
    # 4. manche du bras proche : pend devant le corps jusqu'au sol. Elle est
    #    devant, elle prend la lumière : un ton au-dessus du corps.
    for y in (range(30, 45) if manche else ()):
        a, b = _interp(manche, y)
        for x in range(a, b + 1):
            ch = "m3"
            if x == a and y <= 39:
                ch = "m4"                        # le bord éclairé, jusqu'au coude
            if y <= 31 and x <= a + 2:
                ch = "m4"                        # le haut de la manche, sous l'épaule
            if x >= b - 1:
                ch = "m2"
            if x == b:
                ch = "m1"
            if y == 43 and a + 1 <= x <= b - 1:
                ch = "m2"                        # le bord du poignet, qui s'évase
            if y == 44:
                ch = "m1" if a < x < b else "m2"  # l'ouverture, vide : pas de main
            put(x, y, ch)
        # l'ombre que la manche jette sur le pan, juste à sa droite
        if 32 <= y <= 42 and t.g[y, b + 1] == "m2":
            put(b + 1, y, "m1")


def jambes3(t, bas="bandes"):
    """Les jambes : visibles seulement dans le vide du manteau et sous l'ourlet."""
    j = P.Toile(t.w, t.h)
    for k, x in enumerate(Hb.JAMBES):
        Hb.jambe(j, x, 41, bas, arriere=(k == 0))
    ys, xs = (j.g != ".").nonzero()
    for y, x in zip(ys, xs):
        if t.g[y, x] in (".", "m0"):
            t.g[y, x] = j.g[y, x]


def heros3(bas="bandes", detail_nom="aucun", **kw):
    def tenue(t):
        manteau3(t, **kw)
        jambes3(t, bas)
        pal = dict(CHAPEAU_NOIRS, m0=CHAPEAU_NOIRS["m1"])
        pal.update(vH="#4a3b2a", vI="#64513a")
        pal.update(zip(("b1", "b2", "b3"), Hb.BAS[bas][1]))
        if detail_nom != "aucun":
            Hb.detail(t, detail_nom)
            pal.update(Hb.DETAILS[detail_nom][1])
        return pal
    return P.enfant_surface(tenue=tenue)


def _tube(t, points, epais, couleurs, fin=True):
    """Une manche vide qui flotte : un tube le long d'une ligne brisée.
    couleurs : (dessus éclairé, milieu, dessous) ; au bout, l'ouverture vide."""
    haut, milieu, dessous = couleurs
    pts = []
    for (x0, y0), (x1, y1) in zip(points, points[1:]):
        n = max(abs(x1 - x0), abs(y1 - y0))
        for k in range(n):
            pts.append((round(x0 + (x1 - x0) * k / n), round(y0 + (y1 - y0) * k / n)))
    pts.append(points[-1])
    for x, y in pts:
        for j in range(epais):
            t.put(x, y + j, haut if j == 0 else (dessous if j == epais - 1 else milieu))
    if fin:
        x, y = points[-1]
        for j in range(1, epais - 1):
            t.put(x, y + j, "m1")               # le bout ouvert, vide
        t.put(x - 1, y, haut)
        t.put(x - 1, y + epais - 1, dessous)


def course3(dx=4):
    """Esquisse de course, troisième version : renvoie (grille, palette)."""
    g, pal = P.enfant_surface(tenue=lambda t: {}, ombrelle=True)
    t = P.Toile(60, 60)
    ombrelle = ("u", "U", "z", "Q", "x", "X", "n")
    for y in range(g.shape[0]):
        for x in range(g.shape[1]):
            if g[y, x] in ombrelle:
                t.put(x + dx, y, g[y, x])
    # manche lointaine, derrière le corps : plus sombre, plus basse
    _tube(t, [(21, 35), (15, 36), (10, 35), (6, 36)], 3, ("m2", "m2", "m1"))
    # jambes en foulée
    for k in range(6):
        for i, ch in enumerate(("b1", "b2", "b3")):
            t.put(26 + k + i, 41 + k, ch)         # jambe avant, tendue
    for k in range(4):
        for i, ch in enumerate(("b1", "b2", "b1")):
            t.put(21 - k + i, 41 + k // 2 + (k > 1), ch)   # jambe arrière, repliée
    # le manteau, penché en avant, le pan arrière qui s'envole
    gauche = {29: 18, 33: 15, 37: 12, 41: 8}
    droite = {29: 31, 35: 31, 41: 30}
    ourlet = {8: 41, 12: 42, 18: 42, 22: 41, 25: 42, 30: 41}
    ouverture = {29: (24, 27), 33: (25, 27), 35: (25, 26), 38: (24, 27), 41: (23, 28)}
    for y in range(29, 43):
        a, b = _interp(gauche, y), _interp(droite, y)
        oa, ob = _interp(ouverture, y)
        for x in range(a, b + 1):
            if y > _interp(ourlet, x):
                continue
            if oa <= x <= ob:
                ch = ("vH" if x == oa else "vI") if y <= 39 else "m1"
            else:
                ch = "m2"
                if x == a or y == 29:
                    ch = "m3"
                if x == oa - 1:
                    ch = "m3" if y <= 33 else "m1"
                if x == ob + 1 and y <= 32:
                    ch = "m3"
                if x == b and y > 31:
                    ch = "m1"
            t.put(x, y, ch)
    # col relevé
    for x, y in ((21, 26), (21, 27), (22, 27), (20, 28), (21, 28), (22, 28), (31, 27), (30, 28), (31, 28)):
        t.put(x, y, "m3")
    # manche du bras proche : part de l'épaule et flotte loin derrière, ondulée
    _tube(t, [(23, 30), (17, 31), (11, 30), (6, 31), (2, 30)], 4, ("m4", "m3", "m2"))
    # tête et chapeau du repos
    for y in range(29):
        for x in range(g.shape[1]):
            if g[y, x] not in (".", "o") + ombrelle:
                t.put(x + dx, y, g[y, x])
    t.contour()
    pal = dict(pal)
    pal.update(CHAPEAU_NOIRS, m0=CHAPEAU_NOIRS["m1"], vH="#4a3b2a", vI="#64513a")
    pal.update(zip(("b1", "b2", "b3"), Hb.BAS["bandes"][1]))
    return t.g, pal


VARIANTES3 = [
    ("Proposé", dict()),
    ("Glisse davantage de l'épaule", dict(penche=1)),
    ("Ouverture droite (pour comparer)", dict(ouverture={29: (20, 23), 43: (20, 23)})),
    ("Vide noir, sans tunique", dict(tunique=False)),
    ("Avec le lange du berceau", dict(detail_nom="lange")),
    ("Bottes trop grandes", dict(bas="bottes")),
]
