"""Petit moteur de pixel art pour le décor (Le Hameau des Ronces).

Même principe que art/personnages/outils/moteur.py : des masques sur une grille, un ombrage par bandes nettes
tiré de rampes de couleurs fermées, un contour sélectif, jamais de lissage. En plus, pour le décor :
- un ombrage « en volume » automatique : la distance au bord d'un masque donne un relief, la lumière (en haut à
  gauche, le soleil de la surface) donne la bande de la rampe ; quelques pixels tramés aux transitions ;
- du bruit de valeur (périodique ou non) pour les écorces, la mousse, la pierre ;
- des traits épais à largeur variable (troncs, racines, tiges) le long de courbes de Bézier ;
- la brume (perte de contraste et de saturation vers une couleur de ciel) pour les plans éloignés.

Tout est en entiers : une image est un tableau (h, w, 4) d'octets RGBA.
"""
import colorsys
import math

import numpy as np
from PIL import Image, ImageDraw

LUMIERE = np.array([-0.55, -0.75, 0.62])     # le soleil vient d'en haut à gauche
LUMIERE = LUMIERE / np.linalg.norm(LUMIERE)

BAYER4 = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]], dtype=float) / 16.0 + 1 / 32


# --- Couleurs ---------------------------------------------------------------------------------------------
def hexa(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def melange(a, b, t):
    return tuple(max(0, min(255, int(round(int(a[i]) + (int(b[i]) - int(a[i])) * t)))) for i in range(3))


def rampe(base, n=6, sombre=0.42, clair=0.30, chaud=0.035, froid=0.06, sat_ombre=0.12, sat_lumiere=-0.10):
    """Rampe de n couleurs, de la plus sombre à la plus claire, autour de « base » (placée vers le milieu).
    Les ombres glissent vers le bleu-violet et se saturent un peu ; les lumières vers le jaune et se désaturent :
    la règle du pixel art qui évite le gris boueux."""
    r, g, b = (c / 255 for c in hexa(base) if True) if isinstance(base, str) else (c / 255 for c in base)
    h, s, v = colorsys.rgb_to_hsv(r, g, b)
    sortie = []
    milieu = (n - 1) * 0.55
    for i in range(n):
        t = (i - milieu) / max(1e-6, milieu if i < milieu else (n - 1 - milieu))   # -1 … 0 … 1
        if t < 0:
            hh = _vers(h, 0.70, froid * -t)          # vers le bleu-violet
            ss = min(1.0, s * (1 + sat_ombre * -t))
            vv = v * (1 - sombre * -t)
        else:
            hh = _vers(h, 0.13, chaud * t)           # vers le jaune
            ss = max(0.0, s * (1 + sat_lumiere * t))
            vv = min(1.0, v + (1 - v) * clair * t + clair * 0.25 * t)
        rr, gg, bb = colorsys.hsv_to_rgb(hh % 1.0, ss, vv)
        sortie.append((int(round(rr * 255)), int(round(gg * 255)), int(round(bb * 255))))
    return sortie


def _vers(h, cible, t):
    d = ((cible - h + 0.5) % 1.0) - 0.5
    return h + d * min(1.0, t)


def brumer_couleur(c, brume, t):
    return melange(c, brume, t)


# --- Bruit ------------------------------------------------------------------------------------------------
def bruit(w, h, echelle, graine=0, periodique=False, octaves=1):
    """Bruit de valeur dans [0, 1] : grille aléatoire agrandie par interpolation douce (smoothstep)."""
    rng = np.random.default_rng(graine)
    total = np.zeros((h, w))
    amp, poids = 1.0, 0.0
    for o in range(octaves):
        e = max(1.0, echelle / (2 ** o))
        gw, gh = int(math.ceil(w / e)) + 2, int(math.ceil(h / e)) + 2
        if periodique:
            gw, gh = max(1, int(round(w / e))), max(1, int(round(h / e)))
        grille = rng.random((gh, gw))
        ys = np.arange(h) / (h / gh if periodique else e)
        xs = np.arange(w) / (w / gw if periodique else e)
        y0 = np.floor(ys).astype(int)
        x0 = np.floor(xs).astype(int)
        fy = ys - y0
        fx = xs - x0
        fy = fy * fy * (3 - 2 * fy)
        fx = fx * fx * (3 - 2 * fx)
        if periodique:
            y1, x1 = (y0 + 1) % gh, (x0 + 1) % gw
            y0, x0 = y0 % gh, x0 % gw
        else:
            y1, x1 = y0 + 1, x0 + 1
        a = grille[np.ix_(y0, x0)]
        b = grille[np.ix_(y0, x1)]
        c = grille[np.ix_(y1, x0)]
        d = grille[np.ix_(y1, x1)]
        fx2 = fx[None, :]
        fy2 = fy[:, None]
        total += amp * ((a * (1 - fx2) + b * fx2) * (1 - fy2) + (c * (1 - fx2) + d * fx2) * fy2)
        poids += amp
        amp *= 0.5
    return total / poids


# --- Masques -----------------------------------------------------------------------------------------------
def masque(w, h):
    return np.zeros((h, w), dtype=bool)


def _pil(w, h):
    im = Image.new("1", (w, h), 0)
    return im, ImageDraw.Draw(im)


def polygone(w, h, pts):
    im, d = _pil(w, h)
    d.polygon([(float(x), float(y)) for x, y in pts], fill=1)
    return np.array(im, dtype=bool)


def ellipse(w, h, cx, cy, rx, ry):
    yy, xx = np.mgrid[0:h, 0:w]
    return ((xx + 0.5 - cx) / max(rx, 0.5)) ** 2 + ((yy + 0.5 - cy) / max(ry, 0.5)) ** 2 <= 1.0


def bezier(p0, p1, p2, p3, n=48):
    t = np.linspace(0, 1, n)[:, None]
    p0, p1, p2, p3 = (np.array(p, dtype=float) for p in (p0, p1, p2, p3))
    return (1 - t) ** 3 * p0 + 3 * (1 - t) ** 2 * t * p1 + 3 * (1 - t) * t ** 2 * p2 + t ** 3 * p3


def courbe(pts, n=None):
    """Courbe lisse (Catmull-Rom) passant par les points."""
    pts = [np.array(p, dtype=float) for p in pts]
    if len(pts) < 3:
        a, b = pts[0], pts[-1]
        k = n or max(2, int(np.linalg.norm(b - a)))
        return np.array([a + (b - a) * t for t in np.linspace(0, 1, k)])
    ext = [pts[0] * 2 - pts[1]] + pts + [pts[-1] * 2 - pts[-2]]
    sortie = []
    for i in range(1, len(ext) - 2):
        p0, p1, p2, p3 = ext[i - 1], ext[i], ext[i + 1], ext[i + 2]
        k = max(2, int(np.linalg.norm(p2 - p1) * 1.5))
        for t in np.linspace(0, 1, k, endpoint=False):
            t2, t3 = t * t, t * t * t
            sortie.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2
                                 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3))
    sortie.append(pts[-1])
    return np.array(sortie)


def trait(w, h, chemin, largeurs):
    """Trait épais le long d'un chemin (tableau de points), largeur interpolée (une valeur ou une liste)."""
    m = masque(w, h)
    chemin = np.asarray(chemin, dtype=float)
    n = len(chemin)
    if np.isscalar(largeurs):
        larg = np.full(n, float(largeurs))
    else:
        larg = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(largeurs)), largeurs)
    yy, xx = np.mgrid[0:h, 0:w]
    # densifier pour ne pas laisser de trous
    pts, ls = [chemin[0]], [larg[0]]
    for i in range(1, n):
        a, b = chemin[i - 1], chemin[i]
        k = max(1, int(np.linalg.norm(b - a) * 2))
        for t in np.linspace(0, 1, k + 1)[1:]:
            pts.append(a + (b - a) * t)
            ls.append(larg[i - 1] + (larg[i] - larg[i - 1]) * t)
    for p, l in zip(pts, ls):
        r = l / 2.0
        x0, x1 = int(max(0, p[0] - r - 1)), int(min(w, p[0] + r + 2))
        y0, y1 = int(max(0, p[1] - r - 1)), int(min(h, p[1] + r + 2))
        if x0 >= x1 or y0 >= y1:
            continue
        sous = (xx[y0:y1, x0:x1] + 0.5 - p[0]) ** 2 + (yy[y0:y1, x0:x1] + 0.5 - p[1]) ** 2 <= r * r + 0.15
        m[y0:y1, x0:x1] |= sous
    return m


def eroder(m):
    e = m.copy()
    e[1:, :] &= m[:-1, :]
    e[:-1, :] &= m[1:, :]
    e[:, 1:] &= m[:, :-1]
    e[:, :-1] &= m[:, 1:]
    return e


def dilater(m, n=1):
    d = m.copy()
    for _ in range(n):
        e = d.copy()
        e[1:, :] |= d[:-1, :]
        e[:-1, :] |= d[1:, :]
        e[:, 1:] |= d[:, :-1]
        e[:, :-1] |= d[:, 1:]
        d = e
    return d


def bord(m):
    return m & ~eroder(m)


def distance(m, maxi=24):
    """Distance (en pixels, approchée) au bord du masque, plafonnée."""
    d = np.zeros(m.shape)
    cur = m.copy()
    for i in range(maxi):
        if not cur.any():
            break
        d += cur
        cur = eroder(cur)
    return d


# --- Ombrage -------------------------------------------------------------------------------------------------
def relief(m, rayon=8.0, bombe=1.0, extra=None):
    """Hauteur d'un masque : un dôme qui monte du bord vers l'intérieur sur « rayon » pixels."""
    d = distance(m, int(rayon) + 2)
    hgt = np.sqrt(np.clip(d / rayon, 0, 1)) * bombe
    if extra is not None:
        hgt = hgt + extra
    return hgt


def eclairage(hauteur, force=3.0, lumiere=LUMIERE):
    gy, gx = np.gradient(hauteur)
    nx, ny, nz = -gx * force, -gy * force, np.ones_like(gx)
    n = np.sqrt(nx * nx + ny * ny + nz * nz)
    return (nx * lumiere[0] + ny * lumiere[1] + nz * lumiere[2]) / n


def ombrer(img, m, rampe_, rayon=8.0, force=3.0, ambiant=0.0, decalage=0.0, bruit_=None, ampl_bruit=0.0,
           trame=True, extra=None, contour=True, lumiere=LUMIERE, plafond=None):
    """Peint le masque m avec la rampe : relief automatique, lumière du soleil, bruit, trame aux transitions.
    « decalage » (de -1 à 1) assombrit ou éclaircit le tout ; « ambiant » relève les ombres."""
    if not m.any():
        return
    hgt = relief(m, rayon, 1.0, extra)
    l = eclairage(hgt, force, lumiere)
    l = (l - 0.15) / 0.85                         # le plat face au ciel ≈ milieu haut
    l = np.clip(l * (1 - ambiant) + ambiant + decalage, -1, 1.2)
    if bruit_ is not None:
        l = l + (bruit_ - 0.5) * ampl_bruit
    n = len(rampe_)
    v = np.clip((l + 0.35) / 1.25, 0, 0.999) * (n - 1)
    if plafond is not None:
        v = np.minimum(v, plafond)
    base = np.floor(v)
    frac = v - base
    if trame:
        h, w = m.shape
        seuil = np.tile(BAYER4, (h // 4 + 1, w // 4 + 1))[:h, :w]
        # trame seulement près des transitions (frac entre 0.4 et 0.6) : des pixels isolés, pas un damier partout
        monter = (frac > 0.62) | ((frac > 0.38) & (seuil < (frac - 0.38) / 0.24 * 0.5))
        base = base + monter
    idx = np.clip(base.astype(int), 0, n - 1)
    if contour:
        b = bord(m)
        # contour sélectif : le côté à l'ombre prend la plus sombre, le côté au soleil garde une teinte moyenne
        idx = np.where(b & (l < 0.25), 0, idx)
        idx = np.where(b & (l >= 0.25), np.maximum(1, idx - 1), idx)
    cols = np.array(rampe_, dtype=np.uint8)
    img[m, :3] = cols[idx[m]]
    img[m, 3] = 255


def peindre(img, m, couleur, alpha=255):
    img[m, :3] = couleur
    img[m, 3] = alpha


def toile(w, h):
    return np.zeros((h, w, 4), dtype=np.uint8)


def coller(dst, src, x, y):
    """Colle src (RGBA) sur dst à (x, y), alpha binaire ou composé."""
    h, w = src.shape[:2]
    H, W = dst.shape[:2]
    x0, y0 = max(0, x), max(0, y)
    x1, y1 = min(W, x + w), min(H, y + h)
    if x0 >= x1 or y0 >= y1:
        return
    s = src[y0 - y:y1 - y, x0 - x:x1 - x].astype(float)
    d = dst[y0:y1, x0:x1].astype(float)
    a = s[..., 3:4] / 255.0
    out_a = a + d[..., 3:4] / 255.0 * (1 - a)
    rgb = np.where(out_a > 0, (s[..., :3] * a + d[..., :3] * (d[..., 3:4] / 255.0) * (1 - a)) / np.maximum(out_a, 1e-6), 0)
    dst[y0:y1, x0:x1, :3] = np.round(rgb).astype(np.uint8)
    dst[y0:y1, x0:x1, 3] = np.round(out_a[..., 0] * 255).astype(np.uint8)


def miroir(img):
    return img[:, ::-1].copy()


def brumer(img, brume, t, contraste=None):
    """Plan éloigné : les couleurs glissent vers la brume (t de 0 à 1) ; l'alpha ne change pas."""
    out = img.copy()
    rgb = out[..., :3].astype(float)
    if contraste is not None:
        moy = rgb[out[..., 3] > 0].mean(axis=0) if (out[..., 3] > 0).any() else np.zeros(3)
        rgb = moy + (rgb - moy) * contraste
    rgb = rgb + (np.array(brume, dtype=float) - rgb) * t
    out[..., :3] = np.clip(np.round(rgb), 0, 255).astype(np.uint8)
    return out


def quantifier(img, couleurs):
    """Ramène chaque pixel opaque à la couleur la plus proche d'une liste (après une brume, par ex.)."""
    pal = np.array(couleurs, dtype=float)
    out = img.copy()
    m = out[..., 3] > 0
    px = out[m][:, :3].astype(float)
    d = ((px[:, None, :] - pal[None, :, :]) ** 2).sum(-1)
    out[m, :3] = pal[d.argmin(1)].astype(np.uint8)
    return out


def recadrer(img, marge=0):
    a = img[..., 3] > 0
    if not a.any():
        return img, 0, 0
    ys, xs = np.where(a)
    y0, y1 = max(0, ys.min() - marge), min(img.shape[0], ys.max() + 1 + marge)
    x0, x1 = max(0, xs.min() - marge), min(img.shape[1], xs.max() + 1 + marge)
    return img[y0:y1, x0:x1].copy(), x0, y0


def enregistrer(img, chemin):
    Image.fromarray(img, "RGBA").save(chemin, optimize=True)


def couleurs_utilisees(img):
    m = img[..., 3] > 0
    return {tuple(c) for c in img[m][:, :3]}
