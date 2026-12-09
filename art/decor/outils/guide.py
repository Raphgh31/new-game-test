"""Plans du guide des salles (docs/hameau-guide.md), dessinés d'après les descriptions réelles des salles.

    python3 guide.py            (images dans docs/guide/salle_XX.png)

Lit apercu-jeu/monde/hameau/salles/salle_XX.json (produit par generer.py) : la grille, les sorties, les portes,
les souvenirs, les choses à observer, les lianes et les feuilles-ponts. Tout est montré, même ce que le décor cache
(passages derrière la cascade ou les herbes) : c'est un guide.
"""
import json
import os
import pathlib

from PIL import Image, ImageDraw, ImageFont

RACINE = pathlib.Path(__file__).resolve().parents[3]
SALLES = RACINE / "apercu-jeu" / "monde" / "hameau" / "salles"
SORTIE = RACINE / "docs" / "guide"
K = 8                                   # pixels par tuile
MARGE = 34
HAUT = 58                               # marge du haut : le titre, puis les sorties du haut

FOND = (247, 243, 231)
PLEIN = (88, 80, 70)
PLATEFORME = (150, 120, 84)
TEXTE = (40, 36, 32)
SOUVENIR = (150, 92, 186)
PORTE = (214, 150, 46)
SORTIE_C = (46, 120, 96)
OBSERVER = (90, 120, 150)
PLANTE = (70, 150, 80)


def police(t, gras=False):
    nom = "DejaVuSans-Bold.ttf" if gras else "DejaVuSans.ttf"
    for d in ("/usr/share/fonts/truetype/dejavu/", "/usr/share/fonts/TTF/"):
        if os.path.exists(d + nom):
            return ImageFont.truetype(d + nom, t)
    return ImageFont.load_default()


F = police(13)
FG = police(13, True)


def etiquette(d, x, y, texte, coul, ancre="mm"):
    bb = d.textbbox((x, y), texte, font=FG, anchor=ancre)
    d.rectangle([bb[0] - 3, bb[1] - 2, bb[2] + 3, bb[3] + 2], fill=coul)
    d.text((x, y), texte, font=FG, fill=(255, 255, 255), anchor=ancre)


def dessiner(sid):
    s = json.loads((SALLES / f"salle_{sid}.json").read_text(encoding="utf-8"))
    g = s["grille"]
    h, w = len(g), len(g[0])
    im = Image.new("RGB", (w * K + 2 * MARGE, h * K + MARGE + HAUT), FOND)
    d = ImageDraw.Draw(im)
    X = lambda px: MARGE + px / 16 * K
    Y = lambda py: HAUT + py / 16 * K
    for ty, ligne in enumerate(g):
        for tx, ch in enumerate(ligne):
            x0, y0 = MARGE + tx * K, HAUT + ty * K
            if ch == "#":
                d.rectangle([x0, y0, x0 + K - 1, y0 + K - 1], fill=PLEIN)
            elif ch == "=":
                d.rectangle([x0, y0, x0 + K - 1, y0 + 2], fill=PLATEFORME)
            elif ch in "abcd":
                # pentes 1 pour 2 : a, b montent vers la droite ; c, d descendent
                haut = {"a": (K, K / 2), "b": (K / 2, 0), "c": (0, K / 2), "d": (K / 2, K)}[ch]
                d.polygon([(x0, y0 + haut[0]), (x0 + K, y0 + haut[1]), (x0 + K, y0 + K), (x0, y0 + K)], fill=PLEIN)
    d.rectangle([MARGE - 1, HAUT - 1, MARGE + w * K, HAUT + h * K], outline=(60, 56, 50))
    # sorties : flèches au bord, avec le numéro de la salle voisine
    for so in s["sorties"]:
        a, b = so["debut"], so["fin"]
        m = (a + b) / 2
        if so["cote"] in ("gauche", "droite"):
            x = MARGE - 2 if so["cote"] == "gauche" else MARGE + w * K + 1
            d.line([x, Y(a), x, Y(b)], fill=SORTIE_C, width=5)
            etiquette(d, x + (-16 if so["cote"] == "gauche" else 16), Y(m), so["vers"], SORTIE_C)
        else:
            y = HAUT - 2 if so["cote"] == "haut" else HAUT + h * K + 1
            d.line([X(a), y, X(b), y], fill=SORTIE_C, width=5)
            etiquette(d, X(m), y + (-15 if so["cote"] == "haut" else 15), so["vers"], SORTIE_C)
    for p in s["plantes"]:
        if p["type"] == "lianes":
            x = X(p["x"])
            for i in range(-2, 3):
                d.line([x + i * 3, Y(p["y"] - p.get("hauteur", 96)), x + i * 3, Y(p["y"])], fill=PLANTE, width=2)
        elif p["type"] == "feuille_pont":
            lg = p.get("longueur", 64)
            for i in range(0, int(lg / 16 * K), 6):
                d.line([X(p["x"]) + i, Y(p["y"]) - 1, X(p["x"]) + i + 3, Y(p["y"]) - 1], fill=PLANTE, width=3)
    for o in s["observables"]:
        x, y = X(o["x"]), Y(o["y"]) - 10
        d.ellipse([x - 6, y - 4, x + 6, y + 4], outline=OBSERVER, width=2)
        d.ellipse([x - 2, y - 2, x + 2, y + 2], fill=OBSERVER)
    for p in s["portes"]:
        x, y = X(p["x"]), Y(p["y"])
        d.rounded_rectangle([x - 6, y - 22, x + 6, y], radius=6, fill=PORTE)
        etiquette(d, x, y - 32, "→ " + p["vers"], PORTE)
    for so in s["souvenirs"]:
        x, y = X(so["x"]), Y(so["y"]) - 10
        d.polygon([(x, y - 9), (x + 8, y), (x, y + 9), (x - 8, y)], fill=SOUVENIR, outline=(255, 255, 255))
    if "depart" in s["arrivees"]:
        x, y = X(s["arrivees"]["depart"][0]), Y(s["arrivees"]["depart"][1])
        d.ellipse([x - 5, y - 18, x + 5, y - 8], fill=TEXTE)
    d.text((MARGE, 8), f"{s['id']} · {s['nom']}", font=police(16, True), fill=TEXTE)
    SORTIE.mkdir(parents=True, exist_ok=True)
    im.save(SORTIE / f"salle_{sid}.png", optimize=True)
    return im.size


def legende():
    im = Image.new("RGB", (760, 40), FOND)
    d = ImageDraw.Draw(im)
    x = 10
    for nom, dessin in (("sortie vers la salle", "sortie"), ("porte (↑)", "porte"), ("souvenir", "souvenir"),
                        ("à observer (↑)", "oeil"), ("plateforme traversable", "plate"),
                        ("feuille-pont / lianes", "plante")):
        if dessin == "sortie":
            etiquette(d, x + 10, 20, "12", SORTIE_C)
        elif dessin == "porte":
            d.rounded_rectangle([x + 4, 9, x + 16, 31], radius=6, fill=PORTE)
        elif dessin == "souvenir":
            d.polygon([(x + 10, 11), (x + 18, 20), (x + 10, 29), (x + 2, 20)], fill=SOUVENIR)
        elif dessin == "oeil":
            d.ellipse([x + 4, 16, x + 16, 24], outline=OBSERVER, width=2)
            d.ellipse([x + 8, 18, x + 12, 22], fill=OBSERVER)
        elif dessin == "plate":
            d.rectangle([x, 18, x + 20, 20], fill=PLATEFORME)
        else:
            d.line([x, 20, x + 20, 20], fill=PLANTE, width=3)
        d.text((x + 26, 20), nom, font=F, fill=TEXTE, anchor="lm")
        x += 30 + d.textlength(nom, font=F) + 14
    im = im.crop((0, 0, int(x), 40))
    im.save(SORTIE / "legende.png", optimize=True)


if __name__ == "__main__":
    for i in range(1, 31):
        dessiner(f"{i:02d}")
    legende()
    print(f"plans : {SORTIE}")
