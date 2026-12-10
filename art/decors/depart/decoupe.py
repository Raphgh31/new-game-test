"""Carte des profondeurs du lieu de départ : à chaque pixel de conversion.png, son plan de parallaxe.

0 ciel et montagnes · 1 château et colline · 2 vallée (sapins, brume) · 3 forêt sombre et gorge
4 le plan du héros (cabane, plateau, pont, rebord, troncs) · 5 devant le héros (feuillages éclairés, hautes fleurs)

Formes tracées à la main sur la grille de 16 px, affinées par la couleur (le ciel vu entre les feuilles reste du ciel,
les feuilles éclairées passent devant, le château se lit sombre sur le ciel clair).

    uv run --with pillow --with numpy python art/decors/depart/decoupe.py  → profondeurs.png (+ contrôle)
"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

ICI = os.path.dirname(os.path.abspath(__file__))
W, H = 960, 540


def masque_poly(*polys):
    im = Image.new("1", (W, H), 0)
    d = ImageDraw.Draw(im)
    for p in polys:
        d.polygon(p, fill=1)
    return np.array(im, bool)


def ligne_y(points):
    xs = np.arange(W)
    return np.interp(xs, [p[0] for p in points], [p[1] for p in points])


def carte(img):
    a = img.astype(int)
    R, G, B = a[..., 0], a[..., 1], a[..., 2]
    Lum = 0.3 * R + 0.59 * G + 0.11 * B
    Y, X = np.mgrid[0:H, 0:W]
    prof = np.full((H, W), 3, np.uint8)

    # ---- le lointain (au-dessus de la ligne de crête de la colline et du château) : ciel et montagnes
    crete = ligne_y([(0, 150), (420, 150), (440, 232), (500, 226), (560, 214), (600, 202), (640, 192),
                     (680, 182), (700, 178), (870, 178), (890, 196), (960, 196)])
    loin = masque_poly([(424, 0), (960, 0), (960, 330), (424, 330)])
    prof[loin & (Y < crete[None, :])] = 0
    # le château : sombre sur le ciel clair
    zone_ch = masque_poly([(690, 84), (870, 84), (870, 182), (690, 182)])
    prof[zone_ch & (Lum < 112)] = 1
    prof[loin & (Y >= crete[None, :])] = 1
    # ---- la vallée : sapins sombres et brume du milieu, devant la colline
    vallee = masque_poly([(424, 150), (780, 150), (780, 420), (424, 420)])
    sapins = vallee & (Lum < 78) & (B > R) & (Y > 160)
    prof[sapins] = 2
    prof[vallee & (Y > 300)] = 2
    # les sapins de droite (devant la colline, derrière le grand arbre)
    droite = masque_poly([(820, 100), (905, 100), (905, 330), (820, 330)])
    prof[droite & (Lum < 82) & (B > R)] = 2
    # ---- la forêt sombre : à gauche derrière la cabane, à droite derrière le rebord, et le fond de la gorge
    prof[(X < 424) & (Y < 360)] = 3
    prof[masque_poly([(424, 0), (500, 0), (500, 240), (424, 240)]) & (Lum < 72) & (Y < crete[None, :] + 40)] = 3
    boite = masque_poly([(700, 236), (880, 236), (880, 380), (700, 380)])
    prof[boite & (Lum >= 92)] = 2                                  # la brume
    prof[boite & (Lum < 92) & (X >= 786)] = 3                      # les arbres sombres de droite
    prof[boite & (Lum < 92) & (X < 786) & (Y >= 300)] = 3
    prof[masque_poly([(732, 200), (796, 200), (796, 300), (732, 300)]) & (Lum < 140)] = 1   # falaise et cascade
    # le ciel vu entre les feuilles, en haut à gauche et à droite : il reste du ciel
    ciel_trou = (Lum > 120) & (B > G) & (Y < 240) & ((X > 300) | (Y < 120))
    prof[ciel_trou & (X < 440)] = 0
    prof[ciel_trou & (X > 790)] = 0
    gorge = masque_poly([(576, 404), (708, 404), (708, 540), (576, 540)])
    prof[gorge] = 3

    # ---- le plan du héros
    sol = ligne_y([(0, 262), (60, 262), (96, 300), (120, 330), (414, 340), (440, 336), (500, 336),
                   (540, 340), (566, 372), (576, 384), (706, 384), (716, 336), (880, 330), (960, 330)])
    jeu = (Y >= sol[None, :]) & ~gorge
    cabane = masque_poly([(116, 268), (150, 214), (180, 196), (180, 156), (230, 156), (230, 186), (298, 176),
                          (316, 174), (336, 190), (372, 224), (414, 264), (414, 282), (408, 282), (408, 346),
                          (116, 346)])
    corde = masque_poly([(408, 282), (482, 282), (482, 346), (408, 346)]) & (Lum > 60)
    poteaux = masque_poly([(410, 278), (418, 278), (418, 350), (410, 350)]) | \
        masque_poly([(474, 278), (482, 278), (482, 350), (474, 350)])
    pont = masque_poly([(572, 392), (712, 392), (712, 404), (700, 404), (680, 448), (668, 448), (690, 404),
                        (596, 404), (610, 448), (598, 448), (586, 404), (572, 404)])
    reverbere = masque_poly([(816, 268), (866, 268), (866, 378), (816, 378)]) & ((Lum < 70) | (R > 150))
    barriere = masque_poly([(704, 316), (860, 316), (860, 384), (704, 384)]) & (R > B) & (Lum < 120)
    troncs = masque_poly([(0, 80), (72, 100), (60, 260), (74, 330), (0, 340)]) | \
        masque_poly([(896, 70), (960, 40), (960, 340), (884, 340)])
    prof[jeu | cabane | corde | poteaux | pont | reverbere | barriere] = 4
    prof[troncs & (Lum < 95) & (R >= B - 25)] = 4
    # ---- devant le héros : feuillages éclairés des deux grands arbres, hautes fleurs de droite
    feuilles = (G > B + 4) & (G > R) & (Lum > 52)
    prof[masque_poly([(0, 0), (440, 0), (440, 170), (0, 260)]) & feuilles] = 5
    haut_droit = masque_poly([(780, 0), (960, 0), (960, 300), (880, 300), (790, 120)])
    prof[haut_droit & feuilles] = 5
    prof[masque_poly([(770, 0), (960, 0), (960, 70), (900, 140), (800, 110), (770, 60)]) & (Lum < 60)] = 5
    fleurs_d = masque_poly([(856, 290), (960, 290), (960, 440), (856, 440)]) & \
        (((R > 120) & (B > 120)) | ((G > B + 4) & (Lum > 52)))
    prof[fleurs_d] = 5
    # 9 : à effacer (la fumée de la cheminée, remplacée par une fumée animée) : comblé comme la forêt
    fumee = masque_poly([(168, 80), (250, 80), (250, 162), (168, 162)]) & (Lum > 70) & (np.abs(R - B) < 40)
    prof[fumee] = 9
    return prof


TEINTES = np.array([[255, 120, 200], [255, 200, 60], [60, 200, 255], [80, 255, 120], [255, 255, 255], [255, 60, 60],
                    [0, 0, 0], [0, 0, 0], [0, 0, 0], [0, 0, 0]])


def main():
    img = np.asarray(Image.open(os.path.join(ICI, "conversion.png")).convert("RGB"))
    p = carte(img)
    Image.fromarray(p).save(os.path.join(ICI, "profondeurs.png"))
    ctl = (img * 0.45 + TEINTES[p] * 0.55).astype(np.uint8)
    Image.fromarray(ctl).save(sys.argv[1] if len(sys.argv) > 1 else os.path.join(ICI, "profondeurs-controle.png"))
    for k in (0, 1, 2, 3, 4, 5, 9):
        print(k, int((p == k).sum()))


if __name__ == "__main__":
    main()
