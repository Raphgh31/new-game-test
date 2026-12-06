"""Le peuple souterrain : même espèce que le héros, trois siècles sous terre.

D'après les « Silencieux » et les « Variations d'âge et de silhouette » de la
référence : tête nue et pâle, deux yeux noirs, et un simple manteau à col roulé,
ouvert devant. Ce qui distingue les individus, c'est d'abord la SILHOUETTE DE LA
TÊTE (goutte, flamme, pousses, frange, éclats, oignon, pointe tombante, rond),
puis la longueur du manteau et la posture.
Cellule 96 × 96 ; pieds sur y = 93 ; axe x = 48.
"""
import numpy as np
from moteur import Toile, RAMPES
from yeux import poser_yeux

W = H = 96
SOL = 93
CX = 48
LUMIERE = (-0.55, -0.85)

RAMPES["jambe_peuple"] = ("pierre_cl", "ivoire_fr_o", "ivoire_fr")
RAMPES["manteau_taupe"] = ("brun_f", "brun_cl", "taupe")
RAMPES["manteau_beige"] = ("taupe", "beige", "ivoire_fr")
RAMPES["manteau_pierre"] = ("ardoise", "pierre", "pierre_cl")
RAMPES["manteau_gris"] = ("pierre", "pierre_cl", "ivoire_fr_o")
RAMPES["dessous"] = ("contour", "anthracite", "ardoise")


# --- Silhouettes de tête ---------------------------------------------------------------
def masque_tete(t, forme, hx, hy, rx, ry, sens=1):
    """sens = 1 : la pointe part vers la droite ; -1 : vers la gauche."""
    E = t.ellipse
    s = sens
    if forme == "rond":
        return E(hx, hy, rx, ry)
    if forme == "goutte":       # goutte d'eau : pointe droite vers le haut
        return E(hx, hy, rx, ry) | t.poly([(hx - rx * 0.78, hy - ry * 0.45), (hx - rx * 0.2, hy - ry * 1.4),
                                           (hx + rx * 0.05, hy - ry * 1.95), (hx + rx * 0.35, hy - ry * 1.35),
                                           (hx + rx * 0.78, hy - ry * 0.45)])
    if forme == "flamme":       # grosse tête ronde, pointe qui file sur le côté
        return E(hx, hy, rx, ry) | t.poly([(hx - s * rx * 0.5, hy - ry * 0.85), (hx + s * rx * 0.3, hy - ry * 1.02),
                                           (hx + s * rx * 0.95, hy - ry * 1.15), (hx + s * rx * 1.55, hy - ry * 1.3),
                                           (hx + s * rx * 1.05, hy - ry * 0.55), (hx + s * rx * 0.6, hy - ry * 0.4)])
    if forme == "tombante":     # pointe molle qui retombe
        return E(hx, hy, rx, ry) | t.poly([(hx - s * rx * 0.7, hy - ry * 0.6), (hx - s * rx * 0.1, hy - ry * 1.25),
                                           (hx + s * rx * 0.6, hy - ry * 1.35), (hx + s * rx * 1.25, hy - ry * 0.95),
                                           (hx + s * rx * 1.4, hy - ry * 0.4), (hx + s * rx * 0.9, hy - ry * 0.5)])
    if forme == "pousses":      # tête ronde et trois petites pousses
        m = E(hx, hy, rx, ry)
        for bx, tx, ty in [(-0.45, -0.75, -1.45), (0.05, 0.1, -1.4), (0.55, 0.95, -1.25)]:
            m |= t.poly([(hx + rx * bx - 1.5, hy - ry * 0.85), (hx + rx * tx, hy + ry * ty),
                         (hx + rx * bx + 1.5, hy - ry * 0.85)])
        return m
    if forme == "frange":       # coupe au carré : une mèche qui balaie le côté
        return (E(hx, hy, rx, ry) | E(hx - s * 1, hy - ry * 0.25, rx * 1.05, ry * 0.85)
                | t.poly([(hx - s * rx * 0.2, hy - ry * 1.0), (hx - s * rx * 1.15, hy - ry * 0.35),
                          (hx - s * rx * 1.6, hy + ry * 0.35), (hx - s * rx * 0.95, hy + ry * 0.05)]))
    if forme == "eclats":       # éclats : pointes cassées, asymétriques
        m = E(hx, hy, rx, ry)
        for ang, L, lg in [(-150, 1.6, 3), (-112, 1.55, 3.5), (-70, 1.45, 3), (-30, 1.5, 3), (190, 1.45, 3)]:
            a = np.radians(ang)
            bx, by = hx + np.cos(a) * rx * 0.75, hy + np.sin(a) * ry * 0.75
            px, py = -np.sin(a), np.cos(a)
            m |= t.poly([(bx + px * lg, by + py * lg), (hx + np.cos(a) * rx * L, hy + np.sin(a) * ry * L),
                         (bx - px * lg, by - py * lg)])
        return m
    if forme == "oignon":       # évasé à la base (pas des oreilles : des pointes basses), pointe au sommet
        return (E(hx, hy + 1, rx, ry * 0.9) | E(hx, hy - ry * 0.3, rx * 0.8, ry * 0.8)
                | t.poly([(hx - rx * 0.85, hy + ry * 0.55), (hx - rx * 1.3, hy + ry * 1.0), (hx - rx * 0.6, hy + ry * 0.95)])
                | t.poly([(hx + rx * 0.85, hy + ry * 0.55), (hx + rx * 1.3, hy + ry * 1.0), (hx + rx * 0.6, hy + ry * 0.95)])
                | t.poly([(hx - 2, hy - ry * 0.95), (hx + 0.5, hy - ry * 1.5), (hx + 2.5, hy - ry * 0.95)]))
    raise ValueError(forme)


def tete(t, P):
    hx, hy, rx, ry = P["hx"], P["hy"], P["rx"], P["ry"]
    m = masque_tete(t, P["forme"], hx, hy, rx, ry, P.get("sens", 1))
    t.assombrir_sous(m, dy=2)
    t.ombrer(m, "peau_peuple", lumiere=LUMIERE, haut=0.86, bas=-0.02, spherique=True,
             centre=(hx, hy), rayons=(rx, ry))
    w = P.get("yeux", "P")
    ex, ey = P.get("pos_yeux", (0, 0))
    ecart = P.get("ecart", 4)
    lw = 6 if w == "G" else 5
    xg = round(hx) + ex - lw - ecart // 2 - (ecart % 2)
    xd = round(hx) + ex + ecart // 2 + 1
    avant = t.c.copy()
    poser_yeux(t, xg, xd, round(hy) - 2 + ey, P.get("expr", "neutre"), jeu=w)
    hors = (t.c == "noir") & ~m
    t.c[hors] = avant[hors]
    return m


# --- Le manteau, toujours le même patron -------------------------------------------------
def pan(t, pts, rampe, ombre, liseres=(), plis=()):
    m = t.poly(pts)
    t.tissu(m, rampe, part_ombre=ombre, plis=plis)
    for l in liseres:
        t.c[t.trait(l) & m] = RAMPES[rampe][0]
    return m


def manteau(t, P):
    """Col roulé + deux pans ouverts devant sur un dessous sombre, pointes à l'ourlet."""
    cx = P["hx"] + P.get("dx_corps", 0)
    y0, y1 = P["epaules"]
    wh, wb = P["larg_epaules"] / 2, P["larg_bas"] / 2
    o = P.get("ouverture", 3)          # demi-largeur de l'ouverture en bas
    p = P.get("pointe", 2)             # les pointes de l'ourlet descendent plus bas
    v = P.get("voute", 0)              # dos voûté : le haut part vers l'avant
    r = P["manteau"]
    mi = y0 + (y1 - y0) * 0.35
    d = t.poly([(cx - 2 + v, y0 + 3), (cx + 2 + v, y0 + 3), (cx + o + 1, y1 + 1), (cx - o - 1, y1 + 1)])
    t.tissu(d, P.get("dessous", "dessous"), part_ombre=0.4, lisiere=False)
    g = [(cx + v, y0), (cx - wh + v, y0 + 1), (cx - wh - 1 + v * 0.5, mi), (cx - wb - p * 0.5, y1 + p),
         (cx - wb + 2, y1), (cx - o - 1, y1 + 1), (cx - 1 + v * 0.6, y0 + 7)]
    dr = [(cx + v, y0), (cx + wh + v, y0 + 1), (cx + wh + 1 + v * 0.5, mi), (cx + wb + p * 0.5, y1 + p),
          (cx + wb - 2, y1), (cx + o + 1, y1 + 1), (cx + 1 + v * 0.6, y0 + 7)]
    pan(t, g, r, 0.25, plis=[[(round(cx - wh * 0.6 + v), y0 + 5), (round(cx - wb * 0.6), y1 - 1)]])
    pan(t, dr, r, 0.5, liseres=[[(round(cx + 1 + v * 0.6), y0 + 7), (cx + o + 1, y1 + 1)]])
    col = t.ellipse(cx + v, y0, wh + 1.5, 3.2)
    t.assombrir_sous(col, dy=1)
    t.ombrer(col, r, lumiere=LUMIERE, haut=0.7, bas=-0.1)
    t.c[t.trait([(round(cx + v - wh + 1), y0 + 1), (round(cx + v), y0 + 2),
                 (round(cx + v + wh - 1), y0 + 1)]) & col] = RAMPES[r][0]


def jambes(t, P):
    cx = P["hx"] + P.get("dx_corps", 0)
    y0, y1 = P["epaules"]
    rampe = P.get("jambes", "jambe_peuple")
    import orientation as ori       # même jambe que partout : variante C
    st = ori.STYLES_JAMBES[ori.STYLE_JAMBES]
    for dx in P.get("pieds", (-4, 3)):
        haut = min(y1 - 2, SOL - 1)
        ori.une_jambe(t, cx + dx + 0.5 * (1 if dx > 0 else -1), haut, rampe, st, 1 if dx > 0 else -1,
                      haut_visible=y1 + 2)


def baton(t, x, y_haut, pique=False):
    """Bâton de marche (ou longue hampe à pointe, comme sur la référence)."""
    m = t.trait([(x, y_haut), (x, SOL)], 1)
    t.remplir(m, "brun_cl")
    if pique:
        t.remplir(t.points([(x, y_haut - 1), (x, y_haut - 2), (x, y_haut - 3), (x - 1, y_haut - 1),
                            (x + 1, y_haut - 1)]), "ardoise")
        t.remplir(t.points([(x - 1, y_haut + 24), (x + 1, y_haut + 24), (x, y_haut + 24)]), "brun")


def main(t, x, y):
    t.remplir(t.points([(x, y), (x + 1, y), (x, y + 1), (x + 1, y + 1)]), "ivoire_fr")
    t.c[y + 1, x + 1] = "ivoire_fr_o"


def personne(P):
    t = Toile(W, H)
    if P.get("baton"):
        x, y, pique = P["baton"]
        baton(t, x, y, pique)
    jambes(t, P)
    manteau(t, P)
    cx = P["hx"] + P.get("dx_corps", 0)
    y0 = P["epaules"][0]
    t.remplir(t.trait([(round(cx - 1), y0 - 2), (round(cx + 1), y0 - 2)]), "anthracite")
    tete(t, P)
    for x, y in P.get("mains", []):
        main(t, x, y)
    if P.get("baton"):
        main(t, P["baton"][0] - 1, y0 + 10)
    t.contour()
    return t


# --- Les individus ---------------------------------------------------------------------
INDIVIDUS = {
    # Enfants : tête énorme, corps minuscule, manteau court comme une pèlerine.
    "enfant_pousses": dict(
        titre="Enfant", sous_titre="tête ronde à pousses", forme="pousses", hx=CX, hy=60, rx=11, ry=10,
        yeux="G", ecart=5, pos_yeux=(0, -1), epaules=(71, 85), larg_epaules=11, larg_bas=20,
        manteau="manteau_taupe", pieds=(-4, 3)),
    "enfant_goutte": dict(
        titre="Enfant", sous_titre="tête en goutte", forme="goutte", hx=CX, hy=63, rx=10, ry=9,
        yeux="G", ecart=4, pos_yeux=(0, -1), epaules=(73, 86), larg_epaules=10, larg_bas=18,
        manteau="manteau_beige", expr="curieux", pieds=(-3, 3)),
    # Adolescents : corps plus long, manteau aux genoux.
    "ado_frange": dict(
        titre="Adolescente", sous_titre="mèche balayée", forme="frange", hx=CX + 1, hy=46, rx=10, ry=9.5,
        sens=-1, yeux="G", ecart=4, pos_yeux=(1, 0), epaules=(57, 82), larg_epaules=11, larg_bas=19,
        manteau="manteau_gris", jambes="dessous", pieds=(-4, 2), expr="triste"),
    "ado_eclats": dict(
        titre="Adolescent", sous_titre="tête en éclats", forme="eclats", hx=CX, hy=49, rx=9.5, ry=9.5,
        yeux="G", ecart=4, epaules=(59, 83), larg_epaules=11, larg_bas=18,
        manteau="manteau_pierre", pieds=(-4, 3), expr="determine"),
    # Adultes : silhouette verticale, manteau long.
    "adulte_flamme": dict(
        titre="Adulte", sous_titre="tête en flamme", forme="flamme", hx=CX - 1, hy=41, rx=11, ry=10,
        yeux="G", ecart=5, pos_yeux=(0, 0), epaules=(52, 88), larg_epaules=13, larg_bas=26, pointe=4,
        manteau="manteau_beige", jambes="dessous", pieds=(-4, 3)),
    "adulte_oignon": dict(
        titre="Adulte", sous_titre="tête en oignon", forme="oignon", hx=CX, hy=40, rx=10, ry=10,
        yeux="G", ecart=5, pos_yeux=(0, 0), epaules=(52, 89), larg_epaules=13, larg_bas=24,
        manteau="manteau_pierre", jambes="dessous", pieds=(-4, 3), expr="concentre"),
    # Anciens : voûtés, tête étirée, manteau long qui traîne.
    "ancien_goutte": dict(
        titre="Ancien", sous_titre="goutte étirée, voûté", forme="goutte", hx=CX + 3, hy=46, rx=9, ry=8.5,
        yeux="P", ecart=3, pos_yeux=(1, 0), epaules=(56, 92), larg_epaules=12, larg_bas=26, pointe=3,
        voute=3, dx_corps=-3, manteau="manteau_taupe", pieds=(-3, 4), expr="fatigue",
        baton=(CX + 15, 30, True)),
    "ancienne_tombante": dict(
        titre="Ancienne", sous_titre="pointe tombante", forme="tombante", hx=CX, hy=45, rx=10, ry=9.5,
        sens=-1, yeux="P", ecart=4, pos_yeux=(0, 1), epaules=(56, 92), larg_epaules=13, larg_bas=24,
        manteau="manteau_gris", pieds=(-4, 3), expr="content", mains=[(CX - 2, 72)]),
}

ORDRE = list(INDIVIDUS)


def individu(nom, **modifs):
    P = dict(INDIVIDUS[nom])
    P.update(modifs)
    return personne(P)
