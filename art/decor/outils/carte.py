"""Carte générale du Hameau des Ronces, dessinée d'après les grilles réelles des salles.

    python3 carte.py [sortie.png]     (par défaut : docs/hameau-carte.png)

Chaque salle extérieure à sa place dans le repère commun (1 tuile = 3 px) ; les intérieurs en vignette sous leur
salle, reliés par un trait. Pleins dans la couleur du secteur, plateformes en clair, numéros des salles.
"""
import sys
import os

from PIL import Image, ImageDraw, ImageFont

import region as RG
import salles as SL

K = 3
COULEURS = {
    "lisiere": (96, 124, 92), "bassin": (78, 112, 118), "pierres": (122, 118, 112), "noeud": (120, 96, 70),
    "foyer": (150, 112, 68), "verger": (128, 92, 112), "hauteurs": (92, 112, 138), "bois": (58, 78, 70),
    "est": (138, 110, 96),
}
FOND = (236, 230, 212)


def _police(t):
    for p in ("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "/usr/share/fonts/TTF/DejaVuSans.ttf"):
        if os.path.exists(p):
            return ImageFont.truetype(p, t)
    return ImageFont.load_default()
AIR = (250, 247, 236)


def grille(sid):
    s = RG.Salle(sid)
    getattr(SL, "s" + sid)(s)
    return s


def dessiner(d, s, x0, y0, K=K):
    c = COULEURS[s.secteur]
    d.rectangle([x0, y0, x0 + s.w * K - 1, y0 + s.h * K - 1], fill=AIR)
    for y, ligne in enumerate(s.texte_grille()):
        for x, ch in enumerate(ligne):
            if ch == ".":
                continue
            col = c if ch != "=" else tuple(min(255, v + 70) for v in c)
            hh = K if ch != "=" else 1
            d.rectangle([x0 + x * K, y0 + y * K, x0 + x * K + K - 1, y0 + y * K + hh - 1], fill=col)
    for p in s.portes:
        px, py = x0 + p["x"] / 16 * K, y0 + p["y"] / 16 * K
        d.rectangle([px - 2, py - 7, px + 2, py - 1], fill=(240, 180, 70))
    for so in s.souvenirs:
        px, py = x0 + so["x"] / 16 * K, y0 + so["y"] / 16 * K
        d.ellipse([px - 2, py - 5, px + 2, py - 1], fill=(170, 120, 200))
    d.rectangle([x0, y0, x0 + s.w * K - 1, y0 + s.h * K - 1], outline=(40, 50, 46))


def main(sortie):
    ext = [k for k in RG.SALLES if RG.origine(k)]
    xs = [RG.origine(k)[0] for k in ext] + [RG.origine(k)[0] + RG.taille(k)[0] for k in ext]
    ys = [RG.origine(k)[1] for k in ext] + [RG.origine(k)[1] + RG.taille(k)[1] for k in ext]
    mx, my = min(xs), min(ys)
    marge = 30
    W = (max(xs) - mx) * K + 2 * marge
    H = (max(ys) - my) * K + 2 * marge + 170
    img = Image.new("RGB", (W, H), FOND)
    d = ImageDraw.Draw(img)
    f12, f14 = _police(12), _police(14)
    pos = {}
    for sid in ext:
        s = grille(sid)
        ox, oy = RG.origine(sid)
        x0, y0 = marge + (ox - mx) * K, marge + (oy - my) * K
        dessiner(d, s, x0, y0)
        pos[sid] = (x0, y0, s.w * K, s.h * K)
        d.text((x0 + 4, y0 + 3), "%s %s" % (sid, s.nom), fill=(20, 24, 22), font=f12)
    # intérieurs : vignettes au bas de la carte, reliées à leur salle
    base_y = marge + (max(ys) - my) * K + 30
    x = marge
    for sid, parent in RG.INTERIEURS.items():
        s = grille(sid)
        k2 = 2
        w, h = s.w * k2, s.h * k2
        dessiner(d, s, x, base_y, k2)
        d.text((x + 3, base_y + 2), sid, fill=(20, 24, 22), font=f12)
        px, py, pw, ph = pos[parent]
        d.line([x + w / 2, base_y, px + pw / 2, py + ph], fill=(200, 150, 70), width=1)
        x += w + 14
    d.text((marge, H - 22), "Le Hameau des Ronces — salles 01 à 30 ; portes en ocre, souvenirs en mauve ; "
                            "intérieurs en bas, reliés à leur salle.", fill=(40, 50, 46), font=f14)
    img.save(sortie)
    print("carte :", sortie, img.size)


if __name__ == "__main__":
    ici = os.path.dirname(os.path.abspath(__file__))
    main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(ici, "..", "..", "..", "docs", "hameau-carte.png"))
