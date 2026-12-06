#!/usr/bin/env python3
"""Relevé au pixel, en texte, de poses côte à côte (pour comparer deux dessins ligne par ligne).

  python3 outils/pixels.py REPOS:0,MARCHE:2 [-l 56,94] [-x 30,62] [-r "mv.TUNIQUE_CUISSE=0.7"]

Une lettre par couleur de la palette (légende en tête) ; « . » = transparent.
"""
import argparse
import _commun as c

LETTRES = {"brun_f": "F", "brun": "b", "brun_cl": "c", "contour": "#", "beige": "e", "taupe": "p", "or": "$",
           "ivoire_ch": "h", "ivoire_ch_o": "H", "creme": "C", "rousseur": "R", "noir": "N", "ivoire_fr": "i",
           "ivoire_fr_o": "o", "reflet": "r", "gris_doux": "g", "pierre": "s", "pierre_cl": "S", "ardoise": "a",
           "anthracite": "A"}
p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
p.add_argument("images")
p.add_argument("-l", "--lignes", default="20,95")
p.add_argument("-x", "--colonnes", default="24,72")
p.add_argument("-r", "--reglages", default="")
a = p.parse_args()
y0, y1 = map(int, a.lignes.split(","))
x0, x1 = map(int, a.colonnes.split(","))
c.appliquer(a.reglages)
toiles = [(n, c.dessiner(n)) for n in a.images.split(",")]
print("légende : " + "  ".join(f"{v}={k}" for k, v in LETTRES.items()))
w = x1 - x0
print("    " + "    ".join(f"{n:<{w}}" for n, _ in toiles))
for y in range(y0, y1):
    print(f"{y:3d} " + "    ".join("".join(LETTRES.get(t.c[y, x], "?") if t.c[y, x] is not None else "."
                                           for x in range(x0, x1)) for _, t in toiles))
