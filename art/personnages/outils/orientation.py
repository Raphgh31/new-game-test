"""Pose de base sous toutes les orientations, pour le héros et le peuple.

Chaque personnage est décrit une seule fois, en « volume » : un crâne, des
éléments posés autour (yeux, pétales, pointes), un manteau en cône, un col,
deux jambes, un éventuel bâton. On le fait pivoter d'un angle `a` :
  0° = face, 90° = profil tourné vers la droite, 180° = dos.
Comme sur la référence, la « face » de base n'est jamais tout à fait de face
(on la tourne de 18° environ) : la pose paraît plus naturelle.

Repère du personnage : x3 vers sa gauche (à droite de l'image quand il nous
fait face), y vers le bas, z3 vers l'avant (vers nous quand a = 0).
Quand il pivote vers la droite de l'image : x' = x3·cos a + z3·sin a,
profondeur (vers nous) z' = −x3·sin a + z3·cos a.
Cellule 96 × 96 ; pieds sur y = 93.
"""
import math
import numpy as np
from moteur import Toile, RAMPES, ASSOMBRIR
import heros as hr
import yeux as yx
import tete_fendue as tf
import capuche as cp
import corps as co

W = H = 96
SOL = 93
CX = 48
LUMIERE = (-0.55, -0.85)
ANGLE_FACE = 18      # la tête de la pose de base (validée par Raph : ne plus toucher)
ANGLE_CORPS = 28     # pose de base : le corps tourne un peu plus que la tête…
ANGLE_JAMBES = 36    # … et les jambes encore plus (pieds tournés vers où il va)
ANGLES = [(ANGLE_FACE, "face"), (45, "trois-quarts"), (90, "profil"), (135, "trois-quarts dos"), (172, "dos")]

RAMPES.setdefault("peau_peuple", ("ivoire_fr_o", "ivoire_fr", "reflet"))
RAMPES["jambe_peuple"] = ("pierre_cl", "ivoire_fr_o", "ivoire_fr")
RAMPES["manteau_taupe"] = ("brun_f", "brun_cl", "taupe")
RAMPES["manteau_beige"] = ("taupe", "beige", "ivoire_fr")
RAMPES["manteau_pierre"] = ("ardoise", "pierre", "pierre_cl")
RAMPES["manteau_gris"] = ("pierre", "pierre_cl", "ivoire_fr_o")
RAMPES["dessous"] = ("contour", "anthracite", "ardoise")
RAMPES["col_pierre"] = ("anthracite", "ardoise", "pierre")


class Vue:
    def __init__(self, a):
        self.a = math.radians(a)
        self.c, self.s = math.cos(self.a), math.sin(self.a)

    def x(self, x3, z3):
        return x3 * self.c + z3 * self.s

    def z(self, x3, z3):
        return -x3 * self.s + z3 * self.c

    def dir(self, d):
        """Direction 3D (x3, y, z3) → direction à l'écran (X, Y), raccourci, profondeur."""
        x3, y, z3 = d
        n = math.sqrt(x3 * x3 + y * y + z3 * z3)
        x3, y, z3 = x3 / n, y / n, z3 / n
        X, Z = self.x(x3, z3), self.z(x3, z3)
        f = math.hypot(X, y)
        return X, y, f, Z


# --- Têtes ----------------------------------------------------------------------------
def corne(t, hx, hy, rx, ry, X, Y, f, L, Wd, courbe=0.0, base=0.55):
    """Une excroissance (pointe, pousse, éclat) qui part du crâne dans la direction (X, Y)."""
    if f < 0.2:
        return t.vide()
    f = 0.45 + 0.55 * f          # raccourci adouci : une pointe reste lisible de profil
    n = math.hypot(X, Y)
    ux, uy = X / n, Y / n
    px, py = -uy, ux
    bx, by = hx + rx * base * ux, hy + ry * base * uy
    Lp = L * f
    pts_g, pts_d = [], []
    for tt, wf in [(0, 1.0), (0.4, 0.75), (0.75, 0.4), (1.0, 0.0)]:
        off = courbe * Lp * tt * tt
        ax = bx + ux * Lp * tt + px * off
        ay = by + uy * Lp * tt + py * off
        pts_g.append((ax + px * Wd / 2 * wf, ay + py * Wd / 2 * wf))
        pts_d.append((ax - px * Wd / 2 * wf, ay - py * Wd / 2 * wf))
    return t.poly(pts_g + pts_d[::-1])


def masque_tete(t, S, V, hx, hy):
    rx, ry = S["rx"], S["ry"]
    forme = S["forme"]
    s = S.get("sens", 1)
    # crâne : un peu plus long vers l'arrière quand on le voit de profil
    m = t.ellipse(hx - rx * 0.12 * V.s, hy, rx * (1 + 0.05 * abs(V.s)), ry)
    if forme == "heros":
        bx = V.x(-1, -1.5)
        return m | t.ellipse(hx + bx, hy - 2, 10.5, 9.5)
    if forme == "rond":
        return m
    if forme == "goutte":
        dx = V.x(0, -0.18) * rx
        return m | t.poly([(hx - rx * 0.78, hy - ry * 0.45), (hx - rx * 0.2 + dx * 0.5, hy - ry * 1.4),
                           (hx + rx * 0.05 + dx, hy - ry * 1.95), (hx + rx * 0.35 + dx * 0.5, hy - ry * 1.35),
                           (hx + rx * 0.78, hy - ry * 0.45)])
    if forme == "flamme":
        X, Y, f, _ = V.dir((0.85 * s, -0.42, -0.45))
        return m | corne(t, hx, hy, rx, ry, X, Y, f, rx * 1.35, 9, courbe=-0.25 * s * (1 if V.c > -0.2 else -1),
                         base=0.45)
    if forme == "tombante":
        X, Y, f, _ = V.dir((0.75 * s, -0.45, -0.55))
        return m | corne(t, hx, hy, rx, ry, X, Y, f, rx * 0.95, 10, courbe=0.45 * (1 if X > 0 else -1), base=0.5)
    if forme == "pousses":
        for d in [(-0.45, -1, -0.2), (0.05, -1, -0.3), (0.5, -0.9, -0.2)]:
            X, Y, f, _ = V.dir(d)
            m |= corne(t, hx, hy, rx, ry, X, Y, f, 6.5, 3.2, base=0.8)
        return m
    if forme == "frange":
        X, Y, f, _ = V.dir((-0.8 * s, 0.4, -0.7))
        m |= t.ellipse(hx + V.x(-s, -0.5), hy - ry * 0.25, rx * 1.05, ry * 0.85)
        return m | corne(t, hx, hy, rx, ry, X, Y, f, rx * 1.0, 11, base=0.65)
    if forme == "eclats":
        for ang, L in [(-150, 7), (-112, 7), (-70, 6), (-30, 6.5), (190, 6)]:
            r = math.radians(ang)
            X, Y, f, _ = V.dir((math.cos(r), math.sin(r), -0.35))
            m |= corne(t, hx, hy, rx, ry, X, Y, f, L, 6, base=0.72)
        return m
    if forme == "oignon":
        # évasement en anneau à la base : symétrique autour de l'axe, il ne tourne pas
        for sx in (-1, 1):
            m |= t.poly([(hx + sx * rx * 0.85, hy + ry * 0.55), (hx + sx * rx * 1.3, hy + ry * 1.0),
                         (hx + sx * rx * 0.6, hy + ry * 0.95)])
        dx = V.x(0, -0.1) * rx
        return m | t.poly([(hx - 2, hy - ry * 0.95), (hx + 0.5 + dx, hy - ry * 1.5), (hx + 2.5, hy - ry * 0.95)])
    raise ValueError(forme)


# --- La tête du héros : comment les pétales tiennent au crâne -------------------------------
# Historique : la couronne d'origine (racine dorée, liseré doré autour du crâne) paraissait collée ;
# la variante A du 3 décembre (racine couleur de peau, planche C3) ne suffisait pas (« ils ressortent
# encore trop »). Raph a demandé ensuite un crâne moins lisse et moins blanc, relié aux pétales par la
# couleur : planche C4. Un style se compose de :
#   peau     : « lisse » (l'ancien crâne, très clair), « chaude » (moins de crème), « douce » (passages
#              tramés entre les bandes), « mate » (aucun crème), « reflet » (mate, avec un reflet de 2 à 4 px) ;
#   petales  : « base » (racine dorée), « A » (racine couleur de peau), « doux » (racine dorée qui
#              prolonge le fondu, corps fauve, pointe décolorée), « chaud » (tons de rousseur),
#              « terre » (corps fauve, doré du côté de l'ombre) ;
#   fondu    : profondeur (px) du dégradé qui teinte le crâne là où naissent les pétales (rousseur au
#              contact, puis trame qui s'éclaircit ; la trame est attachée à la tête : elle ne glisse pas) ;
#   recouvre : les pétales débordent de n px sur le bord du crâne (ils poussent dessus) ;
#   taches   : nombre de taches dorées (TACHES), placées sur la sphère, surtout vers l'arrière et le haut ;
#   veines   : une nervure plus sombre au milieu de chaque pétale ;
#   lisere   : l'ancien liseré doré autour du crâne.
STYLES_TETE = {
    "base": dict(peau="lisse", petales="base", lisere=True),                   # avant le 3 décembre
    "A": dict(peau="lisse", petales="A"),                                        # 3 décembre (planche C3)
    # planche C4 (3 décembre, deuxième retour) :
    "1": dict(peau="douce", petales="base", fondu=3, taches=6),
    "2": dict(peau="douce", petales="doux", fondu=3, taches=8),
    "3": dict(peau="douce", petales="terre", fondu=3, taches=10),
    "4": dict(peau="mate", petales="doux", fondu=3, taches=10),
    "5": dict(peau="mate", petales="doux", fondu=3, taches=10, recouvre=1),
    "6": dict(peau="reflet", petales="doux", fondu=3, taches=10, recouvre=1),
    # front plus petit (3 décembre, quatrième retour : « la zone claire commence trop tôt près des racines »)
    "6a": dict(peau="reflet", petales="doux", fondu=4, plein=1, taches=10, recouvre=1),
    "6b": dict(peau="reflet_b", petales="doux", fondu=3, taches=10, recouvre=1),
    "6c": dict(peau="reflet_b", petales="doux", fondu=4, plein=1, taches=10, recouvre=1),
    "6d": dict(peau="reflet_c", petales="doux", fondu=4, plein=1, taches=10, recouvre=1),
    "6e": dict(peau="reflet_b", petales="doux", fondu=5, plein=2, taches=10, recouvre=1),
    # 4 décembre : la tête fendue par une pousse (4e concept de la planche de design ; tete_fendue.py)
    "fendue": dict(fendue=True, peau="reflet_b", taches=0),
    # 6 décembre : la capuche portée remplace toute la tête (capuche.py ; concept de gauche de la planche)
    "capuche": dict(capuche=True),
}
STYLE_TETE = "capuche"     # 6 décembre (avant : "fendue", tête fendue par une pousse ; avant encore "6c", pétales)


def style_tete(nom=None):
    s = STYLES_TETE[nom or STYLE_TETE]
    return dict(dict(peau="lisse", petales="A", fondu=0, recouvre=0, taches=0, veines=False, lisere=False,
                     fendue=False, capuche=False), **s)


def _bruit(x, y, graine=0):
    """Bruit fixe par pixel (0 à 1) : le même à chaque génération."""
    h = (int(x) * 73856093) ^ (int(y) * 19349663) ^ (graine * 83492791)
    h = (h ^ (h >> 13)) * 1274126177
    return ((h ^ (h >> 16)) & 0xFFFF) / 65535


def _trame(x, y, u, seuil, avant, apres, large=0.09):
    """Passage tramé d'une couleur à l'autre autour d'un seuil (un pixel sur deux)."""
    if u < seuil - large:
        return avant
    if u > seuil + large:
        return apres
    return avant if (x + y) % 2 else apres


def couleur_petale(u, sd, x, y, schema="A"):
    """Couleur d'un pixel de pétale : u de 0 (racine) à 1 (pointe) ; sd > 0 côté lumière."""
    if schema == "base":
        if u < 0.52:
            return "or" if sd < 0.5 else "ivoire_ch_o"
        if u < 0.74:
            return "ivoire_ch_o" if sd < -0.4 else "ivoire_ch"
        return "ivoire_ch" if sd < -0.6 else "creme"
    if schema == "A":
        racine = "ivoire_ch_o" if sd < -0.3 else "ivoire_ch"
        milieu = "or" if sd < 0.4 else "ivoire_ch_o"
        clair = "ivoire_ch_o" if sd < -0.6 else "ivoire_ch"
        pointe = "ivoire_ch" if sd < -0.6 else "creme"
        return racine if u < 0.26 else milieu if u < 0.6 else clair if u < 0.8 else pointe
    if schema == "chaud":
        # tons de rousseur : le pétale a la couleur des taches du crâne, la pointe se décolore
        if u < 0.62:
            return "or" if sd < -0.2 else "rousseur"
        if u < 0.86:
            return "rousseur" if sd < -0.2 else "ivoire_ch_o"
        return "ivoire_ch_o" if sd < -0.4 else "ivoire_ch"
    if schema == "doux":
        # racine dorée qui prolonge le fondu du crâne, corps fauve, pointe décolorée
        if u < 0.3:
            return "or" if sd < 0.3 else "rousseur"
        if u < 0.62:
            return "rousseur" if sd < -0.2 else "ivoire_ch_o"
        if u < 0.85:
            return "ivoire_ch_o" if sd < -0.4 else "ivoire_ch"
        return "ivoire_ch" if sd < -0.5 else "creme"
    if schema == "terre":
        # corps fauve, doré du côté de l'ombre, pointe claire (comme la référence)
        if u < 0.7:
            return "or" if sd < 0.0 else "ivoire_ch_o"
        if u < 0.88:
            return "ivoire_ch_o" if sd < -0.3 else "ivoire_ch"
        return "ivoire_ch" if sd < -0.5 else "creme"
    raise ValueError(schema)


_PLUS_SOMBRE = {"creme": "ivoire_ch", "ivoire_ch": "ivoire_ch_o", "ivoire_ch_o": "or", "rousseur": "or",
                "or": "or"}


def petales_heros(t, V, hx, hy, tete_m, devant, vent=(0, 0), zone=None, st=None):
    """Les pétales du héros : une couronne posée sur l'arrière du crâne, inclinée vers l'arrière.

    zone : ne peindre que là (les racines qui débordent sur le crâne) ; sinon, seulement hors du crâne.
    Rend le masque de tous les pétales (pour teinter le crâne autour de leurs racines).
    """
    st = st or style_tete()
    lx, ly = LUMIERE
    tous = np.zeros_like(tete_m)
    liste = [(-158, 11, 6.5, -0.15), (-120, 10, 6.5, -0.2), (-62, 10, 6.5, 0.2), (-24, 10, 6, 0.2),
             (8, 10, 6, 0.15), (36, 8, 5, 0.15), (178, 12, 6.5, -0.15), (148, 9, 5.5, -0.2)]
    for phi, L, Wd, k in liste:
        r = math.radians(phi)
        X, Y, f, Z = V.dir((math.cos(r), math.sin(r), -0.75))
        # toujours derrière le crâne : seules dépassent les parties hors de la tête
        if devant or f < 0.15:
            continue
        f = (0.5 + 0.5 * f / 0.8)    # même longueur qu'avant de face, raccourci doux de côté
        ang = math.degrees(math.atan2(Y, X))
        if vent[0]:
            # le vent (course, saut) couche à peine les pétales vers sa direction (degrés, à l'écran)
            ang += vent[0] * math.sin(math.radians(vent[1] - ang))
        bx = hx + math.cos(math.radians(ang)) * hr.RX * 0.55
        by = hy + math.sin(math.radians(ang)) * hr.RY * 0.55
        m, (bx, by, dx, dy, px, py, Lp, Wp) = hr.masque_petale(t, bx, by, ang, (L + 3) * f, Wd, k)
        tous |= m & ~tete_m
        m = m & zone if zone is not None else m & ~tete_m
        cote = 1 if (px * lx + py * ly) > 0 else -1
        for y, x in zip(*np.nonzero(m)):
            rx_, ry_ = x + 0.5 - bx, y + 0.5 - by
            u = (rx_ * dx + ry_ * dy) / Lp
            sd = (rx_ * px + ry_ * py) * cote
            c = couleur_petale(u, sd, x, y, st["petales"])
            if st["veines"] and abs(rx_ * px + ry_ * py) < 0.6 and 0.12 < u < 0.7:
                c = _PLUS_SOMBRE.get(c, c)
            t.c[y, x] = c
        bord = m & ~np.roll(m, -1, axis=1) | m & ~np.roll(m, -1, axis=0)
        for y, x in zip(*np.nonzero(bord)):
            if t.c[y, x] in ("ivoire_ch", "creme"):
                if ((x + 0.5 - bx) * px + (y + 0.5 - by) * py) * cote < 0:
                    t.c[y, x] = "ivoire_ch_o"
    return tous


def _dilater(m, n=1):
    for _ in range(n):
        d = m.copy()
        d[1:, :] |= m[:-1, :]
        d[:-1, :] |= m[1:, :]
        d[:, 1:] |= m[:, :-1]
        d[:, :-1] |= m[:, 1:]
        m = d
    return m


def _eroder(m, n=1):
    return ~_dilater(~m, n)


PEAUX = {   # rampe, seuil de l'ombre, seuil de la lumière, largeur des passages tramés
    "lisse": (("ivoire_ch_o", "ivoire_ch", "creme"), -0.05, 0.62, 0),
    "chaude": (("ivoire_ch_o", "ivoire_ch", "creme"), 0.05, 0.9, 0),
    "mate": (("ivoire_ch_o", "ivoire_ch", "ivoire_ch"), 0.0, 0.9, 0),
    "douce": (("ivoire_ch_o", "ivoire_ch", "creme"), 0.0, 0.82, 0.09),
    "reflet": (("ivoire_ch_o", "ivoire_ch", "creme"), 0.0, 0.96, 0),
    "reflet_b": (("ivoire_ch_o", "ivoire_ch", "creme"), 0.12, 0.96, 0),
    "reflet_c": (("ivoire_ch_o", "ivoire_ch", "creme"), 0.22, 0.96, 0),
}

# taches dorées sur le crâne, placées sur la sphère (x3, y3, z3) : elles tournent avec la tête et ne
# scintillent pas en mouvement ; serrées vers l'arrière et le haut, là où naissent les pétales
TACHES = [(-0.55, -0.7, -0.1, 2), (-0.75, -0.45, 0.2, 1), (-0.3, -0.88, 0.2, 1), (-0.85, -0.1, -0.2, 2),
          (0.15, -0.9, -0.25, 1), (-0.6, -0.3, 0.55, 1), (-0.15, -0.8, 0.5, 2), (0.45, -0.75, 0.1, 1),
          (-0.9, 0.2, 0.1, 1), (0.7, -0.55, -0.2, 2), (-0.35, -0.55, -0.6, 1), (0.3, -0.6, 0.65, 1)]


def _trame_tete(x, y, hx, hy):
    """Parité d'une trame attachée à la tête (elle ne glisse pas quand la tête bouge)."""
    return (x - round(hx) + y - round(hy)) % 2 == 0


def _ombrer_crane(t, m, hx, hy, peau):
    """Ombrage sphérique du crâne ; « douce » : passages tramés d'un pixel entre les bandes."""
    (o, b, l), bas, haut, large = PEAUX[peau]
    lx, ly = LUMIERE
    n = (lx * lx + ly * ly) ** 0.5
    Lv = (lx / n * 0.75, ly / n * 0.75, 0.66)
    for y, x in zip(*np.nonzero(m)):
        nx, ny = (x + 0.5 - hx) / hr.RX, (y + 0.5 - hy) / hr.RY
        r2 = min(nx * nx + ny * ny, 1.0)
        v = (nx * Lv[0] + ny * Lv[1] + (1 - r2) ** 0.5 * Lv[2]) * 2 - 1
        tr = _trame_tete(x, y, hx, hy)
        if v < bas - large:
            c = o
        elif v < bas + large:
            c = o if tr else b
        elif v < haut - large:
            c = b
        elif v < haut + large:
            c = l if tr else b
        else:
            c = l
        dr = x + 1 >= t.w or not m[y, x + 1]
        db = y + 1 >= t.h or not m[y + 1, x]
        if (dr and nx > 0.15) or (db and ny > 0.2):
            c = o
        t.c[y, x] = c


def crane_heros(t, V, hx, hy, m, st, vent):
    """Le crâne du héros et ses pétales, selon le style (voir STYLES_TETE)."""
    pet = petales_heros(t, V, hx, hy, m, devant=False, vent=vent, st=st)
    _ombrer_crane(t, m, hx, hy, st["peau"])
    if st["lisere"]:
        for y, x in zip(*np.nonzero(_dilater(m, 1) & ~m & t.occ)):
            if t.c[y, x] in ("creme", "ivoire_ch", "ivoire_ch_o") and y < hy + 2:
                t.c[y, x] = "or"
    haut_crane = np.zeros_like(m)
    haut_crane[: int(round(hy)) + 3, :] = True
    # fondu : le crâne prend la couleur des racines (rousseur), puis s'éclaircit en trame en s'éloignant
    if st["fondu"]:
        fait = pet.copy()
        plein = st.get("plein", 0)        # anneaux pleins d'ombre entre la rousseur et la trame
        for d in range(1, st["fondu"] + 1):
            anneau = _dilater(fait, 1) & m & haut_crane & ~fait
            fait |= anneau
            for y, x in zip(*np.nonzero(anneau)):
                c = t.c[y, x]
                tr = _trame_tete(x, y, hx, hy)
                if d == 1:
                    t.c[y, x] = "rousseur" if st.get("degrade", True) else _PLUS_SOMBRE.get(c, c)
                elif c == "creme" and plein:
                    pass                       # les petits reflets blancs ne bougent pas
                elif d <= 1 + plein:
                    t.c[y, x] = "ivoire_ch_o"
                elif d - plein == 2:
                    t.c[y, x] = "ivoire_ch_o" if (tr or c == "ivoire_ch_o") else c
                elif tr and (x - round(hx)) % 2 == 0 and c != "ivoire_ch_o":
                    t.c[y, x] = "ivoire_ch_o"
    # taches dorées, ancrées sur la sphère
    for x3, y3, z3, taille in TACHES[: st["taches"]]:
        nz = V.z(x3, z3)
        if nz < 0.05:
            continue
        x, y = round(hx + hr.RX * V.x(x3, z3)), round(hy + hr.RY * y3)
        for ddx in range(taille):
            if 0 <= x + ddx < t.w and m[y, x + ddx]:
                t.c[y, x + ddx] = "rousseur" if t.c[y, x + ddx] != "rousseur" else "or"
    # recouvre : les racines débordent sur le bord du crâne, avec un trait doré sous elles
    if st["recouvre"]:
        bordure = m & ~_eroder(m, st["recouvre"]) & haut_crane
        avant = t.c.copy()
        petales_heros(t, V, hx, hy, m, devant=False, vent=vent, zone=bordure, st=st)
        change = (t.c != avant) & bordure
        sous = _dilater(change, 1) & m & ~change
        for y, x in zip(*np.nonzero(sous)):
            if t.c[y, x] in ("creme", "ivoire_ch"):
                t.c[y, x] = "ivoire_ch_o"
    return pet


def _feuille(t, bx, by, ang, L, Wd, courbe):
    """Une feuille en amande : étroite à la base, large aux deux cinquièmes, pointue au bout."""
    a = math.radians(ang)
    dx, dy = math.cos(a), math.sin(a)
    px, py = -dy, dx
    gauche, droite = [], []
    for tt, wf in [(0, 0.12), (0.25, 0.8), (0.5, 1.0), (0.72, 0.8), (0.9, 0.4), (1.0, 0.0)]:
        off = courbe * L * tt * tt
        ax = bx + dx * L * tt + px * off
        ay = by + dy * L * tt + py * off
        gauche.append((ax + px * Wd / 2 * wf, ay + py * Wd / 2 * wf))
        droite.append((ax - px * Wd / 2 * wf, ay - py * Wd / 2 * wf))
    return t.poly(gauche + droite[::-1]), (dx, dy, px, py)


def _fond_fente(t, m, fen, hx, hy, P):
    """Bouche le V entre les pics (on voit la paroi du fond, dans l'ombre) jusqu'à 2 px sous leurs sommets."""
    haut = np.nonzero(m.any(axis=1))[0][0]
    creux = np.zeros_like(m)
    for y in range(haut + 2, int(hy + P["fond"]) + 1):
        xs = np.nonzero(m[y])[0]
        if len(xs) < 2:
            continue
        ligne = np.zeros(t.w, bool)
        ligne[xs.min():xs.max() + 1] = True
        creux[y] = ligne & ~m[y]
    return m | creux, fen | creux


def crane_fendu(t, S, V, hx, hy, st):
    """Le crâne fendu (tete_fendue.py) : ombrage d'après la normale, fente, tige et feuilles."""
    a = math.degrees(V.a)
    P = tf.selon_angle(tf.params(S.get("variante_fendue")), a)
    m, prof, nrm, fen, beta = tf.lancer(P, V, hx, hy, t.w, t.h, a)
    if P["fond_sombre"]:
        # le creux de la fente : ce qui est entre les deux pics, sous la ligne de leurs sommets
        m, fen = _fond_fente(t, m, fen, hx, hy, P)
    t.assombrir_sous(m, dy=2)
    (o, b, l), bas, haut, large = PEAUX[st["peau"]]
    lx, ly = LUMIERE
    n = (lx * lx + ly * ly) ** 0.5
    Lv = (lx / n * 0.75, ly / n * 0.75, 0.66)
    for y, x in zip(*np.nonzero(m)):
        nx, ny, nz = nrm[y, x]
        v = (nx * Lv[0] + ny * Lv[1] + nz * Lv[2]) * 2 - 1
        c = o if v < bas else l if v > haut else b
        dr = x + 1 >= t.w or not m[y, x + 1]
        db = y + 1 >= t.h or not m[y + 1, x]
        if (dr and nx > 0.15) or (db and ny > 0.2):
            c = o
        if fen[y, x]:
            # dans la fente : la paroi éclairée reste dorée, l'autre s'enfonce dans l'ombre ; brun au fond
            prof_fente = (y + 0.5 - hy) - P["fond"]
            if P.get("paroi") == "peau":
                # sans la tige : la paroi prend les tons de la peau, le fond reste une ombre de peau
                c = o if prof_fente > -1.5 or v <= 0.2 else b
            else:
                c = "brun_cl" if prof_fente > -1.5 else ("ivoire_ch_o" if v > 0.2 else "or")
        t.c[y, x] = c
    if not P.get("pousse", True):
        return m                     # variante sans plante (tige et feuilles), demandée par Raph le 4 décembre
    # la tige : du fond de la fente jusqu'au-dessus des pics
    vis = lambda x, y, z: 0 <= x < t.w and 0 <= y < t.h and (not m[y, x] or z >= prof[y, x] - 0.3)
    haut_tige = None
    N = 40
    for i in range(N + 1):
        s_ = i / N
        u = 0.6 * s_ * s_
        X, Y, Z = tf.vers_ecran(V, beta, u, P["fond"] + 1.0 - P["tige"] * s_, 0)
        x, y = math.floor(hx + X), math.floor(hy + Y)
        if vis(x, y, Z) and s_ < 0.93:
            # brun foncé dans la fente ; hors du crâne, sans contour, plus clair pour rester lisible sur fond sombre
            t.c[y, x] = "brun_f" if m[y, x] or s_ < 0.25 else "brun_cl"
            if not m[y, x]:
                t.sans_contour[y, x] = True
        haut_tige = (hx + X, hy + Y, Z)
    # les feuilles, attachées en haut de la tige
    vent = S.get("vent_petales", (0, 0))
    bx, by, bz = haut_tige
    cb, sb = math.cos(beta), math.sin(beta)
    deja = np.zeros_like(m)          # feuilles déjà peintes
    for (du, dy_, dw), L, Wd, k in P["feuilles"]:
        x3, z3 = du * cb - dw * sb, du * sb + dw * cb
        X, Y, f, Z = V.dir((x3, dy_, z3))
        Lp = L * (0.55 + 0.45 * f)
        ang = math.degrees(math.atan2(Y, X))
        if vent[0]:
            ang += vent[0] * math.sin(math.radians(vent[1] - ang))
        fm, (dx, dy, px, py) = _feuille(t, bx, by, ang, Lp, Wd, k * (1 if X < 0 else -1))
        cote = 1 if (px * lx + py * ly) > 0 else -1
        peint = np.zeros_like(m)
        for y, x in zip(*np.nonzero(fm)):
            rx_, ry_ = x + 0.5 - bx, y + 0.5 - by
            uu = (rx_ * dx + ry_ * dy) / Lp
            sd = (rx_ * px + ry_ * py) * cote
            z = bz + Z * Lp * uu
            if m[y, x] and z < prof[y, x] - 0.3:
                continue
            if uu < 0.1:
                c = "or"
            elif abs(rx_ * px + ry_ * py) < 0.55 and uu < 0.8:
                c = "or" if sd < 0 else "rousseur"          # nervure
            elif sd > Wd * 0.2:
                c = "ivoire_ch" if 0.25 < uu < 0.8 else "ivoire_ch_o"
            elif sd > -0.3:
                c = "ivoire_ch_o"
            else:
                c = "rousseur"
            t.c[y, x] = c
            peint[y, x] = True
        # là où cette feuille passe devant la précédente : un liseré brun les sépare
        autre = deja & ~peint
        for y, x in zip(*np.nonzero(peint & _dilater(autre, 1))):
            t.c[y, x] = "brun_cl"
        deja |= peint
    return m


def capuche_portee(S):
    return S["forme"] == "heros" and style_tete(S.get("style_tete"))["capuche"]


def tete_capuche(t, S, V, hx, hy):
    """La capuche (capuche.py) à la place de la tête. Les réglages de la tête deviennent ceux des yeux : la
    capuche ne monte ou ne descend que d'un pixel (dy_tete), sans quitter le col ; le regard (y_yeux, dx_tete,
    angle de la tête) déplace les yeux dans l'ouverture."""
    dyt, dxt = S.get("dy_tete", 0), S.get("dx_tete", 0)
    dy = max(-1, min(1, dyt)) - dyt + S.get("baisse_capuche", 0)
    a = math.degrees(V.a)
    g, yeux = cp.grille_angle(a)
    arriere, haut = S.get("capuche", (0, 0))
    return cp.dessiner(t, hx - dxt, hy, arriere, haut, S.get("expr", "neutre"),
                       dx_yeux=dxt, dy_yeux=S.get("y_yeux", -1) + 1, dy=dy, base=g, yeux=yeux)


def tete(t, S, V, hx, hy):
    heros = S["forme"] == "heros"
    st = style_tete(S.get("style_tete")) if heros else None
    if heros and st["capuche"]:
        return tete_capuche(t, S, V, hx, hy)
    if heros and st["fendue"]:
        m = crane_fendu(t, S, V, hx, hy, st)
    else:
        m = masque_tete(t, S, V, hx, hy)
        t.assombrir_sous(m, dy=2)
    if heros:
        if not st["fendue"]:
            crane_heros(t, V, hx, hy, m, st, S.get("vent_petales", (0, 0)))
        # rousseurs : quelques points sur le crâne, visibles seulement du côté qui nous fait face
        for x3, y3, z3 in [(-0.35, -0.65, 0.65), (0.1, -0.75, 0.62), (0.4, -0.55, 0.7), (-0.8, 0.15, 0.55),
                           (0.82, 0.08, 0.55), (-0.05, -0.45, 0.88)]:
            if V.z(x3, z3) > 0.35:
                x, y = round(hx + hr.RX * V.x(x3, z3)), round(hy + hr.RY * y3)
                if m[y, x] and t.c[y, x] in ("creme", "ivoire_ch", "ivoire_ch_o"):
                    t.c[y, x] = "rousseur"
    else:
        t.ombrer(m, "peau_peuple", lumiere=LUMIERE, haut=0.86, bas=-0.02, spherique=True,
                 centre=(hx, hy), rayons=(S["rx"], S["ry"]))
    yeux(t, S, V, hx, hy, m)
    return m


def yeux(t, S, V, hx, hy, m):
    """Deux yeux posés sur le crâne à ±φ0 du milieu du visage ; raccourcis quand ils tournent."""
    expr = S.get("expr", "neutre")
    variante = S.get("variante_yeux", yx.VARIANTE_HEROS) if S["forme"] == "heros" else None
    if variante and expr in yx.HEROS_VARIANTES[variante]:
        return yeux_dessines(t, S, V, hx, hy, m, expr, variante)
    jeu = S.get("yeux", "G")
    J = yx.G if jeu == "G" else yx.P
    fg, fd, pg, pd, ecart = yx.EXPR[expr]
    rx = S["rx"] if S["forme"] != "heros" else hr.RX
    w0 = len(J["O"][0])
    h0 = len(J["O"])
    phi0 = math.asin(min(0.9, (w0 + S.get("ecart", 5) + ecart) / 2 / rx))
    y0 = round(hy) + S.get("y_yeux", -1)
    avant = t.c.copy()
    for cote, forme, place in ((-1, fg, pg), (1, fd, pd)):
        th = V.a + cote * phi0
        if math.cos(th) < 0.1:
            continue
        g = J[forme] if cote < 0 else yx.m(J[forme])
        w = len(g[0])
        we = max(2, round(w * math.cos(th) ** 0.55))
        while len(g[0]) > we:            # raccourci : on retire une colonne au milieu
            k = len(g[0]) // 2
            g = [l[:k] + l[k + 1:] for l in g]
        xc = hx + rx * 0.78 * math.sin(th) + S.get("dx_yeux", 0)
        if place == "bas":
            yy = y0 + h0 - len(g)
        elif place == "mi":
            yy = y0 + round(h0 * 0.62) - len(g) // 2
        elif place == "haut":
            yy = y0 + round(h0 * 0.45) - len(g) // 2
        else:
            yy = y0 + place
        t.grille(g, round(xc - len(g[0]) / 2), yy, {"X": "noir"})
    hors = (t.c == "noir") & ~m
    t.c[hors] = avant[hors]


def yeux_dessines(t, S, V, hx, hy, m, expr, variante):
    """Yeux du héros dessinés à la main pour la pose de base (yeux.HEROS_*).

    Chaque grille est celle de la pose à 18° : l'œil lointain y est déjà plus étroit.
    À d'autres angles, on raccourcit encore chaque œil d'après celui de la pose de base.
    """
    gg, gd, pg, pd, ecart = yx.HEROS_VARIANTES[variante][expr]
    w0, h0 = len(yx.G["O"][0]), len(yx.G["O"])
    rx = hr.RX
    phi0 = math.asin(min(0.9, (w0 + S.get("ecart", 5) + ecart) / 2 / rx))
    y0 = round(hy) + S.get("y_yeux", -1)
    a0 = math.radians(ANGLE_FACE)
    avant = t.c.copy()
    for cote, g, place in ((-1, gg, pg), (1, gd, pd)):
        th = V.a + cote * phi0
        if math.cos(th) < 0.1:
            continue
        # largeur voulue = largeur dessinée × (raccourci à cet angle / raccourci à 18°)
        k = (math.cos(th) / math.cos(a0 + cote * phi0)) ** 0.55
        we = max(2, round(len(g[0]) * k))
        while len(g[0]) > we:            # plus tourné : on retire une colonne au milieu
            c = len(g[0]) // 2
            g = [l[:c] + l[c + 1:] for l in g]
        while len(g[0]) < we:            # plus de face (0°) : on double la colonne du milieu
            c = len(g[0]) // 2
            g = [l[:c + 1] + l[c:] for l in g]
        xc = hx + rx * 0.78 * math.sin(th) + S.get("dx_yeux", 0)
        # centré sur la place de l'œil neutre ; « écart » rapproche (−) ou éloigne (+) les deux yeux
        x = round(xc - len(g[0]) / 2 + cote * ecart / 2)
        y = y0 + place
        t.grille(g, x, y, {"X": "noir"})
        ferme = expr in ("content", "apaise") or (expr == "surpris" and cote < 0)
        if variante in yx.REFLET and not ferme:
            # un pixel de lumière en haut à gauche de l'œil ouvert (la lumière vient d'en haut à gauche)
            # première ligne assez large (4 px) : on évite la pointe des gouttes
            for j, l in enumerate(g):
                i = l.find("X")
                if l.count("X") >= min(4, len(l)) and l[i:i + 2] == "XX":
                    t.c[y + j + 1 if j == 0 else y + j, x + i + 1] = "creme"
                    break
    hors = (t.c == "noir") & ~m
    t.c[hors] = avant[hors]


def marque(t, expr, hx, hy):
    """Petit signe à côté de la tête (« ! » de la surprise), comme sur la référence."""
    if yx.MARQUE.get(expr) == "!":
        x, y = round(hx) + 17, round(hy) - 16
        t.grille(["XX", "XX", "XX", "XX", "..", "XX"], x, y, {"X": "creme"})


# --- Corps ----------------------------------------------------------------------------
def manteau(t, S, V):
    cx = S["cx"] + S.get("dx_manteau", 0)
    y0, y1 = S["epaules"]
    wh, wb = S["larg_epaules"] / 2, S["larg_bas"] / 2
    kz = S.get("profondeur", 0.85)
    traine = S.get("traine", 2)        # le bas du manteau traîne un peu derrière
    p = S.get("pointe", 2)
    voute = S.get("voute", 0)
    r = S["manteau"]
    N, NY = 64, 8

    def coupe(y):
        tt = (y - y0) / (y1 - y0)
        wx = wh + (wb - wh) * tt ** S.get("evase", 0.85)
        zc = voute * (1 - tt) ** 1.5 - traine * tt ** 1.5
        return wx, wx * kz, zc

    def ourlet(th):
        sn, cs = math.sin(th), math.cos(th)
        o = p * abs(sn) ** 6 + p * 0.6 * max(0.0, -cs) ** 4
        if abs(math.atan2(sn, cs)) < 0.35:
            o -= 1
        return o

    def pt(th, y, bas=False):
        wx, wz, zc = coupe(y)
        x3, z3 = wx * math.sin(th), wz * math.cos(th) + zc
        yy = y + (ourlet(th) if bas else 0)
        return cx + V.x(x3, z3), yy, V.z(x3, z3)

    ys = [y0 + (y1 - y0) * i / NY for i in range(NY + 1)]
    m = t.vide()
    for i in range(N):
        a0, a1 = 2 * math.pi * i / N, 2 * math.pi * (i + 1) / N
        for j in range(NY):
            bas = j == NY - 1
            p00, p10 = pt(a0, ys[j]), pt(a1, ys[j])
            p01, p11 = pt(a0, ys[j + 1], bas), pt(a1, ys[j + 1], bas)
            m |= t.poly([p00[:2], p10[:2], p11[:2], p01[:2]])
    t.tissu(m, r, part_ombre=0.36)
    o, _, _ = r, None, None
    ombre = RAMPES[r][0]
    # plis imposés (le héros sous la capuche : les mêmes qu'en mouvement), depuis (cx, y0)
    for (ax_, ay_), (bx_, by_) in S.get("plis", []):
        t.c[t.trait([(round(cx + ax_), round(y0 + ay_)), (round(cx + bx_), round(y0 + by_))]) & m] = ombre
    # plis, visibles seulement sur la face qui nous regarde
    for th in (() if S.get("plis") else (-1.0, 1.0, 2.3, -2.3)):
        a_ = pt(th, y0 + 5)
        b_ = pt(th, y1 - 2)
        if min(a_[2], b_[2]) > 0.5:
            t.c[t.trait([(round(a_[0]), round(a_[1])), (round(b_[0]), round(b_[1]))]) & m] = ombre
    # l'ouverture devant, sur le dessous sombre (ou la tunique du héros)
    if V.c > -0.15:
        dessous = S.get("dessous", "dessous")
        od = t.vide()
        for j in range(NY):
            ya, yb = ys[j], ys[j + 1]
            da = 0.06 + 0.32 * (ya - y0) / (y1 - y0)
            db = 0.06 + 0.32 * (yb - y0) / (y1 - y0)
            if ya < y0 + S.get("ouverture", 4):
                continue
            q = [pt(-da, ya)[:2], pt(da, ya)[:2], pt(db, yb, j == NY - 1)[:2], pt(-db, yb, j == NY - 1)[:2]]
            od |= t.poly(q)
        od &= m
        t.tissu(od, dessous, part_ombre=0.45, lisiere=False)
        # le pan avant droit recouvre un peu : liseré d'ombre sur son bord
        bord = [pt(0.06 + 0.32 * (y - y0) / (y1 - y0), y) for y in (y0 + 4, y1)]
        if bord[0][2] > -0.2:
            t.c[t.trait([(round(bord[0][0]) + 1, round(bord[0][1])), (round(bord[1][0]) + 1, round(bord[1][1]))]) & m
                & ~od] = ombre
        if S.get("medaillon") and V.z(0, 1) > 0.25:
            mdx, mdy = S.get("medaillon_pos", (0, 6))
            x, _, _ = pt(0, y0 + mdy)
            hr.medaillon(t, round(x) - 1 + mdx, y0 + mdy)
    return m


def capuche_rabattue(t, S, V):
    """Le col du héros vu de dos : la capuche jamais portée pend entre les épaules."""
    if V.z(0, -1) < 0.15:
        return
    cx, (y0, _) = S["cx"], S["epaules"]
    wz = S["larg_epaules"] / 2 * S.get("profondeur", 0.72)
    x = cx + V.x(0, -wz) * 0.9
    m = t.poly([(x - 6, y0 + 1), (x + 6, y0 + 1), (x + 4, y0 + 8), (x, y0 + 10), (x - 4, y0 + 8)])
    t.ombrer(m, "col", lumiere=LUMIERE, haut=0.75, bas=-0.1)
    t.c[t.trait([(round(x - 4), y0 + 5), (round(x), y0 + 8), (round(x + 4), y0 + 5)]) & m] = "brun"


COU_MAX = 2      # rangées de col visibles entre la capuche et la cape, au plus (retour de Raph : cou trop long)


def _coins_bas(yb, y1, x0):
    return [(y1, x0), (y1, x0 + 11)]


def _coins_tous(yb, y1, x0):
    return [(y1, x0), (y1, x0 + 11), (yb + 1, x0), (yb + 1, x0 + 11)]


COINS_COL = _coins_tous      # retenu : les quatre coins de la partie visible (les deux du bas : _coins_bas)


def haut_cape(t, cx, y0):
    """Premier pixel du corps sous y0 dans l'axe du cou (avant de poser le col et la tête)."""
    occ = t.occ
    ys = [y for x in range(round(cx) - 1, round(cx) + 3) for y in range(y0, t.h) if occ[y, x]]
    return min(ys) if ys else y0


def baisse_capuche(t, cx, bas_capuche):
    """De combien descendre la capuche pour que le cou ne montre pas plus de COU_MAX rangées."""
    return max(0, haut_cape(t, cx, bas_capuche + 1) - bas_capuche - 1 - COU_MAX)


def col_fin(t, S, V):
    """Le col sous la capuche portée (retours de Raph, 6 décembre : le col roulé épaississait le cou ; puis le cou
    trop long à certaines images) : un rouleau de 12 px, accroché au bas de la capuche (S["bas_capuche"]), qui
    descend jusqu'au haut de la cape (jamais de vide) et remonte sous la capuche."""
    cx = S["cx"]
    yb = S.get("bas_capuche", S["epaules"][0] - 2)
    y1 = max(yb + 2, haut_cape(t, cx, yb + 1))
    # une bande de 12 px (rien ne dépasse à gauche ni à droite), aux bords arrondis (retour de Raph : « trop carré,
    # trop bâton ») : on retire les coins de sa partie visible
    x0 = round(cx) - 5
    m = t.vide()
    m[yb - 4:y1 + 1, x0:x0 + 12] = True
    for y, x in COINS_COL(yb, y1, x0):
        m[y, x] = False
    t.assombrir_sous(m, dy=1)
    t.ombrer(m, S.get("col", S["manteau"]), lumiere=LUMIERE, haut=0.7, bas=-0.1)
    return m


def col(t, S, V):
    cx, (y0, _) = S["cx"], S["epaules"]
    wh = S["larg_epaules"] / 2 + 1.5
    wz = wh * 0.8
    zc = S.get("voute", 0)
    E = math.sqrt((wh * V.c) ** 2 + (wz * V.s) ** 2)
    xc = cx + V.x(0, zc)
    m = t.ellipse(xc, y0, E, 3.4)
    t.assombrir_sous(m, dy=1)
    rc = S.get("col", S["manteau"])
    t.ombrer(m, rc, lumiere=LUMIERE, haut=0.7, bas=-0.1)
    # le rabat du col : un V qui suit le devant
    if V.c > -0.3:
        xv = xc + V.x(0, wz)
        g = [(round(xc - E + 1), y0 + 1), (round(xv), y0 + 3), (round(xc + E - 1), y0 + 1)]
        t.c[t.trait(g) & m] = RAMPES[rc][0]
        # col ouvert : l'encolure en V laisse voir le dessous sombre
        if V.c > 0.2 and S.get("col_ouvert"):
            v = t.poly([(xv - 2.5, y0 - 1), (xv + 2.5, y0 - 1), (xv + 0.5, y0 + 4)]) & m
            t.remplir(v, "anthracite")
            t.c[t.trait([(round(xv - 3), y0 - 1), (round(xv), y0 + 4)]) & m & ~v] = RAMPES[rc][2]
    return m


# --- Jambes : styles à l'essai (planche H) -------------------------------------------
# Chaque style donne la largeur de chaque ligne de la jambe (du haut vers le sol),
# un éventuel décalage (genou), des bandes ou des guêtres, et l'écart entre les jambes.
# Plus de pied : la jambe finit par un bout arrondi.
RAMPES["bandage"] = ("ivoire_fr_o", "beige", "ivoire_fr")
RAMPES["guetre"] = ("brun_f", "brun_cl", "taupe")

STYLES_JAMBES = {
    "actuelles": dict(titre="Actuelles", desc="2 px, petit pied pointu"),
    # RETENUE : cuisse et genou à 3 px, mollet à 2 px (la colonne intérieure s'arrête),
    # jambe légèrement triangulaire, sans genou saillant, sans pied.
    # RETENUE pour le héros, les adolescents, les adultes et les anciens : cuisse et genou 4 px,
    # 3 px sous le genou, un dernier pixel qui se resserre à 2 px (petit pied, comme la 1re option C).
    "triangle4": dict(titre="Retenue (héros, ados, adultes)", desc="cuisse et genou 4 px, 3 px dessous, "
                      "bout resserré à 2 px", base=3, haut=4, haut_jusqua=0.5, aligne_ext=True, bout=[3, 2],
                      ecart=4.8),
    # le héros au repos dans le jeu (pose à 45°) : la même jambe, cuisse à 3 px au lieu de 4. La colonne
    # intérieure de chaque cuisse disparaît : les jambes ne se touchent plus et ont la finesse de celles
    # des animations (demande de Raph, 3 décembre).
    "repos_jeu": dict(titre="Repos en jeu", desc="cuisse 3 px, 3 px dessous, bout à 2 px", base=3, haut=3,
                      haut_jusqua=0.5, aligne_ext=True, bout=[3, 2], ecart=4.8),
    # RETENUE pour les enfants : la même forme, un pixel plus fine (3 px / 2 px), jambes courtes.
    "triangle":  dict(titre="Retenue (enfants)", desc="cuisse 3 px jusqu'au genou, mollet 2 px, sans pied", base=2, haut=3,
                      haut_jusqua=0.5, aligne_ext=True, bout=[2], ecart=4.2),
    "capsule":   dict(titre="A. Capsule", desc="3 px réguliers, bout arrondi", base=3, bout=[2], ecart=4.0),
    "fuseau":    dict(titre="B. Fuseau", desc="4 px en haut, s'affine à 3, bout arrondi", base=3, haut=4,
                      haut_jusqua=0.45, bout=[2], ecart=4.4),
    "mollet":    dict(titre="C. Mollet", desc="3 px, un léger galbe sous le genou", base=3, galbe=(0.3, 0.6, 4),
                      bout=[3, 2], ecart=4.4),
    # Variante C, cuisse et genou (le haut de la jambe, au-dessus du galbe) un demi-pixel plus fins
    "c_ext": dict(titre="C-1. Colonne extérieure éteinte", desc="genou et cuisse : la colonne extérieure prend "
                  "un ton sombre, elle ne compte qu'à moitié", base=3, galbe=(0.3, 0.6, 4), cuisse="ext",
                  bout=[3, 2], ecart=4.4),
    "c_int": dict(titre="C-2. Colonne intérieure éteinte", desc="genou et cuisse : c'est la colonne intérieure "
                  "(entre les jambes) qui s'éteint", base=3, galbe=(0.3, 0.6, 4), cuisse="int",
                  bout=[3, 2], ecart=4.4),
    "c_2px": dict(titre="C-3. Un pixel entier en moins", desc="genou et cuisse à 2 px pleins, pour comparer",
                  base=3, galbe=(0.3, 0.6, 4), cuisse="2px", bout=[3, 2], ecart=4.4),
    "mollet_d1": dict(titre="C½ a. Lignes alternées", desc="le galbe alterne 4 et 3 px : 3,5 px à l'œil",
                      base=3, galbe=(0.3, 0.6, 4), demi="alterne", bout=[3, 2], ecart=4.4),
    "mollet_d2": dict(titre="C½ b. Pixel éteint", desc="le pixel du galbe, côté extérieur, prend un ton plus sombre",
                      base=3, galbe=(0.3, 0.6, 4), demi="ombre", bout=[3, 2], ecart=4.4),
    "mollet_d3": dict(titre="C½ c. Galbe court", desc="4 px sur deux lignes seulement, juste sous le genou",
                      base=3, galbe=(0.3, 0.45, 4), bout=[3, 2], ecart=4.4),
    "mollet_c1": dict(titre="C1. Genou haut", desc="cuisse et genou 3 px (40 % du haut), puis 2 px", base=2, haut=3,
                      haut_jusqua=0.4, bout=[2], ecart=4.0),
    "mollet_c2": dict(titre="C2. Genou au milieu", desc="cuisse et genou 3 px (55 %), puis 2 px", base=2, haut=3,
                      haut_jusqua=0.55, bout=[2], ecart=4.0),
    "mollet_c3": dict(titre="C3. Genou marqué", desc="3 px puis 2 px côté extérieur : l'écart s'ouvre sous le genou",
                      base=2, haut=3, haut_jusqua=0.5, aligne_ext=True, bout=[2], ecart=4.0),
    "flechies":  dict(titre="D. Genou souple", desc="3 px, genou qui fléchit d'un pixel", base=3, bout=[2],
                      flexion=(0.35, 0.7), ecart=4.2),
    "bandes":    dict(titre="E. Bandées", desc="3 px, bandes de chiffon, bout arrondi", base=3, bout=[2],
                      bandes=3, ecart=4.0),
    "en_a":      dict(titre="G. En A", desc="3 px, les jambes s'écartent vers le sol", base=3, bout=[2],
                      evasement=2, ecart=3.6),
    "guetres":   dict(titre="F. Guêtres de chiffon", desc="3 px, bas emmailloté de 4 px, bout rond", base=3,
                      guetre=(5, 4), bout=[3, 2], ecart=4.4),
}
STYLE_JAMBES = "triangle4"   # retenu par Raph le 2 décembre 2026 ; les enfants prennent "triangle"


def une_jambe(t, xc, haut, rampe, st, sens_genou, haut_visible=None, genou=None):
    genou_t = genou if genou is not None else st.get("haut_jusqua", 0.4)
    n = SOL - haut + 1
    hv = haut if haut_visible is None else max(haut, min(haut_visible, SOL - 4))
    nv = SOL - hv + 1
    bout = st.get("bout", [2])
    for i in range(n):
        y = haut + i
        tt = max(0.0, (y - hv) / max(1, nv - 1))   # 0 = là où la jambe sort du vêtement
        w = st.get("base", 3)
        if st.get("haut") and tt < genou_t:
            w = st["haut"]
        g = st.get("galbe")
        en_galbe = bool(g and g[0] <= tt <= g[1])
        en_cuisse = bool(st.get("cuisse") and g and tt < g[0])
        if en_cuisse and st["cuisse"] == "2px":
            w = 2
        if en_galbe:
            w = g[2]
            if st.get("demi") == "alterne" and (y % 2):
                w = st.get("base", 3)
        r = rampe
        gu = st.get("guetre")
        if gu and i >= n - gu[0]:
            w = gu[1]
            r = "guetre"
        k = i - (n - len(bout))
        if k >= 0:
            w = min(w, bout[k]) if not (gu and i >= n - gu[0]) else bout[k] + (1 if k < len(bout) - 1 else 0)
        dx = 0
        fl = st.get("flexion")
        if fl and fl[0] <= tt <= fl[1]:
            dx = sens_genou
        if st.get("evasement"):
            dx = sens_genou * st["evasement"] * tt
        if st.get("aligne_ext") and w < st.get("haut", w):
            dx = 0.5 * sens_genou
        bombe = en_galbe and not (gu and i >= n - gu[0]) and w > st.get("base", 3)
        if bombe:
            # le galbe ajoute un pixel côté extérieur de la jambe, jamais au hasard de l'arrondi
            wb = st.get("base", 3)
            xb = round(xc - wb / 2 + dx)
            x0 = xb - 1 if sens_genou < 0 else xb
        else:
            x0 = round(xc - w / 2 + dx)
        o, b_, l = RAMPES[r]
        for j in range(w):
            col = b_
            if j == w - 1 and w >= 2:
                col = o
            elif j == 0 and w >= 3:
                col = l
            if st.get("bandes") and r == rampe and (n - 1 - i) % st["bandes"] == 1 and (n - 1 - i) < 10:
                col = RAMPES["bandage"][0] if j == w - 1 else RAMPES["bandage"][1]
            if en_cuisse and st["cuisse"] in ("ext", "int") and w == 3:
                cote = 0 if (sens_genou < 0) == (st["cuisse"] == "ext") else w - 1
                if j == cote:
                    col = ASSOMBRIR.get(o, o)
                elif j == 1:
                    col = b_
                elif j != cote:
                    col = l if j == 0 else o
            if bombe:
                exterieur = 0 if sens_genou < 0 else w - 1
                if j == exterieur:
                    # pixel du galbe : clair à gauche (lumière), ombré à droite ;
                    # « demi » : on l'éteint d'un ton pour qu'il ne compte qu'à moitié
                    col = l if sens_genou < 0 else o
                    if st.get("demi") == "ombre":
                        col = o if sens_genou < 0 else ASSOMBRIR.get(o, o)
                elif sens_genou < 0 and j == 1:
                    col = b_
            t.c[y, x0 + j] = col


def jambes(t, S, V):
    cx = S["cx"]
    y1 = S["epaules"][1]
    rampe = S.get("jambes", "jambe_peuple")
    style = S.get("style_jambes", STYLE_JAMBES)
    st = STYLES_JAMBES[style]
    e = st.get("ecart", S.get("ecart_jambes", 3.5)) if style != "actuelles" else S.get("ecart_jambes", 3.5)
    lst = []
    for x3, z3 in ((-e, 1.8), (e, -1.8)):
        lst.append((V.z(x3, z3), cx + V.x(x3, z3), x3))
    lst.sort()
    haut = min(y1 - 2, SOL - 1)
    for _, x, x3 in lst:
        if style != "actuelles":
            une_jambe(t, x, haut, rampe, st, -1 if x3 < 0 else 1, haut_visible=S.get("bas_vetement", y1 + 2),
                      genou=S.get("genou"))
            continue
        x = round(x - 0.5)
        mm = t.trait([(x, haut), (x, SOL)], 2)
        if abs(V.s) > 0.45:            # les pieds pointent vers où il regarde
            pied = [(x + 2, SOL), (x + 3, SOL)] if V.s > 0 else [(x - 1, SOL), (x - 2, SOL)]
        else:
            pied = [(x + 2, SOL)] if x3 > 0 else [(x - 1, SOL)]
        mm |= t.points(pied)
        t.tissu(mm, rampe, part_ombre=0.5, lisiere=False)


def baton(t, S, V, devant):
    x3, z3, y_haut, pique = S["baton"]
    if (V.z(x3, z3) > 0) != devant:
        return
    x = round(S["cx"] + V.x(x3, z3))
    m = t.trait([(x, y_haut), (x, SOL)], 1)
    t.remplir(m, "brun_cl")
    if not pique:     # canne : pommeau recourbé, du côté où il regarde
        sens = 1 if V.s >= 0 else -1
        t.remplir(t.points([(x, y_haut - 1), (x + sens, y_haut - 2), (x + 2 * sens, y_haut - 2),
                            (x + 2 * sens, y_haut - 1)]), "brun")
    if pique:
        t.remplir(t.points([(x, y_haut - 1), (x, y_haut - 2), (x, y_haut - 3), (x - 1, y_haut - 1),
                            (x + 1, y_haut - 1)]), "ardoise")
        t.remplir(t.points([(x - 1, y_haut + 24), (x + 1, y_haut + 24), (x, y_haut + 24)]), "brun")
    if devant:
        yh = y_haut + 1
        t.remplir(t.points([(x - 1, yh), (x, yh), (x - 1, yh + 1), (x, yh + 1)]), "ivoire_fr")


def dessiner(S, a, expr=None, a_tete=None):
    """a_tete : la tête regarde ailleurs que le corps (repos du jeu : il regarde autour de lui)."""
    V = Vue(a if a_tete is None else a_tete)
    # pose de base : tête à 18°, corps et jambes un peu plus tournés (pose plus naturelle)
    Vc = Vue(ANGLE_CORPS) if a == ANGLE_FACE else Vue(a)
    Vj = Vue(ANGLE_JAMBES) if a == ANGLE_FACE else Vue(a)
    S = dict(S)
    if S["forme"] == "heros":
        S = heros_tasse(S)
    if expr:
        S["expr"] = expr
    t = Toile(W, H)
    if S.get("baton"):
        baton(t, S, Vc, devant=False)
    jambes(t, S, Vj)
    manteau(t, S, Vc)
    porte = capuche_portee(S)
    # le col roulé ; avec la capuche portée, un col fin (retour de Raph, 6 décembre : le « gros rondin »
    # épaississait le cou ; sans col du tout, la capuche se détachait du corps)
    if porte:
        dyt = S.get("dy_tete", 0)
        yb = cp.bas(S["hy"] + max(-1, min(1, dyt)))
        baisse = baisse_capuche(t, S["cx"], yb)
        S["baisse_capuche"] = baisse
        col_fin(t, dict(S, bas_capuche=yb + baisse), Vc)
    else:
        col(t, S, Vc)
    if S["forme"] == "heros" and not porte:
        capuche_rabattue(t, S, Vc)
    zc = S.get("voute", 0)
    hx = S["cx"] + S.get("dx_tete", 0) + (V if a_tete is None else Vc).x(0, zc + S.get("avance_tete", 0))
    hy = S["hy"] + S.get("dy_tete", 0)
    if porte:
        hx += 1          # même repère que la tête des animations (mouvement.py : col + 1)
    else:
        t.remplir(t.trait([(round(hx - 1), S["epaules"][0] - 2), (round(hx + 1), S["epaules"][0] - 2)]),
                  "brun_f" if S["forme"] == "heros" else "anthracite")
    tete(t, S, V, hx, hy)
    if S["forme"] == "heros" and S.get("marque") and S.get("variante_yeux", yx.VARIANTE_HEROS):
        marque(t, S.get("expr", "neutre"), hx, hy)   # planches seulement : en jeu, le « ! » est un effet à part
    if S.get("baton"):
        baton(t, S, Vc, devant=True)
    t.contour()
    return t


# --- Le casting -------------------------------------------------------------------------
HEROS = dict(titre="Le héros", forme="heros", cx=CX, hy=hr.HY, rx=hr.RX, ry=hr.RY, yeux="G", ecart=5,
             y_yeux=-1, epaules=(60, 84), larg_epaules=17, larg_bas=27, pointe=2, profondeur=0.75, traine=4,
             manteau="cape_heros", col="col", dessous="tunique", jambes="jambe", medaillon=True,
             ecart_jambes=3.5, bas_vetement=86)



# Les épaules de la cape sous la capuche, poses « vue » (repos, regard) : largeur en haut et vitesse
# d'évasement (exposant : plus petit = les épaules s'arrondissent plus vite sous le cou). Réglées avec la
# cape des animations (mouvement.EPAULE_RENTRE) pour que le buste ne change pas de carrure entre le repos et
# le mouvement (retour de Raph du 6 décembre : « un entre-deux », mignon et pas trop fin). Variantes montrées :
# léger 13 / 0,75 ; milieu 14 / 0,7 (retenu) ; trapu 15 / 0,6. Avant : 12 / 0,85, bas 27, ouverture 4.
EPAULES_CAPUCHE = 14
EVASE_CAPUCHE = 0.7
BAS_CAPUCHE = 29      # largeur du bas de la cape (avant le facteur corps.KX) : le buste du repos rejoint celui du mouvement
# Plis de la cape au repos (retour de Raph, 6 décembre au soir : un seul trait au repos, deux en mouvement, le
# changement « fait mal aux yeux ») : None = l'ancien pli du milieu, calculé ; sinon des traits ((x, y), (x, y)) depuis le
# centre et le haut de la cape (les deux plis des animations : [((-6, 3), (-11, 19)), ((1, 5), (-4, 19))]).
PLIS_CAPUCHE = [((-6, 3), (-11, 19)), ((1, 5), (-4, 19))]   # retenu (variante A)
# Le médaillon au repos : (décalage x, hauteur sous le haut de la cape). (0, 6) jusqu'au 6 décembre au soir :
# 2 px plus bas et 1 px plus en avant qu'en mouvement.
MEDAILLON_CAPUCHE = (1, 4)
# La cape du repos décalée de tant de pixels (−1 : vers l'arrière, comme celle de la fin des animations).
DX_CAPUCHE = -1
OUVERTURE_CAPUCHE = 5   # l'ouverture en V commence sous le haut du médaillon (à 4, la tunique pointait au-dessus)


def heros_tasse(S):
    """Le corps du héros selon le tassement (corps.py) : col, tête, ourlet, bas du vêtement, largeur.
    « souffle » : le buste se soulève d'autant de pixels (respiration du repos)."""
    c = co.col(SOL)
    if capuche_portee(S):
        # sous la capuche, les épaules de la cape se resserrent (12 px au lieu de 17) : un cou fin, la cape
        # s'évase ensuite, comme sur la référence et comme dans les animations (retour de Raph, 6 décembre) ;
        # le haut de la cape descend d'un pixel : deux rangées de col visibles, comme dans les animations
        S = dict(S, larg_epaules=EPAULES_CAPUCHE, evase=EVASE_CAPUCHE, larg_bas=BAS_CAPUCHE, ouverture=OUVERTURE_CAPUCHE,
                 medaillon_pos=MEDAILLON_CAPUCHE, dx_manteau=DX_CAPUCHE, **({"plis": PLIS_CAPUCHE} if PLIS_CAPUCHE else {}))
        c_cape = c + 1
    else:
        c_cape = c
    return dict(S, hy=c - 12, epaules=(c_cape - S.get("souffle", 0), c + co.vetement()),
                bas_vetement=c + co.r(26 * co.KY), larg_bas=S["larg_bas"] * co.KX)


PEUPLE = {
    "enfant_pousses": dict(titre="Enfant", sous_titre="tête ronde à pousses", forme="pousses", cx=CX, hy=60,
                           rx=11, ry=10, yeux="G", ecart=5, y_yeux=-3, epaules=(71, 87), larg_epaules=11,
                           larg_bas=20, manteau="manteau_taupe", genou=0.6, style_jambes="triangle"),
    "enfant_goutte": dict(titre="Enfant", sous_titre="tête en goutte", forme="goutte", cx=CX, hy=63, rx=10, ry=9,
                          yeux="G", ecart=4, y_yeux=-3, epaules=(73, 88), larg_epaules=10, larg_bas=18,
                          manteau="manteau_beige", expr="curieux", ecart_jambes=3, genou=0.6,
                          style_jambes="triangle"),
    "ado_frange": dict(titre="Adolescente", sous_titre="mèche balayée", forme="frange", cx=CX, hy=46, rx=10,
                       ry=9.5, sens=1, yeux="G", ecart=4, y_yeux=-2, epaules=(57, 82), larg_epaules=11,
                       larg_bas=19, manteau="manteau_gris", jambes="dessous", expr="triste"),
    "ado_eclats": dict(titre="Adolescent", sous_titre="tête en éclats", forme="eclats", cx=CX, hy=49, rx=9.5,
                       ry=9.5, yeux="G", ecart=4, y_yeux=-2, epaules=(59, 83), larg_epaules=11, larg_bas=18,
                       manteau="manteau_pierre", expr="determine"),
    "adulte_flamme": dict(titre="Adulte", sous_titre="tête en flamme", forme="flamme", cx=CX, hy=41, rx=11, ry=10,
                          yeux="G", ecart=5, y_yeux=-2, epaules=(52, 88), larg_epaules=13, larg_bas=26,
                          pointe=4, manteau="manteau_beige", jambes="dessous"),
    "adulte_oignon": dict(titre="Adulte", sous_titre="tête en oignon, col ouvert", forme="oignon", cx=CX, hy=40,
                          rx=10, ry=9.5, yeux="G", ecart=5, y_yeux=-3, epaules=(53, 89), larg_epaules=13,
                          larg_bas=24, manteau="manteau_pierre", col="manteau_gris", col_ouvert=True,
                          jambes="dessous", expr="neutre"),
    "ancien_goutte": dict(titre="Ancien", sous_titre="goutte étirée, voûté", forme="goutte", cx=CX - 2, hy=46,
                          rx=9, ry=8.5, yeux="P", ecart=3, y_yeux=-2, epaules=(56, 92), larg_epaules=12,
                          larg_bas=26, pointe=3, voute=5, avance_tete=2, manteau="manteau_taupe",
                          expr="fatigue", baton=(-13, 3, 60, False)),
    "ancienne_tombante": dict(titre="Ancienne", sous_titre="pointe tombante", forme="tombante", cx=CX, hy=45,
                              rx=10, ry=9.5, sens=-1, yeux="P", ecart=4, y_yeux=-1, epaules=(56, 92),
                              larg_epaules=13, larg_bas=24, voute=1, manteau="manteau_gris", expr="content"),
}
ORDRE = list(PEUPLE)


def personnage(nom, a=None, expr=None, jambes=None, variante_yeux=None, marque=False):
    a = ANGLE_FACE if a is None else a
    S = HEROS if nom == "heros" else PEUPLE[nom]
    if jambes:
        S = dict(S, style_jambes=jambes)
    if variante_yeux:
        S = dict(S, variante_yeux=variante_yeux)
    if marque:
        S = dict(S, marque=True)
    return dessiner(S, a, expr)
