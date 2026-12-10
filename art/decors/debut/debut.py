"""Le début du jeu (11 décembre 2026, refait en 640 × 360) : la cabane du héros à l'orée de la gorge, à l'aube.

Peint entièrement par code, à la manière des décors de The Ninja Adventure : chaque matière a sa rampe de couleurs
(de l'ombre à la lumière), la valeur d'un pixel se calcule sur la forme (lumière du soleil levant, à droite), les
passages d'un ton à l'autre sont tramés sur une bande étroite (Bayer 4×4), le côté tourné vers le soleil reçoit un
liseré, le pied de chaque plan se perd dans la brume. Inspiré de l'image d'ambiance de Raph
(`ambiance-reference.png`), sans la recopier.

Sorties (dans `apercu-jeu/decors/debut/`) : un PNG par plan (fond et milieu avec 12 px de marge de chaque côté pour
la parallaxe), les bandes animées (cascade, ruisseau), `plans.json` et `lieu.json` (tracé du sol, départ, lumières,
cheminée). Ici : `debut.png` (l'image composée, héros au départ).

    uv run --with pillow --with numpy python art/decors/debut/debut.py
"""
import json
import math
import os
import sys

import numpy as np
from PIL import Image

W, H = 640, 360
M = 12                     # marge des plans qui glissent
WW = W + 2 * M
ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.dirname(os.path.dirname(os.path.dirname(ICI)))
GODOT = os.path.join(RACINE, "apercu-jeu", "decors", "debut")

GY, GXC = np.mgrid[0:H, 0:WW]
GX = GXC - M               # x du jeu


# ================================================================ outils
def hx(s):
    return np.array([int(s[i:i + 2], 16) for i in (1, 3, 5)], np.uint8)


def rampe(*cs):
    return np.array([hx(c) for c in cs], np.uint8)


def mix(a, b, t):
    a = np.asarray(a, float)
    b = np.asarray(b, float)
    return np.clip(np.round(a + (b - a) * t), 0, 255).astype(np.uint8)


def rgen(g):
    return np.random.default_rng(g)


def ih(x, y, s):
    x = np.asarray(x, np.int64)
    y = np.asarray(y, np.int64)
    h = (x * 374761393 + y * 668265263 + s * 1442695041) & 0xFFFFFFFF
    h = ((h ^ (h >> 13)) * 1274126177) & 0xFFFFFFFF
    h = h ^ (h >> 16)
    return h / 4294967296.0


def lisse(t):
    return t * t * (3 - 2 * t)


def bruit1(x, s=0):
    x = np.asarray(x, float)
    i = np.floor(x)
    f = lisse(x - i)
    i = i.astype(np.int64)
    a, b = ih(i, 0, s), ih(i + 1, 0, s)
    return a + (b - a) * f


def bruit2(x, y, s=0):
    x = np.asarray(x, float)
    y = np.asarray(y, float)
    ix, iy = np.floor(x), np.floor(y)
    fx, fy = lisse(x - ix), lisse(y - iy)
    ix, iy = ix.astype(np.int64), iy.astype(np.int64)
    a, b = ih(ix, iy, s), ih(ix + 1, iy, s)
    c, d = ih(ix, iy + 1, s), ih(ix + 1, iy + 1, s)
    return a + (b - a) * fx + (c - a) * fy + (a - b - c + d) * fx * fy


def fbm1(x, o=4, s=0):
    v, amp, tot, f = 0.0, 0.5, 0.0, 1.0
    for k in range(o):
        v = v + bruit1(np.asarray(x) * f, s + k * 17) * amp
        tot += amp
        amp *= 0.5
        f *= 2.03
    return v / tot


def fbm2(x, y, o=4, s=0):
    v, amp, tot, f = 0.0, 0.5, 0.0, 1.0
    for k in range(o):
        v = v + bruit2(np.asarray(x) * f, np.asarray(y) * f, s + k * 31) * amp
        tot += amp
        amp *= 0.5
        f *= 2.03
    return v / tot


BAYER = np.array([0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5]).reshape(4, 4)


def bayer(x, y):
    return (BAYER[np.asarray(y) & 3, np.asarray(x) & 3] + 0.5) / 16


def choisir(n, v, x, y, bande=0.3):
    """Indice dans une rampe de n tons pour une valeur v ∈ [0, 1] : aplats nets, passage tramé étroit."""
    l = np.clip(v, 0, 0.9999) * n
    i = np.floor(l).astype(int)
    t = (l - i - (0.5 - bande / 2)) / bande
    return i + ((i < n - 1) & (t > bayer(x, y)))


def peindre_rampe(plan, x0, y0, m, ramp, v, bande=0.3):
    """Peint le masque m (en (x0, y0)) avec la rampe, selon la valeur v (même forme que m)."""
    h, w = m.shape
    yy, xx = np.mgrid[y0:y0 + h, x0:x0 + w]
    idx = choisir(len(ramp), v, xx + 4096, yy + 4096, bande)
    plan.peint(x0, y0, m, ramp[idx])


def bords(m):
    """Bords d'un masque : (haut, bas, gauche, droite), sans reboucler."""
    p = np.pad(m, 1)
    haut = m & ~p[:-2, 1:-1]
    bas = m & ~p[2:, 1:-1]
    gauche = m & ~p[1:-1, :-2]
    droite = m & ~p[1:-1, 2:]
    return haut, bas, gauche, droite


def decale(m, dy=0, dx=0):
    """Décale un masque sans reboucler."""
    out = np.zeros_like(m)
    h, w = m.shape
    ys = slice(max(dy, 0), h + min(dy, 0))
    yd = slice(max(-dy, 0), h + min(-dy, 0))
    xs = slice(max(dx, 0), w + min(dx, 0))
    xd = slice(max(-dx, 0), w + min(-dx, 0))
    out[ys, xs] = m[yd, xd]
    return out


def segment(m, x0, y0, xa, ya, xb, yb, ep=1):
    """Trace un segment dans le masque local m (origine x0, y0)."""
    n = int(max(abs(xb - xa), abs(yb - ya))) + 1
    h, w = m.shape
    for t in np.linspace(0, 1, n):
        x = int(round(xa + (xb - xa) * t)) - x0
        y = int(round(ya + (yb - ya) * t)) - y0
        m[max(y, 0):max(min(y + ep, h), 0), max(x, 0):max(min(x + ep, w), 0)] = True


class Plan:
    def __init__(self, nom):
        self.nom = nom
        self.c = np.zeros((H, WW, 4), np.uint8)

    def peint(self, x0, y0, m, col):
        h, w = m.shape
        cx0 = int(x0) + M
        y0 = int(y0)
        ya, yb = max(y0, 0), min(y0 + h, H)
        xa, xb = max(cx0, 0), min(cx0 + w, WW)
        if ya >= yb or xa >= xb:
            return
        mm = m[ya - y0:yb - y0, xa - cx0:xb - cx0]
        reg = self.c[ya:yb, xa:xb]
        col = np.asarray(col, np.uint8)
        if col.ndim == 1:
            reg[mm, :3] = col
        else:
            reg[mm, :3] = col[ya - y0:yb - y0, xa - cx0:xb - cx0][mm]
        reg[mm, 3] = 255

    def tout(self, m, col):
        """Masque de la taille du plan entier (H × WW)."""
        self.peint(-M, 0, m, col)

    def pixel(self, x, y, col):
        if 0 <= y < H and 0 <= x + M < WW:
            self.c[y, x + M, :3] = col
            self.c[y, x + M, 3] = 255

    def rect(self, x0, y0, w, h, col):
        self.peint(x0, y0, np.ones((max(int(h), 0), max(int(w), 0)), bool), col)


FOND, MILIEU, PREMIER, DEVANT = Plan("fond"), Plan("milieu"), Plan("premier"), Plan("devant")

# ================================================================ lumière
SOL = 300                  # ligne de marche (les pieds du héros)
SOLEIL_R = 12

# ================================================================ palette
CIEL = rampe("#211d43", "#29244f", "#332b5c", "#3f3368", "#4d3b74", "#5e437e", "#724c87", "#89558d",
             "#a15f91", "#b86a93", "#cc7894", "#dc8a95", "#e99f98", "#f2b69c", "#f8cba4", "#fcdeb3")
SOLEIL = hx("#fff2d2")
SOLEIL_BORD = hx("#ffe5bb")
NUAGE_LOIN = rampe("#2c2656", "#352d62", "#42376f", "#5c4682", "#9a6496")
NUAGE_MI = rampe("#43376c", "#54417a", "#6c4f88", "#9a6496", "#d8909a")
NUAGE_PRES = rampe("#6e4e86", "#8a5c8e", "#b07496", "#de949a", "#fcc8a6")

ROC_LOIN = rampe("#5f5389", "#6c5f96", "#7b6ca2", "#8c7cae", "#9f8eba")
NEIGE_LOIN = rampe("#8f84b8", "#a497c6", "#bba9d2", "#d4bcd9", "#e9cfdc")
ROC = rampe("#352f5c", "#3f3768", "#4b4174", "#5a4e82", "#6d5f91", "#8673a2")
NEIGE = rampe("#7d78b0", "#9690c2", "#b1a8d4", "#d0bfe0", "#efd2dc", "#ffe6dc")
BRUME = hx("#b393c0")
BRUME_CHAUDE = hx("#d6a2b6")

SAPIN_LOIN = [hx("#9a84b6"), hx("#8d79ad"), hx("#8070a4")]
SAPIN_MI = [hx("#76679c"), hx("#6b5e93"), hx("#62578b")]

# milieu
FALAISE = rampe("#262540", "#2e2c4b", "#383556", "#454062", "#544c70", "#685d80")
MOUSSE_MI = rampe("#26363f", "#2c4446", "#36524c", "#476353", "#62775a")
SAPIN_PROCHE = [hx("#46467a"), hx("#3c406f"), hx("#343a65")]
SAPIN_SOMBRE = [hx("#2c3654"), hx("#27304b"), hx("#222a43")]
LISERE_ROSE = hx("#b07c9e")
CASCADE = rampe("#5d5f92", "#7c7fb0", "#a3a6cf", "#cfd0ea", "#f1f0fa")

# premier plan
HERBE = rampe("#18232a", "#1e2d30", "#253a36", "#2e4a3b", "#3a5c40", "#4c7046", "#64854c", "#86985a")
HERBE_SOLEIL = hx("#c49a72")
TERRE = rampe("#15131d", "#1b1824", "#221e2c", "#2a2534", "#342d3e", "#40374a")
PIERRE = rampe("#1c1a26", "#24212f", "#2e2a3a", "#3a3446", "#484054", "#585064", "#6c6276")
MOUSSE = rampe("#1f3030", "#263d36", "#2f4c3c", "#3d5e42", "#507248", "#6a8650")
CHEMIN = rampe("#2e2834", "#3a3240", "#4a3f4a", "#5c4e54", "#715f60")
BOIS = rampe("#1c151d", "#271c24", "#33252b", "#433031", "#563d39", "#6c4d43", "#8a6250")
CHAUME = rampe("#1b2629", "#22312f", "#2a3d33", "#344a37", "#42593c", "#566a42")
ARDOISE = rampe("#221c26", "#2c242e", "#382d36", "#45373e")
MOELLON = rampe("#24212c", "#2e2a37", "#3a3543", "#48414f", "#585060", "#6c6372")
VITRE = rampe("#b8653a", "#e08c45", "#f6b25c", "#ffd585", "#fff0c0")
FER = hx("#17141b")
TRONC = rampe("#100e15", "#16131b", "#1d1922", "#29202a", "#3e2a32", "#5a3a3e", "#7a4e4c")
FEUILLE = rampe("#0f1418", "#141c20", "#1a2628", "#21312f", "#2b3f36", "#3a4f3e", "#506346")
FEUILLE_LUMIERE = hx("#7a7656")
FOUGERE = rampe("#121a1c", "#182424", "#1f302c", "#2a4034", "#38523c")
LUPIN = rampe("#2e2350", "#45357a", "#6650a4", "#8f78cc", "#bba6ea")
AMANITE = rampe("#3e1218", "#661c22", "#93302e", "#bd4a3c", "#e06e52")
PIED = rampe("#5c5462", "#8a8090", "#b8aebc", "#ddd4dc")


def ciel_niveau(x, y):
    bornes = [0, 12, 25, 40, 56, 72, 88, 103, 117, 129, 141, 152, 161, 170, 177, 184]
    niv = np.zeros(np.shape(x), int)
    for i, b in enumerate(bornes):
        vague = np.round(1.2 * np.sin(x / 29.0 + i * 1.9) + 0.6 * np.sin(x / 11.0 + i)).astype(int)
        niv = np.where(y >= b + vague, i, niv)
    return niv


# ================================================================ 1. fond : ciel
def profil_montagnes():
    """Le haut de la chaîne (le plus haut des sommets) pour chaque x : pour placer le soleil dans le col."""
    top = np.full(WW, H, float)
    for pk in SOMMETS:
        xs = np.arange(WW) - M
        t = hauteur_sommet(pk, xs)
        top = np.minimum(top, np.where(t > 0, pk["base"] - t, H))
    return top


def hauteur_sommet(pk, x):
    x = np.asarray(x, float)
    dx = x - pk["x"]
    R = np.where(dx < 0, pk["rl"], pk["rr"])
    t = np.abs(dx) / R
    s = 0.55 * np.clip(1 - t, 0, 1) ** 1.9 + 0.45 * np.clip(1 - t, 0, 1)
    jag = (fbm1(x * 0.08, 4, pk["g"]) - 0.5) * pk["h"] * 0.15 + (bruit1(x * 0.6, pk["g"] + 5) - 0.5) * 1.4
    jag = jag - (np.floor(x / 4 + pk["g"]) % 3 == 0)
    v = pk["h"] * s + jag * (0.4 + 0.6 * np.clip(1 - t, 0, 1))
    return np.where(t < 1, v, -1)


SOMMETS = [
    # lointains (brume, peu de contraste)
    dict(x=26, h=79, rl=113, rr=100, base=212, g=3, loin=True),
    dict(x=170, h=100, rl=107, rr=113, base=212, g=4, loin=True),
    dict(x=287, h=75, rl=80, rr=93, base=212, g=5, loin=True),
    dict(x=587, h=92, rl=100, rr=113, base=212, g=6, loin=True),
    # la grande montagne et sa voisine de droite
    dict(x=400, h=143, rl=173, rr=133, base=217, g=7, loin=False),
    dict(x=557, h=80, rl=73, rr=127, base=217, g=8, loin=False),
]

SOLEIL_X, SOLEIL_Y = 501, 175    # juste levé, au-dessus du col entre la grande montagne et sa voisine


def peindre_ciel():
    niv = ciel_niveau(GX, GY)
    d2 = (GX - SOLEIL_X) ** 2 + ((GY - SOLEIL_Y) * 1.25) ** 2
    niv = niv + (d2 <= 127 ** 2) + (d2 <= 83 ** 2) + (d2 <= 50 ** 2)
    niv = np.clip(niv, 0, len(CIEL) - 1)
    FOND.c[..., :3] = CIEL[niv]
    FOND.c[..., 3] = 255
    d = np.hypot(GX - SOLEIL_X, GY - SOLEIL_Y)
    FOND.tout(d <= SOLEIL_R + 1, SOLEIL_BORD)
    FOND.tout(d <= SOLEIL_R - 0.5, SOLEIL)


def nuage(cx, base, larg, couches, graine, plat=False):
    """Nuage éclairé par dessous (le soleil est encore sous l'horizon pour lui) : dessous lumineux, dessus sombre."""
    r = rgen(graine)
    x0 = int(cx - larg / 2) - 3
    w = int(larg) + 7
    y0 = int(base) - 12 - couches * 11
    m = np.zeros((base - y0 + 1, w), bool)

    def bosse(a, b, ya, yb):
        a, b = int(a) - x0, int(b) - x0
        ya, yb = int(ya) - y0, int(yb) - y0
        a, b = max(a, 0), min(b, w)
        if b - a < 6:
            return
        m[ya:yb, a:b] = True
        for c, k in enumerate((3, 2, 1, 1)):
            m[ya:ya + k, a + c] = False
            m[ya:ya + k, b - 1 - c] = False
        m[yb - 1, a:a + 2] = False
        m[yb - 1, b - 2:b] = False

    h0 = int(r.integers(5, 8)) if plat else int(r.integers(9, 13))
    bosse(cx - larg / 2, cx + larg / 2, base - h0, base)
    niveau = [(cx - larg / 2, cx + larg / 2, base - h0)]
    for k in range(couches - 1):
        suivant = []
        for (a, b, yt) in niveau:
            for _ in range(int(r.integers(1, 3)) if b - a > 50 else 1):
                lw = (b - a) * r.uniform(0.3, 0.55)
                xa = r.uniform(a + 4, max(b - lw - 4, a + 5))
                hb = int(r.integers(6, 9)) if plat else int(r.integers(9, 13))
                bosse(xa, xa + lw, yt - hb + 3, yt + 3)
                suivant.append((xa, xa + lw, yt - hb + 3))
        niveau = suivant
    haut, bas, gauche, droite = bords(m)
    niv = np.full(m.shape, 2)
    niv[m & (decale(bas, -1) | decale(bas, -2))] = 3
    niv[bas] = 4
    niv[haut | decale(haut, 1)] = 1
    niv[droite & (niv == 2)] = 3      # le côté du soleil
    d = math.hypot(cx - SOLEIL_X, (base - SOLEIL_Y) * 1.4)
    pal = NUAGE_PRES if d < 153 else NUAGE_MI if d < 287 else NUAGE_LOIN
    FOND.peint(x0, y0, m, pal[niv])


def trainee(x0, x1, y, h, graine):
    """Longue traînée fine éclairée par dessous : le ciel local, éclairci de deux crans, bord inférieur plus clair."""
    r = rgen(graine)
    w = x1 - x0
    xs = np.arange(x0, x1)
    m = np.zeros((h + 2, w), bool)
    for i, x in enumerate(xs):
        bout = min(x - x0, x1 - x) / (7 + h)
        bosse = (bruit1(x * 0.06, graine + 5) - 0.5) * h * 1.3      # dessus bosselé : le nuage s'étoffe
        hh = int(min(1.0, bout) * (h + bosse) + (bruit1(x * 0.14, graine) - 0.5) * 1.5)
        hh = min(hh, h)
        if hh > 0:
            m[h - hh + 1:h + 1, i] = True
    yy, xx = np.mgrid[y - h:y + 2, x0:x1]
    base = ciel_niveau(xx, yy)
    niv = base + 2
    haut, bas, _, _ = bords(m)
    if h >= 4:
        niv[haut] = base[haut] + 1                                  # le dessus, moins pris par la lumière
        dessous = decale(bas, -1) & m & ~haut
        niv[dessous] = base[dessous] + 3                            # le dessous éclairé, sur 2 px
    niv[bas] = base[bas] + 3
    niv = np.clip(niv, 0, len(CIEL) - 1)
    FOND.peint(x0, y - h, m, CIEL[niv])


# ================================================================ 2. fond : montagnes
def peindre_sommet(pk):
    x0, x1 = int(pk["x"] - pk["rl"]), int(pk["x"] + pk["rr"]) + 1
    x0, x1 = max(x0, -M), min(x1, W + M)
    xs = np.arange(x0, x1)
    top = np.round(pk["base"] - hauteur_sommet(pk, xs)).astype(int)
    ytop = max(int(top.min()), 0)
    y1 = pk["base"] + 27
    yy, xx = np.mgrid[ytop:y1, x0:x1]
    tt = top[None, :]
    m = (yy >= tt) & (hauteur_sommet(pk, xx[0])[None, :] > 0)
    sY = pk["base"] - pk["h"]
    prof = np.clip((yy - sY) / pk["h"], 0, 1.4)
    # l'arête principale descend du sommet en serpentant ; le soleil est à droite : le flanc droit est éclairé
    xr = pk["x"] + (fbm1(yy * 0.05, 3, pk["g"] + 9) - 0.5) * pk["h"] * 0.5 * np.minimum(1, prof * 1.6)
    eclaire = xx > xr
    k = np.where(eclaire, -0.8, 0.8)
    stries = fbm2((xx + (yy - sY) * k) * 0.1, yy * 0.016, 3, pk["g"] + 1)
    v = np.where(eclaire, 0.66, 0.24) + (stries - 0.5) * 0.5
    v = v + np.where(eclaire & (xx - xr < 1.5), 0.18, 0) - np.where(~eclaire & (xr - xx < 1.0), 0.12, 0)
    v = v + np.where(yy - tt < 1, np.where(eclaire, 0.18, 0.1), 0)
    # le flanc droit, face au soleil, prend un peu plus de lumière près du col
    v = v + np.where(eclaire, 0.12 * np.clip(1 - np.abs(xx - SOLEIL_X) / 147, 0, 1), 0)
    ligne_neige = sY + pk["h"] * (0.3 + 0.12 * fbm1(xx * 0.035, 2, pk["g"] + 3))
    doigts = np.maximum(0, stries - 0.56) * pk["h"] * 1.1
    neige = (pk["h"] > 66) & (yy < ligne_neige + doigts) & ~((stries < 0.34) & (yy - tt > 2))
    roc, nei = (ROC_LOIN, NEIGE_LOIN) if pk["loin"] else (ROC, NEIGE)
    xi, yi = xx + 4096, yy + 4096
    col = roc[choisir(len(roc), v, xi, yi)]
    coln = nei[choisir(len(nei), v + 0.1, xi, yi)]
    col = np.where(neige[..., None], coln, col)
    # brume au pied, par paliers tramés, plus chaude près du soleil
    brume = mix(BRUME, BRUME_CHAUDE, np.clip(1 - np.abs(xx - SOLEIL_X) / 173, 0, 1)[..., None])
    hb = np.clip((yy - (pk["base"] - (47 if pk["loin"] else 40))) / 53, 0, 1)
    pas = np.floor(hb * 4 + bayer(xi, yi) - 0.5) / 4
    k = np.clip(pas, 0, 0.94)[..., None] + (0.18 if pk["loin"] else 0)
    col = mix(col, brume, np.clip(k, 0, 0.94))
    FOND.peint(x0, ytop, m, col)


# ================================================================ sapins
def sapin(cx, haut, base, lbase, graine, etages=None):
    """Silhouette de sapin (étages en dents de scie, bords irréguliers). Rend (x0, y0, masque, ombres)."""
    r = rgen(graine)
    h = max(base - haut, 1)
    n = etages or max(3, int(h / 12))
    dec = r.random()
    x0 = int(cx - lbase / 2) - 4
    w = int(lbase) + 10
    y0 = int(haut) - 3
    m = np.zeros((int(base) - y0 + 1, w), bool)
    om = np.zeros_like(m)
    jg = jd = 0
    for y in range(int(haut), int(base)):
        t = (y - haut) / h
        env = lbase / 2 * (0.06 + 0.94 * t ** 0.85)
        p = (t * n + dec) % 1.0
        demi = env * (0.38 + 0.62 * p ** 0.7)
        jg = int(np.clip(jg + r.integers(-1, 2), -1, 1))
        jd = int(np.clip(jd + r.integers(-1, 2), -1, 1))
        a = int(round(cx - demi + jg * (t > 0.12))) - x0
        b = int(round(cx + demi + jd * (t > 0.12))) - x0
        m[y - y0, max(a, 0):max(min(b + 1, w), 0)] = True
        if p < 0.22 and t > 0.08:
            lo = int(round(cx - demi * (0.75 - p * 2))) - x0
            hi = int(round(cx + demi * (0.75 - p * 2))) - x0
            om[y - y0, max(lo, 0):max(min(hi, w), 0)] = True
    m[0:3, int(round(cx)) - x0] = True
    return x0, y0, m, om & m


def rangee(plan, x0, x1, base, hmin, hmax, pas, graine, couleur, brume=None, hbrume=0, corps=0,
           large=(0.42, 0.55), lisere=None, ombre=None, eviter=None):
    """Rangée de sapins serrés ; une butte sous chaque pied (pas de ciel entre les arbres) ; le bas se perd dans
    la brume (hbrume px, limite en marches) ; liseré du côté du soleil ; ombre sous les étages."""
    r = rgen(graine)
    x = x0
    while x < x1:
        h = int(r.integers(hmin, hmax))
        lb = int(h * r.uniform(*large))
        b = base + int(r.integers(-2, 3))
        if eviter and eviter[0] < x < eviter[1]:
            x += int(r.integers(*pas))
            continue
        coul = couleur(x) if callable(couleur) else couleur
        sx, sy, m, om = sapin(x, b - h, b + 2, lb, int(r.integers(1e9)))
        if corps:
            hh, ww = m.shape
            yy, xx = np.mgrid[sy:sy + hh, sx:sx + ww]
            demi = lb * 0.45
            dxs = np.abs(xx - x) / demi
            m = m | ((dxs < 1) & (yy >= b - corps * np.clip(1 - dxs, 0, 1) ** 0.8 + 3))
            # prolonger la butte jusqu'au bas du masque
        hh, ww = m.shape
        yy, xx = np.mgrid[sy:sy + hh, sx:sx + ww]
        col = np.empty((hh, ww, 3), np.uint8)
        col[:] = coul
        if ombre is not None:
            col[om] = ombre
        if lisere is not None:
            haut, _, _, droite = bords(m)
            bord = (droite | (haut & (xx > x))) & (yy < b - h * 0.25)
            col[bord] = lisere
        if brume is not None:
            lim = b - hbrume + np.round(1.5 * np.sin(xx / 6.0)).astype(int)
            col[yy >= lim] = brume
        plan.peint(sx, sy, m, col)
        x += int(r.integers(*pas))


def bande_brume(plan, y, h, couleur, graine, x0=-M, x1=W + M, tramee=True):
    """Nappe de brume : bande au bord haut ondulé ; une rangée tramée au-dessus."""
    xs = np.arange(x0, x1)
    haut = y + np.round(2 * np.sin(xs / 17.0 + graine) + 4 * fbm1(xs * 0.07, 2, graine)).astype(int)
    bout = np.minimum(xs - x0, x1 - 1 - xs)
    if x0 > -M or x1 < W + M:                       # nappe qui s'arrête dans l'image : bouts en biais
        haut = haut + np.round(np.clip(16 - bout, 0, None) * 0.6).astype(int)
    yy, xx = np.mgrid[y - 12:y + h, x0:x1]
    m = yy >= haut[None, :]
    if tramee:
        m |= (yy >= haut[None, :] - 2) & ((xx + yy) % 2 == 0)
    plan.peint(x0, y - 12, m, couleur)


# ================================================================ 3. milieu : la gorge, la cascade, les sapins
CASC_X, CASC_Y, CASC_W, CASC_H = 519, 202, 8, 92    # elle tombe jusqu'au fond de la gorge (sous le sol)


def falaise():
    """La paroi de la gorge, à droite : un plateau boisé, une falaise en strates, la cascade qui tombe du rebord."""
    x0, x1 = 427, W + M
    xs = np.arange(x0, x1)
    haut = 200 + np.round(4 * fbm1(xs * 0.045, 3, 40) - 2 + 3 * np.sin(xs / 27.0)).astype(int)
    haut = haut + np.maximum(0, 467 - xs) * 0.9
    haut = np.round(haut).astype(int)
    # rebord de gauche en biais (la paroi s'arrête en éboulis)
    y0, y1 = 187, 293
    yy, xx = np.mgrid[y0:y1, x0:x1]
    m = yy >= haut[None, :] - x0 * 0
    bordg = 441 + np.floor((yy - 197) / 13) * 6 + (bruit1(yy * 0.3, 41) - 0.5) * 3 + bruit1(np.floor((yy - 197) / 13), 47) * 7
    m &= xx >= bordg
    # colonnes de roche (cellules hautes et étroites), chacune éclairée sur sa face droite (le soleil)
    bdx, bdy, d1, d2, cid = voronoi(xx, yy, 10.0, 2.4, 42)
    v = 0.36 + bdx / 10.0 * 0.55 - bdy / 24.0 * 0.15 + (cid - 0.5) * 0.18
    v = np.where(d2 - d1 < 1.0, 0.04, v)
    v = v + np.clip((xx - 467) / 200, 0, 1) * 0.1 + (fbm2(xx * 0.07, yy * 0.07, 2, 43) - 0.5) * 0.12
    col = FALAISE[choisir(len(FALAISE), v, xx + 4096, yy + 4096)]
    # mousse sur le dessus, qui coule un peu dans les creux
    mousse = yy < haut[None, :] + 3 + np.round(fbm1(xx * 0.12, 2, 45) * 5).astype(int)
    vm = 0.55 - (yy - haut[None, :]) / 8 + (bruit2(xx * 0.4, yy * 0.4, 46) - 0.5) * 0.25
    colm = MOUSSE_MI[choisir(len(MOUSSE_MI), vm, xx + 4096, yy + 4096)]
    col = np.where(mousse[..., None], colm, col)
    haut_m, _, _, _ = bords(m)
    col[haut_m] = mix(LISERE_ROSE, MOUSSE_MI[4], 0.4)
    # le bas se perd dans la brume de la gorge
    hb = np.clip((yy - 248) / 33, 0, 1)
    pas = np.floor(hb * 4 + bayer(xx + 4096, yy + 4096) - 0.5) / 4
    col = mix(col, hx("#8d78aa"), np.clip(pas, 0, 0.9)[..., None])
    MILIEU.peint(x0, y0, m, col)
    # creux sombre derrière la cascade
    ym, xm = np.mgrid[CASC_Y - 2:CASC_Y + int(CASC_H * 0.45), CASC_X - 3:CASC_X + CASC_W + 3]
    creux = (xm >= CASC_X - 2 + (ym % 4 == 0)) & (xm < CASC_X + CASC_W + 2) & (ym >= haut[CASC_X + 4 - x0] + 2)
    MILIEU.peint(CASC_X - 3, CASC_Y - 2, creux, FALAISE[0])
    return haut, x0


def voronoi(xx, yy, cel, aplat, graine):
    """Cellules de Voronoï : écart au germe le plus proche (dx, dy), distances au premier et au second, identifiant."""
    xx = np.asarray(xx, float)
    yy = np.asarray(yy, float)
    cy = cel * aplat
    gx, gy = np.floor(xx / cel), np.floor(yy / cy)
    best = np.full(xx.shape, 1e9)
    second = np.full(xx.shape, 1e9)
    bdx = np.zeros(xx.shape)
    bdy = np.zeros(xx.shape)
    bid = np.zeros(xx.shape)
    for j in (-1, 0, 1):
        for i in (-1, 0, 1):
            ccx, ccy = gx + i, gy + j
            px = (ccx + 0.15 + ih(ccx, ccy, graine) * 0.7) * cel
            py = (ccy + 0.15 + ih(ccx, ccy, graine + 1) * 0.7) * cy
            d = (xx - px) ** 2 + ((yy - py) / aplat) ** 2
            plus = d < best
            second = np.where(plus, best, np.minimum(second, d))
            bdx = np.where(plus, xx - px, bdx)
            bdy = np.where(plus, yy - py, bdy)
            bid = np.where(plus, ih(ccx, ccy, graine + 2), bid)
            best = np.where(plus, d, best)
    return bdx, bdy, np.sqrt(best), np.sqrt(second), bid


def cascade_images(n=8):
    """La cascade : filets verticaux qui descendent (motif périodique : n images pour une boucle), écume en bas."""
    w, h = CASC_W, CASC_H
    images = []
    r = rgen(60)
    filets = r.uniform(0, 1, w)
    for f in range(n):
        img = np.zeros((h, w, 4), np.uint8)
        yy, xx = np.mgrid[0:h, 0:w]
        dec = f * (24 / n)
        phase = (yy - dec) / 24.0
        v = 0.42 + 0.22 * np.sin((phase + filets[xx] * 3) * 2 * math.pi) + (bruit2(xx * 0.9, (yy - dec) * 0.16, 61) - 0.5) * 0.4
        bordc = (xx == 0) | (xx == w - 1)
        v = v - bordc * 0.3 + (xx == w // 2) * 0.08
        # haut : l'eau bascule du rebord, plus claire
        v = v + (yy < 3) * 0.25
        col = CASCADE[choisir(len(CASCADE), v, xx, yy + f * 3)]
        img[..., :3] = col
        img[..., 3] = 255
        # écume en bas, tramée vers la brume
        # le pied de la chute se fond dans la brume de la gorge : la couleur glisse vers la brume, par paliers
        k = np.clip((yy - (h - 50)) / 50, 0, 1)       # long dégradé : elle se perd dans la brume du fond
        pas = np.floor(k * 4 + bayer(xx + f, yy + f * 2) - 0.25) / 4
        img[..., :3] = mix(img[..., :3], hx("#8d78aa"), np.clip(pas, 0, 0.85)[..., None])
        images.append(img)
    return np.concatenate(images, axis=1)


def sapins_milieu(haut_falaise, x0f):
    # sapins sur le plateau de la falaise (petits : ils sont loin)
    r = rgen(70)
    for x in range(467, W + M, 6):
        if CASC_X - 9 < x < CASC_X + CASC_W + 7:
            continue
        h = int(r.integers(12, 27))
        b = haut_falaise[x - x0f] + 2
        sx, sy, m, om = sapin(x, b - h, b, int(h * r.uniform(0.42, 0.5)), int(r.integers(1e9)))
        col = np.empty(m.shape + (3,), np.uint8)
        col[:] = SAPIN_PROCHE[1]
        haut, _, _, droite = bords(m)
        col[droite | haut] = LISERE_ROSE
        MILIEU.peint(sx, sy, m, col)
    # rangée lointaine à gauche (devant les montagnes), puis rangées plus proches derrière la cabane
    rangee(MILIEU, -M, 440, 240, 33, 70, (6, 10), 71, SAPIN_PROCHE[0], hx("#8b77a8"), 9, corps=20,
           lisere=hx("#8e6a98"))
    bande_brume(MILIEU, 235, 20, hx("#8b77a8"), 72, x1=467)
    rangee(MILIEU, -M, 373, 261, 60, 117, (10, 16), 73, SAPIN_PROCHE[2], hx("#6d6596"), 12, corps=33,
           lisere=hx("#7a5f8e"), ombre=SAPIN_SOMBRE[0])
    rangee(MILIEU, 373, 460, 269, 40, 80, (9, 15), 74, SAPIN_PROCHE[1], hx("#6d6596"), 11, corps=27,
           lisere=hx("#8a6a96"), ombre=SAPIN_SOMBRE[0])
    bande_brume(MILIEU, 268, 8, hx("#6d6596"), 75, x0=373, x1=480, tramee=False)
    rangee(MILIEU, 287, 408, 292, 47, 87, (8, 13), 78, SAPIN_SOMBRE[1], None, 0, corps=33,
           large=(0.42, 0.52), lisere=hx("#5a4c74"), ombre=SAPIN_SOMBRE[2])
    rangee(MILIEU, -M, 300, 291, 100, 167, (13, 21), 76, SAPIN_SOMBRE[1], None, 0, corps=47,
           large=(0.4, 0.5), lisere=hx("#5a4c74"), ombre=SAPIN_SOMBRE[2])
    # derrière le rebord de droite : quelques sapins sombres devant la falaise
    rangee(MILIEU, 560, W + M, 287, 73, 127, (12, 19), 77, SAPIN_SOMBRE[0], None, 0, corps=40,
           large=(0.4, 0.5), lisere=hx("#6d5580"), ombre=SAPIN_SOMBRE[2])


# ================================================================ 4. premier plan
TRACE = [  # [x0, x1, y] : le sol où marche le héros
    [32, 236, SOL - 8],        # le perron (du grand tronc de gauche à la marche)
    [236, 600, SOL],           # le chemin, le pont, puis l'herbe jusqu'au grand tronc (au même niveau : plus de rebord)
]
DEPART = [179, SOL - 8]
RUISSEAU_X0, RUISSEAU_X1 = 408, 452


def sol_y(x):
    for a, b, y in TRACE:
        if a <= x < b:
            return y
    return SOL


PERRON_X0, PERRON_X1 = 26, 240


def sol_vis(x):
    """Hauteur du sol telle qu'on la peint (pas celle où l'on marche) : sous la terrasse sur pilotis, le sol est plus
    bas que les planches."""
    if PERRON_X0 <= x < PERRON_X1:
        return SOL + 2
    return sol_y(x)


def roches(plan, x0, y0, m, graine, cellule=14, ramp=PIERRE, mousse=0.0, lumiere=0.0, aplat=0.75):
    """Remplit le masque de pierres (cellules de Voronoï) éclairées d'en haut à droite, mousse sur le dessus."""
    h, w = m.shape
    yy, xx = np.mgrid[y0:y0 + h, x0:x0 + w].astype(float)
    cy = cellule * aplat
    gx, gy = np.floor(xx / cellule), np.floor(yy / cy)
    best = np.full(m.shape, 1e9)
    second = np.full(m.shape, 1e9)
    bdx = np.zeros(m.shape)
    bdy = np.zeros(m.shape)
    bid = np.zeros(m.shape)
    for j in (-1, 0, 1):
        for i in (-1, 0, 1):
            cx, cyy = gx + i, gy + j
            px = (cx + 0.15 + ih(cx, cyy, graine) * 0.7) * cellule
            py = (cyy + 0.15 + ih(cx, cyy, graine + 1) * 0.7) * cy
            d = (xx - px) ** 2 + ((yy - py) / aplat) ** 2
            plus = d < best
            second = np.where(plus, best, np.minimum(second, d))
            bdx = np.where(plus, xx - px, bdx)
            bdy = np.where(plus, yy - py, bdy)
            bid = np.where(plus, ih(cx, cyy, graine + 2), bid)
            best = np.where(plus, d, best)
    d1, d2 = np.sqrt(best), np.sqrt(second)
    v = 0.5 + lumiere + bdx / cellule * 0.5 - bdy / cy * 0.55 + (bid - 0.5) * 0.25
    joint = (d2 - d1) < 1.2
    v = np.where(joint, 0.05, v)
    col = ramp[choisir(len(ramp), v, xx.astype(int) + 4096, yy.astype(int) + 4096)]
    if mousse > 0:
        dessus = (bdy < -cy * (0.55 - mousse)) & ~joint
        vm = 0.5 + bdx / cellule * 0.5 - bdy / cy * 0.3 + lumiere
        colm = MOUSSE[choisir(len(MOUSSE), vm, xx.astype(int) + 4096, yy.astype(int) + 4096)]
        col = np.where(dessus[..., None], colm, col)
    plan.peint(x0, y0, m, col)


def tranche_terre(x0, y0, m, lit, graine=81):
    """La tranche du sol : de la terre sombre en strates douces, qui s'enfonce dans l'ombre vers le bas, quelques
    grosses pierres prises dedans (rares, moussues sur le dessus), des racines, l'herbe qui retombe du bord."""
    h, w = m.shape
    yy, xx = np.mgrid[y0:y0 + h, x0:x0 + w]
    p = (yy - lit) / 46.0
    strate = fbm2(xx * 0.04, yy * 0.3, 3, graine)
    v = 0.62 - p * 0.55 + (strate - 0.5) * 0.25 + (bruit2(xx * 0.4, yy * 0.4, graine + 1) - 0.5) * 0.06
    col = TERRE[choisir(len(TERRE), v, xx + 4096, yy + 4096)]
    PREMIER.peint(x0, y0, m, col)
    # grosses pierres, rares : cellules de Voronoï dont seules quelques-unes deviennent des pierres
    cel = 36.0
    gx, gy = np.floor(xx / cel), np.floor(yy / (cel * 0.7))
    pierre = np.zeros(m.shape, bool)
    vp = np.zeros(m.shape)
    for j in (-1, 0, 1):
        for i in (-1, 0, 1):
            cx, cy = gx + i, gy + j
            garde = ih(cx, cy, graine + 3) > 0.66
            px = (cx + 0.2 + ih(cx, cy, graine + 4) * 0.6) * cel
            py = (cy + 0.2 + ih(cx, cy, graine + 5) * 0.6) * cel * 0.7
            R = cel * (0.16 + 0.3 * ih(cx, cy, graine + 6) ** 2)
            ang = np.arctan2(yy - py, xx - px)
            bord = R * (0.85 + 0.2 * bruit1((ang + math.pi) * 1.6, int(graine + 7)))
            d = np.hypot(xx - px, (yy - py) * 1.35)
            dedans = garde & (d < bord)
            vv = 0.55 + (xx - px) / R * 0.35 - (yy - py) / R * 0.5
            vv = np.where(d > bord - 1.2, vv - 0.3, vv)
            vp = np.where(dedans & ~pierre, vv, vp)
            pierre |= dedans
    pierre &= m & (yy > lit + 4)
    fondu = np.clip(1 - (yy - lit) / 70, 0.25, 1)
    colp = PIERRE[choisir(len(PIERRE), (vp - 0.15) * fondu + 0.05, xx + 4096, yy + 4096)]
    haut_p, _, _, _ = bords(pierre)
    mo = pierre & (haut_p | decale(haut_p, 1) | (decale(haut_p, 2) & (bruit1(xx * 0.5, graine) > 0.4)))
    colp[mo] = MOUSSE[choisir(len(MOUSSE), np.full(mo.shape, 0.55) * fondu, xx + 4096, yy + 4096)][mo]
    PREMIER.peint(x0, y0, pierre, colp)
    # racines : quelques traits courbes qui sortent de la terre sous le bord
    r = rgen(graine + 8)
    rac = np.zeros(m.shape, bool)
    for _ in range(14):
        xa = r.uniform(x0, x0 + w)
        ya = lit[0, min(max(int(xa) - x0, 0), w - 1)] + r.uniform(2, 8)
        L = r.uniform(10, 26)
        a = r.uniform(0.6, 1.4) * (1 if r.random() < 0.5 else -1)
        pts = [(xa, ya)]
        for k in range(int(L)):
            xa += math.sin(a) * 0.9
            ya += math.cos(abs(a)) * 0.9
            a += r.uniform(-0.15, 0.15)
            pts.append((xa, ya))
        for (xa_, ya_) in pts:
            xi, yi = int(xa_) - x0, int(ya_) - y0
            if 0 <= xi < w and 0 <= yi < h:
                rac[yi, xi] = True
    rac &= m & ~pierre
    colr = np.empty(m.shape + (3,), np.uint8)
    colr[:] = BOIS[1]
    colr[decale(rac, -1) & rac] = BOIS[2]
    PREMIER.peint(x0, y0, rac, colr)
    # l'herbe retombe du bord sur 2 à 7 px
    for x in range(x0, x0 + w):
        xi = x - x0
        if not m[:, xi].any() or ih(x, 1, graine + 9) < 0.35:
            continue
        L = int(2 + ih(x, 2, graine + 9) * 4)
        y = int(lit[0, xi])
        PREMIER.rect(x, y, 1, L, HERBE[2] if ih(x, 3, graine) < 0.6 else HERBE[3])


def sol():
    """Le sol : un dessus d'herbe (on le voit un peu d'en haut), puis la tranche de terre et de pierre."""
    x0, x1 = -M, W + M
    xs = np.arange(x0, x1)
    dessus = np.array([sol_vis(x) for x in xs])
    # le dessus de l'herbe est 3 px au-dessus des pieds : les pieds s'enfoncent un peu
    y0 = SOL - 30
    yy, xx = np.mgrid[y0:H, x0:x1]
    surf = dessus[None, :]
    lit = surf + 10 + np.round(2 * np.sin(xx / 13.0) + 3 * fbm1(xx * 0.09, 2, 80)).astype(int)
    # tranche : terre et pierres moussues
    tranche = yy >= lit
    eau = (xx >= RUISSEAU_X0) & (xx < RUISSEAU_X1)
    tranche &= ~eau
    tranche_terre(x0, y0, tranche, lit)
    # l'herbe déborde du bord et pend sur la tranche : un rideau qui descend de 1 à 6 px, des langues plus
    # longues (5 à 13 px) par endroits, une frange de brins au bout ; même texture d'un bout à l'autre
    pend = 1 + 4 * fbm1(xs * 0.05, 3, 87)
    r = rgen(88)
    langues = []
    x = x0 + int(r.integers(0, 12))
    while x < x1:
        wl, L = int(r.integers(5, 13)), float(r.uniform(4, 11))
        u = (xs - (x + wl / 2)) / (wl / 2)
        pend = pend + np.where(np.abs(u) < 1, L * (1 - np.abs(u)) ** 1.4, 0)
        langues.append((x + wl // 2, L))
        x += wl + int(r.integers(9, 30))
    frange = np.where(ih(xs, 7, 89) > 0.5, 1 + (ih(xs, 8, 89) * 3).astype(int), 0)
    bas = lit[0] + np.round(pend).astype(int) + frange      # bas du rideau, par colonne
    BAS = bas[None, :]
    herbe = (yy >= surf - 3) & (yy < BAS) & ~eau
    p = (yy - (surf - 3)) / np.maximum(BAS - surf + 3, 1)
    v = 0.8 - p * 0.5 + (bruit2(xx * 0.3, yy * 0.7, 82) - 0.5) * 0.2
    v = v + np.where(np.abs(yy - lit) <= 1, 0.07, 0)     # le bourrelet où l'herbe passe le bord
    v = v + np.clip((xx - 347) / 333, 0, 1) * 0.1        # plus de lumière vers le soleil
    v = v - ((xx >= PERRON_X0) & (xx < PERRON_X1)) * 0.22  # dans l'ombre de la terrasse
    colh = HERBE[choisir(len(HERBE), v, xx + 4096, yy + 4096)]
    PREMIER.peint(x0, y0, herbe, colh)
    # quelques lianes qui pendent du bout des plus longues langues (une feuille tous les 3 px, en alternance)
    r = rgen(90)
    for (xl, L) in langues:
        i = xl - x0
        if L < 9 or not (0 <= i < len(xs)) or eau[0, i] or RUISSEAU_X0 - 26 <= xl < RUISSEAU_X1 + 26:
            continue
        if r.random() < 0.45:
            continue
        y = int(bas[i]) - 1
        n = int(r.integers(6, 17))
        for k in range(n):
            PREMIER.pixel(xl, y + k, HERBE[3] if k < n * 0.6 else HERBE[2])
            if k % 3 == 2:
                PREMIER.pixel(xl + (1 if (k // 3) % 2 else -1), y + k, HERBE[4] if k < n * 0.6 else HERBE[3])
    # brins qui dépassent (1 à 4 px), clairs du côté du soleil
    r = rgen(83)
    for x in range(x0, x1):
        if RUISSEAU_X0 - 2 <= x < RUISSEAU_X1 + 2:
            continue
        if r.random() < 0.4:
            L = int(r.integers(1, 4))
            y = sol_vis(x) - 3
            c = HERBE[5] if r.random() < 0.6 else HERBE[6]
            if PERRON_X0 <= x < PERRON_X1:
                c = HERBE[3]
            if x > 347 and r.random() < 0.25:
                c = mix(HERBE[7], HERBE_SOLEIL, 0.5)
            PREMIER.rect(x, y - L, 1, L, c)
    # le chemin : de la marche du perron au pont, et après le pont jusqu'au rebord
    for a, b in [(244, RUISSEAU_X0 - 4), (RUISSEAU_X1 + 4, 512)]:
        xs2 = np.arange(a, b)
        yy2, xx2 = np.mgrid[SOL - 2:SOL + 12, a:b]
        large = 5 + 2 * np.sin(xx2 / 23.0) + 2 * bruit1(xx2 * 0.12, 84)
        bout = np.minimum(xx2 - a, b - xx2)
        m = (yy2 - (SOL - 2) < large) & (bout > (yy2 - SOL + 2) * 0.8)
        m &= bruit2(xx2 * 0.4, yy2 * 0.7, 85) > 0.25
        v = 0.65 - (yy2 - SOL) / 14 + (bruit2(xx2 * 0.5, yy2, 86) - 0.5) * 0.2
        PREMIER.peint(a, SOL - 2, m, CHEMIN[choisir(len(CHEMIN), v, xx2 + 4096, yy2 + 4096)])
    return dessus


def ruisseau_lit():
    """Le lit du ruisseau sous le pont : berges de pierre, fond sombre (l'eau est une bande animée par-dessus)."""
    x0, x1 = RUISSEAU_X0 - 14, RUISSEAU_X1 + 14
    yy, xx = np.mgrid[SOL - 4:H, x0:x1]
    milieu = (RUISSEAU_X0 + RUISSEAU_X1) / 2
    demi = (RUISSEAU_X1 - RUISSEAU_X0) / 2 - 5 + (yy - SOL) * 0.1 + 2 * np.sin(yy / 7.0)
    eau = np.abs(xx - milieu) < demi
    berge = ~eau & (np.abs(xx - milieu) < demi + 11)
    roches(PREMIER, x0, SOL - 4, berge & (yy >= SOL + 2), 90, cellule=9, ramp=PIERRE, mousse=0.3)
    fond = mix(TERRE[2], hx("#09080d"), np.floor(np.clip((yy - SOL) / 46, 0, 1) * 5)[..., None] / 5)
    PREMIER.peint(x0, SOL - 4, eau & (yy >= SOL - 2), fond)
    return demi


RUIS_Y = SOL + 5
RUIS_W = 30


def ruisseau_images(n=8):
    """Sous le pont, une fente dans la roche : le ruisseau en sort sous le tablier et tombe dans l'ombre de la
    gorge, en un filet qui s'élargit et se perd dans le noir (quelques embruns). Motif périodique : n images."""
    w = RUIS_W
    h = H - RUIS_Y
    cx = w / 2
    images = []
    for f in range(n):
        img = np.zeros((h, w, 4), np.uint8)
        yy, xx = np.mgrid[0:h, 0:w]
        t = yy / h
        demi = 4 + t * 5 + 1.0 * np.sin(yy / 5.0 + 1.3)
        u = (xx + 0.5 - cx) / demi
        eau = np.abs(u) < 1
        dec = f * 4                    # 32 px de motif pour 8 images
        filet = np.sin(xx * 1.3 + bruit1(xx * 0.4, 95) * 5) * 0.22
        v = 0.6 + filet + (bruit2(xx * 0.6, (yy - dec) * 0.09, 96) - 0.5) * 0.6 - np.abs(u) * 0.3
        v = v - t * 0.55                  # elle s'enfonce dans l'ombre
        v = v + (yy < 3) * 0.3            # elle bascule sous le tablier, prise par la lumière
        col = CASCADE[choisir(len(CASCADE), v, xx, yy)]
        col = mix(col, TERRE[0], np.clip((t - 0.45) * 1.6, 0, 0.85)[..., None])
        a = eau & ~((t > 0.7) & (bayer(xx + f, yy + dec) < (t - 0.7) * 2.2))
        # embruns au pied du filet : quelques pixels clairs qui tombent
        r = rgen(97)
        for k in range(12):
            x0 = cx + r.normal(0, 5)
            y0 = (r.uniform(0.25, 1.0) * h + f * 6 + k * 3) % h
            if 0 <= int(x0) < w and t[int(y0), 0] > 0.3:
                col[int(y0), int(x0)] = CASCADE[2] if t[int(y0), 0] < 0.6 else CASCADE[1]
                a[int(y0), int(x0)] = True
        img[..., :3] = col
        img[a, 3] = 255
        images.append(img)
    return np.concatenate(images, axis=1), int((RUISSEAU_X0 + RUISSEAU_X1) / 2 - w / 2)


def pont():
    """Petit pont de planches, posé au ras du chemin (sa planche du dessus est la ligne de marche)."""
    a, b = RUISSEAU_X0 - 10, RUISSEAU_X1 + 10
    # poutres d'appui sur les berges
    for x in (a + 2, b - 10):
        PREMIER.rect(x, SOL + 4, 8, 12, BOIS[1])
        PREMIER.rect(x + 6, SOL + 4, 2, 12, BOIS[3])
    # le tablier : planches de 6 px, joints sombres, liseré clair sur le dessus
    for x in range(a, b):
        k = (x - a) // 6
        PREMIER.rect(x, SOL - 1, 1, 6, BOIS[3 + (k % 2)] if (x - a) % 6 else BOIS[1])
    PREMIER.rect(a, SOL - 1, b - a, 1, BOIS[6])
    PREMIER.rect(a, SOL + 4, b - a, 2, BOIS[0])
    # garde-corps du côté du fond (derrière le héros)
    for x in (a + 2, (a + b) // 2, b - 4):
        PREMIER.rect(x, SOL - 26, 3, 25, BOIS[2])
        PREMIER.rect(x + 2, SOL - 26, 1, 25, BOIS[5])
    PREMIER.rect(a, SOL - 24, b - a, 3, BOIS[3])
    PREMIER.rect(a, SOL - 24, b - a, 1, BOIS[6])
    PREMIER.rect(a, SOL - 14, b - a, 2, BOIS[2])


def cabane():
    """La cabane du héros, à l'échelle du héros (55 px) : murs de rondins, toit de bardeaux couvert de mousse,
    cheminée de pierres, une fenêtre allumée, la porte (le héros part de devant), un perron de planches et sa marche."""
    gx0, gx1 = 50, 206           # murs
    pied = SOL - 8               # dessus du perron
    mur_haut = pied - 72         # huit rondins de 9 px
    # perron (tablier) : du grand tronc à la marche
    for x in range(26, 240):
        k = (x - 26) // 7
        PREMIER.rect(x, pied, 1, 5, BOIS[3 + (k % 2)] if (x - 26) % 7 else BOIS[1])
    PREMIER.rect(26, pied, 214, 1, BOIS[6])
    PREMIER.rect(26, pied + 5, 214, 3, BOIS[0])
    for x in (44, 140, 232):
        PREMIER.rect(x, pied + 8, 5, 10, BOIS[1])
    # la marche, de 236 à 244
    PREMIER.rect(236, SOL - 4, 9, 4, BOIS[4])
    PREMIER.rect(236, SOL - 4, 9, 1, BOIS[6])
    PREMIER.rect(244, SOL - 4, 1, 4, BOIS[2])
    # murs : rondins horizontaux, chacun éclairé en haut, ombre en bas ; bout des rondins aux coins
    yy, xx = np.mgrid[mur_haut:pied, gx0:gx1]
    rond = (yy - mur_haut) % 9
    v = 0.52 - np.abs(rond - 3.5) / 9 + (bruit2(xx * 0.12, yy * 0.9, 100) - 0.5) * 0.18
    v = v + (xx - gx0) / (gx1 - gx0) * 0.16           # le soleil vient de droite
    v = np.where(rond == 8, 0.02, v)
    col = BOIS[choisir(len(BOIS), v, xx + 4096, yy + 4096, 0.2)]
    PREMIER.peint(gx0, mur_haut, np.ones(yy.shape, bool), col)
    for xc in (gx0 - 4, gx1 - 4):
        for y in range(mur_haut, pied, 9):
            yy2, xx2 = np.mgrid[0:9, 0:9]
            m = (xx2 - 4) ** 2 + (yy2 - 4) ** 2 <= 17
            v2 = 0.6 + (xx2 - 4) / 10 - (yy2 - 4) / 10
            v2 = np.where(((xx2 - 4) ** 2 + (yy2 - 4) ** 2) <= 4, 0.35, v2)
            peindre_rampe(PREMIER, xc, y, m, BOIS, v2, 0.2)
    # porte (le héros, 55 px, y passe juste)
    px0, px1, py0 = 166, 192, pied - 58
    PREMIER.rect(px0 - 3, py0 - 3, px1 - px0 + 6, pied - py0 + 3, BOIS[1])
    yy, xx = np.mgrid[py0:pied, px0:px1]
    v = 0.42 - ((xx - px0) % 7 == 0) * 0.25 + (bruit2(xx * 0.3, yy * 0.1, 101) - 0.5) * 0.15
    PREMIER.peint(px0, py0, np.ones(yy.shape, bool), BOIS[choisir(len(BOIS), v, xx + 4096, yy + 4096, 0.2)])
    PREMIER.rect(px1 - 6, py0 + 30, 2, 2, hx("#c99a5a"))
    PREMIER.rect(px0 - 3, py0 - 3, px1 - px0 + 6, 2, BOIS[5])
    # fenêtre allumée (croisillon, rebord), à gauche de la porte
    fen = (76, pied - 52, 28, 24)
    fx, fy, fw, fh = fen
    PREMIER.rect(fx - 3, fy - 3, fw + 6, fh + 6, BOIS[1])
    yy, xx = np.mgrid[fy:fy + fh, fx:fx + fw]
    dc = np.hypot((xx - fx - fw * 0.5) / fw, (yy - fy - fh * 0.62) / fh)
    PREMIER.peint(fx, fy, np.ones(yy.shape, bool), VITRE[choisir(len(VITRE), 0.95 - dc * 0.9, xx + 4096, yy + 4096, 0.2)])
    PREMIER.rect(fx + fw // 2 - 1, fy, 2, fh, BOIS[1])
    PREMIER.rect(fx, fy + fh // 2 - 1, fw, 2, BOIS[1])
    PREMIER.rect(fx - 4, fy + fh + 2, fw + 8, 3, BOIS[4])
    PREMIER.rect(fx - 4, fy + fh + 2, fw + 8, 1, BOIS[6])
    # toit : grand pignon, bardeaux en rangées décalées, mousse épaisse, rive éclairée par l'aube à droite
    tx0, tx1, sommet_x, sommet_y, bas_y = 30, 226, 128, 150, mur_haut + 6
    yy, xx = np.mgrid[sommet_y - 6:bas_y + 4, tx0 - 4:tx1 + 4]
    pente = (bas_y - sommet_y) / (sommet_x - tx0)
    pente_d = (bas_y - sommet_y) / (tx1 - sommet_x)
    lim = np.where(xx < sommet_x, sommet_y + (sommet_x - xx) * pente, sommet_y + (xx - sommet_x) * pente_d)
    lim = np.round(lim)
    toit = (yy >= lim) & (yy < bas_y) & (xx >= tx0) & (xx < tx1)
    rang_ = (yy - sommet_y) // 7
    bard = ((xx + rang_ * 5) % 10 == 0) | ((yy - sommet_y) % 7 == 0)
    v = 0.45 + (bruit2(xx * 0.2, yy * 0.4, 103) - 0.5) * 0.2 - bard * 0.25 + np.where(xx > sommet_x, 0.15, -0.05)
    col = ARDOISE[choisir(len(ARDOISE), v, xx + 4096, yy + 4096, 0.2)]
    mousse = fbm2(xx * 0.05, yy * 0.09, 3, 104) + (bas_y - yy) / 140 > 0.5
    mousse |= (yy - lim < 4 + 2 * bruit1(xx * 0.25, 108))      # la mousse épaisse le long des rives
    vm = 0.5 + (bruit2(xx * 0.3, yy * 0.3, 105) - 0.5) * 0.3 + np.where(xx > sommet_x, 0.18, -0.05)
    haut_m, _, _, _ = bords(mousse & toit)
    vm = vm + haut_m * 0.35
    colm = CHAUME[choisir(len(CHAUME), vm, xx + 4096, yy + 4096, 0.2)]
    col = np.where((mousse & toit)[..., None], colm, col)
    haut_t, bas_t, _, _ = bords(toit)
    col[haut_t & (xx > sommet_x)] = mix(CHAUME[5], LISERE_ROSE, 0.5)
    col[haut_t & (xx <= sommet_x)] = CHAUME[3]
    col[bas_t | decale(bas_t, -1)] = BOIS[0]
    PREMIER.peint(tx0 - 4, sommet_y - 6, toit, col)
    # pignon : petite lucarne ronde éclairée
    lux, luy = sommet_x, sommet_y + 34
    # texture par-dessus la mousse : coussinets en relief (dessus clair, dessous ombré), touffes d'herbe, quelques
    # fleurs pâles ; plus clair sur le versant du soleil ; jamais sur la cheminée ni la lucarne
    def rive(x):
        return int(round(sommet_y + abs(sommet_x - x) * (pente if x < sommet_x else pente_d)))
    r = rgen(110)
    for _ in range(95):
        x = int(r.uniform(tx0 + 4, tx1 - 6))
        if rive(x) + 4 >= bas_y - 4:
            continue
        y = int(r.uniform(rive(x) + 4, bas_y - 4))
        if 50 <= x <= 78 or (abs(x - lux) < 11 and abs(y - luy) < 11):
            continue
        cl = 1 if x > sommet_x else 0
        t = r.random()
        if t < 0.55:          # coussinet de mousse
            w = int(r.integers(5, 11))
            PREMIER.rect(x + 2, y - 1, w - 4, 1, CHAUME[4 + cl])
            PREMIER.rect(x + 1, y, w - 2, 1, CHAUME[4 + cl])
            PREMIER.rect(x, y + 1, w, 1, CHAUME[3 + cl])
            PREMIER.rect(x + 1, y + 2, w - 2, 1, CHAUME[2])
            PREMIER.rect(x + w - 3, y - 1, 1, 2, CHAUME[5] if cl else mix(CHAUME[5], CHAUME[4], 0.5))
        elif t < 0.9:         # touffe : 2 à 4 brins, pointe claire
            for k in range(int(r.integers(2, 5))):
                L = int(r.integers(3, 7))
                PREMIER.rect(x + k, y - L + 1, 1, L, CHAUME[3 + cl])
                PREMIER.pixel(x + k, y - L + 1, CHAUME[5] if cl else CHAUME[4])
        else:                 # petite fleur pâle
            PREMIER.pixel(x, y, hx("#d9c79c") if cl else hx("#a99a86"))
            PREMIER.pixel(x, y + 1, CHAUME[2])
    # des brins dépassent de la rive : la pente du pignon n'est plus une ligne droite
    x = tx0 + 2
    while x < tx1 - 3:
        if not (50 <= x <= 78):
            for k in range(int(r.integers(1, 4))):
                L = int(r.integers(1, 4))
                PREMIER.rect(x + k, rive(x + k) - L, 1, L, mix(CHAUME[5], LISERE_ROSE, 0.4) if x > sommet_x else CHAUME[3])
        x += int(r.integers(5, 13))
    yy, xx = np.mgrid[luy - 8:luy + 8, lux - 8:lux + 8]
    rond = np.hypot(xx - lux + 0.5, yy - luy + 0.5)
    PREMIER.peint(lux - 8, luy - 8, rond < 7, BOIS[1])
    PREMIER.peint(lux - 8, luy - 8, rond < 4.6, VITRE[3])
    PREMIER.peint(lux - 8, luy - 8, (rond < 4.6) & ((xx == lux) | (yy == luy)), BOIS[1])
    # mousse qui pend du bord du toit
    r = rgen(106)
    for x in range(tx0, tx1):
        if r.random() < 0.25:
            PREMIER.rect(x, bas_y - 1, 1, int(r.integers(1, 5)), CHAUME[int(r.integers(1, 3))])
    # cheminée de pierres (devant le versant gauche), coiffe sombre
    cx0, cx1, cy0 = 56, 72, 140
    xs_c = np.arange(cx0, cx1)
    toit_c = np.round(sommet_y + (sommet_x - xs_c) * pente).astype(int)   # ligne du toit sous la cheminée
    yy, xx = np.mgrid[cy0:int(toit_c.max()) + 3, cx0:cx1]
    mc = yy < toit_c[None, :] + 2                     # elle s'enfonce de 2 px dans le toit, suivant la pente
    # assises de 4 px, pierres de 3 à 7 px, joints décalés d'une assise à l'autre ; face droite au soleil
    assise = (yy - cy0) // 4
    pid = np.zeros(yy.shape, int)
    joint_v = np.zeros(yy.shape, bool)
    for a in range(int(assise.max()) + 1):
        r = rgen(107 + a)
        x = cx0 - int(r.integers(0, 4))
        k = 0
        while x < cx1:
            L = int(r.integers(3, 8))
            sel = (assise == a) & (xx >= x) & (xx < x + L)
            pid[sel] = a * 10 + k
            joint_v |= (assise == a) & (xx == x + L - 1)
            x += L
            k += 1
    v = 0.48 + (xx - cx0) / (cx1 - cx0) * 0.3 + (ih(pid, 3, 109) - 0.5) * 0.2
    v = np.where((yy - cy0) % 4 == 0, v + 0.1, v)     # le dessus de chaque pierre prend la lumière
    v = np.where(((yy - cy0) % 4 == 3) | (joint_v & (xx < cx1 - 1)), 0.08, v)
    colc = MOELLON[choisir(len(MOELLON), v, xx + 4096, yy + 4096, 0.2)]
    # collier de mousse là où elle entre dans le toit
    col_m = (yy >= toit_c[None, :] - 2) & mc
    vm = 0.45 + (xx - cx0) / (cx1 - cx0) * 0.3 + (yy == toit_c[None, :] - 2) * 0.2
    colc = np.where(col_m[..., None], CHAUME[choisir(len(CHAUME), vm, xx + 4096, yy + 4096, 0.2)], colc)
    PREMIER.peint(cx0, cy0, mc, colc)
    PREMIER.rect(cx0 - 2, cy0 - 3, cx1 - cx0 + 4, 4, MOELLON[1])
    PREMIER.rect(cx0 - 2, cy0 - 3, cx1 - cx0 + 4, 1, MOELLON[4])
    # lanterne accrochée sous l'avant-toit, à droite de la porte
    lx, ly = 216, bas_y + 6
    PREMIER.rect(lx, bas_y, 1, 6, FER)
    PREMIER.rect(lx - 4, ly - 2, 9, 2, FER)
    PREMIER.rect(lx - 3, ly, 7, 9, FER)
    PREMIER.rect(lx - 2, ly + 1, 5, 7, VITRE[3])
    PREMIER.rect(lx - 1, ly + 3, 3, 3, VITRE[4])
    PREMIER.rect(lx - 4, ly + 9, 9, 2, FER)
    # tonneau entre la fenêtre et la porte
    yy, xx = np.mgrid[pied - 18:pied, 128:142]
    v = 0.5 + (xx - 135) / 16 - (np.abs(yy - (pied - 9)) / 28) - ((yy - pied + 18) % 6 == 0) * 0.3
    PREMIER.peint(128, pied - 18, np.ones(yy.shape, bool), BOIS[choisir(len(BOIS), v, xx + 4096, yy + 4096, 0.2)])
    return {"cheminee": ((cx0 + cx1) // 2, cy0 - 3), "fenetre": (fx + fw // 2, fy + fh // 2),
            "lanterne": (lx, ly + 5), "lucarne": (lux, luy)}


def reverbere(x, haut=SOL - 70):
    """Poteau de bois et sa lanterne, au bord du chemin, avant le pont."""
    PREMIER.rect(x - 2, haut, 5, SOL - haut + 2, BOIS[2])
    PREMIER.rect(x + 2, haut, 1, SOL - haut + 2, BOIS[5])
    PREMIER.rect(x - 2, haut, 18, 3, BOIS[2])
    PREMIER.rect(x - 2, haut, 18, 1, BOIS[5])
    lx, ly = x + 12, haut + 4
    PREMIER.rect(lx, haut + 3, 1, 4, FER)
    PREMIER.rect(lx - 4, ly + 3, 9, 2, FER)
    PREMIER.rect(lx - 3, ly + 5, 7, 10, FER)
    PREMIER.rect(lx - 2, ly + 6, 5, 8, VITRE[3])
    PREMIER.rect(lx - 1, ly + 8, 3, 4, VITRE[4])
    PREMIER.rect(lx - 4, ly + 15, 9, 2, FER)
    return lx, ly + 10


def rocher(plan, cx, cy, rx, ry, graine, ramp=PIERRE, mousse=True, lum=0.0):
    """Un rocher arrondi au bord découpé : éclairé en haut à droite, ombre propre en bas à gauche, quelques
    fissures, un coussin de mousse sur le dessus."""
    RX, RY = int(rx * 1.25) + 2, int(ry * 1.25) + 2
    yy, xx = np.mgrid[int(cy) - RY:int(cy) + RY + 1, int(cx) - RX:int(cx) + RX + 1]
    nx, ny = (xx - cx) / rx, (yy - cy) / ry
    ang = np.arctan2(ny, nx)
    bord = 0.86 + 0.16 * bruit1((ang + math.pi) * 2.2, graine) + 0.05 * bruit1((ang + math.pi) * 7, graine + 1)
    d = np.hypot(nx, ny)
    m = d <= bord
    facette = fbm2(xx * 0.12, yy * 0.18, 2, graine + 2)
    v = 0.5 + lum + nx * 0.28 - ny * 0.42 + (facette - 0.5) * 0.35
    v = np.where((d > bord - 0.12) & (nx - ny < 0.3), v - 0.22, v)
    fis = (np.abs(bruit1(xx * 0.25 + yy * 0.1, graine + 3) - 0.5) < 0.025) & (d < bord - 0.2)
    v = np.where(fis, 0.08, v)
    col = ramp[choisir(len(ramp), v, xx + 4096, yy + 4096)]
    if mousse:
        coussin = (ny < -0.35 + 0.25 * (bruit1(xx * 0.18, graine + 4) - 0.5) * 2) & m
        vm = 0.45 + lum + nx * 0.25 - (ny + 1) * 0.3 + (bruit2(xx * 0.35, yy * 0.35, graine + 5) - 0.5) * 0.4
        haut, _, _, _ = bords(m)
        vm = np.where(haut, vm + 0.25, vm)
        colm = MOUSSE[choisir(len(MOUSSE), vm, xx + 4096, yy + 4096)]
        col = np.where(coussin[..., None], colm, col)
    plan.peint(int(cx) - RX, int(cy) - RY, m, col)


def rebord_droit():
    """Après le pont, l'herbe continue au niveau du chemin jusqu'au grand tronc (le rebord surélevé et ses deux
    rochers sont retirés : la marche faisait une ligne artificielle)."""
    # herbe sur le dessus du rebord
    r = rgen(112)
    for x in range(508, W + M):
        y = sol_vis(x) - 3
        L = int(r.integers(1, 5)) if r.random() < 0.6 else 0
        if L:
            PREMIER.rect(x, y - L, 1, L, HERBE[5] if r.random() < 0.6 else mix(HERBE[7], HERBE_SOLEIL, 0.4))


def touffes(plan, x0, x1, ybas, n, graine, ramp=HERBE, hmin=4, hmax=12, lum=0.0):
    """Touffes d'herbes hautes en éventail (brins de 1 px), plus claires en haut, du côté du soleil."""
    r = rgen(graine)
    for _ in range(n):
        x = r.uniform(x0, x1)
        y = ybas(x) if callable(ybas) else ybas
        for k in range(int(r.integers(4, 9))):
            L = r.uniform(hmin, hmax)
            a = r.uniform(-0.6, 0.6)
            m = np.zeros((int(L) + 2, int(L) + 6), bool)
            ox, oy = int(x) - (int(L) + 6) // 2, int(y) - int(L) - 1
            segment(m, ox, oy, x, y, x + math.sin(a) * L, y - math.cos(a) * L)
            yy, xx = np.mgrid[oy:oy + m.shape[0], ox:ox + m.shape[1]]
            v = 0.25 + (y - yy) / L * 0.6 + lum + (a > 0) * 0.1
            peindre_rampe(plan, ox, oy, m, ramp, v, 0.2)


def fougere(plan, x, y, taille, sens, graine, ramp=FOUGERE, lum=0.0):
    """Fronde de fougère : une tige en arc, des folioles de chaque côté qui raccourcissent vers la pointe."""
    r = rgen(graine)
    L = taille
    pts = []
    for i in range(int(L)):
        t = i / L
        px = x + sens * (t * L * 0.75)
        py = y - math.sin(t * math.pi * 0.85) * L * 0.55 - t * L * 0.1
        pts.append((px, py, t))
    w = int(L * 1.3) + 10
    ox, oy = int(min(x, x + sens * L)) - 5, int(y - L * 0.8)
    m = np.zeros((int(L * 0.8) + 10, w), bool)
    for i, (px, py, t) in enumerate(pts):
        m[int(py) - oy, int(px) - ox] = True
        if i % 2 == 0 and t > 0.08:
            lf = (1 - t) * L * 0.22 + 1
            for c in (-1, 1):
                segment(m, ox, oy, px, py, px + sens * lf * 0.4, py + c * lf * 0.8 + lf * 0.3)
    yy, xx = np.mgrid[oy:oy + m.shape[0], ox:ox + m.shape[1]]
    haut, _, _, _ = bords(m)
    v = 0.45 + (y - yy) / L * 0.4 + lum + haut * 0.2 + (sens > 0) * 0.05
    peindre_rampe(plan, ox, oy, m, ramp, v, 0.2)


def lupin(plan, x, y, h, graine):
    """Lupin : une tige, un épi de fleurs violettes en cône, plus clair en haut et du côté du soleil."""
    r = rgen(graine)
    plan.rect(int(x), int(y - h * 0.45), 1, int(h * 0.45), FOUGERE[3])
    for k in range(int(h * 0.55)):
        yy = y - h * 0.45 - k
        demi = max(0, int((1 - k / (h * 0.55)) * 3.2 + (k % 2) * 0.6))
        for dx in range(-demi, demi + 1):
            v = 0.35 + k / (h * 0.55) * 0.5 + dx / 8 + r.uniform(-0.1, 0.1)
            plan.pixel(int(x + dx), int(yy), LUPIN[int(np.clip(v, 0, 0.999) * len(LUPIN))])
    for c in (-1, 1):
        plan.rect(int(x) + c * 2 - (c < 0), int(y - 4), 2, 1, FOUGERE[2])


def amanite(plan, x, y, taille, graine):
    """Champignon rouge à points blancs : pied pâle, chapeau en dôme, éclairé à droite."""
    r = rgen(graine)
    hp = int(taille * 0.9)
    yy, xx = np.mgrid[y - hp:y, x - 2:x + 3]
    m = np.ones(yy.shape, bool)
    peindre_rampe(plan, x - 2, y - hp, m, PIED, 0.4 + (xx - x) / 6)
    R = taille * 0.9
    yy, xx = np.mgrid[int(y - hp - R * 0.75):int(y - hp + 2), int(x - R - 1):int(x + R + 2)]
    d = ((xx - x) / R) ** 2 + ((yy - (y - hp + 1)) / (R * 0.75)) ** 2
    m = (d <= 1) & (yy <= y - hp + 1)
    v = 0.6 + (xx - x) / R * 0.3 - (yy - (y - hp)) / R * 0.2
    v = v - (yy >= y - hp) * 0.35
    ox, oy = int(x - R - 1), int(y - hp - R * 0.75)
    peindre_rampe(plan, ox, oy, m, AMANITE, v)
    for _ in range(int(taille * 0.7)):
        a = r.uniform(-2.6, -0.5)
        rr = r.uniform(0.3, 0.8)
        px, py = int(x + math.cos(a) * R * rr), int(y - hp + math.sin(a) * R * 0.7 * rr)
        plan.pixel(px, py, PIED[3])


def tronc(plan, x0, larg, y_haut, y_bas, graine, racines=True):
    """Grand tronc de feuillu presque noir : écorce en sillons verticaux, une bande brun-rouge du côté du soleil
    (à droite), racines qui s'évasent au pied."""
    r = rgen(graine)
    yy, xx = np.mgrid[y_haut:y_bas, x0 - 30:x0 + larg + 30]
    t = (yy - y_haut) / (y_bas - y_haut)
    evase = np.where(t > 0.75, ((t - 0.75) / 0.25) ** 2 * 18, 0) if racines else 0
    cg = x0 - evase + 2 * np.sin(yy / 37.0 + graine)
    cd = x0 + larg + evase * 0.8 + 2 * np.sin(yy / 37.0 + graine)
    m = (xx >= cg) & (xx < cd)
    u = (xx - cg) / np.maximum(cd - cg, 1)
    sillon = bruit1(xx * 0.55 + bruit1(yy * 0.04, graine) * 4, graine + 1)
    v = 0.18 + u * 0.22 + (sillon - 0.5) * 0.22
    v = v + np.where(u > 0.82, 0.35, 0) + np.where(u > 0.93, 0.1, 0) - np.where(u > 0.985, 0.3, 0)
    plan.peint(x0 - 30, y_haut, m, TRONC[choisir(len(TRONC), v, xx + 4096, yy + 4096)])


def branche(plan, xa, ya, xb, yb, ep, graine):
    """Branche : un trait courbe qui s'affine, sombre, son dessus éclairé du côté du soleil."""
    r = rgen(graine)
    n = int(math.hypot(xb - xa, yb - ya))
    x0, y0 = int(min(xa, xb)) - ep - 8, int(min(ya, yb)) - ep - 8
    m = np.zeros((int(abs(yb - ya)) + 2 * ep + 17, int(abs(xb - xa)) + 2 * ep + 17), bool)
    lum = np.zeros_like(m)
    courbe = r.uniform(-0.15, 0.15) * n
    for i in range(n + 1):
        t = i / max(n, 1)
        x = xa + (xb - xa) * t - (yb - ya) / max(n, 1) * courbe * math.sin(t * math.pi)
        y = ya + (yb - ya) * t + (xb - xa) / max(n, 1) * courbe * math.sin(t * math.pi)
        e = max(1, int(round(ep * (1 - 0.7 * t))))
        xi, yi = int(round(x)) - x0, int(round(y)) - y0
        m[yi - e // 2:yi - e // 2 + e, xi - e // 2:xi - e // 2 + e] = True
        lum[yi - e // 2, xi - e // 2:xi - e // 2 + e] = True
    col = np.empty(m.shape + (3,), np.uint8)
    col[:] = TRONC[2]
    col[lum & m] = TRONC[4]
    plan.peint(x0, y0, m, col)


def houppier(plan, cx, cy, rx, ry, graine, n=None, lum=0.0, dessus=None):
    """Feuillage de feuillu : amas de petites couronnes (bords découpés), chacune éclairée en haut à droite ;
    les couronnes du dessous sont plus sombres. Pixels isolés évités : bords francs, 3-4 tons par couronne."""
    r = rgen(graine)
    # 1. la masse : union de grappes (ellipses au bord bruité), chacune avec son centre
    pad = 18
    x0, y0 = int(cx - rx - pad), int(cy - ry - pad)
    w, h = int(2 * rx + 2 * pad), int(2 * ry + 2 * pad)
    yy, xx = np.mgrid[y0:y0 + h, x0:x0 + w]
    masse = np.zeros((h, w), bool)
    gv = np.full((h, w), -9.0)          # éclairage de la grappe (haut-droite clair)
    gid = np.full((h, w), -1)
    grappes = []
    for _ in range(n or max(6, int(rx * ry / 120))):
        a = r.uniform(0, 2 * math.pi)
        d = math.sqrt(r.uniform(0, 1))
        grappes.append((cy + math.sin(a) * d * ry, cx + math.cos(a) * d * rx, r.uniform(10, 17)))
    grappes.sort()                      # du haut vers le bas : celles du bas passent devant
    for k, (y, x, R) in enumerate(grappes):
        ang = np.arctan2(yy - y, xx - x)
        bord = R * (0.8 + 0.3 * bruit1((ang + math.pi) * 1.8, int(r.integers(1e6))))
        dd = np.hypot(xx - x, (yy - y) * 1.3)
        g = dd <= bord
        nx, ny = (xx - x) / R, (yy - y) / R
        prof = (y - (cy - ry)) / (2 * ry + 1)
        vv = 0.5 + lum + nx * 0.2 - ny * 0.34 - prof * 0.3
        vv = np.where((dd > bord - 3) & (ny > 0.1), vv - 0.14, vv)
        gv = np.where(g, vv, gv)
        gid = np.where(g, k, gid)
        masse |= g
    # 2. les feuilles : petites cellules (Voronoï, 5 px) ; le bord de la masse est fait de feuilles entières
    cel = 4.0
    gx, gyy = np.floor(xx / cel), np.floor(yy / (cel * 0.8))
    best = np.full((h, w), 1e9)
    second = np.full((h, w), 1e9)
    bdx = np.zeros((h, w))
    bdy = np.zeros((h, w))
    cxs = np.zeros((h, w))
    cys = np.zeros((h, w))
    for j in (-1, 0, 1):
        for i in (-1, 0, 1):
            ccx, ccy = gx + i, gyy + j
            px = (ccx + 0.15 + ih(ccx, ccy, graine) * 0.7) * cel
            py = (ccy + 0.15 + ih(ccx, ccy, graine + 1) * 0.7) * cel * 0.8
            dist = (xx - px) ** 2 + ((yy - py) * 1.2) ** 2
            plus = dist < best
            second = np.where(plus, best, np.minimum(second, dist))
            bdx = np.where(plus, xx - px, bdx)
            bdy = np.where(plus, yy - py, bdy)
            cxs = np.where(plus, px, cxs)
            cys = np.where(plus, py, cys)
            best = np.where(plus, dist, best)
    # une feuille appartient au feuillage si son centre est dans la masse
    ci = np.clip(np.round(cys).astype(int) - y0, 0, h - 1)
    cj = np.clip(np.round(cxs).astype(int) - x0, 0, w - 1)
    m = masse[ci, cj] & (np.sqrt(best) < cel * 0.72)
    base = gv[ci, cj]
    v = base + bdx / cel * 0.07 - bdy / cel * 0.1 + (ih(np.floor(cxs), np.floor(cys), graine + 2) - 0.5) * 0.08
    g2 = gid[ci, cj]
    autre = (decale(g2, -1) != g2) & (decale(g2, -1) >= 0)   # le bas d'une grappe posée sur une autre
    v = np.where(autre & m, v - 0.25, v)
    if dessus is not None:
        v = v + dessus
    col = FEUILLE[choisir(len(FEUILLE), v, xx + 4096, yy + 4096, 0.2)]
    # lumière de l'aube : seulement sur le dessus des grappes du côté droit, en petites plaques
    haut, _, _, _ = bords(m)
    eclat = haut & (base > 0.55) & (bdx > 0)
    col[eclat] = FEUILLE_LUMIERE
    # nettoyer les pixels seuls (aucun voisin du feuillage)
    seul = m & ~(decale(m, 1) | decale(m, -1) | decale(m, 0, 1) | decale(m, 0, -1))
    m &= ~seul
    plan.peint(x0, y0, m, col)
    return x0, y0, m


# ================================================================ 5. devant (devant le héros)
def devant():
    # bas de l'image : fougères, champignons, lupins, pierres sombres (sous les pieds du héros, jamais au-dessus)
    r = rgen(120)
    # pierres sombres du bas, à gauche et à droite
    for (cx, cy, rx, ry, g) in [(20, 360, 50, 26, 121), (82, 366, 30, 18, 124), (602, 358, 52, 28, 122),
                                (546, 368, 28, 16, 125), (322, 369, 32, 15, 123)]:
        rocher(DEVANT, cx, cy, rx, ry, g, ramp=TERRE, lum=-0.05)
    for (x, y, t, s, g) in [(6, 360, 48, 1, 130), (30, 359, 42, -1, 131), (68, 360, 34, 1, 132),
                            (-4, 347, 30, 1, 133), (92, 360, 28, -1, 134), (590, 360, 46, -1, 135),
                            (624, 358, 38, 1, 136), (566, 360, 32, 1, 137), (644, 347, 30, -1, 138),
                            (308, 360, 24, 1, 139), (344, 360, 20, -1, 140)]:
        fougere(DEVANT, x, y, t, s, g)
    for (x, y, tl, g) in [(48, 344, 6, 141), (58, 347, 4, 142), (40, 349, 3, 143), (600, 338, 5, 144),
                          (609, 341, 4, 145)]:
        amanite(DEVANT, x, y, tl, g)
    for (x, y, h, g) in [(102, 348, 22, 146), (110, 352, 18, 147), (95, 354, 15, 148), (544, 343, 24, 149),
                         (552, 347, 19, 150), (537, 350, 16, 151), (559, 352, 15, 152)]:
        lupin(DEVANT, x, y, h, g)
    touffes(DEVANT, -8, 134, lambda x: 360 - 3 * math.sin(x / 15.0) - 5, 11, 153, FOUGERE, 6, 15)
    touffes(DEVANT, 506, 650, lambda x: 360 - 3 * math.sin(x / 15.0) - 4, 11, 154, FOUGERE, 6, 15)


# ================================================================ composition
def composer():
    print("ciel…")
    peindre_ciel()
    for t in [(-14, 147, 140, 2, 1), (60, 220, 100, 2, 2), (220, 373, 117, 2, 3), (347, 600, 152, 2, 4),
              (427, 650, 168, 2, 5), (507, 654, 131, 2, 6), (120, 280, 159, 2, 7), (-14, 93, 171, 2, 8)]:
        trainee(*t)
    # bancs de nuages du haut : traînées empilées et décalées, éclairées par dessous
    for (x0, x1, y, n, g) in [(167, 427, 35, 4, 30), (-20, 173, 64, 3, 31), (413, 660, 49, 4, 32),
                              (220, 347, 85, 2, 33), (480, 654, 93, 3, 34)]:
        r = rgen(g)
        for k in range(n):
            a = x0 + r.uniform(0, 0.25) * (x1 - x0)
            b = x1 - r.uniform(0, 0.25) * (x1 - x0)
            # couches épaisses qui se chevauchent : un seul banc étoffé, chaque pli éclairé par dessous
            trainee(int(a), int(b), y + k * 5 + int(r.integers(-1, 2)), int(r.integers(6, 9)) + 2 * (k == n - 1),
                    g * 10 + k)
    # petits nuages près du soleil, gonflés et dorés par dessous
    pass
    print("montagnes…")
    for pk in SOMMETS:
        peindre_sommet(pk)
    print("forêts lointaines…")
    rangee(FOND, -M, W + M, 220, 15, 31, (4, 7), 20,
           lambda x: SAPIN_LOIN[0] if abs(x - SOLEIL_X) < 107 else SAPIN_LOIN[1], hx("#ab92c0"), 7, corps=11)
    bande_brume(FOND, 217, 20, hx("#ab92c0"), 21)
    rangee(FOND, -M, W + M, 232, 23, 48, (6, 9), 22,
           lambda x: SAPIN_MI[0] if abs(x - SOLEIL_X) < 93 else SAPIN_MI[1], hx("#9a84b4"), 8, corps=16,
           lisere=hx("#b48aa8"))
    bande_brume(FOND, 229, 140, hx("#9a84b4"), 23)
    # la gorge pleine de brume : nappes de plus en plus sombres vers le bas, cimes qui en émergent
    rangee(FOND, 320, 507, 256, 11, 23, (5, 8), 24, hx("#8a78ac"), hx("#9a84b4"), 5, corps=7)
    bande_brume(FOND, 251, 140, hx("#917eb0"), 25)
    bande_brume(FOND, 264, 140, hx("#8674a6"), 26)
    rangee(FOND, 347, 493, 280, 9, 20, (5, 9), 27, hx("#76689c"), hx("#8674a6"), 4, corps=5)
    bande_brume(FOND, 276, 140, hx("#7b6c9e"), 28)
    print("milieu…")
    haut_f, x0f = falaise()
    sapins_milieu(haut_f, x0f)
    print("premier plan…")
    # grands arbres du cadre (derrière le héros, mais il ne peut pas aller jusqu'à eux)
    tronc(PREMIER, -16, 42, 0, SOL + 20, 160)
    tronc(PREMIER, 606, 46, 0, SOL + 20, 161)
    dessus = sol()
    ruisseau_lit()
    pont()
    rebord_droit()
    cab = cabane()
    lampe = reverbere(372)
    # végétation basse derrière le chemin (au bord du chemin, au bord du ruisseau)
    touffes(PREMIER, 250, 396, SOL - 2, 14, 170, HERBE, 4, 10, 0.05)
    touffes(PREMIER, 466, 505, SOL - 2, 5, 171, HERBE, 4, 9, 0.1)
    for (x, g) in [(256, 172), (362, 173), (392, 174), (470, 175), (494, 176)]:
        fougere(PREMIER, x, SOL - 1, 13, 1 if x > 330 else -1, g, HERBE[1:6], 0.1)
    for (x, h, g) in [(264, 19, 177), (272, 15, 178), (478, 18, 179), (486, 22, 180)]:
        lupin(PREMIER, x, SOL - 1, h, g)
    # branches maîtresses des grands arbres, puis leurs houppiers (devant le héros : il n'y monte pas)
    for (xa, ya, xb, yb, e, g) in [(20, 96, 100, 46, 5, 200), (18, 70, 160, 26, 4, 201), (24, 40, 80, 4, 4, 202),
                                   (100, 46, 140, 64, 2, 203), (620, 92, 560, 50, 5, 204), (618, 60, 527, 20, 4, 205),
                                   (560, 50, 574, 74, 2, 206)]:
        branche(DEVANT, xa, ya, xb, yb, e, g)
    houppier(DEVANT, 40, 20, 127, 40, 190, lum=-0.05)
    houppier(DEVANT, 80, 64, 73, 20, 191, lum=-0.1)
    houppier(DEVANT, 603, 22, 87, 37, 192, lum=0.08)
    houppier(DEVANT, 587, 72, 47, 17, 193, lum=0.0)
    devant()
    return cab, lampe


def sauver():
    os.makedirs(GODOT, exist_ok=True)
    plans = []
    for p, amp in [(FOND, 7), (MILIEU, 3), (PREMIER, 0), (DEVANT, 0)]:
        if amp:
            img = p.c
            marge = M
        else:
            img = p.c[:, M:M + W]
            marge = 0
        Image.fromarray(img, "RGBA").save(os.path.join(GODOT, p.nom + ".png"))
        plans.append({"nom": p.nom, "amplitude": amp, "marge": marge, "devant": p is DEVANT})
    with open(os.path.join(GODOT, "plans.json"), "w", encoding="utf-8") as f:
        json.dump({"monde": [W, H], "plans": plans}, f, indent=1)


def apercu(heros_x=None, decalage=0.0):
    """L'image composée (plans décalés comme en jeu, héros au départ ou en heros_x)."""
    img = np.zeros((H, W, 3), np.uint8)
    for p, amp in [(FOND, 7), (MILIEU, 3), (PREMIER, 0)]:
        d = int(round(amp * decalage))
        src = p.c[:, M - d:M - d + W]
        a = src[..., 3:] > 127
        img = np.where(a, src[..., :3], img)
    return img


if __name__ == "__main__":
    cab, lampe = composer()
    casc = cascade_images()
    ruis, rx0 = ruisseau_images()
    sauver()
    Image.fromarray(casc, "RGBA").save(os.path.join(GODOT, "cascade.png"))
    Image.fromarray(ruis, "RGBA").save(os.path.join(GODOT, "ruisseau.png"))
    lieu = {
        "monde": [W, H],
        "trace": TRACE,
        "depart": DEPART,
        "lumieres": [[*cab["fenetre"], 24, 0.9], [*cab["lanterne"], 22, 1.0], [lampe[0], lampe[1], 24, 1.0],
                     [*cab["lucarne"], 11, 0.5]],
        "cheminee": list(cab["cheminee"]),
        "soleil": [SOLEIL_X, SOLEIL_Y],
        "lucioles": [40, 150, 600, 290],
        "cascades": [
            {"image": "cascade.png", "plan": "milieu", "x": CASC_X + M, "y": CASC_Y, "largeur": CASC_W,
             "hauteur": CASC_H, "images": 8, "par_seconde": 12},
            {"image": "ruisseau.png", "plan": "premier", "x": rx0, "y": RUIS_Y,
             "largeur": RUIS_W, "hauteur": H - RUIS_Y, "images": 8, "par_seconde": 10},
        ],
    }
    with open(os.path.join(GODOT, "lieu.json"), "w", encoding="utf-8") as f:
        json.dump(lieu, f, indent=1)
    # aperçu composé : plans, première image des bandes animées, héros au départ, devant
    img = apercu()
    comp = Image.fromarray(img).convert("RGBA")
    c0 = Image.fromarray(casc[:, :CASC_W], "RGBA")
    comp.alpha_composite(c0, (CASC_X, CASC_Y))
    r0 = Image.fromarray(ruis[:, :RUIS_W], "RGBA")
    comp.alpha_composite(r0, (rx0, RUIS_Y))
    feuille = Image.open(os.path.join(RACINE, "apercu-jeu", "personnage", "heros_deplacements.png")).convert("RGBA")
    heros = feuille.crop((0, 0, 96, 96))
    comp.alpha_composite(heros, (DEPART[0] - 48, DEPART[1] - 93))
    comp.alpha_composite(Image.fromarray(DEVANT.c[:, M:M + W], "RGBA"))
    comp = comp.convert("RGB")
    comp.save(os.path.join(ICI, "debut.png"))
    n = len(np.unique(np.asarray(comp).reshape(-1, 3), axis=0))
    print("écrit", os.path.join(ICI, "debut.png"), "-", n, "couleurs ; soleil en", SOLEIL_X, SOLEIL_Y)
