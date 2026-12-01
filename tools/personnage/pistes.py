"""Planches d'essai pour le Vagabond : coloris autour de la toile écrue, yeux
dans l'ombre de la capuche, concepts d'arme. Tout le pixel art est à l'échelle
du jeu (planche 640×360 agrandie ×3).

Utilisation, depuis la racine du dépôt :
    python3 tools/personnage/pistes.py
"""
from __future__ import annotations

import os
import sys

from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(__file__))
import armes as AR  # noqa: E402
import vagabond as V  # noqa: E402
from planche import (BH, BW, CLAIR, DOUX, F_MONO, F_TEXTE, F_TEXTE_M, F_TITRE,  # noqa: E402
                     FOND, K, SORTIE, TRAIT, _paragraphe, font, salle)


def coller(img, p, x_axe, y_sol, coloris=V.COLORIS_DEFAUT):
    img.alpha_composite(V.image(V.dessiner(p), coloris), (x_axe - V.AXE_X, y_sol - V.SOL_Y))


def entete(img, titre, sous_titre):
    d = ImageDraw.Draw(img)
    d.text((10 * K, 6 * K), titre, font=font(F_TITRE, 50), fill=CLAIR)
    d.text((BW * K - 8 * K, 10 * K), sous_titre, font=font(F_MONO, 22), fill=DOUX, anchor="ra")
    return d


# ------------------------------------------------------------------ coloris écrus
def ecrus():
    cles = ["ecru", "lin", "sable", "chanvre", "parchemin", "toile_sale", "ecru_froid"]
    img = Image.new("RGBA", (BW, BH), FOND + (255,))
    d = ImageDraw.Draw(img)
    sx, sy, sw, sh = 10, 30, 620, 120
    fy, _ = salle(img, sx, sy, sw, sh)
    pas = sw // len(cles)
    for i, c in enumerate(cles):
        x = sx + pas // 2 + i * pas
        coller(img, V.Pose(), x, fy, c)
    d.rectangle([sx, sy, sx + sw - 1, sy + sh - 1], outline=TRAIT)
    for i, c in enumerate(cles):
        for k, col in enumerate(V.COLORIS[c][1]):
            x = sx + pas // 2 + i * pas - 17 + k * 7
            d.rectangle([x, sy + sh + 16, x + 5, sy + sh + 21], fill=tuple(int(col[j:j + 2], 16) for j in (1, 3, 5)))
    # au sol clair (extérieur, brume) pour juger le contraste
    by = 206
    d.rectangle([sx, by, sx + sw - 1, BH - 10], fill=(150, 154, 156))
    d.rectangle([sx, BH - 34, sx + sw - 1, BH - 10], fill=(96, 98, 100))
    for i, c in enumerate(cles):
        coller(img, V.Pose(), sx + pas // 2 + i * pas, BH - 34, c)
    img = img.resize((BW * K, BH * K), Image.NEAREST).convert("RGB")
    d = entete(img, "Autour de la toile écrue", "échelle du jeu 1:1 · fond sombre et fond clair")
    for i, c in enumerate(cles):
        d.text(((sx + pas // 2 + i * pas) * K, (sy + sh + 4) * K), V.COLORIS[c][0], font=font(F_TEXTE_M, 22),
               fill=CLAIR, anchor="ma")
    img.save(os.path.join(SORTIE, "ecrus.png"))


# ------------------------------------------------------------------ yeux
def yeux():
    styles = [None, "points", "proches", "halo", "fentes", "profil", "bas"]
    noms = ["Sans", "Deux points", "Rapprochés", "Avec halo", "Fentes", "Un seul (profil)", "Regard bas"]
    img = Image.new("RGBA", (BW, BH), FOND + (255,))
    d = ImageDraw.Draw(img)
    sx, sy, sw, sh = 10, 30, 620, 120
    fy, _ = salle(img, sx, sy, sw, sh)
    pas = sw // len(styles)
    for i, s in enumerate(styles):
        coller(img, V.Pose(yeux=s), sx + pas // 2 + i * pas, fy)
    d.rectangle([sx, sy, sx + sw - 1, sy + sh - 1], outline=TRAIT)
    # même chose dans une salle très sombre : les yeux restent visibles
    ny = 196
    d.rectangle([sx, ny, sx + sw - 1, ny + 90], fill=(14, 14, 17))
    d.rectangle([sx, ny + 72, sx + sw - 1, ny + 90], fill=(28, 28, 32))
    for i, s in enumerate(styles):
        p = V.Pose(yeux=s)
        im = V.image(V.dessiner(p)).copy()
        # assombrir tout sauf les yeux
        px = im.load()
        lueur = V.palette()["L"]
        lr = tuple(int(lueur[j:j + 2], 16) for j in (1, 3, 5))
        for y in range(im.height):
            for x in range(im.width):
                r, g, b, a = px[x, y]
                if a and (r, g, b) != lr:
                    px[x, y] = (r * 35 // 100, g * 35 // 100, b * 38 // 100, a)
        img.alpha_composite(im, (sx + pas // 2 + i * pas - V.AXE_X, ny + 72 - V.SOL_Y))
    img = img.resize((BW * K, BH * K), Image.NEAREST).convert("RGB")
    d = entete(img, "Deux lueurs dans l'ombre", "le visage reste caché : on devine seulement les yeux")
    for i, n in enumerate(noms):
        d.text(((sx + pas // 2 + i * pas) * K, (sy + sh + 4) * K), n, font=font(F_TEXTE_M, 22),
               fill=CLAIR, anchor="ma")
    d.text((sx * K, (ny - 12) * K), "Dans le noir : seules les lueurs restent", font=font(F_TEXTE_M, 22), fill=CLAIR)
    _paragraphe(d, "Idées : ils clignent au repos ; ils se ferment pendant le soupir ; ils "
                "s'éteignent quand il est blessé ; on ne les voit plus en pleine lumière.",
                sx * K, (ny + 96) * K, sw * K, font(F_TEXTE, 22), DOUX, 30)
    img.save(os.path.join(SORTIE, "yeux.png"))

    # aperçu animé : repos avec clignement, puis soupir yeux fermés
    fond = (58, 57, 54)
    ims, durees = [], []
    rep = V.repos()
    seq = []
    for t in range(3):
        for i, p in enumerate(rep):
            p.yeux = "fermes" if (t == 1 and i == 4) else "points"
            seq.append((p, 6))
    for i, p in enumerate(V.soupir()):
        p.yeux = "fermes" if 2 <= i <= 9 else "points"
        seq.append((p, 8))
    for p, ips in seq:
        im = Image.new("RGBA", (40, 50), fond + (255,))
        im.alpha_composite(V.image(V.dessiner(p)).crop((8, 6, 48, 56)))
        ims.append(im.resize((160, 200), Image.NEAREST).convert("RGB"))
        durees.append(round(1000 / ips))
    ims[0].save(os.path.join(SORTIE, "apercu-yeux.gif"), save_all=True, append_images=ims[1:],
                duration=durees, loop=0, disposal=1)


# ------------------------------------------------------------------ armes
def armes():
    img = Image.new("RGBA", (BW, BH), FOND + (255,))
    d = ImageDraw.Draw(img)
    cw, ch = 206, 160
    cellules = []
    for n, (nom, f, txt) in enumerate(AR.ARMES):
        col, lig = n % 3, n // 3
        x0, y0 = 8 + col * (cw + 4), 28 + lig * (ch + 4)
        d.rectangle([x0, y0, x0 + cw - 1, y0 + 112], fill=(40, 40, 43))
        sol = y0 + 102
        d.rectangle([x0, sol, x0 + cw - 1, y0 + 112], fill=(72, 72, 78))
        d.line([x0, sol, x0 + cw - 1, sol], fill=(98, 98, 104))
        repos, frappe = f()
        coller(img, repos, x0 + 50, sol)
        coller(img, frappe, x0 + 130, sol)
        d.rectangle([x0, y0, x0 + cw - 1, y0 + ch - 1], outline=TRAIT)
        cellules.append((x0, y0, nom, txt))
    img = img.resize((BW * K, BH * K), Image.NEAREST).convert("RGB")
    d = entete(img, "Concepts d'arme", "échelle du jeu 1:1 · portée, puis en train de frapper")
    for x0, y0, nom, txt in cellules:
        d.text(((x0 + 6) * K, (y0 + 116) * K), nom, font=font(F_TEXTE_M, 25), fill=CLAIR)
        _paragraphe(d, txt, (x0 + 6) * K, (y0 + 127) * K, (cw - 12) * K, font(F_TEXTE, 21), DOUX, 27)
    img.save(os.path.join(SORTIE, "armes.png"))


def main():
    os.makedirs(SORTIE, exist_ok=True)
    ecrus()
    yeux()
    armes()
    print("pistes : ecrus.png, yeux.png, apercu-yeux.gif, armes.png")


if __name__ == "__main__":
    main()
