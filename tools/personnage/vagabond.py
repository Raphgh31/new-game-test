"""Le Vagabond silencieux, dessiné pixel par pixel à l'échelle du jeu.

Base : décalque des cinq petites images du concept (art/personnage/references/
concepts-prototypes.webp, prototype IV), ramenées à 46 px puis nettoyées à la
main. Les pièces sont écrites en texte, une lettre par pixel ; les animations
les déplacent et font onduler la cape. Le contour extérieur est ajouté à la fin.

Coordonnées : celles du décalque (colonnes 0-31, lignes 4-49), décalées dans
une image de 56×56 (OX, OY).
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field

import numpy as np
from PIL import Image

W, H = 56, 56
OX, OY = 12, 3          # décalage du dessin dans l'image
AXE_X = 16 + OX         # axe du corps (entre les jambes)
SOL_Y = 49 + OY         # ligne du contour sous les pieds = sol

PALETTE = {
    "o": "#110d10",   # contour
    "v": "#060508",   # vide de la capuche
    "k": "#3e3a2f",   # tissu, ombre profonde
    "c": "#5f5a48",   # tissu, ombre
    "C": "#847d64",   # tissu
    "w": "#a89f80",   # tissu éclairé
    "W": "#cbc2a0",   # rebord éclairé
    "h": "#8d6f69",   # corne, ombre
    "H": "#c4a091",   # corne
    "I": "#e3c9ba",   # corne, lumière
    "b": "#23242c",   # dessous sombre bleu nuit (corps, jambes)
    "B": "#363844",   # dessous, reflet
    "e": "#4d5244",   # écharpe
    "E": "#363a31",   # écharpe, ombre
    "f": "#6a705c",   # écharpe, lumière
    "y": "#c4a458",   # broderie dorée de la cape
    "m": "#b5a08e",   # bandage de la main
    "M": "#7d6b60",   # bandage, ombre
    "a": "#b8924e",   # boucle
    "g": "#8f9e5a",   # feuille
    "G": "#5d6b3c",   # feuille, ombre
    "s": "#c9cbc4",   # souffle
    "S": "#8a8d88",   # souffle qui se dissipe
    "d": "#9d9480",   # poussière claire
    "D": "#6d6758",   # poussière
}
TISSU = set("kcCwWy")

# ------------------------------------------------------------------ pièces
# Capuche : un bloc penché vers l'avant (la tête baissée). Le rebord avance
# au-dessus de l'ouverture ; dessous, le vide cache le visage.
CAPUCHE = {
    14: (13, "wWW"),
    15: (11, "cwwWWWW"),
    16: (10, "cwwwwWWWW"),
    17: (9, "kcCwwwwwWWWW"),
    18: (9, "kcCCwwwwwwWWWW"),
    19: (8, "kcCCCCwwwwwwwWWWW"),
    20: (8, "kcCCCCCCwwwwwwwWWWWW"),
    21: (8, "kcCCCCCCCCCwwwWkkkkk"),
    22: (8, "kcCCCCCCCCCCwWvvvvvc"),
    23: (7, "kcCCCCCCCCCCwWvvvvvvc"),
    24: (7, "kcCCCCCCCCCwWvvvvvvvc"),
    25: (7, "kcCCCCCCCCCwWvvvvvvvc"),
    26: (7, "kcCCCCCCCCwWvvvvvvvvc"),
    27: (7, "kccCCCCCCCwWvvvvvvvvc"),
    28: (8, "kccCCCCCCwWvvvvvvvc"),
    29: (9, "kkccCCCwWvvvvvvvc"),
    30: (11, "kkkccwvvvvvvc"),
}

# Cornes vues de profil, dans l'axe : l'une part vers l'arrière et recourbe sa
# pointe, l'autre monte de l'avant de la capuche. Contour compris.
# Pièce rapiécée sur le côté de la capuche, cousue à gros points.
PIECE = {24: (10, "kck"), 25: (10, "cwc"), 26: (10, "kck")}

# Corne arrière dessinée à la main ; la corne avant en est le reflet. Ensemble
# elles forment un U : chacune s'écarte de la capuche, remonte, et sa pointe se
# recourbe vers l'autre. Stries (h) pour que ce soient des cornes, pas des oreilles.
CORNE = """
......ooo.....
.....oIHHo....
....oIHho.....
...oIHho......
...oIhho......
...oIHho......
...oIHho......
...oIhhho.....
....oIHhho....
....oIIHhho...
.....oIhhhho..
......oIHHhho.
.......oIIHhho
........oIIHo.
.........oIo..
"""
CORNE_X, CORNE_Y = 1, 4      # position du dessin dans les coordonnées du personnage


def _lignes(txt):
    return [r for r in txt.strip("\n").split("\n")]


CORNES_ARRIERE = {}
for _j, _r in enumerate(_lignes(CORNE)):
    _d = len(_r) - len(_r.lstrip("."))
    CORNES_ARRIERE[_j + CORNE_Y] = (_d + CORNE_X, _r.strip("."))


def _miroir(cornes, axe=34, descente=1):
    """Reflet de la corne arrière ; la lumière venant d'en haut à gauche, on
    échange aussi le clair et l'ombre."""
    echange = str.maketrans("Ih", "hI")
    out = {}
    for y, (x, txt) in cornes.items():
        fin = x + len(txt) - 1
        out[y + descente] = (axe - fin, txt[::-1].translate(echange))
    return out


CORNES_AVANT = _miroir(CORNES_ARRIERE)
CORNES = {y: [v] for y, v in CORNES_ARRIERE.items()}
for _y, _v in CORNES_AVANT.items():
    CORNES.setdefault(_y, []).append(_v)

# Corps : le dessous sombre, la main bandée qui retient la cape, une boucle.
CORPS = {
    31: [(10, "EeeeefeeeeeeeE")],
    32: [(11, "EEeeeeefeeeE")],
    33: [(16, "bbbIHbk")],
    34: [(16, "bbbhHbck")],
    35: [(16, "bbbbbbck")],
    36: [(16, "bbbbbmMk")],
    37: [(16, "bbbbbmmk")],
    38: [(16, "bbbbbbck")],
    39: [(16, "bbbbbbbck")],
    40: [(15, "bbbbbbbbck")],
    41: [(14, "bbbbbbbbbck")],
    42: [(13, "bbbbbbbbbbkk")],
}

# Pan de cape au repos : il tombe dans le dos et s'effiloche en bas.
PAN = {
    31: [(10, "kccc")],
    32: [(9, "kcCCwc")],
    33: [(9, "kcCwwCc")],
    34: [(8, "kcCCwwCc")],
    35: [(8, "kcCCCwwC")],
    36: [(7, "kcCCCCwwC")],
    37: [(6, "kcCCyCCCwc")],
    38: [(5, "kcCCCCCyCwc")],
    39: [(4, "kcCyCCCCCCwc")],
    40: [(3, "kccCCCyCCCcw")],
    41: [(2, "k kccCCCcccc")],
    42: [(5, "k kcc c")],
}
# variante de l'ourlet (le vent le fait frémir)
PAN_B = dict(PAN)
PAN_B[41] = [(2, "kkccCCCCcccc")]
PAN_B[42] = [(3, "k  kc c c")]


@dataclass
class Pose:
    tete: tuple = (0, 0)          # décalage de la capuche et des cornes
    corps: tuple = (0, 0)         # décalage du corps et du pan
    jambes: tuple = ((0, 3, 0, 5), (0, 3, 0, 5))  # (genou x, y, bout x, y) arrière puis avant
    pan: str = "repos"            # repos | repos_b | ruban
    balance: int = 0              # balancement du bas du pan (- = vers l'arrière)
    ruban: dict = field(default_factory=dict)  # cape qui flotte : angle, phase, longueur
    feuille: int = 0              # frémissement de la feuille
    souffle: list = field(default_factory=list)  # pixels de souffle (x, y, lettre)
    poussiere: int = 0            # étape du nuage de poussière (atterrissage)
    main: bool = True             # main bandée visible sur la poitrine


# ------------------------------------------------------------------ dessin
class Toile:
    def __init__(self):
        self.g = np.full((H, W), ".", dtype="<U1")

    def put(self, x, y, ch):
        x, y = x + OX, y + OY
        if 0 <= x < W and 0 <= y < H and ch != " ":
            self.g[y, x] = ch

    def bloc(self, parts, dx=0, dy=0, filtre=None):
        for y, segs in parts.items():
            if isinstance(segs, tuple):
                segs = [segs]
            for x, s in segs:
                for i, ch in enumerate(s):
                    if filtre and not filtre(ch):
                        continue
                    self.put(x + i + dx, y + dy, ch)


def _segment(t: Toile, x0, y0, x1, y1, ch, ch2):
    """Trait de 2 px d'épaisseur (épaissi sur le côté ou vers le bas selon la pente)."""
    n = max(abs(x1 - x0), abs(y1 - y0), 1)
    plat = abs(x1 - x0) > abs(y1 - y0)
    for i in range(n + 1):
        x = round(x0 + (x1 - x0) * i / n)
        y = round(y0 + (y1 - y0) * i / n)
        t.put(x, y, ch)
        if plat:
            t.put(x, y + 1, ch2)
        else:
            t.put(x + 1, y, ch2)


def _jambe(t: Toile, hanche_x, cote, j, dy):
    """Jambe en deux segments : hanche → genou → bout de la jambe.
    j = (genou x, genou y, bout x, bout y), relatifs à la hanche (ligne 43)."""
    gx, gy, bx, by = j
    y0 = 43 + dy
    clair = "B" if cote == 1 else "b"
    _segment(t, hanche_x, y0, hanche_x + gx, y0 + gy, "b", clair)
    _segment(t, hanche_x + gx, y0 + gy, hanche_x + bx, y0 + by, "b", clair)
    # chiffons enroulés : une bande plus claire au-dessus du bout de la jambe avant
    if cote == 1:
        mx = round(hanche_x + gx + (bx - gx) * 0.6)
        my = round(y0 + gy + (by - gy) * 0.6)
        if (by - gy) >= 2:
            t.put(mx + 1, my, "M")


def _ruban(t: Toile, r: dict, dx, dy):
    """Pan de cape qui flotte derrière (course, saut) : un ruban ondulant."""
    ang = math.radians(r.get("angle", 180))
    longueur = r.get("longueur", 16)
    phase = r.get("phase", 0.0)
    amp = r.get("amp", 1.6)
    ax, ay = 13 + dx, 33 + dy
    ux, uy = math.cos(ang), math.sin(ang)
    nx, ny = -uy, ux
    pix = {}
    for i in range(longueur * 3):
        s = i / 3
        f = s / longueur
        larg = 6.5 * (1 - f) + 2.2 * f
        onde = amp * math.sin(s / 3.2 - phase) * f
        cx = ax + ux * s + nx * onde
        cy = ay + uy * s + ny * onde
        for j in range(-int(larg), int(larg) + 1):
            e = j / 2
            if abs(e) > larg / 2:
                continue
            px, py = round(cx + nx * e), round(cy + ny * e)
            # bord effiloché au bout du ruban
            if f > 0.8 and (px * 3 + py * 5) % 4 == 0:
                continue
            haut = e < -larg / 2 + 1.1
            bas = e > larg / 2 - 1.1
            ch = "w" if haut else ("k" if bas else ("c" if e > 0.5 else "C"))
            if f > 0.85:
                ch = "c" if not bas else "k"
            # quelques points de broderie dorée qui suivent le tissu
            if ch == "C" and i in (15, 28, 40) and abs(e) < 0.6:
                ch = "y"
            if (px, py) not in pix or pix[(px, py)] in "Cc" or ch == "y":
                pix[(px, py)] = ch
    for (px, py), ch in pix.items():
        t.put(px, py, ch)
    # le haut du pan reste attaché aux épaules
    t.bloc({31: [(10, "kccc")], 32: [(9, "kcCCwc")], 33: [(9, "kcCwwCc")],
            34: [(9, "kcCwwCc")], 35: [(10, "kcCwC")]}, dx, dy)


def _contour(g):
    op = g != "."
    p = np.pad(op, 1)
    near = p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:]
    g[(~op) & near] = "o"


def _poussiere(t: Toile, etape):
    """Petits nuages de poussière de part et d'autre (atterrissage)."""
    nuages = {
        1: [(9, 48, "DdD"), (8, 47, " dd"), (21, 48, "DdD"), (21, 47, "dd")],
        2: [(6, 48, "DddD"), (5, 47, " ddd"), (7, 46, "d"),
            (21, 48, "DddD"), (22, 47, "ddd "), (24, 46, "d")],
        3: [(3, 48, "D dD"), (2, 47, "d d"), (24, 48, "D dD"), (26, 47, "d d")],
    }
    for x, y, s in nuages.get(etape, []):
        for i, ch in enumerate(s):
            if ch != " ":
                t.put(x + i, y, ch)


def dessiner(p: Pose) -> np.ndarray:
    t = Toile()
    cx, cy = p.corps
    hx, hy = p.tete
    # cape derrière le corps
    if p.pan == "ruban":
        _ruban(t, p.ruban, cx, cy)
    else:
        pan = PAN_B if p.pan == "repos_b" else PAN
        for y, segs in pan.items():
            dec = round(p.balance * max(0, y - 35) / 7)
            for x, s in segs:
                for i, ch in enumerate(s):
                    t.put(x + i + cx + dec, y + cy, ch)
    # jambes
    _jambe(t, 12, 0, p.jambes[0], cy)
    _jambe(t, 18, 1, p.jambes[1], cy)
    # corps
    t.bloc(CORPS, cx, cy, filtre=None if p.main else (lambda ch: ch not in "mM"))
    if not p.main:
        t.bloc({36: (21, "bc"), 37: (21, "bc")}, cx, cy)
    # capuche et cornes
    t.bloc(CAPUCHE, hx, hy)
    t.bloc(PIECE, hx, hy)
    t.bloc(CORNES, hx, hy)
    # pousse sur la corne arrière
    f = p.feuille
    t.put(11 + hx, 12 + hy, "G")
    t.put(12 + hx, 11 + hy - (1 if f == 1 else 0), "g")
    t.put(13 + hx, 11 + hy - (1 if f else 0), "g")
    t.put(12 + hx, 12 + hy, "G")
    t.put(13 + hx, 10 + hy - (1 if f == 2 else 0), "g")
    _contour(t.g)
    g = t.g
    _arrondir(g)
    for x, y, ch in p.souffle:
        t.put(x, y, ch)
    _poussiere(t, p.poussiere)
    return t.g


def _arrondir(g):
    """Retire les pixels de contour en coin sous les jambes (bouts arrondis)."""
    hh, ww = g.shape
    a = g.copy()
    for y in range(1, hh - 1):
        for x in range(1, ww - 1):
            if a[y, x] != "o":
                continue
            haut = a[y - 1, x]
            if haut != "o" and haut != ".":
                continue
            # coin : contour dont le voisin du haut est du contour/vide et qui
            # touche une jambe en diagonale seulement
            diag = any(a[y - 1, x + d] in ("b", "B") for d in (-1, 1))
            cote = a[y, x - 1] in ("b", "B") or a[y, x + 1] in ("b", "B")
            dessous_jambe = a[y - 1, x] in ("b", "B")
            if diag and not cote and not dessous_jambe and haut == "o":
                g[y, x] = "."


def image(g: np.ndarray) -> Image.Image:
    rgba = np.zeros((*g.shape, 4), dtype=np.uint8)
    for ch, col in PALETTE.items():
        m = g == ch
        rgba[m] = (int(col[1:3], 16), int(col[3:5], 16), int(col[5:7], 16), 255)
    return Image.fromarray(rgba, "RGBA")


def hauteur(g):
    ys = np.nonzero((g != ".").any(axis=1))[0]
    return ys.max() - ys.min() + 1


# ------------------------------------------------------------------ animations
def repos():
    """Respiration lente ; la capuche suit le corps avec un temps de retard."""
    corps = [0, 0, 0, 1, 1, 1, 1, 0]
    tete = [0, 0, 0, 0, 1, 1, 1, 1]
    pan = ["repos", "repos", "repos_b", "repos_b", "repos", "repos", "repos_b", "repos_b"]
    return [Pose(corps=(0, corps[i]), tete=(0, tete[i]), pan=pan[i], feuille=(i // 3) % 3,
                 jambes=((0, 3 - corps[i], 0, 5 - corps[i]), (0, 3 - corps[i], 0, 5 - corps[i])),
                 balance=-1 if pan[i] == "repos_b" else 0) for i in range(8)]


# cycles de jambes : (genou x, genou y, bout x, bout y) pour la jambe qui
# avance puis pour celle qui pousse ; la seconde moitié du cycle inverse les rôles.
MARCHE_J = [
    ((1, 2, 3, 5), (-1, 3, -3, 5)),     # contact
    ((1, 3, 2, 5), (-1, 2, -3, 4)),     # amorti, talon arrière levé
    ((0, 3, 0, 5), (1, 2, 0, 4)),       # passage, jambe arrière repliée
    ((-1, 3, -2, 5), (2, 2, 2, 4)),     # la jambe arrière passe devant
]
COURSE_J = [
    ((2, 2, 4, 5), (-1, 2, -4, 4)),     # contact, jambe arrière en poussée
    ((1, 3, 1, 5), (-2, 2, -5, 2)),     # appui, talon arrière relevé
    ((0, 3, -1, 5), (1, 1, -1, 3)),     # passage, jambe repliée sous le corps
    ((-1, 2, -3, 4), (2, 1, 4, 3)),     # suspension, l'autre jambe lancée
]


def _cycle(cles, i):
    avant, arriere = cles[i % 4]
    # première moitié : la jambe avant mène ; seconde moitié : rôles inversés
    return (arriere, avant) if i < 4 else (avant, arriere)


def marche():
    out = []
    for i in range(8):
        j = _cycle(MARCHE_J, i)
        dy = 1 if i in (0, 4) else 0
        dy_tete = 1 if i in (1, 5) else 0
        out.append(Pose(corps=(0, dy), tete=(0, dy_tete),
                        jambes=_lever(j, dy),
                        pan="repos_b" if i % 4 < 2 else "repos", balance=-1 - (i % 2),
                        feuille=i % 3))
    return out


def _lever(j, dy):
    """Les jambes au sol restent au sol quand le corps descend."""
    return tuple((gx, gy - (1 if dy > 0 and gy >= 3 else 0), bx, by - dy) for gx, gy, bx, by in j)


def course():
    out = []
    for i in range(8):
        a = 2 * math.pi * i / 8
        dy = -1 if i % 4 in (2, 3) else 0
        out.append(Pose(corps=(1, dy), tete=(2, dy + 1),
                        jambes=_lever(_cycle(COURSE_J, i), dy),
                        pan="ruban", ruban={"angle": 178, "phase": a, "longueur": 17, "amp": 1.8},
                        feuille=i % 3))
    return out


def saut():
    return [
        Pose(corps=(0, 2), tete=(1, 3), jambes=((-2, 1, -2, 3), (2, 1, 2, 3)), pan="repos_b", balance=1),
        Pose(corps=(0, -1), tete=(1, 0), jambes=((0, 3, -1, 6), (2, 2, 1, 5)),
             pan="ruban", ruban={"angle": 125, "phase": 0.0, "longueur": 13, "amp": 1.0}),
        Pose(corps=(0, -1), tete=(1, 0), jambes=((1, 2, -1, 4), (3, 1, 2, 4)),
             pan="ruban", ruban={"angle": 140, "phase": 0.8, "longueur": 13, "amp": 1.2}),
        Pose(corps=(0, 0), tete=(1, 0), jambes=((2, 2, 0, 4), (3, 1, 2, 3)), feuille=2,
             pan="ruban", ruban={"angle": 175, "phase": 1.6, "longueur": 13, "amp": 1.4}),
        Pose(corps=(0, 0), tete=(0, 0), jambes=((0, 3, -1, 5), (1, 2, 2, 4)), feuille=1,
             pan="ruban", ruban={"angle": 205, "phase": 2.4, "longueur": 14, "amp": 1.4}),
        Pose(corps=(0, 0), tete=(0, -1), jambes=((0, 3, -1, 5), (0, 3, 1, 5)), feuille=2,
             pan="ruban", ruban={"angle": 220, "phase": 3.2, "longueur": 14, "amp": 1.2}),
    ]


def atterrissage():
    return [
        Pose(corps=(0, 2), tete=(1, 3), jambes=((-2, 1, -3, 3), (2, 1, 3, 3)), pan="repos_b",
             balance=1, poussiere=1),
        Pose(corps=(0, 1), tete=(0, 2), jambes=((-1, 2, -2, 4), (1, 2, 2, 4)), pan="repos",
             poussiere=2),
        Pose(corps=(0, 0), tete=(0, 1), pan="repos_b", poussiere=3),
        Pose(),
    ]


def soupir():
    """Signature : il baisse encore la tête, soupire ; un souffle pâle sort de
    l'ombre de la capuche et se dissipe. Rien d'autre ne trahit ce qu'il y a dessous."""
    tete = [(0, 0), (0, 1), (1, 1), (1, 2), (1, 2), (1, 2), (1, 2), (1, 2), (1, 1), (0, 1), (0, 0), (0, 0)]
    corps = [0, 0, 1, 1, 1, 1, 1, 1, 1, 0, 0, 0]
    souffle = {
        5: [(28 + 1, 28, "s")],
        6: [(29 + 1, 27, "s"), (30 + 1, 27, "s")],
        7: [(30 + 1, 26, "s"), (31 + 1, 26, "s"), (32 + 1, 25, "S")],
        8: [(32 + 1, 25, "s"), (33 + 1, 24, "S"), (31 + 1, 25, "S")],
        9: [(34 + 1, 23, "S"), (33 + 1, 24, "S")],
        10: [(35 + 1, 22, "S")],
    }
    out = []
    for i in range(12):
        sf = [(x + OX - OX, y, ch) for x, y, ch in souffle.get(i, [])]
        out.append(Pose(tete=tete[i], corps=(0, corps[i]), souffle=sf,
                        jambes=((0, 3 - corps[i], 0, 5 - corps[i]),) * 2,
                        pan="repos_b" if i in (3, 4, 9) else "repos", feuille=[0, 0, 0, 0, 0, 0, 1, 2, 1, 0, 0, 0][i]))
    return out


# (nom affiché, clé, images par seconde, en boucle, fonction)
ANIMATIONS = [
    ("Repos", "repos", 6, True, repos),
    ("Marche", "marche", 10, True, marche),
    ("Course", "course", 12, True, course),
    ("Saut", "saut", 10, False, saut),
    ("Atterrissage", "atterrissage", 12, False, atterrissage),
    ("Soupir", "soupir", 8, True, soupir),
]
