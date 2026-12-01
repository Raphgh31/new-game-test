"""Planches du peuple d'en bas et de l'enfant de la surface (position de repos).

Utilisation, depuis la racine du dépôt :
    python3 tools/personnage/planches_peuple.py

Sorties dans art/personnage/peuple/ : peuple.png, heros-variantes.png, heros.png.
Tout le pixel art est à l'échelle du jeu, planche 640×360 agrandie ×3 ; les
loupes sont signalées comme telles.
"""
from __future__ import annotations

import os
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(__file__))
import combat as CB  # noqa: E402
import peuple as P  # noqa: E402
from planche import (BH, BW, CLAIR, DOUX, F_MONO, F_TEXTE, F_TEXTE_M, F_TITRE, FOND, K, TRAIT,  # noqa: E402
                     _paragraphe, font)

RACINE = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
SORTIE = os.path.join(RACINE, "art", "personnage", "peuple")


def bas(g):
    return int(np.nonzero((g != ".").any(axis=1))[0].max())


def coller(img, perso, x, sol, loupe=1):
    g, pal = perso
    im = P.image(g, pal)
    if loupe > 1:
        im = im.resize((im.width * loupe, im.height * loupe), Image.NEAREST)
    img.alpha_composite(im, (x - 22 * loupe, sol - (bas(g) + 1) * loupe))


def entete(img, titre, sous):
    d = ImageDraw.Draw(img)
    d.text((10 * K, 6 * K), titre, font=font(F_TITRE, 50), fill=CLAIR)
    d.text((BW * K - 8 * K, 10 * K), sous, font=font(F_MONO, 22), fill=DOUX, anchor="ra")
    return d


def caverne(img, x0, y0, w, h):
    """Fond de galerie souterraine : très sombre, roche bleutée, sol."""
    d = ImageDraw.Draw(img)
    d.rectangle([x0, y0, x0 + w - 1, y0 + h - 1], fill=(14, 15, 19))
    rng = np.random.default_rng(3)
    for _ in range(int(w * h / 90)):
        x, y = int(rng.integers(x0, x0 + w)), int(rng.integers(y0, y0 + h - 20))
        d.rectangle([x, y, x + int(rng.integers(2, 9)), y + int(rng.integers(1, 4))], fill=(20, 22, 28))
    d.rectangle([x0, y0 + h - 18, x0 + w - 1, y0 + h - 1], fill=(26, 28, 34))
    d.line([x0, y0 + h - 18, x0 + w - 1, y0 + h - 18], fill=(40, 43, 51))
    return y0 + h - 18


def surface(img, x0, y0, w, h):
    """Fond de surface : ciel pâle, herbe, une ruine au loin."""
    d = ImageDraw.Draw(img)
    for y in range(y0, y0 + h):
        f = (y - y0) / h
        d.line([x0, y, x0 + w - 1, y], fill=(int(178 - 40 * f), int(186 - 36 * f), int(180 - 44 * f)))
    d.rectangle([x0 + w - 70, y0 + 20, x0 + w - 44, y0 + h - 18], fill=(140, 146, 140))
    d.rectangle([x0 + w - 66, y0 + 30, x0 + w - 60, y0 + 40], fill=(120, 126, 122))
    d.rectangle([x0 + w - 56, y0 + 50, x0 + w - 50, y0 + 60], fill=(120, 126, 122))
    for k in range(0, w, 6):
        d.line([x0 + k, y0 + h - 18, x0 + k + 2, y0 + h - 24 - (k * 7) % 5], fill=(92, 112, 72))
    d.rectangle([x0, y0 + h - 18, x0 + w - 1, y0 + h - 1], fill=(88, 104, 66))
    d.line([x0, y0 + h - 18, x0 + w - 1, y0 + h - 18], fill=(112, 130, 84))
    return y0 + h - 18


# ------------------------------------------------------------------ 1. le peuple
def planche_peuple():
    img = Image.new("RGBA", (BW, BH), FOND + (255,))
    sx, sy, sw, sh = 10, 30, 620, 150
    sol = caverne(img, sx, sy, sw, sh)
    gens = [
        ("Adulte, capuche et voile", P.adulte_dessous()),
        ("Adulte, tête nue", P.adulte_dessous(capuche=False, voile=False, coiffure="longs")),
        ("Enfant d'en bas", P.enfant_dessous(coiffure="frange")),
        ("Le héros, venu d'en haut", P.enfant_surface()),
    ]
    pas = sw // len(gens)
    for i, (_, p) in enumerate(gens):
        coller(img, p, sx + pas // 2 + i * pas, sol)
    # loupes ×3 sur deux visages : taches lumineuses / taches de soleil
    ly = 214
    d = ImageDraw.Draw(img)
    d.rectangle([sx, ly, sx + 300, BH - 10], fill=(14, 15, 19))
    for k, p in enumerate((P.enfant_dessous(coiffure="frange"), P.enfant_surface(ombrelle=False, chapeau_forme=None))):
        g, pal = p
        im = P.image(g, pal).crop((2, 6, 36, 34))
        im = im.resize((im.width * 3, im.height * 3), Image.NEAREST)
        img.alpha_composite(im, (sx + 12 + k * 150, ly + 26))
    img = img.resize((BW * K, BH * K), Image.NEAREST).convert("RGB")
    d = entete(img, "Le peuple d'en bas", "échelle du jeu 1:1 · position de repos")
    for i, (nom, _) in enumerate(gens):
        d.text(((sx + pas // 2 + i * pas) * K, (sy + sh + 4) * K), nom, font=font(F_TEXTE_M, 22), fill=CLAIR,
               anchor="ma")
    d.text(((sx + 6) * K, (ly + 6) * K), "Loupe ×3 : taches lumineuses (en bas) · taches de soleil (le héros)",
           font=font(F_TEXTE_M, 20), fill=CLAIR)
    tx = sx + 316
    lignes = [
        ("Silhouette", "grosse tête ronde, longues oreilles tendues vers l'arrière, petit corps ; ni nez ni bouche."),
        ("Yeux", "grands et sombres, faits pour le noir : ils renvoient la lumière (deux reflets)."),
        ("Taches", "sous terre, de petites taches lumineuses sur les joues et les oreilles pour se voir dans le noir."),
        ("En bas", "peau gris-bleu, tissus bleu nuit ; capuches fendues pour les oreilles, voile sur le bas du visage."),
        ("Le héros", "le soleil a hâlé sa peau, décoloré ses cheveux, éteint ses taches en taches de rousseur."),
    ]
    y = (ly + 2) * K
    for t1, t2 in lignes:
        d.text((tx * K, y), t1, font=font(F_TEXTE_M, 20), fill=CLAIR)
        y = _paragraphe(d, t2, tx * K + 120, y, (BW - 10 - tx) * K - 120, font(F_TEXTE, 19), DOUX, 25) + 6
    img.save(os.path.join(SORTIE, "peuple.png"))


# ------------------------------------------------------------------ 2. variantes du héros
VARIANTES = [
    ("A · manteau brun, écharpe d'herbes", dict()),
    ("B · manteau ardoise, écharpe rouille", dict(habit_nom="manteau_ardoise", echarpe="rouille")),
    ("C · regard las, mèche, sauge", dict(echarpe="sauge", coiffure="meche", yeux="las")),
    ("D · tunique de toile, collier", dict(habit_nom="tunique_toile", tunique=True, echarpe=None, collier=True)),
    ("E · oreille tombante", dict(oreille_forme="tombante")),
    ("F · oreille en feuille, plume", dict(oreille_forme="feuille", plume=True, echarpe="rouille",
                                         habit_nom="manteau_rouille")),
    ("G · yeux ronds, plus jeune", dict(yeux="ronds", coiffure="ras")),
    ("H · sans écharpe, collier", dict(echarpe=None, collier=True)),
]


def planche_variantes():
    img = Image.new("RGBA", (BW, BH), FOND + (255,))
    d = ImageDraw.Draw(img)
    cw, ch = 152, 152
    cellules = []
    for n, (nom, v) in enumerate(VARIANTES):
        col, lig = n % 4, n // 4
        x0, y0 = 10 + col * (cw + 4), 30 + lig * (ch + 8)
        d.rectangle([x0, y0, x0 + cw - 1, y0 + 112], fill=(40, 40, 44))
        d.rectangle([x0, y0 + 100, x0 + cw - 1, y0 + 112], fill=(72, 72, 78))
        d.line([x0, y0 + 100, x0 + cw - 1, y0 + 100], fill=(98, 98, 104))
        p = P.enfant_surface(**v)
        coller(img, p, x0 + 46, y0 + 100)
        # loupe ×2 à côté
        g, pal = p
        im = P.image(g, pal).crop((2, 8, 36, 50))
        im = im.resize((im.width * 2, im.height * 2), Image.NEAREST)
        img.alpha_composite(im, (x0 + 80, y0 + 100 - im.height + 2))
        d.rectangle([x0, y0, x0 + cw - 1, y0 + ch - 1], outline=TRAIT)
        cellules.append((x0, y0, nom))
    img = img.resize((BW * K, BH * K), Image.NEAREST).convert("RGB")
    d = entete(img, "L'enfant de la surface : variantes", "à gauche à l'échelle du jeu · à droite loupe ×2")
    for x0, y0, nom in cellules:
        _paragraphe(d, nom, (x0 + 5) * K, (y0 + 116) * K, (cw - 10) * K, font(F_TEXTE_M, 20), CLAIR, 25)
    img.save(os.path.join(SORTIE, "heros-variantes.png"))


# ------------------------------------------------------------------ 3. proposition
def planche_heros(v=None):
    v = v or {}
    img = Image.new("RGBA", (BW, BH), FOND + (255,))
    d = ImageDraw.Draw(img)
    heros = P.enfant_surface(**v)
    g, pal = heros
    # à la surface, puis sous terre parmi les siens
    s1 = surface(img, 10, 30, 196, 170)
    coller(img, heros, 100, s1)
    s2 = caverne(img, 210, 30, 200, 170)
    coller(img, P.adulte_dessous(), 246, s2)
    coller(img, heros, 300, s2)
    coller(img, P.adulte_dessous(capuche=False, voile=False, coiffure="longs"), 362, s2)
    # loupe ×3
    im = P.image(g, pal).crop((0, 4, 44, 50))
    im = im.resize((im.width * 3, im.height * 3), Image.NEAREST)
    d.rectangle([414, 30, 630, 200], fill=(40, 40, 44))
    img.alpha_composite(im, (456, 34))
    # silhouette noire
    sil = np.zeros((*g.shape, 4), dtype=np.uint8)
    sil[g != "."] = (14, 12, 14, 255)
    d.rectangle([10, 206, 96, BH - 10], fill=(196, 190, 176))
    img.alpha_composite(Image.fromarray(sil, "RGBA"), (53 - 22, BH - 18 - (bas(g) + 1)))
    # l'ombrelle du père, loupe ×2 : fermée et ouverte
    om = P.Toile(40, 30)
    P.poser(om, CB.parapluie((4, 26), -55, longueur=19))
    om2 = P.Toile(40, 30)
    P.poser(om2, CB.parapluie((20, 28), -90, ouverture=1.0, longueur=19))
    om.contour()
    om2.contour()
    d.rectangle([100, 206, 330, BH - 10], fill=(40, 40, 44))
    for k, o in enumerate((om, om2)):
        im2 = P.image(o.g, P.PAL)
        img.alpha_composite(im2.resize((80, 60), Image.NEAREST), (112 + k * 106, 232))
    # nuancier
    cols = [P.PAL[c] for c in "1236f456ew"] + list(P.HABITS.get(v.get("habit_nom", "manteau_brun"))) + \
        list(P.ECHARPES.get(v.get("echarpe", "herbe")) or ()) + [P.PAL[c] for c in "jJKuUzQxX"]
    for k, c in enumerate(cols):
        x = 340 + (k % 13) * 11
        y = 214 + (k // 13) * 11
        d.rectangle([x, y, x + 8, y + 8], fill=tuple(int(c[j:j + 2], 16) for j in (1, 3, 5)))
    h = P.hauteur(g)
    img = img.resize((BW * K, BH * K), Image.NEAREST).convert("RGB")
    d = entete(img, "L'enfant de la surface", f"échelle du jeu 1:1 · {h} px · position de repos")
    d.text((16 * K, 34 * K), "À la surface", font=font(F_TEXTE_M, 20), fill=(40, 40, 44))
    d.text((216 * K, 34 * K), "Sous terre, parmi les siens", font=font(F_TEXTE_M, 20), fill=CLAIR)
    d.text((420 * K, 188 * K), "Loupe ×3", font=font(F_MONO, 18), fill=DOUX)
    d.text((14 * K, 210 * K), "Silhouette", font=font(F_TEXTE_M, 19), fill=(40, 40, 44))
    d.text((106 * K, 210 * K), "L'ombrelle de son père · loupe ×2", font=font(F_TEXTE_M, 19), fill=CLAIR)
    _paragraphe(d, "Toile noire, doublure claire qui renvoie la lumière, poignée en os gravée du sceau du père.",
                106 * K, 300 * K, 218 * K, font(F_TEXTE, 17), DOUX, 22)
    _paragraphe(d, "Un chapeau de feutre noir trop grand, penché, qui cache son crâne : sous le bord, deux yeux "
                "qui brillent, des taches de rousseur là où les siens ont des taches de lumière, des mèches "
                "décolorées dans la nuque. Un manteau d'adulte trouvé dans une ville abandonnée, une écharpe "
                "d'herbes tressées par ses amis, et dans le dos l'ombrelle de son père.",
                340 * K, 244 * K, 290 * K, font(F_TEXTE, 19), DOUX, 25)
    img.save(os.path.join(SORTIE, "heros.png"))


def _grille_cellules(img, items, titre, sous, nom_fichier, colonnes, loupe=2, legende_y=116, ch=152):
    d = ImageDraw.Draw(img)
    cw = (620 - (colonnes - 1) * 4) // colonnes
    cellules = []
    for n, (nom, perso) in enumerate(items):
        col, lig = n % colonnes, n // colonnes
        x0, y0 = 10 + col * (cw + 4), 30 + lig * (ch + 8)
        d.rectangle([x0, y0, x0 + cw - 1, y0 + 112], fill=(40, 40, 44))
        d.rectangle([x0, y0 + 100, x0 + cw - 1, y0 + 112], fill=(72, 72, 78))
        d.line([x0, y0 + 100, x0 + cw - 1, y0 + 100], fill=(98, 98, 104))
        coller(img, perso, x0 + 30, y0 + 100)
        g, pal = perso
        im = P.image(g, pal).crop((4, 4, 38, 50))
        im = im.resize((im.width * loupe, im.height * loupe), Image.NEAREST)
        img.alpha_composite(im, (x0 + cw - im.width - 2, y0 + 100 - im.height + 2))
        d.rectangle([x0, y0, x0 + cw - 1, y0 + ch - 1], outline=TRAIT)
        cellules.append((x0, y0, nom, cw))
    img = img.resize((BW * K, BH * K), Image.NEAREST).convert("RGB")
    d = entete(img, titre, sous)
    for x0, y0, nom, cw in cellules:
        _paragraphe(d, nom, (x0 + 5) * K, (y0 + legende_y) * K, (cw - 10) * K, font(F_TEXTE_M, 20), CLAIR, 25)
    img.save(os.path.join(SORTIE, nom_fichier))


def planche_cranes():
    """Des coiffures qui couvrent davantage le crâne (moins « hobbit »)."""
    coiffures = [("courts", "Courts (avant)"), ("longs", "Longs dans la nuque"), ("criniere", "Crinière"),
                 ("frange", "Frange épaisse"), ("duvet", "Duvet ras")]
    items = []
    for c, nom in coiffures[1:]:
        items.append(("Héros · " + nom.lower(), P.enfant_surface(coiffure=c, chapeau_forme=None, ombrelle=False)))
    for c, nom in coiffures[1:]:
        items.append(("En bas · " + nom.lower(), P.enfant_dessous(coiffure=c)))
    img = Image.new("RGBA", (BW, BH), FOND + (255,))
    _grille_cellules(img, items, "Crâne : moins dégarni", "échelle du jeu 1:1 · loupe ×2 à droite",
                     "cranes.png", 4)


def planche_chapeaux():
    chapeaux = [
        ("Feutre penché (proposé)", P.enfant_surface(chapeau_forme="feutre")),
        ("Feutre très bas, sur un œil", P.enfant_surface(chapeau_forme="feutre_bas")),
        ("Melon trop grand", P.enfant_surface(chapeau_forme="melon")),
        ("Haut-de-forme cabossé", P.enfant_surface(chapeau_forme="haut_forme")),
        ("Feutre, crinière dessous", P.enfant_surface(chapeau_forme="feutre", coiffure="criniere")),
        ("Feutre, regard las", P.enfant_surface(chapeau_forme="feutre", yeux="las")),
        ("Feutre, manteau ardoise", P.enfant_surface(chapeau_forme="feutre", habit_nom="manteau_ardoise",
                                                    echarpe="rouille")),
        ("Feutre, oreille tombante", P.enfant_surface(chapeau_forme="feutre", oreille_forme="tombante")),
    ]
    img = Image.new("RGBA", (BW, BH), FOND + (255,))
    _grille_cellules(img, chapeaux, "Le chapeau noir trop grand", "échelle du jeu 1:1 · loupe ×2 à droite",
                     "chapeaux.png", 4)


def main():
    os.makedirs(SORTIE, exist_ok=True)
    planche_peuple()
    planche_variantes()
    planche_heros()
    planche_cranes()
    planche_chapeaux()
    print("planches : peuple, heros-variantes, heros, cranes, chapeaux →", os.path.relpath(SORTIE, RACINE))


if __name__ == "__main__":
    main()
