"""Le grand manteau noir (années 1980), beaucoup trop grand pour l'enfant.

Analyse des références (manteau long noir, trench sur cintre) :
- col relevé qui monte derrière la tête ; revers crantés en V jusqu'à mi-poitrine ;
- double rangée de boutons ; épaules carrées (épaulettes des années 1980) ;
- manches longues qui pendent un peu à l'écart du corps, patte au poignet ;
- coupe droite, presque en boîte, ourlet sous le genou.

Appliqué à l'enfant, « naturellement mal mis » :
- les coutures d'épaule tombent loin au-delà de ses épaules : les épaulettes
  débordent en marches carrées, des deux côtés ;
- il est **boutonné de travers** (un bouton dans la mauvaise boutonnière) : le
  côté arrière remonte d'un cran, l'épaule avant glisse, l'ourlet descend en
  diagonale, plus bas derrière (sous le genou) que devant ;
- les manches vides pendent plus bas que ses mains, qu'on ne voit jamais ;
  au bout, l'ouverture montre la doublure bordeaux passé ;
- en course, ses bras partent en arrière et les manches traînent derrière lui.

Noir « chaud » (brun-noir) pour rester du côté de la surface et se détacher du
feutre, qui est un noir froid. Lettres comme dans habits.py, plus :
  K   creux le plus sombre (plis profonds, intérieur des manches)
  R   reflet sur l'arête des épaulettes et des plis
"""
from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import habits as Hb  # noqa: E402
import peuple as P  # noqa: E402

XY = (8, 24)    # coin haut-gauche du dessin : col derrière la nuque

NOIR = dict(vK="#0f0b0c", vD="#171213", vA="#221a1a", vB="#2f2523", vC="#43372f", vR="#5c4b40",
            vE="#3e1c20", vF="#5c2a2d", vG="#7a3a3a",            # doublure bordeaux passé
            vH="#58482f", vI="#77633f", vJ="#957d52")            # sa propre tunique, ocre chaud

# Les rangées vont de y = 26 (col) à y = 44 (bas du pan arrière).
# Colonne 0 = x 8 ; manche arrière x 8-11, corps x 13-26, manche avant x 27-31.

BOUTONNE = """.....A..................
....DAB.................
....DABC..............R.
....DABC.............BCK
...DAABRCCKHIKCRBBBBCCK.
..RRRRRBBBCCKIJKCBBBBCC.
.RBBBBBBBBBBCKIKCRRRRRRR
DABBKDABBBBBBCKKCBBBBBBC
DABBKDABBBBBBBBKBBBKDABC
DABBKDABBBBBKRBKBBBKDABC
DABBKDABBKRBBBBBBBBKDABC
DABBKDABBBBBBBBBBBBKDABC
DABBKDABBKRBBBBBBBBKDABC
DRRRKDABBBBBBBBBBBBKDABC
DABBKDABBBBBKRBBBBBKDRRR
DRRRKDAABKRBBBBBBBBKDABC
DABBKDABBBBBBBBBBBBKDRRR
KEFFKDABBBBBBBBBBKKKDABBC
.KKK.DAABBBBBBBK...KDABBC
.....DAABBBBBK.....KEFFFK
.....DAABBK.........KKKK.
.....DAK.................
"""

# Ouvert, col relevé : les deux pans pendent, la chemise se voit au milieu ;
# l'ourlet reste en biais (le manteau tombe plus d'un côté que de l'autre).
OUVERT = """.....A..................
....DAB.................
....DABC..............R.
....DABC.............BCK
...DAABRCCKHIKCRBBBBCCK.
..RRRRRBBBCCKIJKCBBBBCC.
.RBBBBBBBBBBCKIJKCRRRRRR
DABBKDABBBBBCKHIKCBBBBBC
DABBKDABBBBBBKHIKCBBKDBC
DABBKDABBBBBBKHIKBBBKDBC
DABBKDABBBBBBKHIKBBBKDBC
DABBKDABBBBBBKHHIKBBKDBC
DABBKDABBBBBBKHHIKBBKDBC
DRRRKDABBBBBBKHHIKBBKDBC
DABBKDABBBBBBKHHIKBBKRRR
DRRRKDAABBBBBKHHIKBBKDBC
DABBKDABBBBBBKHHIKBBKRRR
KEFFKDABBBBBBKKHIKBKKDBBC
.KKK.DAABBBBBK..KBK.KDBBC
.....DAABBBBBK......KEFFK
.....DAABBK.........KKKK.
.....DAK.................
"""

# Épaule qui glisse : le manteau tombe de l'épaule avant ; la manche avant
# commence plus bas et pend encore plus long, l'ourlet penche davantage.
GLISSE = """.....A..................
....DAB.................
....DABC................
....DABC................
...DAABRCCKHIKCRBBBC....
..RRRRRBBBCCKIJKCBBBBC..
.RBBBBBBBBBBCKIKCBBBBBC.
DABBKDABBBBBBCKKCBBBBBBR
DABBKDABBBBBBBBKBBBRRRRC
DABBKDABBBBBKRBKBBKDABBC
DABBKDABBKRBBBBBBBKDABBC
DABBKDABBBBBBBBBBBKDABBC
DABBKDABBKRBBBBBBBKDABBC
DRRRKDABBBBBBBBBBBKDABBC
DABBKDABBBBBKRBBBBKDABBC
DRRRKDAABKRBBBBBBBKDRRRC
DABBKDABBBBBBBBBBBKDABBC
KEFFKDABBBBBBBBBKKKDRRRC
.KKK.DAABBBBBBBK..KDABBC
.....DAABBBBBK....KDABBC
.....DAABBK.......KEFFFK
.....DAK...........KKKK.
"""


# Ouvert et penché (retenu le 2 décembre, d'après la première référence) :
# le manteau glisse de l'épaule avant. L'épaule arrière reste haute (y 27),
# l'avant tombe (y 31) ; l'ourlet penche du même côté. Ouvert du col à
# l'ourlet : on voit son petit corps (tunique chaude) et, autour, le vide
# sombre de l'intérieur du manteau ; ses jambes y apparaissent en bas.
# Colonnes : manche arrière x 8-11, pan arrière x 13-16, tunique x 18-22,
# pan avant x 24-25, manche avant x 27-32.
PENCHE = """
....DA...................
....DAB..................
...DAABC.................
.RRRDAABC................
RBBBBDAABC...........R...
DABBBDAABKHIIJKCRR..BCK..
DABBKDAABKHIIJKBBBRRBCK..
DABBKDARBKHIIJKBBBBBRRRR.
DABBKDARBEHIIIJKBBBBBBBBR
DABBKDARBEHIIIJEBBKDAABBC
DABBKDABBEHIIIJEBBKDABBBC
DABBKDABBEHIIIJEBRKDABBBC
DRRRKDABBEHIIIJEBRKDABBBC
DABBKDABBEHHIIJEBRKDABBBC
DRRRKDAABEHHIIJEBBKDRRRRC
DABBKDABBEKKKKKEBBKDABBBC
KEFFKDABBEKKKKKEBBKDRRRRC
.KKK.DABBEKKKKKEBBKDABBBC
.....DAABEKKKKKEBBKKEFFFK
.......KKKEKKKKEBBK.KKKK.
...........KKKKEBBK......
................DBK......
"""


def _cisaille(txt, k, pivot=12):
    """Penche davantage (k > 0) ou moins (k < 0) : chaque colonne descend de
    round((i - pivot) * k) rangées. La tunique, près du pivot, ne bouge pas."""
    rows = txt.strip("\n").split("\n")
    w = max(len(r) for r in rows)
    grille = [list(r.ljust(w, ".")) for r in rows]
    h = len(grille) + 4
    out = [["."] * w for _ in range(h)]
    for i in range(w):
        d = round((i - pivot) * k)
        for j in range(len(grille)):
            if grille[j][i] != "." and 0 <= j + d + 2 < h:
                out[j + d + 2][i] = grille[j][i]
    return "\n".join("".join(r) for r in out), -2


def ceinture(t):
    """La ceinture défaite : passée dans un seul passant, elle pend au côté."""
    Hb._dessin(t, """
CRRC
.BC.
.BC.
.B..
.BC.
.B..
..C.
""", 12, 37)


def manteau(forme=PENCHE, avec_ceinture=False, couleurs=NOIR, bas="bandes", penche=0.0):
    def dessiner(t):
        dy = 0
        txt = forme
        if penche:
            txt, dy = _cisaille(forme, penche)
        Hb._dessin(t, txt, XY[0], XY[1] + dy)
        # les jambes passent devant l'intérieur sombre du manteau, derrière les pans
        interieur = ("vK", "vE", "vF", ".")
        for k, x in enumerate(Hb.JAMBES):
            j = P.Toile(t.w, t.h)
            Hb.jambe(j, x, 40, bas, arriere=(k == 0))
            ys, xs = (j.g != ".").nonzero()
            for y, xx in zip(ys, xs):
                if t.g[y, xx] in interieur:
                    t.g[y, xx] = j.g[y, xx]
        if avec_ceinture:
            ceinture(t)
        pal = dict(couleurs)
        pal.update(zip(("b1", "b2", "b3"), Hb.BAS[bas][1]))
        return pal
    return dessiner


def heros(forme=PENCHE, avec_ceinture=False, couleurs=NOIR, bas="bandes", detail_nom="aucun", penche=0.0):
    tenue = manteau(forme, avec_ceinture, couleurs, bas, penche)

    def avec_detail(t):
        pal = tenue(t)
        if detail_nom != "aucun":
            Hb.detail(t, detail_nom)
            pal.update(Hb.DETAILS[detail_nom][1])
        return pal
    return P.enfant_surface(tenue=avec_detail)


# ------------------------------------------------------------------ course (esquisse)
# Une image de course, pour juger l'idée : le corps penche en avant, les bras
# partent en arrière et les deux manches vides flottent à l'horizontale
# derrière lui ; le pan du manteau s'ouvre vers l'arrière. Tête et chapeau du
# repos, avancés de 5 px. Coordonnées absolues (toile de 60 px).
COURSE = """
..................DAABRCCKHIKCRBBCK.....
................RRRRRBBBCKIJKKCBBBBC....
...............RBBBBBBBBBKIJKCBBBBBBC...
.KKKK..KKKDDDAAABBBBBBBBBKHIKBBBBBBBC...
KEFFKDDAAAABBBBRRRBBBBBBBKHIKBBBBBBBC...
KFFFKAABBBRRRBBBBBBBBBBBBKHIKRBBBBBBC...
.KKKKDDDAAAABBBBBBKKKBBBBKHIKBBBBBBC....
....KKKK..KKKDDAAABBBBBBBKHIKBKRBBBC....
...KKKK...KKDDAABBBBBBBBBKKKKBBBBBBC....
..KEFFKDDAAABBBRRBBBBBBBBKKKKBBKRBBC....
..KFFFKAABBRRBBBBBBBBBBBBBBBBBBBBBC.....
...KKKKDDDAAAAKKK..DAABBBBBBBBBBBC......
..............DDDAABBBBBBBBBBBBC........
..........DDDDAAAB.....BBBBBBBK.........
........DDAAK...........................
"""
JAMBES_COURSE = """
....................lmn......lmn........
..................llmn........lmn.......
................llmmn..........lmn......
..............llmn..............lmn.....
..............ll.................lmnn...
..................................llmmn.
"""


def course(dx=5):
    """Esquisse de course : renvoie (grille, palette)."""
    g, pal = P.enfant_surface(tenue=lambda t: {}, ombrelle=True)
    t = P.Toile(60, 60)
    ombrelle = ("u", "U", "z", "Q", "x", "X", "n")
    # 1. l'ombrelle, dans le dos
    for y in range(g.shape[0]):
        for x in range(g.shape[1]):
            if g[y, x] in ombrelle:
                t.put(x + dx, y, g[y, x])
    # 2. jambes en foulée, puis le manteau
    Hb._dessin(t, JAMBES_COURSE, 0, 40, lettres={"l": "b1", "m": "b2", "n": "b3"})
    Hb._dessin(t, COURSE, 0, 28)
    # 3. tête et chapeau du repos
    for y in range(29):
        for x in range(g.shape[1]):
            if g[y, x] not in (".", "o") + ombrelle:
                t.put(x + dx, y, g[y, x])
    t.contour()
    pal = dict(pal)
    pal.update(NOIR)
    pal.update(zip(("b1", "b2", "b3"), Hb.BAS["bandes"][1]))
    return t.g, pal


VARIANTES = [
    ("Ouvert, penché (proposé)", dict()),
    ("Penché léger", dict(penche=-0.12)),
    ("Penché fort", dict(penche=0.12)),
    ("Avec le lange du berceau", dict(detail_nom="lange")),
    ("Ceinture défaite qui pend", dict(avec_ceinture=True)),
    ("Bottes trop grandes", dict(bas="bottes")),
    ("Avant : boutonné de travers", dict(forme=BOUTONNE)),
]
