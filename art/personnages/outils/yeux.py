"""Yeux de l'espèce : deux ovales noirs, sans pupille, sans sourcil, sans bouche.

L'expression ne passe que par la forme de chaque œil (paupière coupée en haut
ou en bas), sa taille, l'écart entre les yeux et leur hauteur relative.
Chaque expression donne : (œil gauche, œil droit, dy gauche, dy droit, écart).
Les grilles sont écrites pour l'œil gauche de l'image ; l'œil droit est son miroir.
"""

O = [".XXX.", "XXXXX", "XXXXX", "XXXXX", "XXXXX", "XXXXX", ".XXX."]
GRAND = [".XXX.", "XXXXX", "XXXXX", "XXXXX", "XXXXX", "XXXXX", "XXXXX", ".XXX."]
PLISSE = ["XXXXX", "XXXXX", "XXXXX", ".XXX."]
MI_CLOS = ["XXXXX", "XXXXX", ".XXX."]
TRISTE = ["...XX", "..XXX", ".XXXX", "XXXXX", "XXXXX", ".XXX."]   # tombe vers l'extérieur
INQUIET = ["..XX", ".XXX", "XXXX", "XXXX", ".XX."]
DETERMINE = ["XX...", "XXXX.", "XXXXX", "XXXXX", "XXXXX", ".XXX."]  # plonge vers l'intérieur
CONCENTRE = ["XXX..", "XXXXX", "XXXXX", ".XXX."]
ETROIT = [".X.", "XXX", "XXX", "XXX", "XXX", "XXX", ".X."]
FERME = ["X...X", ".XXX."]

def miroir(g):
    return [ligne[::-1] for ligne in g]


# nom : (gauche, droit, dy gauche, dy droit, écart supplémentaire)
EXPRESSIONS = {
    "neutre":    (O, O, 0, 0, 0),
    "curieux":   (O, GRAND, 0, -2, 0),
    "intrigue":  (O, PLISSE, 0, 2, 0),
    "triste":    (TRISTE, TRISTE, 1, 1, 0),
    "inquiet":   (INQUIET, INQUIET, 0, 0, -1),
    "effraye":   (ETROIT, ETROIT, -1, -1, 2),
    "etonne":    (GRAND, GRAND, -2, -2, 1),
    "fatigue":   (MI_CLOS, MI_CLOS, 4, 4, 0),
    "determine": (DETERMINE, DETERMINE, 1, 1, -1),
    "concentre": (CONCENTRE, CONCENTRE, 3, 3, -1),
    "endormi":   (FERME, FERME, 5, 5, 0),
}

NOMS_FR = {
    "neutre": "neutre", "curieux": "curieux", "intrigue": "intrigué",
    "triste": "triste", "inquiet": "inquiet", "effraye": "effrayé",
    "etonne": "étonné", "fatigue": "fatigué", "determine": "déterminé",
    "concentre": "concentré", "endormi": "endormi",
}


def poser_yeux(t, xg, xd, y, expr="neutre", couleur="noir", seul=None, larg=5):
    """Pose les yeux ; xg/xd = colonne gauche de chaque œil neutre, y = haut de l'œil neutre.

    seul = 'g' ou 'd' pour ne poser qu'un œil (vue de profil).
    """
    g, d, dyg, dyd, ecart = EXPRESSIONS[expr]
    leg = {"X": couleur}
    if seul != "d":
        t.grille(g, xg + (larg - len(g[0])) // 2 - (ecart + 1) // 2, y + dyg, leg)
    if seul != "g":
        t.grille(miroir(d), xd + (larg - len(d[0]) + 1) // 2 + ecart // 2, y + dyd, leg)
