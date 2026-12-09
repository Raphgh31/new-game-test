"""Fonds de parallaxe des salles (plans P0 à P3) et premier plan (P5).

Chaque salle a ses propres images, composées ici à partir d'une réserve de dessins (les mêmes générateurs que le
plan jouable, à des tailles plus petites) : mêmes familles, compositions différentes. Plus le plan est loin, plus
il perd en détail, en contraste et en saturation, et plus il glisse vers la couleur de la brume du secteur.

Godot (Parallax2D, mesuré le 9 décembre 2026) : un élément placé en (x, y) dans un plan d'échelle (sx, sy) apparaît
à l'écran en (x − caméra_x · sx, y − caméra_y · sy). Une salle de L × H demande donc une image de
960 + (L − 960) · sx sur 540 + (H − 540) · sy.
"""
import functools
import math

import numpy as np

import toile as T
import flore as F
import pierres as P
import habitat as Hb
from palette_decor import R, SECTEURS

ECHELLES = {"p0": (0.03, 0.02), "p1": (0.15, 0.08), "p2": (0.30, 0.16), "p3": (0.55, 0.32), "p5": (1.15, 1.08)}
# brume (0 = couleurs du plan jouable, 1 = couleur de la brume) et contraste par plan
BRUME = {"p1": (0.78, 0.35), "p2": (0.58, 0.55), "p3": (0.36, 0.75)}


def taille_plan(plan, L, H):
    sx, sy = ECHELLES[plan]
    return int(math.ceil(960 + (L - 960) * sx)) + 2, int(math.ceil(540 + (H - 540) * sy)) + 2


# --- Réserve de dessins (mis en cache : la même graine ne se dessine qu'une fois) ---------------------------
@functools.lru_cache(maxsize=None)
def _parapluie(g, h, l, feuille="feuille"):
    return F.parapluie(g, h, l, feuille=feuille)


@functools.lru_cache(maxsize=None)
def _racines(g, l, h, sombre=0.0):
    return F.arbre_racines(g, l, h, sombre=sombre)


@functools.lru_cache(maxsize=None)
def _verre(g, h):
    img, seve, a = F.verre(g, h)
    out = img.copy()
    T.coller(out, seve, 0, 0)
    return out, a


@functools.lru_cache(maxsize=None)
def _lanternes(g, h, l, fruits=False):
    img, att, a = F.arbre_lanternes(g, h, l, fruits=fruits)
    out = img.copy()
    for i, (x, y) in enumerate(att):
        c, ca = F.capsule(g * 10 + i, mure=(i % 3 != 0), fruit=fruits)
        T.coller(out, c, x - ca[0], y)
    return out, a


@functools.lru_cache(maxsize=None)
def _cote(g, h, sens):
    return P.cote(g, h, 0.35, max(8, h // 9), sens=sens)


@functools.lru_cache(maxsize=None)
def _mur(g, l, h):
    return P.mur_courbe(g, l, h, 2)


@functools.lru_cache(maxsize=None)
def _coque(g, l, h):
    return Hb.coque(g, l, h)


@functools.lru_cache(maxsize=None)
def _nid(g, l, h):
    return Hb.nid_racines(g, l, h, lueur=(g % 2 == 0))


@functools.lru_cache(maxsize=None)
def _arbre_heros(h):
    return Hb.grand_arbre_heros(7, int(h * 0.72), h)


@functools.lru_cache(maxsize=None)
def _tour(h):
    return P.tour(8, int(h * 0.62), h)


def _poser(dst, sprite, x, y, brume, t, contraste, miroir=False):
    img, (ax, ay) = sprite
    if miroir:
        img = T.miroir(img)
        ax = img.shape[1] - 1 - ax
    img = T.brumer(img, brume, t, contraste)
    T.coller(dst, img, int(x - ax), int(y - ay))


# --- Ciel ---------------------------------------------------------------------------------------------------
def ciel(L, H, secteur, graine):
    w, h = taille_plan("p0", L, H)
    cfg = SECTEURS[secteur]
    haut, bas = T.hexa(cfg["ciel"][0]), T.hexa(cfg["ciel"][1])
    img = T.toile(w, h)
    n = 9
    bandes = [T.melange(haut, bas, (i / (n - 1)) ** 0.9) for i in range(n)]
    yy = np.arange(h) / max(1, h - 1) * (n - 1)
    seuil = np.tile(T.BAYER4, (h // 4 + 1, w // 4 + 1))[:h, :w]
    base = np.floor(yy).astype(int)
    frac = yy - base
    idx = np.clip(base[:, None] + (seuil < (frac[:, None] - 0.5) * 2).astype(int) * (frac[:, None] > 0.5), 0, n - 1)
    img[..., :3] = np.array(bandes, dtype=np.uint8)[idx]
    img[..., 3] = 255
    rng = np.random.default_rng(graine)
    # le soleil, voilé (une tache ronde plus claire, tramée), haut à gauche
    if secteur not in ("bois", "interieur"):
        sx, sy, r = w * rng.uniform(0.12, 0.35), h * rng.uniform(0.12, 0.25), 46
        yy2, xx2 = np.mgrid[0:h, 0:w]
        d = np.sqrt((xx2 - sx) ** 2 + (yy2 - sy) ** 2) / r
        soleil = T.hexa(cfg["soleil"])
        for lim, t in ((2.6, 0.18), (1.6, 0.35), (1.0, 0.7)):
            m = (d < lim) & (seuil < (1.0 if lim < 2 else 0.5))
            img[m, :3] = np.array([T.melange(tuple(c), soleil, t) for c in img[m, :3]], dtype=np.uint8) if m.any() else img[m, :3]
    # nuages : des bancs aplatis, deux tons
    for _ in range(int(rng.integers(3, 7))):
        cx, cy = rng.uniform(0, w), rng.uniform(h * 0.08, h * 0.5)
        m = T.masque(w, h)
        for k in range(int(rng.integers(3, 7))):
            m |= T.ellipse(w, h, cx + rng.uniform(-60, 60), cy + rng.uniform(-6, 6), rng.uniform(20, 55), rng.uniform(4, 10))
        clair = T.melange(bas, (255, 252, 240), 0.35)
        ombre = T.melange(bas, haut, 0.35)
        img[m, :3] = clair
        dessous = m & ~np.roll(m, -3, axis=0)
        img[dessous, :3] = ombre
    return img


# --- Sols des plans (collines, horizon) --------------------------------------------------------------------
def _sol(img, y_moy, ampl, couleur, clair, graine, bosses=True):
    h, w = img.shape[:2]
    rng = np.random.default_rng(graine)
    xs = np.arange(w)
    b = T.bruit(w, 4, 90, graine)[1] if bosses else np.zeros(w)
    b2 = T.bruit(w, 4, 18, graine + 1)[1]
    ligne = y_moy + (b - 0.5) * ampl * 2 + (b2 - 0.5) * ampl * 0.4
    yy = np.arange(h)[:, None]
    m = yy >= ligne[None, :]
    img[m, :3] = couleur
    img[m, 3] = 255
    haut = m & ~np.roll(m, 1, axis=0)
    img[haut, :3] = clair
    return ligne


# --- Composition d'un plan ----------------------------------------------------------------------------------
def plan(nom, L, H, secteur, graine, recette, reperes=()):
    """recette : liste de (famille, nombre, tailles) ; reperes : liste de (type, x relatif, échelle)."""
    w, h = taille_plan(nom, L, H)
    img = T.toile(w, h)
    cfg = SECTEURS[secteur]
    brume = T.hexa(cfg["brume"])
    t, contraste = BRUME[nom]
    rng = np.random.default_rng(graine)
    # hauteur de l'horizon de ce plan (fraction de la hauteur de l'image)
    horizon = {"p1": 0.66, "p2": 0.76, "p3": 0.9}[nom]
    if secteur in ("hauteurs",):
        horizon += 0.08                    # on domine : la forêt est plus bas
    y_sol = h * horizon
    coul_sol = T.melange(T.brumer_couleur(R["feuille"][1], brume, t), (0, 0, 0), 0.0)
    clair_sol = T.brumer_couleur(R["feuille"][4], brume, t)
    # repères d'abord (les plus loin)
    for (type_, xr, ech) in reperes:
        x = xr * w
        if type_ == "arbre_heros":
            _poser(img, _arbre_heros(int(560 * ech)), x, y_sol + 6, brume, t * 0.9, contraste)
        elif type_ == "tour":
            _poser(img, _tour(int(300 * ech)), x, y_sol + 4, brume, t * 0.9, contraste)
        elif type_ == "arche":
            _poser(img, P.arche(9, int(400 * ech), int(320 * ech)), x, y_sol + 4, brume, t, contraste)
        elif type_ == "noeud":
            for k in range(3):
                _poser(img, _racines(40 + k, int(260 * ech), int(320 * ech)), x + (k - 1) * 120 * ech, y_sol + 6, brume, t, contraste, k == 1)
            for k in range(4):
                _poser(img, _coque(50 + k, int(36 * ech + 10), int(46 * ech + 12)), x + (k - 1.5) * 70 * ech, y_sol - 200 * ech + k * 20, brume, t, contraste)
        elif type_ == "verger":
            for k in range(4):
                _poser(img, _lanternes(60 + k, int(150 * ech), int(150 * ech), True), x + (k - 1.5) * 90 * ech, y_sol + 4, brume, t, contraste)
        elif type_ == "formes_est":
            # de grandes formes au loin, à l'est : des côtes de pierre géantes à demi enfouies
            for k in range(3):
                _poser(img, _cote(70 + k, int(260 * ech) - k * 30, 1 - 2 * (k % 2)), x + k * 110 * ech, y_sol + 10, brume, t * 1.05, contraste * 0.8)
        elif type_ == "cascade":
            m = T.polygone(w, h, [(x - 14 * ech, y_sol - 220 * ech), (x + 14 * ech, y_sol - 220 * ech), (x + 22 * ech, y_sol), (x - 22 * ech, y_sol)])
            img[m, :3] = T.brumer_couleur(R["eau"][5], brume, t * 0.8)
            img[m, 3] = 255
            stries = m & (np.arange(w)[None, :] % 4 == 0)
            img[stries, :3] = T.brumer_couleur(R["eau"][6], brume, t * 0.8)
    # familles de la recette
    for (famille, nombre, tailles) in recette:
        for i in range(nombre):
            x = (i + rng.uniform(0.1, 0.9)) / nombre * w
            taille = tailles[int(rng.integers(0, len(tailles)))]
            g = int(rng.integers(0, 40))
            mir = rng.random() < 0.5
            base = y_sol + rng.uniform(2, 14)
            if famille == "parapluie":
                spr = _parapluie(g % 12, taille, int(taille * rng.uniform(0.5, 0.65)))
            elif famille == "parapluie_or":
                spr = _parapluie(g % 12, taille, int(taille * 0.55), "feuille_or")
            elif famille == "racines":
                spr = _racines(g % 8, int(taille * 0.8), taille, -0.1 if secteur == "bois" else 0.0)
            elif famille == "verre":
                spr = _verre(g % 6, taille)
            elif famille == "lanternes":
                spr = _lanternes(g % 6, taille, int(taille * 0.9))
            elif famille == "fruitier":
                spr = _lanternes(g % 6, taille, int(taille * 1.0), True)
            elif famille == "cote":
                spr = _cote(g % 6, taille, 1 if mir else -1)
                mir = False
            elif famille == "mur":
                spr = _mur(g % 4, int(taille * 1.4), taille)
            elif famille == "coque":
                spr = _coque(g % 6, int(taille * 0.7), taille)
                base = y_sol - rng.uniform(80, 200) * (h / 540)
            elif famille == "nid":
                spr = _nid(g % 4, int(taille * 1.4), taille)
            elif famille == "voile":
                spr = F.voile(g, int(taille), max(6, int(taille / 6)), "voile" if g % 2 else "mauve")
                base = y_sol - rng.uniform(40, 160)
            else:
                continue
            _poser(img, spr, x, base, brume, t, contraste, mir)
    ligne = _sol(img, y_sol + 8, {"p1": 10, "p2": 14, "p3": 18}[nom], coul_sol, clair_sol, graine + 5)
    # brume au pied du plan : une bande tramée qui l'adoucit
    seuil = np.tile(T.BAYER4, (h // 4 + 1, w // 4 + 1))[:h, :w]
    for k, (dy, a) in enumerate(((-26, 0.25), (-14, 0.5), (-4, 0.75))):
        yy = np.arange(h)[:, None]
        m = (yy > y_sol + dy) & (img[..., 3] > 0) & (seuil < a)
        img[m, :3] = np.array(T.melange(brume, tuple(R["feuille"][1]), 0.25 * (1 - k / 3)), dtype=np.uint8)
    return img


RECETTES = {
    "lisiere": {
        "p1": [("parapluie", 7, (140, 170, 200))],
        "p2": [("parapluie", 6, (220, 260)), ("verre", 2, (180,)), ("voile", 3, (40,))],
        "p3": [("parapluie", 4, (330, 380)), ("racines", 1, (300,))],
    },
    "bassin": {
        "p1": [("parapluie", 5, (150, 180)), ("racines", 2, (160,))],
        "p2": [("racines", 3, (240, 280)), ("parapluie", 3, (240,))],
        "p3": [("racines", 3, (360, 420)), ("verre", 1, (260,))],
    },
    "pierres": {
        "p1": [("cote", 4, (110, 150)), ("parapluie", 3, (150,))],
        "p2": [("mur", 2, (110,)), ("cote", 3, (180, 220)), ("parapluie", 2, (240,))],
        "p3": [("cote", 3, (260, 320)), ("verre", 1, (280,)), ("racines", 1, (360,))],
    },
    "noeud": {
        "p1": [("racines", 4, (180, 220))],
        "p2": [("racines", 3, (280, 320)), ("coque", 4, (50, 60)), ("nid", 1, (70,))],
        "p3": [("racines", 2, (420, 460)), ("coque", 3, (80,)), ("nid", 2, (90,))],
    },
    "foyer": {
        "p1": [("parapluie", 6, (150, 190))],
        "p2": [("parapluie", 4, (240, 280)), ("lanternes", 2, (180,))],
        "p3": [("parapluie", 3, (340, 380)), ("lanternes", 2, (240,))],
    },
    "verger": {
        "p1": [("parapluie_or", 6, (150, 180))],
        "p2": [("fruitier", 5, (170, 200)), ("voile", 3, (40,))],
        "p3": [("fruitier", 4, (240, 280)), ("parapluie", 1, (360,))],
    },
    "hauteurs": {
        "p1": [("parapluie", 12, (90, 110, 130))],
        "p2": [("verre", 3, (240, 280)), ("parapluie", 3, (220,))],
        "p3": [("parapluie", 3, (380, 420)), ("verre", 1, (320,))],
    },
    "bois": {
        "p1": [("racines", 5, (220, 260))],
        "p2": [("racines", 4, (340, 380)), ("cote", 1, (200,))],
        "p3": [("racines", 3, (480, 520))],
    },
    "est": {
        "p1": [("parapluie", 3, (130,))],
        "p2": [("parapluie", 3, (220, 250)), ("verre", 1, (200,))],
        "p3": [("parapluie", 2, (340,))],
    },
}


def premier_plan(L, H, secteur, graine, densite=1.0):
    """P5 : quelques silhouettes très sombres qui passent devant (feuilles, racines, herbes hautes), surtout en bas
    et sur les bords, jamais au milieu de l'écran à hauteur du héros."""
    w, h = taille_plan("p5", L, H)
    img = T.toile(w, h)
    rng = np.random.default_rng(graine)
    sombre = T.hexa("#121a19") if secteur != "interieur" else T.hexa("#140f0d")
    sombre2 = T.melange(sombre, (60, 74, 66), 0.25)
    n = max(2, int(w / 420 * densite))
    for i in range(n):
        x = (i + rng.uniform(0.15, 0.85)) / n * w
        sorte = 0 if rng.random() < 0.6 else 1
        m = T.masque(w, h)
        if sorte == 0:
            # grandes herbes / vrilles devant, depuis le bas
            for k in range(int(rng.integers(4, 9))):
                bx = x + rng.uniform(-30, 30)
                hh = rng.uniform(40, 110)
                inc = rng.uniform(-25, 25)
                m |= T.trait(w, h, T.courbe([(bx, h + 4), (bx + inc * 0.4, h - hh * 0.6), (bx + inc, h - hh)]), [5, 3, 1])
        else:
            # un éventail de grandes feuilles qui monte du bas (jamais de silhouette isolée en l'air)
            for k in range(int(rng.integers(3, 6))):
                a = math.radians(rng.uniform(-65, 65))
                L = rng.uniform(55, 110)
                bx, by = x + rng.uniform(-12, 12), h + 8
                tx, ty = bx + math.sin(a) * L, by - math.cos(a) * L
                mx, my = (bx + tx) / 2 + math.cos(a) * 8, (by + ty) / 2 + math.sin(a) * 8
                m |= T.trait(w, h, T.courbe([(bx, by), (mx, my), (tx, ty)]), [3, 13, 9, 1])
        img[m, :3] = sombre
        img[m, 3] = 255
        bordc = T.bord(m) & np.roll(~m, 1, axis=1)
        img[bordc, :3] = sombre2
    return img


# --- Intérieurs : le mur du fond (bois de cœur, racines, pierre, fibres) -------------------------------------
def mur_interieur(L, H, sorte, graine, ouvertures=(), largeur_cam=960):
    """Mur du fond d'un intérieur, à l'échelle 0,9 (presque collé au plan jouable). Couvre aussi les marges quand
    la salle est plus étroite que l'écran (la caméra est alors centrée). « ouvertures » : liste de
    (x, y, rx, ry) en pixels de salle, des trouées vers le dehors (ciel et feuillage, très clairs)."""
    marge = max(0, (largeur_cam - L) // 2)
    w, h = L + 2 * marge + 40, H + 40
    img = T.toile(w, h)
    rng = np.random.default_rng(graine)
    yy, xx = np.mgrid[0:h, 0:w]
    if sorte == "bois":
        # le cœur d'un tronc : des cernes ovales concentriques, très allongés, et des fibres verticales
        rp = R["racine"]
        cx, cy = w / 2 + rng.uniform(-60, 60), h * 0.45
        d = np.sqrt(((xx - cx) / 2.6) ** 2 + ((yy - cy) / 1.0) ** 2)
        b = T.bruit(w, h, 14, graine, octaves=2)
        anneaux = ((d + b * 30) / 9.0)
        idx = (np.floor(anneaux) % 3).astype(int)
        fibres = (T.bruit(w, h // 12 + 1, 1.5, graine + 1).repeat(12, axis=0)[:h] > 0.62)
        base = np.where(idx == 0, 2, np.where(idx == 1, 3, 2)) - fibres.astype(int)
        lim = (anneaux % 1) < 0.12
        base = np.where(lim, 1, base)
    elif sorte == "racines":
        # une paroi de racines qui descendent en faisceaux, presque parallèles, qui se croisent un peu
        rp = R["racine"]
        base = np.full((h, w), 1)
        for k in range(int(w / 14)):
            x0 = rng.uniform(-40, w + 40)
            pts = [(x0 + math.sin(j * 0.9 + k) * rng.uniform(10, 40), -20 + j * (h + 40) / 5) for j in range(6)]
            m = T.trait(w, h, T.courbe(pts), [rng.uniform(10, 26), rng.uniform(8, 18), rng.uniform(6, 14)])
            dd = T.distance(m, 6)
            base = np.where(m, np.clip(1 + (dd > 1) + (dd > 3) + (dd > 5), 0, 4), base)
    elif sorte == "pierre":
        # de grandes plaques courbes superposées (comme des vertèbres vues de l'intérieur), joints ondulés seulement
        rp = R["os"]
        b = T.bruit(w, h, 30, graine, octaves=1)
        onde = yy + np.sin(xx / 47.0 + yy / 90.0) * 14
        rang = (onde // 38).astype(int)
        base = 1 + ((rang % 2) == 0) + (b > 0.78)
        joint = (onde % 38) < 1.5
        ombre_j = ((onde % 38) >= 1.5) & ((onde % 38) < 4)
        base = np.where(joint, 0, np.where(ombre_j, np.maximum(0, base - 1), base))
    else:  # fibres : l'intérieur d'une coque tissée, des arcs concentriques autour du sommet
        rp = R["fibre"]
        d = np.sqrt((xx - w / 2) ** 2 + (yy + h * 0.2) ** 2)
        tresse = ((d + ((np.arctan2(yy + h * 0.2, xx - w / 2) * 40).astype(int) % 2) * 2) % 7) < 3.5
        b = T.bruit(w, h, 40, graine)
        base = np.where(tresse, 2, 1) + (b > 0.82)
    # assombrir vers les bords (et vers le bas) : l'intérieur se resserre
    dx = np.minimum(xx, w - 1 - xx) / (w * 0.5)
    vign = np.clip(dx * 2.2, 0, 1) * np.clip((h - yy) / (h * 0.3), 0, 1)
    base = np.clip(base - (vign < 0.35) - (vign < 0.15), 0, len(rp) - 1)
    base = np.clip(base, 0, 4)
    cols = np.array(rp, dtype=np.uint8)
    img[..., :3] = cols[base]
    # le mur du fond est sombre : on le tire vers la nuit (l'intérieur garde la vedette au plan jouable)
    img[..., :3] = (img[..., :3].astype(float) * 0.62).astype(np.uint8)
    img[..., 3] = 255
    for (ox, oy, rx, ry) in ouvertures:
        X, Y = ox + marge + 20, oy + 20
        m = T.ellipse(w, h, X, Y, rx, ry)
        ciel_ = T.hexa(SECTEURS["lisiere"]["ciel"][1])
        img[m, :3] = ciel_
        # feuillage vu par l'ouverture : des touffes plus sombres en bas, le ciel en haut
        f = m & (yy > Y + np.sin(xx / 9.0) * 4 + ry * 0.1)
        img[f, :3] = T.melange(R["feuille"][5], ciel_, 0.3)
        f2 = m & (yy > Y + np.sin(xx / 6.0 + 1) * 3 + ry * 0.45)
        img[f2, :3] = T.melange(R["feuille"][3], ciel_, 0.2)
        bord_ = T.dilater(m, 3) & ~m
        img[bord_, :3] = (np.array(rp[1]) * 0.8).astype(np.uint8)
    return img, marge + 20
