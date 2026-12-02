"""Le héros : enfant du peuple souterrain, élevé à la surface. 64 px de haut.

Proportions relevées sur l'image de référence (vue de face, mesurée à 169 px
puis ramenée à 64) :
  - pétales décolorés : dépassent de 5 px au-dessus du crâne, et de 6 à 8 px
    tout autour, en soleil (tête + pétales ≈ 34 px de large) ;
  - tête-bulbe : 22 × 22 px (≈ 34 % de la hauteur), yeux 6 × 9 tout en bas ;
  - un pixel d'ombre pour le cou ;
  - col épais (capuche rabattue) puis cape brune croisée, plus large que la
    tête en bas (≈ 26 px), ouverte sur une tunique claire, médaillon doré ;
  - jambes fines de 2 px : 9 px visibles, petit pied pointu.
Cellule 96 × 96 ; pieds posés sur y = 93 (contour en 94) ; axe du corps x = 48.
"""
import math
import numpy as np
from moteur import Toile, RAMPES
from yeux import poser_yeux

W = H = 96
SOL = 93
CX = 48
HY = 48          # centre de la tête debout
RX, RY = 11, 11

RAMPES["jambe"] = ("taupe", "ivoire_ch_o", "ivoire_ch")
RAMPES["col"] = ("brun", "brun_cl", "taupe")
RAMPES["tunique"] = ("taupe", "beige", "ivoire_ch")

LUMIERE = (-0.55, -0.85)


# --- Tête ---------------------------------------------------------------------------
def masque_tete(t, vue, hx, hy):
    """Tête-bulbe presque ronde, un peu plus pleine en haut et vers l'arrière."""
    if vue == "face":
        return t.ellipse(hx, hy, RX, RY) | t.ellipse(hx - 1, hy - 2, 10.5, 9.5)
    if vue == "dos":
        return t.ellipse(hx, hy, RX, RY) | t.ellipse(hx + 1, hy - 2, 10.5, 9.5)
    if vue == "tq":
        return t.ellipse(hx + 0.5, hy, RX - 0.5, RY) | t.ellipse(hx - 1.5, hy - 2, 10.5, 9.5)
    if vue == "profil":
        return t.ellipse(hx + 0.5, hy + 0.5, RX - 1, RY - 0.5) | t.ellipse(hx - 2, hy - 1.5, 10, 9.5)
    raise ValueError(vue)


# Pétales : (angle de la racine, longueur, largeur, courbure). Ils rayonnent en
# soleil depuis l'arrière du crâne ; plus nombreux du côté de la nuque.
PETALES = {
    "face": [(-158, 11, 6.5, -0.15), (-120, 10, 6.5, -0.2), (-62, 10, 6.5, 0.2), (-24, 10, 6, 0.2),
             (8, 10, 6, 0.15), (36, 8, 5, 0.15), (178, 12, 6.5, -0.15), (148, 9, 5.5, -0.2)],
    "dos":  [(-22, 11, 6.5, 0.15), (-60, 10, 6.5, 0.2), (-118, 10, 6.5, -0.2), (-156, 10, 6, -0.2),
             (172, 10, 6, -0.15), (144, 8, 5, -0.15), (2, 12, 6.5, 0.15), (32, 9, 5.5, 0.2)],
    "tq":   [(-168, 12, 6.5, -0.2), (-136, 9, 6.5, -0.25), (-102, 7, 6.5, -0.25), (-62, 9, 6, 0.15),
             (172, 12, 6.5, -0.15), (146, 10, 5.5, -0.2), (-25, 7, 5, 0.2)],
    "profil": [(-172, 13, 6.5, -0.2), (-145, 12, 6.5, -0.25), (-115, 9, 6.5, -0.3),
               (174, 13, 6.5, -0.15), (150, 11, 6, -0.2), (128, 8, 5, -0.2), (-80, 6, 5, -0.3)],
}

ROUSSEURS = {
    # (dx, dy) par rapport au centre de la tête : peu nombreuses, à peine plus
    # foncées que l'ombre de la peau (discrètes à la demande de Raph)
    "face": [(-4, -7), (1, -8), (4, -6), (-9, 2), (9, 1), (-1, -5)],
    "tq":   [(-3, -7), (1, -8), (3, -6), (-8, 2), (9, 1)],
    "profil": [(0, -7), (3, -8), (-3, -5), (3, 2)],
    "dos":  [(-3, -7), (2, -8), (5, -5)],
}


def masque_petale(t, bx, by, ang, L, Wd, courbe):
    a = math.radians(ang)
    dx, dy = math.cos(a), math.sin(a)
    px, py = -dy, dx
    gauche, droite = [], []
    for tt, wf in [(0, 0.8), (0.35, 1.0), (0.62, 0.9), (0.84, 0.5), (1.0, 0.0)]:
        off = courbe * L * tt * tt
        ax = bx + dx * L * tt + px * off
        ay = by + dy * L * tt + py * off
        gauche.append((ax + px * Wd / 2 * wf, ay + py * Wd / 2 * wf))
        droite.append((ax - px * Wd / 2 * wf, ay - py * Wd / 2 * wf))
    return t.poly(gauche + droite[::-1]), (bx, by, dx, dy, px, py, L, Wd)


def petales(t, vue, hx, hy, tete_m, vent=0):
    """Pétales décolorés par le soleil : racine dorée, pointe crème."""
    lx, ly = LUMIERE
    for ang, L, Wd, k in PETALES[vue]:
        r = math.radians(ang)
        bx = hx + math.cos(r) * RX * 0.55
        by = hy + math.sin(r) * RY * 0.55
        m, (bx, by, dx, dy, px, py, L, Wd) = masque_petale(t, bx, by, ang + vent, L + 3, Wd, k)
        m &= ~tete_m
        cote_lumiere = 1 if (px * lx + py * ly) > 0 else -1
        for y, x in zip(*np.nonzero(m)):
            rx_, ry_ = x + 0.5 - bx, y + 0.5 - by
            u = (rx_ * dx + ry_ * dy) / L          # 0 racine → 1 pointe
            s = (rx_ * px + ry_ * py) * cote_lumiere  # > 0 côté lumière
            # dorée à la racine, décolorée vers la pointe ; côté ombre plus sombre
            if u < 0.52:
                col = "or" if s < 0.5 else "ivoire_ch_o"
            elif u < 0.74:
                col = "ivoire_ch_o" if s < -0.4 else "ivoire_ch"
            else:
                col = "ivoire_ch" if s < -0.6 else "creme"
            t.c[y, x] = col
        # liseré d'ombre côté opposé à la lumière pour détacher les pétales entre eux
        bord = m & ~np.roll(m, -1, axis=1) | m & ~np.roll(m, -1, axis=0)
        for y, x in zip(*np.nonzero(bord)):
            if t.c[y, x] in ("ivoire_ch", "creme"):
                rx_, ry_ = x + 0.5 - bx, y + 0.5 - by
                if (rx_ * px + ry_ * py) * cote_lumiere < 0:
                    t.c[y, x] = "ivoire_ch_o"


def tete(t, vue, hx, hy, expr="neutre", yeux=True, vent=0, petales_on=True, regard=(0, 0)):
    m = masque_tete(t, vue, hx, hy)
    t.assombrir_sous(m, dy=2)
    if petales_on:
        petales(t, vue, hx, hy, m, vent)
    t.ombrer(m, "peau_heros", lumiere=LUMIERE, haut=0.62, bas=-0.05, spherique=True,
             centre=(hx, hy), rayons=(RX, RY))
    # liseré entre la tête et les pétales qui passent derrière
    voisin = np.zeros_like(m)
    for ddx, ddy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        voisin |= np.roll(np.roll(m, ddx, axis=1), ddy, axis=0)
    for y, x in zip(*np.nonzero(voisin & ~m & t.occ)):
        if t.c[y, x] in ("creme", "ivoire_ch", "ivoire_ch_o", "or") and y < hy:
            t.c[y, x] = "or" if t.c[y, x] != "or" else "rousseur"
    for dx, dy in ROUSSEURS[vue]:
        x, y = round(hx + dx), round(hy + dy)
        if m[y, x]:
            t.c[y, x] = "rousseur"
    if yeux:
        avant = t.c.copy()
        y = round(hy) - 1 + regard[1]
        ex = round(hx) + regard[0]
        if vue == "face":
            poser_yeux(t, ex - 8, ex + 3, y, expr)
        elif vue == "tq":
            poser_yeux(t, ex - 5, ex + 5, y, expr, rogner_d=1)
        elif vue == "profil":
            poser_yeux(t, 0, ex + 5, y, expr, seul="d", rogner_d=1)
        # un œil ne déborde jamais du crâne
        hors = (t.c == "noir") & ~m
        t.c[hors] = avant[hors]
    return m


# --- Corps ------------------------------------------------------------------------------
def jambe(t, hanche, genou, pied, sens=1):
    """Cuisse de 3 px, tibia de 2 px, petit pied pointu dans le sens `sens`."""
    m = t.trait([hanche, genou], 3) | t.trait([genou, pied], 2)
    px, py = pied
    if sens > 0:
        m |= t.points([(px + 2, py), (px + 3, py), (px + 2, py - 1)])
    else:
        m |= t.points([(px - 1, py), (px - 2, py), (px - 1, py - 1)])
    t.tissu(m, "jambe", part_ombre=0.45, lisiere=False)
    return m


def bras(t, epaule, coude, main):
    m = t.trait([epaule, coude, main], 2)
    t.tissu(m, "jambe", part_ombre=0.5, lisiere=False)
    mm = t.points([main, (main[0] + 1, main[1]), (main[0], main[1] + 1), (main[0] + 1, main[1] + 1)])
    t.remplir(mm, "ivoire_ch")
    t.c[main[1] + 1, main[0] + 1] = "ivoire_ch_o"
    return m | mm


def pan(t, pts, rampe="cape_heros", ombre=0.35, plis=(), lisiere=True, liseres=()):
    m = t.poly(pts)
    t.tissu(m, rampe, part_ombre=ombre, lisiere=lisiere, plis=plis)
    for l in liseres:
        lm = t.trait(l) & m
        t.c[lm] = RAMPES[rampe][0]
    return m


def medaillon(t, x, y):
    """Médaillon rond pendu au col par un cordon."""
    t.grille([".b..", ".b..", ".oo.", "ocoo", "oooo", ".oo."], x - 1, y - 3,
             {"b": "brun_f", "o": "or", "c": "creme"})


def col_roule(t, vue, cx, y):
    """Le col épais : la capuche traditionnelle, rabattue sur les épaules, jamais portée."""
    if vue == "dos":
        m = t.ellipse(cx, y + 2, 9, 4) | t.poly([(cx - 7, y + 3), (cx + 7, y + 3), (cx + 5, y + 10),
                                                   (cx, y + 12), (cx - 5, y + 10)])
        t.assombrir_sous(m, dy=1)
        t.ombrer(m, "col", lumiere=LUMIERE, haut=0.75, bas=-0.1)
        t.c[t.trait([(cx - 5, y + 6), (cx, y + 9), (cx + 5, y + 6)]) & m] = "brun"
        return m
    larg = {"face": 10, "tq": 10, "profil": 7.5}[vue]
    dx = {"face": 0, "tq": 1, "profil": 0}[vue]
    m = t.ellipse(cx + dx, y + 2, larg, 4.5)
    t.assombrir_sous(m, dy=1)
    t.ombrer(m, "col", lumiere=LUMIERE, haut=0.75, bas=-0.1)
    # le rabat : un V au milieu, comme sur la référence
    if vue != "profil":
        t.c[t.trait([(cx + dx - larg + 2, y + 2), (cx + dx - 1, y + 5), (cx + dx + larg - 2, y + 2)]) & m] = "brun"
    else:
        t.c[t.trait([(cx - larg + 2, y + 3), (cx + larg - 2, y + 3)]) & m] = "brun"
    return m


def cou(t, cx, y):
    t.remplir(t.trait([(cx - 2, y), (cx + 2, y)]) | t.trait([(cx - 1, y + 1), (cx + 1, y + 1)]), "brun_f")


# --- Vues debout ------------------------------------------------------------------------
Y0, Y1 = 60, 83   # haut de la cape (épaules), bas de la cape (milieu de l'ourlet)


def corps_face(t, expr, vent=0, dos=False):
    cx, y0, y1 = CX, Y0, Y1
    jambe(t, (cx - 4, 82), (cx - 4, 87), (cx - 4, SOL), -1)
    jambe(t, (cx + 3, 82), (cx + 3, 87), (cx + 3, SOL), 1)
    if not dos:
        # tunique claire, visible dans l'ouverture et sous l'ourlet
        pan(t, [(cx - 8, y0 + 6), (cx + 6, y0 + 6), (cx + 8, y1 + 2), (cx + 2, y1 + 3),
                (cx - 3, y1 + 2), (cx - 9, y1 + 3)], "tunique", ombre=0.3, lisiere=False,
            plis=[[(cx - 3, y1 - 3), (cx - 4, y1 + 2)]])
        # pan gauche (dessous)
        pan(t, [(cx - 3, y0), (cx - 9, y0 + 1), (cx - 11, y0 + 8), (cx - 14 - vent, y1 + 3),
                (cx - 11, y1 + 1), (cx - 9, y1 + 2), (cx - 8, y0 + 14), (cx - 5, y0 + 9)],
            ombre=0.3, plis=[[(cx - 9, y0 + 7), (cx - 11, y1)]])
        # pan droit, croisé par-dessus vers la gauche
        pan(t, [(cx - 5, y0 + 1), (cx + 8, y0), (cx + 11, y0 + 9), (cx + 14 - vent, y1 + 3),
                (cx + 10, y1 + 1), (cx + 5, y1 + 2), (cx + 1, y1 + 1), (cx - 2, y0 + 14), (cx - 5, y0 + 7)],
            ombre=0.42, liseres=[[(cx - 5, y0 + 7), (cx - 2, y0 + 14), (cx + 1, y1 + 1)]],
            plis=[[(cx + 4, y0 + 8), (cx + 6, y1)]])
        medaillon(t, cx - 3, y0 + 7)
    else:
        pan(t, [(cx - 8, y0), (cx + 9, y0), (cx + 11, y0 + 9), (cx + 15, y1 + 3),
                (cx + 10, y1 + 1), (cx + 5, y1 + 2), (cx, y1 + 1), (cx - 5, y1 + 2),
                (cx - 10, y1 + 1), (cx - 14, y1 + 3), (cx - 11, y0 + 9)],
            ombre=0.3, plis=[[(cx - 5, y0 + 9), (cx - 7, y1)], [(cx + 1, y0 + 11), (cx + 1, y1)],
                             [(cx + 6, y0 + 9), (cx + 8, y1)]])
    col_roule(t, "dos" if dos else "face", cx, y0 - 2)
    cou(t, cx, y0 - 2)
    tete(t, "dos" if dos else "face", cx, HY, expr, yeux=not dos)


def corps_tq(t, expr, vent=0):
    cx, y0, y1 = CX, Y0, Y1
    jambe(t, (cx - 4, 82), (cx - 5, 87), (cx - 5, SOL), -1)
    jambe(t, (cx + 3, 82), (cx + 4, 87), (cx + 4, SOL), 1)
    pan(t, [(cx - 4, y0 + 6), (cx + 7, y0 + 6), (cx + 9, y1 + 2), (cx + 3, y1 + 3),
            (cx - 3, y1 + 2)], "tunique", ombre=0.35, lisiere=False)
    pan(t, [(cx + 3, y0), (cx - 8, y0 + 1), (cx - 11, y0 + 9), (cx - 16 - vent, y1 + 3),
            (cx - 11, y1 + 1), (cx - 6, y1 + 2), (cx - 1, y1 + 1), (cx + 1, y0 + 14), (cx + 1, y0 + 7)],
        ombre=0.2, liseres=[[(cx + 1, y0 + 7), (cx + 1, y0 + 14), (cx - 1, y1 + 1)]],
        plis=[[(cx - 6, y0 + 7), (cx - 9, y1)], [(cx - 2, y0 + 9), (cx - 3, y1)]])
    pan(t, [(cx + 4, y0), (cx + 9, y0 + 1), (cx + 11, y0 + 10), (cx + 12 - vent, y1 + 2),
            (cx + 9, y1), (cx + 6, y1 + 1), (cx + 5, y0 + 9)], ombre=0.5)
    medaillon(t, cx + 2, y0 + 7)
    col_roule(t, "tq", cx, y0 - 2)
    cou(t, cx + 1, y0 - 2)
    tete(t, "tq", cx, HY, expr)


def corps_profil(t, expr, vent=0):
    cx, y0, y1 = CX, Y0, Y1
    jambe(t, (cx - 2, 82), (cx - 3, 87), (cx - 4, SOL), 1)
    jambe(t, (cx + 1, 82), (cx + 2, 87), (cx + 2, SOL), 1)
    pan(t, [(cx + 1, y0 + 6), (cx + 7, y0 + 6), (cx + 8, y1 + 2), (cx + 3, y1 + 3),
            (cx, y1 + 2)], "tunique", ombre=0.35, lisiere=False)
    pan(t, [(cx + 6, y0), (cx - 5, y0 + 1), (cx - 9, y0 + 9), (cx - 15 - vent, y1 + 3),
            (cx - 10, y1 + 1), (cx - 5, y1 + 2), (cx, y1 + 1), (cx + 3, y1 + 1), (cx + 5, y0 + 8)],
        ombre=0.2, liseres=[[(cx + 5, y0 + 8), (cx + 3, y1)]],
        plis=[[(cx - 4, y0 + 7), (cx - 8, y1)], [(cx, y0 + 9), (cx - 1, y1)]])
    medaillon(t, cx + 5, y0 + 7)
    col_roule(t, "profil", cx, y0 - 2)
    cou(t, cx + 1, y0 - 2)
    tete(t, "profil", cx, HY, expr)


def incliner(t, penche, y_cou=HY + 11, haut=HY - 13):
    """Penche la tête : décale les lignes au-dessus du cou, d'autant plus qu'elles sont hautes."""
    if not penche:
        return t
    c = t.c.copy()
    for y in range(0, y_cou):
        d = round(penche * (y_cou - y) / (y_cou - haut))
        if d:
            ligne = c[y].copy()
            c[y] = None
            if d > 0:
                c[y, d:] = ligne[:-d]
            else:
                c[y, :d] = ligne[-d:]
    t.c = c
    return t


def vue(nom, expr="neutre", penche=0):
    t = Toile(W, H)
    {"face": lambda: corps_face(t, expr),
     "dos": lambda: corps_face(t, expr, dos=True),
     "tq": lambda: corps_tq(t, expr),
     "profil": lambda: corps_profil(t, expr)}[nom]()
    t.contour()
    return incliner(t, penche)
