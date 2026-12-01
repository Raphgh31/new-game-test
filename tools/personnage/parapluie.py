"""Le parapluie du Vagabond : son attribut, qu'il ne quitte jamais.

Fermé, il le porte en travers du dos ; ouvert au-dessus de sa tête, ses cornes passent à
travers la toile (deux accrocs), ce qui fait sa silhouette ; il s'en sert aussi
pour planer, frapper et parer. Rien de moderne : baleines apparentes, poignée
en bois courbée, toile rapiécée.

Six prototypes (MODELES) : la forme et les couleurs changent, les poses non.
Les pièces sont en coordonnées du personnage (voir vagabond.py).
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field

import combat as CB
import vagabond as V


@dataclass
class Modele:
    nom: str
    couleurs: dict                 # lettres u U z (toile), q Q (pièce, second tissu), n (baleines)
    demi_largeur: int = 16
    hauteur: int = 6
    baleines: int = 8              # nombre de baleines visibles sur la largeur
    motif: str = "uni"             # uni, rapiece, papier, chiffons, dentelle, nues
    poignee: str = "crosse"        # crosse (bois courbé) ou droite (bambou)
    trous: list = field(default_factory=list)   # accrocs dans la toile (x relatif, rang)
    texte: str = ""


MODELES = {
    "toile_ciree": Modele(
        "Toile cirée", {"u": "#1d1e25", "U": "#30323c", "z": "#474a56", "q": "#594a3b", "Q": "#74614d",
                        "n": "#6f7176"},
        motif="rapiece", trous=[(6, 2)],
        texte="Le parapluie noir des enterrements, trouvé sur une tombe. Une pièce brune, un accroc."),
    "sang_de_boeuf": Modele(
        "Sang-de-bœuf", {"u": "#3b1d20", "U": "#57292b", "z": "#743d3b", "q": "#8a785b", "Q": "#a69477",
                         "n": "#7a6f68"},
        motif="rapiece", trous=[(-7, 3), (4, 1)],
        texte="Rouge passé, rapiécé de toile écrue. La seule couleur franche du personnage."),
    "papier_huile": Modele(
        "Papier huilé", {"u": "#5d4a30", "U": "#7f6743", "z": "#a08660", "q": "#5d4a30", "Q": "#7f6743",
                         "n": "#8a6d48"},
        demi_largeur=17, hauteur=4, baleines=16, motif="papier", poignee="droite",
        texte="Papier tendu sur baleines de bambou, plat et léger. Il plane mieux, se déchire vite."),
    "chiffons": Modele(
        "Chiffons cousus", {"u": "#2c3036", "U": "#4a535d", "z": "#5f6a75", "q": "#6e4436", "Q": "#968c77",
                            "n": "#6f7176"},
        motif="chiffons",
        texte="Chaque pan est un chiffon différent, cousu à l'aiguille. Il le répare à chaque halte."),
    "dentelle": Modele(
        "Ombrelle de dentelle", {"u": "#7d6f68", "U": "#a69789", "z": "#c9bcae", "q": "#5e524d", "Q": "#7d6f68",
                                 "n": "#7a6f68"},
        demi_largeur=13, hauteur=6, baleines=8, motif="dentelle", trous=[(-4, 2), (5, 3)],
        texte="Une ombrelle de dame trouvée dans les ruines, trop petite et pleine de trous."),
    "nues": Modele(
        "Baleines nues", {"u": "#22242b", "U": "#363843", "z": "#4a4d5a", "q": "#22242b", "Q": "#363843",
                          "n": "#7d7f84"},
        motif="nues",
        texte="Presque plus de toile : des lambeaux sur les baleines. Il l'ouvre quand même."),
}
MODELES["enterrement"] = Modele(
    "Enterrement", {k: CB.COULEURS[k] for k in ("u", "U", "z", "Q", "n")} | {"q": CB.COULEURS["Q"]},
    demi_largeur=13, hauteur=6, baleines=8, motif="dentelle",
    texte="Retenu : la toile cirée noire des enterrements, sans accroc, à la forme de l'ombrelle de dentelle.")
MODELE_DEFAUT = "enterrement"
BOIS = {"x": "#4e3a2b", "X": "#76583f"}


def palette(modele):
    pal = dict(BOIS)
    pal.update(MODELES[modele].couleurs)
    if modele == "enterrement":
        pal.update(CB.COULEURS)
    return pal


DOS = (6, 23)           # où la poignée dépasse, derrière l'épaule
ANGLE_DOS = 122         # porté en travers du dos, pointe vers le bas et l'arrière


def dos(dx=0, dy=0, angle=0):
    """Porté dans le dos, en travers, sans attache visible (comme une épée au fourreau)."""
    x, y = DOS
    return [(CB.parapluie((x + dx, y + dy), ANGLE_DOS + angle), 0, 0, False)]


def canne(dx=0, dy=0, incline=0.0):
    """Sa canne, dessinée par le même rendu que l'attaque et la parade."""
    x, y = CB.CANNE
    return [(CB.parapluie((x + dx, y + dy), 88 - incline), 0, 0, True), (_main(x + dx - 1, y + dy - 1), 0, 0, True)]


def _ajoute(piece, x, y, ch):
    piece.setdefault(y, []).append((x, ch))


# ------------------------------------------------------------------ ouvert
def toile_ouverte(m: Modele, cx, haut):
    """Le dôme vu de profil, pointe en haut ; renvoie (pièce, bord du haut par colonne)."""
    w, h = m.demi_largeur, m.hauteur
    piece, bord = {}, {}
    pointes = [round(-w + i * 2 * w / m.baleines) for i in range(m.baleines + 1)]
    for dx in range(-w, w + 1):
        t = abs(dx) / w
        yt = haut + round(h * t ** 1.6)                # dessus du dôme
        yb = haut + h                                  # bord, à hauteur des pointes
        if m.motif != "papier" and dx not in pointes and min(abs(dx - p) for p in pointes) >= 1:
            yb -= 1 if m.motif != "dentelle" else 0    # la toile remonte entre deux baleines
        bord[cx + dx] = yt
        panneau = sum(1 for p in pointes if p <= dx) % 2
        for y in range(yt, yb + 1):
            prof = (y - yt) / max(1, yb - yt)
            if y == yt:
                ch = "z" if dx < w // 3 else "U"
            elif y == yb:
                ch = "u"
            else:
                ch = "U" if prof < 0.7 else "u"
                if dx < -w // 2 and prof < 0.4:
                    ch = "z"
            if m.motif == "chiffons":
                ch = {0: ch, 1: {"z": "Q", "U": "q", "u": "u"}.get(ch, ch)}[panneau]
            if m.motif == "nues" and panneau == 1 and y > yt:
                ch = "."                               # panneau arraché : seule la baleine reste
            if ch != ".":
                _ajoute(piece, cx + dx, y, ch)
        # baleines : lignes plus sombres (papier : fines et nombreuses)
        if dx in pointes and dx not in (-w, w):
            for y in range(yt + 1, yb + 1):
                _ajoute(piece, cx + dx, y, "u" if m.motif != "nues" else "n")
    # pointes des baleines et embout
    for p in pointes:
        _ajoute(piece, cx + p, haut + h + 1, "n" if m.motif != "papier" else "x")
    _ajoute(piece, cx, haut - 1, "n")
    _ajoute(piece, cx, haut - 2, "n")
    if m.motif == "rapiece":
        for y in range(haut + 2, haut + 4):
            for dx in range(2, 5):
                _ajoute(piece, cx + dx, y, "Q" if y == haut + 2 else "q")
    if m.motif == "dentelle":
        for dx in range(-w, w + 1, 2):
            _ajoute(piece, cx + dx, haut + h + 1, "z")
    if m.motif == "nues":
        for dx, ln in ((-9, 3), (-3, 2), (5, 4), (10, 2)):
            for k in range(ln):
                _ajoute(piece, cx + dx, haut + h + 1 + k, "U" if k < ln - 1 else "u")
    for dx, r in m.trous:
        _ajoute(piece, cx + dx, haut + r, "o")
    return piece, bord


def ouvert_dessus(m: Modele, main=(22, 37), haut=6, cx=16, balance=0):
    """Ouvert au-dessus de la tête : le manche descend derrière la capuche jusqu'à la main."""
    toile, bord = toile_ouverte(m, cx + balance, haut)
    manche = {}
    hx, hy = main
    x0, y0 = cx + balance, haut + m.hauteur + 1
    n = max(abs(hx - x0), abs(hy - y0))
    for i in range(n + 1):
        _ajoute(manche, round(x0 + (hx + 1 - x0) * i / n), round(y0 + (hy - y0) * i / n), "x")
    return toile, manche, haut


def ouvert_tenu(m: Modele, main=(26, 36), haut=2):
    """Variante : tenu à bout de bras devant la capuche, manche bien visible."""
    hx, hy = main
    cx = hx + 2
    toile, _ = toile_ouverte(m, cx, haut)
    manche = {}
    for y in range(haut + m.hauteur + 1, hy + 1):
        _ajoute(manche, cx, y, "x")
    return toile, manche


# ------------------------------------------------------------------ fermé
def ferme_canne(m: Modele, x=26, dx_bout=0, poignee_y=34):
    """Fermé, debout : sa canne. La poignée courbée revient vers l'arrière, sous la main."""
    p = {}
    if m.poignee == "crosse":
        for xx, yy, ch in ((x, poignee_y + 1, "X"), (x - 1, poignee_y, "X"), (x - 2, poignee_y, "X"),
                           (x - 3, poignee_y + 1, "X"), (x - 3, poignee_y + 2, "x")):
            _ajoute(p, xx, yy, ch)
    else:
        _ajoute(p, x, poignee_y, "X")
        _ajoute(p, x, poignee_y + 1, "X")
    bas = 48
    for y in range(poignee_y + 2, bas + 1):
        f = (y - poignee_y - 2) / (bas - poignee_y - 2)
        xx = x + round(dx_bout * f)
        if f < 0.12:
            _ajoute(p, xx, y, "x")
        elif f < 0.75:
            larg = 1 if f > 0.62 else 2
            for k in range(larg):
                ch = "z" if k == 0 else "u"
                _ajoute(p, xx + k, y, ch)
            if abs(f - 0.33) < 0.04:
                _ajoute(p, xx, y, "q")                 # le lien qui tient la toile roulée
        else:
            _ajoute(p, xx, y, "n")
    return p


def ferme_horizontal(m: Modele, x_main, y, sens=1, longueur=17):
    """Fermé, tenu à l'horizontale (frappe ou porté sous le bras)."""
    p = {}
    for i in range(longueur):
        xx = x_main + sens * (i + 1)
        f = i / longueur
        if f < 0.15:
            _ajoute(p, xx, y, "x")
        elif f < 0.8:
            larg = 1 if f > 0.65 else 2
            _ajoute(p, xx, y, "U")
            if larg == 2:
                _ajoute(p, xx, y + 1, "u")
            if abs(f - 0.35) < 0.04:
                _ajoute(p, xx, y, "q")
        else:
            _ajoute(p, xx, y, "n")
    if m.poignee == "crosse":
        for dx, dy, ch in ((0, 0, "X"), (-sens, 0, "X"), (-sens * 2, 1, "X"), (-sens * 2, 2, "x"), (-sens, 3, "x")):
            _ajoute(p, x_main + dx, y + dy, ch)
    return p


def parade(m: Modele, main=(25, 37)):
    """Ouvert devant lui comme un bouclier : le dôme est tourné vers l'avant."""
    toile, _ = toile_ouverte(m, 0, 0)
    p = {}
    hx, hy = main
    ox, oy = hx + 9, hy
    for y, segs in toile.items():
        for x, ch in segs:
            # rotation d'un quart de tour : le haut du dôme regarde vers la droite
            _ajoute(p, ox - y + m.hauteur + 2, oy + x, ch)
    for i in range(1, 7):
        _ajoute(p, hx + i, hy, "x")
    return p


# ------------------------------------------------------------------ poses
def _main(x, y):
    return {y: [(x, "m"), (x + 1, "M")], y + 1: [(x, "M"), (x + 1, "m")]}


def poses(modele=MODELE_DEFAUT):
    """Les poses clés du parapluie, pour les planches."""
    m = MODELES[modele]
    toile, manche, haut = ouvert_dessus(m)
    return {
        "dos": V.Pose(yeux="proches", objets=dos()),
        "ouvert": V.Pose(main=False, yeux="proches", pan="repos_b", balance=1,
                         jambes=((-1, 1), (1, 2)), corps=(0, -1), tete=(0, -1),
                         objets=[(manche, 0, 0, False), (toile, 0, 0, True), (_main(22, 36), 0, 0, True)],
                         cornes_dessus=haut + 1),
        "tenu": V.Pose(main=False, yeux="proches", pan="repos_b", balance=1,
                       objets=[(ouvert_tenu(m)[1], 0, 0, True), (ouvert_tenu(m)[0], 0, 0, True),
                               (_main(26, 36), 0, 0, True)]),
        "frappe": V.Pose(main=False, yeux="proches", tete=(2, 1), corps=(1, 0), pan="repos_b", balance=-2,
                         jambes=((-2, 0), (2, 0)),
                         objets=[(ferme_horizontal(m, 25, 37), 0, 0, True), (_main(25, 37), 0, 0, True)],
                         traces=[(x, 35, "S") for x in range(31, 41, 2)] + [(x, 40, "S") for x in range(33, 39, 2)]),
        "parade": V.Pose(main=False, yeux="proches", tete=(1, 1), corps=(0, 1), jambes=((-2, 0), (1, 0)),
                         objets=[(parade(m), 0, 0, True), (_main(24, 37), 0, 0, True)]),
    }


# ------------------------------------------------------------------ animations
def anim_repos(m):
    out = []
    for p in V.repos():
        p.objets = dos(dy=p.corps[1])
        out.append(p)
    return out


def anim_marche(m):
    out = []
    for i, p in enumerate(V.marche()):
        # le parapluie suit le corps, avec un léger balancement
        p.objets = dos(dy=p.corps[1], angle=[0, -2, -3, -2, 0, -2, -3, -2][i])
        out.append(p)
    return out


def anim_course(m):
    out = []
    for i, p in enumerate(V.course()):
        # en course il ballotte davantage et suit la cape
        p.objets = dos(dx=p.corps[0], dy=p.corps[1], angle=[4, 6, 7, 5, 4, 6, 7, 5][i])
        out.append(p)
    return out


def anim_saut(m):
    """Impulsion, montée parapluie fermé tendu vers le haut, puis il l'ouvre."""
    out = []
    base = V.saut()
    for i, p in enumerate(base):
        if i < 2:
            p.objets = dos(dy=p.corps[1])
        elif i == 2:
            # il le tire du dos par-dessus l'épaule
            p.main = False
            p.objets = [(CB.parapluie((15, 30 + p.corps[1]), -115), 0, 0, True), (_main(14, 29 + p.corps[1]), 0, 0, True)]
        else:
            p.main = False
            ouverture = {3: 0.45, 4: 0.8, 5: 1.0}[i]
            mm = Modele(m.nom, m.couleurs, max(4, round(m.demi_largeur * ouverture)),
                        m.hauteur + (2 if ouverture < 0.6 else 0), max(2, round(m.baleines * ouverture)),
                        m.motif, m.poignee, [], m.texte)
            toile, manche, haut = ouvert_dessus(mm)
            p.objets = [(manche, 0, 0, False), (toile, 0, 0, True), (_main(22, 36), 0, 0, True)]
            p.cornes_dessus = haut + 1
        out.append(p)
    return out


def anim_planer(m):
    """Il descend doucement sous le parapluie ; la toile se balance, la cape remonte."""
    out = []
    for i in range(8):
        a = 2 * math.pi * i / 8
        bal = round(math.sin(a))
        toile, manche, haut = ouvert_dessus(m, haut=6 + (1 if i in (2, 3, 4) else 0), balance=bal)
        out.append(V.Pose(main=False, yeux="proches", corps=(0, -1), tete=(0, -1),
                          jambes=((-1 + (i // 4), 1), (1, 2 - (i // 4))),
                          pan="ruban", ruban={"angle": 235 + 8 * math.sin(a), "phase": a, "longueur": 12, "amp": 1.2},
                          objets=[(manche, 0, 0, False), (toile, 0, 0, True), (_main(22, 36), 0, 0, True)],
                          cornes_dessus=haut + 1, feuille=i % 3))
    return out


def anim_attaque(m):
    """Coup d'estoc : il ramène le parapluie, frappe, tient, revient."""
    cles = [(19, (0, 0), (0, 0), []),
            (26, (2, 1), (1, 0), [(x, 35, "S") for x in range(30, 42, 2)] + [(x, 40, "S") for x in range(32, 40, 2)]),
            (27, (2, 1), (1, 0), [(x, 36, "s") for x in range(36, 46, 3)]),
            (23, (1, 1), (0, 0), [])]
    out = []
    for xm, tete, corps, tr in cles:
        out.append(V.Pose(main=False, yeux="proches", tete=tete, corps=corps, pan="repos_b",
                          balance=-2 if xm > 24 else 1, jambes=((-2, 0), (2, 0)),
                          objets=[(ferme_horizontal(m, xm, 37), 0, 0, True), (_main(xm, 37), 0, 0, True)],
                          traces=tr))
    return out


def anim_atterrissage(m):
    out = []
    for i, p in enumerate(V.atterrissage()):
        p.objets = dos(dy=p.corps[1])
        out.append(p)
    return out


def anim_soupir(m):
    out = []
    for p in V.soupir():
        p.objets = dos(dy=p.corps[1])
        out.append(p)
    return out


def _combat(seq):
    """Séquence (pose, durée) → poses et durées par image."""
    return [p for p, _ in seq], [d for _, d in seq]


def _dos_partout(poses):
    for q in poses:
        q.main = True
        q.objets = dos(dx=q.corps[0], dy=q.corps[1])
    return poses


def animations(modele=MODELE_DEFAUT):
    """[(nom, clé, images/s, en boucle, poses, durées en ms ou None)]

    Les morceaux « montee », « chute », « ouverture », « fermeture » et les
    quatre temps de la parade servent au jeu ; « saut » et « parade » complets
    servent aux planches et aux aperçus.
    """
    import copy
    m = MODELES[modele]
    att, d_att = _combat(CB.attaque())
    pa = CB.parade()
    par, d_par = _combat(CB.sequence_parade())
    saut = anim_saut(m)
    chute = _dos_partout(copy.deepcopy(V.saut()[4:6]))
    ouverture = copy.deepcopy(saut[2:])
    fermeture = list(reversed(copy.deepcopy(saut[2:])))
    anims = [
        ("Repos", "repos", 6, True, anim_repos(m), None),
        ("Marche", "marche", 10, True, anim_marche(m), None),
        ("Course", "course", 12, True, anim_course(m), None),
        ("Saut", "saut", 10, False, saut, None),
        ("Montée", "montee", 10, False, copy.deepcopy(saut[:2]), None),
        ("Chute", "chute", 8, True, chute, None),
        ("Ouverture", "ouverture", 14, False, ouverture, None),
        ("Planer", "planer", 8, True, anim_planer(m), None),
        ("Fermeture", "fermeture", 16, False, fermeture, None),
        ("Atterrissage", "atterrissage", 12, False, anim_atterrissage(m), None),
        ("Attaque", "attaque", 0, False, att, d_att),
        ("Parade", "parade", 0, False, par, d_par),
        ("Parade, entrée", "parade_entree", 0, False, *_combat(pa["entree"])),
        ("Parade, tenue", "parade_tenue", 0, True, *_combat(pa["tenue"])),
        ("Parade, choc", "parade_choc", 0, False, *_combat(pa["choc"])),
        ("Parade, sortie", "parade_sortie", 0, False, *_combat(pa["sortie"])),
        ("Soupir", "soupir", 8, False, anim_soupir(m), None),
    ]
    for *_, fr, _d in anims:
        for q in fr:
            q.yeux = q.yeux or "proches"
    return anims
