"""Planche du Vagabond silencieux, feuille de sprites et aperçu animé.

Utilisation, depuis la racine du dépôt :
    python3 tools/personnage/planche.py

Sorties dans art/personnage/vagabond/ :
    planche.png      planche 640×360 agrandie ×3 (1920×1080) : tout le pixel art est à l'échelle du jeu
    sprites.png      feuille de sprites 72×56, une ligne par animation
    sprites.json     découpage de la feuille (animations, images/s, boucle, axe et sol)
    apercu.gif       toutes les animations, agrandies ×4
    apercu-x1.gif    les mêmes, à la taille réelle du jeu
    coloris.png      les coloris de cape et de capuche, et le test de silhouette
"""
from __future__ import annotations

import json
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(__file__))
import parapluie as P  # noqa: E402
import vagabond as V  # noqa: E402

RACINE = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
APERCU = os.path.join(RACINE, "apercu-jeu", "personnage")     # copie pour le projet Godot d'aperçu
SORTIE = os.path.join(RACINE, "art", "personnage", "vagabond")
CONCEPT = os.path.join(RACINE, "art", "personnage", "references", "concepts-prototypes.webp")
K = 3
BW, BH = 640, 360

FONTS = "/usr/share/fonts/"
F_TITRE = FONTS + "truetype/crosextra/Caladea-Regular.ttf"
F_TITRE_I = FONTS + "truetype/crosextra/Caladea-Italic.ttf"
F_TEXTE = FONTS + "opentype/inter/Inter-Regular.otf"
F_TEXTE_M = FONTS + "opentype/inter/Inter-Medium.otf"
F_MONO = FONTS + "truetype/jetbrains-mono/JetBrainsMono-Regular.ttf"

FOND = (22, 21, 19)
CLAIR = (222, 214, 192)
DOUX = (150, 144, 128)
TRAIT = (62, 59, 50)


def font(path, px):
    return ImageFont.truetype(path, px)


PAL_PARAPLUIE = P.palette(P.MODELE_DEFAUT)
SUR_PLANCHE = ("repos", "marche", "course", "saut", "atterrissage", "soupir")


def sprite(p):
    return V.image(V.dessiner(p), autres=PAL_PARAPLUIE)


def coller(img, p, x_axe, y_sol):
    """Colle une image : axe du corps en x_axe, sol (ligne sous les pieds) en y_sol."""
    img.alpha_composite(sprite(p), (x_axe - V.AXE_X, y_sol - V.SOL_Y))


# ------------------------------------------------------------------ décor
def salle(img, x0, y0, w, h):
    """Salle grise en tuiles de 16 px : sert à juger la taille réelle."""
    d = ImageDraw.Draw(img)
    fond, mur, joint = (40, 40, 43), (60, 60, 65), (34, 34, 37)
    sol, sol_d = (98, 98, 104), (72, 72, 78)
    d.rectangle([x0, y0, x0 + w - 1, y0 + h - 1], fill=fond)
    for ty in range(0, h - 32, 16):
        off = 8 if (ty // 16) % 2 else 0
        for tx in range(-16, w, 16):
            if (tx // 16 + ty // 16) % 5 == 2:
                continue
            bx = x0 + tx + off
            r = [max(bx, x0), y0 + ty, min(bx + 15, x0 + w - 1), y0 + ty + 15]
            if r[2] <= r[0]:
                continue
            d.rectangle(r, fill=mur)
            d.line([r[0], r[3], r[2], r[3]], fill=joint)
            d.line([r[2], r[1], r[2], r[3]], fill=joint)
    py = y0 + h - 32 - 48
    d.rectangle([x0, py, x0 + 63, py + 15], fill=sol_d)
    d.line([x0, py, x0 + 63, py], fill=sol)
    fy = y0 + h - 32
    d.rectangle([x0, fy, x0 + w - 1, y0 + h - 1], fill=sol_d)
    d.line([x0, fy, x0 + w - 1, fy], fill=sol)
    for tx in range(0, w, 16):
        d.line([x0 + tx, fy + 1, x0 + tx, fy + 15], fill=joint)
        d.line([x0 + tx + 8, fy + 17, x0 + tx + 8, fy + 31], fill=joint)
    d.line([x0, fy + 16, x0 + w - 1, fy + 16], fill=joint)
    return fy, py


def anims(toutes=False):
    """Les animations avec le parapluie ; la planche principale en montre six.
    (nom, clé, images/s, en boucle, poses) ; les durées par image sont dans durees()."""
    a = [x[:5] for x in P.animations(P.MODELE_DEFAUT)]
    return a if toutes else [x for x in a if x[1] in SUR_PLANCHE]


def durees():
    """Durée de chaque image en ms, pour toutes les animations."""
    out = {}
    for nom, cle, ips, boucle, fr, d in P.animations(P.MODELE_DEFAUT):
        out[cle] = d or [round(1000 / ips)] * len(fr)
    return out


# ------------------------------------------------------------------ planche
def planche():
    img = Image.new("RGBA", (BW, BH), FOND + (255,))
    d = ImageDraw.Draw(img)
    A = {cle: fr for _, cle, _, _, fr in anims(toutes=True)}

    # salle grise, personnage à l'échelle du jeu
    sx, sy, sw, sh = 10, 30, 240, 128
    fy, py = salle(img, sx, sy, sw, sh)
    coller(img, A["soupir"][5], sx + 26, py)
    coller(img, A["repos"][0], sx + 118, fy)
    coller(img, A["course"][1], sx + 200, fy)
    coller(img, A["planer"][2], sx + 70, fy - 46)
    g = V.dessiner(A["repos"][0])
    ys = np.nonzero((g != ".").any(axis=1))[0]
    haut = fy - V.SOL_Y + ys.min()
    bas = fy - V.SOL_Y + ys.max()
    mx = sx + 140
    d.line([mx, haut, mx, bas], fill=CLAIR)
    d.line([mx - 2, haut, mx + 2, haut], fill=CLAIR)
    d.line([mx - 2, bas, mx + 2, bas], fill=CLAIR)
    hauteur = int(ys.max() - ys.min() + 1)
    d.rectangle([sx, sy, sx + sw - 1, sy + sh - 1], outline=TRAIT)

    # du concept au pixel : les cinq petites images du concept, puis le décalque
    cy = 178
    concept = Image.open(CONCEPT).convert("RGBA").crop((920, 604, 1262, 690))
    f = 0.64
    concept = concept.resize((round(concept.width * f), round(concept.height * f)), Image.LANCZOS)
    img.alpha_composite(concept, (sx, cy))
    choix = [A["repos"][0], A["marche"][0], A["course"][0], A["saut"][3], A["atterrissage"][0]]
    xs = [20, 56, 92, 141, 191]
    sol2 = cy + concept.height + 52
    for p, x in zip(choix, xs):
        coller(img, p, sx + x, sol2)
    d.line([sx, sol2, sx + sw - 1, sol2], fill=TRAIT)

    # bandes d'animation à l'échelle 1:1
    ax, ay = 262, 30
    lab = 64
    rh = 54
    textes = []
    for r, (nom, cle, ips, boucle, fr) in enumerate(anims()):
        y = ay + r * rh
        sol = y + rh - 3
        montre = fr if len(fr) <= 8 else fr[::2]
        pas = 38
        d.line([ax + lab - 4, sol, BW - 8, sol], fill=TRAIT)
        for i, p in enumerate(montre):
            coller(img, p, ax + lab + 16 + i * pas, sol)
        textes.append((nom, cle, ips, boucle, len(fr), len(montre) != len(fr), y))
        if r:
            d.line([ax, y, BW - 8, y], fill=(34, 33, 30))

    # nuancier
    nx, ny = 262, 352
    img = img.resize((BW * K, BH * K), Image.NEAREST).convert("RGB")
    d = ImageDraw.Draw(img)

    # ---- textes à la résolution finale
    d.text((10 * K, 6 * K), "Le Vagabond silencieux", font=font(F_TITRE, 50), fill=CLAIR)
    d.text((BW * K - 8 * K, 10 * K), f"planche de personnage · échelle du jeu 1:1 · {hauteur} px cornes comprises",
           font=font(F_MONO, 22), fill=DOUX, anchor="ra")
    d.text(((mx + 4) * K, (haut + bas) // 2 * K), f"{hauteur} px", font=font(F_MONO, 22), fill=CLAIR, anchor="lm")
    d.text(((sx + 4) * K, (sy + 3) * K), "salle grise · tuiles de 16 px", font=font(F_MONO, 19), fill=DOUX)
    d.text((sx * K, (cy - 9) * K), "Du concept au pixel", font=font(F_TEXTE_M, 25), fill=CLAIR)
    d.text(((sx + sw) * K, (cy - 9) * K), "concept, réduit  ·  décalque nettoyé", font=font(F_MONO, 18),
           fill=DOUX, anchor="ra")
    for nom, cle, ips, boucle, n, moitie, y in textes:
        d.text((ax * K, (y + 12) * K), nom, font=font(F_TEXTE_M, 26), fill=CLAIR)
        d.text((ax * K, (y + 24) * K), f"{n} im. · {ips} im/s", font=font(F_MONO, 18), fill=DOUX)
        if not boucle:
            d.text((ax * K, (y + 32) * K), "une fois", font=font(F_MONO, 18), fill=DOUX)
        if moitie:
            d.text((ax * K, (y + 32) * K), "1 image sur 2", font=font(F_MONO, 18), fill=DOUX)
    ty = 288
    lignes = [
        ("Silhouette", "capuche en bloc penchée vers l'avant : il marche tête basse."),
        ("Mystère", "visage caché ; dans l'ombre, on devine deux petits yeux."),
        ("Parapluie", "porté dans le dos ; il le dégaine pour frapper, parer, planer."),
        ("Cornes", "effilées et striées ; l'une part en arrière, pointe recourbée."),
        ("Soupir", "il baisse la tête et un souffle pâle sort de l'ombre."),
    ]
    y = ty * K
    for titre, txt in lignes:
        d.text((sx * K, y), titre, font=font(F_TEXTE_M, 20), fill=CLAIR)
        d.text((sx * K + 140, y), txt, font=font(F_TEXTE, 20), fill=DOUX)
        y += 26
    return img, hauteur


def _paragraphe(d, txt, x, y, largeur, f, col, interligne):
    """Texte sur plusieurs lignes ; renvoie l'ordonnée sous le dernier mot."""
    ligne = ""
    for m in txt.split():
        essai = (ligne + " " + m).strip()
        if d.textlength(essai, font=f) > largeur and ligne:
            d.text((x, y), ligne, font=f, fill=col)
            y += interligne
            ligne = m
        else:
            ligne = essai
    if ligne:
        d.text((x, y), ligne, font=f, fill=col)
        y += interligne
    return y


# ------------------------------------------------------------------ feuille et GIF
def feuille():
    A = anims(toutes=True)
    n = max(len(fr) for *_, fr in A)
    sheet = Image.new("RGBA", (n * V.W, len(A) * V.H), (0, 0, 0, 0))
    meta = {"taille_image": [V.W, V.H], "axe_x": V.AXE_X, "sol_y": V.SOL_Y, "animations": []}
    for r, (nom, cle, ips, boucle, fr) in enumerate(A):
        for i, p in enumerate(fr):
            sheet.alpha_composite(sprite(p), (i * V.W, r * V.H))
        meta["animations"].append({"nom": cle, "ligne": r, "images": len(fr), "boucle": boucle,
                                   "durees_ms": durees()[cle]})
    for dossier in (SORTIE, APERCU):
        os.makedirs(dossier, exist_ok=True)
        sheet.save(os.path.join(dossier, "sprites.png"))
        with open(os.path.join(dossier, "sprites.json"), "w", encoding="utf-8") as fh:
            json.dump(meta, fh, ensure_ascii=False, indent=2)


def apercu(zoom, nom_fichier):
    fond = (58, 57, 54)
    box = (0, 6, V.W, V.H)
    images, temps = [], []
    A = {cle: fr for _, cle, _, _, fr in anims(toutes=True)}
    D = durees()
    seq = [("repos", 2), ("marche", 3), ("course", 3), ("repos", 1), ("saut", 1), ("planer", 3),
           ("atterrissage", 1), ("repos", 1), ("attaque", 1), ("repos", 1), ("attaque", 1), ("repos", 1),
           ("parade", 1), ("repos", 1), ("soupir", 1), ("repos", 1)]
    seq = [x for x in seq if x[0] in A]
    for cle, tours in seq:
        fr = A[cle]
        for p, ms in list(zip(fr, D[cle])) * tours:
            im = Image.new("RGBA", (box[2] - box[0], box[3] - box[1]), fond + (255,))
            im.alpha_composite(sprite(p).crop(box))
            images.append(im.resize((im.width * zoom, im.height * zoom), Image.NEAREST).convert("RGB"))
            temps.append(ms)
    images[0].save(os.path.join(SORTIE, nom_fichier), save_all=True, append_images=images[1:],
                   duration=temps, loop=0, disposal=1)


def planche_coloris():
    """Les coloris côte à côte à l'échelle du jeu, puis la silhouette en noir :
    un bon personnage se reconnaît à sa seule ombre."""
    img = Image.new("RGBA", (BW, BH), FOND + (255,))
    d = ImageDraw.Draw(img)
    sx, sy, sw, sh = 10, 30, 620, 120
    fy, _ = salle(img, sx, sy, sw, sh)
    noms = list(V.COLORIS)
    pas = sw // len(noms)
    repos = anims()[0][4][0]
    for i, c in enumerate(noms):
        img.alpha_composite(V.image(V.dessiner(repos), c, PAL_PARAPLUIE),
                            (sx + pas // 2 + i * pas - V.AXE_X, fy - V.SOL_Y))
    d.rectangle([sx, sy, sx + sw - 1, sy + sh - 1], outline=TRAIT)
    # nuanciers sous chaque coloris
    for i, c in enumerate(noms):
        for k, col in enumerate(V.COLORIS[c][1]):
            x = sx + pas // 2 + i * pas - 17 + k * 7
            d.rectangle([x, sy + sh + 16, x + 5, sy + sh + 21], fill=tuple(int(col[j:j + 2], 16) for j in (1, 3, 5)))
    # test de silhouette, sur fond clair
    ty = 262
    d.rectangle([sx, ty, sx + sw - 1, BH - 10], fill=(196, 190, 176))
    A = {cle: fr for _, cle, _, _, fr in anims()}
    poses = [A["repos"][0], A["marche"][2], A["course"][1], A["saut"][2], A["saut"][4],
             A["atterrissage"][0], A["soupir"][5]]
    for i, p in enumerate(poses):
        img.alpha_composite(V.silhouette(V.dessiner(p)), (sx + 50 + i * 86 - V.AXE_X, BH - 20 - V.SOL_Y))
    img = img.resize((BW * K, BH * K), Image.NEAREST).convert("RGB")
    d = ImageDraw.Draw(img)
    d.text((10 * K, 6 * K), "Le Vagabond silencieux — coloris", font=font(F_TITRE, 50), fill=CLAIR)
    d.text((BW * K - 8 * K, 10 * K), "échelle du jeu 1:1 · seule la cape et la capuche changent",
           font=font(F_MONO, 22), fill=DOUX, anchor="ra")
    for i, c in enumerate(noms):
        nom = V.COLORIS[c][0] + ("  (défaut)" if c == V.COLORIS_DEFAUT else "")
        d.text(((sx + pas // 2 + i * pas) * K, (sy + sh + 4) * K), nom, font=font(F_TEXTE_M, 22),
               fill=CLAIR, anchor="ma")
    d.text((sx * K, (ty - 14) * K), "Test de silhouette : en noir, il doit rester reconnaissable",
           font=font(F_TEXTE_M, 24), fill=CLAIR)
    img.save(os.path.join(SORTIE, "coloris.png"))


def main():
    os.makedirs(SORTIE, exist_ok=True)
    img, h = planche()
    img.save(os.path.join(SORTIE, "planche.png"))
    feuille()
    apercu(4, "apercu.gif")
    apercu(1, "apercu-x1.gif")
    planche_coloris()
    print(f"Vagabond silencieux : {h} px → {os.path.relpath(SORTIE, RACINE)}")


if __name__ == "__main__":
    main()
