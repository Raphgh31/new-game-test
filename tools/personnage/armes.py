"""Concepts d'arme du Vagabond : six pistes simples, dessinées à l'échelle du jeu.

Chaque arme a deux poses : portée (au repos) et en train de frapper.
Les pièces sont en coordonnées du personnage (voir vagabond.py).
"""
from __future__ import annotations

import math

import vagabond as V


def ligne(x0, y0, x1, y1, ch, piece=None):
    piece = piece if piece is not None else {}
    n = max(abs(x1 - x0), abs(y1 - y0), 1)
    for i in range(n + 1):
        x = round(x0 + (x1 - x0) * i / n)
        y = round(y0 + (y1 - y0) * i / n)
        piece.setdefault(y, []).append((x, ch))
    return piece


def points(liste, piece=None):
    piece = piece if piece is not None else {}
    for x, y, ch in liste:
        piece.setdefault(y, []).append((x, ch))
    return piece


def arc(cx, cy, r, a0, a1, pas=6):
    """Trace de mouvement : un arc clairsemé qui s'efface vers son début."""
    out = []
    n = int(abs(a1 - a0) / pas)
    vus = set()
    for i in range(n + 1):
        a = math.radians(a0 + (a1 - a0) * i / n)
        x, y = round(cx + r * math.cos(a)), round(cy + r * math.sin(a))
        if (x, y) in vus:
            continue
        vus.add((x, y))
        if i < n * 0.35 and i % 2:
            continue
        out.append((x + V.OX - V.OX, y, "s" if i > n * 0.6 else "S"))
    return out


MAIN = [(0, 0, "m"), (1, 0, "M"), (0, 1, "M"), (1, 1, "m")]


def main_en(x, y):
    return points([(x + dx, y + dy, ch) for dx, dy, ch in MAIN])


def _frappe(objets, traces=(), **k):
    base = dict(tete=(2, 1), corps=(1, 0), main=False, pan="repos_b", balance=-2,
                jambes=((-2, 0), (2, 0)))
    base.update(k)
    return V.Pose(objets=objets, traces=list(traces), **base)


def _repos(objets, traces=(), **k):
    return V.Pose(objets=objets, traces=list(traces), **k)


# ------------------------------------------------------------------ 1. aiguille
def aiguille():
    dos = ligne(3, 22, 15, 41, "N")
    points([(2, 21, "N"), (3, 21, "N"), (2, 22, "N")], dos)
    fil = [(1, 23, "r"), (0, 24, "r"), (0, 25, "r"), (1, 26, "r"), (1, 27, "r")]
    repos = _repos([(dos, 0, 0, False)], fil)

    lame = ligne(23, 37, 40, 37, "N")
    points([(41, 37, "n"), (21, 36, "N"), (22, 36, "N"), (21, 37, "N"), (21, 38, "N"), (22, 38, "N")], lame)
    fil2 = [(20, 39, "r"), (19, 39, "r"), (18, 40, "r"), (17, 40, "r"), (16, 41, "r")]
    vites = [(x, 35, "S") for x in range(30, 39, 2)] + [(x, 39, "S") for x in range(32, 38, 2)]
    frappe = _frappe([(lame, 0, 0, True), (main_en(25, 37), 0, 0, True)], fil2 + vites)
    return repos, frappe


# ------------------------------------------------------------------ 2. bâton à clochette
def cloche(x, y):
    return points([(x, y, "a"), (x - 1, y + 1, "A"), (x, y + 1, "A"), (x + 1, y + 1, "a"),
                   (x - 1, y + 2, "A"), (x, y + 2, "a"), (x + 1, y + 2, "a"), (x, y + 3, "x")])


def baton():
    b = ligne(24, 24, 24, 48, "X")
    points([(25, 23, "X"), (26, 23, "X"), (27, 24, "x")], b)
    repos = _repos([(b, 0, 0, True), (cloche(27, 25), 0, 0, True), (main_en(23, 38), 0, 0, True)],
                   main=False)
    b2 = ligne(20, 41, 35, 30, "X")
    points([(36, 30, "X"), (37, 31, "x")], b2)
    frappe = _frappe([(b2, 0, 0, True), (cloche(37, 32), 0, 0, True), (main_en(24, 37), 0, 0, True)],
                     arc(24, 37, 15, -100, -20))
    return repos, frappe


# ------------------------------------------------------------------ 3. crochet de berger
def crochet():
    b = ligne(24, 22, 24, 48, "X")
    points([(24, 21, "X"), (25, 20, "X"), (26, 20, "X"), (27, 21, "X"), (27, 22, "x"), (26, 23, "x")], b)
    repos = _repos([(b, 0, 0, True), (main_en(23, 38), 0, 0, True)], main=False)
    b2 = ligne(21, 41, 34, 27, "X")
    points([(35, 26, "X"), (36, 26, "X"), (37, 27, "X"), (37, 28, "x"), (36, 29, "x")], b2)
    frappe = _frappe([(b2, 0, 0, True), (main_en(25, 36), 0, 0, True)], arc(25, 36, 14, -80, 0))
    return repos, frappe


# ------------------------------------------------------------------ 4. parapluie troué
def parapluie():
    toile = {
        1: [(13, "uUUu")],
        2: [(8, "uUUUUUUUUUUUu")],
        3: [(5, "uUUUUUUUUUUUUUUUUUu")],
        4: [(3, "uUUUUoUUUUUUUUUUUUUUUu")],
        5: [(3, "uuu uuu uuu uuu uuu uu")],
    }
    points([(14, 0, "n")], toile)
    manche = ligne(15, 6, 23, 37, "n")
    plane = _repos([(toile, 0, 0, False), (manche, 0, 0, False), (main_en(22, 37), 0, 0, True)],
                   main=False, pan="repos_b", balance=1)
    ferme = ligne(22, 37, 41, 37, "n")
    points([(x, 36, "U") for x in range(29, 38)] + [(x, 38, "u") for x in range(29, 37)] +
           [(x, 37, "U") for x in range(28, 39)] +
           [(21, 37, "x"), (20, 38, "x"), (20, 39, "x"), (21, 40, "x")], ferme)
    vites = [(x, 35, "S") for x in range(31, 40, 2)]
    frappe = _frappe([(ferme, 0, 0, True), (main_en(24, 37), 0, 0, True)], vites)
    return plane, frappe


# ------------------------------------------------------------------ 5. bol de mendiant
def bol(x, y):
    return points([(x, y, "X"), (x + 1, y, "k"), (x + 2, y, "k"), (x + 3, y, "k"), (x + 4, y, "X"),
                   (x, y + 1, "x"), (x + 1, y + 1, "X"), (x + 2, y + 1, "X"), (x + 3, y + 1, "X"),
                   (x + 4, y + 1, "x"), (x + 1, y + 2, "x"), (x + 2, y + 2, "x"), (x + 3, y + 2, "x")])


def bol_mendiant():
    repos = _repos([(bol(21, 36), 0, 0, True), (main_en(22, 39), 0, 0, True)], main=False)
    vol = points([(34, 33, "x"), (35, 33, "X"), (36, 33, "X"), (37, 33, "x"),
                  (33, 34, "x"), (34, 34, "X"), (35, 34, "k"), (36, 34, "X"), (37, 34, "X"), (38, 34, "x"),
                  (34, 35, "x"), (35, 35, "x"), (36, 35, "x"), (37, 35, "x")])
    vites = [(29, 33, "S"), (27, 34, "S"), (30, 34, "s"), (28, 35, "S"), (31, 35, "s")]
    frappe = _frappe([(vol, 0, 0, True), (main_en(25, 36), 0, 0, True)], vites)
    return repos, frappe


# ------------------------------------------------------------------ 6. branche vivante
def branche():
    b = ligne(24, 39, 27, 48, "X")
    points([(26, 44, "x"), (27, 43, "g"), (28, 46, "g"), (28, 45, "G")], b)
    repos = _repos([(b, 0, 0, True), (main_en(23, 38), 0, 0, True)], main=False)
    b2 = ligne(24, 38, 37, 30, "X")
    points([(31, 34, "x"), (32, 32, "X"), (33, 31, "g"), (33, 32, "G"), (38, 29, "g"), (38, 30, "G"),
            (36, 29, "g"), (35, 29, "G")], b2)
    frappe = _frappe([(b2, 0, 0, True), (main_en(24, 37), 0, 0, True)], arc(24, 37, 15, -95, -15))
    return repos, frappe


ARMES = [
    ("Aiguille de raccommodage", aiguille,
     "Il recoud sa cape avec. Elle pique vite et loin ; le fil s'accroche aux murs."),
    ("Bâton à clochette", baton,
     "Coups larges. La clochette sonne, étourdit, et révèle les passages cachés."),
    ("Crochet de berger", crochet,
     "Frappe vers l'avant, puis sert à s'accrocher aux rebords et à se hisser."),
    ("Parapluie troué", parapluie,
     "Ses cornes l'ont percé. Fermé il frappe ; ouvert, il plane et pare."),
    ("Bol de mendiant", bol_mendiant,
     "Lancé, il revient comme un boomerang. Au repos, on y laisse une aumône."),
    ("Branche vivante", branche,
     "Sa pousse a grandi. La branche fleurit ou se fane avec sa santé."),
]
