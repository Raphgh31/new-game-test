"""Les Ossements de Pierre : roches, côtes de pierre courbes, murs à ouvertures rondes, dalles, l'arche et la tour.

Une architecture dont l'origine reste inconnue : rien d'humain (ni blocs taillés à angle droit, ni fenêtres
rectangulaires). Des formes courbes, comme des os ou des vertèbres, gravées de cercles presque effacés.
"""
import math

import numpy as np

import toile as T
from palette_decor import R


def _rng(g):
    return np.random.default_rng(g)


def _forme_radiale(W, H, cx, cy, rx, ry, rng, n=14, irreg=0.18, plat_bas=True):
    pts = []
    for i in range(n):
        a = 2 * math.pi * i / n
        r = 1 + rng.uniform(-irreg, irreg)
        y = cy + ry * math.sin(a) * r
        if plat_bas and math.sin(a) > 0.3:
            y = min(y, cy + ry * 0.75)
        pts.append((cx + rx * math.cos(a) * r, y))
    return T.polygone(W, H, pts)


def mousse_dessus(img, m, graine, epaisseur=3, rampe="mousse", densite=0.55):
    """De la mousse sur le haut d'une forme : les pixels à moins de « epaisseur » du bord supérieur."""
    H, W = img.shape[:2]
    dessus = np.zeros_like(m)
    col_air = ~m
    # distance verticale à l'air au-dessus
    d = np.zeros(m.shape, dtype=int)
    run = np.zeros(W, dtype=int)
    for y in range(H):
        run = np.where(m[y], run + 1, 0)
        d[y] = run
    bru = T.bruit(W, H, 2.0, graine + 77)
    lim = epaisseur * (0.6 + bru)
    dessus = m & (d <= lim) & (T.bruit(W, H, 6, graine + 78) < densite + 0.25)
    rp = R[rampe]
    idx = np.clip((3 - d + bru * 2).astype(int), 0, len(rp) - 1) + 1
    idx = np.clip(idx, 0, len(rp) - 1)
    img[dessus, :3] = np.array(rp, dtype=np.uint8)[idx[dessus]]
    # pointes de mousse qui pendent un peu sur les flancs
    return dessus


def rocher(graine=0, w=40, h=26, rampe="os", mousse=True):
    rng = _rng(graine)
    W, H = w + 4, h + 4
    img = T.toile(W, H)
    m = _forme_radiale(W, H, W / 2, H / 2 + 1, w / 2, h / 2, rng)
    bru = T.bruit(W, H, 7, graine, octaves=2)
    T.ombrer(img, m, R[rampe], rayon=max(3, h * 0.35), force=2.4, bruit_=bru, ampl_bruit=0.35, trame=False)
    # fissures
    for _ in range(int(rng.integers(0, 3))):
        x = rng.uniform(W * 0.3, W * 0.7)
        ch = T.courbe([(x, H * 0.3), (x + rng.uniform(-5, 5), H * 0.55), (x + rng.uniform(-6, 6), H * 0.8)])
        for p in ch:
            if m[int(p[1]), int(p[0])]:
                img[int(p[1]), int(p[0]), :3] = R[rampe][1]
    if mousse:
        mousse_dessus(img, m, graine)
    return img, (W // 2, H - 2)


def _graver_cercles(img, m, cx, cy, r, rampe, rng):
    """Cercles concentriques presque effacés (un pixel sur deux ou trois manque)."""
    H, W = img.shape[:2]
    for k in range(int(rng.integers(2, 4))):
        rr = r * (1 - k * 0.3)
        for a in np.linspace(0, 2 * math.pi, int(rr * 7) + 6, endpoint=False):
            x, y = int(round(cx + rr * math.cos(a))), int(round(cy + rr * math.sin(a)))
            if 0 <= x < W and 0 <= y < H and m[y, x] and rng.random() < 0.7:
                img[y, x, :3] = rampe[1]


def cote(graine=0, hauteur=160, courbure=0.35, epaisseur=18, rampe="os", sens=1):
    """Une côte de pierre : un grand arc effilé qui sort du sol, comme un os de géant."""
    rng = _rng(graine)
    W, H = int(hauteur * (courbure + 0.25)) + epaisseur * 2 + 20, hauteur + 10
    img = T.toile(W, H)
    pied = H - 2
    x0 = epaisseur + 6 if sens > 0 else W - epaisseur - 6
    ch = T.courbe([(x0, pied), (x0 + sens * hauteur * courbure * 0.2, pied - hauteur * 0.5),
                   (x0 + sens * hauteur * courbure * 0.7, pied - hauteur * 0.88), (x0 + sens * hauteur * courbure, pied - hauteur + 4)])
    m = T.trait(W, H, ch, [epaisseur, epaisseur * 0.85, epaisseur * 0.5, 3])
    bru = T.bruit(W, H, 7, graine, octaves=2)
    T.ombrer(img, m, R[rampe], rayon=epaisseur * 0.45, force=2.6, bruit_=bru, ampl_bruit=0.3, trame=False)
    # anneaux (comme les jointures d'une vertèbre) et cercles gravés à la base
    for t in (0.25, 0.5):
        p = ch[int(t * (len(ch) - 1))]
        q = ch[int(t * (len(ch) - 1)) + 2]
        d = np.array(q) - np.array(p)
        n = np.array([-d[1], d[0]]) / (np.linalg.norm(d) + 1e-6)
        for k in range(-epaisseur, epaisseur):
            x, y = int(p[0] + n[0] * k * 0.5), int(p[1] + n[1] * k * 0.5)
            if 0 <= x < W and 0 <= y < H and m[y, x]:
                img[y, x, :3] = R[rampe][2]
    p = ch[int(0.12 * (len(ch) - 1))]
    _graver_cercles(img, m, p[0], p[1], epaisseur * 0.3, R[rampe], rng)
    mousse_dessus(img, m, graine, 2, densite=0.4)
    return img, (x0, pied)


def mur_courbe(graine=0, largeur=220, hauteur=150, trous=2, rampe="os"):
    """Un mur effondré fait de plaques courbes imbriquées (comme des écailles), percé d'ouvertures rondes."""
    rng = _rng(graine)
    W, H = largeur + 10, hauteur + 10
    img = T.toile(W, H)
    pied = H - 2
    # silhouette : un dôme cassé (le haut ébréché)
    pts = [(5, pied)]
    n = 16
    for i in range(n + 1):
        t = i / n
        x = 5 + t * largeur
        haut = hauteur * (0.55 + 0.45 * math.sin(math.pi * t) ** 0.6)
        if 0.15 < t < 0.85 and rng.random() < 0.25:
            haut *= rng.uniform(0.75, 0.9)          # brèches (adoucies par les voisins)
        pts.append((x, pied - haut))
    pts = [pts[0]] + [(pts[i][0], (pts[i - 1][1] + 2 * pts[i][1] + pts[min(len(pts) - 1, i + 1)][1]) / 4) for i in range(1, len(pts))]
    pts.append((5 + largeur, pied))
    m = T.polygone(W, H, pts)
    ouvertures = T.masque(W, H)
    for k in range(trous):
        cx = 5 + largeur * (k + 1) / (trous + 1) + rng.uniform(-10, 10)
        cy = pied - hauteur * rng.uniform(0.35, 0.55)
        r = rng.uniform(12, 22)
        ouvertures |= T.ellipse(W, H, cx, cy, r, r * 1.05)
    bru = T.bruit(W, H, 7, graine, octaves=2)
    T.ombrer(img, m, R[rampe], rayon=8, force=2.0, bruit_=bru, ampl_bruit=0.35, decalage=-0.05)
    # écailles : arcs en rangées décalées
    for row in range(int(hauteur / 14)):
        y = pied - 8 - row * 14
        dec = 10 if row % 2 else 0
        for x in range(5 + dec, 5 + largeur, 22):
            for a in np.linspace(math.pi * 0.05, math.pi * 0.95, 14):
                px, py = int(x + 11 + 11 * math.cos(a)), int(y - 7 * math.sin(a) + 7)
                if 0 <= px < W and 0 <= py < H and m[py, px] and not ouvertures[py, px]:
                    img[py, px, :3] = R[rampe][2]
    # ouvertures : creuses, bord épais éclairé en bas (la lumière entre par le haut gauche)
    img[ouvertures & m] = 0
    anneau = T.dilater(ouvertures, 2) & m & ~ouvertures
    img[anneau, :3] = R[rampe][1]
    bas = anneau & np.roll(ouvertures, -2, axis=0)
    img[bas, :3] = R[rampe][4]
    _graver_cercles(img, m & ~T.dilater(ouvertures, 3), 5 + largeur * 0.15, pied - hauteur * 0.25, 9, R[rampe], rng)
    mousse_dessus(img, m & ~ouvertures, graine, 4)
    return img, (W // 2, pied)


def dalle(graine=0, largeur=40, rampe="os"):
    rng = _rng(graine)
    W, H = largeur + 4, 12
    img = T.toile(W, H)
    pts = [(2, 9), (4 + rng.uniform(0, 3), 4), (W - 5 - rng.uniform(0, 3), 3 + rng.uniform(0, 2)), (W - 2, 9)]
    m = T.polygone(W, H, pts)
    T.ombrer(img, m, R[rampe], rayon=2, force=2)
    mousse_dessus(img, m, graine, 3, densite=0.8)
    return img, (W // 2, 9)


def arche(graine=0, largeur=520, hauteur=420, rampe="os"):
    """L'arche monumentale (salle 09) : deux piliers courbes qui se rejoignent, des racines par-dessus."""
    rng = _rng(graine)
    W, H = largeur + 20, hauteur + 10
    img = T.toile(W, H)
    pied = H - 2
    ep = largeur * 0.11
    arc = T.courbe([(10 + ep / 2, pied), (14 + ep * 0.4, pied - hauteur * 0.55), (W * 0.3, pied - hauteur * 0.93),
                    (W * 0.5, pied - hauteur + ep * 0.4), (W * 0.7, pied - hauteur * 0.93), (W - 14 - ep * 0.4, pied - hauteur * 0.55),
                    (W - 10 - ep / 2, pied)])
    m = T.trait(W, H, arc, [ep * 1.25, ep, ep * 0.8, ep * 0.75, ep * 0.8, ep, ep * 1.25])
    bru = T.bruit(W, H, 7, graine, octaves=2)
    T.ombrer(img, m, R[rampe], rayon=ep * 0.4, force=2.4, bruit_=bru, ampl_bruit=0.3, trame=False)
    # vertèbres : jointures régulières le long de l'arc, cercles gravés à la clé
    for t in np.linspace(0.08, 0.92, 11):
        i = int(t * (len(arc) - 1))
        p, q = arc[i], arc[min(len(arc) - 1, i + 2)]
        d = np.array(q) - np.array(p)
        n = np.array([-d[1], d[0]]) / (np.linalg.norm(d) + 1e-6)
        for k in np.linspace(-ep * 0.7, ep * 0.7, int(ep * 2)):
            x, y = int(p[0] + n[0] * k), int(p[1] + n[1] * k)
            if 0 <= x < W and 0 <= y < H and m[y, x]:
                img[y, x, :3] = R[rampe][1]
    cle = arc[len(arc) // 2]
    _graver_cercles(img, m, cle[0], cle[1] + 2, ep * 0.32, R[rampe], rng)
    mousse_dessus(img, m, graine, 5)
    # racines aériennes qui enjambent et pendent de l'arche
    mr = T.masque(W, H)
    for k in range(5):
        x = W * rng.uniform(0.2, 0.8)
        top = pied - hauteur + ep * 0.2
        L = rng.uniform(0.3, 0.9) * hauteur
        mr |= T.trait(W, H, T.courbe([(x - rng.uniform(20, 60), top - 6), (x, top + 4), (x + rng.uniform(-10, 10), top + L * 0.5),
                                      (x + rng.uniform(-16, 16), top + L)]), [7, 5, 3, 1.5])
    T.ombrer(img, mr, R["racine"], rayon=2, force=2)
    return img, (W // 2, pied)


def tour(graine=0, largeur=180, hauteur=290, rampe="os"):
    """La tour oubliée (salle 27) : une colonne de « vertèbres » de pierre empilées, un peu tordue, percée
    d'ouvertures rondes ; une entrée basse ; lierre et racines. Ni créneaux ni toit."""
    rng = _rng(graine)
    W, H = largeur + 60, hauteur + 40
    img = T.toile(W, H)
    pied = H - 2
    cx = W / 2
    m = T.masque(W, H)
    disques = []
    y = pied
    k = 0
    while y > 40:
        t = (pied - y) / hauteur
        r = largeur / 2 * (1 - 0.4 * t) * rng.uniform(0.85, 1.05)
        hd = rng.uniform(40, 52) * (1 - 0.3 * t)
        dx = math.sin(t * 2.6 + 0.5) * largeur * 0.12
        disques.append((cx + dx, y - hd / 2, r, hd / 2))
        y -= hd * 0.95
        k += 1
    for (x, yc, r, hr) in disques:
        md = T.ellipse(W, H, x, yc, r, hr * 1.05)
        m |= md
        m |= T.ellipse(W, H, x, yc + hr, r * 0.62, hr * 0.7)      # la « taille » entre deux vertèbres
    # sommet brisé : une pointe courbe (comme une épine dorsale cassée)
    xt, yt, rt, _ = disques[-1]
    m |= T.trait(W, H, T.courbe([(xt, yt), (xt + rt * 0.3, yt - 20), (xt + rt * 0.9, yt - 34)]), [rt * 0.9, rt * 0.5, 3])
    bru = T.bruit(W, H, 7, graine, octaves=2)
    T.ombrer(img, m, R[rampe], rayon=12, force=2.2, bruit_=bru, ampl_bruit=0.3, trame=False)
    # jointures entre les vertèbres
    for (x, yc, r, hr) in disques:
        for xx in range(int(x - r), int(x + r)):
            yy = int(yc + hr * 1.05 * math.sqrt(max(0, 1 - ((xx - x) / r) ** 2)))
            if 0 <= yy < H and m[yy, xx]:
                img[yy, xx, :3] = R[rampe][1]
                if yy + 1 < H and m[yy + 1, xx]:
                    img[yy + 1, xx, :3] = R[rampe][2]
    # ouvertures rondes (fenêtres non humaines), l'entrée basse en ogive arrondie
    for (i, (x, yc, r, hr)) in enumerate(disques):
        if i in (2, 4, 6) and i < len(disques):
            ox = x + (r * 0.35 if i % 4 == 2 else -r * 0.3)
            mo = T.ellipse(W, H, ox, yc, 5 + (i == 4) * 2, 6 + (i == 4) * 2)
            img[mo & m, :3] = R["terre"][1]
            img[T.dilater(mo, 1) & m & ~mo & np.roll(mo, -1, axis=0), :3] = R[rampe][5]
    porte = T.ellipse(W, H, cx + disques[0][0] - cx, pied - 16, 13, 22) & (np.mgrid[0:H, 0:W][0] < pied)
    img[porte & m, :3] = R["terre"][0]
    img[T.dilater(porte, 2) & m & ~porte, :3] = R[rampe][2]
    _graver_cercles(img, m & ~T.dilater(porte, 3), cx + largeur * 0.25, pied - 40, 9, R[rampe], rng)
    # lierre et racines qui grimpent
    ml = T.masque(W, H)
    for _ in range(4):
        x = cx + rng.uniform(-largeur * 0.4, largeur * 0.4)
        pts = [(x, pied)]
        for j in range(1, 8):
            pts.append((x + math.sin(j * 1.3 + rng.uniform(0, 3)) * 10, pied - j * hauteur * rng.uniform(0.05, 0.09)))
        ml |= T.trait(W, H, T.courbe(pts), [4, 2])
    ml &= T.dilater(m, 2)
    T.ombrer(img, ml, R["racine"][1:], rayon=1.5, force=1.6)
    feuilles = ml & (T.bruit(W, H, 2, graine + 5) > 0.55)
    feuilles = T.dilater(feuilles, 1) & T.dilater(m, 1)
    img[feuilles, :3] = R["mousse"][3]
    img[feuilles, 3] = 255
    mousse_dessus(img, m, graine, 3)
    return img, (int(cx), pied)


def mecanisme(graine=0, rayon=60):
    """Mécanisme ancien (intérieur de la tour) : disques de pierre concentriques, rainures, encoches."""
    rng = _rng(graine)
    W = H = rayon * 2 + 8
    img = T.toile(W, H)
    c = W / 2
    for k, (r, rp) in enumerate([(rayon, "os"), (rayon * 0.72, "pierre_bleue"), (rayon * 0.44, "os"), (rayon * 0.18, "pierre_bleue")]):
        m = T.ellipse(W, H, c, c, r, r)
        T.ombrer(img, m, R[rp], rayon=4, force=2.2, decalage=-0.1 * k)
        # encoches sur le pourtour
        for a in np.linspace(0, 2 * math.pi, int(r / 4) + 4, endpoint=False):
            x, y = int(c + (r - 2) * math.cos(a + k)), int(c + (r - 2) * math.sin(a + k))
            if m[y, x]:
                img[y, x, :3] = R[rp][1]
    _graver_cercles(img, T.ellipse(W, H, c, c, rayon, rayon), c, c, rayon * 0.6, R["os"], rng)
    return img, (W // 2, H // 2)


def galet(graine=0, w=8, h=5, rampe="os"):
    rng = _rng(graine)
    W, H = w + 2, h + 2
    img = T.toile(W, H)
    m = T.ellipse(W, H, W / 2, H / 2, w / 2, h / 2)
    T.ombrer(img, m, R[rampe], rayon=2, force=2, trame=False)
    return img, (W // 2, H - 1)
