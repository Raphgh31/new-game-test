"""Les plans de parallaxe du lieu de départ (version du 10 décembre au soir, après le retour de Raph).

Un seul écran (960 × 540), comme la référence ; l'image est celle restituée puis allégée (alleger.py). Trois plans
nets, chaque objet entier dans le sien (decoupe.py), et ce qui passe devant le héros :
  fond    ciel, montagnes, château, colline, brume       décalé de ±10 px selon la place du héros
  milieu  sapins, forêt sombre, fond de la gorge          ±5 px
  premier cabane, sol, pont, rebord, grands arbres        fixe
  devant  hautes fleurs de droite (devant le héros)       fixe
Le décalage est petit (Raph : « pas flagrant ») : il ne découvre que quelques pixels derrière chaque objet, comblés
avec la matière du plan lui-même, recopiée de tout près. Les pixels ne sont pas retouchés.

    uv run --with pillow --with numpy python art/decors/depart/plans.py

Sorties : apercu-jeu/decors/depart/{fond,milieu,premier,devant}.png, plans.json ;
art/decors/depart/apercu-{gauche,milieu,droite}.png (héros tout à gauche, au milieu, tout à droite).
"""
import json
import os

import numpy as np
from PIL import Image

ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.dirname(os.path.dirname(os.path.dirname(ICI)))
SORTIE = os.path.join(RACINE, "apercu-jeu", "decors", "depart")
W, H = 960, 540

# nom, profondeur (carte de decoupe.py), amplitude du décalage (px), devant le héros
PLANS = [("fond", 0, 10, False), ("milieu", 1, 5, False), ("premier", 2, 0, False), ("devant", 3, 0, True)]
MARGE = 16  # px ajoutés de chaque côté des plans qui bougent


def remplir(rgb, connu, a_remplir, decalages, tours=30):
    """Comble a_remplir en recopiant des pixels connus décalés (dx, dy), tant que ça avance."""
    rgb, connu = rgb.copy(), connu.copy()
    h, w = connu.shape
    for _ in range(tours):
        avance = False
        for (dx, dy) in decalages:
            reste = a_remplir & ~connu
            if not reste.any():
                return rgb, connu
            ys, xs = np.nonzero(reste)
            sy, sx = ys + dy, xs + dx
            ok = (sy >= 0) & (sy < h) & (sx >= 0) & (sx < w)
            ys, xs, sy, sx = ys[ok], xs[ok], sy[ok], sx[ok]
            bon = connu[sy, sx]
            if bon.any():
                rgb[ys[bon], xs[bon]] = rgb[sy[bon], sx[bon]]
                connu[ys[bon], xs[bon]] = True
                avance = True
        if not avance:
            break
    return rgb, connu


def pres_de(m, d):
    """Les pixels à moins de d px (à l'horizontale) d'un pixel de m."""
    r = m.copy()
    for k in range(1, d + 1):
        r[:, k:] |= m[:, :-k]
        r[:, :-k] |= m[:, k:]
    return r


def construire(img, prof):
    Y, X = np.mgrid[0:H, 0:W]
    Lum = 0.3 * img[..., 0].astype(int) + 0.59 * img[..., 1] + 0.11 * img[..., 2]
    # la fumée peinte de la cheminée est effacée (une fumée animée la remplace) : comblée avec ce qui l'entoure
    fumee = (X >= 168) & (X < 252) & (Y >= 78) & (Y < 164) & (Lum > 58) & \
        (np.abs(img[..., 0].astype(int) - img[..., 2]) < 40)
    couches = []
    for nom, k, amp, devant in PLANS:
        connu = (prof == k) & ~fumee
        a_remplir = prof == k
        if amp:
            # ce qui peut se découvrir : derrière les plans plus proches, à moins de (amplitude + 3) px du plan
            a_remplir = a_remplir | ((prof > k) & pres_de(connu, amp + 3))
        dec = [(d, 0) for d in (12, -12, 20, -20, 6, -6, 28, -28, 3, -3)] + [(0, -6), (0, 6), (0, -12)]
        rgb, connu = remplir(img.copy(), connu, a_remplir, dec)
        alpha = connu & a_remplir
        if k == 0:
            alpha[:] = True
        if amp:  # marges de chaque côté : la bordure recopiée en miroir (16 px, invisible)
            rgb = np.concatenate([rgb[:, MARGE - 1::-1], rgb, rgb[:, W - 1:W - 1 - MARGE:-1]], axis=1)
            alpha = np.concatenate([alpha[:, MARGE - 1::-1], alpha, alpha[:, W - 1:W - 1 - MARGE:-1]], axis=1)
        couches.append((nom, np.dstack([rgb, alpha.astype(np.uint8) * 255]), amp, devant))
    return couches


def vue(couches, v):
    """L'écran pour une place du héros v (de -1, tout à gauche, à 1, tout à droite)."""
    img = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    for nom, rgba, amp, devant in couches:
        im = Image.fromarray(rgba, "RGBA")
        if amp:
            dx = int(round(amp * v))
            im = im.crop((MARGE - dx, 0, MARGE - dx + W, H))
        img.alpha_composite(im)
    return img.convert("RGB")


def main():
    img = np.asarray(Image.open(os.path.join(ICI, "allegee.png")).convert("RGB"))  # alleger.py
    prof = np.asarray(Image.open(os.path.join(ICI, "profondeurs.png")))  # decoupe.py
    couches = construire(img, prof)
    os.makedirs(SORTIE, exist_ok=True)
    for f in os.listdir(SORTIE):
        if f.endswith(".png") and not f.startswith("cascade"):
            os.remove(os.path.join(SORTIE, f))
    infos = []
    for nom, rgba, amp, devant in couches:
        Image.fromarray(rgba, "RGBA").save(os.path.join(SORTIE, nom + ".png"))
        infos.append({"nom": nom, "amplitude": amp, "marge": MARGE if amp else 0, "devant": devant})
    with open(os.path.join(SORTIE, "plans.json"), "w", encoding="utf-8") as fh:
        json.dump({"monde": [W, H], "plans": infos}, fh, ensure_ascii=False, indent=1)
    for v, nom in ((-1, "gauche"), (0, "milieu"), (1, "droite")):
        vue(couches, v).save(os.path.join(ICI, f"apercu-{nom}.png"))
    print("plans :", ", ".join(f"{i['nom']} ±{i['amplitude']}" for i in infos))


if __name__ == "__main__":
    main()
