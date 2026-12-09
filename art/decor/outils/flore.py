"""La flore du Hameau des Ronces : les dix familles végétales (docs/hameau-des-ronces.md, « Écologie »).

Chaque fonction rend une ou plusieurs images (tableaux RGBA) et un point d'ancrage (là où la plante touche le
sol ou sa branche). Les variantes viennent de la graine : même graine, même dessin.
Hiérarchie (brief, § 11) : communes (herbes, vrilles, souffles), rares (arbres de verre, lanternes mûres),
monumentales (parapluies, arbres-racines), discrètes (bulbes éteints, champignons), interactives (souffles,
feuilles-ponts, bulbes, lianes, clochettes), décoratives (le reste).
"""
import math

import numpy as np

import toile as T
from palette_decor import R


def _rng(g):
    return np.random.default_rng(g)


# =============================================================================================================
# 10.1 Les arbres-parapluies : troncs hauts et fins, cimes larges, aplaties, superposées.
# =============================================================================================================
def parapluie(graine=0, hauteur=360, largeur=200, etages=None, feuille="feuille", lumiere_cime=0.0):
    rng = _rng(graine)
    W, H = largeur + 24, hauteur + 8
    img = T.toile(W, H)
    cx = W / 2 + rng.uniform(-8, 8)
    pied = H - 2
    n_et = etages or int(rng.integers(2, 4))
    haut = 10
    # le tronc : une ligne fine et un peu sinueuse qui monte jusqu'à la cime la plus haute
    pench = rng.uniform(-0.12, 0.12) * hauteur
    pts = [(cx, pied), (cx + pench * 0.2 + rng.uniform(-4, 4), pied - hauteur * 0.35),
           (cx + pench * 0.6 + rng.uniform(-5, 5), pied - hauteur * 0.7), (cx + pench, haut + 18)]
    tronc = T.courbe(pts)
    m_tronc = T.trait(W, H, tronc, [max(7, largeur * 0.05), max(4, largeur * 0.022)])
    # empattement : quelques racines qui s'écartent au pied
    for s in (-1, 1, rng.choice([-1, 1])):
        L = rng.uniform(10, 22)
        r = T.courbe([(cx, pied - 6), (cx + s * L * 0.5, pied - 3), (cx + s * L, pied)])
        m_tronc |= T.trait(W, H, r, [4, 1.5])
    # les étages : du plus bas (le plus large) au plus haut ; chacun au bout d'une petite branche
    etage_pts = []
    for i in range(n_et):
        t = i / max(1, n_et - 1) if n_et > 1 else 1.0
        y = haut + 22 + (1 - t) * hauteur * rng.uniform(0.22, 0.3)
        k = int(np.clip((y - haut) / (pied - haut) * (len(tronc) - 1), 0, len(tronc) - 1))
        tx = tronc[min(len(tronc) - 1, len(tronc) - 1 - int((1 - (y - haut) / (pied - haut)) * 0))]
        # point du tronc à cette hauteur
        idx = int(np.argmin(np.abs(tronc[:, 1] - y)))
        bx = tronc[idx][0]
        dec = (rng.uniform(-0.35, 0.35) * largeur * (0.5 if i == n_et - 1 else 1.0)) if n_et > 1 else 0
        rx = largeur / 2 * (1.0 - 0.28 * t) * rng.uniform(0.85, 1.0)
        cxe = np.clip(bx + dec, rx + 4, W - rx - 4)
        etage_pts.append((cxe, y, rx, bx, idx))
        if abs(cxe - bx) > 4:
            br = T.courbe([(bx, y + 18), ((bx + cxe) / 2, y + 6), (cxe, y + 2)])
            m_tronc |= T.trait(W, H, br, [4, 2.5])
    bru = T.bruit(W, H, 3, graine, octaves=2)
    T.ombrer(img, m_tronc, R["ecorce_pale"], rayon=3, force=2.2, bruit_=bru, ampl_bruit=0.25)
    # cimes : du bas vers le haut (les hautes passent devant)
    for (cxe, y, rx, bx, idx) in sorted(etage_pts, key=lambda e: -e[1]):
        _cime_parapluie(img, rng, cxe, y, rx, feuille, graine, lumiere_cime)
    return img, (int(round(cx)), pied)


def masse_feuillage(img, rng, touffes, rampe, graine, rayon_ombre=None, decalage=0.0, grain=3.6):
    """Feuillage en touffes : chaque touffe (ellipse) est ombrée comme un petit dôme, de l'arrière vers l'avant,
    pour que les masses se lisent (et non un bruit uniforme)."""
    H, W = img.shape[:2]
    bru = T.bruit(W, H, grain, graine + 31, octaves=2)
    for (x, y, rx, ry) in sorted(touffes, key=lambda t: t[1]):
        m = T.ellipse(W, H, x, y, rx, ry)
        # bord déchiqueté : quelques pixels rongés ou ajoutés
        frange = T.bord(m) & (T.bruit(W, H, 1.3, graine + int(x)) > 0.62)
        m &= ~frange
        T.ombrer(img, m, rampe, rayon=rayon_ombre or max(2.5, min(rx, ry) * 0.8), force=2.8, bruit_=bru,
                 ampl_bruit=0.3, trame=False, decalage=decalage + (0.08 if y < np.mean([t[1] for t in touffes]) else -0.06))


def _cime_parapluie(img, rng, cx, y, rx, feuille, graine, lumiere_cime=0.0):
    H, W = img.shape[:2]
    rampe = R[feuille]
    ry_dessus = max(5, rx * rng.uniform(0.17, 0.22))
    ep = max(4, rx * 0.07)                               # épaisseur du bord (dessous visible)
    # dessous : une bande sombre en arc, frangée de lobes arrondis pendants, avec les nervures rayonnantes
    n_lobes = int(np.clip(rx / 9, 6, 18))
    m_dessous = T.polygone(W, H, [(cx - rx * 0.97, y - 3), (cx + rx * 0.97, y - 3), (cx + rx * 0.9, y + ep * 0.3),
                                  (cx - rx * 0.9, y + ep * 0.3)])
    pas = 2 * rx * 0.92 / n_lobes
    for i in range(n_lobes):
        lx = cx - rx * 0.92 + pas * (i + 0.5) + rng.uniform(-pas * 0.2, pas * 0.2)
        bord_ = abs(lx - cx) / rx
        m_dessous |= T.ellipse(W, H, lx, y + ep * 0.25 - bord_ * ep * 0.4, pas * rng.uniform(0.45, 0.62),
                               ep * rng.uniform(0.5, 1.15) * (1 - bord_ * 0.4))
    T.ombrer(img, m_dessous, rampe[:4], rayon=2, force=1.2, decalage=-0.25, trame=False)
    for i in range(n_lobes + 1):
        xx = cx - rx * 0.92 + pas * i
        ch = T.courbe([(cx, y - 2), (cx + (xx - cx) * 0.6, y + ep * 0.1), (xx, y + ep * 0.45)])
        for p in ch:
            px, py = int(p[0]), int(p[1])
            if 0 <= px < W and 0 <= py < H and m_dessous[py, px]:
                img[py, px, :3] = rampe[3]
    # dessus : des touffes aplaties posées le long d'un arc (bombé), plus petites au sommet
    touffes = []
    n = int(np.clip(rx / 7, 6, 20))
    for i in range(n):
        t = (i + rng.uniform(-0.3, 0.3)) / (n - 1) if n > 1 else 0.5
        t = float(np.clip(t, 0, 1))
        xx = cx - rx * 0.9 + 1.8 * rx * t
        haut = ry_dessus * (1 - (2 * t - 1) ** 2)
        touffes.append((xx, y - haut * 0.5 - 1, rx * rng.uniform(0.17, 0.27), ry_dessus * rng.uniform(0.32, 0.48)))
    for i in range(max(2, n // 3)):
        xx = cx + rng.uniform(-rx * 0.45, rx * 0.45)
        touffes.append((xx, y - ry_dessus * rng.uniform(0.6, 0.85), rx * rng.uniform(0.2, 0.3), ry_dessus * 0.4))
    masse_feuillage(img, rng, touffes, rampe[1:], graine + int(cx), decalage=0.05 + lumiere_cime)


def ombre_ronde(largeur, couleur=(20, 34, 30)):
    """L'ombre circulaire d'une cime : une ellipse aplatie, tramée sur ses bords (posée sur le sol)."""
    w = int(largeur)
    h = max(6, int(largeur * 0.12))
    img = T.toile(w, h)
    yy, xx = np.mgrid[0:h, 0:w]
    d = ((xx + 0.5 - w / 2) / (w / 2)) ** 2 + ((yy + 0.5 - h / 2) / (h / 2)) ** 2
    seuil = np.tile(T.BAYER4, (h // 4 + 1, w // 4 + 1))[:h, :w]
    m = (d < 0.55) | ((d < 1.0) & (seuil > (d - 0.55) / 0.45))
    img[m, :3] = couleur
    img[m, 3] = 92
    return img, (w // 2, h // 2)


# =============================================================================================================
# 10.2 Les arbres de verre : écorce translucide, sève visible, reflets doux.
# =============================================================================================================
def verre(graine=0, hauteur=280, seve="seve_or"):
    """Rend (arbre, sève, ancre) : la sève est une image à part, de même taille (animée par un shader)."""
    rng = _rng(graine)
    W, H = int(hauteur * 0.62) + 20, hauteur + 6
    img = T.toile(W, H)
    seve_img = T.toile(W, H)
    cx = W / 2 + rng.uniform(-6, 6)
    pied = H - 2
    tronc = T.courbe([(cx, pied), (cx + rng.uniform(-6, 6), pied - hauteur * 0.4), (cx + rng.uniform(-10, 10), pied - hauteur * 0.72)])
    largeur_base = max(14, hauteur * 0.075)
    m = T.trait(W, H, tronc, [largeur_base, largeur_base * 0.55])
    branches = []
    # branches cristallines : des segments droits qui bifurquent à angle vif
    def pousser(x, y, ang, L, ep, prof):
        x2, y2 = x + math.cos(ang) * L, y + math.sin(ang) * L
        branches.append((x, y, x2, y2, ep))
        if prof > 0:
            for d in (-1, 1):
                if rng.random() < 0.85:
                    pousser(x2, y2, ang + d * rng.uniform(0.35, 0.7), L * rng.uniform(0.55, 0.75), max(1.5, ep * 0.62), prof - 1)
        else:
            feuilles.append((x2, y2))
    feuilles = []
    sx, sy = tronc[-1]
    for ang in (-math.pi / 2 - 0.55, -math.pi / 2 + 0.05, -math.pi / 2 + 0.6):
        pousser(sx, sy, ang + rng.uniform(-0.15, 0.15), hauteur * rng.uniform(0.16, 0.22), largeur_base * 0.5, 2)
    for (x, y, x2, y2, ep) in branches:
        m |= T.trait(W, H, np.array([(x, y), (x2, y2)]), [ep, ep * 0.7])
    # corps translucide : alpha moyen, bord lumineux, quelques facettes
    rampe = R["verre"]
    T.ombrer(img, m, rampe, rayon=3, force=2.0, trame=False)
    interieur = T.eroder(m)
    img[interieur, 3] = 150
    facettes = T.bruit(W, H, 6, graine + 3) > 0.62
    img[interieur & facettes, :3] = rampe[4]
    img[interieur & facettes, 3] = 120
    b = T.bord(m)
    img[b, 3] = 235
    # reflets : un liseré clair sur le côté du soleil
    gauche = m & ~np.roll(m, 1, axis=1)
    img[gauche & interieur, :3] = rampe[6]
    img[gauche & interieur, 3] = 230
    # la sève : un filet ondulant au cœur du tronc et des branches principales
    sv = R[seve]
    chem = tronc
    ondul = np.array([(p[0] + math.sin(i * 0.25) * largeur_base * 0.12, p[1]) for i, p in enumerate(chem)])
    ms = T.trait(W, H, ondul, [largeur_base * 0.3, largeur_base * 0.18]) & interieur
    for (x, y, x2, y2, ep) in branches[:6]:
        ms |= T.trait(W, H, np.array([(x, y), (x2, y2)]), max(1.0, ep * 0.3)) & interieur
    nb = T.bruit(W, H, 4, graine + 9)
    idx = np.clip((nb * len(sv)).astype(int), 1, len(sv) - 1)
    seve_img[ms, :3] = np.array(sv, dtype=np.uint8)[idx[ms]]
    seve_img[ms, 3] = 230
    # feuilles : petites plaques translucides en losange au bout des rameaux
    for (fx, fy) in feuilles:
        for _ in range(int(rng.integers(5, 9))):
            ox, oy = fx + rng.uniform(-12, 12), fy + rng.uniform(-10, 6)
            a = rng.uniform(0, math.pi)
            L = rng.uniform(5, 10)
            pts = [(ox + math.cos(a) * L, oy + math.sin(a) * L * 0.6), (ox + math.cos(a + 1.57) * 2.2, oy + math.sin(a + 1.57) * 2.2),
                   (ox - math.cos(a) * L, oy - math.sin(a) * L * 0.6), (ox - math.cos(a + 1.57) * 2.2, oy - math.sin(a + 1.57) * 2.2)]
            mf = T.polygone(W, H, pts)
            img[mf & (img[..., 3] < 200), :3] = rampe[4]
            img[mf & (img[..., 3] < 200), 3] = 170
            bf = T.bord(mf)
            img[bf, :3] = rampe[5]
            img[bf, 3] = 220
    return img, seve_img, (int(round(cx)), pied)


# =============================================================================================================
# 10.3 Les arbres-racines : racines aériennes monumentales, arches, cavités.
# =============================================================================================================
def arbre_racines(graine=0, largeur=380, hauteur=460, haut_racines=0.42, cime=True, rampe="racine", sombre=0.0):
    rng = _rng(graine)
    W, H = largeur + 20, hauteur + 40
    img = T.toile(W, H)
    pied = H - 2
    cx = W / 2 + rng.uniform(-10, 10)
    yj = pied - hauteur * haut_racines                    # là où le tronc se divise en racines
    ep_tronc = largeur * 0.16
    m = masque_tronc = T.trait(W, H, T.courbe([(cx, yj + 10), (cx + rng.uniform(-8, 8), yj - hauteur * 0.25),
                                                (cx + rng.uniform(-15, 15), 48)]), [ep_tronc, ep_tronc * 0.7])
    racines = []
    n = int(rng.integers(5, 8))
    for i in range(n):
        t = i / (n - 1)
        xf = 10 + t * (W - 20) + rng.uniform(-12, 12)
        ep = rng.uniform(0.35, 0.6) * ep_tronc * (1.1 - 0.5 * abs(2 * t - 1))
        x0 = cx + (t - 0.5) * ep_tronc * 0.8
        haut_arche = rng.uniform(0.1, 0.35) * (pied - yj)
        pts = [(x0, yj), (x0 + (xf - x0) * 0.35, yj + (pied - yj) * 0.15 - haut_arche * 0.3),
               (x0 + (xf - x0) * 0.75, yj + (pied - yj) * 0.45), (xf, pied)]
        ch = T.courbe(pts)
        racines.append(ch)
        m |= T.trait(W, H, ch, [ep, ep * 0.55, ep * 0.8])
        # radicelles au pied
        for _ in range(2):
            s = rng.choice([-1, 1])
            L = rng.uniform(6, 16)
            m |= T.trait(W, H, T.courbe([(xf, pied - 6), (xf + s * L * 0.6, pied - 2), (xf + s * L, pied)]), [3, 1])
    # racines suspendues (aériennes) qui pendent sans toucher le sol
    for _ in range(int(rng.integers(3, 6))):
        x = cx + rng.uniform(-largeur * 0.3, largeur * 0.3)
        L = rng.uniform(0.2, 0.5) * (pied - yj)
        m |= T.trait(W, H, T.courbe([(x, yj - 4), (x + rng.uniform(-6, 6), yj + L * 0.5), (x + rng.uniform(-8, 8), yj + L)]), [3, 1.5])
    rp = R[rampe]
    bru = T.bruit(W, H, 2, graine, octaves=2)
    # stries d'écorce le long des fibres : un bruit étiré verticalement
    stries = np.repeat(T.bruit(W, H // 8 + 1, 1.6, graine + 4), 8, axis=0)[:H]
    T.ombrer(img, m, rp, rayon=max(4, ep_tronc * 0.35), force=2.4, bruit_=bru * 0.5 + stries * 0.5,
             ampl_bruit=0.55, decalage=sombre)
    # creux et nœuds : quelques cavités sombres dans le tronc
    for _ in range(int(rng.integers(1, 3))):
        hx = cx + rng.uniform(-ep_tronc * 0.25, ep_tronc * 0.25)
        hy = rng.uniform(yj - hauteur * 0.35, yj - 10)
        mc = T.ellipse(W, H, hx, hy, rng.uniform(1.5, 2.5), rng.uniform(6, 12)) & T.eroder(T.eroder(m))
        img[mc, :3] = rp[0]
        img[T.bord(mc) & mc, :3] = rp[1]
    if cime:
        _cime_dense(img, rng, cx, 40, largeur * 0.55, hauteur * 0.16, graine, sombre)
    return img, (int(round(cx)), pied)


def _cime_dense(img, rng, cx, y, rx, ry, graine, sombre=0.0):
    touffes = []
    for _ in range(int(np.clip(rx / 9, 8, 22))):
        touffes.append((cx + rng.uniform(-rx * 0.85, rx * 0.85), y + rng.uniform(-ry * 0.1, ry * 0.9),
                        rng.uniform(rx * 0.14, rx * 0.26), rng.uniform(ry * 0.3, ry * 0.5)))
    masse_feuillage(img, rng, touffes, R["feuille"][:7], graine + 17, decalage=-0.12 + sombre)


# =============================================================================================================
# 10.4 Les arbres à lanternes : grandes capsules suspendues, translucides à maturité, graines visibles.
# =============================================================================================================
def arbre_lanternes(graine=0, hauteur=240, largeur=200, fruits=False):
    """Rend (arbre, points d'attache des capsules, ancre)."""
    rng = _rng(graine)
    W, H = largeur + 20, hauteur + 6
    img = T.toile(W, H)
    cx = W / 2 + rng.uniform(-8, 8)
    pied = H - 2
    m = T.masque(W, H)
    tronc = T.courbe([(cx, pied), (cx + rng.uniform(-6, 6), pied - hauteur * 0.45), (cx + rng.uniform(-4, 4), pied - hauteur * 0.62)])
    m |= T.trait(W, H, tronc, [9, 6])
    attaches = []
    sx, sy = tronc[-1]
    # branches en arc, retombantes comme des cannes : les capsules pendent au bout et le long
    for i in range(int(rng.integers(5, 8))):
        s = -1 if i % 2 == 0 else 1
        L = rng.uniform(0.3, 0.5) * largeur
        hautb = rng.uniform(0.2, 0.36) * hauteur
        pts = [(sx, sy - rng.uniform(0, 20)), (sx + s * L * 0.35, sy - hautb), (sx + s * L * 0.8, sy - hautb * 0.7),
               (sx + s * L, sy - hautb * 0.15 + rng.uniform(0, 20))]
        ch = T.courbe(pts)
        m |= T.trait(W, H, ch, [5, 3, 1.5])
        for k in (0.55, 0.78, 1.0):
            p = ch[min(len(ch) - 1, int(k * (len(ch) - 1)))]
            if rng.random() < 0.8:
                attaches.append((int(p[0]), int(p[1]) + 1))
        # petites feuilles le long de l'arc
        for p in ch[::6]:
            mf = T.ellipse(W, H, p[0] + rng.uniform(-3, 3), p[1] + rng.uniform(1, 4), rng.uniform(3, 5), rng.uniform(1.5, 2.5))
            img[mf, :3] = R["sauge"][int(rng.integers(1, 4))]
            img[mf, 3] = 255
    bru = T.bruit(W, H, 2, graine, octaves=2)
    T.ombrer(img, m & (img[..., 3] == 0), R["ecorce"], rayon=2.5, force=2.0, bruit_=bru, ampl_bruit=0.3)
    # un petit houppier au départ des cannes
    touffes = [(sx + rng.uniform(-22, 22), sy - rng.uniform(8, 34), rng.uniform(9, 15), rng.uniform(6, 10)) for _ in range(7)]
    masse_feuillage(img, rng, touffes, R["feuille_or" if fruits else "sauge"], graine + 5)
    return img, attaches, (int(round(cx)), pied)


def capsule(graine=0, mure=True, taille=1.0, fruit=False):
    """Une capsule suspendue (fil compris, attache en haut au milieu) : translucide et graines visibles si mûre."""
    rng = _rng(graine)
    lfil = int(rng.integers(4, 14))
    rx = (4 + rng.uniform(0, 2)) * taille
    ry = (7 + rng.uniform(0, 3)) * taille
    W, H = int(rx * 2) + 6, int(lfil + ry * 2) + 6
    img = T.toile(W, H)
    cx = W / 2
    for y in range(lfil):
        img[y, int(cx), :3] = R["ecorce"][2]
        img[y, int(cx), 3] = 255
    cy = lfil + ry + 1
    # goutte : plus large en bas, pointe en haut
    pts = []
    for a in np.linspace(0, 2 * math.pi, 48):
        r = 1.0 - 0.35 * max(0, -math.sin(a)) ** 2
        pts.append((cx + rx * math.cos(a) * r, cy + ry * math.sin(a)))
    m = T.polygone(W, H, pts)
    if fruit:
        rp = R["fruit"]
    else:
        rp = R["capsule"] if mure else R["sauge"]
    T.ombrer(img, m, rp, rayon=3, force=2.0)
    if mure:
        inter = T.eroder(m)
        img[inter, 3] = 175
        # graines (2 à 4) bien visibles dans la coque
        for _ in range(int(rng.integers(2, 5))):
            gx, gy = cx + rng.uniform(-rx * 0.4, rx * 0.4), cy + rng.uniform(-ry * 0.2, ry * 0.5)
            mg = T.ellipse(W, H, gx, gy, 1.3 * taille, 1.8 * taille) & inter
            img[mg, :3] = (R["fruit"][1] if fruit else R["seve_or"][0])
            img[mg, 3] = 255
        # coeur un peu lumineux (pas une lampe : une lueur de chair)
        mc = T.ellipse(W, H, cx - rx * 0.2, cy - ry * 0.2, rx * 0.35, ry * 0.3) & inter
        img[mc, :3] = rp[-2]
        img[mc, 3] = 200
    # côtes verticales
    for dx in (-rx * 0.45, rx * 0.4):
        for y in range(int(cy - ry * 0.7), int(cy + ry * 0.8)):
            x = int(cx + dx * (1 - abs(y - cy) / ry * 0.4))
            if m[y, x]:
                img[y, x, :3] = rp[1]
    return img, (int(cx), 0)


# =============================================================================================================
# 10.5 Les clochettes : fleurs creuses suspendues à de longues tiges ; se contractent au passage.
# =============================================================================================================
def clochettes(graine=0, n=4, hauteur=60, sens=1):
    """Rend [repos, contracté 1, contracté 2] et l'ancre."""
    rng = _rng(graine)
    W, H = int(hauteur * 0.9) + 16, hauteur + 10
    pied = H - 2
    x0 = 8 if sens > 0 else W - 8
    portee = (W - 18) * sens
    images = []
    params = [(rng.uniform(0.3, 1.0), rng.integers(2, 6), rng.uniform(5, 7)) for _ in range(n)]
    for etat in range(3):
        img = T.toile(W, H)
        flech = 1.0 - etat * 0.12
        tige = T.courbe([(x0, pied), (x0 + portee * 0.15, pied - hauteur * 0.75 * flech), (x0 + portee * 0.6, pied - hauteur * flech),
                         (x0 + portee * 0.95, pied - hauteur * 0.7 * flech)])
        mt = T.trait(W, H, tige, [2.5, 1.5, 1])
        T.ombrer(img, mt, R["sauge"][:4], rayon=1, force=1, trame=False)
        for k, (t, pend, taille) in enumerate(params):
            p = tige[min(len(tige) - 1, int(t * (len(tige) - 1)))]
            pend_e = int(pend) - etat
            bx, by = p[0], p[1] + max(1, pend_e)
            for y in range(int(p[1]), int(by)):
                img[y, int(bx), :3] = R["sauge"][1]
                img[y, int(bx), 3] = 255
            larg = taille * (1 - 0.22 * etat)
            haut = taille * 1.1 * (1 - 0.1 * etat)
            pts = [(bx - 1, by), (bx + 1, by), (bx + larg * 0.55, by + haut * 0.5), (bx + larg * 0.6, by + haut),
                   (bx - larg * 0.6, by + haut), (bx - larg * 0.55, by + haut * 0.5)]
            mb = T.polygone(W, H, pts)
            T.ombrer(img, mb, R["clochette"], rayon=2, force=2.0, trame=False)
            # l'ouverture sombre et la lèvre
            for xx in range(int(bx - larg * 0.5), int(bx + larg * 0.5) + 1):
                yy = int(by + haut)
                if 0 <= yy < H and 0 <= xx < W:
                    img[yy, xx, :3] = R["clochette"][0] if etat == 0 else R["clochette"][1]
                    img[yy, xx, 3] = 255
        images.append(img)
    return images, (x0, pied)


# =============================================================================================================
# 10.6 Les voiles : grandes feuilles fines et translucides, gonflées de poches de gaz, qui flottent.
# =============================================================================================================
def voile(graine=0, longueur=70, hauteur=14, rampe="voile", attache=True):
    rng = _rng(graine)
    pad = 6
    W, H = longueur + 2 * pad, hauteur * 3 + 2 * pad + (30 if attache else 0)
    img = T.toile(W, H)
    cy = pad + hauteur * 1.2
    # profil : un fuseau asymétrique, ondulé
    haut_pts, bas_pts = [], []
    for i in range(41):
        t = i / 40
        x = pad + t * longueur
        e = hauteur * (math.sin(math.pi * t) ** 0.7) * (0.6 + 0.4 * (1 - t))
        o = math.sin(t * math.pi * 2 + rng.uniform(0, 1)) * hauteur * 0.25
        haut_pts.append((x, cy + o - e * 0.5))
        bas_pts.append((x, cy + o + e * 0.5))
    m = T.polygone(W, H, haut_pts + bas_pts[::-1])
    rp = R[rampe]
    T.ombrer(img, m, rp, rayon=3, force=2.0, trame=False)
    inter = T.eroder(m)
    img[inter, 3] = 140
    # nervure centrale et nervures obliques
    for i, p in enumerate(haut_pts):
        if 2 < i < 38:
            y = int((p[1] + bas_pts[i][1]) / 2)
            img[y, int(p[0]), :3] = rp[4]
            img[y, int(p[0]), 3] = 200
    for i in range(4, 38, 5):
        p, q = haut_pts[i], bas_pts[i]
        my = (p[1] + q[1]) / 2
        for k in range(1, int((q[1] - p[1]) / 2)):
            for s in (-1, 1):
                x, y = int(p[0] + k * 0.8), int(my + s * k)
                if m[y, x] and inter[y, x]:
                    img[y, x, :3] = rp[3]
                    img[y, x, 3] = 165
    # poches de gaz : petites bulles plus claires
    for _ in range(int(rng.integers(2, 5))):
        i = int(rng.integers(8, 34))
        p, q = haut_pts[i], bas_pts[i]
        bx, by = p[0], (p[1] + q[1]) / 2 + rng.uniform(-2, 2)
        mb = T.ellipse(W, H, bx, by, rng.uniform(2.5, 4), rng.uniform(1.5, 2.5)) & inter
        img[mb, :3] = rp[5]
        img[mb, 3] = 190
    b = T.bord(m)
    img[b, 3] = 230
    ancre = (pad + 2, int(cy))
    if attache:
        # un fil très fin qui descend vers le sol (ou la branche) : la voile flotte, retenue
        x = pad + 2
        for y in range(int(cy), H - 1):
            if rng.random() < 0.85:
                img[y, x + (1 if (y // 9) % 2 else 0), :3] = rp[2]
                img[y, x + (1 if (y // 9) % 2 else 0), 3] = 170
        ancre = (x, H - 2)
    return img, ancre


# =============================================================================================================
# 10.7 Les vrilles : fougères en spirale, déploiement selon l'humidité.
# =============================================================================================================
def vrille(graine=0, hauteur=34, deploiement=0.0, sens=1, rampe="feuille"):
    """Une fronde : crosse enroulée (0) → fronde déployée (1)."""
    rng = _rng(graine)
    W, H = hauteur + 14, hauteur + 6
    img = T.toile(W, H)
    pied = H - 2
    x0 = W / 2 - sens * hauteur * 0.2
    d = deploiement
    # la tige monte, puis s'enroule ; plus elle est déployée, plus la spirale se relâche
    pts = []
    L = hauteur * (0.65 + 0.35 * d)
    n = 60
    ang0 = -math.pi / 2
    courbure = (1 - d) * 0.11 + 0.012
    x, y, a = x0, pied, ang0
    for i in range(n):
        pas = L / n
        x += math.cos(a) * pas
        y += math.sin(a) * pas
        k = courbure * (1 + (i / n) ** 2 * (8 * (1 - d) + 1.5))
        a += k * sens if i > n * 0.35 else 0.004 * sens
        pts.append((x, y))
    pts = np.array(pts)
    larg = np.linspace(2.6, 1.0, len(pts))
    m = T.trait(W, H, pts, list(larg))
    rp = R[rampe]
    T.ombrer(img, m, rp[1:6], rayon=1.2, force=1.4, trame=False)
    # folioles (plus nombreuses et longues une fois déployée)
    for i in range(10, len(pts) - 4, 4):
        f = (i / len(pts))
        lon = (2 + 4 * d) * (1 - f * 0.6)
        if lon < 1.6:
            continue
        p = pts[i]
        q = pts[i + 1]
        dirx, diry = q[0] - p[0], q[1] - p[1]
        nrm = math.hypot(dirx, diry) or 1
        nx, ny = -diry / nrm, dirx / nrm
        for s in (-1, 1):
            e = T.courbe([p, (p[0] + nx * s * lon * 0.7, p[1] + ny * s * lon * 0.7 + 1), (p[0] + nx * s * lon, p[1] + ny * s * lon + 2)])
            mf = T.trait(W, H, e, [1.6, 0.8])
            img[mf, :3] = rp[5] if s < 0 else rp[4]
            img[mf, 3] = 255
    return img, (int(x0), pied)


def touffe_vrilles(graine=0, n=4, hauteur=36, deploiement=0.5, rampe="feuille"):
    rng = _rng(graine)
    W, H = int(hauteur * 1.9) + 10, hauteur + 10
    img = T.toile(W, H)
    for i in range(n):
        h = hauteur * rng.uniform(0.6, 1.0)
        d = float(np.clip(deploiement + rng.uniform(-0.25, 0.25), 0, 1))
        f, (ax, ay) = vrille(graine * 13 + i, int(h), d, sens=1 if rng.random() < 0.5 else -1, rampe=rampe)
        x = int(W / 2 + (i - (n - 1) / 2) * hauteur * 0.3 - ax + rng.uniform(-3, 3))
        T.coller(img, f, x, H - 2 - ay)
    return img, (W // 2, H - 2)


# =============================================================================================================
# 10.8 Les souffles : capsules sphériques au sol, qui libèrent leurs graines quand on les dérange.
# =============================================================================================================
def souffle(graine=0, rayon=7):
    """Rend [intact, frémit, éclaté 1, éclaté 2, vide] et l'ancre."""
    rng = _rng(graine)
    W, H = int(rayon * 4), int(rayon * 3.4)
    pied = H - 2
    images = []
    for etat in range(5):
        img = T.toile(W, H)
        cx, cy = W / 2 + (1 if etat == 1 else 0), pied - rayon - 1
        # petit pied et collerette de feuilles
        for s in (-1, 1):
            mf = T.trait(W, H, T.courbe([(cx, pied - 1), (cx + s * rayon * 0.8, pied - 2), (cx + s * rayon * 1.2, pied)]), [2.5, 1])
            img[mf, :3] = R["sauge"][2]
            img[mf, 3] = 255
        if etat <= 1:
            m = T.ellipse(W, H, cx, cy, rayon, rayon * 0.95)
            T.ombrer(img, m, R["sauge"], rayon=3, force=2.4)
            # coutures en méridiens (plaques)
            for k in (-0.5, 0.0, 0.5):
                for y in range(int(cy - rayon * 0.8), int(cy + rayon * 0.8)):
                    xx = int(cx + k * rayon * math.sqrt(max(0, 1 - ((y - cy) / rayon) ** 2)))
                    if m[y, xx]:
                        img[y, xx, :3] = R["sauge"][1]
            img[int(cy - rayon), int(cx), :3] = R["terre_claire"][5]
        else:
            # coque ouverte en pétales
            ouvert = 0.5 if etat == 2 else 1.0
            for k in range(5):
                a = -math.pi / 2 + (k - 2) * (0.5 + 0.35 * ouvert)
                L = rayon * (1.0 if etat < 4 else 0.85)
                p = T.courbe([(cx, cy + rayon * 0.6), (cx + math.cos(a) * L * 0.6, cy + math.sin(a) * L * 0.5 + 2), (cx + math.cos(a) * L, cy + math.sin(a) * L * 0.9 + 3)])
                mp = T.trait(W, H, p, [3.2, 2.2, 1])
                img[mp, :3] = R["sauge"][3 if k < 2 else 2]
                img[mp, 3] = 255
            if etat < 4:
                # duvet de graines encore accroché
                for _ in range(6 if etat == 2 else 3):
                    gx, gy = cx + rng.uniform(-rayon, rayon) * 0.7, cy + rng.uniform(-rayon, rayon * 0.3)
                    img[int(gy), int(gx), :3] = R["terre_claire"][6]
                    img[int(gy), int(gx), 3] = 255
        images.append(img)
    return images, (int(W / 2), pied)


def graine_volante():
    """Une graine de souffle (particule) : 3×3, un point et deux soies."""
    img = T.toile(5, 5)
    for (x, y, c) in [(2, 3, 4), (1, 1, 6), (3, 1, 6), (2, 2, 5)]:
        img[y, x, :3] = R["terre_claire"][c]
        img[y, x, 3] = 255
    return img


# =============================================================================================================
# 10.9 Les feuilles-ponts : grandes feuilles articulées qui se déploient au-dessus d'un fossé.
# =============================================================================================================
def feuille_pont(longueur=64, sens=1, n_images=6):
    """Images de la feuille repliée (0, presque verticale) à ouverte (dernière, horizontale), charnière en (0,0)
    décalée de « marge ». Rend (images, ancre de la charnière)."""
    marge = 4
    W = longueur + 2 * marge + 4
    H = longueur + 2 * marge + 8
    images = []
    hx = marge if sens > 0 else W - marge
    hy = H - marge - 8
    for k in range(n_images):
        t = k / (n_images - 1)
        img = T.toile(W, H)
        ang = (1 - t) * 1.35                               # 77° → 0
        segs = 5
        p = np.array([hx, hy], dtype=float)
        dessus, dessous = [], []
        a = -ang
        for s in range(segs + 1):
            u = s / segs
            ep = 10 * math.sin(math.pi * min(0.95, u * 0.9 + 0.08)) + 2
            dx, dy = math.cos(a) * sens, math.sin(a)
            nx, ny = -dy * sens, dx * sens
            dessus.append((p[0] - nx * ep * 0.35 * sens, p[1] - abs(ep * 0.35)))
            dessous.append((p[0] + nx * ep * 0.2 * sens, p[1] + ep * 0.65))
            p = p + np.array([dx, dy]) * longueur / segs
            # repli des segments : quand elle est fermée, le bout s'enroule
            a += (1 - t) * 0.22
        m = T.polygone(W, H, dessus + dessous[::-1])
        T.ombrer(img, m, R["feuille"][2:], rayon=2.5, force=2.2, trame=False)
        # nervure et articulations
        for s in range(1, segs):
            q = dessus[s]
            r = dessous[s]
            for j in range(4):
                x = int(q[0] + (r[0] - q[0]) * j / 4)
                y = int(q[1] + (r[1] - q[1]) * j / 4)
                if 0 <= x < W and 0 <= y < H and m[y, x]:
                    img[y, x, :3] = R["feuille"][3]
        mid = T.courbe([((dessus[i][0] + dessous[i][0]) / 2, (dessus[i][1] + dessous[i][1]) / 2 - 1) for i in range(segs + 1)])
        mm = T.trait(W, H, mid, 1.0) & m
        img[mm, :3] = R["feuille_or"][4]
        images.append(img)
    return images, (hx, hy)


# =============================================================================================================
# 10.10 Les bulbes d'appel (lumineux, en chaîne) et les lianes dormantes.
# =============================================================================================================
def bulbe(graine=0):
    """Rend [éteint, s'éveille, allumé] et l'ancre."""
    rng = _rng(graine)
    W, H = 15, 18
    pied = H - 2
    images = []
    for etat in range(3):
        img = T.toile(W, H)
        cx = W // 2
        for s in (-1, 1):
            mf = T.trait(W, H, T.courbe([(cx, pied), (cx + s * 4, pied - 3), (cx + s * 6, pied - 2)]), [2, 1])
            img[mf, :3] = R["sauge"][2 if s < 0 else 1]
            img[mf, 3] = 255
        for y in range(pied - 7, pied):
            img[y, cx, :3] = R["sauge"][1]
            img[y, cx, 3] = 255
        m = T.ellipse(W, H, cx + 0.5, pied - 10, 3.2, 3.8)
        rp = R["bulbe_eteint"] if etat == 0 else R["bulbe"]
        T.ombrer(img, m, rp if etat != 1 else R["bulbe"][:4], rayon=2, force=1.6, trame=False)
        if etat == 2:
            mc = T.ellipse(W, H, cx + 0.5, pied - 10.5, 1.6, 2.0)
            img[mc, :3] = R["bulbe"][4]
        images.append(img)
    return images, (W // 2, pied)


def halo(rayon=10, couleur=(221, 231, 162)):
    """Une lueur ronde tramée (pour un mélange additif) : pas une lumière dynamique, un dessin."""
    w = rayon * 2 + 1
    img = T.toile(w, w)
    yy, xx = np.mgrid[0:w, 0:w]
    d = np.sqrt((xx - rayon) ** 2 + (yy - rayon) ** 2) / rayon
    seuil = np.tile(T.BAYER4, (w // 4 + 1, w // 4 + 1))[:w, :w]
    for niveau, (lim, a) in enumerate([(0.35, 130), (0.65, 80), (1.0, 40)]):
        m = (d <= lim) & (img[..., 3] == 0)
        if niveau == 2:
            m &= seuil < 0.55
        img[m, :3] = couleur
        img[m, 3] = a
    return img, (rayon, rayon)


def lianes(graine=0, largeur=40, hauteur=80, n_images=6):
    """Rideau de lianes sèches qui bouche un passage (image 0) et se rétracte vers le haut (dernière)."""
    rng = _rng(graine)
    W, H = largeur + 10, hauteur + 4
    brins = [(rng.uniform(4, W - 4), rng.uniform(0.75, 1.0), rng.uniform(0, 6.28), rng.uniform(1.5, 3)) for _ in range(int(largeur / 3))]
    images = []
    for k in range(n_images):
        t = k / (n_images - 1)
        img = T.toile(W, H)
        m = T.masque(W, H)
        # attache : une masse de bois sec en haut
        m |= T.ellipse(W, H, W / 2, 3, W / 2 - 1, 5)
        for (x, L, ph, ep) in brins:
            long = hauteur * L * (1 - 0.82 * t)
            n = max(3, int(long / 6))
            pts = [(x + math.sin(ph + i * 0.9) * 2 * (1 + t * 2), 2 + long * i / n) for i in range(n + 1)]
            if t > 0:
                # la pointe s'enroule en remontant
                bout = pts[-1]
                for j in range(1, 4):
                    a = ph + j * 1.4
                    pts.append((bout[0] + math.cos(a) * 3 * t, bout[1] - j * 2 * t))
            m |= T.trait(W, H, T.courbe(pts), [ep, ep * 0.7])
        bru = T.bruit(W, H, 2, graine)
        T.ombrer(img, m, R["bois_sec"][:6], rayon=1.5, force=1.6, bruit_=bru, ampl_bruit=0.4, decalage=-0.15)
        # épines
        ys, xs = np.where(T.bord(m))
        for i in range(0, len(xs), 23):
            x, y = xs[i], ys[i]
            for dx, dy in ((1, -1), (-1, -1)):
                if 0 <= x + dx < W and 0 <= y + dy < H and img[y + dy, x + dx, 3] == 0 and rng.random() < 0.5:
                    img[y + dy, x + dx, :3] = R["bois_sec"][1]
                    img[y + dy, x + dx, 3] = 255
        images.append(img)
    return images, (W // 2, 0)


# =============================================================================================================
# Petite flore commune (herbes, fleurs, roseaux, champignons) et plantes cultivées.
# =============================================================================================================
def herbes(graine=0, largeur=24, hauteur=10, rampe="sauge", fleurs=0):
    rng = _rng(graine)
    W, H = largeur + 4, hauteur + 4
    img = T.toile(W, H)
    pied = H - 1
    rp = R[rampe]
    for i in range(int(largeur * 0.8)):
        x = rng.uniform(2, W - 2)
        h = hauteur * rng.uniform(0.35, 1.0) * (1 - abs(x - W / 2) / (W / 2) * 0.5)
        incl = rng.uniform(-0.5, 0.5) * h
        ch = T.courbe([(x, pied), (x + incl * 0.3, pied - h * 0.6), (x + incl, pied - h)])
        for j, p in enumerate(ch):
            px, py = int(p[0]), int(p[1])
            if 0 <= px < W and 0 <= py < H:
                img[py, px, :3] = rp[min(len(rp) - 1, 1 + int(j / len(ch) * (len(rp) - 2)) + (1 if incl < 0 else 0))]
                img[py, px, 3] = 255
    for _ in range(fleurs):
        x, y = int(rng.uniform(3, W - 3)), int(pied - hauteur * rng.uniform(0.6, 1.0))
        c = [R["clochette"][5], R["seve_or"][4], R["capsule"][6], R["fruit"][4]][int(rng.integers(0, 4))]
        for dx, dy in ((0, 0), (1, 0), (0, -1), (-1, 0), (0, 1)):
            if 0 <= y + dy < H and 0 <= x + dx < W:
                img[y + dy, x + dx, :3] = c if (dx, dy) != (0, 0) else R["seve_or"][2]
                img[y + dy, x + dx, 3] = 255
    return img, (W // 2, pied)


def roseaux(graine=0, n=7, hauteur=50):
    rng = _rng(graine)
    W, H = n * 5 + 16, hauteur + 10
    img = T.toile(W, H)
    pied = H - 2
    for i in range(n):
        x = 8 + i * 5 + rng.uniform(-2, 2)
        h = hauteur * rng.uniform(0.55, 1.0)
        incl = rng.uniform(-6, 6)
        ch = T.courbe([(x, pied), (x + incl * 0.4, pied - h * 0.6), (x + incl, pied - h)])
        m = T.trait(W, H, ch, [2, 1])
        img[m, :3] = R["mousse"][3 if i % 2 else 2]
        img[m, 3] = 255
        if rng.random() < 0.6:
            # épi : une petite masse plus sombre, ou une perle bleutée (végétation « inhabituelle »)
            p = ch[int(len(ch) * 0.82)]
            if rng.random() < 0.5:
                me = T.ellipse(W, H, p[0], p[1], 1.6, 4)
                T.ombrer(img, me, R["racine"][2:], rayon=1, force=1, trame=False)
            else:
                me = T.ellipse(W, H, p[0], p[1] - 3, 2.2, 2.2)
                T.ombrer(img, me, R["verre"][2:], rayon=1, force=1, trame=False)
    return img, (W // 2, pied)


def champignons(graine=0, n=4, lueur=False):
    rng = _rng(graine)
    W, H = 40, 26
    img = T.toile(W, H)
    pied = H - 2
    for i in range(n):
        x = 6 + i * (28 / max(1, n - 1)) + rng.uniform(-2, 2)
        h = rng.uniform(5, 16)
        r = rng.uniform(2.5, 5)
        mp = T.trait(W, H, np.array([(x, pied), (x + rng.uniform(-1, 1), pied - h)]), [2, 1.5])
        img[mp, :3] = R["champi"][3]
        img[mp, 3] = 255
        mc = T.polygone(W, H, [(x - r, pied - h + 1), (x - r * 0.6, pied - h - r * 0.7), (x + r * 0.6, pied - h - r * 0.7), (x + r, pied - h + 1)])
        T.ombrer(img, mc, R["champi"] if not lueur else R["seve_mauve"], rayon=1.5, force=1.4, trame=False)
        if lueur:
            img[int(pied - h), int(x), :3] = R["seve_mauve"][4]
    return img, (W // 2, pied)


def plante_potager(graine=0, type_="chou"):
    rng = _rng(graine)
    W, H = 22, 20
    img = T.toile(W, H)
    pied = H - 2
    cx = W / 2
    if type_ == "chou":
        # rosette de larges feuilles bleutées, « chou » d'un autre monde : feuilles en coupe, nervures claires
        m = T.masque(W, H)
        for k in range(6):
            a = -math.pi / 2 + (k - 2.5) * 0.48
            m |= T.ellipse(W, H, cx + math.cos(a) * 5, pied - 4 + math.sin(a) * 4, 4, 2.6)
        T.ombrer(img, m, R["voile"][:5], rayon=2, force=2, trame=False)
        mc = T.ellipse(W, H, cx, pied - 6, 3, 3)
        T.ombrer(img, mc, R["sauge"], rayon=2, force=2, trame=False)
    elif type_ == "tige":
        # tiges à perles : de petites baies dorées le long de tiges fines
        for k in range(3):
            x = cx + (k - 1) * 4
            ch = T.courbe([(x, pied), (x + rng.uniform(-2, 2), pied - 9), (x + rng.uniform(-3, 3), pied - 16)])
            mt = T.trait(W, H, ch, [1.5, 1])
            img[mt, :3] = R["sauge"][2]
            img[mt, 3] = 255
            for p in ch[4::4]:
                img[int(p[1]), int(p[0]) + 1, :3] = R["seve_or"][4]
                img[int(p[1]), int(p[0]) + 1, 3] = 255
    else:
        # bulbe-racine à demi sorti de terre, feuilles en panache
        m = T.ellipse(W, H, cx, pied - 2, 4, 3.5)
        T.ombrer(img, m, R["fruit"], rayon=2, force=2, trame=False)
        for s in (-1, 0, 1):
            ch = T.courbe([(cx, pied - 5), (cx + s * 3, pied - 10), (cx + s * 6, pied - 13)])
            mf = T.trait(W, H, ch, [2, 1])
            img[mf, :3] = R["feuille"][4 + (s > 0)]
            img[mf, 3] = 255
    return img, (int(cx), pied)


def fruitier(graine=0, hauteur=210, largeur=220):
    """Arbre du verger : branches courbées, grandes feuilles-voiles, fruits translucides (posés à part)."""
    rng = _rng(graine)
    img, attaches, ancre = arbre_lanternes(graine, hauteur, largeur, fruits=True)
    H, W = img.shape[:2]
    # quelques grandes feuilles-voiles dans la ramure
    for _ in range(4):
        v, (ax, ay) = voile(graine * 7 + _, longueur=int(rng.uniform(24, 36)), hauteur=7, rampe="sauge", attache=False)
        x = int(ancre[0] + rng.uniform(-largeur * 0.35, largeur * 0.25))
        y = int(rng.uniform(H * 0.1, H * 0.35))
        T.coller(img, v, x, y)
    return img, attaches, ancre
