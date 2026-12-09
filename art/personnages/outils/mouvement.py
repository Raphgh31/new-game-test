"""Le héros en mouvement, vu de côté (il va vers la droite ; on retourne l'image pour la gauche).

Animation image par image : chaque image est une POSE écrite à la main (voir anim_heros.py),
jamais une rotation de membres ni une oscillation calculée. Ce module ne fait que la dessiner,
pixel par pixel, avec les pièces d'origine du héros :
  - la TÊTE, les pétales, les yeux et les rousseurs viennent du gabarit (orientation.tete) :
    la tête n'est jamais redessinée ni déformée, seulement placée (et ses pétales, à peine
    couchés par le vent de la course ou du saut) ;
  - le COL roulé et le médaillon sont ceux de la pose de profil ;
  - la CAPE est un contour posé à la main pour chaque image (avec ses plis et, quand elle se
    soulève, son revers), peinte comme la cape de la planche A ;
  - les JAMBES suivent le style retenu (cuisse et genou 4 px, 3 px dessous, bout à 2 px),
    articulées à la hanche et au genou ; la jambe lointaine prend un ton plus sombre.
Cellule 96 × 96, pieds en (48, 93), comme les autres sprites.
"""
import math
import numpy as np
from moteur import Toile, RAMPES
import heros as hr
import orientation as ori
import corps as co

W = H = 96
SOL = 93
CX = 48
# Le col (48, 60) et les hanches (y = 77), debout, avant le tassement du 4 décembre : ils se calculent
# désormais depuis le sol avec les facteurs de corps.py (co.col(SOL), co.hanche(SOL)), cuisse et mollet aussi.
ANGLE_TETE = 45         # en mouvement, la tête reste tournée vers nous (yeux lisibles), comme sur la référence ;
                        # 50° jusqu'au 3 décembre, puis un peu plus de face à la demande de Raph
# Le corps à 45°, comme le repos (3 décembre, demande de Raph : « passe toutes les animations à 45° »).
# La silhouette reste celle du profil (même largeur : pas de ventre) ; c'est le devant qui change, relevé au
# pixel sur la pose de repos à 45° :
#   - le pan proche de la cape est fermé jusqu'au médaillon, puis s'ouvre en V jusqu'à l'ourlet ;
#   - dans l'ouverture, la tunique ;
#   - au bord avant, le pan lointain de la cape ressort de 2 px.
VUE_45 = True
ANGLE_CORPS = 45 if VUE_45 else 90     # le col
MEDAILLON_X = 4 if VUE_45 else 6       # le médaillon, devant le col
ECART_HANCHES = 1                      # la hanche lointaine, en retrait de la proche
JAMBE_LOIN_DX = -1 if VUE_45 else 0    # à 45°, les deux jambes se voient côte à côte

RAMPES["jambe_loin"] = ("brun_cl", "taupe", "ivoire_ch_o")
RAMPES["cape_revers"] = ("brun_f", "brun_f", "brun")

# La cape de la planche A, vue de profil, relevée au pixel (coordonnées depuis le centre du col).
CAPE_REPOS = [(7, 1), (8, 12), (8, 25), (3, 25), (-3, 26), (-8, 25), (-12, 26), (-15, 25), (-13, 15),
              (-10, 5), (-8, 1)]
PLIS_REPOS = [[(-6, 4), (-9, 24)], [(1, 6), (0, 24)]]


def _r(v):
    return int(math.floor(v + 0.5))


class cellule:
    """Dessiner dans une cellule plus grande (le Sépale ouvert dépasse au-dessus de la tête) : tout le gabarit
    est décalé de (dx, dy). Les pieds passent en (CX + dx, SOL + dy). S'utilise avec « with »."""

    def __init__(self, w, h, dx, dy):
        self.v = dict(W=w, H=h, CX=48 + dx, SOL=93 + dy)      # col et hanches suivent le sol (corps.py)

    def __enter__(self):
        g = globals()
        self.avant = {k: g[k] for k in self.v}
        g.update(self.v)
        return self

    def __exit__(self, *a):
        globals().update(self.avant)


# --- Bras (nouveaux, 3 décembre : le Sépale se tient d'une main) --------------------------------------
# Jusqu'ici les bras restaient sous la cape. La main qui tient l'arme est la main LOINTAINE : son épaule est
# à l'avant (vue à 45°), le bras passe derrière la tête (jamais devant les yeux) et le poing sort devant le
# visage. Le bras proche, libre, fait contrepoids. Manche de tunique en haut, avant-bras nu, main bandée.
BRAS = (6.5, 6.0)                 # bras, avant-bras
LARG_BRAS = (3, 3)
EPAULE_LOIN = (4, 3)              # depuis le centre du col
EPAULE_PROCHE = (-4, 3)
TEINTE_LOIN = False               # le bras armé garde des tons clairs : il doit se lire
RAMPES["manche"] = ("taupe", "beige", "ivoire_ch")
RAMPES["manche_loin"] = ("brun_cl", "taupe", "beige")
RAMPES["avant_bras"] = ("taupe", "ivoire_ch_o", "ivoire_ch")
RAMPES["avant_bras_loin"] = ("brun_cl", "taupe", "ivoire_ch_o")


def bras(t, epaule, main, sens=1, loin=False, cache=None, couvre=None, poing=True):
    """Bras articulé de l'épaule à la main (coude placé seul, du côté « sens »). cache : part du haut du bras
    sous la cape (les pixels de « couvre » y sont rendus). Rend (masque, coude, main)."""
    cd = genou(epaule, main, BRAS[0], BRAS[1], sens=sens)
    avant = t.c.copy()
    m1 = membre(t, [epaule, cd], [LARG_BRAS[0]], "manche_loin" if loin and TEINTE_LOIN else "manche", bout=LARG_BRAS[0])
    m2 = membre(t, [cd, main], [LARG_BRAS[1]], "avant_bras_loin" if loin and TEINTE_LOIN else "avant_bras", bout=2)
    m = m1 | m2
    if cache and couvre is not None:
        (ax, ay), (bx, by) = epaule, cd
        lon = max(1e-6, (bx - ax) ** 2 + (by - ay) ** 2)
        yy, xx = np.mgrid[0:H, 0:W]
        u = ((xx + 0.5 - ax) * (bx - ax) + (yy + 0.5 - ay) * (by - ay)) / lon
        rend = m & couvre & (u < cache)
        t.c[rend] = avant[rend]
        m &= ~rend
    if poing:
        m |= main_bandee(t, main, loin)
    return m, cd, main


def main_bandee(t, main, loin=False):
    """Petit poing bandé, 3 × 3 aux coins rabattus."""
    x, y = _r(main[0] - 1), _r(main[1] - 1)
    o, b, l = RAMPES["bandage"]
    if loin:
        o, b, l = "pierre_cl", "ivoire_fr_o", "beige"
    lignes = [".bl", "bbb", "ob."] if not loin else [".b.", "bbo", ".o."]
    m = t.vide()
    for j, ligne in enumerate(lignes):
        for i, ch in enumerate(ligne):
            if ch != "." and 0 <= y + j < H and 0 <= x + i < W:
                t.c[y + j, x + i] = {"b": b, "l": l, "o": o}[ch]
                m[y + j, x + i] = True
    return m
CACHE_CUISSE = 0.0      # part de la cuisse cachée par la cape (0,35 jusqu'au 3 décembre ; remplacé par le pli de tunique)
# Genou levé (saut) : la tunique couvre la cuisse jusqu'à cette part (0 : cuisse nue) ; elle en prend la forme,
# avec LARGE_TUNIQUE pixel(s) de jeu, et la jambe n'en sort qu'au genou (retour de Raph, 3 décembre : « la jambe
# sort du ventre ». Essais : 50, 60, 70, 75, 80 % et au genou ; 70 % retenu, sans la cape sur la cuisse)
TUNIQUE_CUISSE = 0.7
LARGE_TUNIQUE = 0
TUNIQUE_HAUT = 4        # hauteur au-dessus de la hanche d'où part le pan tendu
# largeur des jambes en mouvement : cuisse, bas de la jambe, bout (pied). (4, 3) jusqu'au 3 décembre : un pixel
# de plus, pour approcher les jambes du repos ; le pied reste à 2 px comme au repos
LARG_JAMBE = (5, 4)
BOUT_JAMBE = 2


def genou(h, p, l1=None, l2=None, sens=1):
    """Position du genou (sens = +1 : le genou pointe vers l'avant). Cuisse et mollet : corps.py × KL."""
    l1 = co.CUISSE * co.KL if l1 is None else l1
    l2 = co.MOLLET * co.KL if l2 is None else l2
    dx, dy = p[0] - h[0], p[1] - h[1]
    d = math.hypot(dx, dy)
    if d >= l1 + l2 - 0.01:
        k = l1 / (l1 + l2)
        return (h[0] + dx * k, h[1] + dy * k)
    a = (l1 * l1 - l2 * l2 + d * d) / (2 * d)
    hh = math.sqrt(max(0.0, l1 * l1 - a * a))
    mx, my = h[0] + dx * a / d, h[1] + dy * a / d
    # perpendiculaire orientée vers l'avant (+x)
    nx, ny = -dy / d, dx / d
    if nx * sens < 0:
        nx, ny = -nx, -ny
    return (mx + nx * hh, my + ny * hh)


def membre(t, pts, larg, rampe, bout=2):
    """Jambe articulée : segments épais à largeur constante (4 px puis 3), bout resserré.

    Balayage selon l'axe principal de chaque segment : la largeur reste exacte à chaque ligne,
    sans pixels isolés. La lumière vient d'en haut à gauche (bord gauche ou haut clair, bord
    opposé dans l'ombre).
    """
    o, b, l = RAMPES[rampe]
    peint = {}
    nseg = len(pts) - 1
    for s in range(nseg):
        (ax, ay), (bx, by) = pts[s], pts[s + 1]
        w = larg[s]
        dx, dy = bx - ax, by - ay
        vertical = abs(dy) >= abs(dx)
        n = max(1, _r(max(abs(dx), abs(dy))))
        dernier = s == nseg - 1
        if vertical:
            y0, y1 = _r(min(ay, by)), _r(max(ay, by))
            for y in range(y0, y1 + (0 if dernier else 1)):
                u = (y + 0.5 - ay) / dy if dy else 0.0
                u = min(1.0, max(0.0, u))
                cx = ax + dx * u
                ww = bout if (dernier and y == (y1 - 1 if by > ay else y0)) else w
                x0 = _r(cx - ww / 2)
                for j in range(ww):
                    col = b
                    if j == ww - 1 and ww >= 2:
                        col = o
                    elif j == 0 and ww >= 3:
                        col = l
                    peint[(y, x0 + j)] = col
        else:
            x0_, x1_ = _r(min(ax, bx)), _r(max(ax, bx))
            for x in range(x0_, x1_ + (0 if dernier else 1)):
                u = (x + 0.5 - ax) / dx if dx else 0.0
                u = min(1.0, max(0.0, u))
                cy = ay + dy * u
                ww = bout if (dernier and x == (x1_ - 1 if bx > ax else x0_)) else w
                y0 = _r(cy - ww / 2)
                for j in range(ww):
                    col = b
                    if j == ww - 1 and ww >= 2:
                        col = o
                    elif j == 0 and ww >= 3:
                        col = l
                    peint[(y0 + j, x)] = col
    m = t.vide()
    for (y, x), col in peint.items():
        if 0 <= y < H and 0 <= x < W:
            t.c[y, x] = col
            m[y, x] = True
    return m


def peindre_cape(t, poly, plis, revers=None):
    m = t.poly(poly)
    # à 45°, le côté ombré est le pan lointain : le pan proche reste clair jusqu'à l'ouverture
    t.tissu(m, "cape_heros", part_ombre=0.06 if VUE_45 else 0.28)
    # liseré clair sur le haut et l'arrière (la lumière vient d'en haut à gauche)
    _, _, clair = RAMPES["cape_heros"]
    for y, x in zip(*np.nonzero(m)):
        if (x == 0 or not m[y, x - 1]) and y > 0 and m[y - 1, x] and x + 2 < W and m[y, x + 2]:
            t.c[y, x] = clair
    ombre = RAMPES["cape_heros"][0]
    for pli in plis:
        t.c[t.trait([(_r(a), _r(b)) for a, b in pli]) & m] = ombre
    if revers:
        r = t.poly(revers) & m
        t.tissu(r, "cape_revers", part_ombre=0.3, lisiere=False)
    return m


def _tourne(p, c, a):
    ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
    x, y = p[0] - c[0], p[1] - c[1]
    return (c[0] + x * ca - y * sa, c[1] + x * sa + y * ca)


# Les épaules de la cape en mouvement : pixels rentrés vers le cou (dos, devant) à la ligne des épaules,
# effacés progressivement jusqu'à EPAULE_FONDU pixels sous le col (mesures tassées). Réglés avec les épaules du
# repos (orientation.EPAULES_CAPUCHE) : même carrure au repos et en mouvement (retour de Raph du 6 décembre).
# (0, 0) avant : épaules larges et bombées. Variantes : léger (1,5, 1,5) sur 16 ; milieu (2, 2) sur 18 (retenu) ;
# trapu (2,5, 2) sur 18.
EPAULE_RENTRE = (2.0, 2.0)
EPAULE_FONDU = 18.0


# Les plis de la cape en mouvement : "deux" (jusqu'au 6 décembre) ou "un", au milieu, comme au repos. Avec deux
# plis en mouvement et un seul au repos, le passage au repos faisait « disparaître deux traits pour en faire
# apparaître un » (retour de Raph). Voir aussi orientation.PLIS_CAPUCHE (l'autre façon de les accorder).
PLIS = "deux"


def _rentre(p, cote):
    """Rapproche du cou un point du patron de la cape (cote 0 : dos, 1 : devant), d'autant plus qu'il est haut."""
    d = EPAULE_RENTRE[cote] * max(0.0, 1 - (p[1] - 1) / EPAULE_FONDU)
    return (p[0] + d if cote == 0 else p[0] - d, p[1])


def cape(leve=0.0, devant=0.0, ourlet=(0, 0), onde=0.0, gonfle=0.0, avant=(0, 0), long=0, pointes=(1, 1)):
    """Contour de la cape pour une pose (coordonnées depuis le centre du col).

    leve   : soulèvement de l'arrière, en degrés (0 = elle pend, 90 = à l'horizontale derrière) ;
    devant : soulèvement du pan avant (degrés, il part en arrière quand on court) ;
    ourlet : décalage (x, y) de la pointe arrière, pour le retard ou l'élan de l'ourlet ;
    onde   : creux (+) ou bosse (−) au milieu du bord arrière, en pixels ;
    gonfle : la cape se gonfle sous l'ourlet (le vent s'y engouffre), en pixels ;
    avant  : décalage (x, y) du bas du pan avant ;
    long   : allonge (+) ou raccourcit (−) la cape, en pixels (étirement, écrasement).
    Retourne (contour, plis, revers ou None, pan lointain ou None).
    """
    # le patron est celui d'avant le tassement : on le tasse (corps.KY) et on l'élargit (corps.KX) avant de le
    # faire pivoter ; long (étirement, écrasement) reste en pixels
    ky, kx = co.KY, co.KX
    pa, pf = _rentre((-8 * kx, 1), 0), _rentre((7 * kx, 1), 1)
    L = 24 * ky + long
    dos = [_rentre(p, 0) for p in [(-10 * kx, 5 * ky), (-13 * kx, 14 * ky + long // 2), (-15 * kx, 25 * ky + long)]]
    dos = [_tourne(p, pa, leve) for p in dos]
    # creux ou bosse du bord arrière, perpendiculaire à sa direction
    (ax, ay), (bx, by) = pa, dos[-1]
    nx, ny = (by - ay), -(bx - ax)
    n = math.hypot(nx, ny) or 1
    dos[1] = (dos[1][0] + nx / n * onde, dos[1][1] + ny / n * onde)
    dos[-1] = (dos[-1][0] + ourlet[0], dos[-1][1] + ourlet[1])
    if VUE_45:
        # le pan proche s'ouvre en V sous le médaillon ; le pan lointain borde l'avant
        av = [_rentre(p, 1) for p in [(8 * kx, 7 * ky), (3 * kx, 9 * ky), (0, 25 * ky + long)]]
        # le bord intérieur reste contre la tunique ; le bord extérieur et l'ourlet suivent l'élan du pan
        # (avant) : quand la cape file vers l'avant, on voit l'intérieur du pan lointain, sans trou
        dedans = [_tourne(_rentre(p, 1), pf, devant)
                  for p in [(8 * kx, 7 * ky), (7.5 * kx, 8 * ky), (8 * kx, 25 * ky + long)]]
        dehors = [_tourne(_rentre(p, 1), pf, devant) for p in [(2 * kx, 25 * ky + long), (9.4 * kx, 25 * ky + long),
                                                               (9.4 * kx, 8 * ky)]]
        ax = max(0, avant[0])
        dehors = [(x + ax * (y - 1) / L, y + avant[1] * (y - 1) / L) for x, y in dehors]
        loin = dedans + dehors
    else:
        av = [(8 * kx, 12 * ky), (8 * kx, 25 * ky + long)]
        loin = None
    av = [_tourne(p, pf, devant) for p in av]
    av[-1] = (av[-1][0] + avant[0], av[-1][1] + avant[1])
    # l'ourlet, de la pointe arrière au bas du pan avant, avec ses deux petites pointes
    q, f = dos[-1], av[-1]
    dx, dy = f[0] - q[0], f[1] - q[1]
    d = math.hypot(dx, dy) or 1
    hx, hy = -dy / d, dx / d          # normale de l'ourlet (vers le bas quand la cape pend)
    ourl = []
    for k, (u, creux) in enumerate([(0.13, pointes[0]), (0.3, 0), (0.52, pointes[1]), (0.75, 0)]):
        b = gonfle * math.sin(math.pi * u)
        ourl.append((q[0] + dx * u + hx * (creux + b), q[1] + dy * u + hy * (creux + b)))
    contour = [pf] + av + ourl[::-1] + [q] + dos[::-1][1:] + [pa]
    # deux plis qui descendent du col vers l'ourlet
    if PLIS == "un":
        # un seul pli, au milieu du pan, comme au repos (retour de Raph, 6 décembre au soir)
        plis = [[(-4 * kx, 7 * ky), ourl[2]]]
    else:
        plis = [[(-6 * kx, 4 * ky), ourl[1]], [(1 * kx, 6 * ky), ourl[3]]]
    revers = None
    if leve > 22:
        # la cape se soulève : on voit l'envers, sombre, le long de l'ourlet
        e = min(2.5, 0.5 + leve / 30)
        bord = [q] + ourl + [f]
        dedans = [(x - hx * e, y - hy * e) for x, y in bord]
        revers = bord + dedans[::-1]
    return contour, plis, revers, loin


# Le bas de l'accroupi (8 décembre, retour de Raph : « on a un peu l'impression que le personnage est coupé ; rajoute
# une dernière rangée ou un dernier truc »). Variantes : "plat" (le bas tout droit, version du 8 au matin), "arrondi"
# (les coins du tissu posé s'arrondissent), "pied" (le bout du pied avant dépasse de l'ourlet, 2 px), "pied_arrondi",
# "gros_pied" (retenu : 3 px au sol et 2 au-dessus), "gros_pied_arrondi".
BAS_ACCROUPI = "gros_pied"


def _bas_accroupi(t, sol):
    xs = [x for x in range(t.w) if t.c[sol, x] is not None]
    if not xs:
        return
    if "arrondi" in BAS_ACCROUPI:
        # chaque coin du bas recule d'un pixel : le tissu se pose, il n'est pas tranché
        t.c[sol, xs[0]] = None
        t.c[sol, xs[-1]] = None
    if "pied" in BAS_ACCROUPI:
        # le bout du pied avant sort de l'ourlet, posé au sol, du côté où il regarde
        xr = xs[-1] + (0 if "arrondi" in BAS_ACCROUPI else 1)
        if "gros" in BAS_ACCROUPI:      # 3 px au sol, 2 au-dessus : un vrai bout de pied
            for dx, c in enumerate(("ivoire_ch_o", "ivoire_ch", "ivoire_ch")):
                t.c[sol, xr + dx] = c
            for dx, c in enumerate(("ivoire_ch_o", "ivoire_ch")):
                if t.c[sol - 1, xr + dx] is None:
                    t.c[sol - 1, xr + dx] = c
        else:
            t.c[sol, xr] = "ivoire_ch_o"
            t.c[sol, xr + 1] = "ivoire_ch"


def dessiner(P):
    """Dessine une pose. Toutes les mesures sont des entiers de pixel (pas de demi-pixel).

    Une pose qui porte « vue » n'est pas de profil : c'est la pose complète d'orientation.py (repos à 45°),
    avec la tête tournée (a_tete), haussée ou baissée (dy_tete, dx_tete), les yeux plus haut ou plus bas
    (y_yeux), une expression (expr) et le buste soulevé par la respiration (epaules).
    """
    if "vue" in P:
        v = dict(P["vue"])
        a, a_tete, expr = v.pop("a", 45), v.pop("a_tete", None), v.pop("expr", None)
        v.setdefault("style_jambes", "repos_jeu")
        return ori.dessiner(dict(ori.HEROS, **v), a, expr, a_tete=a_tete)
    t = Toile(W, H)
    if P.get("arme_au_sol") and P.get("bras"):
        # la main armée garde sa hauteur au-dessus du sol quand le corps est tassé (parade : la corolle ne passe
        # pas sous le sol) ; ailleurs, les mains suivent le col
        mx, my = P["bras"]["main"]
        P = dict(P, bras=dict(P["bras"], main=(mx, my - (co.col(SOL) - (SOL - co.HANCHE - co.BUSTE)))))
    x0, bob = P.get("x", 0), P.get("bob", 0)
    hx, hy = CX + x0, co.hanche(SOL) + bob + P.get("hanche_dy", 0)
    nx = CX + x0 + P.get("penche", 0)
    ny = co.col(SOL) + bob + P.get("cou_dy", 0)
    kl = co.KL

    # jambes : la lointaine d'abord, un ton plus sombre. Genou levé (saut) : la jambe proche passe
    # devant la cape, qu'elle soulève, et se dessine après elle.
    jambe_devant = P.get("jambe_devant", False)

    def jambe(k, rampe, dxh):
        fx, fy = P["pieds"][k]
        lat = JAMBE_LOIN_DX if k == 0 else 0
        dxh += lat
        # le pied se lève moins haut avec des jambes plus courtes ; il ne recule ni n'avance (pas de glissade)
        kf = co.KF_COURSE if P.get("foulee") == "course" else co.KF
        pied = (CX + x0 + co.r(fx * kf) + lat, SOL + fy * kl)
        hanche = (hx + dxh, hy)
        g = P.get("genoux", [None, None])[k]
        if g is None:
            g = genou(hanche, pied, sens=P.get("sens_genou", [1, 1])[k])
        else:
            # genou imposé (écrit pour les jambes d'avant le tassement) : même direction depuis la hanche,
            # cuisse raccourcie
            h0 = (hanche[0], hy - (co.hanche(SOL) - (SOL - co.HANCHE)))
            g0 = (CX + x0 + g[0] + lat, SOL + g[1])
            g = (hanche[0] + (g0[0] - h0[0]) * kl, hanche[1] + (g0[1] - h0[1]) * kl)
        jambe.pts = (hanche, g)
        return membre(t, [hanche, g, (pied[0], pied[1] + 0.5)], list(P.get("larg_jambe", LARG_JAMBE)), rampe,
                      bout=BOUT_JAMBE)

    # le Sépale, quand il passe derrière tout le corps (porté en bâton, côté lointain)
    S_ = P.get("sepale")
    if S_ and S_.get("plan") == "fond":
        _sepale(t, P, nx, ny)
    # le bras libre, quand il passe derrière (contrepoids lancé vers l'arrière, sous la cape)
    if P.get("bras_libre") and P["bras_libre"].get("plan") == "fond":
        _bras(t, P["bras_libre"], nx, ny, proche=True)

    jambe(0, "jambe_loin", -ECART_HANCHES)
    if not jambe_devant:
        jambe(1, "jambe", 1)

    # incline : le buste penche, le col en avant et le bas du vêtement resté au-dessus des hanches
    inc = P.get("incline", 0)

    def rel(pts):
        # points déjà tassés (corps.KY) : le bas du vêtement (VETEMENT·KY) reste au-dessus des hanches
        return [(nx + a - inc * b / (co.VETEMENT * co.KY), ny + b) for a, b in pts]

    # tunique claire sous la cape, visible à l'avant et sous l'ourlet
    # le buste, en tunique claire : on le voit à l'avant, sous l'ourlet, et dès que la cape se soulève
    tun = P.get("tunique", [(-3, 3), (5, 3), (8, 9), (9, 23), (6, 25), (1, 24), (-4, 23), (-5, 10)])
    tun = [(a * co.KX, b * co.KY) for a, b in tun]
    tun = [_rentre(p, 0 if p[0] < 0 else 1) for p in tun]     # la tunique suit les épaules de la cape
    mt = t.poly(rel(tun))
    t.tissu(mt, "tunique", part_ombre=0.35, lisiere=False)
    # la cape
    contour, plis, revers, loin = cape(**P.get("cape", {}))
    if loin:
        # le pan lointain, sous le pan proche ; la tunique ne dépasse jamais son bord (pas de ventre)
        mp = t.poly(rel(loin))
        for y in range(H):
            xs = np.nonzero(mp[y])[0]
            if len(xs):
                t.c[y, xs.max() + 1:][mt[y, xs.max() + 1:]] = None
        t.c[mp] = RAMPES["cape_heros"][0]
    peindre_cape(t, rel(contour), [rel(p) for p in plis], rel(revers) if revers else None)
    pan_proche = t.poly(rel(contour))
    if jambe_devant:
        avant = t.occ.copy()
        tissu = t.c.copy()
        m = jambe(1, "jambe", 1)
        # le haut de la cuisse reste sous le pan avant de la cape : la jambe sort du tissu au lieu
        # d'être plaquée dessus (retour de Raph, 3 décembre : « on voit un peu trop la cuisse »)
        (ax, ay), (bx, by) = jambe.pts
        lon = max(1e-6, (bx - ax) ** 2 + (by - ay) ** 2)
        yy, xx = np.mgrid[0:H, 0:W]
        u = ((xx + 0.5 - ax) * (bx - ax) + (yy + 0.5 - ay) * (by - ay)) / lon
        cache = m & avant & (u < P.get("cache_cuisse", CACHE_CUISSE))
        t.c[cache] = tissu[cache]
        m = m & ~cache
        f = P.get("tunique_cuisse", TUNIQUE_CUISSE)
        drape = None
        if f > 0:
            # la tunique tombe sur la cuisse levée et en prend la forme : la jambe n'en sort qu'au genou.
            # Le pan tendu part de la tunique, au-dessus de la hanche, sans trait qui l'en sépare.
            d = math.hypot(bx - ax, by - ay) or 1.0
            ux, uy = (bx - ax) / d, (by - ay) / d
            nxp, nyp = -uy, ux                      # normale
            if nyp < 0:
                nxp, nyp = -nxp, -nyp               # vers le bas
            demi = (LARG_JAMBE[0] + LARGE_TUNIQUE) / 2
            gx, gy = ax + (bx - ax) * f, ay + (by - ay) * f
            poly = [(ax - 1, ay - TUNIQUE_HAUT), (gx - nxp * demi, gy - nyp * demi),
                    (gx + nxp * demi, gy + nyp * demi), (ax - 1, ay + demi)]
            drape = t.poly(poly) | (m & (u < f))
            # la tunique est sous la cape : le pan proche reste entier devant elle (retour de Raph : « la
            # cape ne doit pas être trouée par la jambe »)
            drape &= ~pan_proche
            rend = m & pan_proche & (u < f)
            t.c[rend] = tissu[rend]
            m &= ~rend
            ombre = np.zeros_like(drape)
            ombre[:-1, :] = drape[:-1, :] & ~drape[1:, :]          # bas du pli, dans l'ombre
            bord = np.zeros_like(drape)                            # ourlet, au genou
            bord[:, :-1] |= drape[:, :-1] & m[:, 1:] & ~drape[:, 1:]
            t.c[drape] = "beige"
            t.c[drape & (ombre | bord)] = "taupe"
            m = m | drape
        # un trait sombre détache la jambe du tissu qu'elle recouvre
        z = np.zeros_like(m)
        z[1:, :] |= m[:-1, :]
        z[:-1, :] |= m[1:, :]
        z[:, 1:] |= m[:, :-1]
        z[:, :-1] |= m[:, 1:]
        sep = z & ~m & avant & ~cache
        if drape is not None:
            sep &= ~pan_proche
            # pas de trait entre la tunique et le pan tendu sur la cuisse : c'est le même tissu
            sep &= ~(mt & ~np.isin(t.c.astype(object), ["brun", "brun_f", "brun_cl"]))
        t.c[sep] = "contour"
    # le col roulé et le médaillon (pièces de la pose de profil)
    S = dict(ori.HEROS, cx=nx, epaules=(ny, ny + co.vetement()))
    # avec la capuche portée, le col fin (orientation.col_fin)
    tdy_capuche = 0
    if ori.capuche_portee(S):
        # le cou ne montre jamais plus de COU_MAX rangées : sinon la capuche descend d'autant
        tdy = P.get("tete", (0, 0))[1]
        tdy_capuche = ori.baisse_capuche(t, nx, ori.cp.bas(ny - 12 + tdy))
        ori.col_fin(t, dict(S, bas_capuche=ori.cp.bas(ny - 12 + tdy) + tdy_capuche), ori.Vue(ANGLE_CORPS))
    else:
        ori.col(t, S, ori.Vue(ANGLE_CORPS))
    if P.get("medaillon", True):
        mx, my = P.get("medaillon_pos", (MEDAILLON_X, 6))
        my = co.r(my * co.KY)
        hr.medaillon(t, _r(nx + mx - inc * my / (co.VETEMENT * co.KY)), ny + my)
    # le bras armé (lointain) et le Sépale : derrière la tête, sauf quand l'arme est tenue devant (parade)
    if S_ and S_.get("plan", "milieu") == "milieu":
        _sepale(t, P, nx, ny)
    if P.get("bras"):
        _bras(t, P["bras"], nx, ny, proche=False, couvre=pan_proche)
    if P.get("bras_libre") and P["bras_libre"].get("plan", "milieu") == "milieu":
        _bras(t, P["bras_libre"], nx, ny, proche=True, couvre=pan_proche)
    # la tête, telle quelle, posée sur le col
    tdx, tdy = P.get("tete", (0, 0))
    thx, thy = nx + 1 + tdx, ny - 12 + tdy + tdy_capuche
    S = dict(ori.HEROS, expr=P.get("expr", "neutre"), vent_petales=P.get("vent", (0, 0)), capuche=P.get("capuche", (0, 0)))
    if not ori.capuche_portee(S):
        t.remplir(t.trait([(nx - 1, ny - 2), (nx + 1, ny - 2)]), "brun_f")     # le cou (sans la capuche)
    ori.tete(t, S, ori.Vue(P.get("angle_tete", ANGLE_TETE)), thx, thy)
    if S_ and S_.get("plan") == "devant":
        _sepale(t, P, nx, ny)
        if P.get("bras"):
            main_bandee(t, _main(P["bras"], nx, ny), False)
    if P.get("bras_libre") and P["bras_libre"].get("plan") == "devant":
        _bras(t, P["bras_libre"], nx, ny, proche=True)
    if P.get("au_sol"):
        # le tissu posé au sol (accroupi) : rien ne passe sous la rangée du sol, et le contour ferme le bas comme
        # sous les pieds debout (retour de Raph : « on a l'impression qu'il est coupé en bas »)
        sol = SOL - P.get("dy", 0)
        t.c[sol + 1:] = None
        t.sans_contour[sol + 1:] = False
        for dx, dy_, c in P.get("orteils", []):      # le bout d'un pied qui dépasse sous l'ourlet
            t.c[sol - dy_, 48 + dx] = c
        _bas_accroupi(t, sol)
    t.contour()
    for fx in P.get("effets", []):
        _effet(t, fx, nx, ny, P)
    decaler(t, P.get("dy", 0))
    return t


def decaler(t, dy):
    """Décale tout le dessin de dy pixels entiers (négatif : vers le haut). Accroupi (8 décembre, retour de Raph :
    « un pixel trop enfoncé dans le sol, relève-le d'un pixel »)."""
    if not dy:
        return t
    import numpy as np
    for nom in ("c", "sans_contour"):
        a = getattr(t, nom)
        b = np.full_like(a, None if nom == "c" else False)
        if dy < 0:
            b[:dy] = a[-dy:]
        else:
            b[dy:] = a[:-dy]
        setattr(t, nom, b)
    return t


def _main(B, nx, ny):
    return (nx + B["main"][0], ny + B["main"][1])


def _bras(t, B, nx, ny, proche, couvre=None):
    if B.get("seul_poing"):
        # le bras reste sous la cape : on ne voit que la main bandée qui en retient le bord (sur le buste
        # tassé, plus haut d'autant)
        mx, my = B["main"]
        return main_bandee(t, (nx + mx, ny + (co.r(my * co.KY) if my > 0 else my)), False)
    ep = EPAULE_PROCHE if proche else EPAULE_LOIN
    ep = B.get("epaule", ep)
    return bras(t, (nx + ep[0], ny + ep[1]), _main(B, nx, ny), sens=B.get("coude", 1), loin=not proche,
                cache=B.get("cache", 0.45), couvre=couvre, poing=B.get("poing", True))


def _sepale(t, P, nx, ny):
    """Le Sépale dans la main lointaine (ou à l'endroit donné par « prise » quand aucun bras ne le tient)."""
    import sepale as sp
    S_ = dict(P["sepale"])
    S_.pop("plan", None)
    prise = S_.pop("prise", None)
    if prise is None:
        g = _main(P["bras"], nx, ny)
        dg = S_.pop("glisse", 1.0)    # la main tient la poignée un peu au-dessus du pommeau
        a = math.radians(S_.get("angle", 0))
        prise = (g[0] - math.sin(a) * dg, g[1] + math.cos(a) * dg)
    else:
        prise = (nx + prise[0], ny + prise[1])
    sp.dessiner(t, prise, sp.etat(**S_))


def pointe(P, nx, ny):
    """La pointe de l'aiguille du Sépale tenu (x, y) et la direction du coup (ux, uy)."""
    import sepale as sp
    S_ = P["sepale"]
    a = math.radians(S_.get("angle", 0))
    u = (math.sin(a), -math.cos(a))
    g = _main(P["bras"], nx, ny)
    dg = S_.get("glisse", 1.0)
    lon = (sp.MOYEU + S_.get("allonge", 0) + sp.POINTE - dg) * math.cos(math.radians(S_.get("dessous", 0)))
    return (g[0] + u[0] * lon, g[1] + u[1] * lon), u


# Le balayage (6 décembre) : vu de profil, un coup horizontal fait décrire à la pointe une ellipse aplatie autour
# de la main (en avant de lui, elle passe devant le corps, plus bas ; derrière, plus haut). APLAT : hauteur / largeur.
APLAT = 0.22


def balai(theta, allonge=0.0):
    """Angle et « dessous » du Sépale dont la pointe est à theta (degrés) sur l'ellipse du balayage :
    0 devant, 90 vers nous (plus bas), 180 derrière, 270 loin de nous (plus haut)."""
    import sepale as sp
    L = sp.MOYEU + allonge + sp.POINTE - 1.0
    th = math.radians(theta)
    x, y = L * math.cos(th), L * APLAT * math.sin(th)
    lon = max(1.0, math.hypot(x, y))
    return dict(angle=math.degrees(math.atan2(x, -y)), dessous=math.degrees(math.acos(min(1.0, lon / L))),
                allonge=allonge)


def _bande(t, T, u, recul, avance, largeur, couleurs, sous=False):
    """Peint une bande le long de la droite (T, u), de T - recul·u à T + avance·u. largeur(s) donne la
    demi-largeur à l'abscisse s (0 : queue, 1 : tête) ; couleurs : du cœur vers le bord. sous : seulement là
    où rien n'est peint (la bande passe derrière le héros et l'arme)."""
    yy, xx = np.mgrid[0:t.h, 0:t.w]
    dx, dy = xx - T[0], yy - T[1]
    le_long = dx * u[0] + dy * u[1]
    travers = np.abs(-dx * u[1] + dy * u[0])
    sv = (le_long + recul) / (recul + avance)
    dedans = (sv >= 0) & (sv <= 1)
    hw = np.where(dedans, largeur(np.clip(sv, 0, 1)), -1.0)
    n = len(couleurs)
    for k in range(n - 1, -1, -1):
        m = dedans & (travers <= hw * (k + 1) / n + 0.35)
        if sous:
            m &= ~t.occ
        t.c[m] = couleurs[k]


def _arc(t, fx, nx, ny, P):
    """("arc", theta0, theta1, épaisseur) : la traînée du balayage, un croissant le long de l'ellipse de la pointe
    (voir balai), de theta0 (la queue, effilée) à theta1 (la tête, la plus épaisse, là où est l'arme). Le croissant
    s'épaissit vers l'intérieur ; la partie qui passe derrière lui (loin de nous) ne se peint que dans le vide."""
    import sepale as sp
    th0, th1, ep = fx[1], fx[2], fx[3]
    S_ = P["sepale"]
    g = _main(P["bras"], nx, ny)
    L = sp.MOYEU + S_.get("allonge", 0) + sp.POINTE - 1.0
    n = max(8, int(abs(th1 - th0) * L / 40))
    occ = t.occ.copy()
    for i in range(n + 1):
        f = i / n
        th = math.radians(th0 + (th1 - th0) * f)
        w = ep * min(1.0, f / 0.6) ** 0.9 if f < 0.97 else ep * 0.6
        derriere = math.sin(th) < -0.05
        for k in range(int(w) + 1):
            # vers l'intérieur, d'un pixel d'écran par pas (l'ellipse aplatie gardait un trait d'un pixel en bas)
            x, y = _r(g[0] + (L - k) * math.cos(th)), _r(g[1] + max(0.0, L * APLAT - k) * math.sin(th))
            if not (0 <= x < t.w and 0 <= y < t.h) or (derriere and occ[y, x]):
                continue
            q = k / max(1.0, w)
            t.c[y, x] = "creme" if q < 0.34 else "reflet" if q < 0.7 else "ivoire_fr"


def _effet(t, fx, nx, ny, P=None):
    """Effets discrets, peints dans la palette : éclats, traits de vent, étincelle ; et ceux du coup, ancrés
    sur la pointe de l'aiguille (recherche du 3 décembre, docs/sepale-mecanique.md) :
    ("traine", longueur, largeur) : la traînée du coup, effilée vers l'arrière, au cœur crème, image d'extension ;
    ("eclat", rayon) : l'étoile à quatre branches de la pointe, image tenue ;
    ("sillage", longueur, pas) : des tirets qui se dissipent derrière la pointe ;
    ("lueur", rayon) : l'aiguille brille pendant l'anticipation ;
    ("anneau", rayon) : l'onde du coup fort, en pointillé autour de la pointe."""
    sorte = fx[0]
    if sorte == "arc":
        _arc(t, fx, nx, ny, P)
        return
    if sorte in ("traine", "eclat", "sillage", "lueur", "anneau"):
        T, u = pointe(P, nx, ny)
        v = (-u[1], u[0])

        def px(x, y, c, sous=False):
            x, y = _r(x), _r(y)
            if 0 <= x < t.w and 0 <= y < t.h and not (sous and t.occ[y, x]):
                t.c[y, x] = c
        if sorte == "traine":
            lon, lar = fx[1], fx[2]
            # large derrière la pointe, effilée vers la queue ; la tête dépasse un peu la pointe (elle mène)
            # par-dessus l'arme (une seule image, ~30 ms : l'œil lit le mouvement, pas l'objet)
            tete = 4.0 / (lon + 4)

            def largeur(sv):
                corps = lar * np.minimum(1.0, sv / 0.75) ** 1.3
                return np.where(sv > 1 - tete, corps * (1 - sv) / tete, corps)
            _bande(t, T, u, lon, 4, largeur, ["creme", "reflet", "ivoire_fr"])
        elif sorte == "eclat":
            ray = fx[1]
            c = (T[0] + u[0] * 2, T[1] + u[1] * 2)
            px(*c, "creme")
            for a, b in (u, v):                          # un cœur de 3 × 3 plein
                px(c[0] + a, c[1] + b, "creme")
                px(c[0] - a, c[1] - b, "creme")
            for k in range(1, ray + 1):
                col = "creme" if k <= ray // 2 else "reflet" if k < ray else "ivoire_fr"
                for a, b in (u, v):
                    lk = k if (a, b) == u else max(1, round(k * 0.7))   # branches plus longues dans l'axe du coup
                    px(c[0] + a * lk, c[1] + b * lk, col)
                    px(c[0] - a * lk, c[1] - b * lk, col)
            if ray >= 3:
                d = max(1, ray // 2)
                for sx, sy in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
                    px(c[0] + (u[0] * sx + v[0] * sy) * d * 0.75, c[1] + (u[1] * sx + v[1] * sy) * d * 0.75, "reflet")
        elif sorte == "sillage":
            lon, pas = fx[1], fx[2]
            for dec, off in ((0, -3), (pas // 2, 3)):
                k = 4 + dec
                while k < lon:
                    for j in range(3):
                        px(T[0] - u[0] * (k + j) + v[0] * off, T[1] - u[1] * (k + j) + v[1] * off, "ivoire_fr", sous=True)
                    k += pas
        elif sorte == "lueur":
            ray = fx[1]
            px(*T, "creme")
            for k in range(1, ray + 1):
                for a, b in (u, v):
                    px(T[0] + a * k, T[1] + b * k, "reflet")
                    px(T[0] - a * k, T[1] - b * k, "reflet")
        elif sorte == "anneau":
            ray = fx[1]
            c = (T[0] + u[0] * 2, T[1] + u[1] * 2)
            for i in range(0, 360, 30):
                a = math.radians(i)
                px(c[0] + math.cos(a) * ray, c[1] + math.sin(a) * ray, "ivoire_fr", sous=True)
        return
    if sorte == "onde":
        # ("onde", rayon, épaisseur, pointillé) : l'onde de choc au sol, autour de la pointe plantée : la moitié haute
        # d'une ellipse très aplatie (le sol la coupe), crème au bord, plus claire dedans ; en pointillé quand elle
        # se dissipe
        T, _ = pointe(P, nx, ny)
        rx, ep, pt = fx[1], fx[2], (fx[3] if len(fx) > 3 else False)
        ry = max(2.0, rx * 0.28)
        sol = T[1]                                   # la pointe est sur le sol (posée ou plantée)
        for k in range(ep):
            a_, b_ = rx - k, ry - k * 0.5
            if a_ <= 1:
                break
            n = int(a_ * 3)
            for i in range(n + 1):
                th = math.pi * i / n
                if pt and (i // 2) % 2:
                    continue
                x, y = _r(T[0] + a_ * math.cos(th)), _r(sol - b_ * math.sin(th))
                if 0 <= x < W and 0 <= y < H and t.c[y, x] is None:
                    t.c[y, x] = "creme" if k == 0 else "reflet" if k == 1 else "ivoire_fr"
        return
    if sorte == "vitesse":
        # ("vitesse", décalage[, biais]) : traits de vitesse au-dessus de lui pendant le piqué (dans le vide), dans la
        # pente du piqué : biais en degrés depuis la verticale (7 décembre : la plongeante en diagonale)
        dec = fx[1]
        tb = math.tan(math.radians(fx[2])) if len(fx) > 2 else 0.0
        for dx, l, dy in ((-11, 9, 0), (-5, 6, 7), (7, 8, 3), (13, 5, 9), (2, 7, 12)):
            y0 = ny - 34 - dy + dec * 3
            for j in range(l):
                yy = y0 - j
                x, y = _r(nx + dx - (ny - 20 - yy) * tb), _r(yy)
                if 0 <= x < W and 0 <= y < H and t.c[y, x] is None:
                    t.c[y, x] = "ivoire_fr" if j > l // 2 else "reflet"
        return
    if sorte == "debris":
        # ("debris", étape) : quelques éclats de sol projetés de part et d'autre de la pointe, en cloche
        T, _ = pointe(P, nx, ny)
        et = fx[1]
        sol = T[1] - 1
        for cote, vx, vy, c in ((-1, 5, 7, "pierre_cl"), (1, 6, 6, "taupe"), (-1, 9, 4, "taupe"), (1, 10, 5, "pierre_cl"),
                                (1, 3, 9, "gris_doux")):
            tt = 0.6 + et * 0.7
            x, y = _r(T[0] + cote * vx * tt * 1.4), _r(sol - vy * tt + 3.0 * tt * tt)
            for xx, yy in ((x, y), (x + cote, y)) if et == 0 else ((x, y),):
                if 0 <= xx < W and 0 <= yy < H and t.c[yy, xx] is None:
                    t.c[yy, xx] = c
        return
    if sorte == "poussiere":
        # ("poussiere", rayon, étape) : la poussière soulevée là où la pointe frappe le sol, deux petits nuages
        # qui s'écartent (étape 0 : l'impact, serrés et clairs ; 1 : plus loin, plus hauts, plus clairsemés)
        T, _ = pointe(P, nx, ny)
        ray, et = fx[1], fx[2] if len(fx) > 2 else 0
        sol = SOL - 1
        for cote in (-1, 1):
            for i in range(ray):
                cx = T[0] + cote * (3 + i * (2.4 + et * 1.2))
                cy = sol - 1 - (i // 2) - et * (1 + i // 2)
                rr = (2.2 if i < 2 else 1.6) if not et else (1.8 if i < 2 else 1.2)
                if et and i % 2:
                    continue
                for yy in range(int(cy - rr), int(cy + rr) + 1):
                    for xx in range(int(cx - rr), int(cx + rr) + 1):
                        if (xx - cx) ** 2 + (yy - cy) ** 2 <= rr * rr + 0.3 and 0 <= xx < W and 0 <= yy < H \
                                and t.c[yy, xx] is None:
                            t.c[yy, xx] = "ivoire_fr" if (yy < cy or et) else "pierre_cl"
        return
    if sorte == "pixels":
        for x, y, c in fx[1]:
            x, y = _r(nx + x), _r(ny + y)
            if 0 <= x < W and 0 <= y < H:
                t.c[y, x] = c
    elif sorte == "trait":
        m = t.trait([(nx + a, ny + b) for a, b in fx[1]])
        t.c[m & ~t.occ] = fx[2]
