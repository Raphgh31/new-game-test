"""Planches de référence (0, A à F), feuilles de sprites et essai d'échelle.

Lancer depuis ce dossier :  python3 planches.py
Tout est régénéré dans art/personnages/planches/ et art/personnages/sprites/.
Les planches sont agrandies en nombre entier (au plus proche) ; les sprites
restent à leur taille réelle.
"""
import json
import os
from PIL import Image, ImageDraw, ImageFont

from moteur import Toile, PALETTE, NOMS, rgb, agrandir, couleurs_utilisees, RAMPES
import heros as h
import poses as p
import peuple as pp
import orientation as ori
import ombrelle as omb
from yeux import NOMS_FR, PENCHE
import yeux as yx

ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.dirname(ICI)
DOS_PLANCHES = os.path.join(RACINE, "planches")
DOS_SPRITES = os.path.join(RACINE, "sprites")

FOND = (27, 22, 25)
TRAIT = (59, 52, 57)
ENCRE = (239, 226, 201)
GRIS = (163, 142, 120)
DISCRET = (111, 108, 106)

_f = {}


def police(nom, taille):
    chemins = {
        "titre": "/usr/share/fonts/truetype/freefont/FreeSerif.ttf",
        "titre_i": "/usr/share/fonts/truetype/freefont/FreeSerifItalic.ttf",
        "texte": "/usr/share/fonts/opentype/inter/Inter-Regular.otf",
        "texte_m": "/usr/share/fonts/opentype/inter/Inter-Medium.otf",
    }
    cle = (nom, taille)
    if cle not in _f:
        _f[cle] = ImageFont.truetype(chemins[nom], taille)
    return _f[cle]


def recadrer(t, y0=None, y1=None, marge=2):
    x0, yy0, x1, yy1 = t.boite()
    y0 = yy0 if y0 is None else y0
    y1 = yy1 if y1 is None else y1
    return t.image().crop((x0 - marge, y0 - marge, x1 + 1 + marge, y1 + 1 + marge))


class Planche:
    def __init__(self, w, h, numero, titre, sous_titre):
        self.im = Image.new("RGB", (w, h), FOND)
        self.d = ImageDraw.Draw(self.im)
        self.w, self.h = w, h
        self.d.text((64, 44), f"{numero}  {titre}", font=police("titre", 46), fill=ENCRE)
        self.d.text((66, 104), sous_titre, font=police("texte", 19), fill=GRIS)

    def titre_section(self, x, y, texte, detail=None):
        self.d.text((x, y), texte, font=police("titre", 28), fill=ENCRE)
        if detail:
            l = self.d.textlength(texte, font=police("titre", 28))
            self.d.text((x + l + 14, y + 9), detail, font=police("texte", 16), fill=DISCRET)

    def filet(self, x0, y0, x1, y1):
        self.d.line([(x0, y0), (x1, y1)], fill=TRAIT, width=1)

    def rang(self, x, y, items, k, ecart=28, legende=True, sol_commun=True, fond=None, col_min=0):
        """Aligne des sprites sur une même ligne de sol. items = [(toile, légende)]."""
        if sol_commun:
            tops = [t.boite()[1] for t, _ in items]
            bots = [t.boite()[3] for t, _ in items]
            y0, y1 = min(tops), max(bots)
        cx = x
        hauteur = 0
        for t, lab in items:
            im = recadrer(t, y0, y1) if sol_commun else recadrer(t)
            im = agrandir(im, k)
            col = max(im.width, col_min)
            fd = fond(t) if callable(fond) else fond
            cx_col, cx = cx, cx + (col - im.width) // 2
            if fd:
                self.d.rectangle([cx, y, cx + im.width - 1, y + im.height - 1], fill=fd)
            self.im.paste(im, (cx, y), im)
            if legende and lab:
                lignes = lab.split("\n")
                for i, l in enumerate(lignes):
                    f = police("texte_m", 16) if i == 0 else police("texte", 14)
                    teinte = ENCRE if i == 0 else DISCRET
                    lw = self.d.textlength(l, font=f)
                    self.d.text((cx_col + (max(im.width, col_min) - lw) / 2, y + im.height + 10 + i * 20), l,
                                font=f, fill=teinte)
            cx = cx_col + col + ecart
            hauteur = max(hauteur, im.height)
        return cx - ecart, hauteur

    def texte(self, x, y, lignes, taille=16, couleur=None, inter=22):
        for i, l in enumerate(lignes):
            self.d.text((x, y + i * inter), l, font=police("texte", taille), fill=couleur or GRIS)

    def enregistrer(self, nom):
        os.makedirs(DOS_PLANCHES, exist_ok=True)
        self.im.save(os.path.join(DOS_PLANCHES, nom))


def hauteur(t):
    b = t.boite()
    return b[3] - b[1] + 1


# --- Planche 0 : bible graphique ------------------------------------------------------
def planche_bible():
    P = Planche(1920, 1080, "0.", "Bible graphique", "Proportions, palette et règles de construction de l'espèce. "
                "Grille de 1 px = 1 pixel de jeu (image 960 × 540).")
    k = 6
    t = h.vue("face")
    im = agrandir(recadrer(t, marge=0), k)
    x0, y0 = 120, 190
    # quadrillage d'un pixel de jeu sur 16 px (une tuile)
    P.d.rectangle([x0 - 1, y0 - 1, x0 + im.width, y0 + im.height], outline=TRAIT)
    P.im.paste(im, (x0, y0), im)
    b = t.boite()
    def ligne_y(yy, txt):
        Y = y0 + (yy - b[1]) * k
        P.d.line([(x0 + im.width + 12, Y), (x0 + im.width + 40, Y)], fill=GRIS)
        P.d.text((x0 + im.width + 48, Y - 10), txt, font=police("texte", 15), fill=GRIS)
    ligne_y(b[1], "0 · haut des pétales")
    ligne_y(37, "6 · haut du crâne")
    ligne_y(59, "28 · menton — tête 22 × 22 px, yeux 6 × 8")
    ligne_y(64, "33 · col (la capuche rabattue)")
    ligne_y(86, "55 · bas de la cape et de la tunique")
    ligne_y(b[3], "64 · sol")
    # palette
    xs, ys = 760, 200
    P.titre_section(xs, ys - 20, "Palette", "20 couleurs pour tout le casting")
    groupes = [
        ("Héros", ["ivoire_ch", "ivoire_ch_o", "creme", "or", "rousseur", "brun_cl", "brun", "brun_f", "taupe", "beige"]),
        ("Peuple", ["ivoire_fr", "ivoire_fr_o", "pierre_cl", "pierre", "ardoise", "anthracite", "contour", "noir"]),
        ("Ombrelle", ["reflet", "gris_doux"]),
    ]
    yy = ys + 40
    for nom, cols in groupes:
        P.d.text((xs, yy), nom, font=police("texte_m", 16), fill=ENCRE)
        yy += 28
        for i, c in enumerate(cols):
            cx = xs + (i % 5) * 200
            cy = yy + (i // 5) * 56
            P.d.rectangle([cx, cy, cx + 40, cy + 40], fill=rgb(c), outline=TRAIT)
            P.d.text((cx + 52, cy + 2), c.replace("_", " "), font=police("texte_m", 15), fill=ENCRE)
            P.d.text((cx + 52, cy + 22), PALETTE[c], font=police("texte", 13), fill=DISCRET)
        yy += ((len(cols) - 1) // 5 + 1) * 56 + 18
    # règles
    yr = yy + 10
    P.titre_section(xs, yr, "Règles de construction")
    regles = [
        "Lumière unique en haut à gauche ; trois tons par matière (ombre, base, lumière), sans dégradé ni anticrénelage.",
        "Contour extérieur d'un pixel (contour #262027) ; à l'intérieur, les formes se séparent par leur ton d'ombre.",
        "Les yeux : deux formes noires sans pupille, dans la moitié basse du crâne. L'expression passe par leur forme",
        "  (ovale, goutte, demi-lune, arc), leur taille, leur écart, leur hauteur. Jamais de bouche, de nez ni de sourcil.",
        "La tête nue et pâle est l'identité de l'espèce ; sa silhouette (goutte, flamme, éclats…) distingue chacun.",
        "Le héros ne porte jamais de capuche (elle reste rabattue en col) ; pétales décolorés et rousseurs = la surface.",
        "Le peuple : peau ivoire froid ; un seul patron de manteau à col roulé, ouvert devant, sans décor.",
        "Tailles : héros 64 px (enfant) ; peuple de 51 px (enfant) à 71 px (adulte). Tuiles de 16 px.",
        "Agrandir uniquement en nombre entier et au plus proche (×2 en 1080p, ×4 en 4K).",
    ]
    P.texte(xs, yr + 48, regles, taille=16, inter=26)
    P.enregistrer("planche-0-bible.png")


# --- Planche A : le héros ---------------------------------------------------------------
def planche_heros():
    P = Planche(1920, 1400, "A.", "Le héros", "Enfant du peuple souterrain, élevé à la surface. 64 px. "
                "Pétales décolorés par le soleil, rousseurs discrètes, col qui est la capuche jamais portée.")
    k = 4
    vues = [(ori.personnage("heros", a), lab) for a, lab in ori.ANGLES]
    vues.append((ori.personnage("heros", 45).silhouette("contour"), "silhouette"))
    P.titre_section(64, 160, "Vues", "×4 — la face est tournée de 18°, comme sur la référence")
    P.rang(64, 210, vues, k, ecart=20,
           fond=lambda t: (232, 225, 211) if t.c[t.occ][0] == "contour" and len(set(t.c[t.occ])) == 1 else None)
    # ombrelle : sans / fermée / ouverte
    P.titre_section(1360, 160, "Avec l'ombrelle", "×3")
    P.rang(1360, 210, [(p.pose("debout"), "sans"), (p.pose("ombrelle_fermee"), "fermée"),
                       (p.pose("ombrelle_ouverte"), "ouverte")], 3, ecart=24)
    P.filet(64, 560, 1856, 560)
    P.titre_section(64, 590, "Attitudes", "×3")
    att = [("debout", "debout"), ("marche_1", "marche"), ("course_1", "course"), ("accroupi", "accroupi"),
           ("assis", "assis"), ("regard_haut", "regard en haut"), ("tete_inclinee", "tête inclinée"),
           ("surprise", "surprise"), ("triste", "abattu")]
    P.rang(64, 640, [(p.pose(n), l) for n, l in att], 3, ecart=22)
    P.filet(64, 1000, 1856, 1000)
    P.titre_section(64, 1030, "Taille réelle", "×1 puis ×2 — c'est ainsi qu'on le voit en 1080p")
    tout = [t for t, _ in vues[:5]] + [p.pose(n) for n, _ in att]
    x = 64
    for t in tout:
        im = recadrer(t, 28, 94)
        P.im.paste(im, (x, 1090), im)
        x += im.width + 6
    x = 64
    for t in tout:
        im = agrandir(recadrer(t, 28, 94), 2)
        P.im.paste(im, (x, 1190), im)
        x += im.width + 10
    P.texte(64, 1350, ["Lisibilité : la silhouette tient par la tête en soleil, le col sombre et la cape en cloche ; "
                       "les deux yeux restent lisibles même à ×1."], taille=16)
    P.enregistrer("planche-A-heros.png")


# --- Planche B : le peuple -------------------------------------------------------------
def planche_peuple():
    P = Planche(1920, 1180, "B.", "Le peuple souterrain", "Même espèce que le héros : tête nue et pâle, deux yeux noirs, "
                "manteau simple à col roulé. Ce qui les distingue d'abord : la silhouette de la tête.")
    k = 4
    items = [(ori.personnage("heros"), "le héros\n64 px")]
    for n in ori.ORDRE:
        t = ori.personnage(n)
        I = ori.PEUPLE[n]
        items.append((t, f"{I['titre']}\n{I['sous_titre']} · {hauteur(t)} px"))
    P.rang(64, 190, items, k, ecart=12, col_min=180)
    P.filet(64, 650, 1856, 650)
    P.titre_section(64, 680, "Silhouettes", "on reconnaît chacun à sa tête, même en ombre chinoise")
    P.rang(64, 730, [(t.silhouette("contour"), None) for t, _ in items], 2, ecart=40, legende=False,
           fond=(232, 225, 211))
    P.titre_section(64, 930, "Taille réelle", "×1")
    x = 64
    for t, _ in items:
        im = recadrer(t, 14, 94)
        P.im.paste(im, (x, 990), im)
        x += im.width + 8
    P.texte(900, 990, ["Enfants : tête énorme, corps minuscule, pèlerine courte (51 px).",
                       "Adolescents : corps plus long, manteau aux genoux (60–61 px).",
                       "Adultes : silhouette verticale, manteau long à pointes (68–71 px).",
                       "Anciens : voûtés, tête étirée ou qui retombe, manteau qui traîne, bâton (65–70 px)."],
            taille=16, inter=26)
    P.enregistrer("planche-B-peuple.png")


# --- Planche C : expressions -------------------------------------------------------------
BASE = dict(hx=pp.CX, hy=54, rx=10.5, ry=10, forme="rond", yeux="G", ecart=4, pos_yeux=(0, 0),
            epaules=(65, 86), larg_epaules=11, larg_bas=19, manteau="manteau_gris", pieds=(-4, 3))


def var(**k):
    P = dict(BASE)
    P.update(k)
    return pp.personne(P)


def tete_heros(expr, vue="face"):
    t = ori.personnage("heros", ori.ANGLE_FACE if vue == "face" else 45, expr, marque=True)
    t = h.incliner(t, yx.PENCHE_HEROS[yx.VARIANTE_HEROS].get(expr, 0))
    return t.image().crop((24, 26, 72, 66))


GABARIT = dict(cx=ori.CX, hy=54, rx=10.5, ry=10, yeux="G", ecart=4, y_yeux=-2, epaules=(65, 86),
               larg_epaules=11, larg_bas=19, manteau="manteau_gris")


# Comme le panneau de droite de la référence : chaque expression sur une autre tête.
PANNEAU_PEUPLE = [("goutte", "neutre"), ("flamme", "curieux"), ("oignon", "intrigue"), ("tombante", "triste"),
                  ("goutte", "inquiet"), ("rond", "effraye"), ("pousses", "etonne"), ("frange", "fatigue"),
                  ("eclats", "determine"), ("oignon", "concentre"), ("rond", "content"), ("tombante", "endormi")]


def tete_peuple(forme, expr):
    S = dict(GABARIT, forme=forme, sens=-1 if forme == "tombante" else 1)
    t = ori.dessiner(S, ori.ANGLE_FACE, expr)
    t = h.incliner(t, PENCHE.get(expr, 0), y_cou=GABARIT["hy"] + 10, haut=GABARIT["hy"] - 18)
    return t.image().crop((24, 28, 72, 68))


def planche_expressions():
    P = Planche(1920, 1240, "C.", "Expressions", "Sans bouche ni sourcil, comme sur la référence : l'œil devient "
                "ovale, goutte, arc ou bol ; il grandit, rétrécit, se décale ; la tête penche.")
    k = 3
    cw = 150
    # à gauche : le héros, de face puis de trois-quarts
    P.titre_section(64, 160, "Le héros", "×3 — d'après la référence (planche C2, variante A) ; face, puis ¾")
    for i, e in enumerate(yx.ORDRE_HEROS):
        col, bloc = i % 6, i // 6
        for j, v in enumerate(("face", "tq")):
            x = 64 + col * cw
            y = 220 + bloc * 500 + j * 200
            im = tete_heros(e, v)
            big = agrandir(im, k)
            P.im.paste(big, (x, y), big)
            P.im.paste(im, (x + big.width - im.width, y + big.height + 4), im)
            if j == 0:
                lw = P.d.textlength(yx.NOMS_HEROS[e], font=police("texte_m", 16))
                P.d.text((x + (big.width - lw) / 2, y - 26), yx.NOMS_HEROS[e], font=police("texte_m", 16),
                         fill=ENCRE)
    P.filet(1000, 160, 1000, 1200)
    # à droite : le peuple, une tête différente par expression
    P.titre_section(1040, 160, "Le peuple", "×4 — une silhouette de tête par case")
    for i, (forme, e) in enumerate(PANNEAU_PEUPLE):
        x = 1040 + (i % 4) * 205
        y = 220 + (i // 4) * 330
        im = tete_peuple(forme, e)
        big = agrandir(im, 4)
        P.im.paste(big, (x, y), big)
        P.im.paste(im, (x + big.width - im.width, y + big.height + 4), im)
        lw = P.d.textlength(NOMS_FR[e], font=police("texte_m", 16))
        P.d.text((x + (big.width - lw) / 2, y - 26), NOMS_FR[e], font=police("texte_m", 16), fill=ENCRE)
    P.enregistrer("planche-C-expressions.png")


# --- Planche C2 : expressions du héros d'après la référence ------------------------------------
REFERENCE = os.path.join(RACINE, "reference", "planche-reference.webp")
# centres des 11 têtes du panneau « Expressions (yeux) » de la référence (1536 × 1024)
TETES_REF = [(1200, 552), (1286, 552), (1376, 552), (1458, 552), (1200, 614), (1286, 614), (1376, 614),
             (1458, 614), (1200, 685), (1286, 685), (1376, 685)]
VARIANTES_YEUX = [("A", "A. Fidèle", "formes et inclinaisons relevées au pixel sur la référence"),
                  ("B", "B. Accentuée", "les mêmes, poussées pour se lire à ×1 ; la tête penche"),
                  ("C", "C. A + reflet", "un pixel de lumière dans les yeux ouverts")]


def tete_heros_variante(expr, v, cadre=(22, 26, 76, 64)):
    t = ori.personnage("heros", None, expr, variante_yeux=v, marque=True)
    t = h.incliner(t, yx.PENCHE_HEROS[v].get(expr, 0))
    return t.image().crop(cadre)


def planche_expressions_heros():
    ref = Image.open(REFERENCE).convert("RGB")
    P = Planche(1920, 1740, "C2.", "Expressions du héros, d'après la référence",
                "Les yeux du panneau « Expressions (yeux) » repris un à un sur le héros, dans la pose de base. "
                "Variante A retenue le 3 décembre 2026 ; B et C gardées pour mémoire.")
    cw = 176
    x0 = 300
    # en-têtes et têtes de la référence
    for i, e in enumerate(yx.ORDRE_HEROS):
        x = x0 + i * cw
        nom = yx.NOMS_HEROS[e]
        lw = P.d.textlength(nom, font=police("texte_m", 17))
        P.d.text((x + (162 - lw) / 2, 168), nom, font=police("texte_m", 17), fill=ENCRE)
        cx, cy = TETES_REF[yx.REF_HEROS[e] - 1]
        im = ref.crop((cx - 30, cy - 26, cx + 30, cy + 26)).resize((162, 140), Image.NEAREST)
        P.im.paste(im, (x, 200))
        P.d.text((x + 4, 346), f"réf. {yx.REF_HEROS[e]}", font=police("texte", 13), fill=DISCRET)
    P.d.text((64, 240), "Référence", font=police("titre", 24), fill=ENCRE)
    P.texte(64, 276, ["panneau de droite,", "agrandi ×2,7"], 14, DISCRET, 19)
    # les trois variantes, ×3 avec la taille réelle en médaillon
    y = 396
    for v, titre, desc in VARIANTES_YEUX:
        P.d.text((64, y + 30), titre, font=police("titre", 24), fill=ENCRE)
        mots, l, yy = desc.split(" "), "", y + 66
        for mot in mots:
            if P.d.textlength(l + " " + mot, font=police("texte", 14)) > 200:
                P.d.text((64, yy), l, font=police("texte", 14), fill=GRIS)
                l, yy = mot, yy + 19
            else:
                l = (l + " " + mot).strip()
        P.d.text((64, yy), l, font=police("texte", 14), fill=GRIS)
        for i, e in enumerate(yx.ORDRE_HEROS):
            im = tete_heros_variante(e, v)
            big = agrandir(im, 3)
            x = x0 + i * cw
            P.im.paste(big, (x, y), big)
            P.im.paste(im, (x + big.width - im.width + 10, y + big.height - 30), im)
        P.filet(64, y - 14, 1856, y - 14)
        y += 150
    # gros plan ×8 des yeux sur fond clair
    y += 10
    P.filet(64, y - 14, 1856, y - 14)
    P.titre_section(64, y, "Gros plan", "×8 sur fond clair — la zone des yeux, pixel par pixel")
    y += 52
    for v, titre, _ in VARIANTES_YEUX:
        P.d.text((64, y + 36), titre, font=police("texte_m", 16), fill=ENCRE)
        for i, e in enumerate(yx.ORDRE_HEROS):
            im = tete_heros_variante(e, v, (39, 42, 60, 58))
            big = agrandir(im, 8)
            x = x0 + i * cw
            P.d.rectangle([x, y, x + big.width - 1, y + big.height - 1], fill=(232, 225, 211))
            P.im.paste(big, (x, y), big)
        y += 140
    # taille réelle
    P.filet(64, y - 4, 1856, y - 4)
    P.titre_section(64, y + 6, "Taille réelle", "×1 (A, B, C) puis ×2, comme en 1080p")
    y += 56
    x = x0
    for v, _, _ in VARIANTES_YEUX:
        for e in yx.ORDRE_HEROS:
            im = tete_heros_variante(e, v, (26, 28, 70, 62))
            P.im.paste(im, (x, y), im)
            x += im.width + 2
        x += 30
    y += 74
    for j, (v, titre, _) in enumerate(VARIANTES_YEUX):
        x = 64 + (j % 2) * 900
        if j == 2:
            y += 104
        P.d.text((x, y - 22), titre, font=police("texte", 14), fill=DISCRET)
        for e in yx.ORDRE_HEROS:
            im = agrandir(tete_heros_variante(e, v, (26, 28, 70, 62)), 2)
            P.im.paste(im, (x, y), im)
            x += im.width + 6
    P.enregistrer("planche-C2-expressions-heros.png")


# --- Planche D : variations anatomiques --------------------------------------------------
def planche_variations():
    P = Planche(1920, 1400, "D.", "Grammaire anatomique", "Ce qui reste fixe : tête nue et pâle, deux yeux noirs, "
                "corps compact, manteau à col. Ce qui varie : la silhouette de la tête d'abord.")
    k = 3
    P.titre_section(64, 160, "Silhouettes de tête", "le premier signe qui distingue deux individus")
    formes = [("rond", "ronde"), ("goutte", "goutte d'eau"), ("flamme", "flamme"), ("tombante", "pointe tombante"),
              ("pousses", "pousses"), ("frange", "mèche balayée"), ("eclats", "éclats"), ("oignon", "oignon")]
    P.rang(64, 220, [(var(forme=f, sens=-1 if f in ("tombante", "frange") else 1), lab) for f, lab in formes],
           k, ecart=8, col_min=200)
    P.filet(64, 560, 1856, 560)
    P.titre_section(64, 590, "Yeux", "taille, écart, hauteur")
    yeux = [(dict(yeux="P"), "petits (5 px)"), (dict(), "grands (6 px)"), (dict(ecart=7), "écartés"),
            (dict(ecart=2), "rapprochés"), (dict(pos_yeux=(0, 2)), "bas"), (dict(pos_yeux=(0, -2)), "hauts")]
    P.rang(64, 640, [(var(**d), lab) for d, lab in yeux], k, ecart=8, col_min=150)
    P.titre_section(1000, 590, "Manteaux", "un seul patron, quatre longueurs")
    mant = [(var(epaules=(65, 80), larg_bas=20, manteau="manteau_taupe"), "pèlerine"),
            (var(epaules=(65, 86), manteau="manteau_beige"), "aux genoux"),
            (var(epaules=(65, 92), larg_bas=24, pointe=3, manteau="manteau_pierre"), "long"),
            (var(epaules=(65, 92), larg_bas=28, pointe=5, voute=2, manteau="manteau_gris"), "qui traîne")]
    P.rang(1000, 640, mant, k, ecart=8, col_min=200)
    P.filet(64, 960, 1856, 960)
    P.titre_section(64, 990, "Proportions", "indépendantes de l'âge")
    props = [
        (var(hy=60, rx=12, ry=11, epaules=(72, 88), larg_bas=24), "tête énorme, corps compact"),
        (var(hy=46, rx=9, ry=9, epaules=(56, 76), larg_bas=16), "membres longs"),
        (var(hy=40, rx=9.5, ry=10, forme="goutte", epaules=(51, 92), larg_bas=24, pointe=4,
             manteau="manteau_pierre", jambes="dessous"), "vertical"),
    ]
    P.rang(64, 1040, props, k, ecart=8, col_min=220)
    P.titre_section(1000, 990, "Asymétries", "légères, jamais monstrueuses")
    asy = [
        (h.incliner(var(forme="goutte"), 2, y_cou=64, haut=36), "tête penchée"),
        (var(expr="curieux"), "un œil plus haut"),
        (var(forme="flamme", sens=-1), "pointe à gauche"),
        (var(forme="flamme", sens=1), "pointe à droite"),
    ]
    P.rang(1000, 1040, asy, k, ecart=8, col_min=200)
    P.enregistrer("planche-D-variations.png")


# --- Planche G : orientations --------------------------------------------------------
def planche_orientations():
    P = Planche(1920, 2100, "G.", "Orientations de la pose de base", "Chacun pivote d'un seul bloc : yeux, pointes "
                "de la tête, pétales, ouverture du manteau, col et jambes tournent ensemble. Héros ×4, peuple ×3.")
    noms = ["heros"] + ori.ORDRE
    k = 3
    for i, n in enumerate(noms):
        S = ori.HEROS if n == "heros" else ori.PEUPLE[n]
        col, ligne = i % 2, i // 2
        if n == "heros":
            x, y = 64, 170
        else:
            j = i - 1
            col, ligne = j % 2, j // 2
            x, y = 64 + col * 920, 640 + ligne * 365
        titre = S["titre"] + ("" if n == "heros" else f" — {S['sous_titre']}")
        P.d.text((x, y), titre, font=police("titre", 24), fill=ENCRE)
        items = [(ori.personnage(n, a), lab if i < 3 else None) for a, lab in ori.ANGLES]
        if n == "heros":
            P.rang(x, y + 40, items, 4, ecart=16, col_min=220)
            P.texte(1250, y + 120, ["La face n'est jamais tout à fait de face :",
                                    "tournée de 18°, comme sur la référence,",
                                    "la pose de base paraît plus naturelle.",
                                    "",
                                    "Les pétales forment une couronne inclinée",
                                    "vers l'arrière : de profil, ils fuient derrière.",
                                    "De dos, la capuche jamais portée pend au col."], taille=16, inter=26)
            continue
        P.rang(x, y + 40, items, k, ecart=8, col_min=170, legende=(i < 3))
    P.filet(64, 610, 1856, 610)
    P.enregistrer("planche-G-orientations.png")


# --- Planche E : l'ombrelle --------------------------------------------------------------
def ombrelle_seule(f, w=72, hh=72):
    t = Toile(w, hh)
    f(t)
    t.contour()
    return t


def planche_ombrelle():
    P = Planche(1920, 1240, "E.", "L'ombrelle du père", "Laissée à sa naissance. Pour son peuple, un objet de survie ; "
                "sa doublure réfléchissante renvoie la lumière et éblouit sous terre.")
    k = 5
    seules = [
        (ombrelle_seule(lambda t: omb.fermee(t, 36, 18, 90, cote=-1)), "fermée\n33 px"),
        (ombrelle_seule(lambda t: omb.ouverte(t, 36, 64, -90, dessous=3)), "ouverte, vue de dessous\n38 px de large"),
        (ombrelle_seule(lambda t: omb.ouverte(t, 14, 40, 0, dessous=0)), "ouverte, de côté"),
        (ombrelle_seule(lambda t: (omb.ouverte(t, 36, 50, -90, dessous=5, eclat=True),
                                   omb.rayons(t, 36, 36, 90, n=5, long=14))),
         "la doublure renvoie la lumière"),
    ]
    P.titre_section(64, 160, "L'objet", "×5 — toile ivoire, baleines et crosse en bois, embout gris chaud")
    P.rang(64, 210, seules, k, ecart=50, sol_commun=False)
    P.filet(64, 640, 1856, 640)
    P.titre_section(64, 670, "En main", "×3")
    usages = [("ombrelle_fermee", "fermée"), ("ombrelle_epaule", "portée sur l'épaule"),
              ("ombrelle_ouverte", "ouverte"), ("parade", "parade"), ("attaque", "attaque (estoc)"),
              ("eblouir", "éblouir"), ("vol_plane", "vol plané")]
    P.rang(64, 720, [(p.pose(n), l) for n, l in usages], 3, ecart=26)
    P.texte(64, 1150, ["Elle reste un vrai parapluie : on frappe de la pointe, on pare avec la toile, on plane dessous, "
                       "on éblouit avec la doublure. Pas de lame, pas de transformation."], taille=16)
    P.enregistrer("planche-E-ombrelle.png")


# --- Planche F + feuilles de sprites ------------------------------------------------------
FEUILLES = {
    "heros_orientations": [(f"{a:03d}", (lambda a=a: ori.personnage("heros", a))) for a, _ in ori.ANGLES],
    "heros_marche": [(f"marche_{i}", (lambda i=i: p.pose(f"marche_{i}"))) for i in range(1, 5)],
    "heros_course": [(f"course_{i}", (lambda i=i: p.pose(f"course_{i}"))) for i in range(1, 5)],
    "heros_attitudes": [(n, (lambda n=n: p.pose(n))) for n in
                        ["debout", "accroupi", "assis", "regard_haut", "tete_inclinee", "surprise", "triste"]],
    "heros_ombrelle": [(n, (lambda n=n: p.pose(n))) for n in
                       ["ombrelle_fermee", "ombrelle_epaule", "ombrelle_ouverte", "parade", "attaque",
                        "eblouir", "vol_plane"]],
    "heros_expressions": [(e, (lambda e=e: h.incliner(ori.personnage("heros", None, e),
                                                       yx.PENCHE_HEROS[yx.VARIANTE_HEROS].get(e, 0))))
                          for e in yx.ORDRE_HEROS],
    "peuple": [(n, (lambda n=n: ori.personnage(n))) for n in ori.ORDRE],
    **{f"{n}_orientations": [(f"{a:03d}", (lambda n=n, a=a: ori.personnage(n, a))) for a, _ in ori.ANGLES]
       for n in ori.ORDRE},
}
VITESSES = {"heros_marche": 8, "heros_course": 12}


def exporter_sprites():
    import shutil
    for d in (os.path.join(DOS_SPRITES, "individuels"),):
        shutil.rmtree(d, ignore_errors=True)
    for f in os.listdir(DOS_SPRITES) if os.path.isdir(DOS_SPRITES) else []:
        if f.endswith(".png"):
            os.remove(os.path.join(DOS_SPRITES, f))
    os.makedirs(os.path.join(DOS_SPRITES, "individuels"), exist_ok=True)
    doc = {"cellule": [h.W, h.H], "origine": [h.CX, h.SOL],
           "note": "Origine = point des pieds (x = 48, y = 93) dans chaque cellule de 96 × 96. "
                   "Feuilles en une rangée, de gauche à droite. Transparence = fond. Les images "
                   "« orientations » sont nommées par l'angle en degrés (018 = face tournée de 18°, "
                   "090 = profil vers la droite, 172 = dos) ; pour regarder à gauche, retourner l'image.",
           "feuilles": {}}
    toutes = []
    for nom, cadres in FEUILLES.items():
        feuille = Image.new("RGBA", (h.W * len(cadres), h.H), (0, 0, 0, 0))
        for i, (cn, f) in enumerate(cadres):
            t = f()
            toutes.append(t)
            im = t.image()
            feuille.paste(im, (i * h.W, 0))
            im.save(os.path.join(DOS_SPRITES, "individuels", f"{nom}__{cn}.png"))
        feuille.save(os.path.join(DOS_SPRITES, f"{nom}.png"))
        doc["feuilles"][nom] = {"fichier": f"{nom}.png", "images": [c for c, _ in cadres],
                                "images_par_seconde": VITESSES.get(nom)}
    with open(os.path.join(DOS_SPRITES, "feuilles.json"), "w", encoding="utf-8") as fh:
        json.dump(doc, fh, ensure_ascii=False, indent=2)
    return toutes


def planche_sprites():
    P = Planche(1920, 1660, "F.", "Sprites utilisables", "Cellules de 96 × 96, pieds en (48, 93), fond transparent. "
                "Fichiers dans art/personnages/sprites/ ; description dans feuilles.json.")
    y = 170
    for nom, cadres in FEUILLES.items():
        if nom.endswith("_orientations") and nom != "heros_orientations":
            continue
        feuille = Image.open(os.path.join(DOS_SPRITES, f"{nom}.png"))
        k = 2 if len(cadres) <= 8 else 1
        big = agrandir(feuille, k)
        # damier discret pour montrer la transparence
        dam = Image.new("RGB", big.size, (40, 34, 38))
        dd = ImageDraw.Draw(dam)
        for yy in range(0, big.height, 16):
            for xx in range(0, big.width, 16):
                if (xx // 16 + yy // 16) % 2:
                    dd.rectangle([xx, yy, xx + 15, yy + 15], fill=(48, 42, 46))
        for i in range(1, len(cadres)):
            dd.line([(i * h.W * k, 0), (i * h.W * k, big.height)], fill=(70, 62, 66))
        dam.paste(big, (0, 0), big)
        if y + dam.height > P.h - 40:
            break
        P.d.text((64, y + 8), f"{nom}.png", font=police("texte_m", 16), fill=ENCRE)
        P.d.text((64, y + 30), f"{len(cadres)} images" + (f" · {VITESSES[nom]} im/s" if nom in VITESSES else ""),
                 font=police("texte", 14), fill=DISCRET)
        P.im.paste(dam, (300, y))
        y += dam.height + 14
    P.texte(64, P.h - 60, ["Plus une feuille « <habitant>_orientations.png » par habitant (5 orientations, "
                           "comme heros_orientations) : voir la planche G."], taille=16)
    P.enregistrer("planche-F-sprites.png")


# --- Essai d'échelle : une salle grise en 960 × 540 --------------------------------------
def salle():
    W, H = 960, 540
    im = Image.new("RGB", (W, H), (58, 54, 58))
    d = ImageDraw.Draw(im)
    tuile = 16
    def bloc(tx, ty, tw, th):
        for j in range(th):
            for i in range(tw):
                x, y = (tx + i) * tuile, (ty + j) * tuile
                d.rectangle([x, y, x + 15, y + 15], fill=(92, 88, 90))
                d.line([(x, y), (x + 15, y)], fill=(112, 108, 108))
                d.line([(x, y + 15), (x + 15, y + 15)], fill=(72, 68, 70))
    # sol, murs, plateformes (en tuiles de 16)
    bloc(0, 30, 60, 4)
    bloc(0, 0, 2, 30)
    bloc(58, 0, 2, 30)
    bloc(10, 22, 8, 1)
    bloc(38, 19, 10, 1)
    bloc(26, 26, 5, 4)
    # repère : une tuile, une hauteur de 64 px
    sol = 30 * 16
    persos = [(ori.personnage("heros", 45), 160), (ori.personnage("enfant_pousses"), 250),
              (ori.personnage("ado_frange", 90), 310), (ori.personnage("adulte_flamme"), 600),
              (ori.personnage("ancien_goutte", 135), 690), (ori.personnage("ancienne_tombante"), 780)]
    for t, x in persos:
        s = t.image()
        im.paste(s, (x - h.CX, sol - h.SOL - 1), s)
    # le héros sur une plateforme, sous l'ombrelle
    s = p.pose("ombrelle_ouverte").image()
    im.paste(s, (38 * 16 + 40 - h.CX, 19 * 16 - h.SOL - 1), s)
    s = p.pose("course_1").image()
    im.paste(s, (10 * 16 + 60 - h.CX, 22 * 16 - h.SOL - 1), s)
    return im


def essai_echelle():
    im = salle()
    os.makedirs(DOS_PLANCHES, exist_ok=True)
    im.save(os.path.join(DOS_PLANCHES, "essai-salle-960x540.png"))
    agrandir(im, 2).save(os.path.join(DOS_PLANCHES, "essai-salle-1080p.png"))
    # Steam Deck : 1280 × 800
    P = Planche(2620, 1060, "", "Steam Deck (1280 × 800)", "À gauche : ×1 entier, avec bandes. "
                "À droite : agrandi à ×1,33 au plus proche — les pixels deviennent irréguliers.")
    ecran1 = Image.new("RGB", (1280, 800), (0, 0, 0))
    ecran1.paste(im, ((1280 - 960) // 2, (800 - 540) // 2))
    ecran2 = Image.new("RGB", (1280, 800), (0, 0, 0))
    k = 1280 / 960
    im2 = im.resize((1280, round(540 * k)), Image.NEAREST)
    ecran2.paste(im2, (0, (800 - im2.height) // 2))
    P.im.paste(ecran1, (20, 200))
    P.im.paste(ecran2, (1320, 200))
    P.enregistrer("essai-steam-deck.png")
    # détail ×4 des pixels irréguliers
    zoom = ecran2.crop((180, 520, 380, 660))
    agrandir(zoom, 4).save(os.path.join(DOS_PLANCHES, "essai-steam-deck-detail.png"))


def planche_jambes(styles=None, nom="planche-H-jambes.png", numero="H.", titre="Essais de jambes",
                   sous_titre="Sans pied : un bout arrondi. Un peu plus larges (3 à 4 px) pour sortir du bonhomme "
                              "bâton. Pose de base, ×3 ; gros plan ×8."):
    """Essais de jambes : sans pied, bout arrondi, un peu plus larges."""
    styles = styles or [s for s in ori.STYLES_JAMBES if not s.startswith(("mollet_c", "mollet_d"))]
    P = Planche(1920, 300 + 250 * len(styles), numero, titre, sous_titre)
    noms = ["heros", "enfant_pousses", "ado_eclats"]
    for i, st in enumerate(styles):
        y = 170 + i * 250
        S = ori.STYLES_JAMBES[st]
        P.d.text((64, y + 60), S["titre"], font=police("titre", 26), fill=ENCRE)
        P.d.text((64, y + 100), S["desc"], font=police("texte", 15), fill=GRIS)
        x = 420
        for n in noms:
            t = ori.personnage(n, jambes=st)
            im = agrandir(recadrer(t, 28, 94), 3)
            P.im.paste(im, (x, y + 230 - im.height), im)
            x += im.width + 30
        t = ori.personnage("heros", jambes=st)
        zoom = agrandir(t.image().crop((34, 76, 62, 96)), 8)
        P.d.rectangle([1150, y, 1150 + zoom.width - 1, y + zoom.height - 1], fill=(232, 225, 211))
        P.im.paste(zoom, (1150, y), zoom)
        x = 1150 + zoom.width + 40
        for n in noms:
            t = ori.personnage(n, jambes=st)
            im = recadrer(t, 28, 94)
            P.im.paste(im, (x, y + 230 - im.height), im)
            x += im.width + 14
        if i:
            P.filet(64, y - 10, 1856, y - 10)
    P.enregistrer(nom)


RAMPES_JAMBES = [c for r in ("jambe", "jambe_peuple") for c in RAMPES[r]]


def vrai_demi_pixel(t, lignes, couleurs_jambe):
    """Démonstration HORS GRILLE : image doublée où la cuisse perd une demi-colonne côté extérieur."""
    im = agrandir(t.image(), 2)
    px = im.load()
    cx = t.w / 2
    for y in lignes:
        x = 0
        while x < t.w:
            if t.c[y, x] in couleurs_jambe:
                x2 = x
                while x2 + 1 < t.w and t.c[y, x2 + 1] in couleurs_jambe:
                    x2 += 1
                if x2 - x + 1 == 3:
                    gauche = (x + x2) / 2 < cx
                    # la demi-colonne extérieure devient contour, la demi-colonne de contour au-delà devient vide
                    sx = 2 * x if gauche else 2 * x2 + 1
                    sc = sx - 1 if gauche else sx + 1
                    sv = sx - 2 if gauche else sx + 2
                    for yy in (2 * y, 2 * y + 1):
                        px[sx, yy] = px[sc, yy]
                        px[sv, yy] = (0, 0, 0, 0)
                x = x2 + 1
            else:
                x += 1
    return im


def planche_jambes_cuisse():
    """La C de base, genou et cuisse un demi-pixel plus fins (dans la largeur)."""
    lignes = [("mollet", "C de base", "genou et cuisse à 3 px"),
              ("c_ext", ori.STYLES_JAMBES["c_ext"]["titre"], ori.STYLES_JAMBES["c_ext"]["desc"]),
              ("c_int", ori.STYLES_JAMBES["c_int"]["titre"], ori.STYLES_JAMBES["c_int"]["desc"]),
              ("c_2px", ori.STYLES_JAMBES["c_2px"]["titre"], ori.STYLES_JAMBES["c_2px"]["desc"]),
              ("vrai", "C-4. Vrai demi-pixel (hors grille)", "2,5 px exacts, mais avec des pixels deux fois plus "
               "petits que le reste : impossible à 960 × 540 sans mélanger deux tailles de pixel")]
    P = Planche(1920, 300 + 270 * len(lignes), "H4.", "Variante C : genou et cuisse un demi-pixel plus fins",
                "Un pixel ne se coupe pas sur la grille de jeu : on l'imite en éteignant une colonne d'un ton, "
                "ou on montre le vrai demi-pixel hors grille. ×4 ; gros plan ×8.")
    noms = ["heros", "enfant_pousses", "ado_eclats"]
    couleurs = set(RAMPES_JAMBES)
    for i, (st, titre, desc) in enumerate(lignes):
        y = 170 + i * 270
        P.d.text((64, y + 50), titre, font=police("titre", 24), fill=ENCRE)
        mots, ligne, yy = desc.split(" "), "", y + 90
        for mot in mots:
            if P.d.textlength(ligne + " " + mot, font=police("texte", 15)) > 360:
                P.d.text((64, yy), ligne, font=police("texte", 15), fill=GRIS)
                ligne, yy = mot, yy + 22
            else:
                ligne = (ligne + " " + mot).strip()
        P.d.text((64, yy), ligne, font=police("texte", 15), fill=GRIS)
        x = 470
        for n in noms:
            t = ori.personnage(n, jambes="mollet" if st == "vrai" else st)
            S = ori.heros_tasse(ori.HEROS) if n == "heros" else ori.PEUPLE[n]
            if st == "vrai":
                bas = S.get("bas_vetement", S["epaules"][1] + 2)
                im2 = vrai_demi_pixel(t, range(bas, bas + 3), couleurs)
            else:
                im2 = agrandir(t.image(), 2)
            b = t.boite()
            im = agrandir(im2.crop((2 * b[0] - 4, 2 * 28, 2 * b[2] + 6, 2 * 95)), 2)
            P.im.paste(im, (x, y + 250 - im.height), im)
            x += im.width + 24
            if n == "heros":
                zoom = agrandir(im2.crop((2 * 33, 2 * 78, 2 * 63, 2 * 95)), 4)
        P.d.rectangle([1250, y, 1250 + zoom.width - 1, y + zoom.height - 1], fill=(232, 225, 211))
        P.im.paste(zoom, (1250, y), zoom)
        if i:
            P.filet(64, y - 12, 1856, y - 12)
    P.enregistrer("planche-H4-jambes-cuisse.png")


def comparaison_face():
    """La pose de base comparée au strict face et au trois-quarts."""
    a = ori.ANGLE_FACE
    P = Planche(1920, 760, "", f"La pose « de face » : 0°, {a}° et 45°",
                f"À {a}°, le personnage reste lisible de face mais n'est plus figé : les yeux glissent vers la droite, "
                "l'œil lointain s'affine, l'ouverture du manteau se décale.")
    x = 64
    for n in ("heros", "adulte_flamme"):
        for ang, lab in ((0, "0° — strictement de face"), (a, f"{a}° — la pose de base retenue"),
                         (45, "45° — trois-quarts")):
            t = ori.personnage(n, ang)
            im = agrandir(t.image().crop((20, 14, 76, 96)), 5)
            P.im.paste(im, (x, 190), im)
            lw = P.d.textlength(lab, font=police("texte_m", 16))
            P.d.text((x + (im.width - lw) / 2, 190 + im.height + 12), lab, font=police("texte_m", 16),
                     fill=ENCRE if ang == a else DISCRET)
            x += im.width + 20
        x += 40
    P.enregistrer("comparaison-face.png")


# --- Animations de déplacement du héros (anim_heros.py) ------------------------------------
TITRES_ANIM = {
    "repos": "Repos", "marche": "Marche", "course": "Course", "elan": "Élan", "decollage": "Décollage",
    "montee": "Montée", "sommet": "Sommet", "descente": "Descente", "chute": "Chute",
    "elan_c": "Élan (en courant)", "decollage_c": "Décollage (en mouvement)", "montee_c": "Montée (en mouvement)",
    "sommet_c": "Sommet (en mouvement)", "descente_c": "Descente (en mouvement)", "reception": "Réception",
    "reception_course": "Réception en courant", "arret": "Arrêt après la course", "arret_marche": "Arrêt après la marche", "demi_tour": "Demi-tour",
    "regard": "Regard (après 2,5 s de repos)",
}


def planche_animations():
    import anim_heros as ah
    import mouvement as mv
    k = 3
    groupes = [["repos", "demi_tour", "reception_course"], ["regard"], ["marche"], ["course"],
               ["elan", "decollage", "montee", "sommet", "descente"],
               ["elan_c", "decollage_c", "montee_c", "sommet_c", "descente_c"], ["chute", "reception"], ["arret", "arret_marche"]]
    cad = (6, 20, 90, 96)
    cw, ch = (cad[2] - cad[0]) * k, (cad[3] - cad[1]) * k
    larg = max(64 + sum(len(ah.ANIMATIONS[n]["images"]) * (cw + 4) + 36 for n in g) for g in groupes) + 28
    P = Planche(max(2560, larg), 170 + len(groupes) * (ch + 74) + 30, "I.", "Animations de déplacement du héros",
                "Chaque image est une pose écrite à la main (anim_heros.py), dessinée par le gabarit "
                "(mouvement.py). Tourné vers la droite ; ×3. Marche et course avancent d'après la distance.")
    y = 170
    for g in groupes:
        x = 64
        for nom in g:
            a = ah.ANIMATIONS[nom]
            P.d.text((x, y), TITRES_ANIM[nom], font=police("texte_m", 17), fill=ENCRE)
            info = f"{len(a['images'])} im."
            if a.get("px_par_image"):
                info += f" · {ah.px_par_image(a):g} px par image"
            else:
                info += " · " + "/".join(str(d) for _, d in a["images"]) + " ms"
            P.d.text((x, y + 22), info, font=police("texte", 14), fill=DISCRET)
            for i, (pose, _) in enumerate(a["images"]):
                im = agrandir(mv.dessiner(pose).image().crop(cad), k)
                fond = Image.new("RGB", im.size, (36, 31, 34))
                ImageDraw.Draw(fond).line([(0, (93 - cad[1] + 1) * k), (im.width, (93 - cad[1] + 1) * k)],
                                          fill=(70, 62, 66), width=2)
                fond.paste(im, (0, 0), im)
                P.im.paste(fond, (x + i * (cw + 4), y + 46))
            x += len(a["images"]) * (cw + 4) + 36
        y += ch + 74
    P.enregistrer("planche-I-animations-heros.png")


def exporter_animations():
    import anim_heros as ah
    toiles = ah.exporter(DOS_SPRITES)
    ah.exporter(os.path.join(os.path.dirname(os.path.dirname(RACINE)), "apercu-jeu", "personnage"))
    import anim_sepale as asp
    toiles += asp.exporter(DOS_SPRITES)
    asp.exporter(os.path.join(os.path.dirname(os.path.dirname(RACINE)), "apercu-jeu", "personnage"))
    return toiles


# --- Pétales fondus dans le crâne (planche C4) ----------------------------------------------
STYLES_C4 = [("base", "Avant : crâne lisse et très clair, racine dorée, liseré doré"),
             ("A", "A (3 décembre) : racine couleur de peau, sans liseré ; les pétales ressortent encore"),
             ("1", "1 : passages tramés sur le crâne, fondu de 3 px autour des racines, pétales d'avant"),
             ("2", "2 : comme 1, pétales « doux » (racine dorée, corps fauve, pointe décolorée), 8 taches"),
             ("3", "3 : comme 2, pétales « terre » (fauves, dorés côté ombre, comme la référence)"),
             ("4", "4 : crâne mat (sans crème), fondu, 10 taches dorées"),
             ("5", "5 : comme 4, et les racines débordent d'un pixel sur le crâne"),
             ("6", "6 (retenue) : comme 5, avec un petit reflet pour garder le volume")]


def planche_petales():
    import mouvement as mv
    import anim_heros as ah
    k = 6
    cad = (16, 22, 80, 70)
    cw, ch = (cad[2] - cad[0]) * k, (cad[3] - cad[1]) * k
    ref = os.path.join(RACINE, "reference", "planche-reference.webp")
    r = Image.open(ref).convert("RGB").crop((95, 520, 235, 700)) if os.path.exists(ref) else None
    rw = r.width * 3 if r else 0
    P = Planche(64 * 2 + 3 * (cw + 16) + 2 * 150 + 60 + rw, 170 + len(STYLES_C4) * (ch + 56) + 20, "C4.",
                "Pétales fondus dans le crâne",
                "Pose de base (18°), trois-quarts (45°), course. ×6. À droite : la référence, et la taille réelle ×2. "
                "Réglage : STYLE_TETE (orientation.py).")
    garde = ori.STYLE_TETE
    y = 170
    for v, lab in STYLES_C4:
        ori.STYLE_TETE = v
        P.d.text((64, y), lab, font=police("texte_m", 17), fill=ENCRE if v == garde else GRIS)
        x = 64
        toiles = [ori.personnage("heros", ori.ANGLE_FACE), ori.personnage("heros", 45), mv.dessiner(ah.COURSE[0][0])]
        for t in toiles:
            im = Image.new("RGBA", (96, 96), FOND + (255,))
            im.alpha_composite(t.image())
            P.im.paste(agrandir(im.crop(cad), k), (x, y + 30))
            x += cw + 16
        for t in toiles[:2]:
            im = Image.new("RGBA", (96, 96), FOND + (255,))
            im.alpha_composite(t.image())
            P.im.paste(agrandir(im.crop((16, 20, 80, 96)), 2), (x + 20, y + 30))
            x += 150
        y += ch + 56
    ori.STYLE_TETE = garde
    if r:
        P.im.paste(r.resize((rw, r.height * 3), Image.NEAREST), (P.w - rw - 64, 170))
    P.enregistrer("planche-C4-petales.png")


# --- Planche J : le Sépale mécanique, trois pistes -----------------------------------------
def _sep_toile(w, hh, G, E, v, heros=None, devant=False):
    """Le Sépale seul (ou avec le héros, pour l'échelle) sur une toile w × hh."""
    import sepale as sp
    t = Toile(w, hh)
    if heros is not None and not devant:
        sp.dessiner(t, G, E, v)
    if heros is not None:
        hx, hy = heros
        import mouvement as mv
        import anim_heros as ah
        ht = mv.dessiner(ah.REPOS[0][0])
        zone = t.c[hy:hy + 96, hx:hx + 96]
        m = ht.c != None  # noqa: E711
        zone[m] = ht.c[m]
    if heros is None or devant:
        sp.dessiner(t, G, E, v)
    t.contour()
    return t


def planche_sepale():
    import sepale as sp
    k = 6
    clair = (226, 222, 212)
    ouv = [
        ("déverrouillage", "le fermoir glisse vers la main", dict(ouverture=[0.06, 0.1, 0.04, 0.12, 0.08, 0.1, 0.05, 0.11, 0.07, 0.09, 0.12, 0.06], fermoir=1)),
        ("les nervures pivotent", "chacune à son rythme", dict(ouverture=[0.3, 0.45, 0.25, 0.5, 0.35, 0.4, 0.28, 0.48, 0.33, 0.42, 0.5, 0.3], fermoir=1)),
        ("les membranes se tendent", "", dict(ouverture=[0.75, 0.88, 0.7, 0.92, 0.8, 0.85, 0.72, 0.9, 0.78, 0.86, 0.92, 0.74])),
        ("calé", "le curseur est en haut", dict(ouverture=1, gonfle=0.2)),
    ]
    rangs = list(sp.VARIANTES.items())
    hr = 640
    W = 3300
    P = Planche(W, 220 + len(rangs) * hr + 40, "J.", "Le Sépale mécanique — trois pistes",
                "Une fleur mécanique repliable : hampe de bois sombre, aiguille de métal, moyeu et fermoir de laiton, "
                "nervures articulées. Chaque image est calculée (sepale.py) : les nervures s'ouvrent chacune à son rythme. "
                "Gros plan ×6 sur fond clair ; à droite, avec le héros (64 px), ×3 et taille réelle.")
    y = 200
    for nom, V in rangs:
        P.d.text((64, y), f"{nom}  {V['nom']}", font=police("titre", 34), fill=ENCRE)
        P.d.text((64 + 40 + P.d.textlength(f"{nom}  {V['nom']}", font=police("titre", 34)), y + 12), V["note"],
                 font=police("texte", 17), fill=GRIS)
        yy = y + 60
        items = [(_sep_toile(26, 78, (13, 68), sp.etat(0), nom), "fermé\n47 px de long")]
        items += [(_sep_toile(62, 78, (31, 68), sp.etat(**e), nom), lab + ("\n" + det if det else "")) for lab, det, e in ouv]
        items += [(_sep_toile(66, 78, (8, 40), sp.etat(1, angle=90, dessous=-18, gonfle=0.3), nom),
                   "parade\nde côté, face à l'ennemi"),
                  (_sep_toile(66, 78, (33, 70), sp.etat(1, dessous=30, gonfle=1.0, flexion=-6), nom),
                   "planage\nvu par en dessous")]
        x, _ = P.rang(64, yy, items, k, ecart=26, sol_commun=False, fond=clair, col_min=190)
        ech = [(_sep_toile(110, 136, (78, 118), sp.etat(0, angle=4), nom, heros=(4, 30), devant=True), "fermé, à ses pieds"),
               (_sep_toile(110, 136, (60, 68), sp.etat(1, dessous=26, gonfle=0.8, angle=6), nom, heros=(4, 30)),
                "ouvert au-dessus de lui")]
        x2, _ = P.rang(x + 50, yy, ech, 3, ecart=20, sol_commun=False)
        for i, (t, _) in enumerate(ech):
            im = recadrer(t)
            P.im.paste(im, (x2 + 30 + i * (im.width + 14), yy + 330 - im.height), im)
        y += hr
        P.filet(64, y - 34, W - 64, y - 34)
    P.texte(64, y - 14, ["Piste retenue : A (sepale.VARIANTE). Les bras et les poses tenues sont sur la planche K. "
                         "Couleurs : la palette de 20, sans ajout."])
    P.enregistrer("planche-J-sepale-pistes.png")


TITRES_SEPALE = {
    "deploiement": "Déploiement en vol (prise d'air)", "fermeture_vol": "Fermeture en vol",
    "atterrissage_plane": "Atterrissage en planant", "demi_tour_vol": "Demi-tour en vol",
    "ouverture_parade": "Ouverture de la parade", "garde": "Garde (boucle)", "impact_parade": "Coup paré",
    "parade_parfaite": "Parade parfaite", "fermeture_parade": "Fermeture de la parade", "riposte": "Riposte",
    "estoc_1": "Estoc, 1er coup", "estoc_2": "Estoc, 2e coup", "estoc_air": "Estoc en l'air",
    "estoc_plongeant": "Estoc plongeant (depuis le planage)", "plane_+0_+0": "Planage, droit (boucle de 8 phases)",
    "plane_descente": "Longue descente (on lâche la direction, il se laisse porter)",
}


def planche_animations_sepale():
    import anim_sepale as asp
    import anim_heros as ah
    k = 2
    cad = (16, 0, 156, 124)
    cw, ch = (cad[2] - cad[0]) * k, (cad[3] - cad[1]) * k
    groupes = [["deploiement"], ["plane_+0_+0"], ["plane_descente"], ["fermeture_vol", "atterrissage_plane", "demi_tour_vol"],
               ["ouverture_parade", "garde", "parade_parfaite"], ["impact_parade", "fermeture_parade", "riposte"],
               ["estoc_1", "estoc_2"], ["estoc_air", "estoc_plongeant"]]
    larg = max(64 + sum(len(asp.ANIMATIONS[n]["images"]) * (cw + 4) + 36 for n in g) for g in groupes) + 28
    table = asp.table_planage()
    larg = max(larg, 64 + len(table) * (cw + 4) + 28)
    P = Planche(larg, 170 + (len(groupes) + 2) * (ch + 74) + 60, "K.", "Le Sépale mécanique — animations",
                "Chaque image est une pose (anim_sepale.py) : le héros du gabarit (mouvement.py), le bras qui tient "
                "l'arme, le Sépale calculé (sepale.py). Tourné vers la droite ; ×2. Cases de 160 × 128, pieds en (80, 117).")
    fondc = (36, 31, 34)

    def case(im, x, y, sol):
        im = agrandir(im.crop(cad), k)
        fond = Image.new("RGB", im.size, fondc)
        ImageDraw.Draw(fond).line([(0, (sol - cad[1] + 1) * k), (im.width, (sol - cad[1] + 1) * k)],
                                  fill=(70, 62, 66), width=2)
        fond.paste(im, (0, 0), im)
        P.im.paste(fond, (x, y))

    y = 170
    for g in groupes:
        x = 64
        for nom in g:
            a = asp.ANIMATIONS[nom]
            P.d.text((x, y), TITRES_SEPALE[nom], font=police("texte_m", 17), fill=ENCRE)
            info = f"{len(a['images'])} im. · " + "/".join(str(d) for _, d in a["images"]) + " ms"
            if nom in asp.ACTIF:
                d, n = asp.ACTIF[nom]
                info += f" · touche aux images {d + 1} à {d + n}"
            P.d.text((x, y + 22), info, font=police("texte", 14), fill=DISCRET)
            for i, (pose, _) in enumerate(a["images"]):
                case(asp.dessiner(pose).image(), x + i * (cw + 4), y + 46, 117)
            x += len(a["images"]) * (cw + 4) + 36
        y += ch + 74
    P.d.text((64, y), "Table du planage : inclinaison du corps (b) et du Sépale (c), de -2 à +2, |b - c| ≤ 1 ; "
             "phase 0 de chaque boucle. En jeu, deux ressorts amortis choisissent la case.",
             font=police("texte_m", 17), fill=ENCRE)
    for i, (b, c) in enumerate(table):
        P.d.text((64 + i * (cw + 4), y + 24), f"b {b:+d}  c {c:+d}", font=police("texte", 14), fill=DISCRET)
        case(asp.dessiner(asp.plane(b, c, 0)).image(), 64 + i * (cw + 4), y + 46, 117)
    y += ch + 74
    P.d.text((64, y), "Rangé dans le dos : composé derrière les images de déplacement validées, sans les toucher "
             "(anim_sepale.ARME_PORTEE) ; il suit le buste avec une image de retard.", font=police("texte_m", 17), fill=ENCRE)
    choix = [("repos", 0), ("marche", 0), ("marche", 2), ("course", 1), ("course", 3), ("montee", 0),
             ("descente", 0), ("reception", 0), ("arret", 1)]
    for i, (n, j) in enumerate(choix):
        a = ah.ANIMATIONS[n]
        im = asp.dessiner_porte(a["images"][j][0], ah._retard_dos(a, j)).image()
        grand = Image.new("RGBA", (160, 128), (0, 0, 0, 0))
        grand.paste(im, (32, 24), im)
        P.d.text((64 + i * (cw + 4), y + 24), f"{n} {j + 1}", font=police("texte", 14), fill=DISCRET)
        case(grand, 64 + i * (cw + 4), y + 46, 117)
    P.enregistrer("planche-K-sepale-animations.png")


# --- Planche L : la tête fendue par une pousse (4e concept de la planche de design) --------------------
VARIANTES_L = [("6c", None, "Avant : tête-bulbe à pétales (style 6c)"),
               ("fendue", "avant", "1re proposition : fente en V large, pics penchés vers l'extérieur"),
               ("fendue", "A1", "Après le 1er retour : fente étroite, pics proches penchés vers la fente, 1 px plus hauts"),
               ("fendue", "A", "A — retenue (2e retour, « mix corne et fente ») : crâne rond, petites cornes aux flancs creusés"),
               ("fendue", "A_cone", "A, flancs droits (cône)"),
               ("fendue", "A_corne", "A, cornes plus fines (flancs plus creusés)"),
               ("fendue", "D", "A, fente bouchée (fond sombre)"),
               ("fendue", "E", "A sans triche (fente rigide) : de côté, la fente disparaît, comme sur le concept")]


def planche_tete_fendue():
    import mouvement as mv
    import anim_heros as ah
    import tete_fendue as tf
    k = 6
    cad = (28, 12, 68, 66)
    cw, ch = (cad[2] - cad[0]) * k, (cad[3] - cad[1]) * k
    angles = [ori.ANGLE_FACE, 45, 90, 135, 172]
    ref = os.path.join(RACINE, "reference", "planche-concepts-tetes.webp")
    r = Image.open(ref).convert("RGB") if os.path.exists(ref) else None
    if r:
        r = r.crop((1125, 30, 1345, 820))
        r = r.resize((r.width * (len(VARIANTES_L) * (ch + 56)) // r.height // 2,
                      len(VARIANTES_L) * (ch + 56) // 2), Image.LANCZOS)
    rw = r.width + 40 if r else 0
    P = Planche(64 * 2 + 6 * (cw + 12) + 6 * 52 + rw, 170 + len(VARIANTES_L) * (ch + 56) + 20, "L.",
                "Tête fendue par une pousse",
                "Face 18°, trois-quarts 45° (le jeu), profil 90°, trois-quarts dos 135°, dos 172°, course. ×6, puis "
                "taille réelle. Réglages : STYLE_TETE (orientation.py), VARIANTE (tete_fendue.py).")
    garde_s, garde_v = ori.STYLE_TETE, tf.VARIANTE
    y = 170
    for style, var, lab in VARIANTES_L:
        ori.STYLE_TETE = style
        tf.VARIANTE = var or garde_v
        retenue = style == garde_s and (var or garde_v) == garde_v
        P.d.text((64, y), lab, font=police("texte_m", 17), fill=ENCRE if retenue else GRIS)
        x = 64
        toiles = [ori.personnage("heros", a) for a in angles] + [mv.dessiner(ah.COURSE[0][0])]
        for t in toiles:
            im = Image.new("RGBA", (96, 96), FOND + (255,))
            im.alpha_composite(t.image())
            P.im.paste(agrandir(im.crop(cad), k), (x, y + 30))
            x += cw + 12
        for t in toiles:
            im = Image.new("RGBA", (96, 96), FOND + (255,))
            im.alpha_composite(t.image())
            P.im.paste(im.crop((24, 12, 72, 96)), (x + 4, y + 30 + ch - 84))
            x += 52
        y += ch + 56
    ori.STYLE_TETE, tf.VARIANTE = garde_s, garde_v
    if r:
        P.im.paste(r, (P.w - r.width - 64, 170))
        P.d.text((P.w - r.width - 64, 170 + r.height + 10), "Référence : 4e concept de la planche de design",
                 font=police("texte", 15), fill=DISCRET)
    P.enregistrer("planche-L-tete-fendue.png")


def verifier_palette(toiles):
    utilisees = couleurs_utilisees(toiles)
    hors = utilisees - set(NOMS)
    assert not hors, f"couleurs hors palette : {hors}"
    return utilisees


if __name__ == "__main__":
    toutes = exporter_sprites() + exporter_animations()
    utilisees = verifier_palette(toutes)
    print(f"{len(toutes)} sprites, {len(utilisees)} couleurs utilisées sur {len(NOMS)}")
    planche_bible()
    planche_heros()
    planche_peuple()
    planche_expressions()
    planche_expressions_heros()
    planche_petales()
    planche_tete_fendue()
    planche_variations()
    planche_ombrelle()
    planche_orientations()
    comparaison_face()
    planche_jambes()
    planche_jambes(["mollet", "mollet_c1", "mollet_c2", "mollet_c3"], "planche-H2-jambes-C.png", "H2.",
                   "Variante C affinée", "Cuisse et genou à 3 px, 2 px sous le genou, bout arrondi. "
                   "La C d'origine en tête pour comparer. Pose de base, ×3 ; gros plan ×8.")
    planche_jambes(["mollet", "mollet_d1", "mollet_d2", "mollet_d3"], "planche-H3-jambes-demi-pixel.png", "H3.",
                   "Variante C, un demi-pixel plus fine", "Le demi-pixel n'existe pas : on le simule en alternant "
                   "4 et 3 px, ou en assombrissant le pixel en trop. La C d'origine en tête. ×3 ; gros plan ×8.")
    planche_jambes_cuisse()
    planche_sprites()
    planche_animations()
    planche_sepale()
    planche_animations_sepale()
    essai_echelle()
    print("planches écrites dans", DOS_PLANCHES)
