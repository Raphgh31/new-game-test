"""Architecture organique (brief, § 12) et objets des lieux habités.

Quatre familles : nids-racines (ouvertures rondes dans des racines épaisses), coques (feuilles séchées, fibres,
membranes), chambres creuses (cavités dans les troncs), nœuds (structures collectives où se rejoignent arbres et
racines). Jamais de fenêtre rectangulaire, de porte standard ni de toit en pente : des ouvertures rondes ou en
goutte, des rideaux de fibres, des formes qui ont poussé.
"""
import math

import numpy as np

import toile as T
import flore as F
from palette_decor import R


def _rng(g):
    return np.random.default_rng(g)


def _ouverture(img, m, cx, cy, rx, ry, rampe, lueur=False, rideau=False, graine=0):
    """Une ouverture ronde : creux sombre, lèvre épaisse éclairée au bas, éventuellement un rideau de fibres
    ou une lueur chaude au fond (quelqu'un a vécu là)."""
    H, W = img.shape[:2]
    mo = T.ellipse(W, H, cx, cy, rx, ry) & m
    img[mo, :3] = R["terre"][1]
    img[mo, 3] = 255
    if lueur:
        ml = T.ellipse(W, H, cx + rx * 0.15, cy + ry * 0.25, rx * 0.55, ry * 0.45) & mo
        img[ml, :3] = R["capsule"][1]
        ml2 = T.ellipse(W, H, cx + rx * 0.2, cy + ry * 0.35, rx * 0.3, ry * 0.25) & mo
        img[ml2, :3] = R["capsule"][3]
    if rideau:
        rng = _rng(graine)
        for x in range(int(cx - rx), int(cx + rx) + 1, 2):
            long = int(ry * rng.uniform(0.6, 1.6))
            for y in range(int(cy - ry), min(H, int(cy - ry) + long)):
                if 0 <= x < W and mo[y, x] and rng.random() < 0.85:
                    img[y, x, :3] = R["fibre"][2 + (x // 2) % 2]
    levre = T.dilater(mo, 2) & m & ~mo
    img[levre, :3] = rampe[1]
    bas = levre & np.roll(mo, -2, axis=0)
    img[bas, :3] = rampe[4]
    return mo


def coque(graine=0, largeur=70, hauteur=90, suspendue=True, lueur=True):
    """Une coque : abri en forme de goutte, tissé de fibres et couvert de feuilles séchées en écailles."""
    rng = _rng(graine)
    W, H = largeur + 12, hauteur + (40 if suspendue else 8)
    img = T.toile(W, H)
    cx = W / 2
    top = 40 if suspendue else 4
    cy = top + hauteur * 0.55
    pts = []
    for a in np.linspace(0, 2 * math.pi, 60):
        r = 1.0 - 0.45 * max(0, -math.sin(a)) ** 1.5
        pts.append((cx + largeur / 2 * math.cos(a) * r, cy + hauteur * 0.5 * math.sin(a) * (1.0 if math.sin(a) > 0 else 1.1)))
    m = T.polygone(W, H, pts)
    bru = T.bruit(W, H, 2, graine, octaves=2)
    T.ombrer(img, m, R["fibre"], rayon=10, force=2.2, bruit_=bru, ampl_bruit=0.3)
    # fibres tissées : bandes horizontales courbes
    for k in range(int(hauteur / 6)):
        y0 = top + 6 + k * 6
        for x in range(int(cx - largeur / 2), int(cx + largeur / 2)):
            y = int(y0 + 2 * math.sin((x - cx) / largeur * math.pi) + ((x // 3) % 2))
            if 0 <= y < H and m[y, x]:
                img[y, x, :3] = R["fibre"][max(0, int(img[y, x, 0] > 120) + 1)]
    # écailles de feuilles séchées sur le haut
    for k in range(int(largeur * hauteur / 260)):
        a = rng.uniform(math.pi * 1.05, math.pi * 1.95)
        rr = rng.uniform(0.3, 0.95)
        x = cx + largeur / 2 * math.cos(a) * rr
        y = cy + hauteur * 0.55 * math.sin(a) * rr
        mf = T.ellipse(W, H, x, y, rng.uniform(4, 7), rng.uniform(2, 3)) & m
        T.ombrer(img, mf, R["bois_sec"][1:], rayon=1.5, force=1.6, trame=False)
    # ouverture ronde, un peu de côté
    ox = cx + rng.choice([-1, 1]) * largeur * 0.12
    _ouverture(img, m, ox, cy + hauteur * 0.08, largeur * 0.2, hauteur * 0.17, R["fibre"], lueur=lueur, rideau=True, graine=graine)
    if suspendue:
        # attache : un pédoncule tressé
        mt = T.trait(W, H, T.courbe([(cx, 0), (cx + rng.uniform(-4, 4), top * 0.5), (cx, top + 6)]), [3, 4, 6])
        T.ombrer(img, mt, R["racine"], rayon=1.5, force=1.6)
        ancre = (int(cx), 0)
    else:
        ancre = (int(cx), H - 2)
    return img, ancre


def nid_racines(graine=0, largeur=160, hauteur=110, lueur=False):
    """Un nid-racines : une masse de racines épaisses enroulées, percée d'une ouverture ronde irrégulière."""
    rng = _rng(graine)
    W, H = largeur + 20, hauteur + 10
    img = T.toile(W, H)
    pied = H - 2
    m = T.masque(W, H)
    for k in range(9):
        a0 = rng.uniform(0, math.pi)
        x0 = W / 2 + math.cos(a0) * largeur * 0.45
        pts = [(x0, pied)]
        for j in range(1, 5):
            a = a0 + j * 0.7 * (1 if k % 2 else -1)
            pts.append((W / 2 + math.cos(a) * largeur * 0.42 * (1 - j * 0.08), pied - hauteur * 0.5 - math.sin(a) * hauteur * 0.45))
        m |= T.trait(W, H, T.courbe(pts), [rng.uniform(14, 24), rng.uniform(10, 18), rng.uniform(6, 10)])
    m |= T.ellipse(W, H, W / 2, pied - hauteur * 0.45, largeur * 0.38, hauteur * 0.42)
    bru = T.bruit(W, H, 2, graine, octaves=2)
    stries = np.repeat(T.bruit(W, H // 6 + 1, 2, graine + 3), 6, axis=0)[:H]
    T.ombrer(img, m, R["racine"], rayon=7, force=2.4, bruit_=bru * 0.5 + stries * 0.5, ampl_bruit=0.5)
    _ouverture(img, m, W / 2 + rng.uniform(-8, 8), pied - hauteur * 0.38, largeur * 0.17, hauteur * 0.24, R["racine"],
               lueur=lueur, rideau=rng.random() < 0.6, graine=graine)
    return img, (W // 2, pied)


def tronc_creux(graine=0, largeur=150, hauteur=260, ouverture=True, lueur=True, rampe="ecorce"):
    """Un tronc large avec une chambre creuse : ouverture en goutte au pied, bourrelets de l'écorce autour."""
    rng = _rng(graine)
    W, H = largeur + 60, hauteur + 6
    img = T.toile(W, H)
    pied = H - 2
    cx = W / 2
    m = T.trait(W, H, T.courbe([(cx, pied), (cx + rng.uniform(-6, 6), pied - hauteur * 0.5), (cx + rng.uniform(-10, 10), 0)]),
                [largeur, largeur * 0.82, largeur * 0.7])
    # contreforts
    for s in (-1, 1):
        m |= T.polygone(W, H, [(cx + s * largeur * 0.3, pied - hauteur * 0.25), (cx + s * (largeur / 2 + 26), pied), (cx + s * largeur * 0.2, pied)])
    stries = np.repeat(T.bruit(W, H // 10 + 1, 2.2, graine + 4), 10, axis=0)[:H]
    bru = T.bruit(W, H, 2, graine, octaves=2)
    T.ombrer(img, m, R[rampe], rayon=largeur * 0.3, force=2.2, bruit_=stries * 0.6 + bru * 0.4, ampl_bruit=0.6)
    # lignes d'écorce verticales
    for x in range(int(cx - largeur / 2), int(cx + largeur / 2), int(rng.integers(6, 10))):
        for y in range(0, pied):
            xx = int(x + math.sin(y / 23 + x) * 2)
            if 0 <= xx < W and m[y, xx] and stries[y, xx] > 0.45:
                img[y, xx, :3] = R[rampe][2]
    if ouverture:
        _ouverture(img, m, cx + rng.uniform(-6, 6), pied - 30, 17, 30, R[rampe], lueur=lueur, rideau=True, graine=graine)
    return img, (int(cx), pied)


def grand_arbre_heros(graine=7, largeur=560, hauteur=780):
    """L'arbre du héros (salle 17) : un tronc monumental creux sur de grosses racines, une ouverture aménagée,
    des lucarnes rondes, un balcon d'amadou, et une cime d'arbre-parapluie géant, en trois étages."""
    rng = _rng(graine)
    W, H = largeur + 260, hauteur          # assez large pour les trois étages de la cime (le plus grand déborde)
    img = T.toile(W, H)
    pied = H - 2
    cx = W / 2
    lt = largeur * 0.3
    m = T.trait(W, H, T.courbe([(cx, pied - 20), (cx - 14, pied - hauteur * 0.3), (cx + 4, pied - hauteur * 0.48), (cx + 10, pied - hauteur * 0.62)]),
                [lt * 1.15, lt * 0.8, lt * 0.62, lt * 0.5])
    # racines-contreforts massives
    for k, s in enumerate((-1, -1, 1, 1, -1, 1)):
        L = largeur * rng.uniform(0.18, 0.4)
        h0 = rng.uniform(0.06, 0.18) * hauteur
        x0 = cx + s * lt * 0.25
        m |= T.trait(W, H, T.courbe([(x0, pied - h0), (x0 + s * L * 0.25, pied - h0 * 0.35), (x0 + s * L * 0.6, pied - 8),
                                    (x0 + s * L, pied - 1)]), [lt * 0.3, lt * 0.22, lt * 0.12, 4])
    # maîtresses branches vers les étages de la cime
    sommet = (cx + 10, pied - hauteur * 0.62)
    etages = [(cx - largeur * 0.12, pied - hauteur * 0.66, largeur * 0.5), (cx + largeur * 0.14, pied - hauteur * 0.8, largeur * 0.4),
              (cx - largeur * 0.02, pied - hauteur * 0.93, largeur * 0.28)]
    for (ex, ey, rx) in etages:
        m |= T.trait(W, H, T.courbe([sommet, ((sommet[0] + ex) / 2, (sommet[1] + ey) / 2 - 10), (ex, ey + 6)]), [lt * 0.35, lt * 0.18])
    stries = np.repeat(T.bruit(W, H // 10 + 1, 2.4, graine + 4), 10, axis=0)[:H]
    bru = T.bruit(W, H, 2, graine, octaves=2)
    T.ombrer(img, m, R["ecorce"], rayon=lt * 0.28, force=2.3, bruit_=stries * 0.6 + bru * 0.4, ampl_bruit=0.6, decalage=0.05)
    for x in range(int(cx - lt / 2), int(cx + lt / 2), 7):
        for y in range(int(pied - hauteur * 0.6), pied):
            xx = int(x + math.sin(y / 29 + x) * 2.5)
            if 0 <= xx < W and m[y, xx] and stries[y, xx] > 0.5:
                img[y, xx, :3] = R["ecorce"][2]
    # l'entrée du foyer : goutte haute, rideau de fibres, lueur chaude ; un seuil de racine
    _ouverture(img, m, cx - 6, pied - 46, 22, 40, R["ecorce"], lueur=True, rideau=True, graine=graine)
    # lucarnes rondes, inégales, une seule allumée
    _ouverture(img, m, cx + lt * 0.22, pied - hauteur * 0.28, 7, 8, R["ecorce"], lueur=True)
    _ouverture(img, m, cx - lt * 0.25, pied - hauteur * 0.4, 5, 6, R["ecorce"], lueur=False)
    # cime : trois étages d'ombrelle (le même vocabulaire que les arbres-parapluies, en géant)
    for (ex, ey, rx) in sorted(etages, key=lambda e: -e[1]):
        F._cime_parapluie(img, rng, ex, ey, rx, "feuille", graine + int(ex), 0.05)
    return img, (int(cx), pied)


# --- Objets et mobilier (intérieurs) ---------------------------------------------------------------------------
def lit_cosse(graine=0):
    """Lit : une demi-cosse posée au sol, garnie de mousse et d'une couverture de fibres."""
    rng = _rng(graine)
    W, H = 74, 30
    img = T.toile(W, H)
    pied = H - 2
    m = T.polygone(W, H, [(3, pied - 14), (10, pied - 2), (W - 10, pied - 2), (W - 3, pied - 16), (W - 8, pied - 10), (8, pied - 9)])
    m |= T.ellipse(W, H, W / 2, pied - 7, W / 2 - 4, 7)
    T.ombrer(img, m, R["bois_sec"], rayon=4, force=2.2)
    mm = T.ellipse(W, H, W / 2, pied - 12, W / 2 - 9, 5)
    T.ombrer(img, mm, R["mousse"][1:], rayon=2, force=2, bruit_=T.bruit(W, H, 1.5, graine), ampl_bruit=0.5)
    mc = T.polygone(W, H, [(W * 0.45, pied - 16), (W - 12, pied - 15), (W - 14, pied - 8), (W * 0.5, pied - 9)])
    T.ombrer(img, mc, R["mauve"][2:], rayon=2, force=1.8)
    for x in range(int(W * 0.47), W - 14, 3):
        for y in range(pied - 15, pied - 8):
            if mc[y, x]:
                img[y, x, :3] = R["mauve"][3]
    return img, (W // 2, pied)


def table_champignon(graine=0):
    W, H = 48, 30
    img = T.toile(W, H)
    pied = H - 2
    mp = T.trait(W, H, np.array([(W / 2, pied), (W / 2 + 1, pied - 14)]), [7, 5])
    T.ombrer(img, mp, R["champi"], rayon=2, force=2)
    mt = T.polygone(W, H, [(3, pied - 15), (8, pied - 20), (W - 8, pied - 21), (W - 3, pied - 16), (W - 8, pied - 13), (8, pied - 13)])
    T.ombrer(img, mt, R["bois_sec"], rayon=3, force=2)
    for x in range(8, W - 8, 5):
        img[pied - 14, x, :3] = R["bois_sec"][1]
    return img, (W // 2, pied)


def etagere(graine=0, objets=True):
    """Étagère d'amadou : trois consoles en demi-lune qui poussent du mur, des trouvailles posées dessus."""
    rng = _rng(graine)
    W, H = 60, 80
    img = T.toile(W, H)
    for k in range(3):
        y = 14 + k * 24
        x0 = rng.uniform(2, 10)
        m = T.polygone(W, H, [(x0, y), (W - x0 - rng.uniform(0, 8), y - 1), (W - 10, y + 6), (x0 + 8, y + 7)])
        T.ombrer(img, m, R["champi"], rayon=2, force=2)
        if objets:
            x = x0 + 6
            while x < W - 16:
                choix = int(rng.integers(0, 5))
                if choix == 0:      # coquille
                    mo = T.ellipse(W, H, x + 3, y - 3, 3.5, 2.6)
                    T.ombrer(img, mo, R["fruit"][2:], rayon=1.5, force=1.6, trame=False)
                elif choix == 1:    # galet bleu
                    mo = T.ellipse(W, H, x + 2, y - 2, 2.5, 2)
                    T.ombrer(img, mo, R["pierre_bleue"][3:], rayon=1, force=1.6, trame=False)
                elif choix == 2:    # gourde
                    mo = T.ellipse(W, H, x + 3, y - 4, 3, 4) | T.ellipse(W, H, x + 3, y - 9, 1.5, 2)
                    T.ombrer(img, mo, R["capsule"][1:], rayon=1.5, force=1.6, trame=False)
                elif choix == 3:    # plume
                    for j in range(7):
                        img[y - 1 - j, int(x + 2 + j * 0.4), :3] = R["clochette"][5 - j // 3]
                        img[y - 1 - j, int(x + 2 + j * 0.4), 3] = 255
                else:               # graine sèche
                    mo = T.ellipse(W, H, x + 2, y - 2, 2, 2)
                    T.ombrer(img, mo, R["bois_sec"][1:], rayon=1, force=1.6, trame=False)
                x += rng.uniform(7, 11)
    return img, (W // 2, H - 2)


def support_ombrelle():
    """Le support où se range l'ombrelle du père : une racine fourchue polie, deux crochets de bois."""
    W, H = 30, 64
    img = T.toile(W, H)
    pied = H - 2
    m = T.trait(W, H, T.courbe([(15, pied), (14, pied - 30), (16, pied - 50)]), [6, 4])
    for s in (-1, 1):
        m |= T.trait(W, H, T.courbe([(15, pied - 44), (15 + s * 6, pied - 52), (15 + s * 7, pied - 58)]), [3, 2])
    m |= T.ellipse(W, H, 15, pied - 1, 9, 2.5)
    T.ombrer(img, m, R["bois_sec"], rayon=2, force=2.2)
    return img, (15, pied)


def jarres(graine=0, n=3):
    rng = _rng(graine)
    W, H = 50, 30
    img = T.toile(W, H)
    pied = H - 2
    for k in range(n):
        x = 9 + k * 15 + rng.uniform(-2, 2)
        h = rng.uniform(10, 18)
        m = T.ellipse(W, H, x, pied - h * 0.45, h * 0.42, h * 0.45) | T.ellipse(W, H, x, pied - h * 0.95, h * 0.17, h * 0.2)
        T.ombrer(img, m, R[["capsule", "fibre", "fruit"][k % 3]][1:], rayon=2.5, force=2)
        img[int(pied - h * 1.12), int(x) - 1:int(x) + 2, :3] = R["bois_sec"][1]
        img[int(pied - h * 1.12), int(x) - 1:int(x) + 2, 3] = 255
    return img, (W // 2, pied)


def caisse_graines(graine=0):
    """Une « caisse » naturelle : une grande coque de noix fendue, pleine de graines."""
    rng = _rng(graine)
    W, H = 40, 26
    img = T.toile(W, H)
    pied = H - 2
    m = T.ellipse(W, H, W / 2, pied - 7, W / 2 - 3, 9) & (np.mgrid[0:H, 0:W][0] > pied - 12)
    T.ombrer(img, m, R["bois_sec"], rayon=3, force=2)
    for x in range(5, W - 5, 4):
        for y in range(pied - 11, pied):
            if m[y, x]:
                img[y, x, :3] = R["bois_sec"][2]
    for _ in range(14):
        gx, gy = rng.uniform(8, W - 8), pied - 12 - rng.uniform(-1, 4)
        mg = T.ellipse(W, H, gx, gy, 2, 1.6)
        T.ombrer(img, mg, R[rng.choice(["capsule", "fruit", "seve_or"])][1:], rayon=1, force=1.5, trame=False)
    return img, (W // 2, pied)


def outil(graine=0):
    """Outils simples et non humains : une griffe à fouir en os sur un manche de racine, une cuiller-coquille."""
    rng = _rng(graine)
    W, H = 30, 40
    img = T.toile(W, H)
    if graine % 2 == 0:
        m = T.trait(W, H, T.courbe([(8, 38), (12, 20), (14, 6)]), [3, 2])
        T.ombrer(img, m, R["racine"], rayon=1, force=1.5, trame=False)
        for s in (-1, 0, 1):
            mg = T.trait(W, H, T.courbe([(14, 7), (14 + s * 3, 3), (14 + s * 5, 1)]), [2, 1])
            img[mg, :3] = R["os"][6]
            img[mg, 3] = 255
    else:
        m = T.trait(W, H, T.courbe([(6, 36), (14, 22), (18, 14)]), [2.5, 1.5])
        T.ombrer(img, m, R["bois_sec"], rayon=1, force=1.5, trame=False)
        mc = T.ellipse(W, H, 20, 10, 6, 5)
        T.ombrer(img, mc, R["fruit"][1:], rayon=2, force=1.6, trame=False)
    return img, (W // 2, H - 2)


def banc_rondin(graine=0, largeur=70):
    """Un lieu de repos : un tronc couché, poli par l'usage, un coussin de mousse."""
    rng = _rng(graine)
    W, H = largeur + 8, 26
    img = T.toile(W, H)
    pied = H - 2
    m = T.trait(W, H, np.array([(8, pied - 8), (W - 8, pied - 9)]), 14)
    T.ombrer(img, m, R["ecorce_pale"], rayon=5, force=2.4)
    me = T.ellipse(W, H, W - 8, pied - 9, 5, 7)
    T.ombrer(img, me, R["bois_sec"], rayon=2, force=1.5)
    for r in (2, 4):
        for a in np.linspace(0, 2 * math.pi, 16):
            x, y = int(W - 8 + r * 0.7 * math.cos(a)), int(pied - 9 + r * math.sin(a))
            if me[y, x]:
                img[y, x, :3] = R["bois_sec"][2]
    mm = T.ellipse(W, H, W * 0.4, pied - 15, largeur * 0.2, 3)
    T.ombrer(img, mm, R["mousse"][2:], rayon=1.5, force=1.6, trame=False)
    return img, (W // 2, pied)


def carre_potager(graine=0, largeur=120):
    """Un carré cultivé : bordure de racines tressées, terre retournée, rangs de plantes d'ici, tuteurs."""
    rng = _rng(graine)
    W, H = largeur + 8, 34
    img = T.toile(W, H)
    pied = H - 2
    mb = T.polygone(W, H, [(4, pied - 5), (W - 4, pied - 5), (W - 3, pied), (3, pied)])
    T.ombrer(img, mb, R["terre_claire"][:5], rayon=2, force=2)
    for x in range(4, W - 4, 2):
        img[pied - 5 + (x // 2) % 2, x, :3] = R["racine"][4]
    x = 12
    k = 0
    while x < W - 12:
        p, (ax, ay) = F.plante_potager(graine * 31 + k, ["chou", "tige", "racine"][(k // 2) % 3])
        T.coller(img, p, int(x - ax), int(pied - 5 - ay))
        if k % 3 == 1:
            for y in range(pied - 24, pied - 4):
                img[y, int(x) + 6, :3] = R["bois_sec"][3]
                img[y, int(x) + 6, 3] = 255
        x += rng.uniform(14, 20)
        k += 1
    return img, (W // 2, pied)


def dessin_mural(graine=0):
    """Dessins laissés par les amis du héros : traits de craie sur l'écorce (soleil, silhouettes rondes)."""
    rng = _rng(graine)
    W, H = 60, 40
    img = T.toile(W, H)
    c = R["creme"] if "creme" in R else (240, 232, 210)
    c = (232, 224, 204)
    for a in np.linspace(0, 2 * math.pi, 22, endpoint=False):
        img[int(12 + 6 * math.sin(a)), int(14 + 6 * math.cos(a)), :3] = c
        img[int(12 + 6 * math.sin(a)), int(14 + 6 * math.cos(a)), 3] = 200
    for a in np.linspace(0, 2 * math.pi, 8, endpoint=False):
        for r in (8, 9):
            img[int(12 + r * math.sin(a)), int(14 + r * math.cos(a)), :3] = c
            img[int(12 + r * math.sin(a)), int(14 + r * math.cos(a)), 3] = 200
    # trois silhouettes : une petite (le héros, une capuche pointue) et deux rondes (ses amis)
    for k, (x, h, pointe) in enumerate([(32, 12, True), (42, 16, False), (52, 10, False)]):
        for a in np.linspace(0, 2 * math.pi, 18, endpoint=False):
            img[int(34 - h / 2 + h / 2 * math.sin(a)), int(x + 4 * math.cos(a)), :3] = c
            img[int(34 - h / 2 + h / 2 * math.sin(a)), int(x + 4 * math.cos(a)), 3] = 200
        if pointe:
            for j in range(4):
                img[34 - h - j, x + j, :3] = c
                img[34 - h - j, x + j, 3] = 200
    return img, (W // 2, H - 2)
