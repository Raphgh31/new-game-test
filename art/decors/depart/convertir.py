"""Conversion de la référence de Raph (reference.webp, 1672 × 941, générée par IA) en pixel art du jeu : 960 × 540.

La référence est faite de « pixels » d'environ 3,3 × 4 px, un peu flous. On réduit d'abord ses couleurs (96 tons pour
toute l'image, plus 24 tons chauds à part, sans quoi les fenêtres et les lanternes deviennent roses), puis chaque pixel du
jeu prend la couleur la plus fréquente de sa zone dans la référence : des bords nets, aucun flou, 120 couleurs.

    uv run --with pillow --with numpy python art/decors/depart/convertir.py   → conversion.png
"""
import os

import numpy as np
from PIL import Image

ICI = os.path.dirname(os.path.abspath(__file__))
N_TOUT, N_CHAUD = 96, 24


def mediane(px, n):
    t = Image.fromarray(px.reshape(1, -1, 3).astype(np.uint8))
    q = t.quantize(colors=n, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    return np.array(q.getpalette()[:n * 3]).reshape(n, 3)


def main():
    a = np.asarray(Image.open(os.path.join(ICI, "reference.webp")).convert("RGB")).astype(int)
    plat = a.reshape(-1, 3)
    chaud = plat[(plat[:, 0] - plat[:, 2] > 35) & (plat[:, 0] > 110)]
    pal = np.vstack([mediane(plat, N_TOUT), mediane(chaud, N_CHAUD)])
    idx = np.zeros(plat.shape[0], int)
    for i in range(0, len(plat), 200000):
        d = ((plat[i:i + 200000, None, :] - pal[None]) ** 2).sum(-1)
        idx[i:i + 200000] = d.argmin(-1)
    idx = idx.reshape(a.shape[:2])
    h, w = idx.shape
    ty = (np.arange(h) * 540 // h)[:, None].repeat(w, 1)
    tx = (np.arange(w) * 960 // w)[None, :].repeat(h, 0)
    compte = np.zeros((540, 960, len(pal)), np.int16)
    np.add.at(compte, (ty, tx, idx), 1)
    Image.fromarray(pal[compte.argmax(-1)].astype(np.uint8)).save(os.path.join(ICI, "conversion.png"))


if __name__ == "__main__":
    main()
