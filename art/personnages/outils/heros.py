"""Le héros : enfant du peuple souterrain, élevé à la surface.

Construction (vue debout, de face, 45 px contour compris) :
  - mèches décolorées : 3 à 4 px au-dessus du crâne ;
  - tête-bulbe : 22 × 18 px, penchée en arrière vers le haut, ~43 % de la hauteur ;
  - cape courte brune : 14 px, s'arrête au-dessus du genou ;
  - jambes : 7 px, 2 px de large, petit pied pointu.
Origine des cellules : 64 × 64, pieds posés sur la ligne y = 61 (contour en 62),
axe du corps en x = 32.
"""
import math
from moteur import Toile
from yeux import poser_yeux
import ombrelle as omb

SOL = 61
CX = 32


# --- Tête -----------------------------------------------------------------------
def masque_tete(t, vue, cx, cy):
    if vue == "face":
        return t.ellipse(cx, cy, 11, 9) | t.ellipse(cx - 2, cy - 3.5, 8.5, 6.5)
    if vue == "dos":
        return t.ellipse(cx, cy, 11, 9) | t.ellipse(cx + 2, cy - 3.5, 8.5, 6.5)
    if vue == "tq":  # trois-quarts, tourné vers la droite
        return t.ellipse(cx, cy, 11, 9) | t.ellipse(cx - 3, cy - 3, 9, 6.5)
    if vue == "profil":
        return t.ellipse(cx + 0.5, cy + 0.5, 10, 8.5) | t.ellipse(cx - 3.5, cy - 2.5, 8.5, 7)
    raise ValueError(vue)


# mèches : (dx, dy depuis le centre de la tête, angle, longueur, largeur, courbure)
MECHES = {
    "face": [(-3, -9, 255, 6, 5, -0.55), (1, -9, 292, 3.5, 3.5, 0.5),
             (-9.5, -4.5, 205, 4, 4, -0.45), (7, -6.5, 325, 3, 3.5, 0.4)],
    "dos":  [(3, -9, 285, 6, 5, 0.55), (-1, -9, 248, 3.5, 3.5, -0.5),
             (9.5, -4.5, 335, 4, 4, 0.45), (-7, -6.5, 215, 3, 3.5, -0.4),
             (1, -4, 270, 3, 4, 0.3)],
    "tq":   [(-5, -8.5, 240, 5, 5, -0.5), (0, -9.5, 268, 4.5, 4.5, -0.4),
             (-10, -4, 205, 4.5, 4.5, -0.45), (5, -8, 298, 3.5, 4, 0.35)],
    "profil": [(-5, -8.5, 235, 5, 5, -0.5), (-1, -9.5, 262, 4.5, 4.5, -0.45),
               (-11, -4, 200, 5, 4.5, -0.45), (-12, 1.5, 180, 3.5, 4, -0.4)],
}

ROUSSEURS = {
    "face": [(-9, 1), (-8, 3), (-10, 4), (-6, 4), (7, 2), (9, 1), (8, 4), (5, 4), (-2, -5), (2, -6), (-4, -6)],
    "tq":   [(-8, 2), (-7, 4), (-9, 5), (-4, 5), (8, 3), (6, 5), (0, -6), (3, -5), (-3, -6)],
    "profil": [(0, 3), (2, 5), (-1, 6), (3, 1), (1, -6), (-3, -5), (5, 4)],
    "dos":  [(-3, -5), (2, -6), (-6, -2), (5, -1)],
}


def masque_meche(t, bx, by, ang, L, W, courbe):
    a = math.radians(ang)
    dx, dy = math.cos(a), math.sin(a)
    px, py = -dy, dx
    tip = (bx + dx * L + px * L * courbe, by + dy * L + py * L * courbe)
    mid = (bx + dx * L * 0.55 + px * L * courbe * 0.45, by + dy * L * 0.55 + py * L * courbe * 0.45)
    pts = [(bx + px * W / 2, by + py * W / 2),
           (mid[0] + px * W * 0.28, mid[1] + py * W * 0.28), tip,
           (mid[0] - px * W * 0.22, mid[1] - py * W * 0.22),
           (bx - px * W / 2, by - py * W / 2)]
    return t.poly(pts)


def tete(t, vue, cx, cy, expr="neutre", yeux=True):
    """Dessine la tête complète (peau, rousseurs, mèches, yeux). Renvoie le masque."""
    m = masque_tete(t, vue, cx, cy)
    t.assombrir_sous(m, dy=2)
    t.ombrer(m, "peau_heros", haut=0.72, bas=-0.42)
    for dx, dy in ROUSSEURS[vue]:
        x, y = round(cx + dx), round(cy + dy)
        if m[y, x]:
            t.c[y, x] = "rousseur"
    meches = t.vide()
    for dx, dy, ang, L, W, k in MECHES[vue]:
        mm = masque_meche(t, cx + dx, cy + dy, ang, L, W, k)
        meches |= mm
    dehors = meches & ~m
    t.ombrer(dehors, "meche", haut=2, bas=-0.25, bord=True)
    # racines : la mèche plonge dans le crâne, plus dorée, puis décolorée vers la pointe
    racine = meches & m
    t.remplir(racine, "ivoire_ch_o")
    for y, x in zip(*racine.nonzero()):
        if y + 1 < t.h and not m[y + 1, x]:
            continue
    if yeux:
        y_yeux = round(cy)
        if vue == "face":
            poser_yeux(t, round(cx) - 7, round(cx) + 3, y_yeux, expr)
        elif vue == "tq":
            poser_yeux(t, round(cx) - 4, round(cx) + 4, y_yeux, expr)
            # l'œil lointain, plus étroit : on rogne la colonne extérieure
            for y in range(t.h):
                x = round(cx) + 8
                if t.c[y, x] == "noir":
                    t.c[y, x] = "ivoire_ch_o"
        elif vue == "profil":
            poser_yeux(t, 0, round(cx) + 3, y_yeux, expr, seul="d")
            for y in range(t.h):
                x = round(cx) + 7
                if t.c[y, x] == "noir":
                    t.c[y, x] = "ivoire_ch_o"
    return m | meches


# --- Corps --------------------------------------------------------------------------
def jambe(t, hanche, pied, sens=1):
    """Jambe fine de 2 px terminée par un petit pied pointu (sens = côté de la pointe)."""
    m = t.trait([hanche, pied], 2)
    px, py = pied
    m |= t.points([(px + (2 if sens > 0 else -1), py)])
    t.ombrer(m, "peau_heros", haut=2, bas=0.0, lumiere=(-1, 0))
    return m


def bras(t, epaule, main, couleur="cape_heros"):
    m = t.trait([epaule, main], 2)
    t.tissu(m, couleur, part_ombre=0.5, lisiere=False)
    mm = t.points([main, (main[0] + 1, main[1])])
    t.remplir(mm, "ivoire_ch")
    return m


def cape(t, pts, tunique=None, fermoir=None, plis=()):
    m = t.poly(pts)
    t.tissu(m, "cape_heros", part_ombre=0.32, plis=plis)
    if tunique:
        tm = t.poly(tunique) & m
        t.tissu(tm, "echarpe", part_ombre=0.5, lisiere=False)
    if fermoir:
        x, y = fermoir
        t.c[y, x] = "or"
        t.c[y, x + 1] = "or"
        t.c[y + 1, x] = "brun_f"
    return m


def echarpe(t, pts, pan=None):
    """Écharpe : seul le pan qui dépasse sous la tête se voit vraiment."""
    m = t.poly(pan) if pan else t.vide()
    m |= t.poly(pts) & ~t.vide()
    t.tissu(m, "echarpe", part_ombre=0.35, lisiere=False)
    return m


# --- Poses -----------------------------------------------------------------------
def pose(nom, expr="neutre", silhouette=False):
    t = Toile()
    P = POSES[nom]
    P(t, expr)
    t.contour()
    return t.silhouette("noir") if silhouette else t


def cape_face(t, cx, ouverte=False):
    """Cape courte vue de face : deux pointes d'ourlet, fermoir doré."""
    cape(t, [(cx - 8, 40), (cx + 7, 40), (cx + 9, 47), (cx + 11, 54), (cx + 8, 53),
             (cx + 5, 54), (cx + 1, 53), (cx - 3, 54), (cx - 7, 53), (cx - 10, 55), (cx - 9, 48)],
         fermoir=(cx - 1, 42), plis=[[(cx - 4, 46), (cx - 5, 53)], [(cx + 4, 47), (cx + 5, 52)]])
    echarpe(t, [(cx - 7, 39), (cx + 7, 39), (cx + 6, 41), (cx - 6, 41)],
            pan=[(cx - 7, 40), (cx - 5, 40), (cx - 6, 45), (cx - 7, 44)])


def _debout_face(t, expr, ombrelle=None):
    cx, cy = CX, 32
    jambe(t, (cx - 4, 52), (cx - 4, SOL), -1)
    jambe(t, (cx + 2, 52), (cx + 2, SOL), 1)
    cape_face(t, cx)
    tete(t, "face", cx, cy, expr)


def _debout_tq(t, expr):
    cx, cy = CX, 32
    jambe(t, (cx - 4, 52), (cx - 4, SOL), -1)
    jambe(t, (cx + 2, 52), (cx + 3, SOL), 1)
    cape(t, [(cx - 7, 40), (cx + 7, 40), (cx + 9, 48), (cx + 10, 54), (cx + 6, 53),
             (cx + 2, 54), (cx - 2, 53), (cx - 6, 54), (cx - 11, 55), (cx - 10, 48)],
         fermoir=(cx + 2, 42), plis=[[(cx - 5, 46), (cx - 6, 53)], [(cx + 5, 47), (cx + 6, 52)]])
    echarpe(t, [(cx - 6, 39), (cx + 8, 39), (cx + 7, 41), (cx - 5, 41)],
            pan=[(cx - 7, 40), (cx - 4, 40), (cx - 6, 45), (cx - 8, 44)])
    tete(t, "tq", cx, cy, expr)


def _debout_profil(t, expr):
    cx, cy = CX, 32
    jambe(t, (cx - 2, 52), (cx - 3, SOL), 1)
    jambe(t, (cx + 1, 52), (cx + 2, SOL), 1)
    cape(t, [(cx - 5, 40), (cx + 5, 40), (cx + 6, 48), (cx + 6, 53), (cx + 2, 54),
             (cx - 3, 53), (cx - 7, 54), (cx - 10, 55), (cx - 8, 48)],
         fermoir=(cx + 4, 43), plis=[[(cx - 3, 45), (cx - 5, 53)]])
    echarpe(t, [(cx - 5, 39), (cx + 6, 39), (cx + 5, 41), (cx - 5, 41)],
            pan=[(cx - 8, 40), (cx - 5, 40), (cx - 8, 45), (cx - 10, 44)])
    tete(t, "profil", cx, cy, expr)


def _debout_dos(t, expr):
    cx, cy = CX, 32
    jambe(t, (cx - 4, 52), (cx - 4, SOL), -1)
    jambe(t, (cx + 2, 52), (cx + 2, SOL), 1)
    cape(t, [(cx - 8, 40), (cx + 7, 40), (cx + 9, 48), (cx + 11, 55), (cx + 6, 54),
             (cx + 3, 55), (cx - 1, 54), (cx - 5, 55), (cx - 8, 54), (cx - 10, 54), (cx - 9, 48)],
         plis=[[(cx - 3, 44), (cx - 4, 54)], [(cx + 3, 45), (cx + 4, 54)]])
    echarpe(t, [(cx - 7, 39), (cx + 7, 39), (cx + 6, 41), (cx - 6, 41)],
            pan=[(cx + 5, 40), (cx + 7, 40), (cx + 7, 46), (cx + 5, 45)])
    tete(t, "dos", cx, cy, expr, yeux=False)


POSES = {
    "face": _debout_face,
    "tq": _debout_tq,
    "profil": _debout_profil,
    "dos": _debout_dos,
}
