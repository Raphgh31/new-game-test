"""Le Hameau des Ronces : disposition des 30 salles et petit langage pour les décrire.

Toutes les salles extérieures sont placées dans un même repère (en tuiles de 16 px, y vers le bas) : deux salles
voisines partagent un bord, et une « jonction » est la portion de ce bord où l'on passe de l'une à l'autre. Le
passage conserve donc exactement la position du héros (repère commun) et sa vitesse. Les intérieurs (04, 08, 12,
14, 18, 21, 28) sont à part : on y entre par une porte (↑).

Dimensions du brief arrondies à la grille de 16 px : 540 → 544 (34 tuiles), 700 → 704 (44), 1400 → 1408 (88).
"""
from dataclasses import dataclass, field

TUILE = 16

# id : (nom, secteur, matériau des tuiles, largeur, hauteur (tuiles), origine (tuiles) ou None pour un intérieur)
SALLES = {
    "01": ("La lisière", "lisiere", "lisiere", 60, 34, (0, 0)),
    "02": ("Le sentier des ronces", "lisiere", "lisiere", 75, 34, (60, 0)),
    "03": ("Le bassin des souffles", "bassin", "bassin", 60, 34, (135, 0)),
    "04": ("La chambre de la source", "bassin", "interieur", 40, 34, None),
    "05": ("La cascade basse", "bassin", "bassin", 75, 44, (165, 34)),
    "06": ("Le mur effondré", "pierres", "pierres", 60, 34, (66, 34)),
    "07": ("La cour des ruines", "pierres", "pierres", 75, 34, (90, 68)),
    "08": ("La chambre sans toit", "pierres", "tour", 50, 34, None),
    "09": ("L'arche aux racines", "pierres", "pierres", 60, 44, (165, 78)),
    "10": ("L'entrée du Nœud", "noeud", "noeud", 60, 34, (225, 88)),
    "11": ("La place organique", "noeud", "noeud", 75, 44, (285, 78)),
    "12": ("La coque suspendue", "noeud", "interieur", 60, 44, None),
    "13": ("Les passerelles vivantes", "noeud", "noeud", 88, 34, (360, 78)),
    "14": ("La chambre des habitants", "noeud", "interieur", 50, 34, None),
    "15": ("Le jardin des racines", "noeud", "noeud", 60, 34, (448, 78)),
    "16": ("Le chemin du grand arbre", "foyer", "foyer", 60, 34, (508, 72)),
    "17": ("La clairière du héros", "foyer", "foyer", 75, 44, (568, 54)),
    "18": ("L'intérieur du foyer", "foyer", "interieur", 50, 34, None),
    "19": ("Le jardin secret", "foyer", "foyer", 60, 34, (643, 64)),
    "20": ("Les rangées suspendues", "verger", "verger", 88, 34, (703, 60)),
    "21": ("La chambre des graines", "verger", "interieur", 40, 34, None),
    "22": ("Le verger haut", "verger", "verger", 60, 44, (791, 34)),
    "23": ("La mare des hauteurs", "hauteurs", "hauteurs", 60, 44, (791, -10)),
    "24": ("Le grand arbre creux", "hauteurs", "interieur", 75, 44, (851, -10)),
    "25": ("Le belvédère", "hauteurs", "hauteurs", 60, 34, (731, 12)),
    "26": ("Le bois profond", "bois", "bois", 88, 44, (926, -36)),
    "27": ("La tour oubliée", "bois", "pierres", 60, 50, (1014, -46)),
    "28": ("L'intérieur de la tour", "bois", "tour", 50, 44, None),
    "29": ("Le refuge des racines", "bois", "bois", 40, 34, (926, 8)),
    "30": ("Le vieux chemin de l'est", "est", "lisiere", 75, 34, (1074, -60)),
}
INTERIEURS = {"04": "03", "08": "07", "12": "11", "14": "13", "18": "17", "21": "20", "28": "27"}

# Jonctions : (salle A, salle B, « h » (bord vertical : A à gauche de B) ou « v » (A au-dessus de B),
#              début et fin (exclue) de la portion de bord, en tuiles du repère commun)
JONCTIONS = [
    ("01", "02", "h", 22, 28),
    ("02", "03", "h", 22, 28),
    ("02", "06", "v", 88, 92),
    ("03", "05", "v", 174, 178),
    ("06", "07", "v", 110, 114),
    ("07", "05", "h", 70, 76),
    ("07", "09", "h", 92, 100),
    ("09", "10", "h", 108, 116),
    ("10", "11", "h", 110, 116),
    ("11", "13", "h", 100, 106),
    ("13", "15", "h", 100, 106),
    ("15", "16", "h", 98, 104),
    ("16", "17", "h", 88, 94),
    ("17", "19", "h", 88, 94),
    ("19", "20", "h", 84, 90),
    ("20", "22", "h", 70, 76),
    ("23", "22", "v", 835, 839),
    ("25", "23", "h", 24, 30),
    ("25", "22", "h", 38, 44),
    ("23", "24", "h", 24, 30),
    ("24", "26", "h", -4, 2),
    ("26", "29", "v", 950, 953),
    ("29", "24", "h", 26, 32),      # bord x = 926 : 24 est à gauche ; voir sens() ci-dessous
    ("26", "27", "h", -4, 2),
]


def taille(sid):
    _, _, _, w, h, _ = SALLES[sid]
    return w, h


def origine(sid):
    return SALLES[sid][5]


def sorties_de(sid):
    """Les jonctions d'une salle, vues de cette salle : (côté, début, fin (en tuiles locales), autre salle)."""
    out = []
    ox, oy = origine(sid) if origine(sid) else (0, 0)
    w, h = taille(sid)
    for (a, b, t, d, f) in JONCTIONS:
        if sid not in (a, b):
            continue
        autre = b if sid == a else a
        if t == "h":
            # le bord commun est x = bord droit de la salle de gauche
            ax, ay = origine(a)
            bx, by = origine(b)
            gauche = a if ax < bx else b
            cote = "droite" if sid == gauche else "gauche"
            out.append((cote, d - oy, f - oy, autre))
        else:
            ay, by = origine(a)[1], origine(b)[1]
            haut = a if ay < by else b
            cote = "bas" if sid == haut else "haut"
            out.append((cote, d - ox, f - ox, autre))
    return out


def verifier_disposition():
    """Aucune salle extérieure ne chevauche une autre ; chaque jonction est bien sur un bord commun."""
    ext = [s for s in SALLES if origine(s)]
    for i, a in enumerate(ext):
        ax, ay = origine(a)
        aw, ah = taille(a)
        for b in ext[i + 1:]:
            bx, by = origine(b)
            bw, bh = taille(b)
            if ax < bx + bw and bx < ax + aw and ay < by + bh and by < ay + ah:
                raise ValueError(f"les salles {a} et {b} se chevauchent")
    for (a, b, t, d, f) in JONCTIONS:
        ax, ay = origine(a)
        aw, ah = taille(a)
        bx, by = origine(b)
        bw, bh = taille(b)
        if t == "h":
            assert ax + aw == bx or bx + bw == ax, (a, b)
            assert max(ay, by) <= d and f <= min(ay + ah, by + bh), (a, b, "hors du bord commun")
        else:
            assert ay + ah == by or by + bh == ay, (a, b)
            assert max(ax, bx) <= d and f <= min(ax + aw, bx + bw), (a, b, "hors du bord commun")


# --- Le langage de description ------------------------------------------------------------------------------
@dataclass
class Salle:
    id: str
    grille: list = field(default_factory=list)
    decors: list = field(default_factory=list)
    plantes: list = field(default_factory=list)
    eaux: list = field(default_factory=list)
    cascades: list = field(default_factory=list)
    lumieres: list = field(default_factory=list)
    observables: list = field(default_factory=list)
    souvenirs: list = field(default_factory=list)
    portes: list = field(default_factory=list)
    arrivees: dict = field(default_factory=dict)
    brumes: list = field(default_factory=list)
    particules: list = field(default_factory=list)
    fond: dict = field(default_factory=dict)
    ambiance: str = ""
    habillage: float = 0.55          # densité de l'herbe posée automatiquement sur les sols
    pendants: float = 0.35           # densité des radicelles sous les plafonds

    def __post_init__(self):
        nom, secteur, mat, w, h, org = SALLES[self.id]
        self.nom, self.secteur, self.materiau, self.w, self.h, self.org = nom, secteur, mat, w, h, org
        self.interieur = org is None
        self.grille = [["." for _ in range(w)] for _ in range(h)]

    # -- terrain (coordonnées en tuiles ; fin exclue) --
    def _set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.grille[y][x] = c

    def bloc(self, x0, y0, x1, y1, c="#"):
        for y in range(max(0, y0), min(self.h, y1)):
            for x in range(max(0, x0), min(self.w, x1)):
                self.grille[y][x] = c

    def vide(self, x0, y0, x1, y1):
        self.bloc(x0, y0, x1, y1, ".")

    def sol(self, x0, x1, y):
        self.bloc(x0, y, x1, self.h)

    def plafond(self, x0, x1, y):
        self.bloc(x0, 0, x1, y)

    def profil(self, points, fin=None):
        """points : [(x, y), …] : de x jusqu'au x suivant, le sol commence à la rangée y."""
        fin = self.w if fin is None else fin
        for i, (x, y) in enumerate(points):
            x1 = points[i + 1][0] if i + 1 < len(points) else fin
            self.sol(x, x1, y)

    def profil_plafond(self, points, fin=None):
        fin = self.w if fin is None else fin
        for i, (x, y) in enumerate(points):
            x1 = points[i + 1][0] if i + 1 < len(points) else fin
            self.plafond(x, x1, y)

    def plateforme(self, x0, x1, y):
        for x in range(x0, x1):
            self._set(x, y, "=")

    def pente(self, x, y, sens, n):
        """n paires de tuiles en pente douce. sens 1 : monte vers la droite ; (x, y) = première tuile (la plus
        basse). Le dessous est rempli."""
        for k in range(n):
            if sens > 0:
                cx, cy = x + 2 * k, y - k
                self._set(cx, cy, "a")
                self._set(cx + 1, cy, "b")
                self.bloc(cx, cy + 1, cx + 2, self.h)
            else:
                cx, cy = x - 2 * k, y - k
                self._set(cx, cy, "d")
                self._set(cx - 1, cy, "c")
                self.bloc(cx - 1, cy + 1, cx + 1, self.h)

    def murs(self, gauche=True, droite=True, haut=False, ep=1):
        if gauche:
            self.bloc(0, 0, ep, self.h)
        if droite:
            self.bloc(self.w - ep, 0, self.w, self.h)
        if haut:
            self.bloc(0, 0, self.w, ep)

    def ouvrir_sorties(self, profondeur=2):
        """Creuse les jonctions (le sol sous une sortie latérale doit déjà exister)."""
        for (cote, d, f, autre) in sorties_de(self.id):
            if cote == "gauche":
                self.vide(0, d, profondeur, f)
            elif cote == "droite":
                self.vide(self.w - profondeur, d, self.w, f)
            elif cote == "haut":
                self.vide(d, 0, f, profondeur)
            else:
                self.vide(d, self.h - profondeur, f, self.h)

    # -- placements (coordonnées en tuiles, fractions permises ; l'ancre du dessin y est posée) --
    def d(self, nom, x, y, plan="fond", miroir=False, **opt):
        self.decors.append(dict(nom=nom, x=x * TUILE, y=y * TUILE, plan=plan, miroir=miroir, **opt))

    def p(self, type_, x, y, **opt):
        self.plantes.append(dict(type=type_, x=x * TUILE, y=y * TUILE, **opt))

    def eau(self, x0, y0, x1, y1, reflet=True):
        self.eaux.append(dict(x=x0 * TUILE, y=y0 * TUILE, l=(x1 - x0) * TUILE, h=(y1 - y0) * TUILE, reflet=reflet))

    def cascade(self, x, y0, y1, largeur=3, devant=True):
        self.cascades.append(dict(x=x * TUILE, y=y0 * TUILE, l=largeur * TUILE, h=(y1 - y0) * TUILE, devant=devant))

    def lumiere(self, x, y, rayon=80, couleur="#ffdca4", energie=0.6):
        self.lumieres.append(dict(x=x * TUILE, y=y * TUILE, rayon=rayon, couleur=couleur, energie=energie))

    def observer(self, x, y, texte):
        self.observables.append(dict(x=x * TUILE, y=y * TUILE, texte=texte))

    def souvenir(self, x, y, nom, texte):
        self.souvenirs.append(dict(x=x * TUILE, y=y * TUILE, nom=nom, texte=texte))

    def porte(self, x, y, vers, nom_arrivee, largeur=2):
        self.portes.append(dict(x=x * TUILE, y=y * TUILE, l=largeur * TUILE, vers=vers, arrivee=nom_arrivee))

    def arrivee(self, nom, x, y):
        self.arrivees[nom] = (x * TUILE, y * TUILE)

    def brume(self, y, x0=0, x1=None, devant=False, alpha=0.22):
        self.brumes.append(dict(y=y * TUILE, x=x0 * TUILE, l=((x1 if x1 is not None else self.w) - x0) * TUILE,
                                devant=devant, alpha=alpha))

    def particules_(self, type_, x0=0, y0=0, x1=None, y1=None, n=None):
        self.particules.append(dict(type=type_, x=x0 * TUILE, y=y0 * TUILE, l=((x1 or self.w) - x0) * TUILE,
                                    h=((y1 or self.h) - y0) * TUILE, n=n))

    def texte_grille(self):
        return ["".join(r) for r in self.grille]

    def verifier_sorties(self):
        """Signale une sortie latérale sans sol dessous ou sans hauteur libre."""
        pb = []
        g = self.grille
        for (cote, d, f, autre) in sorties_de(self.id):
            if cote in ("gauche", "droite"):
                x = 0 if cote == "gauche" else self.w - 1
                libre = all(g[y][x] == "." for y in range(max(0, d), min(self.h, f)))
                sous = f < self.h and g[f][x] in "#=abcd"
                if not libre or (not sous and f < self.h):
                    pb.append(f"{self.id} → {autre} ({cote}) : libre={libre} sol={sous}")
            else:
                y = 0 if cote == "haut" else self.h - 1
                libre = all(g[y][x] == "." for x in range(max(0, d), min(self.w, f)))
                if not libre:
                    pb.append(f"{self.id} → {autre} ({cote}) : trou bouché")
        return pb
