"""Vue rapprochée d'une zone : référence (ramenée à 960×540) à gauche, rendu à droite, agrandies ×k.

    uv run --with pillow python comparer.py <rendu.png> <référence.png> <sortie.png> x0 y0 x1 y1 [k=2]

Les coordonnées sont celles du jeu (960×540). Regarder ces vues zone par zone : la vignette entière trompe.
"""
import sys

from PIL import Image

rendu = Image.open(sys.argv[1]).convert("RGB")
ref = Image.open(sys.argv[2]).convert("RGB").resize(rendu.size, Image.NEAREST)
x0, y0, x1, y1 = map(int, sys.argv[4:8])
k = int(sys.argv[8]) if len(sys.argv) > 8 else 2
lw, lh = (x1 - x0) * k, (y1 - y0) * k
out = Image.new("RGB", (lw * 2 + 6, lh), (255, 0, 255))
out.paste(ref.crop((x0, y0, x1, y1)).resize((lw, lh), Image.NEAREST), (0, 0))
out.paste(rendu.crop((x0, y0, x1, y1)).resize((lw, lh), Image.NEAREST), (lw + 6, 0))
out.save(sys.argv[3])
