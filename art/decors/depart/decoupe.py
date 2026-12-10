"""Carte des plans du lieu de départ (version du 10 décembre au soir, après le retour de Raph).

Trois plans nets, chaque objet entier dans le sien :
  0 le fond : ciel, montagnes, château, colline, brume (un seul plan : le château ne se découpe plus)
  1 le milieu : les sapins de la vallée et de droite, la forêt sombre derrière la cabane, le fond de la gorge
  2 le premier plan, fixe : la cabane, le sol, le chemin, le pont, le rebord, la barrière, le réverbère, les deux
    grands arbres qui encadrent (troncs et feuillages)
  3 devant le héros (fixe aussi) : les hautes fleurs de droite

Le premier plan et les grandes zones sont tracés à la main ; la seule séparation par la couleur est celle des sapins
(sombres) et de la brume ou de la colline (claires) derrière eux, très nette dans l'image (luminosité < 56), puis
nettoyée pour que chaque arbre soit plein. Le ciel vu entre les feuilles des grands arbres reste du fond.

    uv run --with pillow --with numpy python art/decors/depart/decoupe.py [contrôle.png]
"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

ICI = os.path.dirname(os.path.abspath(__file__))
W, H = 960, 540


def poly(*polys):
    im = Image.new("1", (W, H), 0)
    d = ImageDraw.Draw(im)
    for p in polys:
        d.polygon(p, fill=1)
    return np.array(im, bool)


def ligne_y(points):
    return np.interp(np.arange(W), [p[0] for p in points], [p[1] for p in points])


def voisins(m):
    p = np.pad(m, 1)
    return (p[:-2, 1:-1].astype(int) + p[2:, 1:-1] + p[1:-1, :-2] + p[1:-1, 2:] + p[:-2, :-2] + p[:-2, 2:]
            + p[2:, :-2] + p[2:, 2:])


def lisser(m, n=2):
    """Bouche les petits trous et retire les grains : un pixel prend la majorité de ses 8 voisins."""
    for _ in range(n):
        v = voisins(m)
        m = (m & (v >= 3)) | (~m & (v >= 6))
    return m


def composantes(m, mini):
    """Ne garde que les morceaux d'au moins `mini` pixels (4-connexité)."""
    lab = np.zeros(m.shape, np.int32)
    garde = np.zeros_like(m)
    n = 0
    for y0, x0 in zip(*np.nonzero(m)):
        if lab[y0, x0]:
            continue
        n += 1
        pile = [(y0, x0)]
        lab[y0, x0] = n
        pts = []
        while pile:
            y, x = pile.pop()
            pts.append((y, x))
            for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                yy, xx = y + dy, x + dx
                if 0 <= yy < H and 0 <= xx < W and m[yy, xx] and not lab[yy, xx]:
                    lab[yy, xx] = n
                    pile.append((yy, xx))
        if len(pts) >= mini:
            ys, xs = zip(*pts)
            garde[list(ys), list(xs)] = True
    return garde


def carte(img):
    a = img.astype(int)
    R, G, B = a[..., 0], a[..., 1], a[..., 2]
    Lum = 0.3 * R + 0.59 * G + 0.11 * B
    Y, X = np.mgrid[0:H, 0:W]
    ciel_clair = (Lum > 105) & ~((G > R) & (G > B))      # du ciel ou de la brume, pas une feuille éclairée
    p = np.zeros((H, W), np.uint8)                        # tout est du fond par défaut

    # ---- le milieu
    foret_g = poly([(0, 0), (500, 0), (500, 240), (470, 300), (430, 345), (0, 345)])
    vallee = poly([(424, 150), (800, 150), (800, 236), (720, 236), (720, 420), (424, 420)])
    droite = poly([(792, 236), (880, 236), (880, 390), (700, 390), (700, 318), (792, 304)]) | \
        poly([(812, 80), (912, 80), (912, 330), (812, 330)])   # pas la falaise ni la cascade du château (fond)
    sapins = (vallee & (Lum < 56)) | (droite & ~ciel_clair & ((X >= 816) | (Y >= 318) | (Lum < 56)))   # à droite : tous les arbres
    sapins = composantes(lisser(sapins, 2), 60)
    milieu = (foret_g & ~ciel_clair) | sapins
    gorge = poly([(572, 404), (712, 404), (712, 540), (572, 540)])
    milieu |= gorge
    p[milieu] = 1

    # ---- le premier plan (fixe) : tracé à la main
    sol = ligne_y([(0, 262), (60, 262), (96, 300), (120, 330), (414, 340), (440, 336), (500, 336),
                   (540, 340), (566, 372), (576, 384), (706, 384), (716, 336), (880, 330), (960, 330)])
    devant = (Y >= sol[None, :]) & ~gorge
    cabane = poly([(116, 268), (150, 214), (180, 196), (180, 156), (230, 156), (230, 186), (298, 176),
                   (316, 174), (336, 190), (372, 224), (414, 264), (414, 282), (408, 282), (408, 346), (116, 346)])
    corde = poly([(408, 282), (482, 282), (482, 346), (408, 346)]) & (Lum > 60)
    poteaux = poly([(410, 278), (418, 278), (418, 350), (410, 350)]) | poly([(474, 278), (482, 278), (482, 350), (474, 350)])
    pont = poly([(572, 392), (712, 392), (712, 404), (700, 404), (680, 448), (668, 448), (690, 404),
                 (596, 404), (610, 448), (598, 448), (586, 404), (572, 404)])
    reverbere = poly([(816, 268), (866, 268), (866, 378), (816, 378)]) & ((Lum < 70) | (R > 150))
    barriere = poly([(704, 316), (860, 316), (860, 384), (704, 384)]) & (R > B) & (Lum < 120)
    # les deux grands arbres qui encadrent : tronc et feuillage, sauf le ciel vu entre les feuilles
    arbre_g = poly([(0, 0), (360, 0), (360, 30), (320, 70), (250, 120), (170, 150), (120, 170), (96, 230),
                    (80, 300), (70, 340), (0, 340)])
    arbre_d = poly([(760, 0), (960, 0), (960, 400), (918, 400), (918, 150), (900, 120), (860, 110), (800, 80),
                    (770, 50)])
    # les deux grands arbres entiers, sauf le ciel vu entre les feuilles (la couture avec la forêt du milieu ne se
    # voit pas : premier plan et milieu partagent la même palette, plans.py)
    premier = devant | cabane | corde | poteaux | pont | reverbere | barriere | ((arbre_g | arbre_d) & ~ciel_clair)
    p[premier] = 2
    # ---- devant le héros : les hautes fleurs de droite (fleurs claires et leurs tiges)
    fleurs = poly([(856, 290), (960, 290), (960, 440), (856, 440)]) & \
        (((R > 120) & (B > 120)) | ((G > B + 4) & (Lum > 52)))
    p[fleurs] = 3
    return p


TEINTES = np.array([[255, 120, 200], [60, 200, 255], [255, 255, 255], [255, 60, 60]])


def main():
    img = np.asarray(Image.open(os.path.join(ICI, "allegee.png")).convert("RGB"))
    p = carte(img)
    Image.fromarray(p).save(os.path.join(ICI, "profondeurs.png"))
    ctl = (img * 0.45 + TEINTES[p] * 0.55).astype(np.uint8)
    Image.fromarray(ctl).save(sys.argv[1] if len(sys.argv) > 1 else os.path.join(ICI, "profondeurs-controle.png"))
    for k in range(4):
        print(k, int((p == k).sum()))


if __name__ == "__main__":
    main()
