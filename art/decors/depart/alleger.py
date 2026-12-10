"""Allège l'image restituée du lieu de départ (10 décembre, retour de Raph : « ne supprime pas le travail de
restitution, allège seulement les éléments, rends les choses moins lourdes »).

On garde les pixels de conversion.png ; on retire seulement ce qui encombre : les fleurs claires semées partout
(on garde les lupins mauves de droite, les champignons), le tas de bûches, la plaque sculptée du pignon, les grandes
marguerites de droite. Chaque trou est comblé avec la matière d'à côté (recopiée de tout près, en plusieurs
passes) : buisson, herbe, bois.

    uv run --with pillow --with numpy python art/decors/depart/alleger.py   → allegee.png, allegee-comparaison.png
"""
import os

import numpy as np
from PIL import Image, ImageDraw

ICI = os.path.dirname(os.path.abspath(__file__))
W, H = 960, 540


def boite(x0, y0, x1, y1):
    m = np.zeros((H, W), bool)
    m[y0:y1, x0:x1] = True
    return m


def poly(pts):
    im = Image.new("1", (W, H), 0)
    ImageDraw.Draw(im).polygon(pts, fill=1)
    return np.array(im, bool)


def grossir(m, n=1):
    for _ in range(n):
        p = np.pad(m, 1)
        m = m | p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:]
    return m


def remplir(rgb, trou, decalages, tours=40):
    """Comble le trou en recopiant des pixels sûrs décalés (dx, dy), en plusieurs passes."""
    rgb = rgb.copy()
    connu = ~trou
    for _ in range(tours):
        avance = False
        for (dx, dy) in decalages:
            reste = ~connu
            if not reste.any():
                return rgb
            ys, xs = np.nonzero(reste)
            sy, sx = ys + dy, xs + dx
            ok = (sy >= 0) & (sy < H) & (sx >= 0) & (sx < W)
            ys, xs, sy, sx = ys[ok], xs[ok], sy[ok], sx[ok]
            bon = connu[sy, sx]
            if bon.any():
                rgb[ys[bon], xs[bon]] = rgb[sy[bon], sx[bon]]
                connu[ys[bon], xs[bon]] = True
                avance = True
        if not avance:
            break
    return rgb


def recoudre(rgb, trou, cote=16, bord=6, portee=72, zone=None):
    """Comble le trou par morceaux : pour chaque carré de `cote` px qui contient du trou, on cherche autour (jusqu'à
    `portee` px) le carré source sans trou dont les pixels connus autour ressemblent le plus à ceux du carré ; on y
    recopie le morceau entier. Pas de petites recopies répétées : pas de rayures ni de quadrillage."""
    rgb = rgb.copy()
    trou = trou.copy()
    a = rgb.astype(int)
    cands = [(dx, dy) for dx in range(-portee, portee + 1, 4) for dy in range(-portee // 2, portee // 2 + 1, 4)
             if abs(dx) >= cote or abs(dy) >= cote]
    for ty in range(0, H, cote):
        for tx in range(0, W, cote):
            t = trou[ty:ty + cote, tx:tx + cote]
            if not t.any():
                continue
            y0, y1 = max(ty - bord, 0), min(ty + cote + bord, H)
            x0, x1 = max(tx - bord, 0), min(tx + cote + bord, W)
            fen = a[y0:y1, x0:x1]
            sur = ~trou[y0:y1, x0:x1]
            meilleur, score = None, None
            for dx, dy in cands:
                sy0, sy1, sx0, sx1 = y0 + dy, y1 + dy, x0 + dx, x1 + dx
                if sy0 < 0 or sx0 < 0 or sy1 > H or sx1 > W:
                    continue
                if trou[sy0:sy1, sx0:sx1].any():
                    continue
                if zone is not None and not zone[sy0:sy1, sx0:sx1].all():
                    continue
                src = a[sy0:sy1, sx0:sx1]
                s = ((src - fen) ** 2).sum(-1)[sur].mean() if sur.any() else 0
                if score is None or s < score:
                    meilleur, score = (dx, dy), s
            if meilleur is None:
                continue
            dx, dy = meilleur
            bloc = rgb[ty + dy:ty + dy + cote, tx + dx:tx + dx + cote]
            h, w = t.shape
            rgb[ty:ty + h, tx:tx + w][t] = bloc[:h, :w][t]
            trou[ty:ty + h, tx:tx + w] = False
    return rgb


def main():
    img = np.asarray(Image.open(os.path.join(ICI, "conversion.png")).convert("RGB"))
    a = img.astype(int)
    R, G, B = a[..., 0], a[..., 1], a[..., 2]
    Lum = 0.3 * R + 0.59 * G + 0.11 * B
    petale = (Lum > 105) & ~((G > R + 4) & (G > B + 4))        # clair et pas vert : pétales blancs, bleus, mauves
    retirer = np.zeros((H, W), bool)
    # fleurs claires de la touffe de gauche et le long de la cabane
    retirer |= boite(0, 250, 176, 352) & petale
    # étoiles bleues et blanches du bas à gauche (les champignons restent)
    retirer |= boite(150, 440, 250, 540) & petale
    # petites fleurs semées sur le plateau et la falaise de gauche
    champignons = boite(56, 436, 132, 486)
    retirer |= boite(0, 330, 580, 540) & petale & ~champignons & (Lum > 125)
    # le tas de bûches
    retirer |= poly([(426, 322), (504, 322), (504, 352), (426, 352)]) & (Lum > 28)
    # la plaque sculptée du pignon
    retirer |= boite(316, 198, 344, 224)
    # les grandes marguerites blanches de droite (les lupins mauves restent)
    retirer |= boite(826, 364, 904, 470) & (Lum > 150)
    retirer = grossir(retirer, 1)
    proches = [(d, 0) for d in (5, -5, 9, -9, 14, -14)] + [(0, 5), (0, -5), (6, 6), (-6, 6), (6, -6), (-6, -6)]
    out = img.copy()
    # la plaque : les planches du pignon, recopiées juste à côté, à la même hauteur (le motif des planches suit)
    plaque = boite(314, 196, 346, 226)
    out = remplir(out, plaque, [(-14, 0), (14, 0), (-28, 0), (28, 0)])
    reste = retirer & ~plaque
    # tout le reste : recousu par morceaux pris à côté
    out = recoudre(out, reste)
    out = remplir(out, reste & (out == img).all(-1) & retirer, proches)  # les rares pixels qui resteraient
    Image.fromarray(out).save(os.path.join(ICI, "allegee.png"))
    comp = Image.new("RGB", (W * 2 + 8, H), (0, 0, 0))
    comp.paste(Image.fromarray(img), (0, 0))
    comp.paste(Image.fromarray(out), (W + 8, 0))
    comp.save(os.path.join(ICI, "allegee-comparaison.png"))
    print("pixels retirés :", int(retirer.sum()))


if __name__ == "__main__":
    main()
