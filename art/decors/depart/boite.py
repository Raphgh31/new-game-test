"""La boîte d'éléments de l'aube (10 décembre, retour de Raph : « fais-le dans l'optique de pouvoir refaire ces décors
plus tard dans le monde, mais différemment »).

Chaque élément du lieu de départ allégé est découpé avec son plan (decoupe.py) et un fond transparent :
art/decors/boite/aube/<élément>.png, plus boite.json (plan d'origine, taille, d'où il vient) et une planche de
présentation. Pour une autre salle de la gorge à l'aube, on recompose ces éléments (déplacés, répétés, retournés,
rapprochés ou éloignés d'un plan) au lieu de repartir d'une image.

    uv run --with pillow --with numpy python art/decors/depart/boite.py
"""
import json
import os

import numpy as np
from PIL import Image, ImageDraw

ICI = os.path.dirname(os.path.abspath(__file__))
SORTIE = os.path.join(os.path.dirname(ICI), "boite", "aube")
PLAN = {0: "fond", 1: "milieu", 2: "premier", 3: "devant"}

# nom : (boîte x0, y0, x1, y1 dans l'écran, plans gardés, description)
ELEMENTS = {
    "cabane": ((112, 150, 416, 350), (2,), "la cabane du héros, perron et cheminée (sans fumée)"),
    "grand_arbre_gauche": ((0, 0, 360, 345), (2,), "grand feuillu d'encadrement, tronc noueux et couronne éclairée"),
    "grand_arbre_droit": ((760, 0, 960, 400), (2,), "grand arbre d'encadrement, tronc et branches en contre-jour"),
    "pont": ((570, 390, 714, 452), (2,), "petit pont de planches et ses jambes de force"),
    "reverbere": ((814, 266, 868, 380), (2,), "réverbère à lanterne (lueur animée en jeu)"),
    "barriere": ((704, 316, 812, 384), (2,), "barrière de bois et poteau indicateur"),
    "corde_a_linge": ((406, 276, 486, 352), (2,), "deux perches, une corde, un drap"),
    "rocher_mousse_1": ((128, 398, 252, 500), (2,), "gros bloc de falaise moussu"),
    "rocher_mousse_2": ((436, 446, 576, 540), (2,), "bloc de falaise au dessus plat moussu"),
    "rocher_rond": ((752, 416, 944, 540), (2,), "rocher rond couvert de mousse"),
    "champignons": ((56, 436, 132, 486), (2,), "deux amanites"),
    "lupins": ((856, 288, 960, 444), (3,), "touffe de lupins mauves (devant le héros)"),
    "sapin_grand": ((466, 150, 526, 400), (1,), "grand sapin sombre de la vallée"),
    "sapins_groupe": ((520, 200, 720, 400), (1,), "groupe de sapins dans la brume"),
    "sapins_droite": ((810, 80, 916, 340), (1,), "sapins sombres derrière le rebord"),
    "foret_sombre": ((0, 0, 500, 346), (1,), "forêt sombre derrière la cabane"),
    "gorge_cascade": ((572, 404, 712, 540), (1,), "fond de la gorge et sa chute"),
    "montagne": ((420, 40, 720, 214), (0,), "montagne enneigée et sa mer de nuages"),
    "chateau_colline": ((560, 80, 900, 332), (0,), "château en ruine sur sa colline, cascade, brume"),
}


def poly(pts):
    im = Image.new("1", (960, 540), 0)
    ImageDraw.Draw(im).polygon(pts, fill=1)
    return np.array(im, bool)


def masques(img):
    """Ce qu'il faut en plus du plan pour que l'élément soit seul (dans l'écran)."""
    a = img.astype(int)
    R, G, B = a[..., 0], a[..., 1], a[..., 2]
    Lum = 0.3 * R + 0.59 * G + 0.11 * B
    cabane = poly([(116, 268), (150, 214), (180, 196), (180, 156), (230, 156), (230, 186), (298, 176), (316, 174),
                   (336, 190), (372, 224), (414, 264), (414, 282), (408, 282), (408, 350), (116, 350)])
    pont = poly([(572, 392), (712, 392), (712, 404), (700, 404), (680, 448), (668, 448), (690, 404), (596, 404),
                 (610, 448), (598, 448), (586, 404), (572, 404)])
    bois = (R > B + 6) & (Lum < 130)
    return {
        "cabane": cabane,
        "grand_arbre_gauche": ~cabane & ~poly([(96, 330), (420, 330), (420, 360), (96, 360)]),
        "pont": pont,
        "reverbere": bois | (Lum > 150),
        "barriere": bois,
        "corde_a_linge": poly([(408, 278), (484, 278), (484, 352), (408, 352)]) & (Lum > 40),
        "gorge_cascade": ~pont,
    }


def main():
    img = np.asarray(Image.open(os.path.join(ICI, "allegee.png")).convert("RGB"))
    prof = np.asarray(Image.open(os.path.join(ICI, "profondeurs.png")))
    plus = masques(img)
    os.makedirs(SORTIE, exist_ok=True)
    index = {}
    vignettes = []
    for nom, ((x0, y0, x1, y1), plans, desc) in ELEMENTS.items():
        garde = np.isin(prof[y0:y1, x0:x1], plans)
        if nom in plus:
            garde &= plus[nom][y0:y1, x0:x1]
        rgba = np.dstack([img[y0:y1, x0:x1], garde.astype(np.uint8) * 255])
        # on resserre la boîte sur ce qui est gardé
        ys, xs = np.nonzero(garde)
        if len(ys) == 0:
            continue
        rgba = rgba[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
        im = Image.fromarray(rgba, "RGBA")
        im.save(os.path.join(SORTIE, nom + ".png"))
        index[nom] = {"plan": PLAN[plans[0]], "taille": [im.width, im.height],
                      "origine": [x0 + int(xs.min()), y0 + int(ys.min())], "description": desc}
        vignettes.append((nom, im))
    with open(os.path.join(SORTIE, "boite.json"), "w", encoding="utf-8") as fh:
        json.dump(index, fh, ensure_ascii=False, indent=1)
    # planche de présentation : chaque élément sur un fond gris, réduit pour tenir dans une case de 240 × 200
    cw, ch = 240, 220
    planche = Image.new("RGB", (cw * 5, ch * ((len(vignettes) + 4) // 5)), (40, 40, 44))
    d = ImageDraw.Draw(planche)
    for i, (nom, im) in enumerate(vignettes):
        k = min(1.0, (cw - 16) / im.width, (ch - 34) / im.height)
        v = im.resize((max(1, int(im.width * k)), max(1, int(im.height * k))), Image.NEAREST)
        x, y = (i % 5) * cw, (i // 5) * ch
        planche.paste(v, (x + (cw - v.width) // 2, y + 8), v)
        d.text((x + 8, y + ch - 20), nom, fill=(214, 206, 186))
    planche.save(os.path.join(SORTIE, "planche.png"))
    print(len(index), "éléments dans", SORTIE)


if __name__ == "__main__":
    main()
