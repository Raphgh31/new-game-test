"""Petit moteur de pixel art : masques sur une grille, palette fermée, aucun lissage.

Chaque sprite est un tableau de noms de couleurs (ou None pour le transparent).
Les formes sont des masques booléens ; l'ombrage est posé par bandes nettes,
le contour extérieur est ajouté à la fin. Rien n'est jamais interpolé.
"""
import numpy as np
from PIL import Image, ImageDraw

# --- Palette unique de la direction artistique (20 couleurs) -----------------
PALETTE = {
    "noir":        "#141016",  # yeux, noir doux
    "contour":     "#262027",  # contour extérieur, ombre la plus profonde
    "anthracite":  "#3b3439",
    "ardoise":     "#524a4d",
    "pierre":      "#6f6c6a",  # gris pierre
    "pierre_cl":   "#8f8c86",  # gris pierre clair / visage dans l'ombre
    "brun_f":      "#4e3d33",  # brun terre foncé
    "brun":        "#6f5442",  # brun terre (cape du héros)
    "brun_cl":     "#8f7058",  # taupe chaud
    "taupe":       "#a38e78",  # beige taupe
    "beige":       "#c2b097",  # beige désaturé
    "ivoire_fr_o": "#b1ada2",  # ivoire froid, ombre
    "ivoire_fr":   "#d6d2c6",  # ivoire froid (peau du peuple)
    "ivoire_ch_o": "#cfb28b",  # ivoire chaud, ombre
    "ivoire_ch":   "#ebd9b6",  # ivoire chaud (peau du héros)
    "creme":       "#f9f1df",  # crème : mèches décolorées, lumières
    "rousseur":    "#d1a473",  # taches de rousseur, volontairement discrètes
    "or":          "#c99a5c",  # or éteint : racines des mèches, fermoir
    "reflet":      "#e3e6e3",  # doublure réfléchissante de l'ombrelle
    "gris_doux":   "#a4a6a3",  # doublure, ombre
}
NOMS = list(PALETTE)


def rgb(nom):
    h = PALETTE[nom]
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


# --- Rampes de matières : (ombre, base, lumière) -------------------------------
RAMPES = {
    "peau_heros": ("ivoire_ch_o", "ivoire_ch", "creme"),
    "meche":      ("ivoire_ch_o", "creme", "creme"),
    "cape_heros": ("brun_f", "brun", "brun_cl"),
    "echarpe":    ("brun_cl", "taupe", "beige"),
    "peau_peuple": ("ivoire_fr_o", "ivoire_fr", "reflet"),
    "visage_ombre": ("ardoise", "pierre_cl", "ivoire_fr_o"),
    "pierre":     ("ardoise", "pierre", "pierre_cl"),
    "anthracite": ("contour", "anthracite", "ardoise"),
    "taupe":      ("brun_f", "brun_cl", "taupe"),
    "beige":      ("taupe", "beige", "ivoire_fr"),
    "toile":      ("beige", "ivoire_ch", "creme"),      # extérieur de l'ombrelle
    "doublure":   ("gris_doux", "reflet", "creme"),      # intérieur réfléchissant
    "bois":       ("brun_f", "brun", "brun_cl"),
    "bandage":    ("ivoire_fr_o", "beige", "ivoire_fr"),
}


# Pour les ombres portées : chaque couleur et sa voisine plus sombre.
ASSOMBRIR = {
    "creme": "ivoire_ch", "ivoire_ch": "ivoire_ch_o", "ivoire_ch_o": "taupe",
    "reflet": "ivoire_fr", "ivoire_fr": "ivoire_fr_o", "ivoire_fr_o": "pierre_cl",
    "beige": "taupe", "taupe": "brun_cl", "brun_cl": "brun", "brun": "brun_f",
    "brun_f": "contour", "pierre_cl": "pierre", "pierre": "ardoise",
    "ardoise": "anthracite", "anthracite": "contour", "or": "brun_cl",
    "gris_doux": "pierre", "rousseur": "brun",
}


# --- Masques ------------------------------------------------------------------
class Toile:
    """Une surface de dessin : couleurs + occupation."""

    def __init__(self, w=64, h=64):
        self.w, self.h = w, h
        self.c = np.full((h, w), None, dtype=object)
        self.sans_contour = np.zeros((h, w), bool)    # traits fins (tige) que le contour n'entoure pas

    @property
    def occ(self):
        return self.c != None  # noqa: E711

    def vide(self):
        return np.zeros((self.h, self.w), bool)

    # formes ------------------------------------------------------------
    def ellipse(self, cx, cy, rx, ry):
        y, x = np.mgrid[0:self.h, 0:self.w]
        return ((x + 0.5 - cx) / rx) ** 2 + ((y + 0.5 - cy) / ry) ** 2 <= 1.0

    def poly(self, pts):
        im = Image.new("L", (self.w, self.h), 0)
        ImageDraw.Draw(im).polygon([tuple(p) for p in pts], fill=1, outline=1)
        return np.array(im, bool)

    def trait(self, pts, ep=1):
        """Ligne brisée sans lissage ; ep = épaisseur (1, 2 ou 3)."""
        im = Image.new("L", (self.w, self.h), 0)
        d = ImageDraw.Draw(im)
        decal = {1: [(0, 0)], 2: [(0, 0), (1, 0)], 3: [(0, 0), (1, 0), (-1, 0)],
                 4: [(0, 0), (1, 0), (-1, 0), (2, 0)]}[ep]
        for dx, dy in decal:
            d.line([(p[0] + dx, p[1] + dy) for p in pts], fill=1, width=1)
        return np.array(im, bool)

    def points(self, pts):
        m = self.vide()
        for x, y in pts:
            if 0 <= x < self.w and 0 <= y < self.h:
                m[y, x] = True
        return m

    def grille(self, lignes, x0, y0, legende):
        """Pose une grille ASCII : chaque caractère renvoie à un nom de couleur."""
        for j, ligne in enumerate(lignes):
            for i, ch in enumerate(ligne):
                if ch in legende and legende[ch]:
                    x, y = x0 + i, y0 + j
                    if 0 <= x < self.w and 0 <= y < self.h:
                        self.c[y, x] = legende[ch]

    # peinture ----------------------------------------------------------
    def remplir(self, masque, couleur):
        self.c[masque] = couleur

    def ombrer(self, masque, rampe, lumiere=(-0.55, -0.85), bas=-0.32, haut=0.62,
               bord=True, centre=None, rayons=None, spherique=False):
        """Ombrage en trois bandes nettes, lumière venant d'en haut à gauche."""
        if not masque.any():
            return
        o, b, l = RAMPES[rampe]
        ys, xs = np.nonzero(masque)
        cx = centre[0] if centre else (xs.min() + xs.max() + 1) / 2
        cy = centre[1] if centre else (ys.min() + ys.max() + 1) / 2
        rx = rayons[0] if rayons else max((xs.max() - xs.min() + 1) / 2, 1)
        ry = rayons[1] if rayons else max((ys.max() - ys.min() + 1) / 2, 1)
        lx, ly = lumiere
        n = (lx * lx + ly * ly) ** 0.5
        for y, x in zip(ys, xs):
            nx, ny = (x + 0.5 - cx) / rx, (y + 0.5 - cy) / ry
            if spherique:
                # normale d'une sphère ; lumière venant d'en haut à gauche et de face
                r2 = min(nx * nx + ny * ny, 1.0)
                nz = (1 - r2) ** 0.5
                L = (lx / n * 0.75, ly / n * 0.75, 0.66)
                v = (nx * L[0] + ny * L[1] + nz * L[2]) * 2 - 1
            else:
                v = (nx * lx + ny * ly) / n
            col = b
            if v < bas:
                col = o
            elif v > haut:
                col = l
            if bord:
                dr = x + 1 >= self.w or not masque[y, x + 1]
                db = y + 1 >= self.h or not masque[y + 1, x]
                if (dr and nx > 0.15) or (db and ny > 0.2):
                    col = o
            self.c[y, x] = col

    def tissu(self, masque, rampe, part_ombre=0.30, lisiere=True, plis=()):
        """Ombrage d'un vêtement : côté droit dans l'ombre, lisière claire à gauche."""
        if not masque.any():
            return
        o, b, l = RAMPES[rampe]
        for y in range(self.h):
            xs = np.nonzero(masque[y])[0]
            if len(xs) == 0:
                continue
            g, d = xs.min(), xs.max()
            larg = d - g + 1
            seuil = d - max(1, round(larg * part_ombre)) + 1
            for x in xs:
                col = b
                if x >= seuil:
                    col = o
                elif lisiere and x == g and larg > 3:
                    col = l
                self.c[y, x] = col
        for pli in plis:
            m = self.trait(pli) & masque
            self.c[m] = o

    def ombre_portee(self, cible, source, dy=2, dx=0, couleur=None, rampe=None):
        """Ombre que `source` projette sur `cible` (juste en dessous)."""
        dec = np.zeros_like(source)
        for k in range(1, dy + 1):
            s = np.roll(source, k, axis=0)
            s[:k] = False
            if dx:
                s = np.roll(s, dx, axis=1)
            dec |= s
        m = dec & cible & ~source
        if rampe:
            couleur = RAMPES[rampe][0]
        self.c[m] = couleur

    def assombrir_sous(self, source, dy=2, dx=0):
        """Ombre portée de `source` sur ce qui est déjà peint juste en dessous."""
        dec = np.zeros_like(source)
        for k in range(1, dy + 1):
            s = np.roll(source, k, axis=0)
            s[:k] = False
            if dx:
                s = np.roll(s, dx, axis=1)
            dec |= s
        for y, x in zip(*np.nonzero(dec & ~source & self.occ)):
            self.c[y, x] = ASSOMBRIR.get(self.c[y, x], self.c[y, x])

    def contour(self, couleur="contour", diag=False):
        vrai = self.occ
        occ = vrai & ~self.sans_contour
        z = np.zeros_like(occ)
        z[1:, :] |= occ[:-1, :]
        z[:-1, :] |= occ[1:, :]
        z[:, 1:] |= occ[:, :-1]
        z[:, :-1] |= occ[:, 1:]
        if diag:
            z[1:, 1:] |= occ[:-1, :-1]
            z[1:, :-1] |= occ[:-1, 1:]
            z[:-1, 1:] |= occ[1:, :-1]
            z[:-1, :-1] |= occ[1:, 1:]
        self.c[z & ~vrai] = couleur

    # utilitaires -------------------------------------------------------
    def silhouette(self, couleur="noir"):
        t = Toile(self.w, self.h)
        t.c[self.occ] = couleur
        return t

    def miroir(self):
        t = Toile(self.w, self.h)
        t.c = self.c[:, ::-1].copy()
        return t

    def boite(self):
        ys, xs = np.nonzero(self.occ)
        return xs.min(), ys.min(), xs.max(), ys.max()

    def image(self):
        im = Image.new("RGBA", (self.w, self.h), (0, 0, 0, 0))
        px = im.load()
        for y in range(self.h):
            for x in range(self.w):
                n = self.c[y, x]
                if n is not None:
                    px[x, y] = rgb(n) + (255,)
        return im


def agrandir(im, k):
    """Agrandissement entier, au plus proche uniquement."""
    return im.resize((im.width * k, im.height * k), Image.NEAREST)


def couleurs_utilisees(toiles):
    s = set()
    for t in toiles:
        s |= {c for c in t.c.ravel() if c is not None}
    return s
