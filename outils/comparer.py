#!/usr/bin/env python3
"""Planche de variantes côte à côte : une rangée par variante, une colonne par image, gros plan et taille réelle.

  python3 outils/comparer.py -i MONTEE:0,SOMMET:1 \
      -v "actuel=" -v "pli 70 %=mv.TUNIQUE_CUISSE=0.7" -v "jambes 5/4=mv.LARG_JAMBE=(5,4); mv.BOUT_JAMBE=2" \
      -c 26,52,70,96 -z 6 -o /tmp/verif/variantes.png

Les réglages sont des constantes de module (mv = mouvement, ori = orientation, ah = anim_heros),
remises à leur valeur après chaque rangée. Rien n'est écrit dans le dépôt.
"""
import argparse
import os
from PIL import Image, ImageDraw
import _commun as c

p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
p.add_argument("-i", "--images", required=True, help="poses : ANIM:i,ANIM:i,…")
p.add_argument("-v", "--variante", action="append", default=[], help="« nom=réglages » (répéter) ; sans : l'actuel")
p.add_argument("-c", "--cadre", default="13,24,83,96", help="x0,y0,x1,y1 dans la cellule 96×96 (pieds en 48,93)")
p.add_argument("-z", "--zoom", type=int, default=5)
p.add_argument("-o", "--sortie", default="/tmp/verif/variantes.png")
a = p.parse_args()

images = a.images.split(",")
variantes = [v.split("=", 1) for v in a.variante] or [["actuel", ""]]
x0, y0, x1, y1 = map(int, a.cadre.split(","))
cw, ch, Z = (x1 - x0) * a.zoom, (y1 - y0) * a.zoom, a.zoom
marge = 170
im = Image.new("RGB", (marge + len(images) * (cw + 10), 22 + len(variantes) * (ch + 12)), (226, 222, 212))
d = ImageDraw.Draw(im)
for k, spec in enumerate(images):
    d.text((marge + k * (cw + 10) + 4, 4), spec.lower(), fill=(30, 30, 30))
for r, (nom, reglages) in enumerate(variantes):
    anciens = c.appliquer(reglages)
    try:
        y = 22 + r * (ch + 12)
        d.text((6, y + ch // 2), nom, fill=(30, 30, 30))
        for k, spec in enumerate(images):
            sp = c.dessiner(spec).image()
            gros = sp.crop((x0, y0, x1, y1)).resize((cw, ch), Image.NEAREST)
            x = marge + k * (cw + 10)
            im.paste(gros, (x, y), gros)
            petit = sp.crop((x0, y0, x1, y1))
            im.paste(petit, (x + cw - petit.width - 2, y + ch - petit.height - 2), petit)
    finally:
        c.retablir(anciens)
os.makedirs(os.path.dirname(os.path.abspath(a.sortie)), exist_ok=True)
im.save(a.sortie)
print(a.sortie)
