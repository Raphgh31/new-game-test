"""Essai de décor (10 décembre 2026) : forêt et lac au coucher du soleil, d'après foret-lac-reference.png.

Test des outils demandé par Raph : restituer la référence au format du jeu (960×540, pixels entiers, palette
limitée, aucun flou ni fondu). Tout est peint par formes : ciel en bandes, soleil à halos concentriques, nuages
en traits empilés, plans de sapins de plus en plus sombres dans la brume, lac qui reflète la scène, buissons,
grands troncs et sapin de premier plan. Le hasard est fixé (graine) : le même script redonne la même image.

    uv run --with pillow --with numpy python art/decors/essais/foret_lac.py
"""
import math
import os
import sys

import numpy as np
from PIL import Image

W, H = 960, 540
ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.dirname(os.path.dirname(os.path.dirname(ICI)))
S = W / 570  # échelle référence → jeu

Y, X = np.mgrid[0:H, 0:W]
C = np.zeros((H, W, 3), np.uint8)


def hx(s):
    return np.array([int(s[i:i + 2], 16) for i in (1, 3, 5)], np.uint8)


# ---------------------------------------------------------------- palette
CIEL = [hx(c) for c in ("#b9785e", "#cf8a68", "#e29a73", "#eeaa80", "#f6b98c", "#fbc699", "#fcd2a6", "#fddcb0")]
SOLEIL = hx("#fbe6bd")
TRAIT_SUR_SOLEIL = hx("#ecc9a1")
BRUME = [hx(c) for c in ("#bcb18b", "#a9a485", "#979b80", "#8a947f", "#7f8c7c", "#6f8377", "#5f736c",
                         "#566a65", "#4a5e5c", "#3f5153", "#34454a")]
LAC = [hx(c) for c in ("#26323a", "#2f3f42", "#3a4c4d", "#4a5e5c", "#5c706a", "#6f8377", "#8a947f",
                       "#a9a485", "#d9cfa6", "#f3e3b6")]
OMBRE = [hx(c) for c in ("#151720", "#1b1a24", "#222630", "#2b3035")]
TRONC = [hx(c) for c in ("#1d151b", "#2c1f26", "#3e2b30", "#553737", "#6e4642", "#86584a")]
FEUIL = {  # (ombre, corps, lumière)
    "ocre": (hx("#5e523f"), hx("#8a7759"), hx("#b09572")),
    "olive": (hx("#2a3132"), hx("#3f4a45"), hx("#6d7058")),
    "vert": (hx("#1f272b"), hx("#2d393a"), hx("#475650")),
    "sombre": (hx("#1b1d24"), hx("#262b30"), hx("#3c4542")),
    "cime": (hx("#1c1b23"), hx("#2a2d31"), hx("#6c6f58")),
}


def rgen(graine):
    return np.random.default_rng(graine)


def ligne(x0, y0, x1, y1, ep=1):
    """Pixels d'un segment (épaisseur entière), en masque."""
    m = np.zeros((H, W), bool)
    n = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
    for t in np.linspace(0, 1, n):
        x = int(round(x0 + (x1 - x0) * t))
        y = int(round(y0 + (y1 - y0) * t))
        m[max(y, 0):max(min(y + ep, H), 0), max(x, 0):max(min(x + ep, W), 0)] = True
    return m


# ---------------------------------------------------------------- ciel
BORNES = [0, 24, 50, 84, 124, 180, 255, 322]
soleil_c = (int(290 * S), int(124 * S))
R_DISQUE, R_HALO1, R_HALO2 = 80, 140, 184


def niveau_ciel():
    niv = np.zeros((H, W), int)
    for i, b in enumerate(BORNES):
        vague = np.round(2 * np.sin(X / 41.0 + i * 1.7)).astype(int)
        niv[Y >= b + vague] = i
    d2 = (X - soleil_c[0]) ** 2 + (Y - soleil_c[1]) ** 2
    niv = niv + (d2 <= R_HALO2 ** 2) + (d2 <= R_HALO1 ** 2)
    return np.clip(niv, 0, len(CIEL) - 1), d2 <= R_DISQUE ** 2


NIV, DISQUE = niveau_ciel()
for i, c in enumerate(CIEL):
    C[NIV == i] = c
C[DISQUE] = SOLEIL



def trait(x0, x1, y, h, decal=-3):
    """Trait de nuage : la couleur du ciel local assombrie de `decal` crans (sur le soleil : beige rosé)."""
    x0, x1, y = int(x0 * S), int(x1 * S), int(y * S)
    h = int(h * 1.5)
    sl = (slice(y, y + h), slice(max(x0, 0), min(x1, W)))
    niv = np.clip(NIV[sl] + decal, 0, len(CIEL) - 1)
    bloc = np.array(CIEL)[niv]
    bloc[DISQUE[sl]] = TRAIT_SUR_SOLEIL
    C[sl] = bloc


def nuage(cx, base, larg, couches, graine):
    """Nuage gonflé : bandes empilées de plus en plus courtes, dessus éclairé, dessous assombri."""
    r = rgen(graine)
    cx, base, larg = cx * S, int(base * S), larg * S
    y = base
    for k in range(couches):
        h = int(r.integers(7, 12))
        demi = larg / 2 * (1 - 0.2 * k) * r.uniform(0.8, 1.0)
        x = cx + r.uniform(-0.18, 0.18) * larg
        x0, x1 = int(max(x - demi, 0)), int(min(x + demi, W))
        y0 = y - h
        bloc = np.array(CIEL)[np.clip(NIV[y0:y, x0:x1] + 1, 0, 7)]
        bloc[:3] = np.array(CIEL)[np.clip(NIV[y0:y0 + 3, x0:x1] + 2, 0, 7)]
        bloc[:1, 2:-2] = SOLEIL
        bloc[:, :2] = np.array(CIEL)[np.clip(NIV[y0:y, x0:x0 + 2] + 1, 0, 7)]
        if k == 0:
            bloc[-3:] = np.array(CIEL)[np.clip(NIV[y - 3:y, x0:x1] - 3, 0, 7)]
        bloc[DISQUE[y0:y, x0:x1]] = TRAIT_SUR_SOLEIL
        C[y0:y, x0:x1] = bloc
        y = y0 + 3


for t in [(227, 377, 4, 6), (250, 305, 10, 4), (160, 262, 16, 7), (176, 240, 24, 5), (303, 413, 17, 7),
          (330, 400, 25, 5), (110, 200, 21, 6), (0, 70, 28, 6), (190, 282, 68, 7), (212, 265, 75, 5),
          (330, 413, 76, 7), (352, 392, 82, 4), (298, 347, 100, 5), (318, 352, 106, 4), (327, 367, 127, 6),
          (380, 440, 13, 7), (440, 530, 40, 6), (55, 115, 86, 6), (95, 150, 150, 5), (250, 300, 152, 4),
          (380, 440, 112, 6), (470, 570, 95, 6), (0, 45, 120, 5), (505, 570, 140, 5), (150, 230, 36, 4),
          (455, 515, 70, 5)]:
    trait(*t)
NUAGE = [hx(c) for c in ("#b98068", "#cf9c80", "#e2b393", "#f2cca4", "#fbe2b8")]  # ombre → reflet
NUAGE_SOLEIL = [hx(c) for c in ("#e4bf98", "#ecc9a1", "#f2d4aa", "#f8dfb5", "#fdeac4")]


def nuage2(cx, base, larg, couches, graine):
    """Nuage gonflé (coordonnées du jeu) : bandes empilées aux bouts arrondis, corps mauve, dessus crème,
    dessous plus sombre ; devant le disque du soleil, la même chose en plus clair."""
    r = rgen(graine)
    M = np.zeros((H, W), bool)
    def bosse(x0, x1, y0, y1):
        x0, x1 = int(max(x0, 0)), int(min(x1, W))
        if x1 - x0 < 6:
            return
        M[y0:y1, x0:x1] = True
        for c, k in enumerate((3, 2, 1, 1)):  # coins arrondis en haut
            M[y0:y0 + k, x0 + c] = False
            M[y0:y0 + k, x1 - 1 - c] = False
        M[y1 - 1, x0:x0 + 2] = False
        M[y1 - 1, x1 - 2:x1] = False

    # socle large et plat, puis bosses de plus en plus petites posées dessus
    h0 = int(r.integers(10, 14))
    bosse(cx - larg / 2, cx + larg / 2, base - h0, base)
    niveau = [(cx - larg / 2, cx + larg / 2, base - h0)]
    for k in range(couches - 1):
        suivant = []
        for (a, b, ytop) in niveau:
            for _ in range(int(r.integers(1, 3)) if b - a > 40 else 1):
                lw = (b - a) * r.uniform(0.3, 0.55)
                xa = r.uniform(a + 4, max(b - lw - 4, a + 5))
                hb = int(r.integers(9, 14))
                bosse(xa, xa + lw, ytop - hb + 3, ytop + 3)
                suivant.append((xa, xa + lw, ytop - hb + 3))
        niveau = suivant
    haut = M & ~np.roll(M, 1, axis=0)
    bas = M & ~np.roll(M, -1, axis=0)
    gauche = M & ~np.roll(M, 1, axis=1)
    niv = np.full((H, W), 2)
    niv[M & (np.roll(haut, 1, axis=0) | np.roll(haut, 2, axis=0))] = 3
    niv[haut] = 4
    niv[M & (bas | np.roll(bas, -1, axis=0))] = 1
    niv[gauche & (niv == 2)] = 3
    for i in range(5):
        C[M & (niv == i) & ~DISQUE] = NUAGE[i]
        C[M & (niv == i) & DISQUE] = NUAGE_SOLEIL[i]


for n in [(255, 110, 160, 4, 1), (590, 138, 180, 4, 2), (392, 214, 210, 4, 3), (110, 178, 120, 3, 4),
          (705, 206, 110, 2, 5), (60, 80, 110, 3, 6), (470, 70, 90, 2, 7), (820, 120, 120, 3, 8)]:
    nuage2(*n)


# ---------------------------------------------------------------- sapins
def sapin(cx, haut, base, lbase, graine, etages=None, ombres=None):
    """Silhouette de sapin : enveloppe triangulaire découpée en étages (dents de scie), bords irréguliers.
    Si `ombres` est donné, y marque l'ombre portée sous chaque étage (haut de l'étage suivant, au centre)."""
    r = rgen(graine)
    m = np.zeros((H, W), bool)
    h = max(base - haut, 1)
    n = etages or max(3, int(h / 17))
    dec = r.random()
    jg = jd = 0
    for y in range(max(haut, 0), min(base, H)):
        t = (y - haut) / h
        env = lbase / 2 * (0.06 + 0.94 * t ** 0.85)
        p = (t * n + dec) % 1.0
        demi = env * (0.38 + 0.62 * p ** 0.7)
        jg = int(np.clip(jg + r.integers(-1, 2), -2, 2))
        jd = int(np.clip(jd + r.integers(-1, 2), -2, 2))
        x0 = int(round(cx - demi + jg * (t > 0.12)))
        x1 = int(round(cx + demi + jd * (t > 0.12)))
        m[y, max(x0, 0):max(min(x1 + 1, W), 0)] = True
        if ombres is not None and p < 0.22 and t > 0.08:
            lo = int(round(cx - demi * (0.75 - p * 2)))
            hi = int(round(cx + demi * (0.75 - p * 2)))
            ombres[y, max(lo, 0):max(min(hi, W), 0)] = True
    m[max(haut - 4, 0):haut, int(cx):int(cx) + 1] = True  # pointe
    return m


def sapin_maigre(cx, haut, base, lmax, graine):
    """Sapin squelette (ceux du lac) : un fût fin et des branches qui tombent en biais."""
    r = rgen(graine)
    m = ligne(cx, haut, cx, base, 2)
    y = haut + 5
    while y < base - 6:
        t = (y - haut) / (base - haut)
        for cote in (-1, 1):
            L = lmax * (0.25 + 0.75 * t) * r.uniform(0.6, 1.0)
            m |= ligne(cx, y, cx + cote * L, y + L * 0.45, 1 + (t > 0.5))
        y += int(r.integers(6, 10))
    return m


def poser(m, coul, brume=None, hbrume=0, base=None):
    """Applique un masque ; le bas du masque (hbrume px) prend la couleur de brume, en marches irrégulières."""
    if brume is not None and base is not None:
        lim = base - hbrume + np.round(2 * np.sin(X / 7.0)).astype(int)
        C[m & (Y < lim)] = coul
        C[m & (Y >= lim)] = brume
    else:
        C[m] = coul


def rang(x0, x1, base, hmin, hmax, pas, graine, couleur, brume=None, hbrume=0, corps=0, large=(0.42, 0.55)):
    """Une rangée de sapins serrés ; `corps` : hauteur de forêt pleine sous les cimes (pas de ciel entre les pieds)."""
    r = rgen(graine)
    x = x0
    while x < x1:
        h = int(r.integers(hmin, hmax))
        lb = int(h * r.uniform(*large))
        b = base + int(r.integers(-3, 4))
        coul = couleur(x) if callable(couleur) else couleur
        poser(sapin(x, b - h, b + 2, lb, int(r.integers(1e9))), coul, brume, hbrume, b)
        if corps:  # butte sous le pied de l'arbre (pas de rectangle visible en bout de rangée)
            demi = lb * 0.45
            dxs = np.abs(X - x) / demi
            m = (dxs < 1) & (Y >= b - corps * np.sqrt(np.clip(1 - dxs, 0, 1)) + 3) & (Y < b + 2)
            poser(m, coul, brume, hbrume, b)
        x += int(r.integers(*pas))


def couleur_loin(x):
    d = abs(x - soleil_c[0])
    return BRUME[0] if d < 120 else BRUME[1] if d < 230 else BRUME[2]


EAU = 393  # ligne de rive lointaine
rang(130, 850, 384, 40, 110, (6, 11), 11, couleur_loin, corps=30)
rang(130, 860, 392, 70, 175, (9, 16), 12, lambda x: BRUME[2] if abs(x - soleil_c[0]) < 140 else BRUME[3],
     BRUME[1], 16, corps=45)
rang(150, 820, 398, 90, 190, (14, 26), 15, lambda x: BRUME[4] if abs(x - soleil_c[0]) < 120 else BRUME[5],
     BRUME[3], 18, corps=40)
for cx, haut, lb, g in [(262, 140, 112, 21), (622, 148, 112, 22), (240, 225, 96, 23), (345, 250, 80, 24),
                        (565, 222, 96, 25), (680, 200, 110, 26), (722, 262, 76, 27), (200, 255, 80, 28),
                        (262, 205, 90, 29), (655, 175, 100, 30)]:
    om = np.zeros((H, W), bool)
    m = sapin(cx, haut, EAU + 6, lb, g, ombres=om)
    poser(m, BRUME[6], BRUME[5], 26, EAU + 6)
    C[om & m & (Y < EAU - 20) & ((X + Y) % 2 == 0)] = BRUME[7]
    C[om & m & (Y < EAU - 20) & (np.roll(om, 1, axis=0) == False)] = BRUME[7]
    # liseré clair du côté du soleil (bord éclairé à contre-jour), sur les étages hauts
    vers = 1 if cx < soleil_c[0] else -1
    bord = m & ~np.roll(m, -vers, axis=1) & (Y < EAU - 30)
    bord |= np.roll(bord, vers, axis=1) & m & (((X + Y) % 3) == 0)
    C[bord] = BRUME[4]
# masses sombres au bord du lac (rive gauche basse, grand bois à droite du lac)
rang(165, 370, 400, 40, 110, (10, 18), 18, BRUME[8], BRUME[7], 12, corps=25)
rang(520, 735, 412, 60, 175, (12, 20), 19, BRUME[9], BRUME[8], 14, corps=45)
# masses plus proches et plus sombres sur les côtés (derrière les grands troncs)
rang(-20, 300, 420, 180, 300, (20, 32), 13, BRUME[9], BRUME[8], 30, corps=90, large=(0.4, 0.5))
rang(640, 980, 415, 200, 330, (22, 34), 14, BRUME[9], BRUME[8], 30, corps=90, large=(0.4, 0.5))
rang(-10, 240, 430, 140, 230, (26, 40), 16, BRUME[10], BRUME[9], 24, corps=60, large=(0.38, 0.48))
rang(700, 980, 425, 150, 250, (26, 40), 17, BRUME[10], BRUME[9], 24, corps=60, large=(0.38, 0.48))
for cx, haut, base, L, g, coul in [(247, 305, 398, 20, 31, BRUME[9]), (298, 318, 398, 15, 32, BRUME[8]),
                                   (325, 300, 398, 19, 33, BRUME[10]), (382, 325, 398, 13, 34, BRUME[8]),
                                   (409, 312, 398, 15, 35, BRUME[9]), (450, 335, 398, 12, 36, BRUME[8]),
                                   (556, 318, 410, 15, 37, BRUME[9]), (575, 330, 410, 13, 38, BRUME[8]),
                                   (623, 300, 410, 20, 39, BRUME[10]), (205, 280, 400, 22, 40, BRUME[10])]:
    C[sapin_maigre(cx, haut, base, L, g)] = BRUME[10] if coul is BRUME[9] or coul is BRUME[10] else BRUME[9]

# ---------------------------------------------------------------- lac (reflet de la scène)
LACA = np.array(LAC).astype(int)


def plus_proche(px, pal):
    d = ((px[..., None, :].astype(int) - pal[None, None, :, :]) ** 2).sum(-1)
    return pal[d.argmin(-1)].astype(np.uint8)


r_eau = rgen(50)
SOL = 506
bloc = np.zeros((H - EAU, W, 3), np.uint8)
dx = 0
for i, y in enumerate(range(EAU, H)):
    if i % 3 == 0:
        dx = int(r_eau.integers(-2, 3))
    src = max(2 * EAU - y - 1, 0)
    ligne_src = np.roll(C[src].astype(int), dx, axis=0)
    teinte = ligne_src * 0.76 + np.array([36, 54, 58]) * 0.24
    bloc[i] = plus_proche(teinte[None], LACA)[0]
C[EAU:] = bloc
for _ in range(320):
    y = int(r_eau.integers(EAU + 2, H))
    x = int(r_eau.normal(soleil_c[0], 140))
    L = int(r_eau.integers(4, 20))
    if 0 <= x < W - L:
        lum = C[y, x:x + L].astype(int).sum(-1)
        idx = np.abs(LACA.sum(-1)[None, :] - lum[:, None]).argmin(-1)
        C[y, x:x + L] = LAC[min(int(np.median(idx)) + 1, len(LAC) - 1)]

# îlots (bandes sombres sur l'eau, avec leur reflet)
for x0, x1, y0, h, coul, g in [(150, 400, 395, 8, LAC[2], 41), (490, 655, 407, 9, LAC[1], 42),
                               (228, 335, 393, 5, BRUME[9], 43)]:
    r = rgen(g)
    for x in range(x0, x1):
        bord = min(x - x0, x1 - x) / 12
        hh = int(min(1, bord) * (h + round(2 * math.sin(x / 9.0)) + int(r.integers(0, 2))))
        if hh > 0:
            C[y0 - hh // 2:y0 + hh // 2 + 1, x] = coul
            C[y0 + hh // 2 + 1:y0 + hh // 2 + 1 + hh // 2, x][::2] = LAC[1]


# ---------------------------------------------------------------- feuillages
def touffe(cx, cy, rx, ry, graine, lobes=5, amp=0.25):
    r = rgen(graine)
    x0, x1 = int(max(cx - rx * 1.4, 0)), int(min(cx + rx * 1.4 + 1, W))
    y0, y1 = int(max(cy - ry * 1.4, 0)), int(min(cy + ry * 1.4 + 1, H))
    if x1 <= x0 or y1 <= y0:
        return None, None
    yy, xx = np.mgrid[y0:y1, x0:x1]
    dx, dy = (xx - cx) / rx, (yy - cy) / ry
    ang = np.arctan2(dy, dx)
    lim = 1 + amp * np.sin(lobes * ang + r.uniform(0, 6.3)) + amp * 0.4 * np.sin((lobes * 2 + 1) * ang + 1.3)
    return (slice(y0, y1), slice(x0, x1)), np.hypot(dx, dy) <= lim


def peindre_touffe(sl, m, teinte, lum=2, ombre=2):
    ombre_c, corps, clair = FEUIL[teinte]
    bloc = C[sl]
    bloc[m] = corps
    if lum:
        dessus = m.copy()
        dessus[lum:] &= ~m[:-lum]
        bloc[dessus] = clair
    if ombre:
        dessous = m.copy()
        dessous[:-ombre] &= ~m[ombre:]
        bloc[dessous] = ombre_c
    C[sl] = bloc


def amas(cx, cy, rx, ry, n, graine, teinte, taille=(5, 10), chute=0.0, lum=1, ombre=1, aplat=0.55):
    """Feuillage fait de petites touffes serrées, posées de haut en bas : chaque touffe éclaire son dessus."""
    r = rgen(graine)
    pts = []
    for _ in range(n):
        a = r.uniform(0, 2 * math.pi)
        d = math.sqrt(r.uniform(0, 1))
        x = cx + math.cos(a) * d * rx
        y = cy + math.sin(a) * d * ry + chute * ((x - cx) / rx) ** 2 * ry
        pts.append((y, x))
    pts.sort()
    for y, x in pts:
        s = r.uniform(*taille)
        sl, m = touffe(x, y, s, s * aplat, int(r.integers(1e9)), lobes=int(r.integers(3, 6)), amp=0.2)
        if sl is not None:
            peindre_touffe(sl, m, teinte(y) if callable(teinte) else teinte, lum, ombre)


def massif(bord, x0, x1, n, graine, teintes, taille=(8, 18)):
    """Buissons : touffes sous le bord `bord(x)`, de haut en bas ; la teinte suit la profondeur."""
    r = rgen(graine)
    pts = []
    for _ in range(n):
        x = r.uniform(x0, x1)
        haut = bord(x)
        prof = r.uniform(0, 1) ** 1.6
        y = haut + prof * (H + 10 - haut)
        pts.append((y, x, prof))
    pts.sort()
    for y, x, prof in pts:
        k = min(int(prof * len(teintes) * 1.6), len(teintes) - 1)
        rx = r.uniform(*taille) * (1 + prof * 0.5)
        ry = rx * r.uniform(0.5, 0.7)
        sl, m = touffe(x, y, rx, ry, int(r.integers(1e9)), lobes=int(r.integers(4, 7)), amp=0.22)
        if sl is not None:
            peindre_touffe(sl, m, teintes[k], lum=2 if k == 0 else 1, ombre=2)


def bord_gauche(x):
    return 408 + 8 * math.sin(x / 23.0) + max(0, x - 170) * 0.6


def bord_droit(x):
    return 360 + 8 * math.sin(x / 19.0) + max(0, 790 - x) * 0.7


# ---------------------------------------------------------------- troncs
def tronc(x0, larg, cote_lumiere, graine, y_haut=0, y_bas=540, conique=0.12, branches=6):
    """Fût de conifère : corps brun sombre, bande brun-rouge du côté du soleil, écorce en traits."""
    r = rgen(graine)
    pal = np.array([hx("#16141c"), hx("#1c1922"), hx("#2c2028"), hx("#4c3237"), hx("#6c4542")])
    for y in range(y_haut, y_bas):
        t = (y - y_haut) / max(y_bas - y_haut, 1)
        l = max(int(round(larg * (1 - conique * (1 - t)))), 3)
        x = x0 + (larg - l) // 2
        px = np.full(l, 1)
        lb = max(2, l // 7)
        if cote_lumiere > 0:
            px[-lb - 3:-lb - 1] = 2
            px[-lb - 1:-1] = 3
            px[-2] = 4 if l > 14 else 3
            px[-1] = 2
            px[:max(2, l // 3)] = 0
        else:
            px[lb + 1:lb + 3] = 2
            px[1:lb + 1] = 3
            px[1] = 4 if l > 14 else 3
            px[0] = 2
            px[-max(2, l // 3):] = 0
        a, b = max(x, 0), min(x + l, W)
        if b > a:
            C[y, a:b] = pal[px][a - x:b - x]
    for _ in range(int(larg * 2.5)):
        x = int(x0 + r.uniform(2, larg - 2))
        y = int(r.uniform(y_haut, y_bas - 10))
        if 0 <= x < W:
            C[y:y + int(r.integers(5, 20)), x] = pal[0]
    # taches d'écorce sur la bande éclairée
    for _ in range(int(larg * 1.2)):
        y = int(r.uniform(y_haut, y_bas - 6))
        x = x0 + (larg - 3 if cote_lumiere > 0 else 1) + int(r.integers(-1, 2))
        if 0 <= x < W - 2:
            C[y:y + int(r.integers(2, 7)), x:x + 2] = pal[1]
    for _ in range(branches):
        y = int(r.uniform(y_haut + 20, y_haut + (y_bas - y_haut) * 0.7))
        cote = r.choice([-1, 1])
        L = r.uniform(12, 34)
        xa = x0 + (larg if cote > 0 else 0)
        yb = y - L * r.uniform(-0.2, 0.45)
        C[ligne(xa, y, xa + cote * L, yb, 2)] = TRONC[0]
        C[ligne(xa + cote * L * 0.6, y - (y - yb) * 0.6, xa + cote * (L * 0.6 + 6), yb - 6)] = TRONC[0]


def teinte_cime(y):
    return "cime"


FEUIL["aiguille"] = (hx("#1c1b23"), hx("#23262c"), hx("#3a3f3d"))
FEUIL["olive_sombre"] = (hx("#1c1b23"), hx("#4a4b3e"), hx("#77775a"))
FEUIL["ocre_sombre"] = (hx("#1c1b23"), hx("#5e5543"), hx("#9a8562"))


def branchage(cx, cy, rx, ry, graine, clair="olive_sombre", chute=0.9, n=None, lumiere=0.9, cote=0):
    """Masse d'aiguilles de premier plan : silhouette noire hérissée (touffes + aiguilles pendantes),
    texture sombre, et lumière seulement sur le dessus, par plaques irrégulières."""
    r = rgen(graine)
    M = np.zeros((H, W), bool)
    for _ in range(n or max(6, int(rx * ry / 14))):
        a = r.uniform(0, 2 * math.pi)
        d = math.sqrt(r.uniform(0, 1))
        x = cx + math.cos(a) * d * rx
        y = cy + math.sin(a) * d * ry + chute * ((x - cx) / rx) ** 2 * ry
        s = r.uniform(4, 10)
        sl, m = touffe(x, y, s, s * 0.55, int(r.integers(1e9)), lobes=int(r.integers(5, 9)), amp=0.38)
        if sl is not None:
            M[sl] |= m
    # aiguilles qui pendent du bord bas et dépassent sur les côtés
    bas = M & ~np.roll(M, -1, axis=0)
    bas[-1] = False
    ys, xs = np.nonzero(bas)
    if len(ys):
        for i in r.choice(len(ys), size=min(len(ys), int(rx * 1.2)), replace=False):
            L = r.uniform(3, 9)
            sens = 1 if xs[i] > cx else -1
            M |= ligne(xs[i], ys[i], xs[i] + sens * L * r.uniform(0.2, 0.8), ys[i] + L)
    C[M] = OMBRE[0]
    # texture : petits traits gris-noir à l'intérieur
    ys, xs = np.nonzero(M)
    if len(ys):
        for i in r.choice(len(ys), size=min(len(ys), int(len(ys) / 40)), replace=False):
            x, y = xs[i], ys[i]
            L = int(r.integers(2, 5))
            seg = M[y, x:x + L]
            C[y, x:x + len(seg)][seg] = FEUIL["aiguille"][1]
    # lumière : plaques sur le dessus (1 à 3 px sous le bord haut)
    haut = M & ~np.roll(M, 1, axis=0)
    haut[0] = False
    zone = np.zeros((H, W), bool)
    for k in range(5):
        zone |= np.roll(haut, k, axis=0)
    zone &= M
    taches = np.zeros((H, W), bool)
    ys, xs = np.nonzero(haut)
    if cote:
        garde = (xs - cx) * cote > -rx * 0.35
        ys, xs = ys[garde], xs[garde]
    if len(ys):
        for i in r.choice(len(ys), size=max(1, min(len(ys), int(len(ys) * lumiere / 9))), replace=False):
            sl, m = touffe(xs[i] + r.uniform(-3, 3), ys[i] + 3, r.uniform(5, 13), r.uniform(2.5, 5),
                           int(r.integers(1e9)), lobes=6, amp=0.35)
            if sl is not None:
                taches[sl] |= m
    ombre_c, corps, vif = FEUIL[clair]
    C[taches & zone] = corps
    C[taches & haut] = vif
    return M


# fond sombre sous les buissons
for x in range(0, 360):
    C[int(bord_gauche(x)) + 10:, x] = OMBRE[2]
for x in range(600, W):
    C[int(bord_droit(x) + 10 + max(0, 660 - x) * 1.2):, x] = OMBRE[2]
massif(bord_gauche, -10, 350, 230, 61, ["ocre", "olive", "vert", "sombre", "sombre"], taille=(6, 13))
massif(bord_droit, 620, 970, 260, 62, ["ocre", "olive", "vert", "sombre", "sombre"], taille=(6, 13))

# sapin de premier plan à droite : silhouette sombre, puis étages éclairés
C[sapin(752, -10, 480, 200, 69, etages=10) & (Y < 384 + np.round(6 * np.sin(X / 5.0) + 4 * np.sin(X / 13.0)))] = OMBRE[0]
tronc(758, 11, -1, 70, conique=0.05, branches=2, y_bas=500)
for cy, cx, rx, ry, g, cl in [(20, 735, 70, 22, 71, "olive_sombre"), (70, 742, 58, 18, 72, "olive_sombre"),
                              (118, 728, 76, 22, 73, "ocre_sombre"), (165, 742, 60, 17, 74, "olive_sombre"),
                              (205, 722, 78, 22, 75, "ocre_sombre"), (250, 738, 64, 17, 76, "olive_sombre"),
                              (292, 718, 74, 20, 77, "ocre_sombre"), (338, 730, 58, 15, 78, "olive_sombre")]:
    branchage(cx, cy, rx, ry, g, cl, cote=1 if cx < 480 else -1)

for x0, l, g in [(802, 30, 81), (842, 15, 82), (894, 32, 83), (944, 22, 84)]:
    tronc(x0, l, -1, g)
for x0, l, g in [(14, 42, 85), (72, 22, 86), (110, 30, 87), (166, 16, 88)]:
    tronc(x0, l, 1, g)

# feuillages accrochés aux troncs et cimes du haut
for cx, cy, rx, ry, g, cl in [(90, 12, 150, 30, 90, "olive_sombre"), (235, 22, 75, 18, 91, "olive_sombre"),
                              (160, 78, 62, 16, 92, "olive_sombre"), (205, 140, 40, 11, 93, "ocre_sombre"),
                              (40, 120, 55, 14, 94, "olive_sombre"), (870, 14, 140, 36, 95, "olive_sombre"),
                              (935, 100, 55, 15, 96, "olive_sombre"), (872, 170, 44, 12, 97, "olive_sombre"),
                              (30, 215, 45, 12, 98, "olive_sombre"), (125, 200, 38, 10, 99, "ocre_sombre"),
                              (70, 290, 36, 9, 100, "olive_sombre"), (150, 270, 26, 8, 101, "olive_sombre"),
                              (700, 12, 70, 18, 102, "olive_sombre"), (925, 240, 40, 10, 103, "ocre_sombre")]:
    branchage(cx, cy, rx, ry, g, cl, cote=1 if cx < 480 else -1)

# racines à droite
for (xa, ya, xb, yb) in [(905, 470, 735, 540), (836, 482, 790, 540), (812, 468, 750, 525)]:
    C[ligne(xa, ya, xb, yb, 5)] = TRONC[1]
    C[ligne(xa, ya - 1, xb, yb - 1, 1)] = TRONC[3]
for (xa, ya, xb, yb) in [(40, 470, 0, 520), (58, 480, 120, 540)]:
    C[ligne(xa, ya, xb, yb, 5)] = TRONC[1]
    C[ligne(xa, ya - 1, xb, yb - 1, 1)] = TRONC[3]

# premier plan bas : touffes sombres devant les pieds des arbres, rive du bas
massif(lambda x: 478 + 10 * math.sin(x / 15.0), -10, 300, 40, 63, ["vert", "sombre", "sombre"], taille=(9, 16))
massif(lambda x: 465 + 10 * math.sin(x / 13.0), 680, 970, 45, 64, ["vert", "sombre", "sombre"], taille=(9, 16))
# ---------------------------------------------------------------- sortie
img = Image.fromarray(C)
sortie = os.path.join(ICI, "foret-lac.png")
img.save(sortie)
couleurs = len(np.unique(C.reshape(-1, 3), axis=0))
print("écrit", sortie, "-", couleurs, "couleurs")

ref = Image.open(os.path.join(ICI, "foret-lac-reference.png")).convert("RGB").resize((W, H), Image.NEAREST)
cote = Image.new("RGB", (W * 2 + 8, H), (20, 20, 24))
cote.paste(ref, (0, 0))
cote.paste(img, (W + 8, 0))
cote.save(os.path.join(ICI, "foret-lac-comparaison.png"))

godot = os.path.join(RACINE, "apercu-jeu", "essais")
if os.path.isdir(godot):
    img.save(os.path.join(godot, "foret-lac.png"))
    print("copié dans", godot)
if len(sys.argv) > 1:
    img.resize((W * 2, H * 2), Image.NEAREST).save(sys.argv[1])
