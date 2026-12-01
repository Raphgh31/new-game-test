"""Le peuple d'en bas et l'enfant de la surface, dessinés à l'échelle du jeu.

Anatomie commune (pas humaine, simple à lire en pixels) :
- grosse tête ronde, grands yeux sombres qui renvoient la lumière ;
- longues oreilles tendues vers l'arrière (l'ouïe compense l'obscurité) ;
- ni nez ni bouche visibles ;
- sur les joues et les oreilles, de petites taches lumineuses : sous terre,
  elles servent à se voir dans le noir.

L'enfant de la surface a le même corps, mais le soleil l'a marqué : peau hâlée,
cheveux décolorés, et ses taches lumineuses se sont éteintes en taches de
rousseur. Règle de couleur : la surface est chaude, le monde d'en bas est froid.
"""
from __future__ import annotations

import os
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(__file__))
import combat as CB  # noqa: E402

W, H = 44, 60

PAL = {
    "o": "#1b1517",
    # peau hâlée (surface)
    "1": "#a5715a", "2": "#cf9877", "3": "#eabf9c", "f": "#97583f",
    # cheveux décolorés par le soleil
    "4": "#a08454", "5": "#d2b680", "6": "#f1e2b4",
    # yeux : sombres, avec le reflet
    "e": "#100c10", "w": "#f6eed8", "p": "#b9745f",
    # peau pâle (en bas) et taches lumineuses
    "a": "#7c8592", "A": "#a1abb7", "Z": "#c8d0d9", "P": "#8d95a3", "i": "#7fd3d0", "I": "#c8f4ef",
    # tissus d'en bas
    "s": "#23272f", "S": "#323843", "t": "#465060",
    "m": "#2a2f39", "M": "#3a4250", "L": "#525d6d",           # pèlerine
    "g": "#1c1f26", "G": "#272b34", "H": "#363c47",           # robe
    # jambes bandées
    "j": "#37323a", "J": "#4c4547", "K": "#675e59",
    # écharpe d'herbes tressées, collier, plume
    "r": "#7d6a45", "R": "#a99567", "N": "#a89c84", "n": "#e6dcc4", "F": "#e8d9a8",
    # chapeau noir trop grand
    "c1": "#0e0c10", "c2": "#1b181e", "c3": "#2d2932", "c4": "#3f3a45",
    # ombrelle du père : toile sombre, doublure claire, poignée en os
    "u": "#1d1e25", "U": "#30323c", "z": "#454957", "Q": "#9aa4a8", "x": "#9c8f78", "X": "#d6c9ad",
}

# Habits possibles du héros (ombre, base, lumière)
HABITS = {
    "manteau_brun": ("#3e2c22", "#5a4030", "#7a5940"),
    "manteau_ardoise": ("#2f3640", "#46505d", "#64707e"),
    "manteau_rouille": ("#4a2a22", "#6c3e30", "#8e5843"),
    "tunique_toile": ("#3a3f49", "#545c68", "#737d88"),
}
ECHARPES = {
    "herbe": ("#7d6a45", "#a99567"),
    "sauge": ("#4f5c43", "#73825f"),
    "rouille": ("#7a4232", "#a35e45"),
}


class Toile:
    def __init__(self, w=W, h=H):
        self.w, self.h = w, h
        self.g = np.full((h, w), ".", dtype="<U2")
        self.w, self.h = w, h

    def put(self, x, y, ch):
        if 0 <= x < self.w and 0 <= y < self.h and ch not in (".", " "):
            self.g[y, x] = ch

    def bloc(self, x, y, txt, cmap=None):
        cmap = cmap or {}
        for j, r in enumerate(txt.strip("\n").split("\n")):
            for i, ch in enumerate(r):
                self.put(x + i, y + j, cmap.get(ch, ch))

    def contour(self):
        op = self.g != "."
        p = np.pad(op, 1)
        near = p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:]
        self.g[(~op) & near] = "o"


def ellipse(cx, cy, rx, ry):
    return [(x, y) for y in range(int(cy - ry) - 1, int(cy + ry) + 2)
            for x in range(int(cx - rx) - 1, int(cx + rx) + 2)
            if ((x + 0.5 - cx) / rx) ** 2 + ((y + 0.5 - cy) / ry) ** 2 <= 1]


def _ombre(dx, dy):
    return dx * -0.55 + dy * -0.85     # lumière en haut à gauche


# ------------------------------------------------------------------ tête
def tete(t, cx, cy, rx, ry, peau, yeux="amande", taches="f", lueur_yeux=True):
    s1, s2, s3 = peau
    for x, y in ellipse(cx, cy, rx, ry):
        d = _ombre((x + 0.5 - cx) / rx, (y + 0.5 - cy) / ry)
        t.put(x, y, s3 if d > 0.3 else (s2 if d > -0.5 else s1))
    ex, ey = int(cx + rx * 0.18), int(cy + ry * 0.05)
    reflet = "w" if lueur_yeux else "e"
    if yeux == "amande":
        pts = ((0, 0, "e"), (1, 0, "e"), (-1, 1, reflet), (0, 1, "e"), (1, 1, "e"), (-1, 2, "e"), (0, 2, "e"),
               (1, 2, "e"), (0, 3, "e"), (4, 0, "e"), (4, 1, reflet), (5, 1, "e"), (4, 2, "e"), (5, 2, "e"))
    elif yeux == "las":       # paupière lourde, regard las
        pts = ((-1, 1, s1), (0, 1, s1), (1, 1, s1), (-1, 2, reflet), (0, 2, "e"), (1, 2, "e"), (0, 3, "e"),
               (4, 1, s1), (5, 1, s1), (4, 2, reflet), (5, 2, "e"))
    else:                     # ronds, plus enfantins
        pts = ((0, 0, "e"), (1, 0, "e"), (-1, 1, reflet), (0, 1, "e"), (1, 1, "e"), (-1, 2, "e"), (0, 2, "e"),
               (1, 2, "e"), (-1, 3, "e"), (0, 3, "e"), (1, 3, "e"), (4, 0, "e"), (4, 1, reflet), (5, 1, "e"),
               (4, 2, "e"), (5, 2, "e"), (4, 3, "e"))
    for dx, dy, ch in pts:
        t.put(ex + dx, ey + dy, ch)
    if taches:
        for dx, dy in ((-1, 4), (1, 5), (4, 4), (-3, 3)):
            t.put(ex + dx, ey + dy, taches)


def cheveux_derriere(t, cx, cy, rx, ry, pal="456", forme="courts"):
    """Volume des cheveux derrière la tête (dessiné avant la tête)."""
    h1, h2, h3 = pal
    if forme == "criniere":
        for x, y in ellipse(cx - 1.2, cy - 0.8, rx + 2.2, ry + 1.6):
            dx, dy = (x + 0.5 - cx) / rx, (y + 0.5 - cy) / ry
            if dy < 0.55 or dx < -0.2:
                d = _ombre(dx, dy)
                t.put(x, y, h2 if d > 0.2 else h1)
        # mèches folles sur le pourtour
        for x, y in ((int(cx - rx - 2), int(cy)), (int(cx - rx - 1), int(cy + 3)), (int(cx - 3), int(cy - ry - 2)),
                     (int(cx + 2), int(cy - ry - 2)), (int(cx + rx), int(cy - ry + 1))):
            t.put(x, y, h1)
    if forme == "longs":
        # les cheveux tombent dans la nuque, jusqu'aux épaules
        for x in range(int(cx - rx) - 1, int(cx - rx * 0.35)):
            fin = int(cy + ry * 0.55) + (2 if x % 2 else 4) + (1 if x % 3 == 0 else 0)
            for y in range(int(cy - 2), fin):
                t.put(x, y, h1 if (x + y) % 4 else h2)


def cheveux(t, cx, cy, rx, ry, pal="456", forme="courts", epi=True):
    h1, h2, h3 = pal
    for x, y in ellipse(cx, cy, rx, ry):
        dx, dy = (x + 0.5 - cx) / rx, (y + 0.5 - cy) / ry
        ligne = cy - ry * 0.25 + max(0, -dx) * ry * 0.55
        if dx > 0.25:
            ligne = cy - ry * 0.38
        if forme == "courts" and dx > 0.05 and int(x - cx) in (2, 5):
            ligne += 1.5
        if forme == "meche" and int(x - cx) in (3, 4, 5):
            ligne += 3          # une mèche tombe devant l'œil lointain
        if forme == "ras":
            ligne = cy - ry * 0.6 + max(0, -dx) * ry * 0.25
        if forme in ("longs", "criniere"):
            ligne = cy - ry * 0.1 + max(0, -dx) * ry * 1.1
            if dx > 0.2:
                ligne = cy - ry * 0.2 + (1.5 if int(x - cx) % 3 == 0 else 0)
        if forme == "duvet":     # un duvet court couvre tout le crâne, jusqu'aux tempes
            ligne = cy + ry * 0.05 + max(0, -dx) * ry * 0.9
            if dx > 0.15:
                ligne = cy - ry * 0.15
        if forme == "frange":    # frange épaisse jusqu'aux sourcils
            ligne = cy + ry * 0.02 + max(0, -dx) * ry * 0.7
            if dx > 0.1:
                ligne = cy - ry * 0.05 + (1 if x % 2 else 0)
        if dx < -0.35 and forme not in ("ras", "duvet"):
            ligne += (1.3 if x % 3 == 0 else (0.4 if x % 3 == 1 else -0.4))   # mèches dans la nuque
        if y + 0.5 < ligne:
            d = _ombre(dx, dy)
            ch = h3 if d > 0.5 else (h2 if d > -0.25 else h1)
            if forme == "duvet" and ch == h3:
                ch = h2         # le duvet est mat
            t.put(x, y, ch)
    if epi and forme not in ("duvet",):
        top = int(cy - ry)
        t.put(int(cx) + 1, top, h3)
        t.put(int(cx) + 2, top - 1, h2)


# ------------------------------------------------------------------ chapeau
CHAPEAUX = {
    # nom : (demi-largeur du bord, hauteur de la calotte, demi-largeur de la calotte, angle, descente)
    "feutre": dict(bord=13, haut=9, calotte=7.5, angle=12, descente=0, creux=True),
    "feutre_bas": dict(bord=13, haut=9, calotte=7.5, angle=17, descente=2, creux=True),
    "melon": dict(bord=10, haut=8, calotte=7.5, angle=10, descente=0, dome=True),
    "haut_forme": dict(bord=10, haut=13, calotte=6.5, angle=9, descente=0, cabosse=True),
}


def chapeau(t, cx, cy, rx, ry, forme="feutre", peau="123"):
    """Un chapeau noir trop grand, penché vers l'avant, qui cache le crâne.
    Dessiné par projection inverse : on peut l'incliner sans pixels baveux.
    Le bord jette une ombre sur le haut du visage ; seuls les yeux y brillent."""
    import math
    c = CHAPEAUX[forme]
    a = math.radians(c["angle"])
    px, py = cx + 0.5, cy - ry * 0.3 + c["descente"]       # pivot : sur le crâne
    ca, sa = math.cos(a), math.sin(a)
    bord_bas = {}
    for y in range(int(py - 20), int(py + 8)):
        for x in range(int(px - 18), int(px + 18)):
            dx, dy = x + 0.5 - px, y + 0.5 - py
            u = dx * ca + dy * sa          # le long du bord
            v = -dx * sa + dy * ca         # vers le bas
            ch = None
            # bord : fin, les pointes retombent un peu
            courbe = (abs(u) / c["bord"]) ** 3 * 1.6
            if c.get("dome"):
                courbe = -(abs(u) / c["bord"]) ** 4 * 1.4      # bord relevé du melon
            if abs(u) <= c["bord"] and -1.0 + courbe <= v <= 0.9 + courbe:
                ch = "c3" if v < -0.2 + courbe else "c1"
                bord_bas[x] = max(bord_bas.get(x, -99), y)
            # calotte
            haut = c["haut"]
            if c.get("cabosse"):
                haut += u * 0.25                              # haut-de-forme cabossé, penché
            if c.get("dome"):
                dedans = (u / c["calotte"]) ** 2 + ((v + 1.2) / haut) ** 2 <= 1 and v <= -0.5
            else:
                large = c["calotte"] - max(0.0, (-v - haut * 0.55)) * 0.25
                dedans = abs(u) <= large and -haut <= v <= -0.5
                if c.get("creux") and abs(u) < 2.2 and v < -haut + 1.2:
                    dedans = False                            # le creux du feutre
            if dedans:
                lum = (-u / c["calotte"]) * 0.6 + (-v / haut) * 0.5
                ch = "c4" if lum > 0.75 else ("c3" if lum > 0.25 else "c2")
                if -2.6 <= v <= -1.4:
                    ch = "c1"                                 # ruban
            if ch:
                t.put(x, y, ch)
    # ombre du bord sur le visage : deux rangées assombries, les yeux restent visibles
    s1, s2, s3 = peau
    for x, yb in bord_bas.items():
        for y in (yb + 1, yb + 2):
            if 0 <= y < t.h and t.g[y, x] in (s2, s3, "4", "5", "6", "f"):
                t.g[y, x] = s1 if y == yb + 1 else (s1 if t.g[y, x] == s2 else s2)


OREILLES = {
    # tendue vers l'arrière, pointe légèrement tombante
    "arriere": """
......oo11
...oo11122
.o111222pp
o11ppppp2.
.111ppp...
...11.....
""",
    # longue et tombante, plus douce
    "tombante": """
.....oo11
...oo1122
..o1122pp
.o112ppp.
o112pp...
o12pp....
o12p.....
.1p......
""",
    # large, en feuille
    "feuille": """
.....oo111
...oo11122p
.oo1112222p
o11122pppp.
o1122ppp...
.1112pp....
..111......
""",
}


def oreille(t, x, y, peau, forme="arriere", lueur=None):
    s1, s2, s3 = peau
    interieur = "p" if peau == "123" else "P"
    for j, r in enumerate(OREILLES[forme].strip("\n").split("\n")):
        for i, ch in enumerate(r):
            ch = {"1": s1, "2": s2, "3": s3, "p": interieur}.get(ch, ch)
            if ch == interieur and lueur and (i + j) % 3 == 0:
                ch = lueur
            t.put(x + i, y + j, ch)


# ------------------------------------------------------------------ habits
MANTEAU = """
...1222223333..
..112222222233.
..11222222223 3
.112222222222 3
.11222222222233
.1112222222233 3
1111222222222333
11112222222223 3
111122111222233.
1111222222222333
1111122222222233
11111222222222233
.111.1122.2222.33
"""
TUNIQUE = """
...122222233..
..1122222223..
..1122222223..
.112222222223.
.1112222222233
1111222222223.
1111222222223.
11112222222233
11112222222233
111112222222233
.11.11222.222.3
"""
ROBE_ADULTE = """
....mMMMMMMLL....
...mmMMMMMMMLL...
..mmmMMMMMMMMLL..
..mmmMMMMMMMMLL..
.mmmmMMMMMMMMMLL.
.mmmmMMMMMMMMMLLL
.mmmmmMMMMMMMMMLL
..gggmmmmmmmmmLL.
..gggGGGGGGAZGH..
..gggGGGGGGGGGH..
..ggggGGGGGGGGH..
..ggggGGGGGGGGHH.
.gggggGGGGGGGGHH.
.gggggGGGGGGGGHH.
.gggggGGGGGGGGGH.
.gggggGGGGGGGGGHH
.ggggggGGGGGGGGHH
.ggggggGGGGGGGGHH
.ggggggGGGGGGGGHH
.ggggggGGGGGGGGHH
.ggggggGGGGGGGGHH
gggggggGGGGGGGGHH
gggggggGGGGGGGGHH
gggggggGGGGGGGGHH
gggggggGGGGGGGGGHH
gggggggGGGGGGGGGHH
gggggggGGGGGGGGGHH
ggggggggGGGGGGGGHH
ggggggggGGGGGGGGHHH
ggggggggGGGGGGGGHHH
.ggg.gggGG.GGGG.HH.
"""


def habit(t, x, y, forme, couleurs):
    c1, c2, c3 = couleurs
    t.bloc(x, y, forme, {"1": c1, "2": c2, "3": c3, " ": c1})
    return forme.strip("\n").count("\n") + 1


def jambes(t, x, y, n, ecart=6):
    for j in range(n):
        for i, ch in enumerate("jJK" + "." * (ecart - 3) + "jJK"):
            if ch != ".":
                t.put(x + i, y + j, "j" if (j == n - 1 and ch == "K") else ch)


def poser(t, piece, dx=0, dy=0):
    for y, segs in piece.items():
        for x, ch in segs:
            t.put(x + dx, y + dy, ch)


# ------------------------------------------------------------------ personnages
def enfant_surface(habit_nom="manteau_brun", echarpe="herbe", oreille_forme="arriere", yeux="amande",
                   coiffure="courts", plume=False, collier=False, ombrelle=True, tunique=False,
                   chapeau_forme="feutre", tenue=None):
    """Le héros, au repos, tourné vers la droite. Par défaut : chapeau de feutre
    noir trop grand, penché, qui cache le crâne (retenu par Raph :
    art/personnage/peuple/reference-heros-chapeau.png). Cheveux courts d'origine."""
    t = Toile()
    cx, cy, rx, ry = 22, 21, 8.3, 7.9
    if ombrelle:
        poser(t, CB.parapluie((15, 28), 118, longueur=19))
    hx, hy = 13, 30
    c1, c2, c3 = ("h1", "h2", "h3")
    pal_tenue = None
    if tenue is not None:
        # habits dessinés ailleurs (habits.py) : la tête et le chapeau ne changent pas
        pal_tenue = tenue(t)
        echarpe = collier = None
    n = 0 if tenue is not None else habit(t, hx, hy, TUNIQUE if tunique else MANTEAU, (c1, c2, c3))
    if tenue is None:
        jambes(t, 17, hy + n, 4)
        # manche retroussée et petite main
        t.put(hx + 13, hy + 5, c3)
        t.put(hx + 13, hy + 6, c3)
        t.put(hx + 13, hy + 7, "2")
        t.put(hx + 14, hy + 7, "3")
    if echarpe:
        e1, e2 = ("e1", "e2")
        for i, ch in enumerate([e1, e2, e2, e1, e2, e2, e1, e2, e2, e1]):
            t.put(hx + 2 + i, hy - 1, ch)
            t.put(hx + 1 + i, hy, e1 if i % 3 == 0 else e2)
        for j, ch in enumerate([e1, e2, e1, e2]):
            t.put(hx + 1 + j // 2, hy + 1 + j, ch)
    if collier:
        for x, y, ch in ((hx + 6, hy + 1, "N"), (hx + 7, hy + 2, "n"), (hx + 8, hy + 1, "N")):
            t.put(x, y, ch)
    cheveux_derriere(t, cx, cy, rx, ry, "456", coiffure)
    tete(t, cx, cy, rx, ry, "123", yeux, "f")
    cheveux(t, cx, cy, rx, ry, "456", coiffure, epi=not chapeau_forme)
    oreille(t, 7, 20, "123", oreille_forme)
    if chapeau_forme:
        chapeau(t, cx, cy, rx, ry, chapeau_forme)
    if plume:
        for x, y, ch in ((10, 19, "F"), (9, 18, "F"), (8, 18, "6"), (11, 20, "4")):
            t.put(x, y, ch)
    t.contour()
    pal = dict(PAL)
    pal.update(zip(("h1", "h2", "h3"), HABITS[habit_nom]))
    if pal_tenue:
        pal.update(pal_tenue)
    if echarpe:
        pal.update(zip(("e1", "e2"), ECHARPES[echarpe]))
    return t.g, pal


def enfant_dessous(oreille_forme="arriere", coiffure=None):
    """Un enfant d'en bas : même corps, peau pâle, taches lumineuses, vêtements bleu nuit."""
    t = Toile()
    cx, cy, rx, ry = 22, 22, 7.8, 7.4
    n = habit(t, 13, 31, TUNIQUE, ("s", "S", "t"))
    jambes(t, 17, 31 + n, max(2, 46 - 31 - n))
    t.put(25, 36, "Z")
    if coiffure:
        cheveux_derriere(t, cx, cy, rx, ry, "sSt", coiffure)
    tete(t, cx, cy, rx, ry, "aAZ", "ronds", "i")
    if coiffure:
        cheveux(t, cx, cy, rx, ry, "sSt", coiffure)
    oreille(t, 8, 21, "aAZ", oreille_forme, lueur="i")
    t.put(18, 29, "I")
    t.contour()
    return t.g, dict(PAL)


def adulte_dessous(capuche=True, voile=True, oreille_forme="arriere", age="adulte", coiffure=None):
    """Un adulte d'en bas : plus grand, tête plus petite par rapport au corps,
    longue robe ; capuche fendue pour les oreilles, voile sur le bas du visage."""
    t = Toile()
    cx, cy, rx, ry = 22, 13, 6.6, 6.2
    hy = 19
    t.bloc(13, hy, ROBE_ADULTE)
    if coiffure and not capuche:
        cheveux_derriere(t, cx, cy, rx, ry, "sSt", coiffure)
    tete(t, cx, cy, rx, ry, "aAZ", "las" if age == "vieux" else "amande", "i")
    if coiffure and not capuche:
        cheveux(t, cx, cy, rx, ry, "sSt", coiffure)
    oreille(t, 9, 12, "aAZ", oreille_forme, lueur="i")
    if capuche:
        # capuche : couvre le crâne, laisse passer l'oreille par une fente
        for x, y in ellipse(cx - 0.5, cy - 0.5, rx + 1.4, ry + 1.2):
            dx = (x + 0.5 - cx) / rx
            if (y < cy - 1.5 or dx < -0.15) and not (dx > 0.55 and y > cy - 3):
                if not (9 <= x <= 16 and 12 <= y <= 15 and t.g[y, x] not in (".",)):
                    d = _ombre((x + 0.5 - cx) / rx, (y + 0.5 - cy) / ry)
                    t.put(x, y, "t" if d > 0.45 else ("S" if d > -0.3 else "s"))
        oreille(t, 9, 12, "aAZ", oreille_forme, lueur="i")
        for y in range(hy - 1, hy + 4):
            t.put(14, y, "S")
    if voile:
        for x in range(cx - 1, cx + int(rx) + 1):
            for y in (cy + 4, cy + 5, cy + 6):
                if t.g[y, x] not in ("."):
                    t.put(x, y, "S" if y < cy + 6 else "s")
    if age == "vieux":
        t.g = np.roll(t.g, 0, axis=0)
    t.contour()
    return t.g, dict(PAL)


def image(g, pal):
    rgba = np.zeros((*g.shape, 4), dtype=np.uint8)
    for ch, col in pal.items():
        rgba[g == ch] = (int(col[1:3], 16), int(col[3:5], 16), int(col[5:7], 16), 255)
    return Image.fromarray(rgba, "RGBA")


def hauteur(g):
    ys = np.nonzero((g != ".").any(axis=1))[0]
    return ys.max() - ys.min() + 1
