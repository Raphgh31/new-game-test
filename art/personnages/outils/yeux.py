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


# --- Expressions du héros, d'après le panneau « Expressions (yeux) » de la référence -------------
# Chaque œil est dessiné tel qu'il paraît dans la pose de base (tête tournée de 18°) :
# « g » = l'œil proche (à gauche de l'image), « d » = l'œil lointain, déjà plus étroit.
# Pas de miroir automatique : comme sur la référence, les deux yeux n'ont pas toujours la même forme.
# Entrée : (grille gauche, grille droite, décalage vertical gauche, décalage droite, écart en plus).
# Décalage = position du haut de l'œil par rapport au haut de l'œil neutre (négatif = plus haut).

_O6 = [".XXXX.", "XXXXXX", "XXXXXX", "XXXXXX", "XXXXXX", "XXXXXX", "XXXXXX", ".XXXX."]
_O5 = [".XXX.", "XXXXX", "XXXXX", "XXXXX", "XXXXX", "XXXXX", "XXXXX", ".XXX."]

HEROS_A = {   # A : fidèle à la référence (formes et inclinaisons relevées au pixel, ramenées à 6 × 8)
    "neutre": (_O6, _O5, 0, 0, 0),
    # réf. 3 : arcs ^ épais au sommet, la jambe gauche de chaque arc plus longue
    "content": (["..XX..", ".XXXX.", "XX..XX", "X....X", "X....."],
                [".XX..", "XXXX.", "X..XX", "X...X", "X...."], 1, 1, 0),
    # réf. 4 : yeux fermés en bol ‿, épais en bas, la pointe intérieure plus haute ; bas sur le visage
    "apaise": ([".....X", "X....X", "XX..XX", ".XXXX."],
               ["X....", "X...X", "XX.XX", ".XXX."], 4, 4, 0),
    # réf. 5 : œufs à petite pointe en haut, un peu plus bas que le neutre
    "inquiet": (["...X..", "..XXX.", ".XXXXX", "XXXXXX", "XXXXXX", "XXXXXX", "XXXXXX", ".XXXX."],
                ["..X..", ".XXX.", "XXXXX", "XXXXX", "XXXXX", "XXXXX", "XXXXX", ".XXX."], 1, 1, 0),
    # réf. 6 : gouttes effilées, la pointe longue ; les yeux descendent
    "triste": (["..X...", ".XXX..", ".XXXX.", "XXXXXX", "XXXXXX", "XXXXXX", "XXXXXX", "XXXXXX", ".XXXX."],
               ["..X..", ".XXX.", ".XXX.", "XXXXX", "XXXXX", "XXXXX", "XXXXX", "XXXXX", ".XXX."], 1, 1, 0),
    # réf. 7 : ronds ; l'œil lointain plus petit et plus haut, l'œil proche bombé en haut à gauche
    "curieux": ([".XXX..", "XXXXX.", "XXXXXX", "XXXXXX", "XXXXXX", "XXXXXX", ".XXXX."],
                [".XXX.", "XXXXX", "XXXXX", "XXXXX", "XXXXX", ".XXX."], 1, 0, 0),
    # réf. 8 : l'œil proche plissé en dôme ◠ (creux en bas à droite), l'autre ouvert ; un « ! » à côté
    "surpris": ([".XXX..", "XXXXX.", "XXXXXX", "XXX..X", "XX....", ".X...."],
                ["..X..", ".XXX.", "XXXXX", "XXXXX", "XXXXX", "XXXXX", ".XXX."], 1, 1, 0),
    # réf. 9 : gouttes dont la pointe file vers l'extérieur : le bord haut plonge vers le nez (\ /)
    "determine": ([".X....", ".XX...", ".XXXX.", "XXXXXX", "XXXXXX", "XXXXXX", "XXXXXX", ".XXXX."],
                  ["...X.", "...XX", "..XXX", ".XXXX", "XXXXX", "XXXXX", "XXXXX", ".XXX."], 0, 0, 0),
    # réf. 10 : un œil étroit, l'autre très grand et rond ; les deux remontent (comme sur la réf. : le grand à droite)
    "emerveille": ([".XX.", "XXX.", "XXXX", "XXXX", "XXXX", "XXXX", "XXXX", ".XX."],
                   ["..XXX..", ".XXXXX.", "XXXXXXX", "XXXXXXX", "XXXXXXX", "XXXXXXX", "XXXXXXX", ".XXXXX.",
                    "..XXX.."], -1, -2, 0),
}

HEROS_B = {   # B : mêmes formes, poussées pour qu'on les lise à ×1 (épaisseur, écart, hauteur)
    "neutre": (_O6, _O5, 0, 0, 0),
    "content": (["..XX..", ".XXXX.", "XXXXXX", "XX..XX", "X....X"],
                [".XX..", "XXXX.", "XXXXX", "X..XX", "X...X"], 0, 0, 0),
    "apaise": (["X....X", "XX..XX", ".XXXX."],
               ["X...X", "XX.XX", ".XXX."], 4, 4, 0),
    "inquiet": (["....X.", "...XX.", "..XXXX", ".XXXXX", "XXXXXX", "XXXXXX", "XXXXXX", ".XXXX."],
                [".X...", ".XX..", "XXXX.", "XXXXX", "XXXXX", "XXXXX", "XXXXX", ".XXX."], 1, 1, -1),
    # le coin extérieur tombe : le bord haut descend vers l'extérieur
    "triste": (["....X.", "..XXXX", ".XXXXX", "XXXXXX", "XXXXXX", "XXXXXX", ".XXXX."],
               [".X...", "XXXX.", "XXXXX", "XXXXX", "XXXXX", "XXXXX", ".XXX."], 2, 2, 0),
    "curieux": ([".XXXX.", "XXXXXX", "XXXXXX", "XXXXXX", "XXXXXX", "XXXXXX", ".XXXX."],
                [".XX.", "XXXX", "XXXX", "XXXX", ".XX."], 0, -2, 0),
    "surpris": ([".XXX..", "XXXXX.", "XXXXXX", "XXX..X", "XX....", ".X...."],
                [".XXX.", "XXXXX", "XXXXX", "XXXXX", "XXXXX", "XXXXX", "XXXXX", ".XXX."], 1, -1, 1),
    "determine": (["X.....", "XXX...", "XXXXX.", "XXXXXX", "XXXXXX", "XXXXXX", ".XXXX."],
                  ["....X", "..XXX", ".XXXX", "XXXXX", "XXXXX", "XXXXX", ".XXX."], 1, 1, -1),
    # le grand œil passe du côté proche : cohérent avec la tête tournée vers la droite
    "emerveille": (["..XXX..", ".XXXXX.", "XXXXXXX", "XXXXXXX", "XXXXXXX", "XXXXXXX", "XXXXXXX", ".XXXXX.",
                    "..XXX.."], [".XX.", "XXXX", "XXXX", "XXXX", "XXXX", "XXXX", "XXXX", ".XX."], -2, -1, 0),
}

HEROS_VARIANTES = {"A": HEROS_A, "B": HEROS_B, "C": HEROS_A}
REFLET = {"C"}   # variantes où les yeux ouverts reçoivent un pixel de lumière (haut gauche)
VARIANTE_HEROS = "A"   # retenue par Raph le 3 décembre 2026 (B et C gardées pour mémoire, planche C2)

ORDRE_HEROS = ["neutre", "content", "apaise", "inquiet", "triste", "curieux", "surpris", "determine", "emerveille"]
NOMS_HEROS = {"neutre": "neutre", "content": "content", "apaise": "apaisé", "inquiet": "inquiet",
              "triste": "triste", "curieux": "curieux", "surpris": "surpris", "determine": "déterminé",
              "emerveille": "émerveillé"}
# inclinaison de la tête (pixels au sommet) ; la variante B penche davantage
PENCHE_HEROS = {"A": {"triste": 1, "determine": -1},
                "B": {"content": 1, "apaise": 2, "inquiet": -1, "triste": 2, "curieux": 2, "determine": -2,
                      "emerveille": -1},
                "C": {"triste": 1, "determine": -1}}
MARQUE = {"surpris": "!"}   # petit signe à côté de la tête
# numéro de la tête correspondante dans le panneau de la référence (de gauche à droite, de haut en bas)
REF_HEROS = {"neutre": 2, "content": 3, "apaise": 4, "inquiet": 5, "triste": 6, "curieux": 7, "surpris": 8,
             "determine": 9, "emerveille": 10}
