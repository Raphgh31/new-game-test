"""Le peuple souterrain : même espèce que le héros, trois siècles sous terre.

Gabarit commun (la « grammaire » de l'espèce) :
  - tête-bulbe volumineuse, deux yeux noirs posés bas, ni bouche ni nez ;
  - peau ivoire froid, mate ; corps compact ; membres fins ;
  - capuche qui épouse la tête (sa silhouette dit la forme du crâne), visage
    dans l'ombre du rebord, yeux visibles au fond ;
  - vêtements enveloppants, plus sombres que la peau, gris pierre, anthracite,
    taupe, beige désaturé ; usés, sans décor.
Ce qui varie : la taille et la place des yeux, la forme de la tête, la coupe de
la capuche, la longueur des vêtements, la posture.
Cellule 96 × 96 ; pieds sur y = 93 ; axe x = 48.
"""
import math
import numpy as np
from moteur import Toile, RAMPES
from yeux import poser_yeux

W = H = 96
SOL = 93
CX = 48
LUMIERE = (-0.55, -0.85)

RAMPES["capuche_pierre"] = ("ardoise", "pierre", "pierre_cl")
RAMPES["capuche_anthracite"] = ("contour", "anthracite", "ardoise")
RAMPES["capuche_taupe"] = ("brun_f", "brun_cl", "taupe")
RAMPES["capuche_beige"] = ("taupe", "beige", "ivoire_fr")
RAMPES["jambe_peuple"] = ("pierre_cl", "ivoire_fr_o", "ivoire_fr")


# --- Tête et capuche -------------------------------------------------------------------
def masque_tete(t, forme, hx, hy, rx, ry, penche=0):
    """Formes de crâne de l'espèce. `penche` décale le haut du crâne (inclinaison)."""
    if forme == "rond":
        m = t.ellipse(hx, hy, rx, ry)
    elif forme == "bulbe":      # comme le héros : plein en haut, vers l'arrière
        m = t.ellipse(hx, hy, rx, ry) | t.ellipse(hx - 1, hy - ry * 0.2, rx * 0.95, ry * 0.85)
    elif forme == "allonge":    # crâne étiré vers le haut
        m = t.ellipse(hx, hy, rx, ry) | t.ellipse(hx - 1, hy - ry * 0.55, rx * 0.75, ry * 0.8)
    elif forme == "graine":     # pointe molle qui retombe sur le côté
        m = t.ellipse(hx, hy, rx, ry)
        m |= t.poly([(hx - rx * 0.7, hy - ry * 0.5), (hx + rx * 0.3, hy - ry * 0.9),
                     (hx + rx * 0.9, hy - ry * 1.55), (hx + rx * 1.25, hy - ry * 1.35),
                     (hx + rx * 0.8, hy - ry * 0.3)])
    elif forme == "large":      # crâne aplati, plus large que haut
        m = t.ellipse(hx, hy, rx * 1.12, ry * 0.85) | t.ellipse(hx + 1, hy - ry * 0.25, rx, ry * 0.7)
    else:
        raise ValueError(forme)
    if penche:
        m2 = np.zeros_like(m)
        for y in range(t.h):
            d = round(penche * (hy - y) / ry)
            m2[y] = np.roll(m[y], d)
        m = m2
    return m


def dilater(m, n=1):
    for _ in range(n):
        z = m.copy()
        z[1:, :] |= m[:-1, :]
        z[:-1, :] |= m[1:, :]
        z[:, 1:] |= m[:, :-1]
        z[:, :-1] |= m[:, 1:]
        m = z
    return m


def capuche(t, P, tete_m):
    """Coquille de la capuche autour de la tête + éventuel pan qui tombe."""
    hx, hy, rx, ry = P["hx"], P["hy"], P["rx"], P["ry"]
    ep = P.get("epaisseur", 2)
    m = dilater(tete_m, ep)
    # la capuche descend jusqu'aux épaules
    ys, ye = P["epaules"]
    m |= t.poly([(hx - rx - ep + 1, hy), (hx + rx + ep - 1, hy),
                 (hx + P["larg_epaules"] / 2, ys + 3), (hx - P["larg_epaules"] / 2, ys + 3)])
    coupe = P.get("coupe", "enveloppante")
    if coupe == "aucune":
        return t.vide()
    if coupe == "pointue":       # pointe raide qui se couche vers l'arrière
        m |= t.poly([(hx - rx * 0.7, hy - ry * 0.8), (hx + rx * 0.3, hy - ry - ep),
                     (hx - rx * 0.4, hy - ry - 6), (hx - rx * 1.2, hy - ry - 8),
                     (hx - rx * 1.6, hy - ry - 6), (hx - rx * 1.1, hy - ry * 0.3)])
    elif coupe == "tombante":    # longue pointe qui pend dans le dos
        m |= t.poly([(hx - rx - 1, hy - ry * 0.6), (hx - rx * 0.2, hy - ry - 1),
                     (hx - rx - 6, ys + 12), (hx - rx - 4, ys + 17), (hx - rx - 2, ys + 8)])
    elif coupe == "asymetrique":  # un pan plus long d'un côté
        m |= t.poly([(hx + rx, hy - 2), (hx + rx + ep + 2, hy + 4),
                     (hx + P["larg_epaules"] / 2 + 3, ys + 11), (hx + 2, ys + 8)])
    elif coupe == "voile":       # voile posé sur la capuche, qui tombe sur les côtés
        lv = P["larg_epaules"] / 2 + 4
        m |= t.poly([(hx - rx - ep + 1, hy - ry * 0.5), (hx + rx + ep - 1, hy - ry * 0.5),
                     (hx + rx + ep + 1, hy + ry * 0.3), (hx + lv - 1, ys + 8), (hx + lv, ys + 15)]
                    + ourlet(hx - lv, hx + lv, ys + 17, 6, 2, 1)
                    + [(hx - lv - 1, ys + 14), (hx - lv + 1, ys + 7), (hx - rx - ep - 1, hy + ry * 0.3)])
    elif coupe == "rabattue":    # capuche tombée sur la nuque : le visage est tout entier visible
        le = P["larg_epaules"] / 2
        m = (t.ellipse(hx - rx * 0.35, hy + ry * 0.75, rx * 0.95, 4.5)
             | t.ellipse(hx - rx * 0.75, hy + ry * 0.2, 4, ry * 0.65)
             | t.poly([(hx - le, ys), (hx + le, ys), (hx + le, ys + 4), (hx - le, ys + 4)]))
    rampe = P["capuche"]
    t.assombrir_sous(m, dy=2)
    t.ombrer(m, rampe, lumiere=LUMIERE, haut=0.6, bas=-0.15, spherique=True,
             centre=(hx, hy + 2), rayons=(rx + ep + 2, ry + ep + 5))
    if coupe == "voile":
        # le bas du voile tombe comme un tissu : lisière claire, côté droit dans l'ombre, plis
        bas = m.copy()
        bas[: round(hy + ry * 0.55)] = False
        t.tissu(bas, rampe, part_ombre=0.3,
                plis=[[(round(hx - 4), round(hy + ry)), (round(hx - 6), ys + 15)],
                      [(round(hx + 2), round(hy + ry + 2)), (round(hx + 3), ys + 15)]])
    # plis : du sommet vers les épaules
    for dxp in P.get("plis_capuche", []):
        l = t.trait([(round(hx + dxp * 0.4), round(hy + ry * 0.4)), (round(hx + dxp), ys + 2)]) & m
        t.c[l] = RAMPES[rampe][0]
    return m


def visage(t, P, tete_m):
    """Ouverture de la capuche : le visage, plus ou moins dans l'ombre du rebord."""
    hx, hy, rx, ry = P["hx"], P["hy"], P["rx"], P["ry"]
    if P.get("coupe") in ("rabattue", "aucune"):
        ouv = tete_m
        t.ombrer(ouv, "peau_peuple", lumiere=LUMIERE, haut=0.62, bas=-0.05, spherique=True,
                 centre=(hx, hy), rayons=(rx, ry))
        ombre_haut = -1
    else:
        ox, oy, ow, oh = P.get("ouverture", (1, 1, 0.8, 0.8))
        ouv = t.ellipse(hx + ox, hy + oy, rx * ow, ry * oh) & tete_m
        ombre_haut = P.get("ombre_rebord", 3)
    ys, xs = np.nonzero(ouv)
    clair = P.get("visage_clair", True)
    haut_col = {}
    for y, x in zip(ys, xs):
        haut_col[x] = min(haut_col.get(x, 999), y)
    for y, x in zip(ys, xs):
        if ombre_haut < 0:
            break
        d = y - haut_col[x]
        if d < ombre_haut:
            col = "anthracite"
        elif d < ombre_haut + 2:
            col = "ardoise" if clair else "pierre"
        elif not clair:
            col = "pierre_cl"
        else:
            nx = (x + 0.5 - hx) / rx
            col = "ivoire_fr_o" if nx > 0.35 or d < ombre_haut + 3 else "ivoire_fr"
        t.c[y, x] = col
    # le visage s'arrête au ras de la capuche : liseré d'ombre côté droit et en bas
    for y, x in zip(ys, xs):
        if not ouv[y, min(x + 1, t.w - 1)] or not ouv[min(y + 1, t.h - 1), x]:
            if t.c[y, x] in ("ivoire_fr", "ivoire_fr_o"):
                t.c[y, x] = "ivoire_fr_o" if t.c[y, x] == "ivoire_fr" else "pierre_cl"
    yeux = P.get("yeux", (5, 7))
    ex, ey = P.get("pos_yeux", (0, 0))
    ecart = P.get("ecart", 3)
    w, h = yeux
    xg = round(hx) + ex - w - ecart // 2 - (ecart % 2)
    xd = round(hx) + ex + ecart // 2 + 1
    avant = t.c.copy()
    poser_yeux(t, xg, xd, round(hy) + ey, P.get("expr", "neutre"), w=w, h=h,
               rogner_d=P.get("rogner_d", 0))
    hors = (t.c == "noir") & ~ouv
    t.c[hors] = avant[hors]
    return ouv


# --- Corps ------------------------------------------------------------------------------
def ourlet(x_g, x_d, y, n, amp=2, decale=0):
    """Bas effiloché : une suite de pointes de longueurs irrégulières."""
    pts = []
    for i in range(n + 1):
        x = x_d - (x_d - x_g) * i / n
        bosse = amp if (i + decale) % 2 == 0 else 0
        if i in (0, n):
            bosse = amp + 1
        pts.append((x, y - amp + bosse + (1 if (i * 7 + decale) % 3 == 0 and bosse else 0)))
    return pts


def robe(t, P):
    """Vêtement principal en cloche : étroit au cou, large à l'ourlet effiloché."""
    hx = P["hx"]
    ys, yh = P["epaules"]
    le, lb = P["larg_epaules"], P["larg_bas"]
    pen = P.get("voute", 0)          # le haut part vers l'avant (dos voûté)
    mi = ys + (yh - ys) * 0.35
    pts = [(hx - le / 2 + pen, ys), (hx + le / 2 + pen, ys),
           (hx + (le + lb) / 4 + 1 + pen * 0.5, mi), (hx + lb / 2, yh - 1)]
    pts += ourlet(hx - lb / 2, hx + lb / 2, yh, max(3, round(lb / 4)), 2, P.get("decale", 0))
    pts += [(hx - lb / 2, yh - 1), (hx - (le + lb) / 4 - 1 + pen * 0.5, mi)]
    m = t.poly(pts)
    plis = [[(round(hx + d * le / 2 * 0.5 + pen), ys + 4), (round(hx + d * lb / 2 * 0.7), yh - 3)]
            for d in P.get("plis_robe", (-0.6, 0.3))]
    t.tissu(m, P["robe"], part_ombre=0.33, plis=plis)
    if P.get("mante"):               # cape plus courte par-dessus, qui part de la capuche
        r, yb, dec = P["mante"]
        lm = P.get("larg_mante", lb + 2)
        mi2 = ys + (yb - ys) * 0.4
        pm = [(hx - le / 2 + pen, ys - 1), (hx + le / 2 + pen, ys - 1),
              (hx + (le + lm) / 4 + 1 + dec, mi2), (hx + lm / 2 + dec, yb - 1)]
        pm += ourlet(hx - lm / 2 + dec, hx + lm / 2 + dec, yb, max(3, round(lm / 4)), 2, 1)
        pm += [(hx - lm / 2 + dec, yb - 1), (hx - (le + lm) / 4 - 1 + dec, mi2)]
        mm = t.poly(pm)
        t.assombrir_sous(mm, dy=1)
        t.tissu(mm, r, part_ombre=0.38, plis=[[(round(hx - 3 + pen), ys + 3), (round(hx - 5 + dec), yb - 2)],
                                              [(round(hx + 3 + pen), ys + 4), (round(hx + 4 + dec), yb - 2)]])
    return m


def jambes(t, P):
    hx = P["hx"]
    ys, yh = P["epaules"]
    if yh >= SOL - 1:
        # robe jusqu'au sol : seuls dépassent deux petits pieds
        for dx in P.get("pieds", (-4, 3)):
            t.remplir(t.points([(hx + dx, SOL), (hx + dx + 1, SOL), (hx + dx + 2, SOL)]), "pierre")
        return
    for dx in P.get("pieds", (-4, 3)):
        m = t.trait([(hx + dx, yh - 2), (hx + dx, SOL)], 2)
        m |= t.points([(hx + dx + 2 if dx > 0 else hx + dx - 1, SOL)])
        t.tissu(m, "jambe_peuple", part_ombre=0.5, lisiere=False)


def main(t, x, y):
    t.remplir(t.points([(x, y), (x + 1, y), (x, y + 1), (x + 1, y + 1)]), "ivoire_fr")
    t.c[y + 1, x + 1] = "ivoire_fr_o"


def baton(t, x, y_haut):
    """Bâton de marche noueux, en bois clair pour se détacher des robes sombres."""
    m = t.trait([(x, y_haut), (x, SOL)], 2)
    t.tissu(m, "beige", part_ombre=0.5, lisiere=False)
    t.remplir(t.points([(x - 1, y_haut - 1), (x, y_haut - 2), (x + 1, y_haut - 2), (x + 2, y_haut - 1)]), "taupe")
    t.remplir(t.points([(x, y_haut + 9), (x + 1, y_haut + 16)]), "taupe")


def sacoche(t, P):
    hx = P["hx"]
    ys, yh = P["epaules"]
    l = t.trait([(hx + 5, ys + 1), (hx - 4, ys + 12)])
    t.remplir(l, "brun_f")
    s = t.poly([(hx - 8, ys + 11), (hx - 2, ys + 11), (hx - 2, ys + 17), (hx - 8, ys + 17)])
    t.tissu(s, "taupe", part_ombre=0.4)


def personne(P):
    t = Toile(W, H)
    jambes(t, P)
    if P.get("baton_arriere"):
        baton(t, *P["baton_arriere"])
    robe(t, P)
    if P.get("sacoche"):
        sacoche(t, P)
    tete_m = masque_tete(t, P.get("forme", "rond"), P["hx"], P["hy"], P["rx"], P["ry"], P.get("penche", 0))
    capuche(t, P, tete_m)
    visage(t, P, tete_m)
    for x, y in P.get("mains", []):
        main(t, x, y)
    for ep_, co_, ma_ in P.get("mains_bras", []):
        b = t.trait([ep_, co_, ma_], 2)
        t.tissu(b, P.get("robe"), part_ombre=0.5, lisiere=False)
    if P.get("baton"):
        x, y = P["baton"]
        baton(t, x, y)
        main(t, x - 1, y + 4)
    t.contour()
    return t


# --- Les individus ---------------------------------------------------------------------
INDIVIDUS = {
    # Enfants : tête énorme, capuche disproportionnée, corps minuscule.
    "enfant_rond": dict(
        titre="Enfant", sous_titre="capuche ronde", hx=CX, hy=58, rx=11, ry=10.5, forme="rond",
        epaisseur=3, epaules=(69, 84), larg_epaules=12, larg_bas=24, capuche="capuche_pierre",
        robe="pierre", ouverture=(1, 2, 0.9, 0.86), ombre_rebord=2, yeux=(6, 9), pos_yeux=(1, 0),
        ecart=4, pieds=(-4, 3), plis_robe=(-0.5, 0.4)),
    "enfant_graine": dict(
        titre="Enfant", sous_titre="pointe molle", hx=CX, hy=60, rx=10, ry=9.5, forme="graine",
        epaisseur=2, penche=1, epaules=(70, 85), larg_epaules=11, larg_bas=18, capuche="capuche_beige",
        robe="taupe", mante=("beige", 79, 1), larg_mante=22, ouverture=(1, 2, 0.9, 0.86),
        ombre_rebord=2, yeux=(6, 9), pos_yeux=(1, 0), ecart=3, expr="curieux", pieds=(-3, 3)),
    # Adolescents : corps plus long, capuche moins enveloppante.
    "ado_tombante": dict(
        titre="Adolescent", sous_titre="capuche tombante", hx=CX + 1, hy=47, rx=9.5, ry=9.5,
        forme="bulbe", coupe="tombante", epaisseur=2, epaules=(57, 82), larg_epaules=11,
        larg_bas=17, capuche="capuche_anthracite", robe="beige", mante=("anthracite", 70, -1),
        larg_mante=22, ouverture=(1, 2, 0.88, 0.84), ombre_rebord=2, yeux=(6, 8), pos_yeux=(1, 0),
        ecart=3, pieds=(-4, 2)),
    "ado_rabattue": dict(
        titre="Adolescente", sous_titre="capuche rabattue", hx=CX, hy=46, rx=9, ry=10.5,
        forme="allonge", coupe="rabattue", epaisseur=2, epaules=(57, 83), larg_epaules=11,
        larg_bas=18, capuche="capuche_taupe", robe="pierre", yeux=(6, 8), pos_yeux=(1, 1), ecart=3,
        expr="intrigue", sacoche=True, pieds=(-3, 2)),
    # Adultes : silhouette verticale, tête plus étroite, capuche structurée.
    "adulte_pointue": dict(
        titre="Adulte", sous_titre="capuche structurée", hx=CX, hy=42, rx=8.5, ry=10,
        forme="allonge", coupe="pointue", epaisseur=2, epaules=(53, 92), larg_epaules=13,
        larg_bas=26, capuche="capuche_anthracite", robe="anthracite", ouverture=(1, 2, 0.86, 0.8),
        ombre_rebord=4, visage_clair=False, yeux=(5, 8), pos_yeux=(1, 0), ecart=3,
        plis_capuche=[-5], plis_robe=(-0.6, 0.0, 0.5), pieds=(-4, 2)),
    "adulte_asym": dict(
        titre="Adulte", sous_titre="capuche asymétrique", hx=CX - 1, hy=38, rx=10, ry=9,
        forme="large", coupe="asymetrique", epaisseur=2, epaules=(48, 92), larg_epaules=14,
        larg_bas=24, capuche="capuche_taupe", robe="pierre", mante=("taupe", 74, 1), larg_mante=27,
        ouverture=(1, 2, 0.88, 0.82), ombre_rebord=3, yeux=(5, 8), pos_yeux=(1, 0), ecart=4,
        expr="concentre", pieds=(-4, 3)),
    # Personnes âgées : voûtées, tête allongée ou de travers, vêtements longs.
    "vieux_baton": dict(
        titre="Ancien", sous_titre="voûté, bâton", hx=CX + 4, hy=44, rx=9, ry=10.5, forme="allonge",
        penche=2, coupe="tombante", epaisseur=2, epaules=(54, 93), larg_epaules=13, larg_bas=24,
        voute=3, capuche="capuche_pierre", robe="taupe", ouverture=(2, 2, 0.84, 0.8),
        ombre_rebord=3, visage_clair=False, yeux=(5, 9), pos_yeux=(2, -1), ecart=3, expr="fatigue",
        baton=(CX + 18, 60), mains_bras=[((CX + 10, 60), (CX + 15, 66), (CX + 17, 64))],
        pieds=(-3, 4)),
    "vieille_voile": dict(
        titre="Ancienne", sous_titre="voilée", hx=CX, hy=45, rx=10, ry=9.5, forme="bulbe", penche=-1,
        coupe="voile", epaisseur=2, epaules=(56, 93), larg_epaules=15, larg_bas=26,
        capuche="capuche_beige", robe="anthracite", ouverture=(1, 2, 0.86, 0.8),
        ombre_rebord=3, yeux=(5, 8), pos_yeux=(1, 0), ecart=3, expr="inquiet",
        pieds=(-4, 3)),
}

ORDRE = list(INDIVIDUS)


def individu(nom, **modifs):
    P = dict(INDIVIDUS[nom])
    P.update(modifs)
    return personne(P)
