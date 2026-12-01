"""Le Vagabond silencieux, dessiné pixel par pixel à l'échelle du jeu.

Base : décalque des cinq petites images du concept (art/personnage/references/
concepts-prototypes.webp, prototype IV), ramenées à environ 46 px puis
nettoyées à la main. Les pièces sont écrites en texte, une lettre par pixel ;
les animations les déplacent et font onduler la cape. Le contour extérieur est
ajouté à la fin.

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

# Couleurs fixes ; le tissu de la cape et de la capuche dépend du coloris.
PALETTE = {
    "o": "#110d10",   # contour
    "v": "#060508",   # vide de la capuche
    "h": "#8d6f69",   # corne, ombre
    "H": "#c4a091",   # corne
    "I": "#e3c9ba",   # corne, lumière
    "b": "#23242c",   # dessous sombre bleu nuit (corps, jambes)
    "B": "#363844",   # dessous, reflet
    "e": "#3b3e4b",   # écharpe
    "E": "#2b2d37",   # écharpe, ombre
    "f": "#4f5262",   # écharpe, lumière
    "j": "#4a4447",   # chiffons des jambes, ombre
    "J": "#665e5d",   # chiffons des jambes
    "K": "#80776f",   # chiffons, bande claire
    "m": "#b5a08e",   # bandage de la main
    "M": "#7d6b60",   # bandage, ombre
    "g": "#8f9e5a",   # feuille
    "G": "#5d6b3c",   # feuille, ombre
    "L": "#efe6c8",   # lueur des yeux
    "l": "#5c5748",   # halo des yeux
    "x": "#5b4433",   # bois, ombre
    "X": "#80634a",   # bois
    "n": "#7d8086",   # métal, ombre
    "N": "#c3c5c6",   # métal
    "r": "#8e4a3c",   # fil rouge passé
    "a": "#a0844a",   # laiton, ombre
    "A": "#d3b36d",   # laiton
    "u": "#2f3240",   # toile du parapluie, ombre
    "U": "#474b5c",   # toile du parapluie
    "s": "#c9cbc4",   # souffle
    "S": "#8a8d88",   # souffle qui se dissipe
}

# Coloris de la cape et de la capuche : ombre profonde (k), ombre (c), base (C),
# éclairé (w), rebord (W). Le kaki du concept est gardé pour comparaison.
COLORIS = {
    "ecru": ("Toile écrue", ["#463e34", "#665c4d", "#8a7f6c", "#ada28b", "#cec4ac"]),
    "cendre": ("Gris cendre", ["#34312f", "#4d4946", "#6d6862", "#8f8a82", "#b2aca2"]),
    "ardoise": ("Bleu ardoise", ["#2c3138", "#414851", "#5c6570", "#7c8590", "#9ea6ae"]),
    "rouille": ("Rouille passée", ["#3d2a25", "#5a3d34", "#7a5646", "#9a725e", "#b8907a"]),
    "prune": ("Prune fanée", ["#342a33", "#4d3e4a", "#6a5665", "#897484", "#a793a3"]),
    "terre": ("Brun de terre", ["#382c23", "#524033", "#6f5845", "#8d745c", "#ab9278"]),
    # autour de la toile écrue
    "lin": ("Lin gris", ["#403d38", "#5e5a53", "#817c72", "#a59f93", "#c8c2b5"]),
    "sable": ("Sable", ["#4a3d2e", "#6c5a45", "#917b60", "#b49d7f", "#d4bf9f"]),
    "chanvre": ("Chanvre rosé", ["#46393a", "#675556", "#8b7773", "#ae9a92", "#cdbcb1"]),
    "parchemin": ("Parchemin", ["#514733", "#776a4f", "#9d8f70", "#c0b292", "#ddd1b2"]),
    "toile_sale": ("Toile usée", ["#36302a", "#4e463d", "#6a6053", "#8a7f6e", "#aa9f8a"]),
    "ecru_froid": ("Écru froid", ["#3c3c39", "#5a5953", "#7c7a71", "#a09d92", "#c3c0b3"]),
    "kaki": ("Kaki (concept)", ["#3e3a2f", "#5f5a48", "#847d64", "#a89f80", "#cbc2a0"]),
}
COLORIS_DEFAUT = "toile_sale"


def palette(coloris=COLORIS_DEFAUT):
    pal = dict(PALETTE)
    k, c, C, w, Wc = COLORIS[coloris][1]
    pal.update({"k": k, "c": c, "C": C, "w": w, "W": Wc, "d": w, "D": c})
    return pal


# ------------------------------------------------------------------ pièces
# Capuche : un bloc penché vers l'avant (la tête baissée), assez long pour
# cacher le haut du corps. Le rebord avance au-dessus de l'ouverture ;
# dessous, le vide cache le visage.
CAPUCHE = {
    14: (12, "wWW"),
    15: (11, "cwwwWW"),
    16: (10, "ccCwwwwWW"),
    17: (10, "kcCCwwwwwWW"),
    18: (9, "kcCCCCwwwwwWW"),
    19: (9, "kcCCCCCCwwwwwWWW"),
    20: (8, "kcCCCCCCCCCwwwwwWWW"),
    21: (8, "kcCCCCCCCCCCCwWkkk"),
    22: (8, "kcCCCCCCCCCCwWvvvvc"),
    23: (7, "kcCCCCCCCCCCwWvvvvvvc"),
    24: (7, "kcCCCCCCCCCwWvvvvvvvc"),
    25: (7, "kcCCCCCCCCwWvvvvvvvvc"),
    26: (7, "kcCCCCCCCwWvvvvvvvvvc"),
    27: (7, "kccCCCCCwWvvvvvvvvvvc"),
    28: (7, "kccCCCCwWvvvvvvvvvvvc"),
    29: (7, "kkcCCCwWvvvvvvvvvvvvc"),
    30: (8, "kccCCwWvvvvvvvvvvvc"),
    31: (9, "kkccWvvvvvvvvvvvc"),
    32: (11, "kkkcvvvvvvvvc"),
}

# Pièce rapiécée sur le côté de la capuche, discrète.
PIECE = {24: (10, "kck"), 25: (10, "cCc"), 26: (10, "kck")}

# Cornes vues de profil, dans l'axe : l'une part vers l'arrière et recourbe sa
# pointe, l'autre monte de l'avant de la capuche. Effilées et striées.
CORNES = {
    4: [(9, "oo")],
    5: [(8, "oIo")],
    6: [(7, "ohIo"), (16, "oo")],
    7: [(6, "ohHo"), (16, "oIo")],
    8: [(5, "ohHIo"), (17, "oHo")],
    9: [(5, "ohhhIo"), (17, "ohIo")],
    10: [(5, "ohHHIo"), (18, "ohIo")],
    11: [(5, "ohhHIo"), (18, "ohhIo")],
    12: [(5, "ohhhhIo"), (18, "ohHIo")],
    13: [(6, "ohhHHIo"), (19, "ohhhIo")],
    14: [(7, "ohhHHIo"), (19, "ohhHIo")],
    15: [(8, "ohhhhIo"), (20, "ohHHIo")],
    16: [(9, "ohhHIo"), (20, "ohhhhIo")],
    17: [(10, "ohHo"), (21, "ohIo")],
}

# Corps : écharpe sous la capuche, broche en os, dessous sombre, main bandée
# qui retient le bord de la cape.
CORPS = {
    33: [(10, "EeeeeeeeeeeeeE")],
    34: [(11, "EEeeeeefeeeE")],
    35: [(16, "bbbIHck")],
    36: [(16, "bbbhHcCk")],
    37: [(16, "bbbbcCCk")],
    38: [(16, "bbbmMCwk")],
    39: [(16, "bbbmmCwk")],
    40: [(16, "bbbbcCwk")],
    41: [(16, "bbbbbcCwk")],
    42: [(15, "bbbbbbcCwk")],
    43: [(14, "bbbbbbbcCck")],
    44: [(13, "kkkkkkkkkkkk")],
}

# Pan de cape au repos : il tombe dans le dos et s'effiloche en bas.
PAN = {
    33: [(10, "kccc")],
    34: [(9, "kcCCwc")],
    35: [(9, "kcCwwCc")],
    36: [(8, "kcCCwwCc")],
    37: [(8, "kcCCCwwC")],
    38: [(7, "kcCCCCwwC")],
    39: [(6, "kcCCCCCCwc")],
    40: [(5, "kcCCCCCCCwc")],
    41: [(4, "kcCCCCCCCCwc")],
    42: [(3, "kccCCCCCCCcw")],
    43: [(2, "k kccCCCcccc")],
    44: [(5, "k kcc c")],
}
# variante de l'ourlet (le vent le fait frémir)
PAN_B = dict(PAN)
PAN_B[43] = [(2, "kkccCCCCcccc")]
PAN_B[44] = [(3, "k  kc c c")]


@dataclass
class Pose:
    tete: tuple = (0, 0)          # décalage de la capuche et des cornes
    corps: tuple = (0, 0)         # décalage du corps et du pan
    jambes: tuple = ((0, 0), (0, 0))  # (bout x, levée) jambe arrière puis avant
    pan: str = "repos"            # repos | repos_b | ruban
    balance: int = 0              # balancement du bas du pan (- = vers l'arrière)
    ruban: dict = field(default_factory=dict)  # cape qui flotte : angle, phase, longueur
    feuille: int = 0              # frémissement de la feuille
    souffle: list = field(default_factory=list)  # pixels de souffle (x, y, lettre)
    poussiere: int = 0            # étape du nuage de poussière (atterrissage)
    main: bool = True             # main bandée visible
    yeux: str | None = None       # lueurs dans l'ombre de la capuche (voir YEUX)
    objets: list = field(default_factory=list)   # (pièce, dx, dy, devant) : arme, accessoire
    traces: list = field(default_factory=list)   # pixels ajoutés après le contour (x, y, lettre)
    cornes_dessus: int = 0        # parapluie ouvert : les cornes passent à travers la toile au-dessus de cette ligne


# Lueurs des yeux dans le vide de la capuche (coordonnées de la capuche).
# Le visage reste caché : on ne devine que deux points de lumière.
YEUX = {
    "points": [(21, 27, "L"), (24, 27, "L")],
    "proches": [(22, 27, "L"), (24, 27, "L")],
    "halo": [(21, 27, "L"), (24, 27, "L"), (21, 28, "l"), (24, 28, "l"), (20, 27, "l"), (25, 27, "l")],
    "fentes": [(20, 27, "L"), (21, 27, "L"), (23, 27, "L"), (24, 27, "L")],
    "profil": [(23, 27, "L"), (23, 28, "l"), (20, 27, "l")],
    "bas": [(20, 29, "L"), (23, 29, "L")],
    "fermes": [(20, 28, "l"), (21, 28, "l"), (23, 28, "l"), (24, 28, "l")],
}

# ------------------------------------------------------------------ dessin
class Toile:
    def __init__(self):
        self.g = np.full((H, W), ".", dtype="<U1")
        self.bouts = []   # bas de chaque jambe (x gauche, y), en coordonnées de l'image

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


HANCHE_Y = 45


def _jambe(t: Toile, hanche_x, cote, j, dy):
    """Petite jambe ronde, 3 px de large, emmaillotée de chiffons.
    j = (décalage du bout en x, levée)."""
    bx, levee = j
    y0, y1 = HANCHE_Y + dy, 48 - levee
    n = max(1, y1 - y0)
    arriere = cote == 0
    for i in range(y1 - y0 + 1):
        f = i / n
        x = hanche_x + round(bx * f ** 1.3)
        bande = (y1 - (y0 + i)) == 1          # une bande claire juste au-dessus du bout
        for k in range(3):
            if arriere:
                ch = "j" if k < 2 else "J"
            else:
                ch = "J" if k < 2 else "K"
            if bande and k == 1:
                ch = "K" if not arriere else "J"
            if i == y1 - y0 and k != 1:
                ch = "j"                       # le bout, un peu plus sombre
            t.put(x + k, y0 + i, ch)
        if i == y1 - y0:
            t.bouts.append((x + OX, y0 + i + OY))


def _ruban(t: Toile, r: dict, dx, dy):
    """Pan de cape qui flotte derrière (course, saut) : un ruban ondulant."""
    ang = math.radians(r.get("angle", 180))
    longueur = r.get("longueur", 14)
    phase = r.get("phase", 0.0)
    amp = r.get("amp", 1.6)
    ax, ay = 13 + dx, 35 + dy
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
            if f > 0.8 and (px * 3 + py * 5) % 4 == 0:
                continue  # bout effiloché
            haut = e < -larg / 2 + 1.1
            bas = e > larg / 2 - 1.1
            ch = "w" if haut else ("k" if bas else ("c" if e > 0.5 else "C"))
            if f > 0.85:
                ch = "c" if not bas else "k"
            if (px, py) not in pix or pix[(px, py)] in "Cc":
                pix[(px, py)] = ch
    for (px, py), ch in pix.items():
        t.put(px, py, ch)
    # le haut du pan reste attaché aux épaules
    t.bloc({33: [(10, "kccc")], 34: [(9, "kcCCwc")], 35: [(9, "kcCwwCc")],
            36: [(9, "kcCwwCc")], 37: [(10, "kcCwC")]}, dx, dy)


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
    for piece, ox, oy, devant in p.objets:
        if not devant:
            t.bloc(piece, ox, oy)
    # cape derrière le corps
    if p.pan == "ruban":
        _ruban(t, p.ruban, cx, cy)
    else:
        pan = PAN_B if p.pan == "repos_b" else PAN
        for y, segs in pan.items():
            dec = round(p.balance * max(0, y - 37) / 7)
            for x, s in segs:
                for i, ch in enumerate(s):
                    t.put(x + i + cx + dec, y + cy, ch)
    # jambes
    _jambe(t, 11, 0, p.jambes[0], cy)
    _jambe(t, 17, 1, p.jambes[1], cy)
    # corps
    t.bloc(CORPS, cx, cy, filtre=None if p.main else (lambda ch: ch not in "mM"))
    if not p.main:
        t.bloc({38: (19, "bc"), 39: (19, "bc")}, cx, cy)
    # capuche et cornes
    t.bloc(CAPUCHE, hx, hy)
    t.bloc(PIECE, hx, hy)
    t.bloc(CORNES, hx, hy)
    for piece, ox, oy, devant in p.objets:
        if devant:
            t.bloc(piece, ox, oy)
    if p.cornes_dessus:
        # les pointes des cornes ressortent par deux accrocs de la toile
        t.bloc({y: v for y, v in CORNES.items() if y <= p.cornes_dessus}, hx, hy)
    # pousse sur la corne arrière
    f = p.feuille
    t.put(11 + hx, 12 + hy, "G")
    t.put(12 + hx, 11 + hy - (1 if f == 1 else 0), "g")
    t.put(13 + hx, 11 + hy - (1 if f else 0), "g")
    t.put(12 + hx, 12 + hy, "G")
    t.put(13 + hx, 10 + hy - (1 if f == 2 else 0), "g")
    _contour(t.g)
    # bouts arrondis : on retire les coins du contour sous chaque jambe
    for x, y in t.bouts:
        for xc in (x - 1, x + 3):
            if y + 1 < H and 0 <= xc < W and t.g[y + 1, xc] == "o" and t.g[y, xc] in (".", "o"):
                t.g[y + 1, xc] = "."
    if p.yeux:
        for x, y, ch in YEUX[p.yeux]:
            if t.g[y + hy + OY, x + hx + OX] == "v":
                t.put(x + hx, y + hy, ch)
    for x, y, ch in p.souffle + p.traces:
        t.put(x, y, ch)
    _poussiere(t, p.poussiere)
    return t.g


def image(g: np.ndarray, coloris=COLORIS_DEFAUT, autres=None) -> Image.Image:
    """autres : couleurs supplémentaires (le parapluie), qui priment."""
    rgba = np.zeros((*g.shape, 4), dtype=np.uint8)
    pal = palette(coloris)
    pal.update(autres or {})
    for ch, col in pal.items():
        m = g == ch
        rgba[m] = (int(col[1:3], 16), int(col[3:5], 16), int(col[5:7], 16), 255)
    return Image.fromarray(rgba, "RGBA")


def silhouette(g: np.ndarray, couleur=(14, 12, 14)) -> Image.Image:
    rgba = np.zeros((*g.shape, 4), dtype=np.uint8)
    rgba[g != "."] = (*couleur, 255)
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
                 balance=-1 if pan[i] == "repos_b" else 0) for i in range(8)]


def _cycle(amp, lev, i, n=8):
    a = 2 * math.pi * i / n
    arr, av = round(-amp * math.cos(a)), round(amp * math.cos(a))
    la = max(0, round(lev * math.sin(a)))
    lv = max(0, round(-lev * math.sin(a)))
    return ((arr, la), (av, lv))


def marche():
    out = []
    for i in range(8):
        dy = 1 if i in (0, 4) else 0
        dy_tete = 1 if i in (1, 5) else 0
        out.append(Pose(corps=(0, dy), tete=(0, dy_tete), jambes=_cycle(2, 1.4, i),
                        pan="repos_b" if i % 4 < 2 else "repos", balance=-1 - (i % 2),
                        feuille=i % 3))
    return out


def course():
    out = []
    for i in range(8):
        a = 2 * math.pi * i / 8
        dy = -1 if i % 4 in (2, 3) else 0
        out.append(Pose(corps=(1, dy), tete=(2, dy + 1), jambes=_cycle(3, 2.2, i),
                        pan="ruban", ruban={"angle": 178, "phase": a, "longueur": 17, "amp": 1.8},
                        feuille=i % 3))
    return out


def saut():
    return [
        Pose(corps=(0, 2), tete=(1, 3), jambes=((-1, 0), (1, 0)), pan="repos_b", balance=1),
        Pose(corps=(0, -1), tete=(1, 0), jambes=((-1, 1), (1, 2)),
             pan="ruban", ruban={"angle": 125, "phase": 0.0, "longueur": 13, "amp": 1.0}),
        Pose(corps=(0, -1), tete=(1, 0), jambes=((0, 2), (1, 2)),
             pan="ruban", ruban={"angle": 140, "phase": 0.8, "longueur": 13, "amp": 1.2}),
        Pose(corps=(0, 0), tete=(1, 0), jambes=((1, 2), (2, 2)), feuille=2,
             pan="ruban", ruban={"angle": 175, "phase": 1.6, "longueur": 13, "amp": 1.4}),
        Pose(corps=(0, 0), tete=(0, 0), jambes=((-1, 1), (1, 1)), feuille=1,
             pan="ruban", ruban={"angle": 205, "phase": 2.4, "longueur": 14, "amp": 1.4}),
        Pose(corps=(0, 0), tete=(0, -1), jambes=((-1, 0), (1, 0)), feuille=2,
             pan="ruban", ruban={"angle": 220, "phase": 3.2, "longueur": 14, "amp": 1.2}),
    ]


def atterrissage():
    return [
        Pose(corps=(0, 2), tete=(1, 3), jambes=((-2, 0), (2, 0)), pan="repos_b",
             balance=1, poussiere=1),
        Pose(corps=(0, 1), tete=(0, 2), jambes=((-1, 0), (1, 0)), pan="repos", poussiere=2),
        Pose(corps=(0, 0), tete=(0, 1), pan="repos_b", poussiere=3),
        Pose(),
    ]


def soupir():
    """Signature : il baisse encore la tête, soupire ; un souffle pâle sort de
    l'ombre de la capuche et se dissipe. Rien d'autre ne trahit ce qu'il y a dessous."""
    tete = [(0, 0), (0, 1), (1, 1), (1, 2), (1, 2), (1, 2), (1, 2), (1, 2), (1, 1), (0, 1), (0, 0), (0, 0)]
    corps = [0, 0, 1, 1, 1, 1, 1, 1, 1, 0, 0, 0]
    souffle = {
        5: [(29, 30, "s")],
        6: [(30, 29, "s"), (31, 29, "s")],
        7: [(31, 28, "s"), (32, 28, "s"), (33, 27, "S")],
        8: [(33, 27, "s"), (34, 26, "S"), (32, 27, "S")],
        9: [(35, 25, "S"), (34, 26, "S")],
        10: [(36, 24, "S")],
    }
    return [Pose(tete=tete[i], corps=(0, corps[i]), souffle=souffle.get(i, []),
                 yeux="fermes" if 2 <= i <= 9 else "proches",
                 pan="repos_b" if i in (3, 4, 9) else "repos",
                 feuille=[0, 0, 0, 0, 0, 0, 1, 2, 1, 0, 0, 0][i]) for i in range(12)]


# (nom affiché, clé, images par seconde, en boucle, fonction)
ANIMATIONS = [
    ("Repos", "repos", 6, True, repos),
    ("Marche", "marche", 10, True, marche),
    ("Course", "course", 12, True, course),
    ("Saut", "saut", 10, False, saut),
    ("Atterrissage", "atterrissage", 12, False, atterrissage),
    ("Soupir", "soupir", 8, True, soupir),
]
