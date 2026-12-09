"""Le Sépale mécanique : l'arme du héros (fleur mécanique repliable, nervures d'aile d'insecte).

Un vrai mécanisme, pas un dessin qu'on fait tourner : une hampe, un moyeu de laiton où pivotent
n nervures, une membrane (pétale) portée par chaque nervure, un curseur et des entretoises,
un fermoir qui tient les pétales repliés. Chaque image est calculée en 3D (petites mesures en
pixels du jeu), projetée à plat puis peinte au pixel dans la palette fermée : aucune rotation
d'image, aucun lissage. Chaque nervure a son propre angle d'ouverture : c'est ce décalage qui
donne vie au mécanisme (elles ne s'ouvrent pas toutes ensemble).

Repère : x vers la droite, y vers le bas (écran), z vers nous.
La hampe part de la main (point de prise G) vers la pointe ; « angle » = sa direction à l'écran
(0° : vers le haut, 90° : vers l'avant, à droite). « dessous » incline le haut de l'arme loin de
nous : on voit l'intérieur de la corolle (planage, arme au-dessus de la tête).

Fermé, les pétales retombent le long de la hampe vers la main (comme un bouton de fleur tenu à
l'envers) et le fermoir les tient ; ouvert, ils s'écartent autour du moyeu et forment une corolle
concave vers la main : elle prend l'air par-dessous (planage) ou reçoit les coups (parade).
"""
import math
import numpy as np
from moteur import Toile, RAMPES

# --- Matières (rampes : ombre, base, lumière) --------------------------------------------------
RAMPES["sep_membrane"] = ("ivoire_ch_o", "ivoire_ch", "creme")     # dessus des pétales, chaud
RAMPES["sep_doublure"] = ("gris_doux", "reflet", "creme")          # dessous froid : la doublure qui renvoie la lumière
RAMPES["sep_dessous"] = ("ivoire_ch_o", "ivoire_ch", "creme")     # dessous : la membrane, éclairée par transparence
RAMPES["sep_dessous_mat"] = ("taupe", "beige", "ivoire_ch")      # (essai du 3 décembre : dessous beige, trop terne)
RAMPES["sep_plaque"] = ("anthracite", "ardoise", "pierre")         # plaques rigides (élytres)
RAMPES["sep_plaque_dessous"] = ("anthracite", "ardoise", "pierre")
RAMPES["sep_sepale"] = ("brun_cl", "taupe", "beige")               # sépales extérieurs, cuir de fleur sèche
RAMPES["sep_sepale_dessous"] = ("brun", "brun_cl", "taupe")
RAMPES["sep_bois"] = ("contour", "brun_f", "brun")
RAMPES["sep_metal"] = ("ardoise", "pierre", "pierre_cl")
RAMPES["sep_pointe"] = ("pierre", "pierre_cl", "reflet")

LUMIERE = np.array([-0.45, -0.75, 0.55])
LUMIERE = LUMIERE / np.linalg.norm(LUMIERE)
SEUIL_OMBRE = 0.0       # sous ce seuil, la moitié de pétale passe dans l'ombre (0,15 au premier essai : trop rayé)

# --- Mesures communes (pixels du jeu) ----------------------------------------------------------
MANCHE = (-3, 7)        # la poignée, de part et d'autre de la main (u le long de la hampe)
MOYEU = 28              # moyeu de laiton : pivot des nervures, à 24 px de la main
POINTE = 13             # aiguille au-delà du moyeu
NERVURE = 24            # longueur d'une nervure
FERME = (14, -22)       # fermé : angle de départ des nervures, puis courbure (elles rentrent contre la hampe)

# --- Les trois pistes -------------------------------------------------------------------------
# Chaque couronne : n nervures, forme du pétale (largeur : recouvrement, bout : 0 arrondi … 1 pointu),
# matières dessus / dessous, couleur de la nervure, veines secondaires, base dorée.
VARIANTES = {
    "A": dict(
        nom="Corolle",
        note="sept pétales larges qui se recouvrent, base dorée comme les racines des pétales du héros",
        couronnes=[dict(n=7, long=1.0, recouvre=1.12, bout=0.75, creux=0.18, ouvert=72, courbe=-52, retrousse=84,
                        dessus="sep_membrane", dessous="sep_dessous", nervure="brun_f", nervure_dessous="brun_cl",
                        veines=2, cellules=False, base_or=0.22)],
        fermoir=True),
    "B": dict(
        nom="Élytre",
        note="trois plaques rigides et sombres alternent avec trois ailes claires ; fermé, les plaques font un fourreau",
        couronnes=[dict(n=3, long=1.1, recouvre=0.62, bout=1.0, creux=0.05, ouvert=66, courbe=-42, retrousse=38, decal=60,
                        dessus="sep_plaque", dessous="sep_plaque_dessous", nervure="or", nervure_dessous="brun_cl",
                        veines=0, cellules=False, base_or=0.0, rigide=True, devant=True),
                   dict(n=3, long=0.92, recouvre=1.75, bout=0.6, creux=0.22, ouvert=72, courbe=-50, retrousse=52,
                        dessus="sep_doublure", dessous="sep_doublure", nervure="ardoise", nervure_dessous="pierre",
                        veines=2, cellules=True, base_or=0.0)],
        fermoir=False),
    "C": dict(
        nom="Double couronne",
        note="six sépales effilés à l'extérieur, six pétales ronds à l'intérieur, décalés : la fleur en deux étages",
        couronnes=[dict(n=6, long=0.78, recouvre=1.15, bout=0.45, creux=0.25, ouvert=56, courbe=-34, retrousse=60, decal=30,
                        dessus="sep_membrane", dessous="sep_dessous", nervure="brun_f", nervure_dessous="brun_cl",
                        veines=1, cellules=False, base_or=0.3),
                   dict(n=6, long=1.08, recouvre=0.78, bout=0.95, creux=0.05, ouvert=78, courbe=-52, retrousse=74,
                        dessus="sep_sepale", dessous="sep_sepale_dessous", nervure="brun_f", nervure_dessous="brun",
                        veines=0, cellules=False, base_or=0.0, rigide=True)],
        fermoir=True),
}
VARIANTE = "A"


def _norm(v):
    n = np.linalg.norm(v)
    return v / n if n else v


def _base(angle, dessous):
    """Axe de la hampe d et deux directions perpendiculaires (r et t font le tour du moyeu)."""
    a, b = math.radians(angle), math.radians(dessous)
    d = np.array([math.sin(a) * math.cos(b), -math.cos(a) * math.cos(b), -math.sin(b)])
    e1 = _norm(np.cross(d, [0.0, 0.0, 1.0]))
    if not np.any(e1):
        e1 = np.array([1.0, 0.0, 0.0])
    e2 = np.cross(d, e1)
    return d, e1, e2


def _tourne(v, axe, ang):
    """Rotation de v autour de l'axe (Rodrigues)."""
    c, s = math.cos(ang), math.sin(ang)
    return v * c + np.cross(axe, v) * s + axe * np.dot(axe, v) * (1 - c)


def etat(ouverture=0.0, **k):
    """Un état du mécanisme. ouverture : 0 fermé … 1 ouvert ; une liste = une valeur par nervure
    (le décalage entre nervures). Autres clés : allonge (px : la hampe télescopique sort ses segments),
    angle, dessous, gonfle (l'air creuse les pétales),
    bouts (degrés en plus au bout de chaque pétale : flottement), fermoir (0 verrouillé … 1 descendu
    contre la main), curseur (0 bas … 1 haut), flexion (degrés : les nervures ploient sous la charge),
    lumiere (degrés : la lumière tourne avec l'arme dans le plan de l'image ; pour que le vol montre le
    même parapluie que la parade, pivoté), taille (échelle de la corolle ouverte : les nervures sont télescopiques comme la hampe, elles s'allongent
    en s'ouvrant ; fermé, l'arme garde sa longueur)."""
    e = dict(ouverture=ouverture, angle=0.0, dessous=0.0, gonfle=0.0, bouts=None, fermoir=None, curseur=None,
             flexion=0.0, tour=0.0, allonge=0.0, taille=1.0, lumiere=0.0)
    e.update(k)
    return e


def _lisse(a, b, x):
    x = min(1.0, max(0.0, (x - a) / (b - a)))
    return x * x * (3 - 2 * x)


def _par(v, i, n):
    if isinstance(v, (list, tuple)):
        return v[i % len(v)]
    return v


def _petales(G, E, V):
    """Calcule toutes les facettes des pétales : (profondeur, polygone, normale visible, couleur…)."""
    d, e1, e2 = _base(E["angle"], E["dessous"])
    H = np.array([G[0], G[1], 0.0]) + d * (MOYEU + E["allonge"])
    pieces = []
    k_global = 0
    for c_i, C in enumerate(V["couronnes"]):
        n = C["n"]
        for k in range(n):
            o = _par(E["ouverture"], k_global, None)
            k_global += 1
            o = min(1.0, max(0.0, o))
            ech = 1.0 + (E["taille"] - 1.0) * min(1.0, o)      # la nervure sort ses segments en s'ouvrant
            if FERME_STYLE == "lance":
                # nouvelle forme : les nervures sortent du collier (télescopiques) en même temps qu'elles s'ouvrent
                ech = 0.3 + (E["taille"] - 0.3) * _lisse(0.0, 0.85, o)
            L = NERVURE * C["long"] * ech
            # ease : les nervures ralentissent en fin de course (le mécanisme se cale)
            phi = 2 * math.pi * k / n + math.radians(C.get("decal", 0) + E["tour"])
            r = math.cos(phi) * e1 + math.sin(phi) * e2
            t = np.cross(d, r)
            # fermé : la nervure part en biais puis rentre contre la hampe (un bouton renflé au milieu) ;
            # ouvert : elle part en cloche puis s'évase, le bout recourbé vers le haut (une fleur tenue à l'envers)
            ferme = FERME[0] + 2.0 * C.get("devant", 0)
            theta0 = math.radians(ferme + (C["ouvert"] - ferme) * o)
            courbe = math.radians(FERME[1] * (1 - o) + C["courbe"] * o + E["flexion"] * o)
            bout = math.radians(_par(E["bouts"], k, n) if E["bouts"] is not None else 0.0)
            retr = math.radians(C.get("retrousse", 0) * o)
            gonfle = E["gonfle"] * o * (0.3 if C.get("rigide") else 1.0) * ech
            NS, NP = (10, 4) if ech > 1.15 else (8, 3)
            # nervure : intégrée pas à pas
            P = [H.copy()]
            for i in range(NS):
                u = (i + 0.5) / NS
                th = theta0 + courbe * u * u + retr * _lisse(0.62, 1.0, u) + bout * u ** 3
                w = -math.cos(th) * d + math.sin(th) * r
                P.append(P[-1] + w * (L / NS))
            P = np.array(P)
            # demi-largeur du pétale (en angle autour de l'axe), selon u
            dmax = math.pi / n * C["recouvre"]
            ex = 0.35 + 0.9 * C["bout"]

            def larg(u):
                if u <= 0:
                    return 0.12 * dmax
                f = (u ** 0.55) * ((1 - u) ** ex)
                fm = (0.55 / (0.55 + ex)) ** 0.55 * (ex / (0.55 + ex)) ** ex
                return dmax * max(0.12, f / fm) if u < 1 else 0.0

            def point(i, j):
                u = i / NS
                Q = P[i]
                rel = Q - H
                psi = larg(u) * j / NP
                q = H + _tourne(rel, d, psi)
                # le pétale creuse : ses bords remontent (l'air le pousse par-dessous), plus au milieu
                q = q + d * (gonfle + C["creux"] * 3 * o * ech) * (abs(j) / NP) ** 2 * math.sin(math.pi * min(u, 1))
                return q
            grille = {(i, j): point(i, j) for i in range(NS + 1) for j in range(-NP, NP + 1)}
            facettes = []
            for i in range(NS):
                for j in range(-NP, NP):
                    a, b2, c2, dd = grille[(i, j)], grille[(i + 1, j)], grille[(i + 1, j + 1)], grille[(i, j + 1)]
                    nrm = _norm(np.cross(b2 - a, dd - a))
                    facettes.append((np.array([a, b2, c2, dd]), nrm, (i + 0.5) / NS, j))
            zmoy = float(np.mean([f[0][:, 2].mean() for f in facettes]))
            pieces.append(dict(type="petale", z=zmoy, facettes=facettes, nervure=P, couronne=C,
                               bords=[[grille[(i, -NP)] for i in range(NS + 1)], [grille[(i, NP)] for i in range(NS + 1)]],
                               veines=[[grille[(i, jj)] for i in range(1, NS - 1)] for jj in ((-2, 2) if C["veines"] >= 2 else (-1,) if C["veines"] == 1 else ())],
                               cellules=[(grille[(i, -2)], grille[(i, 2)]) for i in (3, 5)] if C["cellules"] else [],
                               couche=c_i, ouverture=o))
    return pieces, H, d


def _nettoyer(t, m, passes=2):
    """Pixel art propre : un pixel dont la couleur n'a pas au moins deux voisins pareils (sur huit, dans le
    même pétale) prend la couleur la plus fréquente autour de lui. Les plans de lumière restent nets."""
    ys, xs = np.nonzero(m)
    for _ in range(passes):
        nouv = {}
        for y, x in zip(ys, xs):
            c = t.c[y, x]
            cpt = {}
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    if (dy or dx) and 0 <= y + dy < t.h and 0 <= x + dx < t.w and m[y + dy, x + dx]:
                        v = t.c[y + dy, x + dx]
                        cpt[v] = cpt.get(v, 0) + 1
            if cpt and cpt.get(c, 0) < 2:
                nouv[(y, x)] = max(cpt.items(), key=lambda kv: kv[1])[0]
        for (y, x), c in nouv.items():
            t.c[y, x] = c


def _proj(p):
    return (float(p[0]), float(p[1]))


# --- Fermé : un fuseau lisse (retour de Raph, 6 décembre au soir) ------------------------------------------
# « L'arme est beaucoup trop détaillée avec les stries, ça fait un peu clafoutis et trop lourd ; ça ne rend pas
# propre et simple » ; « amincir légèrement l'arme, mieux lisser la lame et la pointe ». Comme sur sa planche
# d'animations de combat : fermé, le Sépale se lit comme une seule lame conique, large à la base, effilée jusqu'à
# l'aiguille, en deux ou trois tons, sans nervure ni veine. La poignée et le pommeau restent.
# FERME_STYLE : "fleur" (le bouton calculé en 3D, jusqu'au 6 décembre) ou "fuseau".
# FUSEAU : largeur à la base (px), où commence la lame (u depuis la main), bandes en spirale (0 : aucune),
# longueur de la pointe de métal.
# « lance » (8 décembre, nouvelle forme choisie par Raph, lance.py) ; « fuseau » : l'aiguille fermée du 7 décembre
FERME_STYLE = "lance"
FUSEAUX = {"fin": dict(base=3.2, debut=9, bandes=0, metal=3),
           "moyen": dict(base=4.0, debut=9, bandes=0, metal=3),
           "bandes": dict(base=3.6, debut=9, bandes=2, metal=3),
           # 7 décembre (retour de Raph : au dos, « l'aiguillon fait un peu trop penser à une antenne car il passe
           # directement de 3 pixels à 1 pixel ; remets-lui une forme triangulaire plus douce ») : la largeur passe
           # par 2 px (décalée d'un demi-pixel vers l'ombre), et le profil reste plein plus longtemps (ogive douce).
           # Essais : « seuil » (le 3 px plus long, cassure aussi brutale), ogive seule (bulbe), « 321 » (droit,
           # plus maigre), « 4321 » (base de 4 px, trop lourd), pointe de métal de 2 px (moins nette).
           "doux": dict(base=3.3, debut=9, bandes=0, metal=3, pair=True, seuil=0.2, courbe=0.7),
           "321": dict(base=3.2, debut=9, bandes=0, metal=3, pair=True, seuil=0.3),
           "4321": dict(base=4.0, debut=9, bandes=0, metal=3, pair=True, seuil=0.2, courbe=0.85)}
# Quand la hampe sort (allonge > 0 : l'estoc), la lame garde au plus LAME_MAX px et la hampe de bois apparaît
# entre la poignée et elle ; None : une seule lance effilée de la main à la pointe.
LAME_MAX = 34
FUSEAU = "doux"          # "fin" : celui du 6 décembre (3 px puis 1 px)
SEUIL_OUVERT = 0.5     # nouvelle forme : en deçà, l'ouverture est dessinée à plat (lance.mecanisme) ; au-delà, la corolle 3D
SEUIL_FUSEAU = 0.16     # au-delà de cette ouverture, les pétales s'écartent : on revient au modèle 3D


def _fuseau(t, G, E):
    """Le Sépale fermé : poignée, pommeau, une bague dorée, puis la lame conique lisse jusqu'à la pointe.
    Une ouverture faible (le bouton qui se desserre après un coup) l'élargit d'un pixel au plus."""
    F = FUSEAUX[FUSEAU]
    d, _, _ = _base(E["angle"], E["dessous"])
    dx, dy = float(d[0]), float(d[1])
    n = math.hypot(dx, dy) or 1.0
    dx, dy = dx / n, dy / n
    k = n                                          # raccourci quand la hampe s'incline loin de nous
    al = E.get("allonge", 0.0)
    o = max(_par(E["ouverture"], i, None) for i in range(12)) if isinstance(E["ouverture"], (list, tuple)) else E["ouverture"]
    u0, u1 = F["debut"], MOYEU + al + POINTE
    if u1 - u0 < 8:
        u0 = u1 - 8
    ub = u0                                        # fin de la poignée
    lame_max = E.get("lame_max", LAME_MAX)        # un coup peut garder une lame plus longue (hampe plus courte)
    if lame_max and u1 - u0 > lame_max:
        u0 = u1 - lame_max
    w0 = F["base"] + 6 * max(0.0, o)
    gx, gy = G
    m = t.vide()
    ys, xs = np.mgrid[0:t.h, 0:t.w]
    rx, ry = xs + 0.5 - (gx + 0.5), ys + 0.5 - (gy + 0.5)
    u = (rx * dx + ry * dy) / k
    v = -rx * dy + ry * dx
    # largeur : elle s'effile de la bague à la pointe (0,9 px), sans épaulement ; « courbe » < 1 : le profil
    # reste large plus longtemps, puis se referme (ogive) ; 1 : en droite ligne
    f = np.clip((u - u0) / max(1.0, (u1 - u0)), 0, 1)
    w = 0.9 + (w0 - 0.9) * (1 - f) ** F.get("courbe", 1.0)
    if F.get("pair"):
        # toutes les largeurs (3, 2, 1) : le palier de 2 px adoucit le passage ; il penche du côté de l'ombre
        w = np.floor(w + F.get("seuil", 0.35)) + 0.2
    else:
        # largeurs impaires seulement (3 puis 1 px…) : une largeur paire ne se centre pas sur l'axe, la lame
        # s'effilait d'un seul côté
        w = 1 + 2 * np.floor((w - 1) / 2 + F.get("seuil", 0.35)) + 0.2
    # éclairage : la lumière vient d'en haut à gauche
    lx, ly = float(LUMIERE[0]), float(LUMIERE[1])
    # une largeur paire se décale d'un demi-pixel vers l'ombre (le côté clair garde son bord droit)
    dec = np.where(np.floor(w) % 2 == 0, -0.5 * np.sign(-dy * lx + dx * ly), 0.0) if F.get("pair") else 0.0
    lame = (u >= u0) & (u <= u1) & (np.abs(v - dec) <= w / 2)
    cote = np.sign(v) * (-dy * lx + dx * ly)        # > 0 : le flanc tourné vers la lumière
    rel = np.abs(v) / np.maximum(w / 2, 0.5)
    metal = u > u1 - F["metal"]
    clair = lame & (cote > 0) & (rel > 0.25)
    ombre = lame & (cote < 0) & (rel > 0.3)
    t.c[lame] = "ivoire_ch"
    t.c[ombre] = "ivoire_ch_o"
    t.c[clair] = "creme"
    if F["bandes"]:
        for b in range(F["bandes"]):
            ub = u0 + (u1 - F["metal"] - u0) * (b + 1) / (F["bandes"] + 1)
            bande = lame & ~metal & (np.abs(u - ub - 0.6 * v) < 0.5)
            t.c[bande] = "ivoire_ch_o"
    t.c[lame & metal] = "reflet"
    t.c[lame & metal & (cote < 0) & (rel > 0.3)] = "pierre_cl"
    m |= lame

    def p(uu):
        return (gx + dx * uu * k, gy + dy * uu * k)

    def seg(a, b, col, ep=1):
        mm = t.trait([p(a), p(b)], ep)
        t.c[mm] = col
        return mm
    # la hampe sortie (bois sombre, fine), la poignée, le pommeau, la bague dorée qui tient la lame
    if u0 > ub:
        m |= seg(ub - 1, u0 - 1, "brun_f")
    m |= seg(MANCHE[0], min(MANCHE[1], ub - 1), "brun", 2)
    m |= seg(MANCHE[0] - 1, MANCHE[0], "or", 2)
    m |= seg(u0 - 1, u0 - 0.5, "or", 2)
    return m


def dessiner(t, G, E, variante=None, ordre=None):
    """Peint le Sépale sur la toile t, main en G (x, y), dans l'état E. Rend le masque peint."""
    ouv = E["ouverture"]
    o_max = max(ouv) if isinstance(ouv, (list, tuple)) else ouv
    if FERME_STYLE == "lance":
        import lance
        if o_max <= 0.001 or E.get("dos"):
            return lance.dessiner(t, G, E)
        o_moy = float(np.mean(ouv)) if isinstance(ouv, (list, tuple)) else float(ouv)
        if o_moy < SEUIL_OUVERT:
            # l'ouverture et la fermeture : le mécanisme dans le plan de l'arme (lance.mecanisme)
            return lance.mecanisme(t, G, E, o_moy / SEUIL_OUVERT)
    if FERME_STYLE == "fuseau" and o_max <= SEUIL_FUSEAU and E.get("taille", 1.0) <= 1.0 + 1e-6 or (
            FERME_STYLE == "fuseau" and o_max <= 0.001):
        return _fuseau(t, G, E)
    V = VARIANTES[variante or VARIANTE]
    pieces, H, d = _petales(G, E, V)
    g3 = np.array([G[0], G[1], 0.0])
    zh = float(H[2])
    o_moy = float(np.mean([p["ouverture"] for p in pieces]))
    # hampe, moyeu, aiguille, curseur : à la profondeur du moyeu
    pieces.append(dict(type="hampe", z=zh + (100 if E["dessous"] > 6 else 0)))
    if FERME_STYLE == "lance" and o_moy > 0.02:
        # les petits bras (nouvelle forme) : pendant l'ouverture on les voit pousser les nervures (par-dessus) ;
        # ouverte, ils restent sous la corolle (derrière les pétales, sauf vue par-dessous)
        zb = zh + 200 if o_moy < 0.8 or E["dessous"] > 6 else -1e9
        pieces.append(dict(type="entretoises", z=zb, nervures=[p["nervure"] for p in pieces if p.get("type") == "petale"]))
    elif o_moy > 0.25 and E["dessous"] > 6:
        pieces.append(dict(type="entretoises", z=zh + 99, nervures=[p["nervure"] for p in pieces if p.get("type") == "petale"]))
    pieces.sort(key=lambda p: (p["z"], -p["couche"] if "couche" in p else 0))
    avant = t.occ.copy()
    peint = t.vide()
    la = math.radians(E["lumiere"])
    lumiere = np.array([LUMIERE[0] * math.cos(la) - LUMIERE[1] * math.sin(la),
                        LUMIERE[0] * math.sin(la) + LUMIERE[1] * math.cos(la), LUMIERE[2]])

    def ligne(a, b, couleur, masque_limite=None):
        m = t.trait([_proj(a), _proj(b)])
        if masque_limite is not None:
            m &= masque_limite
        t.c[m] = couleur
        return m

    for p in pieces:
        if p["type"] == "hampe":
            peint |= _hampe(t, g3, H, d, E, V, o_moy)
            continue
        if p["type"] == "entretoises":
            if FERME_STYLE == "lance":
                c3 = curseur_3d(g3, d, E, o_moy)
                vide = ~t.occ if p["z"] < 0 else None
                for P in p["nervures"]:
                    bout = P[len(P) * 2 // 5]
                    peint |= ligne(c3, bout, "taupe", vide)
                    bx, by = int(round(bout[0] - 0.5)), int(round(bout[1] - 0.5))
                    if 0 <= bx < t.w and 0 <= by < t.h and (vide is None or vide[by, bx]):
                        t.c[by, bx] = "or"          # l'articulation du bras sur la nervure
                        peint[by, bx] = True
                continue
            cur = E["curseur"] if E["curseur"] is not None else o_moy
            c3 = g3 + d * (MOYEU + E["allonge"] - 13 + 6 * cur)
            for P in p["nervures"]:
                peint |= ligne(c3, P[len(P) // 2 - 1], "brun_f")
            continue
        C = p["couronne"]
        mp = t.vide()
        dessus = []
        groupes = {}
        for quad, nrm, u, j in p["facettes"]:
            cle = (j < 0, 0 if u < 0.4 else 1 if u < 0.75 else 2)
            groupes.setdefault(cle, []).append((quad, nrm, u))
        for cle, fs in groupes.items():
            nm = _norm(sum(f[1] for f in fs))
            for quad, nrm, u in fs:
                m = t.poly([_proj(q) for q in quad])
                vu_dessus = nrm[2] >= 0
                nv = nm if vu_dessus else -nm
                if np.dot(nv, nrm if vu_dessus else -nrm) < 0.3:
                    nv = nrm if vu_dessus else -nrm
                lum = float(np.dot(nv, lumiere))
                rampe = RAMPES[C["dessus"] if vu_dessus else C["dessous"]]
                col = rampe[1]
                if lum < SEUIL_OMBRE:
                    col = rampe[0]
                elif lum > 0.6:
                    col = rampe[2]
                if vu_dessus and u < C["base_or"]:
                    col = "or" if lum > 0.2 else "brun_cl"
                t.c[m] = col
                mp |= m
                if vu_dessus:
                    dessus.append(m)
        _nettoyer(t, mp)
        vu_dessus_p = sum(int(x.sum()) for x in dessus) * 2 >= int(mp.sum())
        # bord du pétale : un ton plus sombre là où il recouvre un pétale déjà peint (on les distingue)
        ero = mp.copy()
        ero[1:, :] &= mp[:-1, :]
        ero[:-1, :] &= mp[1:, :]
        ero[:, 1:] &= mp[:, :-1]
        ero[:, :-1] &= mp[:, 1:]
        bord = mp & ~ero
        rampe = RAMPES[C["dessus"] if vu_dessus_p else C["dessous"]]
        t.c[bord & peint] = rampe[0]
        # veines secondaires, cellules (aile d'insecte), puis la nervure (par-dessus)
        if p["ouverture"] > 0.35:
            for v in p["veines"]:
                for a, b in zip(v[:-1], v[1:]):
                    ligne(a, b, rampe[0], mp & ero)
            for a, b in p["cellules"]:
                ligne(a, b, rampe[0], mp & ero)
        nerv = C["nervure"] if vu_dessus_p else C["nervure_dessous"]
        P = p["nervure"]
        for a, b in zip(P[:-1], P[1:]):
            ligne(a, b, nerv, mp)
        peint |= mp
    t.c[peint & avant & False] = None
    return peint


def _hampe(t, g3, H, d, E, V, o):
    """La hampe (bois sombre), la poignée, les bagues, le moyeu de laiton, l'aiguille, le curseur et le fermoir."""
    if FERME_STYLE == "lance":
        return _hampe_lance(t, g3, H, d, E, V, o)
    m = t.vide()

    def p(u):
        q = g3 + d * u
        return (float(q[0]), float(q[1]))

    def seg(u0, u1, col, ep=1):
        mm = t.trait([p(u0), p(u1)], ep)
        t.c[mm] = col
        return mm
    al = E.get("allonge", 0.0)
    # aiguille : claire côté lumière
    m |= seg(MOYEU + al, MOYEU + al + POINTE, "pierre_cl")
    m |= seg(MOYEU + al + 1, MOYEU + al + POINTE - 4, "reflet")
    # hampe ; télescopique : quand elle s'allonge, deux bagues de métal marquent les segments qui coulissent
    al = E.get("allonge", 0.0)
    m |= seg(MANCHE[1], MOYEU + al, "brun_f")
    if al >= 2:
        for f in (1 / 3, 2 / 3):
            u = MANCHE[1] + (MOYEU + al - MANCHE[1]) * f
            m |= seg(u, u + 1, "pierre", 2)
    # poignée, plus épaisse, et le pommeau
    m |= seg(MANCHE[0], MANCHE[1], "brun", 2)
    m |= seg(MANCHE[0] - 1, MANCHE[0], "or", 2)
    m |= seg(MANCHE[1], MANCHE[1] + 1, "pierre", 2)
    # moyeu de laiton
    m |= seg(MOYEU + al - 1, MOYEU + al + 1, "or", 2)
    # curseur : il monte le long de la hampe quand les nervures s'ouvrent (entretoises vers les nervures)
    cur = E["curseur"] if E["curseur"] is not None else o
    uc = MOYEU + al - 13 + 6 * cur
    if o > 0.25:
        m |= seg(uc, uc + 1, "or", 2)
    # fermoir : un anneau qui serre le bout des pétales ; il glisse vers la main pour libérer
    if V.get("fermoir"):
        f = E["fermoir"] if E["fermoir"] is not None else min(1.0, o * 3)
        uf = (MOYEU + al - NERVURE * 0.86) * (1 - f) + (MANCHE[1] + 1) * f
        if f < 0.98:
            m |= seg(uf, uf + 1, "or", 3)
    return m


def _hampe_lance(t, g3, H, d, E, V, o):
    """Nouvelle forme (8 décembre) : la lance elle-même (fer, collier, hampe cerclée), les sépales rabattus, et le
    curseur de laiton qui remonte la hampe en poussant les petits bras."""
    import lance
    m = lance.hampe_ouverte(t, (float(g3[0]), float(g3[1])), E, o)
    cur = E["curseur"] if E["curseur"] is not None else min(1.0, o * 1.4)
    uc = MOYEU + E.get("allonge", 0.0) - 12 + 7 * cur
    q = g3 + d * uc
    q2 = g3 + d * (uc + 1.5)
    mm = t.trait([(float(q[0]), float(q[1])), (float(q2[0]), float(q2[1]))], 2)
    t.c[mm] = "or"
    return m | mm


def curseur_3d(g3, d, E, o):
    cur = E["curseur"] if E["curseur"] is not None else min(1.0, o * 1.4)
    return g3 + d * (MOYEU + E.get("allonge", 0.0) - 12 + 7 * cur + 0.75)


# --- Essai rapide -----------------------------------------------------------------------------
if __name__ == "__main__":
    import os
    from moteur import agrandir
    from PIL import Image
    os.makedirs("/tmp/verif", exist_ok=True)
    rangs = []
    for v in VARIANTES:
        cases = []
        for e in [etat(0), etat([0.15, 0.3, 0.2, 0.4, 0.25, 0.35, 0.1, 0.3, 0.2, 0.4, 0.3, 0.2], fermoir=1),
                  etat([0.5, 0.7, 0.6, 0.8, 0.55, 0.75, 0.65, 0.5, 0.7, 0.6, 0.8, 0.55], fermoir=1),
                  etat(1, dessous=12, gonfle=0.5), etat(1, angle=90, dessous=-15, gonfle=0.3), etat(1, dessous=28, gonfle=1.0)]:
            t = Toile(72, 72)
            dessiner(t, (36, 60) if e["angle"] == 0 else (14, 40), e, v)
            t.contour()
            cases.append(agrandir(t.image(), 5))
        rang = Image.new("RGBA", (sum(c.width for c in cases), cases[0].height), (226, 222, 212, 255))
        x = 0
        for c in cases:
            rang.paste(c, (x, 0), c)
            x += c.width
        rangs.append(rang)
    im = Image.new("RGBA", (rangs[0].width, sum(r.height for r in rangs)), (226, 222, 212, 255))
    y = 0
    for r in rangs:
        im.paste(r, (0, y))
        y += r.height
    im.save("/tmp/verif/sepale_essai.png")
    print("/tmp/verif/sepale_essai.png")
