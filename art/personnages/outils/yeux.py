"""Yeux de l'espèce : deux ovales noirs, sans pupille, sans sourcil, sans bouche.

Un œil est un ovale plein que l'on « coupe » par une paupière (ligne droite en
haut, plus ou moins inclinée) et éventuellement par le bas. L'expression ne
passe que par : la forme de la coupe, la taille, l'écart entre les yeux et leur
hauteur relative (inclinaison de la tête). Les grilles sont construites pour
l'œil gauche de l'image ; l'œil droit est son miroir.
"""


def oeil(w=6, h=9, ext=0.0, int_=0.0, bas=0, carre=1.12):
    """Ovale w×h ; ext/int_ = hauteur de la paupière côté extérieur/intérieur
    (en pixels retirés depuis le haut) ; bas = lignes retirées en bas."""
    g = []
    for j in range(h):
        ligne = ""
        for i in range(w):
            nx = (i + 0.5 - w / 2) / (w / 2)
            ny = (j + 0.5 - h / 2) / (h / 2)
            dedans = nx * nx + ny * ny <= carre
            # œil gauche : extérieur à gauche (i = 0), intérieur à droite
            lim = ext + (int_ - ext) * (i + 0.5) / w
            if j + 0.5 < lim or j >= h - bas:
                dedans = False
            ligne += "X" if dedans else "."
        g.append(ligne)
    return g


def miroir(g):
    return [ligne[::-1] for ligne in g]


def ferme(w=6):
    """Œil fermé : un arc tourné vers le bas (paupière close)."""
    return ["X" + "." * (w - 2) + "X", "." + "X" * (w - 2) + "."]


# nom : (œil gauche, œil droit, dy gauche, dy droit, écart supplémentaire, dx tête)
def expressions(w=6, h=9):
    O = oeil(w, h)
    return {
        "neutre":    (O, O, 0, 0, 0),
        "curieux":   (O, oeil(w, h + 1), 0, -2, 0),
        "intrigue":  (O, oeil(w, h, 3.5, 3.5), 0, 0, 0),
        "triste":    (oeil(w, h, 4.5, 0.5), oeil(w, h, 4.5, 0.5), 1, 1, 0),
        "inquiet":   (oeil(w - 1, h - 1, 3.5, 0.5), oeil(w - 1, h - 1, 3.5, 0.5), 0, 0, -1),
        "effraye":   (oeil(w - 2, h + 1), oeil(w - 2, h + 1), -2, -2, 2),
        "etonne":    (oeil(w, h + 1, carre=0.98), oeil(w, h + 1, carre=0.98), -3, -3, 1),
        "fatigue":   (oeil(w, h, 4.6, 4.6), oeil(w, h, 4.6, 4.6), 0, 0, 0),
        "determine": (oeil(w, h, 0.5, 4), oeil(w, h, 0.5, 4), 0, 0, -1),
        "concentre": (oeil(w, h, 3, 5, bas=1), oeil(w, h, 3, 5, bas=1), 0, 0, -1),
        "endormi":   (ferme(w), ferme(w), h - 3, h - 3, 0),
    }


NOMS_FR = {
    "neutre": "neutre", "curieux": "curieux", "intrigue": "intrigué",
    "triste": "triste", "inquiet": "inquiet", "effraye": "effrayé",
    "etonne": "étonné", "fatigue": "fatigué", "determine": "déterminé",
    "concentre": "concentré", "endormi": "endormi",
}
ORDRE = list(NOMS_FR)


def poser_yeux(t, xg, xd, y, expr="neutre", couleur="noir", seul=None, w=6, h=9,
               rogner_d=0):
    """xg/xd = colonne gauche de chaque œil neutre ; y = haut de l'œil neutre.

    seul = 'g' ou 'd' : un seul œil (profil). rogner_d : colonnes retirées à
    droite de l'œil droit (œil lointain vu de trois-quarts).
    """
    g, d, dyg, dyd, ecart = expressions(w, h)[expr]
    leg = {"X": couleur}
    if seul != "d":
        x = xg + (w - len(g[0])) // 2 - (ecart + 1) // 2
        t.grille(g, x, y + dyg, leg)
    if seul != "g":
        dd = miroir(d)
        if rogner_d:
            dd = [l[:len(l) - rogner_d] for l in dd]
        x = xd + (w - len(d[0]) + 1) // 2 + ecart // 2
        t.grille(dd, x, y + dyd, leg)
