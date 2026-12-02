"""Planches des habits de l'enfant de la surface (position de repos).

Utilisation, depuis la racine du dépôt :
    python3 tools/personnage/planches_habits.py

Sorties dans art/personnage/peuple/ :
- habits-coupes.png : l'habit actuel et neuf coupes, chacune à l'échelle du
  jeu, en silhouette noire et en loupe ×2, avec l'idée qui la justifie ;
- habits-en-situation.png : toutes les coupes à l'échelle du jeu, à la
  surface, sous terre parmi les siens, et en ombre chinoise ;
- habits-bas-details.png : le bas du corps (jambes, chaussures) et le petit
  détail au cou (cadeau des amis, lange du berceau…).
Planche 640×360 agrandie ×3 ; les loupes sont signalées comme telles.
"""
from __future__ import annotations

import os
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(__file__))
import habits as Hb  # noqa: E402
import manteau as M  # noqa: E402
import peuple as P  # noqa: E402
from planche import BH, BW, CLAIR, DOUX, F_MONO, F_TEXTE, F_TEXTE_M, FOND, K, TRAIT, _paragraphe, font  # noqa: E402
from planches_peuple import SORTIE, bas, caverne, coller, entete, surface  # noqa: E402

ORDRE = ["actuel"] + list(Hb.COUPES)


def perso(nom, **kw):
    if nom == "actuel":
        return P.enfant_surface()
    return Hb.heros(nom, **kw)


def titre(nom):
    return "Actuel · manteau d'adulte" if nom == "actuel" else Hb.COUPES[nom]["titre"]


def silhouette(g, couleur=(14, 12, 14)):
    sil = np.zeros((*g.shape, 4), dtype=np.uint8)
    sil[g != "."] = couleur + (255,)
    return Image.fromarray(sil, "RGBA")


# ------------------------------------------------------------------ 1. coupes
def planche_coupes():
    img = Image.new("RGBA", (BW, BH), FOND + (255,))
    d = ImageDraw.Draw(img)
    cw, ch = 121, 162
    cellules = []
    for n, nom in enumerate(ORDRE):
        col, lig = n % 5, n // 5
        x0, y0 = 10 + col * (cw + 3), 28 + lig * (ch + 2)
        d.rectangle([x0, y0, x0 + cw - 1, y0 + 103], fill=(40, 40, 44))
        d.rectangle([x0, y0 + 96, x0 + cw - 1, y0 + 103], fill=(72, 72, 78))
        d.line([x0, y0 + 96, x0 + cw - 1, y0 + 96], fill=(98, 98, 104))
        g, pal = perso(nom)
        # silhouette (haut gauche, sur fond clair) et personnage à l'échelle du jeu
        d.rectangle([x0 + 3, y0 + 3, x0 + 45, y0 + 50], fill=(196, 190, 176))
        img.alpha_composite(silhouette(g), (x0 + 24 - 22, y0 + 49 - (bas(g) + 1)))
        coller(img, (g, pal), x0 + 24, y0 + 96)
        # loupe ×2
        im = P.image(g, pal).crop((4, 6, 38, 48))
        im = im.resize((im.width * 2, im.height * 2), Image.NEAREST)
        img.alpha_composite(im, (x0 + cw - im.width - 1, y0 + 96 - im.height + 2))
        d.rectangle([x0, y0, x0 + cw - 1, y0 + ch - 1], outline=TRAIT)
        cellules.append((x0, y0, nom))
    img = img.resize((BW * K, BH * K), Image.NEAREST).convert("RGB")
    d = entete(img, "Les habits : dix coupes", "échelle du jeu 1:1 · silhouette · loupe ×2")
    for x0, y0, nom in cellules:
        d.text(((x0 + 4) * K, (y0 + 106) * K), f"{ORDRE.index(nom)} · {titre(nom)}" if nom != "actuel"
               else titre(nom), font=font(F_TEXTE_M, 19), fill=CLAIR)
        idee = ("Pour comparer : un bloc brun sans forme, qui cache tout le corps."
                if nom == "actuel" else Hb.COUPES[nom]["idee"])
        _paragraphe(d, idee, (x0 + 4) * K, (y0 + 115) * K, (cw - 8) * K, font(F_TEXTE, 15), DOUX, 19)
    img.save(os.path.join(SORTIE, "habits-coupes.png"))


# ------------------------------------------------------------------ 2. en situation
def planche_situation():
    img = Image.new("RGBA", (BW, BH), FOND + (255,))
    d = ImageDraw.Draw(img)
    pas = 620 // len(ORDRE)
    persos = [perso(n) for n in ORDRE]
    # à la surface (chaud)
    s1 = surface(img, 10, 30, 620, 96)
    for i, p in enumerate(persos):
        coller(img, p, 10 + pas // 2 + i * pas, s1)
    # sous terre (froid), entre deux adultes du peuple
    s2 = caverne(img, 10, 130, 620, 96)
    for i, p in enumerate(persos):
        coller(img, p, 10 + pas // 2 + i * pas, s2)
    # ombres chinoises
    d.rectangle([10, 230, 629, 290], fill=(196, 190, 176))
    for i, (g, _) in enumerate(persos):
        img.alpha_composite(silhouette(g), (10 + pas // 2 + i * pas - 22, 286 - (bas(g) + 1)))
    img = img.resize((BW * K, BH * K), Image.NEAREST).convert("RGB")
    d = entete(img, "Les habits en situation", "tout à l'échelle du jeu 1:1")
    d.text((14 * K, 33 * K), "À la surface", font=font(F_TEXTE_M, 19), fill=(40, 40, 44))
    d.text((14 * K, 133 * K), "Sous terre (le monde froid)", font=font(F_TEXTE_M, 19), fill=CLAIR)
    for i, nom in enumerate(ORDRE):
        d.text(((10 + pas // 2 + i * pas) * K, 296 * K), "actuel" if nom == "actuel" else str(i),
               font=font(F_MONO, 22), fill=CLAIR, anchor="ma")
    _paragraphe(d, "Ce qu'il faut regarder : à la taille réelle, la coupe se lit par sa silhouette (bas de "
                "l'ombre chinoise) bien plus que par ses détails. Le chaud de ses habits doit trancher sur la "
                "roche froide, sans crier sur l'herbe.", 14 * K, 310 * K, 612 * K, font(F_TEXTE, 19), DOUX, 25)
    img.save(os.path.join(SORTIE, "habits-en-situation.png"))


# ------------------------------------------------------------------ 3. bas du corps et détails
def _rangee(img, items, y0, loupe=3, crop=(5, 26, 37, 48)):
    d = ImageDraw.Draw(img)
    cw = (620 - (len(items) - 1) * 3) // len(items)
    for n, (_, p) in enumerate(items):
        x0 = 10 + n * (cw + 3)
        d.rectangle([x0, y0, x0 + cw - 1, y0 + 112], fill=(40, 40, 44))
        d.rectangle([x0, y0 + 104, x0 + cw - 1, y0 + 112], fill=(72, 72, 78))
        g, pal = p
        im = P.image(g, pal).crop(crop)
        im = im.resize((im.width * 2, im.height * 2), Image.NEAREST)
        img.alpha_composite(im, (x0 + (cw - im.width) // 2, y0 + 4))
        coller(img, p, x0 + cw // 2, y0 + 104)
        d.rectangle([x0, y0, x0 + cw - 1, y0 + 136], outline=TRAIT)
    return cw


def planche_bas_details():
    img = Image.new("RGBA", (BW, BH), FOND + (255,))
    jambes = [(Hb.BAS[b][0], Hb.heros("tricot", b)) for b in Hb.BAS]
    details = [(Hb.DETAILS[n][0], Hb.heros("gilet", None, n)) for n in Hb.DETAILS]
    cw1 = _rangee(img, jambes, 30, crop=(8, 30, 34, 48))
    cw2 = _rangee(img, details, 190, crop=(6, 20, 34, 42))
    img = img.resize((BW * K, BH * K), Image.NEAREST).convert("RGB")
    d = entete(img, "Bas du corps et petit détail", "en haut loupe ×2 · en bas échelle du jeu 1:1")
    for n, (nom, _) in enumerate(jambes):
        _paragraphe(d, nom, (10 + n * (cw1 + 3) + 4) * K, (30 + 115) * K, (cw1 - 8) * K, font(F_TEXTE_M, 16),
                    CLAIR, 20)
    for n, (nom, _) in enumerate(details):
        _paragraphe(d, nom, (10 + n * (cw2 + 3) + 4) * K, (190 + 115) * K, (cw2 - 8) * K, font(F_TEXTE_M, 16),
                    CLAIR, 20)
    img.save(os.path.join(SORTIE, "habits-bas-details.png"))


# ------------------------------------------------------------------ 4. le grand manteau noir
def planche_manteau():
    img = Image.new("RGBA", (BW, BH), FOND + (255,))
    d = ImageDraw.Draw(img)
    heros = M.heros3()
    g, pal = heros
    # repos : surface et caverne à l'échelle du jeu, silhouette, loupe ×3
    s1 = surface(img, 10, 30, 70, 84)
    coller(img, heros, 45, s1)
    s2 = caverne(img, 10, 118, 70, 84)
    coller(img, heros, 45, s2)
    d.rectangle([84, 30, 238, 201], fill=(40, 40, 44))
    im = P.image(g, pal).crop((0, 6, 44, 50))
    img.alpha_composite(im.resize((132, 132), Image.NEAREST), (95, 36))
    d.rectangle([194, 30, 238, 76], fill=(196, 190, 176))
    img.alpha_composite(silhouette(g), (216 - 22, 74 - (bas(g) + 1)))
    # course (esquisse) : échelle du jeu et loupe ×2
    gc, pc = M.course3()
    d.rectangle([244, 30, 630, 201], fill=(40, 40, 44))
    s3 = surface(img, 248, 34, 74, 70)
    coller(img, (gc, pc), 287, s3)
    imc = P.image(gc, pc).crop((0, 8, 60, 50))
    img.alpha_composite(imc.resize((120, 84), Image.NEAREST), (330, 30))
    # variantes : loupe ×2 et échelle du jeu
    n = len(M.VARIANTES3)
    cw = (620 - (n - 1) * 3) // n
    for k, (_, v) in enumerate(M.VARIANTES3):
        x0, y0 = 10 + k * (cw + 3), 206
        d.rectangle([x0, y0, x0 + cw - 1, y0 + 120], fill=(40, 40, 44))
        d.rectangle([x0, y0 + 112, x0 + cw - 1, y0 + 120], fill=(72, 72, 78))
        p = M.heros3(**v)
        im = P.image(*p).crop((4, 16, 38, 48))
        img.alpha_composite(im.resize((68, 64), Image.NEAREST), (x0 + (cw - 68) // 2, y0 + 3))
        coller(img, p, x0 + cw // 2, y0 + 112)
        d.rectangle([x0, y0, x0 + cw - 1, y0 + 143], outline=TRAIT)
    img = img.resize((BW * K, BH * K), Image.NEAREST).convert("RGB")
    d = entete(img, "Le grand manteau noir", f"échelle du jeu 1:1 · {P.hauteur(g)} px · loupes signalées")
    d.text((88 * K, 186 * K), "Repos · loupe ×3", font=font(F_MONO, 17), fill=DOUX)
    d.text((14 * K, 33 * K), "Surface", font=font(F_TEXTE_M, 15), fill=(40, 40, 44))
    d.text((14 * K, 121 * K), "Sous terre", font=font(F_TEXTE_M, 15), fill=CLAIR)
    d.text((334 * K, 116 * K), "Course, esquisse · loupe ×2", font=font(F_MONO, 17), fill=DOUX)
    _paragraphe(d, "Bras en arrière : les deux manches vides flottent loin derrière lui, le pan arrière "
                "s'envole. Une seule image, pour juger l'idée avant d'animer.", 252 * K, 128 * K, 190 * K,
                font(F_TEXTE, 15), DOUX, 19)
    notes = [
        ("Noir du chapeau", "les mêmes quatre noirs, la même lumière en haut à gauche ; des volumes par "
                            "grandes masses, aucun trait."),
        ("Étroit, mais trop grand", "il flotte dedans par la longueur et le vide, pas par la largeur : la "
                                    "manche proche pend devant le corps, la lointaine dépasse à peine."),
        ("Posé", "tenu par l'épaule arrière (col relevé), il glisse de l'épaule avant ; le pan arrière "
                 "s'évase, les coins avant pendent à l'ouverture."),
        ("Ouverture", "en diagonale vers l'intérieur jusqu'à la taille, puis vers l'extérieur : sa petite "
                      "tunique, puis le vide noir où passent ses jambes."),
        ("Manches", "plus longues que l'ourlet, vides au bout ; en course, elles traînent derrière lui."),
    ]
    y = 34 * K
    for t1, t2 in notes:
        d.text((458 * K, y), t1, font=font(F_TEXTE_M, 17), fill=CLAIR)
        y = _paragraphe(d, t2, 458 * K, y + 22, 168 * K, font(F_TEXTE, 15), DOUX, 19) + 6
    for k, (nom, _) in enumerate(M.VARIANTES3):
        _paragraphe(d, nom, (10 + k * (cw + 3) + 4) * K, (206 + 123) * K, (cw - 8) * K, font(F_TEXTE_M, 15),
                    CLAIR, 19)
    img.save(os.path.join(SORTIE, "manteau-noir.png"))


def main():
    os.makedirs(SORTIE, exist_ok=True)
    planche_coupes()
    planche_situation()
    planche_bas_details()
    planche_manteau()
    print("planches : habits-coupes, habits-en-situation, habits-bas-details, manteau-noir →", SORTIE)


if __name__ == "__main__":
    main()
