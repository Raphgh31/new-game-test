"""La capuche du héros (6 décembre 2026, demande de Raph) : elle remplace toute la tête.

Calquée pixel par pixel sur le concept le plus à gauche de la planche des huit capuches : une capuche épaisse,
souple, un peu asymétrique, dont la pointe repart vers l'arrière (un peu moins longue que sur le concept) ;
une ouverture sombre et deux petits yeux blanc cassé, ni nez ni bouche. Palette du héros : brun chaud dehors,
brun foncé pour les ombres, beige et taupe pour les lumières (le dessus de la pointe, le bord de l'ouverture).

Tout est en pixels entiers : la capuche de base est une grille écrite à la main (vue à 45°, tournée vers la
droite) ; la pointe change d'état par décalages entiers de quelques rangées (jamais de lissage ni de fondu) :
  arriere : la pointe part en arrière de 1 à 3 px (−1 : en avant, par inertie à l'arrêt et au demi-tour) ;
  haut    : +1, la pointe se soulève (l'air de la chute) ; −1, elle s'abaisse (traînée de la montée).
Chaque image de chaque animation choisit un état (POINTES, plus bas) : la pointe suit le corps avec un temps
de retard, d'un pixel à la fois, et revient au repos. Les yeux ne bougent qu'avec le regard (dx, dy entiers).
"""

# --- La capuche à 45°, de base ------------------------------------------------------------------------------
# L beige, T taupe, C brun clair, B brun, F brun foncé, K contour (plis dans l'ombre), N noir (l'ouverture).
# Le contour extérieur est ajouté par le moteur (Toile.contour). Repère : (0, 0) de la grille en
# (hx − 18, hy − 15), hx, hy étant le centre de l'ancienne tête ; le bas de la capuche couvre le haut du col et
# repose sur les épaules, comme sur la référence (le héros garde ses 55 px).
# Axe (retour de Raph, 6 décembre) : comme sur la référence, les yeux sont au-dessus du fermoir et la capuche
# déborde surtout vers l'arrière ; posée à hx − 13, elle était décalée de 5 px vers l'avant.
GRILLE_45_LARGE = [
    ".......LLLLT....................",   # 0  le dessus de la pointe, dans la lumière
    ".....TLLLLLLLTTT................",   # 1
    "......FBCCTTTCCCCC..............",   # 2  le dessous de la pointe, dans l'ombre
    "......FFBCCCCCCCCCC.............",   # 3
    ".......FFBBCCCCCCCCC............",   # 4
    ".......FFFBBCCCCCCCCCC..........",   # 5
    "........FFBBBCCCCCCCCCB.........",   # 6
    "........FFFBBCCCCCCCCCCB........",   # 7
    ".........FFBBBCCCCCCCCCBB.......",   # 8
    ".........FBBBBBCCCCCCCCCBB......",   # 9  le creux du dos, sous la pointe
    "........FBBBBBBBCCCCCCCCCBF.....",   # 10
    "........BBBBBBBBCCCCCCCTLTBF....",   # 11 le bord de l'ouverture accroche la lumière
    ".......FBBBBBBBBCCCCCCTLLLTC....",   # 12
    ".......FBBBBBBBBCCCCCTLKNNKCC...",   # 13
    "......FBBBBBBBBCCCCCTLKNNNNNKC..",   # 14
    ".....FBBBBBBBBCBBCCTLNNNNNNNNKC.",   # 15
    ".....BBBBBBBBCBBBCTLNNNNNNNNNKC.",   # 16
    "....FBBCBBBBBCBBCTLNNNNNNNNNNKCB",   # 17
    "....FBBBBBBBCBBBTLNNNNNNNNNNNKKB",   # 18
    "...FFBBBBBBCBBBTLNNNNNNNNNNNNKKF",   # 19
    "...FFBBBBBBBBBTLNNNNNNNNNNNNNKKF",   # 20 les yeux : rangées 20 à 22
    "...FFBBBBBBBBTLNNNNNNNNNNNNNKKF.",   # 21
    "...FFFBBBBBBTTNNNNNNNNNNNNNNKKF.",   # 22
    "....FFFBBBBTTNNNNNNNNNNNNNNKFF..",   # 23
    "......FFFFFFFNNNNNNNNNNNNNKF....",   # 24
    "........FFFFFFNNNNNNNNNNNF......",   # 25 le bas, posé sur le col
]
# --- Largeur (retour de Raph, 6 décembre au soir) -------------------------------------------------------------
# « Légèrement trop large par rapport à sa hauteur […] un peu aplatie » : on retire quelques pixels là où elle est
# la plus large, derrière le crâne (à gauche) et devant les yeux (à droite, dans l'ouverture), rangée par rangée :
# {rangée: (pixels retirés derrière, pixels retirés devant)}. Le bord de chaque côté est gardé tel quel (on retire
# l'intérieur), les yeux et le bas (posé sur le col) ne bougent pas.
RETRAITS = {
    "large": {},
    "leger": {**{r: (1, 0) for r in range(12, 15)}, **{r: (1, 1) for r in range(15, 23)}},
    "moyen": {10: (1, 0), 11: (1, 0), 12: (1, 0), 13: (1, 0), 14: (1, 0), 15: (2, 1), 16: (1, 1), 17: (2, 2),
              18: (1, 2), 19: (2, 2), 20: (2, 2), 21: (2, 2), 22: (2, 2), 23: (1, 1)},
    "fort": {10: (1, 0), 11: (1, 0), 12: (2, 0), 13: (1, 0), 14: (2, 1), 15: (2, 2), 16: (2, 2), 17: (3, 3),
             18: (2, 3), 19: (3, 3), 20: (3, 3), 21: (3, 2), 22: (3, 3), 23: (2, 2)},
}
LARGEUR = "moyen"


def affiner(rangees, retraits=None):
    """La grille, moins les pixels de RETRAITS : derrière, juste après le bord gauche ; devant, juste avant le
    bord droit de l'ouverture (ses deux pixels de contour gardés) ou, sans ouverture, avant les deux derniers
    pixels. La partie du milieu (les yeux) reste à sa place."""
    retraits = RETRAITS[LARGEUR] if retraits is None else retraits
    out = []
    for k, l in enumerate(rangees):
        g, d = retraits.get(k, (0, 0))
        if g:
            # derrière : dans la masse, juste après la bande d'ombre du bord (elle garde son épaisseur)
            i = next(i for i, c in enumerate(l) if c != ".")
            while l[i + 1] == "F":
                i += 1
            l = "." * g + l[:i + 1] + l[i + 1 + g:]
        if d:
            n = len(l)
            j = l.rfind("N") + 1 if "N" in l else max(i for i, c in enumerate(l) if c != ".") - 1
            l = l[:j - d] + l[j:] + "." * d
            assert len(l) == n
        out.append(l)
    return out


GRILLE_45 = affiner(GRILLE_45_LARGE)
LEGENDE = {"L": "beige", "T": "taupe", "C": "brun_cl", "B": "brun", "F": "brun_f", "K": "contour", "N": "noir",
           "E": "creme", "I": "ivoire_ch"}
DX, DY = -18, -15


def bas(hy, dy=0):
    """y de la dernière rangée de la capuche (le col fin s'y accroche : il ne montre que 3 rangées sous elle)."""
    return round(hy) + DY + dy + len(GRILLE_45) - 1

# --- Les yeux : deux petites barres blanc cassé, symétriques (2 × 3 px) ----------------------------------------
# (x, y) du coin haut gauche de chaque œil dans la grille, puis les grilles par expression.
YEUX_45 = ((18, 20), (23, 20))
YEUX = {
    "neutre":     ["EE", "EE", "EE"],
    "curieux":    ["EE", "EE", "EE"],
    "emerveille": ["EE", "EE", "EE", "EE"],      # grands ouverts : une rangée de plus, vers le haut
    "surpris":    ["EE", "EE", "EE", "EE"],
    "apaise":     ["..", "..", "EE"],            # fermés : un trait, en bas
    "content":    ["..", "..", "EE"],
    "fatigue":    ["..", "EE", "EE"],
    "triste":     ["..", "EE", "EE"],
    "determine":  ["EE", "EE", ".."],
}
HAUSSE = {"emerveille": -1, "surpris": -1}       # ces yeux montent d'une rangée (ils grandissent vers le haut)

# --- La pointe ---------------------------------------------------------------------------------------------
# Décalage vers l'arrière (vers la gauche) de chaque rangée de la pointe (rangées 0 à 4), selon « arriere ».
# Rangées 0 et 1 : toute la rangée glisse ; à partir de la rangée 2, seul le bout glisse et le bord avant reste
# en place (le haut du dôme ne bouge pas, la pointe s'étire).
ARRIERE = {
    -1: [-1, -1, 0, 0, 0],
    0: [0, 0, 0, 0, 0],
    1: [1, 1, 1, 0, 0],
    2: [2, 2, 1, 1, 0],
    3: [3, 2, 2, 1, 0],
}


PLIS = {
    -2: ["", "",
         "....TLLLLLLLTTCCC",
         "...TFBBFBCCCCCCCCCC",
         "...FFFFFFBBCCCCCCCC"],
    -3: ["", "", "", "",
         "....TLLLLLLLTTCCCCC",
         "..TLFFBBFFBCCCCCCCCCC",
         "..FFFFFFFFBBBCCCCCCCCCB",
         "...FFFFFFFFBBCCCCCCCCCCB"],
}


def _glisser(ligne, s, garder_avant):
    """Décale une rangée de s px vers la gauche (s < 0 : vers la droite), sans lissage."""
    n = len(ligne)
    if s == 0:
        return ligne
    d = ["."] * n
    for i, c in enumerate(ligne):
        j = i - s
        if c != "." and 0 <= j < n:
            d[j] = c
    if garder_avant:
        # le bord avant (à droite) reste où il était : on reprend la fin de la rangée d'origine
        fin = max(i for i, c in enumerate(ligne) if c != ".")
        for i in range(fin - abs(s) + 1, fin + 1):
            if d[i] == ".":
                d[i] = ligne[i]
    return "".join(d)


def grille(arriere=0, haut=0, base=None):
    """La capuche, pointe dans l'état demandé. Rend (rangées, décalage vertical de l'origine)."""
    g = list(base or affiner(GRILLE_45_LARGE))
    for k, s in enumerate(ARRIERE[max(-1, min(3, arriere))]):
        g[k] = _glisser(g[k], s, garder_avant=k >= 2)
    dy = 0
    if haut > 0:
        # la pointe se soulève : on glisse sous elle une rangée de son dessous (celle de la rangée 2, sur la
        # largeur de la rangée 1) ; la grille commence un pixel plus haut, le dôme ne bouge pas
        r1, r2 = g[1], g[2]
        ins = "".join(c2 if c1 != "." and c2 != "." else ("B" if c1 != "." else ".") for c1, c2 in zip(r1, r2))
        g = g[:2] + [ins] + g[2:]
        dy = -1
    elif haut <= -2:
        # sous un plafond bas (accroupi, 8 décembre) : la pointe se plie contre lui et se rabat en arrière, sur la
        # nuque ; -2 : à moitié (2 rangées de moins), -3 : écrasée (4 rangées de moins). Le dôme garde son bord
        # avant, le pli prend la lumière, le rabat est dans l'ombre.
        n = len(g[0])
        for k, r in enumerate(PLIS[max(-3, haut)]):
            g[k] = r.ljust(n, ".") if r else "." * n
    elif haut < 0:
        # la pointe s'abaisse : le dessus de la pointe (rangée 0) disparaît, la rangée 1 prend sa lumière
        g[0] = "." * len(g[0])
        g[1] = g[1].replace("T", "L", 1)
    return g, dy


def dessiner(t, hx, hy, arriere=0, haut=0, expr="neutre", dx_yeux=0, dy_yeux=0, dy=0, base=None, yeux=None):
    """Pose la capuche sur la toile ; (hx, hy) : centre de l'ancienne tête. Rend le masque de la capuche.
    base, yeux : grille et yeux d'un autre angle (grille_angle) ; 45° par défaut."""
    g, dyg = grille(arriere, haut, base)
    x0, y0 = round(hx) + DX, round(hy) + DY + dy + dyg
    avant = t.occ.copy()
    t.grille(g, x0, y0, LEGENDE)
    m = t.occ & ~avant | _masque(t, g, x0, y0)
    # les yeux, dans l'ouverture : ils ne sortent jamais du noir
    oeil = YEUX.get(expr, YEUX["neutre"])
    places = YEUX_45 if yeux is None else yeux

    def dans_le_noir(d):
        for ex, ey in places:
            for j, l in enumerate(oeil):
                for i, c in enumerate(l):
                    x, y = x0 + ex + dx_yeux + d + i, y0 - dyg + ey + dy_yeux + HAUSSE.get(expr, 0) + j
                    if c != "." and not (0 <= x < t.w and 0 <= y < t.h and t.c[y, x] == "noir" and m[y, x]):
                        return False
        return True
    # un œil ne mord jamais sur le bord de l'ouverture : s'il le touchait, les deux glissent d'un pixel
    d = next((d for d in (0, 1, -1, 2) if dans_le_noir(d)), 0)
    for ex, ey in places:
        for j, l in enumerate(oeil):
            for i, c in enumerate(l):
                x, y = x0 + ex + dx_yeux + d + i, y0 - dyg + ey + dy_yeux + HAUSSE.get(expr, 0) + j
                if c != "." and 0 <= x < t.w and 0 <= y < t.h and t.c[y, x] == "noir" and m[y, x]:
                    t.c[y, x] = LEGENDE[c]
    return m


def _masque(t, g, x0, y0):
    m = t.vide()
    for j, l in enumerate(g):
        for i, c in enumerate(l):
            x, y = x0 + i, y0 + j
            if c != "." and 0 <= x < t.w and 0 <= y < t.h:
                m[y, x] = True
    return m


# --- Les autres orientations (planches ; en jeu, tout est à 45°) ------------------------------------------------
# Le haut (rangées 0 à 10 : la pointe et le dôme) est celui de 45° ; on redessine le bas.
# De profil (90°) : l'ouverture n'est plus qu'une fente à l'avant, bordée de lumière, et un seul œil.
BAS_90 = [
    "........BBBBBBBBCCCCCCCCCTLF....",   # 11
    ".......FBBBBBBBBCCCCCCCCCTLC....",
    ".......FBBBBBBBBCCCCCCCCCLNKC...",
    "......FBBBBBBBBCCCCCCCCCTLNNKC..",
    ".....FBBBBBBBBCBBCCCCCCCTLNNNKC.",
    ".....BBBBBBBBCBBBCCCCCCTLNNNNKC.",
    "....FBBCBBBBBCBBCCCCCCTLNNNNNKCB",
    "....FBBBBBBBCBBBCCCCCTLNNNNNNKKB",
    "...FFBBBBBBCBBBCCCCCTLNNNNNNNKKF",
    "...FFBBBBBBBBBCCCCCTLNNNNNNNNKKF",   # 20
    "...FFBBBBBBBBBCCCCTLNNNNNNNNKKF.",
    "...FFFBBBBBBBBCCCTLNNNNNNNNNKKF.",
    "....FFFBBBBBBBCCTLNNNNNNNNNKFF..",
    "......FFFFFFFBBBTLNNNNNNNNKF....",
    "........FFFFFFBBTNNNNNNNNF......",   # 25
]
# De dos (135° et plus) : plus d'ouverture, le tissu plein ; un pli clair descend du dôme.
BAS_DOS = [
    "........BBBBBBBBCCCCCCCCCCBF....",   # 11
    ".......FBBBBBBBBCCCCCCCCCBBC....",
    ".......FBBBBBBBBCCCCCCCCCBBBC...",
    "......FBBBBBBBBCCCCCCCCBBBBBBC..",
    ".....FBBBBBBBBCBBCCCCCBBBBBBBBC.",
    ".....BBBBBBBBCBBBCCCCBBBBBBBBBC.",
    "....FBBCBBBBBCBBCCCBBBBBBBBBBBCB",
    "....FBBBBBBBCBBBCCBBBBBBBBBBBBFB",
    "...FFBBBBBBCBBBCCBBBBBBBBBBBBBFF",
    "...FFBBBBBBBBBCCBBBBBBBBBBBBBFFF",   # 20
    "...FFBBBBBBBBCCBBBBBBBBBBBBBBFF.",
    "...FFFBBBBBBCCBBBBBBBBBBBBBBFFF.",
    "....FFFBBBBCCBBBBBBBBBBBBBBFFF..",
    "......FFFFFFFBBBBBBBBBBBBBFF....",
    "........FFFFFFBBBBBBBBBBBF......",   # 25
]


def grille_angle(a):
    """(rangées, yeux) pour un angle de vue. De 0 à 60°, la grille de base : les yeux glissent vers le milieu
    de l'ouverture quand il se tourne vers nous (25° : 2 px, 35° : 1 px). 90° : de profil ; au-delà, de dos."""
    if a <= 60:
        d = int((a - 45) / 10)
        return affiner(GRILLE_45_LARGE), tuple((x + d, y) for x, y in YEUX_45)
    if a <= 110:
        return affiner(GRILLE_45_LARGE[:11] + BAS_90), ((26 - RETRAITS[LARGEUR].get(20, (0, 0))[1], 20),)
    return affiner(GRILLE_45_LARGE[:11] + BAS_DOS), ()


# --- La pointe, image par image ------------------------------------------------------------------------------
# (arriere, haut) pour chaque image. Règles : la pointe suit le corps avec une image de retard (le corps descend :
# elle reste en haut ; il monte : elle traîne en bas) ; elle penche en arrière dans la marche (1), plus dans la
# course (2) ; au freinage et au demi-tour, elle passe en avant (−1) par inertie puis revient ; dans la chute,
# l'air la soulève ; à la réception, elle plonge une fois puis se pose. Jamais plus d'un pixel d'une image à
# l'autre en hauteur, et les boucles se referment.
POINTES = {
    # respiration (le haut du corps se soulève aux images 1 et 2) : la pointe suit avec retard
    "repos": [(0, 0), (0, -1), (0, 0), (0, 1)],
    "regard": [(0, -1), (0, 0), (0, 0), (0, 1), (0, 0), (0, 1), (0, 0), (0, 0), (0, -1), (0, 0), (0, 0), (0, 0)],
    # bob 1, 2, 0 : la pointe reste haute quand le corps touche le bas
    "marche": [(1, 0), (1, 1), (1, 0), (1, 0), (1, 1), (1, 0)],
    # bob 2, 0, −1 : plus en arrière, l'oscillation un peu plus ample
    "course": [(2, 1), (2, 0), (1, 0), (2, 1), (2, 0), (1, 0)],
    "elan": [(0, 1)],
    "decollage": [(1, -1), (1, -1)],
    "montee": [(1, -1), (1, 0)],
    "sommet": [(1, 0), (0, 1)],
    "descente": [(0, 1), (1, 1)],
    "chute": [(1, 1), (0, 1), (1, 1)],
    "elan_c": [(2, 1)],
    "decollage_c": [(2, -1), (2, -1)],
    "montee_c": [(2, -1), (2, 0)],
    "sommet_c": [(2, 0), (1, 1)],
    "descente_c": [(1, 1), (2, 1)],
    "reception": [(0, 1), (-1, -1), (0, 0), (0, 0)],
    "reception_course": [(1, -1)],
    "arret": [(2, 0), (1, 0), (0, 0), (-1, 0), (0, 0)],
    "arret_marche": [(1, 0), (0, 0), (-1, 0), (0, 0), (0, 0)],
    "demi_tour": [(-1, 0), (0, 0)],
    # Sépale : planage (l'air soulève la pointe), atterrissage, repli
    "deploiement": [(1, 1), (1, 1), (1, 1), (1, 1), (1, 1), (1, 1), (1, 0), (0, -1), (0, 0), (1, 0)],
    "fermeture_vol": [(1, 0), (1, 1), (1, 1), (1, 1)],
    "atterrissage_plane": [(0, 1), (-1, -1), (0, 0), (0, 0), (0, 0)],
    "demi_tour_vol": [(-1, 1), (0, 1), (1, 1)],
}


def _auto(imgs, boucle):
    """Pour les animations sans table (le Sépale) : retard d'une image sur le corps. La pointe part en arrière
    quand le buste avance (estoc), se soulève quand il descend, et revient d'elle-même."""
    def avance(P):
        return P.get("x", 0) + P.get("penche", 0) + P.get("tete", (0, 0))[0]
    out = []
    for i, (P, _) in enumerate(imgs):
        if i == 0 and not boucle:
            Q = P
        else:
            Q = imgs[i - 1][0]
        a = max(-1, min(2, avance(P) - avance(Q)))
        h = max(-1, min(1, P.get("bob", 0) - Q.get("bob", 0)))
        if P.get("vent") and P["vent"][1] < 0:      # l'air monte (planage, piqué) : la pointe se soulève
            a, h = max(a, 1), 1
        out.append((a, h))
    return out


def poser(animations):
    """Écrit l'état de la pointe dans chaque pose (clé « capuche », dans « vue » pour les poses de face)."""
    for nom, an in animations.items():
        imgs = an["images"]
        etats = POINTES.get(nom) or _auto(imgs, an.get("boucle"))
        assert len(etats) == len(imgs), nom
        # des poses sont partagées entre animations : chaque image reçoit sa copie
        an["images"] = [((dict(P, vue=dict(P["vue"], capuche=P["vue"].get("capuche", e))) if "vue" in P
                          else dict(P, capuche=P.get("capuche", e))), d) for (P, d), e in zip(imgs, etats)]
