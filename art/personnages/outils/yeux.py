"""Yeux de l'espèce : deux formes noires, sans pupille, sans sourcil, sans bouche.

Dessinés à la main d'après le panneau « Expressions » de l'image de référence :
l'expression passe par la FORME de chaque œil (ovale, goutte, demi-lune, arc),
sa taille, l'écart entre les deux et leur hauteur relative.

Deux jeux : « G » (6 px de large, le héros et les enfants) et « P » (5 px, les
autres). Les grilles sont celles de l'œil GAUCHE de l'image ; l'œil droit est
son miroir, sauf quand une grille droite est donnée (expressions asymétriques).
"""


def m(g):
    return [l[::-1] for l in g]


G = {
    "O":       [".XXXX.", "XXXXXX", "XXXXXX", "XXXXXX", "XXXXXX", "XXXXXX", "XXXXXX", ".XXXX."],
    "rond":    [".XXXX.", "XXXXXX", "XXXXXX", "XXXXXX", "XXXXXX", ".XXXX."],
    "grand":   [".XXXXX.", "XXXXXXX", "XXXXXXX", "XXXXXXX", "XXXXXXX", "XXXXXXX", "XXXXXXX", "XXXXXXX", ".XXXXX."],
    "petit":   [".XX.", "XXXX", "XXXX", "XXXX", ".XX."],
    # paupière qui tombe vers l'extérieur
    "triste":  ["....XX", "..XXXX", ".XXXXX", "XXXXXX", "XXXXXX", "XXXXXX", ".XXXX."],
    # goutte : pointe en haut, côté intérieur (sourcils levés au milieu)
    "inquiet": ["....X.", "...XX.", "..XXXX", ".XXXXX", "XXXXXX", "XXXXXX", "XXXXXX", ".XXXX."],
    # demi-lune : paupière à plat, à mi-hauteur
    "las":     ["XXXXXX", "XXXXXX", "XXXXXX", ".XXXX."],
    # ovale coupé en biais : la paupière plonge vers l'intérieur
    "decide":  ["XX....", "XXXX..", "XXXXXX", "XXXXXX", "XXXXXX", ".XXXX."],
    "plisse":  ["XXX...", "XXXXXX", "XXXXXX", ".XXXX."],
    "mi":      ["XXXXXX", "XXXXXX", ".XXXX."],
    # arcs : fermé apaisé (vers le bas) et fermé content (vers le haut)
    "dort":    ["X....X", "XX..XX", ".XXXX."],
    "content": [".XXXX.", "XX..XX", "X....X"],
}

P = {
    "O":       [".XXX.", "XXXXX", "XXXXX", "XXXXX", "XXXXX", "XXXXX", ".XXX."],
    "rond":    [".XXX.", "XXXXX", "XXXXX", "XXXXX", ".XXX."],
    "grand":   [".XXXX.", "XXXXXX", "XXXXXX", "XXXXXX", "XXXXXX", "XXXXXX", "XXXXXX", ".XXXX."],
    "petit":   [".XX.", "XXXX", "XXXX", ".XX."],
    "triste":  ["...XX", "..XXX", ".XXXX", "XXXXX", "XXXXX", ".XXX."],
    "inquiet": ["...X.", "..XX.", ".XXXX", "XXXXX", "XXXXX", "XXXXX", ".XXX."],
    "las":     ["XXXXX", "XXXXX", ".XXX."],
    "decide":  ["XX...", "XXXX.", "XXXXX", "XXXXX", ".XXX."],
    "plisse":  ["XXX..", "XXXXX", ".XXX."],
    "mi":      ["XXXXX", ".XXX."],
    "dort":    ["X...X", ".XXX."],
    "content": [".XXX.", "X...X"],
}

# nom : (forme gauche, forme droite, place gauche, place droite, écart en plus)
# place : un entier = décalage du haut de l'œil par rapport à l'œil neutre ;
# « bas » = calé sur le bas de l'œil neutre ; « mi » / « haut » = arcs centrés
# un peu sous / au-dessus du milieu de l'œil neutre.
EXPR = {
    "neutre":    ("O", "O", 0, 0, 0),
    "curieux":   ("rond", "rond", -1, -2, 0),        # yeux ronds, levés, tête qui penche
    "intrigue":  ("O", "mi", -1, "bas", 0),          # un œil grand ouvert, l'autre plissé
    "triste":    ("triste", "triste", 2, 2, 0),
    "inquiet":   ("inquiet", "inquiet", 0, 0, -1),   # gouttes pointées vers le haut
    "effraye":   ("petit", "petit", -1, -1, 2),      # les yeux rétrécissent et s'écartent
    "etonne":    ("grand", "O", -2, -1, 0),          # deux yeux de tailles différentes
    "fatigue":   ("las", "las", "bas", "bas", 0),    # demi-lunes
    "determine": ("decide", "decide", "bas", "bas", -1),
    "concentre": ("plisse", "plisse", "bas", "bas", -1),
    "content":   ("content", "content", "haut", "haut", 0),  # arcs vers le haut
    "endormi":   ("dort", "dort", "mi", "mi", 0),            # arcs vers le bas
}

NOMS_FR = {
    "neutre": "neutre", "curieux": "curieux", "intrigue": "intrigué", "triste": "triste",
    "inquiet": "inquiet", "effraye": "effrayé", "etonne": "étonné", "fatigue": "fatigué",
    "determine": "déterminé", "concentre": "concentré", "content": "content", "endormi": "endormi",
}
ORDRE = list(NOMS_FR)
# inclinaison de la tête qui accompagne l'expression (planche C), en pixels au sommet
PENCHE = {"curieux": 2, "intrigue": -1, "triste": 1, "inquiet": -1, "content": 1, "endormi": 2}


def poser_yeux(t, xg, xd, y, expr="neutre", couleur="noir", seul=None, jeu="G",
               rogner_d=0, larg=None):
    """xg / xd = colonne gauche de chaque œil neutre ; y = haut de l'œil neutre.

    seul = 'g' ou 'd' : un seul œil (profil). rogner_d : colonnes retirées à
    droite de l'œil droit (œil lointain vu de trois-quarts).
    """
    J = G if jeu == "G" else P
    w = larg or len(J["O"][0])
    h0 = len(J["O"])
    fg, fd, dyg, dyd, ecart = EXPR[expr]
    gg, gd = J[fg], m(J[fd])
    leg = {"X": couleur}

    def y_de(g, place):
        if place == "bas":
            return y + h0 - len(g)
        if place == "mi":
            return y + round(h0 * 0.62) - len(g) // 2
        if place == "haut":
            return y + round(h0 * 0.45) - len(g) // 2
        return y + place
    if seul != "d":
        x = xg + (w - len(gg[0])) // 2 - (ecart + 1) // 2
        t.grille(gg, x, y_de(gg, dyg), leg)
    if seul != "g":
        if rogner_d:
            gd = [l[:len(l) - rogner_d] for l in gd]
        x = xd + (w - len(J[fd][0]) + 1) // 2 + ecart // 2
        t.grille(gd, x, y_de(gd, dyd), leg)
