"""Essai de décor inventé (10 décembre 2026) : rivière au coucher du soleil.

Ambiance et lumières tirées de foret-lac-reference.png, composition inventée : soleil bas à gauche, rivière
en S vers le spectateur, crête boisée à droite, grand sapin seul, arbre mort, branche qui entre par le haut.
Fonctions reprises de foret_lac.py.

    uv run --with pillow --with numpy python art/decors/essais/riviere.py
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

def niveau_ciel():
    niv = np.zeros((H, W), int)
    for i, b in enumerate(BORNES):
        vague = np.round(2 * np.sin(X / 41.0 + i * 1.7)).astype(int)
        niv[Y >= b + vague] = i
    d2 = (X - soleil_c[0]) ** 2 + (Y - soleil_c[1]) ** 2
    niv = niv + (d2 <= R_HALO2 ** 2) + (d2 <= R_HALO1 ** 2)
    return np.clip(niv, 0, len(CIEL) - 1), d2 <= R_DISQUE ** 2

def trait(x0, x1, y, h, decal=-3):
    """Trait de nuage : la couleur du ciel local assombrie de `decal` crans (sur le soleil : beige rosé)."""
    x0, x1, y = int(x0 * S), int(x1 * S), int(y * S)
    h = int(h * 1.5)
    sl = (slice(y, y + h), slice(max(x0, 0), min(x1, W)))
    niv = np.clip(NIV[sl] + decal, 0, len(CIEL) - 1)
    bloc = np.array(CIEL)[niv]
    bloc[DISQUE[sl]] = TRAIT_SUR_SOLEIL
    C[sl] = bloc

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

LACA = np.array(LAC).astype(int)


def plus_proche(px, pal):
    d = ((px[..., None, :].astype(int) - pal[None, None, :, :]) ** 2).sum(-1)
    return pal[d.argmin(-1)].astype(np.uint8)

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


def massif(bord, x0, x1, n, graine, teintes, taille=(8, 18), fond=None):
    """Buissons : touffes sous le bord `bord(x)`, de haut en bas ; la teinte suit la profondeur."""
    r = rgen(graine)
    pts = []
    for _ in range(n):
        x = r.uniform(x0, x1)
        haut = bord(x)
        prof = r.uniform(0, 1) ** 1.6
        bas = fond(x) if fond else H + 10
        if bas <= haut:
            continue
        y = haut + prof * (bas - haut)
        pts.append((y, x, prof))
    pts.sort()
    for y, x, prof in pts:
        k = min(int(prof * len(teintes) * 1.6), len(teintes) - 1)
        rx = r.uniform(*taille) * (1 + prof * 0.5)
        ry = rx * r.uniform(0.5, 0.7)
        sl, m = touffe(x, y, rx, ry, int(r.integers(1e9)), lobes=int(r.integers(4, 7)), amp=0.22)
        if sl is not None:
            peindre_touffe(sl, m, teintes[k], lum=2 if k == 0 else 1, ombre=2)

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



# =====================================================================================================
# SCÈNE INVENTÉE : soleil bas à gauche, rivière en S vers le spectateur, crête boisée qui monte à droite,
# grand sapin seul à droite, arbre mort penché, branche qui entre par le haut à gauche, îlot, oiseaux.
# =====================================================================================================
S = 1  # coordonnées du jeu
soleil_c = (300, 296)
BORNES = [0, 30, 66, 110, 160, 212, 258, 300]
R_DISQUE, R_HALO1, R_HALO2 = 58, 108, 158
NIV, DISQUE = niveau_ciel()
for i, c in enumerate(CIEL):
    C[NIV == i] = c
C[DISQUE] = SOLEIL

for t in [(0, 220, 18, 6), (40, 160, 30, 4), (330, 620, 26, 7), (400, 560, 36, 4), (640, 960, 48, 7),
          (700, 900, 58, 4), (120, 360, 92, 6), (180, 300, 102, 4), (480, 720, 120, 6), (0, 120, 150, 5),
          (200, 420, 200, 5), (360, 470, 262, 4), (150, 250, 240, 4), (560, 700, 170, 5)]:
    trait(*t)
for n in [(720, 222, 280, 4, 1), (880, 176, 200, 4, 2), (560, 250, 170, 3, 3), (190, 128, 130, 3, 4),
          (450, 86, 150, 3, 5), (40, 210, 90, 2, 6)]:
    nuage2(*n)

# oiseaux
for (bx, by, e) in [(430, 150, 3), (452, 162, 2), (470, 143, 3), (405, 172, 2), (492, 158, 2)]:
    for k in range(e + 1):
        C[by - k, bx - e + k - e] = hx("#4a3438")
        C[by - k, bx + e - k + e] = hx("#4a3438")
        C[by, bx - 1:bx + 2] = hx("#4a3438")

HORIZON = 330


def crete(x0, x1, profil, hmin, hmax, pas, graine, coul, brume=None, hbrume=0, larg=(0.42, 0.55), ombre=None):
    """Arbres plantés le long d'un profil de colline, et la colline pleine dessous."""
    r = rgen(graine)
    sol = Y >= np.vectorize(profil)(X[0])[None, :]
    if "EAU_M" in globals():
        sol &= ~EAU_M
    poser(sol & (X >= x0) & (X < x1), coul, brume, hbrume, H)
    x = x0
    while x < x1:
        b = int(profil(x)) + int(r.integers(0, 4))
        h = int(r.integers(hmin, hmax))
        lb = int(h * r.uniform(*larg))
        om = np.zeros((H, W), bool) if ombre is not None else None
        m = sapin(x, b - h, b + 4, lb, int(r.integers(1e9)), ombres=om)
        C[m] = coul
        if ombre is not None:
            C[om & m & ((X + Y) % 2 == 0)] = ombre
            vers = 1 if x < soleil_c[0] else -1
            bord = m & ~np.roll(m, -vers, axis=1) & (Y < b - 10)
            idx = [i for i, c in enumerate(BRUME) if (c == coul).all()][0]
            C[bord] = BRUME[max(idx - 2, 0)]
        x += int(r.integers(*pas))


# collines pâles au loin, sous le soleil
crete(-10, 650, lambda x: HORIZON - 10 + 7 * math.sin(x / 70.0) - max(0, x - 450) * 0.15, 14, 42, (5, 9), 11,
      BRUME[0])
# crête qui monte à droite : trois plans de plus en plus proches et sombres
crete(380, 970, lambda x: HORIZON - 6 - max(0, x - 400) * 0.30, 30, 80, (7, 13), 12, BRUME[2])
crete(480, 970, lambda x: HORIZON + 6 - max(0, x - 500) * 0.25, 50, 120, (10, 18), 13, BRUME[4], ombre=BRUME[5])
crete(-10, 260, lambda x: HORIZON + 2 + max(0, 120 - x) * 0.25, 30, 90, (8, 14), 14, BRUME[3], ombre=BRUME[4])
crete(600, 970, lambda x: HORIZON + 24 - max(0, x - 620) * 0.12, 80, 190, (14, 24), 15, BRUME[7], ombre=BRUME[8])
crete(-10, 200, lambda x: HORIZON + 14 + max(0, 140 - x) * 0.2, 60, 140, (12, 20), 16, BRUME[6], ombre=BRUME[7])

# ---------------------------------------------------------------- eau : lac lointain + rivière en S
YS = [HORIZON, 360, 400, 450, 500, 541]
LS = [60, 200, 255, 285, 250, 200]
RS = [560, 575, 600, 655, 725, 790]
EAU_M = np.zeros((H, W), bool)
for y in range(HORIZON, H):
    l = np.interp(y, YS, LS) + 4 * math.sin(y / 9.0)
    rr = np.interp(y, YS, RS) + 4 * math.sin(y / 7.0 + 1)
    EAU_M[y, int(l):int(rr)] = True
LACA = np.array(LAC).astype(int)
r_eau = rgen(50)
src_img = C.copy()
dx = 0
for y in range(HORIZON, H):
    if (y - HORIZON) % 3 == 0:
        dx = int(r_eau.integers(-2, 3))
    src = max(2 * HORIZON - y - 1, 0)
    ligne_src = np.roll(src_img[src].astype(int), dx, axis=0)
    k = 0.24 + 0.42 * (y - HORIZON) / (H - HORIZON)  # l'eau proche reflète moins, plus sombre
    teinte = ligne_src * (1 - k) + np.array([30, 44, 50]) * k
    rang_eau = plus_proche(teinte[None], LACA)[0]
    C[y][EAU_M[y]] = rang_eau[EAU_M[y]]
# colonne de scintillement sous le soleil
for _ in range(420):
    y = int(r_eau.integers(HORIZON + 1, H))
    larg = 6 + (y - HORIZON) * 0.38
    x = int(r_eau.normal(soleil_c[0], larg * 0.55))
    L = int(r_eau.integers(3, 6 + (y - HORIZON) // 12))
    seg = slice(max(x, 0), min(x + L, W))
    ok = EAU_M[y, seg]
    C[y, seg][ok] = LAC[9] if r_eau.random() < 0.55 - (y - HORIZON) / 600 else LAC[8]
# rive lointaine : un fil sombre
C[HORIZON][EAU_M[HORIZON]] = LAC[4]

# îlot rocheux et ses sapins squelettes, avec reflet sombre
ilot = ((X - 470) / 46) ** 2 + ((Y - 421) / 7) ** 2 <= 1
ilot &= Y <= 421 + np.round(2 * np.sin(X / 6.0))
C[ilot] = LAC[1]
C[ilot & ~np.roll(ilot, 1, axis=0) & (X < 480)] = LAC[3]
for cx, haut, L, g in [(452, 360, 15, 31), (470, 344, 18, 32), (492, 372, 12, 33)]:
    m = sapin_maigre(cx, haut, 420, L, g)
    C[m] = BRUME[9]
    refl = np.zeros((H, W), bool)
    ys, xs = np.nonzero(m)
    yr = 2 * 421 - ys
    ok = (yr < H)
    refl[yr[ok], xs[ok]] = True
    C[refl & EAU_M & ~ilot & (Y % 3 != 0)] = LAC[2]

# ---------------------------------------------------------------- rives : terre sous l'horizon, bois des berges
TERRE = (Y >= HORIZON + 6) & ~EAU_M
C[TERRE & (X < 400)] = BRUME[8]
C[TERRE & (X >= 400)] = BRUME[9]
crete(-10, 290, lambda x: HORIZON + 30 + max(0, 160 - x) * 0.3, 40, 110, (10, 17), 17, BRUME[8], ombre=BRUME[9])
# ---------------------------------------------------------------- rive gauche (buissons) et rive droite
def bord_g(x):
    return 384 + 10 * math.sin(x / 21.0) + x * 0.1


for x in range(0, 330):
    yb = int(bord_g(x)) + 12
    C[yb:, x][~EAU_M[yb:, x]] = OMBRE[2]
massif(bord_g, -10, 320, 200, 61, ["ocre", "olive", "vert", "sombre", "sombre"], taille=(6, 13))

# rive droite : talus qui descend vers l'eau
def haut_d(x):  # haut du talus droit
    return 378 - (x - 560) * 0.05 + 5 * math.sin(x / 13.0)


def eau_d(x):  # le talus s'arrête au bord de l'eau (la rivière s'élargit vers le bas)
    return H + 10 if x > RS[-1] else np.interp(x, RS, YS)


crete(600, 820, lambda x: HORIZON + 44 - max(0, x - 560) * 0.02, 40, 100, (9, 15), 18, BRUME[9], ombre=BRUME[10])
for x in range(560, W):
    a, b = int(haut_d(x)) + 10, int(eau_d(x))
    if b > a:
        C[a:b, x] = OMBRE[2]
massif(haut_d, 560, 970, 240, 62, ["ocre", "olive", "vert", "sombre", "sombre"], taille=(6, 13), fond=eau_d)

# arbre mort penché, à contre-jour au bord de l'eau
r = rgen(70)
C[ligne(646, 470, 584, 268, 5)] = TRONC[0]
C[ligne(645, 470, 583, 268, 1)] = TRONC[3]
C[ligne(652, 474, 648, 478, 6)] = TRONC[0]
for (ya, L, s) in [(330, 26, -1), (300, 18, 1), (370, 22, 1), (395, 16, -1), (285, 12, -1)]:
    xa = 585 + (ya - 268) / 202 * 63
    C[ligne(xa, ya, xa + s * L, ya - L * 0.5, 2)] = TRONC[0]
    C[ligne(xa + s * L * 0.7, ya - L * 0.35, xa + s * (L * 0.7 + 5), ya - L * 0.35 - 7)] = TRONC[0]

# grand sapin seul à droite : silhouette, tronc, étages éclairés à gauche
C[sapin(842, -40, 470, 290, 71, etages=11) & (Y < 430 + np.round(6 * np.sin(X / 5.0)))] = OMBRE[0]
tronc(836, 13, -1, 72, conique=0.05, branches=0, y_haut=300, y_bas=520)
for i, cy in enumerate(range(10, 420, 40)):
    t = cy / 420
    rx = 40 + 110 * t
    cx = 842 - rx * 0.25 + (8 if i % 2 else -8)
    branchage(cx, cy, rx, 14 + 8 * t, 80 + i, "ocre_sombre" if i % 2 else "olive_sombre", cote=-1)

# branche qui entre par le haut à gauche, avec ses masses d'aiguilles qui pendent
tronc(-16, 38, 1, 73, conique=0.0, branches=3)
pts = [(-10, 46), (120, 62), (250, 70), (380, 58), (450, 64)]
for (xa, ya), (xb, yb) in zip(pts, pts[1:]):
    ep = max(3, int(12 - xa / 45))
    C[ligne(xa, ya, xb, yb, ep)] = OMBRE[0]
    C[ligne(xa, ya + ep - 1, xb, yb + ep - 1, 1)] = TRONC[3]
for cx, cy, rx, ry, g, cl in [(40, 30, 90, 28, 90, "olive_sombre"), (150, 78, 80, 20, 91, "ocre_sombre"),
                              (265, 86, 70, 18, 92, "olive_sombre"), (370, 74, 56, 15, 93, "ocre_sombre"),
                              (440, 72, 34, 10, 94, "olive_sombre"), (20, 150, 48, 14, 95, "olive_sombre")]:
    branchage(cx, cy, rx, ry, g, cl, cote=1)

# premier plan bas : touffes sombres
massif(lambda x: 485 + 10 * math.sin(x / 15.0), -10, 230, 50, 63, ["vert", "sombre", "sombre"], taille=(9, 16))
massif(lambda x: 470 + 10 * math.sin(x / 13.0), 760, 970, 50, 64, ["vert", "sombre", "sombre"], taille=(9, 16))

# ---------------------------------------------------------------- sortie
img = Image.fromarray(C)
img.save(os.path.join(ICI, "riviere.png"))
print("écrit riviere.png -", len(np.unique(C.reshape(-1, 3), axis=0)), "couleurs")
ref = Image.open(os.path.join(ICI, "foret-lac-reference.png")).convert("RGB").resize((W, H), Image.NEAREST)
cote = Image.new("RGB", (W * 2 + 8, H), (20, 20, 24))
cote.paste(ref, (0, 0))
cote.paste(img, (W + 8, 0))
cote.save(os.path.join(ICI, "riviere-comparaison.png"))
