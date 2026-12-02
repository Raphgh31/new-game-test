"""Planches de référence (0, A à F), feuilles de sprites et essai d'échelle.

Lancer depuis ce dossier :  python3 planches.py
Tout est régénéré dans art/personnages/planches/ et art/personnages/sprites/.
Les planches sont agrandies en nombre entier (au plus proche) ; les sprites
restent à leur taille réelle.
"""
import json
import os
from PIL import Image, ImageDraw, ImageFont

from moteur import Toile, PALETTE, NOMS, rgb, agrandir, couleurs_utilisees
import heros as h
import poses as p
import peuple as pp
import ombrelle as omb
from yeux import NOMS_FR, ORDRE as EXPR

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
    ligne_y(59, "28 · menton — tête 22 × 22 px, yeux 6 × 9")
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
        "Les yeux : deux ovales noirs, sans pupille, posés bas sur le crâne. L'expression ne passe que par la coupe",
        "  de la paupière, la taille, l'écart et la hauteur des yeux. Jamais de bouche, de nez ni de sourcil.",
        "Le crâne-bulbe est l'identité de l'espèce : la capuche du peuple en épouse toujours la forme.",
        "Le héros ne porte jamais de capuche (elle reste rabattue en col) ; pétales décolorés et rousseurs = la surface.",
        "Le peuple : peau ivoire froid, vêtements plus sombres que la peau, ourlets effilochés, aucun décor.",
        "Tailles : héros 64 px (enfant) ; peuple de 50 px (enfant) à 74 px (adulte). Tuiles de 16 px.",
        "Agrandir uniquement en nombre entier et au plus proche (×2 en 1080p, ×4 en 4K).",
    ]
    P.texte(xs, yr + 48, regles, taille=16, inter=26)
    P.enregistrer("planche-0-bible.png")


# --- Planche A : le héros ---------------------------------------------------------------
def planche_heros():
    P = Planche(1920, 1400, "A.", "Le héros", "Enfant du peuple souterrain, élevé à la surface. 64 px. "
                "Pétales décolorés par le soleil, rousseurs, col qui est la capuche jamais portée.")
    k = 4
    vues = [(h.vue("face"), "face"), (h.vue("tq"), "trois-quarts"), (h.vue("profil"), "profil"),
            (h.vue("dos"), "dos"), (h.vue("tq").silhouette("contour"), "silhouette")]
    P.titre_section(64, 160, "Vues", "×4")
    P.rang(64, 210, vues, k, ecart=48,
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
    tout = [t for t, _ in vues[:4]] + [p.pose(n) for n, _ in att]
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
    P = Planche(1920, 1180, "B.", "Le peuple souterrain", "Même espèce que le héros : tête-bulbe, deux yeux noirs, "
                "corps compact. Trois siècles sous terre : capuches, voiles, gris et terre.")
    k = 4
    items = [(h.vue("tq"), "le héros\n64 px")]
    for n in pp.ORDRE:
        t = pp.individu(n)
        I = pp.INDIVIDUS[n]
        items.append((t, f"{I['titre']}\n{I['sous_titre']} · {hauteur(t)} px"))
    P.rang(64, 190, items, k, ecart=12, col_min=180)
    P.filet(64, 650, 1856, 650)
    P.titre_section(64, 680, "Silhouettes", "chaque âge a sa propre forme, pas une copie agrandie")
    P.rang(64, 730, [(t.silhouette("contour"), None) for t, _ in items], 2, ecart=40, legende=False,
           fond=(232, 225, 211))
    P.titre_section(64, 930, "Taille réelle", "×1")
    x = 64
    for t, _ in items:
        im = recadrer(t, 14, 94)
        P.im.paste(im, (x, 990), im)
        x += im.width + 8
    P.texte(900, 990, ["Enfants : tête énorme, capuche disproportionnée, corps minuscule (50–53 px).",
                       "Adolescents : corps plus long, capuche moins enveloppante (61–64 px).",
                       "Adultes : silhouette verticale, tête plus étroite, capuche structurée (70–73 px).",
                       "Anciens : voûtés, crâne allongé ou de travers, vêtements longs (64–69 px)."], taille=16, inter=26)
    P.enregistrer("planche-B-peuple.png")


# --- Planche C : expressions -------------------------------------------------------------
def tete_heros(expr):
    t = h.vue("face", expr)
    return t.image().crop((24, 26, 72, 66))


def tete_peuple(nom, expr):
    I = pp.INDIVIDUS[nom]
    t = pp.individu(nom, expr=expr)
    hx, hy = round(I["hx"]), round(I["hy"])
    return t.image().crop((hx - 24, hy - 24, hx + 24, hy + 16))


def planche_expressions():
    P = Planche(1920, 1160, "C.", "Expressions", "Sans bouche ni sourcil : la paupière coupe l'œil, "
                "l'œil grandit, rétrécit, s'écarte ou se décale. ×3, puis taille réelle dessous.")
    k = 4
    lignes = [("Le héros", lambda e: tete_heros(e)),
              ("Enfant", lambda e: tete_peuple("enfant_rond", e)),
              ("Adulte", lambda e: tete_peuple("adulte_asym", e)),
              ("Ancienne", lambda e: tete_peuple("vieille_voile", e))]
    x0, y0 = 200, 170
    cw = 152
    for j, e in enumerate(EXPR):
        lab = NOMS_FR[e]
        lw = P.d.textlength(lab, font=police("texte_m", 16))
        P.d.text((x0 + j * cw + (cw - 8 - lw) / 2, y0), lab, font=police("texte_m", 16), fill=ENCRE)
    for i, (nom, f) in enumerate(lignes):
        y = y0 + 40 + i * 225
        P.d.text((64, y + 60), nom, font=police("titre", 24), fill=ENCRE)
        for j, e in enumerate(EXPR):
            im = f(e)
            big = agrandir(im, 3)
            P.im.paste(big, (x0 + j * cw + (cw - 8 - big.width) // 2, y), big)
            P.im.paste(im, (x0 + j * cw + (cw - 8 - im.width) // 2, y + big.height + 8), im)
    P.enregistrer("planche-C-expressions.png")


# --- Planche D : variations anatomiques --------------------------------------------------
BASE = dict(hx=pp.CX, hy=52, rx=10, ry=10, forme="bulbe", coupe="enveloppante", epaisseur=2,
            epaules=(63, 86), larg_epaules=12, larg_bas=20, capuche="capuche_pierre", robe="pierre",
            ouverture=(1, 2, 0.88, 0.84), ombre_rebord=2, yeux=(6, 8), pos_yeux=(1, 0), ecart=3,
            pieds=(-4, 3))


def var(**k):
    P = dict(BASE)
    P.update(k)
    return pp.personne(P)


def planche_variations():
    P = Planche(1920, 1360, "D.", "Grammaire anatomique", "Ce qui reste fixe : le crâne-bulbe, deux yeux noirs bas, "
                "le corps compact. Ce qui varie : forme, proportions, coupe, asymétrie.")
    k = 3
    P.titre_section(64, 160, "Formes de crâne", "tête nue, même corps")
    formes = [("rond", "rond"), ("bulbe", "bulbe (comme le héros)"), ("allonge", "allongé"),
              ("graine", "graine, pointe molle"), ("large", "large"), ("bulbe", "penché")]
    items = []
    for i, (f, lab) in enumerate(formes):
        items.append((var(forme=f, coupe="aucune", penche=2 if lab == "penché" else 0, robe="beige"), lab))
    P.rang(64, 210, items, k, ecart=8, col_min=170)
    P.titre_section(1180, 160, "Yeux", "taille et écart")
    yeux = [((4, 6), 3, "petits"), ((5, 7), 3, "adulte"), ((6, 9), 3, "enfant"), ((6, 9), 6, "écartés")]
    P.rang(1180, 210, [(var(coupe="aucune", forme="rond", yeux=y, ecart=e, robe="beige"), lab)
                       for y, e, lab in yeux], k, ecart=30)
    P.filet(64, 540, 1856, 540)
    P.titre_section(64, 570, "Capuches", "elles épousent le crâne")
    caps = [("enveloppante", "ronde, enveloppante"), ("pointue", "structurée, pointe couchée"),
            ("tombante", "longue, tombante"), ("asymetrique", "asymétrique"), ("voile", "voilée"),
            ("rabattue", "rabattue")]
    P.rang(64, 620, [(var(coupe=c, forme="allonge" if c == "pointue" else "bulbe",
                          capuche="capuche_anthracite" if c in ("pointue", "tombante") else "capuche_pierre"), lab)
                     for c, lab in caps], k, ecart=8, col_min=170)
    P.titre_section(1180, 570, "Rebord et ombre", "plus ou moins de visage")
    P.rang(1180, 620, [(var(ombre_rebord=1), "visage découvert"), (var(ombre_rebord=3), "à demi"),
                       (var(ombre_rebord=4, visage_clair=False, ouverture=(1, 2, 0.8, 0.76)), "dans l'ombre")],
           k, ecart=30)
    P.filet(64, 950, 1856, 950)
    P.titre_section(64, 980, "Proportions", "indépendantes de l'âge")
    props = [
        (var(hy=58, epaules=(69, 88), larg_bas=26, larg_epaules=14), "corps très compact"),
        (var(hy=46, epaules=(57, 78), larg_bas=16), "membres longs"),
        (var(hy=42, rx=8.5, ry=10.5, forme="allonge", epaules=(53, 92), larg_bas=22, robe="anthracite",
             capuche="capuche_anthracite"), "vertical"),
        (var(forme="rond", rx=12, ry=11.5, hy=56, epaules=(68, 86), larg_bas=22, yeux=(6, 9), ecart=4), "tête très ronde"),
    ]
    P.rang(64, 1030, props, k, ecart=8, col_min=170)
    P.titre_section(1000, 980, "Asymétries", "légères, jamais monstrueuses")
    asy = [
        (var(penche=2), "crâne penché"),
        (var(penche=-2, expr="curieux"), "un œil plus haut"),
        (var(coupe="asymetrique", capuche="capuche_taupe"), "capuche de travers"),
        (var(forme="graine", penche=1, capuche="capuche_beige"), "pointe qui retombe"),
    ]
    P.rang(1000, 1030, asy, k, ecart=8, col_min=170)
    P.enregistrer("planche-D-variations.png")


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
    "heros_vues": [("face", lambda: h.vue("face")), ("trois_quarts", lambda: h.vue("tq")),
                   ("profil", lambda: h.vue("profil")), ("dos", lambda: h.vue("dos"))],
    "heros_marche": [(f"marche_{i}", (lambda i=i: p.pose(f"marche_{i}"))) for i in range(1, 5)],
    "heros_course": [(f"course_{i}", (lambda i=i: p.pose(f"course_{i}"))) for i in range(1, 5)],
    "heros_attitudes": [(n, (lambda n=n: p.pose(n))) for n in
                        ["debout", "accroupi", "assis", "regard_haut", "tete_inclinee", "surprise", "triste"]],
    "heros_ombrelle": [(n, (lambda n=n: p.pose(n))) for n in
                       ["ombrelle_fermee", "ombrelle_epaule", "ombrelle_ouverte", "parade", "attaque",
                        "eblouir", "vol_plane"]],
    "heros_expressions": [(e, (lambda e=e: h.vue("face", e))) for e in EXPR],
    "peuple": [(n, (lambda n=n: pp.individu(n))) for n in pp.ORDRE],
}
VITESSES = {"heros_marche": 8, "heros_course": 12}


def exporter_sprites():
    os.makedirs(os.path.join(DOS_SPRITES, "individuels"), exist_ok=True)
    doc = {"cellule": [h.W, h.H], "origine": [h.CX, h.SOL],
           "note": "Origine = point des pieds (x = 48, y = 93) dans chaque cellule de 96 × 96. "
                   "Feuilles en une rangée, de gauche à droite. Transparence = fond.",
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
    persos = [(h.vue("tq"), 160), (pp.individu("enfant_rond"), 260), (pp.individu("ado_tombante"), 320),
              (pp.individu("adulte_pointue"), 610), (pp.individu("vieux_baton"), 690),
              (pp.individu("vieille_voile"), 770)]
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


def verifier_palette(toiles):
    utilisees = couleurs_utilisees(toiles)
    hors = utilisees - set(NOMS)
    assert not hors, f"couleurs hors palette : {hors}"
    return utilisees


if __name__ == "__main__":
    toutes = exporter_sprites()
    utilisees = verifier_palette(toutes)
    print(f"{len(toutes)} sprites, {len(utilisees)} couleurs utilisées sur {len(NOMS)}")
    planche_bible()
    planche_heros()
    planche_peuple()
    planche_expressions()
    planche_variations()
    planche_ombrelle()
    planche_sprites()
    essai_echelle()
    print("planches écrites dans", DOS_PLANCHES)
