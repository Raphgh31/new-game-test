#!/usr/bin/env python3
"""Planche des niveaux de tassement du corps (corps.py) : une rangée par niveau (la première : tout à 1), poses
complètes 18/45/90 (vues), images de jeu (jeu) ou du Sépale (sepale). Gros plan ×Z sur fond clair, taille réelle dans
le coin, hauteur relevée sur la pose à 45°.

  python3 outils/tassement.py /tmp/verif/t.png "moyen,0.8,0.85,1,0.9;fort,0.7,0.75,1,0.85" 6 vues
  (chaque niveau : nom,KL,KY,KX,KF ; groupes : vues, jeu, sepale, tout)
"""
import sys
import _commun  # noqa: F401  (chemin des modules de dessin)
from PIL import Image, ImageDraw, ImageFont
import numpy as np
import corps as co, orientation as ori, mouvement as mv, anim_heros as ah, anim_sepale as asp

NIVEAUX = [("actuel", 1.0, 1.0, 1.0, 1.0)]
for spec in sys.argv[2].split(";"):
    nom, kl, ky, kx, kf = spec.split(",")
    NIVEAUX.append((nom, float(kl), float(ky), float(kx), float(kf)))
sortie = sys.argv[1]
Z = int(sys.argv[3]) if len(sys.argv) > 3 else 6
groupe = sys.argv[4] if len(sys.argv) > 4 else "tout"

def vue(a):
    return lambda: ori.personnage("heros", a)
def jeu(an, i):
    return lambda: mv.dessiner(ah.ANIMATIONS[an]["images"][i][0])
def sep(an, i):
    return lambda: asp.dessiner(asp.ANIMATIONS[an]["images"][i][0])

COLS = {
    "vues": [("18°", vue(18), "c"), ("45°", vue(45), "c"), ("90°", vue(90), "c")],
    "jeu": [("repos", jeu("repos", 0), "c"), ("regard ciel", jeu("regard", 1), "c"), ("marche 0", jeu("marche", 0), "c"),
            ("marche 1", jeu("marche", 1), "c"), ("course 1", jeu("course", 1), "c"), ("course 3", jeu("course", 3), "c"),
            ("montée", jeu("montee", 0), "c"), ("sommet", jeu("sommet", 0), "c"), ("chute", jeu("chute", 0), "c"),
            ("réception", jeu("reception", 0), "c")],
    "sepale": [("garde", sep("garde", 0), "s"), ("estoc 1", sep("estoc_1", 2), "s"), ("estoc 2", sep("estoc_2", 3), "s"),
               ("planage", sep("plane_+0_+0", 0), "s"), ("planage +2", sep("plane_+2_+2", 3), "s")],
}
cols = COLS["vues"] + COLS["jeu"] + COLS["sepale"] if groupe == "tout" else COLS[groupe]
CADRE = {"c": (18, 18, 80, 96), "s": (40 + 2, 0, 40 + 120, 24 + 96)}
try:
    F = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 15)
except OSError:
    F = None
ws = [(CADRE[k][2] - CADRE[k][0]) * Z for _, _, k in cols]
hs = max((CADRE[k][3] - CADRE[k][1]) for _, _, k in cols) * Z
marge = 250
W = marge + sum(ws) + 14 * len(cols)
H = 34 + len(NIVEAUX) * (hs + 16)
im = Image.new("RGB", (W, H), (234, 229, 218))
d = ImageDraw.Draw(im)
for r, (nom, kl, ky, kx, kf) in enumerate(NIVEAUX):
    co.KL, co.KY, co.KX, co.KF = kl, ky, kx, kf
    rep = ori.personnage("heros", 45)
    occ = np.array(rep.image())[:, :, 3] > 0
    ys = np.nonzero(occ.any(axis=1))[0]
    haut = ys.max() - ys.min() + 1
    y = 34 + r * (hs + 16)
    d.text((8, y + hs // 2 - 30), nom, fill=(20, 20, 20), font=F)
    d.text((8, y + hs // 2 - 8), f"jambes {kl:g} buste {ky:g} foulée {kf:g}" + (f" larg. {kx:g}" if kx != 1 else ""),
           fill=(70, 70, 70), font=F)
    d.text((8, y + hs // 2 + 14), f"{haut} px de haut", fill=(20, 20, 20), font=F)
    x = marge
    for k, (titre, f, c) in enumerate(cols):
        sp = f().image()
        x0, y0, x1, y1 = CADRE[c]
        g = sp.crop(CADRE[c]).resize(((x1 - x0) * Z, (y1 - y0) * Z), Image.NEAREST)
        yy = y + hs - g.height
        im.paste(g, (x, yy), g)
        p = sp.crop(CADRE[c])
        im.paste(p, (x + g.width - p.width, y + hs - p.height), p)
        if r == 0:
            d.text((x + 4, 8), titre, fill=(20, 20, 20), font=F)
        # repère du sol
        d.line([(x, y + hs), (x + g.width, y + hs)], fill=(190, 182, 166))
        x += g.width + 14
co.KL = co.KY = co.KX = co.KF = 1.0
im.save(sortie)
print(sortie, im.size)
