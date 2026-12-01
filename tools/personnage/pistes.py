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
import parapluie as P  # noqa: E402
import vagabond as V  # noqa: E402
from planche import (BH, BW, CLAIR, DOUX, F_MONO, F_TEXTE, F_TEXTE_M, F_TITRE,  # noqa: E402
                     FOND, K, SORTIE, TRAIT, _paragraphe, font, salle)


def coller(img, p, x_axe, y_sol, coloris=V.COLORIS_DEFAUT, autres=None):
    img.alpha_composite(V.image(V.dessiner(p), coloris, autres), (x_axe - V.AXE_X, y_sol - V.SOL_Y))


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


# ------------------------------------------------------------------ parapluies
def parapluies():
    """Six prototypes : dans le dos, ouvert sur les cornes, à bout de bras, en parade."""
    img = Image.new("RGBA", (BW, BH), FOND + (255,))
    d = ImageDraw.Draw(img)
    cw, ch = 206, 160
    cellules = []
    for n, (cle, m) in enumerate(P.MODELES.items()):
        col, lig = n % 3, n // 3
        x0, y0 = 8 + col * (cw + 4), 28 + lig * (ch + 4)
        d.rectangle([x0, y0, x0 + cw - 1, y0 + 104], fill=(40, 40, 43))
        sol = y0 + 94
        d.rectangle([x0, sol, x0 + cw - 1, y0 + 104], fill=(72, 72, 78))
        d.line([x0, sol, x0 + cw - 1, sol], fill=(98, 98, 104))
        ps, pal = P.poses(cle), P.palette(cle)
        coller(img, ps["dos"], x0 + 26, sol, autres=pal)
        coller(img, ps["ouvert"], x0 + 72, sol, autres=pal)
        coller(img, ps["tenu"], x0 + 114, sol, autres=pal)
        coller(img, ps["parade"], x0 + 166, sol, autres=pal)
        d.rectangle([x0, y0, x0 + cw - 1, y0 + ch - 1], outline=TRAIT)
        cellules.append((x0, y0, m.nom + ("  (proposé)" if cle == P.MODELE_DEFAUT else ""), m.texte))
    img = img.resize((BW * K, BH * K), Image.NEAREST).convert("RGB")
    d = entete(img, "Le parapluie : prototypes", "échelle du jeu 1:1 · dans le dos · sur les cornes · à bout de bras · parade")
    for x0, y0, nom, txt in cellules:
        d.text(((x0 + 6) * K, (y0 + 108) * K), nom, font=font(F_TEXTE_M, 25), fill=CLAIR)
        _paragraphe(d, txt, (x0 + 6) * K, (y0 + 119) * K, (cw - 12) * K, font(F_TEXTE, 21), DOUX, 27)
    img.save(os.path.join(SORTIE, "parapluies.png"))


def parapluie_en_jeu():
    """Le parapluie dans les animations : planer, attaque, et les deux façons de l'ouvrir."""
    pal = P.palette(P.MODELE_DEFAUT)
    A = {cle: (nom, ips, fr) for nom, cle, ips, _, fr, _d in P.animations(P.MODELE_DEFAUT)}
    img = Image.new("RGBA", (BW, BH), FOND + (255,))
    d = ImageDraw.Draw(img)
    lignes = [("planer", 8), ("saut", 6), ("marche", 8), ("course", 8), ("repos", 8)]
    ay, rh, lab = 34, 62, 70
    for r, (cle, n) in enumerate(lignes):
        y = ay + r * rh
        sol = y + rh - 6
        d.line([10 + lab - 4, sol, 400, sol], fill=TRAIT)
        for i, p in enumerate(A[cle][2][:n]):
            coller(img, p, 10 + lab + 18 + i * 40, sol, autres=pal)
    # à droite : ouvert sur les cornes, ou tenu à bout de bras
    ps = P.poses(P.MODELE_DEFAUT)
    rx = 420
    d.rectangle([rx, 120, BW - 10, 230], fill=(40, 40, 43))
    d.rectangle([rx, 206, BW - 10, 230], fill=(72, 72, 78))
    coller(img, ps["ouvert"], rx + 52, 206, autres=pal)
    coller(img, ps["tenu"], rx + 150, 206, autres=pal)
    d.rectangle([rx, 120, BW - 10, 230], outline=TRAIT)
    img = img.resize((BW * K, BH * K), Image.NEAREST).convert("RGB")
    d = entete(img, "Le parapluie en jeu", f"échelle du jeu 1:1 · modèle « {P.MODELES[P.MODELE_DEFAUT].nom} »")
    noms = {"planer": "Planer", "attaque": "Attaque", "saut": "Saut, il l'ouvre", "marche": "Marche",
            "course": "Course", "repos": "Repos"}
    for r, (cle, n) in enumerate(lignes):
        y = ay + r * rh
        d.text((10 * K, (y + 18) * K), noms[cle], font=font(F_TEXTE_M, 24), fill=CLAIR)
        d.text((10 * K, (y + 29) * K), f"{len(A[cle][2])} im. · {A[cle][1]} im/s", font=font(F_MONO, 18), fill=DOUX)
    d.text(((rx + 6) * K, 104 * K), "Deux façons de l'ouvrir", font=font(F_TEXTE_M, 24), fill=CLAIR)
    d.text(((rx + 52) * K, 214 * K), "sur les cornes", font=font(F_TEXTE, 20), fill=DOUX, anchor="ma")
    d.text(((rx + 150) * K, 214 * K), "à bout de bras", font=font(F_TEXTE, 20), fill=DOUX, anchor="ma")
    _paragraphe(d, "Sur les cornes : ses cornes ont percé la toile, le parapluie y reste accroché. "
                "Silhouette unique, mains libres. À bout de bras : plus lisible comme parapluie, "
                "plus classique.", rx * K, 240 * K, (BW - 10 - rx) * K, font(F_TEXTE, 20), DOUX, 27)
    img.save(os.path.join(SORTIE, "parapluie-en-jeu.png"))


def main():
    os.makedirs(SORTIE, exist_ok=True)
    ecrus()
    yeux()
    armes()
    parapluies()
    parapluie_en_jeu()
    combat()
    print("pistes : ecrus, yeux, armes, parapluies, parapluie-en-jeu, attaque-parade (+ aperçus GIF)")



# ------------------------------------------------------------------ attaque et parade
def combat():
    """Chaque image à l'échelle du jeu, avec sa durée : la frise du bas montre
    le rythme (les images longues sont les temps tenus)."""
    import combat as CB
    pal = P.palette(P.MODELE_DEFAUT)
    par = CB.parade()
    sections = [
        ("Attaque : l'estoc et la bouffée", CB.attaque(), 40),
        ("Parade : il ouvre, fait tourner, encaisse, referme",
         par["entree"] + par["tenue"] + par["choc"] + par["sortie"], 35),
    ]
    HB = 430                                  # planche plus haute que l'image de jeu
    img = Image.new("RGBA", (BW, HB), FOND + (255,))
    d = ImageDraw.Draw(img)
    marques = []
    y0 = 44
    for titre, seq, _ in sections:
        par_rang = (len(seq) + 1) // 2
        pas = (BW - 40) // par_rang
        rangs = []
        for r in range(2):
            sol = y0 + 58 + r * 64
            d.rectangle([8, sol - 56, BW - 9, sol + 5], fill=(40, 40, 43))
            d.rectangle([8, sol, BW - 9, sol + 5], fill=(72, 72, 78))
            for i, (p, ms) in enumerate(seq[r * par_rang:(r + 1) * par_rang]):
                coller(img, p, 24 + i * pas, sol, autres=pal)
                rangs.append((r * par_rang + i, 24 + i * pas, sol, ms))
        # frise du rythme : chaque image prend une largeur proportionnelle à sa durée
        total = sum(ms for _, ms in seq)
        x = 8
        yb = y0 + 58 + 64 + 12
        for i, (_, ms) in enumerate(seq):
            w = (BW - 17) * ms / total
            d.rectangle([round(x), yb, round(x + w) - 1, yb + 5], fill=(150, 144, 128) if i % 2 else (96, 92, 82))
            x += w
        marques.append((titre, y0, yb, total, len(seq), rangs))
        y0 = yb + 34
    img = img.resize((BW * K, HB * K), Image.NEAREST).convert("RGB")
    d = entete(img, "Attaque et parade", "échelle du jeu 1:1 · parapluie « enterrement »")
    for titre, y0, yb, total, n, rangs in marques:
        d.text((8 * K, (y0 - 13) * K), titre, font=font(F_TEXTE_M, 25), fill=CLAIR)
        d.text(((BW - 9) * K, (y0 - 12) * K), f"{n} images · {total / 1000:.2f} s", font=font(F_MONO, 19),
               fill=DOUX, anchor="ra")
        for i, x, sol, ms in rangs:
            d.text(((x - 15) * K, (sol - 55) * K), f"{i + 1} · {ms} ms", font=font(F_MONO, 15), fill=DOUX)
        d.text((8 * K, (yb + 7) * K), "rythme : une case par image, largeur = durée", font=font(F_MONO, 16),
               fill=DOUX)
    _paragraphe(d, "Attaque : il soulève sa canne, la ramène et se tasse ; un temps suspendu ; le coup part en "
                "deux images étirées ; au bout du geste le parapluie s'ouvre d'un coup sec (la bouffée), "
                "retombe, se referme, et retourne dans son dos. Parade : la toile claque en s'ouvrant, il la fait "
                "tourner (les baleines défilent) ; au choc il glisse d'un pas en arrière. La capuche suit "
                "toujours le corps avec un temps de retard, la cape encore après.",
                8 * K, (HB - 46) * K, (BW - 16) * K, font(F_TEXTE, 20), DOUX, 27)
    img.save(os.path.join(SORTIE, "attaque-parade.png"))

    # aperçus animés, agrandis ×4, avec les vraies durées
    for nom, seq in (("apercu-attaque.gif", CB.attaque()),
                     ("apercu-parade.gif", CB.sequence_parade())):
        ims, durs = [], []
        repos = P.anim_repos(P.MODELES[P.MODELE_DEFAUT])
        tout = [(p, 166) for p in repos[:4]] + seq + [(p, 166) for p in repos[:4]]
        for p, ms in tout:
            p.yeux = p.yeux or "proches"
            im = Image.new("RGBA", (64, 50), (58, 57, 54, 255))
            im.alpha_composite(V.image(V.dessiner(p), autres=pal).crop((6, 6, 70, 56)))
            ims.append(im.resize((256, 200), Image.NEAREST).convert("RGB"))
            durs.append(ms)
        ims[0].save(os.path.join(SORTIE, nom), save_all=True, append_images=ims[1:], duration=durs,
                    loop=0, disposal=1)


if __name__ == "__main__":
    main()
