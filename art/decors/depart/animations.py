"""Ce qui bouge dans le lieu de départ : les deux cascades (feuilles d'images) et la description des lumières,
de la fumée, du tracé de marche (lieu.json), lus par la salle Godot (depart.gd) et la page web.

L'eau garde la valeur de chaque pixel peint (clair au milieu, sombre au bord) et y fait défiler des filets plus
clairs et plus sombres, périodiques : la boucle ne se voit pas.

    uv run --with pillow --with numpy python art/decors/depart/animations.py
"""
import json
import os

import numpy as np
from PIL import Image

ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.dirname(os.path.dirname(os.path.dirname(ICI)))
SORTIE = os.path.join(RACINE, "apercu-jeu", "decors", "depart")
IMAGES = 8

# Le tracé où marche le héros (pieds) : [x0, x1, y]. Marches de 8 px au plus (le héros les monte et les descend en
# marchant : réglage `marche` de reglages_heros.tres). Murs aux deux bouts. Rien d'autre n'est praticable.
TRACE = [[96, 296, 350], [296, 380, 342], [380, 392, 350], [392, 404, 358], [404, 450, 366], [450, 490, 372],
         [490, 525, 380], [525, 555, 388], [555, 574, 394], [574, 710, 398], [710, 726, 390], [726, 918, 382]]   # le mur de droite : le tronc du grand arbre
DEPART = [330, 342]
LUMIERES = [  # [x, y, rayon, force] dans le plan du héros
    [373, 292, 30, 1.0], [830, 300, 34, 1.0], [228, 287, 22, 0.55], [296, 289, 24, 0.6]]
CHEMINEE = [205, 156]


def cascade(plan, boite, graine):
    im = np.asarray(Image.open(os.path.join(SORTIE, plan + ".png")).convert("RGBA")).astype(int)
    x0, y0, x1, y1 = boite
    zone = im[y0:y1, x0:x1]
    rgb = zone[..., :3]
    lum = 0.3 * rgb[..., 0] + 0.59 * rgb[..., 1] + 0.11 * rgb[..., 2]
    eau = (rgb[..., 2] > rgb[..., 0] + 8) & (lum > 105) & (zone[..., 3] > 0)
    eau &= eau.mean(axis=0)[None, :] > 0.45   # colonnes d'eau seulement (pas la brume éparse)
    # palette de l'eau, du plus sombre au plus clair
    pal = np.unique(rgb[eau].reshape(-1, 3), axis=0)
    pal = pal[np.argsort(0.3 * pal[:, 0] + 0.59 * pal[:, 1] + 0.11 * pal[:, 2])]
    lp = 0.3 * pal[:, 0] + 0.59 * pal[:, 1] + 0.11 * pal[:, 2]
    rang = np.abs(lum[..., None] - lp[None, None, :]).argmin(-1)
    r = np.random.default_rng(graine)
    h, w = eau.shape
    P = 24
    motif = np.zeros((P, w))
    for x in range(w):
        for _ in range(3):
            a = int(r.integers(0, P))
            L = int(r.integers(3, 9))
            v = r.choice([-2, -1, 1, 1, 2])
            for k in range(L):
                motif[(a + k) % P, x] += v
    feuille = np.zeros((h, w * IMAGES, 4), np.uint8)
    for t in range(IMAGES):
        dec = (np.arange(h)[:, None] - t * P // IMAGES) % P
        mod = motif[dec, np.arange(w)[None, :]]
        n = np.clip(rang + np.round(mod).astype(int), 0, len(pal) - 1)
        img = np.zeros((h, w, 4), np.uint8)
        img[..., :3] = pal[n]
        img[..., 3] = np.where(eau, 255, 0)
        feuille[:, t * w:(t + 1) * w] = img
    nom = "cascade_" + plan
    Image.fromarray(feuille, "RGBA").save(os.path.join(SORTIE, nom + ".png"))
    return {"image": nom + ".png", "plan": plan, "x": x0, "y": y0, "largeur": w, "hauteur": h, "images": IMAGES,
            "par_seconde": 12}


def main():
    # boîtes dans les images des plans (marge de 16 px à gauche pour les plans qui bougent)
    cascades = [cascade("milieu", (626 + 16, 462, 690 + 16, 540), 1), cascade("fond", (752 + 16, 228, 776 + 16, 300), 2)]
    lieu = {"monde": [960, 540], "trace": TRACE, "depart": DEPART, "lumieres": LUMIERES, "cheminee": CHEMINEE,
            "cascades": cascades}
    with open(os.path.join(SORTIE, "lieu.json"), "w", encoding="utf-8") as fh:
        json.dump(lieu, fh, ensure_ascii=False, indent=1)
    print("cascades :", [(c["image"], c["largeur"], c["hauteur"]) for c in cascades])


if __name__ == "__main__":
    main()
