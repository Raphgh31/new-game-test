"""Analyse d'une image de référence avant de peindre un décor.

    uv run --with pillow --with numpy python analyse.py <référence.png> <dossier_sortie>

Affiche la palette réduite (28 couleurs, par fréquence) et les couleurs relevées tous les 10 px sur trois
colonnes (centre, 40 %, 15 % de la largeur) ; écrit quatre zones agrandies ×3 (ref_gauche, ref_centre,
ref_droite, ref_bas) à regarder avant d'écrire le générateur.
"""
import os
import sys

import numpy as np
from PIL import Image

im = Image.open(sys.argv[1]).convert("RGB")
sortie = sys.argv[2]
a = np.asarray(im).astype(int)
h, w, _ = a.shape
print("taille", w, h, "- échelle vers 960 :", round(960 / w, 3))
q = im.quantize(colors=28, method=Image.Quantize.MEDIANCUT)
pal = q.getpalette()[:28 * 3]
for n, i in sorted(q.getcolors(), reverse=True):
    r, g, b = pal[i * 3:i * 3 + 3]
    print(f"#{r:02x}{g:02x}{b:02x} {n}")
print("--- y : centre | 40 % | 15 %")
for y in range(0, h, 10):
    print(y, *("#%02x%02x%02x" % tuple(a[y, int(w * f)]) for f in (0.5, 0.4, 0.15)))
zones = {"gauche": (0, 0, w * 0.35, h), "centre": (w * 0.28, 0, w * 0.74, h * 0.63),
         "droite": (w * 0.67, 0, w, h), "bas": (w * 0.18, h * 0.56, w * 0.84, h)}
for nom, (x0, y0, x1, y1) in zones.items():
    c = im.crop((int(x0), int(y0), int(x1), int(y1)))
    c.resize((c.width * 3, c.height * 3), Image.NEAREST).save(os.path.join(sortie, f"ref_{nom}.png"))
