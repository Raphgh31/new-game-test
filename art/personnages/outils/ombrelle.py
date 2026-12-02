"""L'ombrelle du père : un vrai parapluie, compact, à poignée recourbée.

Toile ivoire à l'extérieur, baleines et manche en bois brun, embout gris chaud ;
doublure intérieure claire et réfléchissante (elle renvoie la lumière sous terre).

Tout est construit dans un repère local (u le long du manche, de la poignée vers
la pointe ; v perpendiculaire), puis posé à n'importe quel angle sur la toile.
Dimensions pour un héros de 64 px :
  - fermée : 33 px de la crosse à l'embout ;
  - ouverte : toile de 38 px de large, 10 px de flèche, manche de 19 px.
"""
import math
import numpy as np


class Repere:
    def __init__(self, x, y, angle):
        a = math.radians(angle)
        self.o = (x, y)
        self.d = (math.cos(a), math.sin(a))      # vers la pointe
        self.p = (-math.sin(a), math.cos(a))     # perpendiculaire

    def __call__(self, u, v):
        return (self.o[0] + self.d[0] * u + self.p[0] * v,
                self.o[1] + self.d[1] * u + self.p[1] * v)

    def pts(self, liste):
        return [self(u, v) for u, v in liste]


def crosse(t, R, cote=1):
    """La poignée recourbée en J, en bois (2 px)."""
    pts = R.pts([(1, 0), (-3, 0), (-5, 0.6 * cote), (-6, 2 * cote), (-5.6, 3.6 * cote), (-4.4, 4.2 * cote)])
    m = t.trait([(round(x), round(y)) for x, y in pts], 2)
    t.remplir(m, "brun")
    # lumière sur le haut de la courbe
    ys, xs = np.nonzero(m)
    if len(ys):
        t.c[ys.min(), xs[ys == ys.min()].min()] = "brun_cl"
    return m


def fermee(t, x, y, angle, cote=1):
    """Ombrelle fermée ; (x, y) = la main qui tient le manche sous la toile."""
    R = Repere(x, y, angle)
    m_crosse = crosse(t, R, cote)
    manche = t.trait([tuple(map(round, R(0, 0))), tuple(map(round, R(6, 0)))], 1)
    t.remplir(manche & ~m_crosse, "brun_f")
    profil = [(5, 0.5), (8, 2.6), (13, 3.2), (19, 2.6), (24, 1.6), (27, 0.8)]
    pts = [(u, w) for u, w in profil] + [(u, -w * 0.8) for u, w in reversed(profil)]
    toile = t.poly(R.pts(pts))
    t.ombrer(toile, "toile", lumiere=(-0.6, -0.8), haut=0.55, bas=-0.1, bord=True)
    # plis de la toile roulée et la petite sangle
    for (u0, v0), (u1, v1) in [((8, 1.4), (20, -0.6)), ((10, -1.8), (22, 0.8))]:
        pli = t.trait([tuple(map(round, R(u0, v0))), tuple(map(round, R(u1, v1)))]) & toile
        t.c[pli] = "beige"
    sangle = t.trait([tuple(map(round, R(14, 3.4))), tuple(map(round, R(14, -3)))], 1) & toile
    t.c[sangle] = "brun_cl"
    embout = t.trait([tuple(map(round, R(27, 0))), tuple(map(round, R(30, 0)))], 1)
    t.remplir(embout & ~toile, "ardoise")
    return toile | manche | m_crosse | embout


def ouverte(t, x, y, angle, dessous=3, eclat=False, cote=1, R_toile=19, fleche=10, manche_l=19):
    """Ombrelle ouverte ; `dessous` = combien de pixels de doublure on voit
    sous le bord (0 : vue de côté). `eclat` ajoute des reflets vifs sur la doublure."""
    R = Repere(x, y, angle)
    m_crosse = crosse(t, R, cote)
    Rt, F, U = R_toile, fleche, manche_l
    # dôme : bord festonné (7 baleines) puis arrondi vers le sommet
    bord = []
    n = 8
    for i in range(n + 1):
        v = -Rt + 2 * Rt * i / n
        bord.append((U - 0.4, v))                           # pointe de baleine
        if i < n:
            bord.append((U + 1.3, v + Rt / n))              # creux entre deux baleines
    dome = [(U + F * (1 - (v / Rt) ** 2) ** 0.75, v) for v in np.linspace(Rt, -Rt, 25)]
    toile = t.poly(R.pts(bord + dome))
    # ombrage : clair côté lumière, ombre sous le bord
    t.ombrer(toile, "toile", lumiere=(-0.6, -0.8), haut=0.5, bas=-0.25, bord=False)
    # baleines : du sommet vers chaque pointe
    for i in range(1, n, 2):
        v = -Rt + 2 * Rt * i / n
        a = R(U + F * (1 - (v / Rt) ** 2) ** 0.75 * 0.75, v * 0.55)
        b = R(U + 0.3, v)
        l = t.trait([tuple(map(round, a)), tuple(map(round, b))]) & toile
        t.c[l] = "beige"
    # doublure réfléchissante, visible sous le bord
    m_doub = t.vide()
    if dessous > 0:
        haut_d = [(U + 0.6, v) for v in np.linspace(-Rt + 1.5, Rt - 1.5, 17)]
        bas_d = [(U - dessous * (1 - (v / Rt) ** 2) ** 0.5, v) for v in np.linspace(Rt - 1.5, -Rt + 1.5, 17)]
        m_doub = t.poly(R.pts(haut_d + bas_d)) & ~toile
        t.remplir(m_doub, "reflet")
        # ombre de la doublure près du bord, reflet vif au milieu
        ys, xs = np.nonzero(m_doub)
        for yy, xx in zip(ys, xs):
            uu = (xx + 0.5 - R.o[0]) * R.d[0] + (yy + 0.5 - R.o[1]) * R.d[1]
            vv = (xx + 0.5 - R.o[0]) * R.p[0] + (yy + 0.5 - R.o[1]) * R.p[1]
            if abs(vv) > Rt * 0.62:
                t.c[yy, xx] = "gris_doux"
            elif uu > U - 0.6 and abs(vv) < Rt * 0.55:
                t.c[yy, xx] = "ivoire_fr"
        if eclat:
            for vv in (-Rt * 0.3, -Rt * 0.25, Rt * 0.1, Rt * 0.15):
                xx, yy = map(round, R(U - dessous * 0.5, vv))
                if m_doub[yy, xx]:
                    t.c[yy, xx] = "creme"
    # manche (visible sous la toile), embout du sommet
    manche = t.trait([tuple(map(round, R(0, 0))), tuple(map(round, R(U - dessous, 0)))], 1)
    t.remplir(manche & ~m_crosse & ~m_doub, "brun_f")
    sommet = t.trait([tuple(map(round, R(U + F, 0))), tuple(map(round, R(U + F + 2, 0)))], 1)
    t.remplir(sommet & ~toile, "ardoise")
    return toile | m_doub | manche | m_crosse | sommet


def rayons(t, x, y, angle, n=5, long=6):
    """Éclat renvoyé par la doublure (planche de l'ombrelle, attaque éblouissante)."""
    m = t.vide()
    for k in range(n):
        a = math.radians(angle - 40 + 80 * k / (n - 1))
        for r in range(3, 3 + long, 2):
            xx, yy = round(x + math.cos(a) * r), round(y + math.sin(a) * r)
            if 0 <= xx < t.w and 0 <= yy < t.h:
                t.c[yy, xx] = "creme"
                m[yy, xx] = True
    return m
