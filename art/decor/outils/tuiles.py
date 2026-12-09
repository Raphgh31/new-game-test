"""Jeux de tuiles de 16 px du Hameau des Ronces (un par matériau de secteur).

Chaque tuile « blob » (47 configurations de voisins) est peinte dans son contexte 3×3 (48 × 48 px) puis découpée
au centre : les bandes de bord (herbe sur le dessus, liseré sombre sur les flancs et dessous, intérieur qui
s'assombrit en profondeur) se raccordent donc d'une tuile à l'autre. Le bruit de texture est périodique (16 px)
pour que les coutures ne se voient pas.

Atlas (8 colonnes × 10 rangées de 16 px) :
  rangées 0 à 5 : les 47 tuiles blob (ordre de BLOBS) ; rangée 6 : variantes de l'intérieur plein (3) ;
  rangée 7 : plateformes traversables (gauche, milieu ×2, droite, seule), pentes douces a, b, c ;
  rangée 8 : pente d, puis herbes (habillage au-dessus des sols, 7) ; rangée 9 : racines pendantes (4), cailloux (4).
"""
import math

import numpy as np

import toile as T
from palette_decor import R

TUILE = 16
N, NE, E, SE, S, SW, W_, NW = 1, 2, 4, 8, 16, 32, 64, 128


def reduire(m):
    if not (m & N and m & E):
        m &= ~NE
    if not (m & S and m & E):
        m &= ~SE
    if not (m & S and m & W_):
        m &= ~SW
    if not (m & N and m & W_):
        m &= ~NW
    return m


BLOBS = sorted({reduire(m) for m in range(256)})          # 47 configurations
assert len(BLOBS) == 47

MATERIAUX = {
    # sol : rampe de l'intérieur ; surface : l'herbe ou la mousse du dessus ; bord : liseré ; plateforme ; pierres
    "lisiere":   dict(sol="terre", surface="sauge", plateforme="racine", cailloux="terre_claire", fleurs=("clochette", "seve_or")),
    "bassin":    dict(sol="vase", surface="mousse", plateforme="racine", cailloux="pierre_bleue", fleurs=("voile",)),
    "pierres":   dict(sol="os", surface="mousse", plateforme="os", cailloux="os", fleurs=("seve_or",), pierre=True),
    "noeud":     dict(sol="racine", surface="mousse", plateforme="racine", cailloux="terre_claire", fleurs=("capsule", "clochette"), fibres=True),
    "foyer":     dict(sol="terre", surface="feuille", plateforme="ecorce_pale", cailloux="terre_claire", fleurs=("fruit", "seve_or", "clochette")),
    "verger":    dict(sol="terre", surface="sauge", plateforme="ecorce_pale", cailloux="fruit", fleurs=("fruit", "capsule")),
    "hauteurs":  dict(sol="pierre_bleue", surface="sauge", plateforme="ecorce_pale", cailloux="pierre_bleue", fleurs=("voile", "mauve"), pierre=True),
    "bois":      dict(sol="terre", surface="mousse", plateforme="racine", cailloux="champi", fleurs=("champi",), sombre=True),
    "interieur": dict(sol="racine", surface="bois_sec", plateforme="bois_sec", cailloux="bois_sec", fleurs=(), fibres=True),
    "tour":      dict(sol="os", surface="os", plateforme="os", cailloux="os", fleurs=(), pierre=True),
}


def _contexte(masque9):
    """masque9 : 3×3 booléens → masque 48×48."""
    m = np.zeros((48, 48), dtype=bool)
    for j in range(3):
        for i in range(3):
            if masque9[j][i]:
                m[j * 16:(j + 1) * 16, i * 16:(i + 1) * 16] = True
    return m


def _masque9(b):
    return [[bool(b & NW), bool(b & N), bool(b & NE)], [bool(b & W_), True, bool(b & E)], [bool(b & SW), bool(b & S), bool(b & SE)]]


def _dist_haut(m):
    d = np.zeros(m.shape, dtype=int)
    run = np.full(m.shape[1], 40)          # hors du contexte, au-dessus : plein
    for y in range(m.shape[0]):
        run = np.where(m[y], run + 1, 0)
        d[y] = run
    return d


def peindre(m, mat, graine=0, variante=0, plein_dessus=False):
    """Peint le contexte 48×48 et rend le centre 16×16."""
    cfg = MATERIAUX[mat]
    sol = R[cfg["sol"]]
    surf = R[cfg["surface"]]
    img = T.toile(48, 48)
    d = T.distance(m, 16)
    dh = _dist_haut(m)
    # bruit de période 16 (une tuile) répété : le pixel 15 d'une tuile se raccorde au pixel 0 de la suivante
    bru = np.tile(T.bruit(16, 16, 5.4, graine + 1, periodique=True), (3, 3))
    bru2 = np.tile(T.bruit(16, 16, 2.7, graine + 2, periodique=True), (3, 3))
    n = len(sol)
    # intérieur : plus on s'enfonce, plus c'est sombre ; bandes irrégulières
    prof = d + (bru - 0.5) * 3.0
    sombre = cfg.get("sombre", False)
    # au cœur, deux tons seulement (jamais le plus sombre : le sol reste une matière, pas un trou), en strates
    # ondulées de période 16 (raccord parfait d'une tuile à l'autre)
    yy = np.arange(48)[:, None] + np.zeros((1, 48))
    strate = np.sin((yy + bru * 9.0 + bru2 * 5.0) * (2 * np.pi / 16.0)) > 0.6
    coeur = np.where(strate, max(1, n - 3), np.where(bru2 > 0.62, max(1, n - 5), max(1, n - 4)))
    idx = np.where(prof < 2.2, n - 2, np.where(prof < 4.5, n - 3, np.where(prof < 7, n - 4, coeur)))
    if cfg.get("pierre"):
        # pierre : de grandes plaques courbes, des fissures en arc
        fiss = (np.abs(np.sin((np.arange(48)[None, :] * 0.33 + np.arange(48)[:, None] * 0.12) + bru * 5)) < 0.09) & (d > 3)
        idx = np.where(fiss, np.maximum(0, idx - 2), idx)
    if cfg.get("fibres"):
        fib = (((np.arange(48)[:, None] + (bru2 * 6).astype(int)) % 5) == 0) & (d > 2)
        idx = np.where(fib, np.maximum(0, idx - 1), idx)
    tache = (bru2 > 0.72) & (d > 3)
    idx = np.where(tache, np.minimum(n - 1, idx + 1), idx)
    if sombre:
        idx = np.maximum(0, idx - 1)
    idx = np.clip(idx, 0, n - 1)
    cols = np.array(sol, dtype=np.uint8)
    img[m, :3] = cols[idx[m]]
    img[m, 3] = 255
    # bords exposés : liseré très sombre, puis un rang plus clair (la tranche éclairée)
    b1 = m & (d <= 1)
    b2 = m & (d == 2)
    img[b2, :3] = sol[min(n - 1, n - 2)]
    img[b1, :3] = sol[0]
    # le dessus : herbe ou mousse (bande irrégulière), liseré clair tout en haut
    if not plein_dessus:
        ep = 4 + (bru2 * 3).astype(int)
        herbe = m & (dh <= ep)
        ns = len(surf)
        hidx = np.where(dh <= 1, ns - 2, np.where(dh <= 2, ns - 3, np.where(dh <= 4, ns - 4, ns - 5)))
        if sombre:
            hidx = np.maximum(0, hidx - 1)
        img[herbe, :3] = np.array(surf, dtype=np.uint8)[np.clip(hidx[herbe], 0, ns - 1)]
        # pointes d'herbe qui « mordent » dans la terre sous la bande
        pointes = m & (dh == ep + 1) & (bru > 0.55)
        img[pointes, :3] = surf[max(0, ns - 5)]
        # liseré éclairé : les deux premiers pixels, plus clairs du côté du soleil (gauche)
        haut1 = m & (dh == 1)
        img[haut1, :3] = surf[ns - 1]
        bordg = haut1 & (bru > 0.6)
        img[bordg, :3] = surf[ns - 2]
    # cailloux enchâssés (variante : positions différentes, loin des coutures)
    rng = np.random.default_rng(1000 + variante * 7 + graine)
    cail = R[cfg["cailloux"]]
    # (des pierres enfouies, à peine plus claires que la terre : on les devine, elles ne font pas motif)
    for _ in range(variante % 3):
        x, y = 16 + int(rng.integers(3, 12)), 16 + int(rng.integers(5, 12))
        if d[y, x] > 4:
            mc = T.ellipse(48, 48, x, y, rng.uniform(2.0, 3.4), rng.uniform(1.3, 2.2))
            mc &= m & (d > 3)
            img[mc, :3] = sol[min(n - 1, max(1, n - 2))]
            img[T.bord(mc) & mc & ~np.roll(mc, 1, axis=0), :3] = sol[min(n - 1, n - 2)]
    return img[16:32, 16:32].copy()


def tuile_blob(b, mat, graine=0, variante=0):
    return peindre(_contexte(_masque9(b)), mat, graine, variante)


def tuile_pente(code, mat, graine=0):
    """Pentes douces (1 pour 2) : a monte vers la droite (bas), b monte vers la droite (haut), c et d en miroir."""
    m = np.zeros((48, 48), dtype=bool)
    m[32:, :] = True
    yy, xx = np.mgrid[0:48, 0:48]
    if code in ("a", "b"):
        # la ligne passe par (16, 32) pour a, par (16, 24) pour b ; pente -0,5
        y0 = 32 if code == "a" else 24
        ligne = y0 - (xx - 16) * 0.5
    else:
        y0 = 32 if code == "d" else 24
        ligne = y0 - (32 - xx) * 0.5
    m |= yy >= np.floor(ligne)
    return peindre(m, mat, graine)


def plateforme(position, mat):
    """Plateforme traversable : un rondin de racine (ou une dalle) dans le haut de la tuile (7 px)."""
    rp = R[MATERIAUX[mat]["plateforme"]]
    img = T.toile(16, 16)
    m = np.zeros((16, 16), dtype=bool)
    m[1:7, :] = True
    if position in ("g", "seul"):
        m[1, 0:2] = m[6, 0:2] = False
        m[1:7, 0] = False
        m[2:6, 0] = True
    if position in ("d", "seul"):
        m[1, 14:] = m[6, 14:] = False
        m[1:7, 15] = False
        m[2:6, 15] = True
    T.ombrer(img, m, rp, rayon=2.5, force=2.4, trame=False)
    # fibres du bois / joints de la dalle
    for x in range(1, 15, 5 if position != "m2" else 4):
        img[4, x:x + 2, :3] = rp[2]
    if position in ("g", "seul"):
        img[3:5, 1, :3] = rp[2]
    # petites radicelles sous le rondin
    if position in ("m", "m2"):
        for x in (4, 11) if position == "m" else (7,):
            for y in range(7, 7 + (3 if x != 11 else 2)):
                img[y, x, :3] = rp[1]
                img[y, x, 3] = 255
    return img


def herbe(mat, k):
    """Habillage posé AU-DESSUS d'une tuile de sol : brins, vrilles naines, fleurs (le bas de la tuile)."""
    cfg = MATERIAUX[mat]
    surf = R[cfg["surface"]]
    rng = np.random.default_rng(500 + k * 13 + hash(mat) % 97)
    img = T.toile(16, 16)
    n = int(rng.integers(3, 9))
    for _ in range(n):
        x = rng.uniform(0.5, 15.5)
        h = rng.uniform(2, 9 if k < 5 else 12)
        inc = rng.uniform(-2.5, 2.5)
        for j in range(int(h)):
            px = int(round(x + inc * j / max(1, h)))
            py = 15 - j
            if 0 <= px < 16:
                img[py, px, :3] = surf[max(0, len(surf) - 2 - (j * 3) // max(1, int(h)) - (1 if inc < 0 else 0))]
                img[py, px, 3] = 255
    if cfg["fleurs"] and k % 3 == 1:
        rp = R[cfg["fleurs"][k % len(cfg["fleurs"])]]
        x, y = int(rng.integers(3, 13)), int(rng.integers(5, 10))
        for dx, dy in ((0, 0), (1, 0), (-1, 0), (0, -1)):
            img[y + dy, x + dx, :3] = rp[-2] if (dx, dy) != (0, 0) else rp[-1]
            img[y + dy, x + dx, 3] = 255
        for yy in range(y + 1, 16):
            img[yy, x, :3] = surf[2]
            img[yy, x, 3] = 255
    if k == 6:
        # une crosse de vrille naine
        for a in np.linspace(0, 4.5, 14):
            r = 3.5 - a * 0.6
            px, py = int(8 + r * math.cos(a)), int(8 - r * math.sin(a))
            img[py, px, :3] = surf[3]
            img[py, px, 3] = 255
        for yy in range(9, 16):
            img[yy, 8, :3] = surf[2]
            img[yy, 8, 3] = 255
    return img


def pendant(mat, k):
    """Habillage SOUS un plafond : radicelles, mousse qui pend."""
    cfg = MATERIAUX[mat]
    rng = np.random.default_rng(900 + k * 17 + hash(mat) % 89)
    img = T.toile(16, 16)
    rp = R["racine"] if not cfg.get("pierre") else R["mousse"]
    for _ in range(int(rng.integers(1, 4))):
        x = rng.uniform(1, 15)
        L = rng.uniform(4, 15)
        for j in range(int(L)):
            px = int(round(x + math.sin(j * 0.5 + x) * 0.8))
            if 0 <= px < 16:
                img[j, px, :3] = rp[2 + (j < 3)]
                img[j, px, 3] = 255
    if k == 3:
        img[0:3, 3:12, :3] = R["mousse"][2]
        img[0:3, 3:12, 3] = 255
        img[3, 5:9, :3] = R["mousse"][1]
        img[3, 5:9, 3] = 255
    return img


def caillou(mat, k):
    cfg = MATERIAUX[mat]
    rng = np.random.default_rng(300 + k)
    img = T.toile(16, 16)
    rp = R[cfg["cailloux"]]
    for _ in range(1 + k % 3):
        x, w_, h_ = rng.uniform(4, 12), rng.uniform(2, 4.5), rng.uniform(1.5, 3)
        m = T.ellipse(16, 16, x, 15 - h_, w_, h_)
        T.ombrer(img, m, rp, rayon=1.5, force=1.6, trame=False)
    return img


def atlas(mat, graine=0):
    """Rend l'image de l'atlas (128 × 160) et la description (indices)."""
    img = T.toile(8 * TUILE, 10 * TUILE)

    def poser(t, col, rang):
        img[rang * TUILE:(rang + 1) * TUILE, col * TUILE:(col + 1) * TUILE] = t

    for i, b in enumerate(BLOBS):
        poser(tuile_blob(b, mat, graine, variante=0), i % 8, i // 8)
    for v in range(3):
        poser(tuile_blob(255, mat, graine, variante=v + 2), v, 6)
    for i, p in enumerate(("g", "m", "m2", "d", "seul")):
        poser(plateforme(p, mat), i, 7)
    for i, c in enumerate(("a", "b", "c")):
        poser(tuile_pente(c, mat, graine), 5 + i, 7)
    poser(tuile_pente("d", mat, graine), 0, 8)
    for k in range(7):
        poser(herbe(mat, k), 1 + k, 8)
    for k in range(4):
        poser(pendant(mat, k), k, 9)
        poser(caillou(mat, k), 4 + k, 9)
    desc = {
        "blobs": {str(b): [i % 8, i // 8] for i, b in enumerate(BLOBS)},
        "plein_variantes": [[0, 6], [1, 6], [2, 6]],
        "plateformes": {"g": [0, 7], "m": [1, 7], "m2": [2, 7], "d": [3, 7], "seul": [4, 7]},
        "pentes": {"a": [5, 7], "b": [6, 7], "c": [7, 7], "d": [0, 8]},
        "herbes": [[1 + k, 8] for k in range(7)],
        "pendants": [[k, 9] for k in range(4)],
        "cailloux": [[4 + k, 9] for k in range(4)],
    }
    return img, desc
