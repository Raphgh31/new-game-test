"""Animations de l'enfant de la surface (chapeau validé, grand manteau noir).

Utilisation, depuis la racine du dépôt :
    python3 tools/personnage/heros_anim.py

Chaque image est assemblée à partir de pièces, dans l'ordre :
ombrelle dans le dos → jambes → manteau (dont le bas suit le mouvement) →
manches qui flottent → tête et chapeau validés (sans retouche) → ombrelle tenue
→ bout de la manche sur la poignée → traînées, bouffées → contour.

Mêmes noms d'animations, mêmes nombres d'images et mêmes durées que la feuille
de l'ancien personnage : l'aperçu Godot et la version web la lisent sans
changement. Sorties : apercu-jeu/personnage/sprites.png et sprites.json
(images 72×56, axe x = 28, sol y = 52), et un aperçu animé dans
art/personnage/peuple/heros-animations.gif.
"""
from __future__ import annotations

import json
import math
import os
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(__file__))
import combat as CB  # noqa: E402
import habits as Hb  # noqa: E402
import manteau as M  # noqa: E402
import peuple as P  # noqa: E402

RACINE = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
W, H = 66, 60                      # toile de travail, coordonnées du personnage
FW, FH, AXE, SOL = 72, 56, 28, 52  # image de la feuille
DX, DY = AXE - 22, SOL - 1 - 46    # décalage toile → image (axe x 22, pieds en y 46)
OMBRELLE = ("u", "U", "z", "Q", "x", "X", "n")

_g0, _pal0 = P.enfant_surface(tenue=lambda t: {}, ombrelle=False)
TETE = [(x, y, _g0[y, x]) for y in range(29) for x in range(_g0.shape[1]) if _g0[y, x] not in (".", "o")]

PAL = dict(_pal0)
PAL.update(M.CHAPEAU_NOIRS, m0=M.CHAPEAU_NOIRS["m1"], vH="#4a3b2a", vI="#64513a")
PAL.update(b1="#4f4640", b2="#6f645a", b3="#8c8072")      # bandes de lin usé, chaudes
PAL.update(n=CB.COULEURS["n"], tr0="#f2ead6", tr1="#c9c1ae", tr2="#8f887b")

EPAULE = (22, 31)                  # d'où part la manche du bras proche


# ------------------------------------------------------------------ pièces
def _decaler(g, dx, dy, depuis=0, sway=0.0):
    """Décale une grille ; sway : le bas (sous y = 35) part de côté, de plus en plus."""
    out = np.full_like(g, ".")
    for y in range(g.shape[0]):
        s = dx + (round(sway * max(0, y - 35) / 9) if y >= depuis else 0)
        for x in range(g.shape[1]):
            if g[y, x] != ".":
                X, Y = x + s, y + dy
                if 0 <= X < g.shape[1] and 0 <= Y < g.shape[0]:
                    out[Y, X] = g[y, x]
    return out


def _poser(fond, calque, sauf_sur=None):
    m = calque != "."
    if sauf_sur is not None:
        m &= ~((calque == "m0") & sauf_sur)
    fond[m] = calque[m]


def manteau(dx=0, dy=0, sway=0.0, manche="pend", balance=0, loin=True):
    t = P.Toile(W, H)
    if manche == "pend":
        mm = {y: (a + (balance if y >= 37 else 0), b + (balance if y >= 37 else 0))
              for y, (a, b) in M.MANCHE.items()}
    else:
        mm = None
    M.manteau3(t, manche=mm, loin=loin)
    return _decaler(t.g, dx, dy, sway=sway)


def jambes(hanches, pieds, dy=0):
    """Deux jambes : hanches et pieds (x, y), la première est la jambe arrière."""
    t = P.Toile(W, H)
    for k, ((hx, hy), (fx, fy)) in enumerate(zip(hanches, pieds)):
        n = max(1, fy - hy)
        for j in range(n + 1):
            x = round(hx + (fx - hx) * j / n)
            y = hy + j + dy
            cols = ("b1", "b2", "b2") if k == 0 else ("b1", "b2", "b3")
            if j == n:
                cols = ("b1", "b2", "b1")
            for i, ch in enumerate(cols):
                t.put(x + i, y, ch)
    return t.g


def tube(points, epais, couleurs, fin=True):
    t = P.Toile(W, H)
    M._tube(t, points, epais, couleurs, fin)
    return t.g


def ombrelle(main, angle, ouverture=0.0, longueur=19, phase=0.0, etire=0.0):
    t = P.Toile(W, H)
    P.poser(t, CB.parapluie(main, angle, ouverture, longueur, phase, etire))
    return t.g


def tete(dx=0, dy=0):
    t = P.Toile(W, H)
    for x, y, ch in TETE:
        t.put(x + dx, y + dy, ch)
    return t.g


def poignet(x, y):
    """Le bout de la manche, refermé sur la poignée : pas de main visible."""
    t = P.Toile(W, H)
    for (i, j), ch in {(-1, -1): "m3", (0, -1): "m3", (1, -1): "m2", (-1, 0): "m2", (0, 0): "m1",
                       (1, 0): "m1", (-1, 1): "m2", (0, 1): "m2"}.items():
        t.put(x + i, y + j, ch)
    return t.g


def manche_vers(main, depuis=EPAULE):
    """La manche du bras proche, tendue de l'épaule jusqu'à la main."""
    (x0, y0), (x1, y1) = depuis, main
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2 + 1     # elle pend un peu au milieu
    return tube([(x0, y0), (round(mx), round(my)), (x1, y1 - 1)], 3, ("m3", "m2", "m1"), fin=False)


# ------------------------------------------------------------------ une image
def image(corps=(0, 0), tete_d=(0, 0), hanches=((17, 41), (22, 41)), pieds=((17, 46), (22, 46)),
          sway=0.0, manche="pend", balance=0, loin=True, dos=(0, 0, 0), tenue=None, manches_flottent=None,
          traces=(), main_dessus=False):
    """tenue : dict(main, angle, ouverture, longueur, phase, etire) si l'ombrelle est en main ;
    sinon elle est dans le dos (dos = décalage x, y et angle)."""
    g = np.full((H, W), ".", dtype="<U3")
    if tenue is None:
        dx, dy, da = dos
        _poser(g, ombrelle((15 + corps[0] + dx, 28 + corps[1] + dy), 118 + da))
    if manches_flottent:
        _poser(g, tube(manches_flottent[1], 3, ("m2", "m2", "m1")))
    jb = jambes([(x + corps[0], y) for x, y in hanches], pieds, dy=0)
    _poser(g, jb)
    _poser(g, manteau(corps[0], corps[1], sway, manche, balance, loin), sauf_sur=(jb != "."))
    if manches_flottent:
        _poser(g, tube(manches_flottent[0], 4, ("m4", "m3", "m2")))
    if tenue is not None and not main_dessus:
        _poser(g, manche_vers(tenue["main"], (EPAULE[0] + corps[0], EPAULE[1] + corps[1])))
    derriere = tenue is not None and tenue["angle"] < -100 and tenue["main"][0] < 24
    if derriere:                             # tiré par-dessus l'épaule : passe derrière la tête
        o = dict(longueur=19, ouverture=0.0, phase=0.0, etire=0.0)
        o.update(tenue)
        _poser(g, ombrelle(o["main"], o["angle"], o["ouverture"], o["longueur"], o["phase"], o["etire"]))
    _poser(g, tete(*tete_d))
    if tenue is not None and not derriere:
        o = dict(longueur=19, ouverture=0.0, phase=0.0, etire=0.0)
        o.update(tenue)
        _poser(g, ombrelle(o["main"], o["angle"], o["ouverture"], o["longueur"], o["phase"], o["etire"]))
        if main_dessus:
            _poser(g, manche_vers(tenue["main"], (EPAULE[0] + 4 + corps[0], EPAULE[1] + corps[1])))
        _poser(g, poignet(*tenue["main"]))
    for x, y, ch in traces:
        if 0 <= x < W and 0 <= y < H:
            g[y, x] = {"S": "tr1", "s": "tr2", "L": "tr0"}.get(ch, ch)
    t = P.Toile(W, H)
    t.g = g
    t.contour()
    return t.g


def rendu(g):
    im = P.image(g, PAL)
    out = Image.new("RGBA", (FW, FH), (0, 0, 0, 0))
    out.alpha_composite(im, (DX, DY))
    return out


# ------------------------------------------------------------------ animations
def repos():
    corps = [0, 0, 0, 1, 1, 1, 0, 0]
    tetes = [0, 0, 0, 0, 1, 1, 1, 0]      # la tête suit avec un temps de retard
    sway = [0, 0, 0, 0, 0.5, 1, 0.5, 0]   # le manteau, encore après
    return [image(corps=(0, corps[k]), tete_d=(0, tetes[k]), sway=sway[k]) for k in range(8)]


def _pas(k, n, amp, lever):
    a = 2 * math.pi * k / n
    av = round(amp * math.sin(a))
    lev_av = lever if math.cos(a) > 0.3 else 0
    lev_ar = lever if math.cos(a) < -0.3 else 0
    return av, lev_av, lev_ar, a


# ------------------------------------------------------------------ marche
# Un cycle de 10 images à 55 ms (deux pas en 0,55 s ; ses jambes
# sont courtes). Le pied d'appui reste planté au sol : il recule de 10 px par
# pas (12 px en 0,275 s), exactement la vitesse du corps (44 px/s, MARCHE). Le pied
# qui passe décolle, monte en arc (2 px) et se repose en douceur. Le corps est
# au plus bas quand les jambes sont écartées, au plus haut quand elles se
# croisent ; la tête suit avec un temps de retard, le bas du manteau traîne
# derrière et ondule à chaque pas, la manche vide balance à contretemps.
MARCHE_N, MARCHE_MS, PAS = 10, 55, 6          # images, durée, demi-pas (px)
CUISSE, TIBIA = 5, 5
HANCHES = ((18, 37), (22, 37))                # jambe arrière, jambe avant


def jambe_genou(t, hanche, pied, arriere=False, leve=0, fine=False):
    """Une jambe à genou (cuisse + tibia), pied tourné vers l'avant."""
    (hx, hy), (fx, fy) = hanche, pied
    d = math.hypot(fx - hx, fy - hy)
    mx, my = (hx + fx) / 2, (hy + fy) / 2
    h = math.sqrt(max(0.0, CUISSE ** 2 - (d / 2) ** 2))
    # le genou plie toujours vers l'avant (+x)
    nx, ny = (fy - hy) / d, -(fx - hx) / d
    if nx < 0:
        nx, ny = -nx, -ny
    kx, ky = mx + nx * h, my + ny * h
    cols = ("b1", "b2", "b2") if arriere else ("b1", "b2", "b3")
    if fine:
        cols = ("b1", "b2") if arriere else ("b2", "b3")
    for (x0, y0), (x1, y1) in (((hx, hy), (kx, ky)), ((kx, ky), (fx, fy))):
        n = max(1, round(abs(y1 - y0)))
        for j in range(n + 1):
            x = round(x0 + (x1 - x0) * j / n - 1)
            y = round(y0 + (y1 - y0) * j / n)
            for i, ch in enumerate(cols):
                t.put(x + i, y, ch)
    # le pied : une rangée qui dépasse d'un pixel vers l'avant
    x, y = round(fx - 1), round(fy)
    for i, ch in enumerate(("b1", "b2", "b1") if fine else ("b1", "b2", "b2", "b1")):
        t.put(x + i, y, ch)


def _phase_pied(phi):
    """Position du pied par rapport à la hanche (dx, levée) pour une phase 0..1."""
    if phi < 0.5:                               # appui : le pied recule, planté
        s = phi / 0.5
        return PAS - 2 * PAS * s, 0.0
    s = (phi - 0.5) / 0.5                       # passage : arc, départ et arrivée doux
    e = s * s * (3 - 2 * s)
    return -PAS + 2 * PAS * e, 1.6 * math.sin(math.pi * s)


def image_marche(phi):
    pieds, appui = [], []
    for k, (hx, hy) in enumerate(HANCHES):
        p = (phi + (0.5 if k == 0 else 0.0)) % 1.0
        dx, lev = _phase_pied(p)
        pieds.append((hx + dx, 46 - lev))
        if lev < 0.5:
            appui.append(abs(dx))
    # hauteur des hanches imposée par la jambe d'appui la plus écartée
    L = CUISSE + TIBIA - 0.4
    h = min(math.sqrt(max(0.0, L * L - dx * dx)) for dx in appui) if appui else L
    bas_corps = 1 if (L - h) > 1.2 else 0          # un seul pixel de rebond, pas plus
    return pieds, bas_corps


def marche():
    out = []
    bob = []
    poses = []
    for k in range(MARCHE_N):
        pieds, dy = image_marche(k / MARCHE_N)
        poses.append(pieds)
        bob.append(dy)
    for k in range(MARCHE_N):
        phi = k / MARCHE_N
        dy = bob[k]
        dy_tete = bob[(k - 1) % MARCHE_N]       # la tête arrive une image après le corps
        sway = -1.0 - 0.7 * math.sin(4 * math.pi * phi - 1.2)
        balance = round(1.6 * math.sin(2 * math.pi * phi - 0.9)) - 1
        g = np.full((H, W), ".", dtype="<U3")
        _poser(g, ombrelle((15, 28 + dy), 118 + round(2 * math.sin(4 * math.pi * phi - 1.6))))
        jb = P.Toile(W, H)
        for j, ((hx, hy), pied) in enumerate(zip(HANCHES, poses[k])):
            jambe_genou(jb, (hx, hy + dy), pied, arriere=(j == 0), fine=True)
        _poser(g, jb.g)
        _poser(g, manteau(0, dy, sway, "pend", balance), sauf_sur=(jb.g != "."))
        _poser(g, tete(0, dy_tete))
        t = P.Toile(W, H)
        t.g = g
        t.contour()
        out.append(t.g)
    return out


# ------------------------------------------------------------------ course
# 8 images à 55 ms (deux foulées en 0,44 s). Appui court (35 % du cycle), puis
# une phase en l'air : le pied d'appui recule de 14 px pendant l'appui, soit
# la vitesse de course (90 px/s, COURSE dans l'aperçu) ; le genou remonte au
# passage. Le manteau reste sur lui : il traîne à peine, seul l'ourlet bat.
# Ce sont les manches vides qui dessinent la vitesse : deux tubes qui partent
# des épaules et pendent derrière lui en ondulant (l'onde part de l'épaule et
# fouette le bout vide), la manche proche claire, la lointaine plus sombre et
# plus basse.
COURSE_N, COURSE_MS, FOULEE = 8, 55, 7
APPUI = 0.35


def _pied_course(phi):
    if phi < APPUI:
        s = phi / APPUI
        return FOULEE - 2 * FOULEE * s, 0.0
    s = (phi - APPUI) / (1 - APPUI)
    e = s * s * (3 - 2 * s)
    return -FOULEE + 2 * FOULEE * e, 3.5 * math.sin(math.pi * s)


def _manche_au_vent(depart, chemin, phi, decal, amp):
    """Un tube qui part de l'épaule : il reste droit, seul le bout vide bouge
    d'un pixel, à contretemps (pas d'onde, sinon on dirait une écharpe)."""
    pts = [depart] + list(chemin)
    x, y = pts[-1]
    pts[-1] = (x, y + (1 if math.sin(4 * math.pi * phi + decal) > 0.3 else 0))
    if amp > 0.5 and len(pts) > 3:
        x, y = pts[-2]
        pts[-2] = (x, y + (1 if math.sin(4 * math.pi * phi + decal - 1.2) > 0.6 else 0))
    return pts


def course():
    out = []
    corps_dx = 2
    PENTE, PIVOT = 0.4, 42                         # le haut du corps penche vers l'avant

    def pen(y):
        return round((PIVOT - y) * PENTE)

    def pencher(grille):
        out = np.full_like(grille, ".")
        for y in range(grille.shape[0]):
            d = pen(y)
            for x in range(grille.shape[1]):
                if grille[y, x] != "." and 0 <= x + d < grille.shape[1]:
                    out[y, x + d] = grille[y, x]
        return out
    hanches = ((19, 37), (23, 37))
    for k in range(COURSE_N):
        phi = k / COURSE_N
        pieds, au_sol = [], False
        for j, (hx, hy) in enumerate(hanches):
            p = (phi + (0.5 if j == 0 else 0.0)) % 1.0
            dx, lev = _pied_course(p)
            pieds.append((hx + corps_dx + dx, 46 - lev))
            au_sol |= lev < 0.5
        # amorti à l'appui, plus haut pendant la phase en l'air
        dy = 1 if au_sol else -1 if k % 4 == 2 else 0
        dy_tete = dy if k % 4 != 0 else dy - 1
        sway = -1.2 - 0.6 * math.sin(4 * math.pi * phi - 0.8)
        g = np.full((H, W), ".", dtype="<U3")
        _poser(g, ombrelle((16 + corps_dx + pen(27), 27 + dy), 100 + round(3 * math.sin(4 * math.pi * phi))))
        # manche du bras lointain : derrière le corps, plus basse, plus sombre, en retard
        # longueurs mesurées depuis l'épaule (≈ 17 px) : le bras et une bonne main de tissu vide
        # manche du bras lointain : sous la proche (un pixel de vide entre les
        # deux : une ligne de fond passe entre leurs contours), plus courte, plus
        # sombre, avec un bord éclairé pour se lire sur le fond
        ex = 19 + corps_dx + pen(36)
        loin = _manche_au_vent((ex, 36 + dy), [(ex - 4, 36 + dy), (ex - 8, 36 + dy), (ex - 11, 36 + dy)],
                               phi, 2.4, 0.3)
        _poser(g, tube(loin, 3, ("m3", "m2", "m1")))
        jb = P.Toile(W, H)
        for j, ((hx, hy), pied) in enumerate(zip(hanches, pieds)):
            jambe_genou(jb, (hx + corps_dx + pen(hy), hy + dy), pied, arriere=(j == 0))
        _poser(g, jb.g)
        mt = manteau(corps_dx, dy, sway, None, 0, loin=False)
        # le vent plaque le dos du manteau : il ne déborde presque pas derrière lui
        for y in range(33 + dy, H):
            bord = 14 + corps_dx - (1 if y > 41 + dy and k % 2 else 0)
            mt[y, :max(0, bord)] = "."
        _poser(g, pencher(mt), sauf_sur=(jb.g != "."))
        # manche du bras proche : part de l'épaule, pend derrière, le bout fouette
        # la manche part de l'épaule (couture tombée, en haut du dos) : racine
        # épaisse qui se fond dans l'épaule, puis le tube vide, presque horizontal
        ep = 20 + corps_dx + pen(30)
        pres = _manche_au_vent((ep, 30 + dy), [(ep - 5, 30 + dy), (ep - 10, 30 + dy), (ep - 14, 30 + dy),
                                               (ep - 17, 30 + dy)], phi, 0.0, 0.8)
        racine = tube([(ep + 2, 30 + dy), (ep - 4, 30 + dy)], 4, ("m4", "m3", "m2"), fin=False)
        _poser(g, racine)
        _poser(g, tube(pres, 3, ("m4", "m3", "m2")))
        _poser(g, tete(corps_dx + pen(27), dy_tete))
        t = P.Toile(W, H)
        t.g = g
        t.contour()
        out.append(t.g)
    return out


def _en_l_air(pieds=((16, 44), (23, 44)), corps=(0, 0), sway=0.0, tete_d=(0, 0), **kw):
    return image(corps=corps, tete_d=tete_d, pieds=pieds, sway=sway, **kw)


def saut():
    return [
        image(corps=(0, 2), tete_d=(0, 2), hanches=((17, 43), (22, 43)), sway=0.5),       # il se ramasse
        image(corps=(0, -1), tete_d=(0, -1), sway=0, balance=0),                         # poussée
        _en_l_air(sway=1, tete_d=(0, -1)),
        _en_l_air(pieds=((16, 44), (22, 45)), sway=0.5),
        _en_l_air(pieds=((17, 45), (22, 46)), sway=-1, tete_d=(0, 1)),
        _en_l_air(pieds=((17, 46), (22, 46)), sway=-1),
    ]


def montee():
    return [_en_l_air(sway=1, tete_d=(0, -1)), _en_l_air(sway=1.5)]


def chute():
    return [_en_l_air(pieds=((17, 45), (22, 46)), sway=-1, balance=1),
            _en_l_air(pieds=((17, 45), (22, 46)), sway=-1.5, balance=-1)]


PLANE = (32, 23)


def ouverture():
    return [
        _en_l_air(tenue=dict(main=(19, 27), angle=-118)),
        _en_l_air(tenue=dict(main=(27, 24), angle=-102, ouverture=0.25, longueur=25), main_dessus=True),
        _en_l_air(tenue=dict(main=PLANE, angle=-95, ouverture=0.7, longueur=25), main_dessus=True, sway=1),
        _en_l_air(tenue=dict(main=PLANE, angle=-95, ouverture=1.08, longueur=25), main_dessus=True, sway=1.5,
                  traces=CB._bouffee((31, 1), 13, "S")),
    ]


def planer():
    out = []
    for k in range(8):
        a = 2 * math.pi * k / 8
        out.append(_en_l_air(pieds=((17, 45 + (k % 2)), (22, 46 - (k % 2))), sway=1 + math.sin(a),
                             corps=(0, round(0.6 * math.sin(a))), tete_d=(0, round(0.6 * math.sin(a - 0.8))),
                             tenue=dict(main=PLANE, angle=-95 + 3 * math.sin(a), ouverture=1.0, longueur=25,
                                        phase=k * 0.25), main_dessus=True, balance=round(math.sin(a))))
    return out


def fermeture():
    return [
        _en_l_air(tenue=dict(main=PLANE, angle=-95, ouverture=0.55, longueur=25), main_dessus=True),
        _en_l_air(tenue=dict(main=(28, 24), angle=-100, ouverture=0.15, longueur=25), main_dessus=True),
        _en_l_air(tenue=dict(main=(19, 27), angle=-116)),
        _en_l_air(pieds=((17, 45), (22, 46)), dos=(0, 0, -5)),
    ]


def atterrissage():
    return [
        image(corps=(0, 2), tete_d=(0, 2), hanches=((17, 43), (22, 43)), sway=-1),
        image(corps=(0, 2), tete_d=(0, 3), hanches=((17, 43), (22, 43)), sway=0),
        image(corps=(0, 1), tete_d=(0, 2), hanches=((17, 42), (22, 42))),
        image(tete_d=(0, 1)),
    ]


L = 19


def attaque():
    def p(main, angle, ouv=0.0, corps=(0, 0), td=(0, 0), pieds=((17, 46), (22, 46)), sway=0.0, **kw):
        return image(corps=corps, tete_d=td, pieds=pieds, sway=sway,
                     tenue=dict(main=main, angle=angle, ouverture=ouv, **kw.pop("o", {})), **kw)
    fendu = ((14, 46), (25, 46))
    return [
        image(),
        p((19, 27), -118),
        p((22, 30), -58, corps=(-1, 0), td=(-1, 0)),
        p((22, 35), -10, corps=(-1, 1), td=(-1, 1), pieds=((15, 46), (23, 46)), sway=1),
        p((21, 35), -14, corps=(-1, 1), td=(-1, 2), pieds=((15, 46), (23, 46)), sway=1),
        p((27, 35), -5, corps=(1, 1), td=(-1, 2), pieds=fendu, sway=0, o=dict(etire=2.5),
          traces=CB._vitesse((27, 35), -5, L, 4, 4)),
        p((32, 35), 0, corps=(2, 0), td=(1, 1), pieds=fendu, sway=-2, traces=CB._vitesse((32, 35), 0, L, 6, 3)),
        p((32, 35), 0, 0.7, corps=(2, 0), td=(3, 1), pieds=fendu, sway=-2.5,
          traces=CB._bouffee((32 + L - 1, 35), 7)),
        p((32, 35), 1, 1.08, corps=(2, 0), td=(3, 1), pieds=fendu, sway=-2,
          traces=CB._bouffee((32 + L - 1, 35), 10, "S")),
        p((31, 35), 3, 0.62, corps=(2, 0), td=(3, 1), pieds=fendu, sway=-1),
        p((29, 35), 8, 0.2, corps=(1, 0), td=(2, 1), pieds=((15, 46), (24, 46)), sway=0),
        p((26, 32), -40, corps=(1, 0), td=(2, 1), pieds=((16, 46), (23, 46))),
        p((19, 28), -112, td=(1, 1)),
        image(tete_d=(1, 1), dos=(0, 0, -6), sway=0.5),
        image(tete_d=(1, 0), dos=(0, 0, 2), sway=0.5),
        image(),
    ]


def parade():
    garde = dict(corps=(-1, 1), tete_d=(-1, 2), pieds=((15, 46), (24, 46)))

    def p(main, angle, ouv, phase=0.0, traces=(), **kw):
        base = dict(garde)
        base.update(kw)
        return image(tenue=dict(main=main, angle=angle, ouverture=ouv, phase=phase), traces=traces, **base)
    entree = [
        image(),
        image(tenue=dict(main=(19, 27), angle=-118)),
        image(tenue=dict(main=(25, 31), angle=-40, ouverture=0.05), tete_d=(0, 1)),
        p((28, 35), 4, 0.45, sway=1),
        p((28, 35), -2, 1.12, sway=1, traces=CB._bouffee((28 + L - 6, 35), 13, "S")),
        p((28, 35), 0, 0.97),
    ]
    tenue = [p((28, 35), [0, 1, 0, -1][k], 1.0 - 0.03 * (k % 2), phase=k * 0.5, sway=0.5 * (k % 2))
             for k in range(4)]
    choc = [
        p((26, 35), 3, 0.86, phase=0.5, corps=(-2, 1), tete_d=(-2, 2), sway=2,
          traces=CB._choc(26 + L - 3, 32)),
        p((25, 35), 1, 0.92, phase=1.0, corps=(-2, 1), tete_d=(-3, 2), sway=1.5),
        p((27, 35), 0, 0.99, phase=1.5, sway=0.5),
    ]
    sortie = [
        p((28, 35), 16, 0.55, corps=(0, 1), tete_d=(-1, 1)),
        image(tenue=dict(main=(24, 31), angle=-45, ouverture=0.12), tete_d=(0, 1)),
        image(tenue=dict(main=(19, 27), angle=-115), tete_d=(0, 1)),
        image(tete_d=(0, 1), dos=(0, 0, -5)),
        image(),
    ]
    return entree, tenue, choc, sortie


def soupir():
    tetes = [0, 0, 1, 1, 2, 2, 2, 2, 1, 1, 0, 0]
    corps = [0, 0, 0, 1, 1, 1, 1, 1, 1, 0, 0, 0]
    out = []
    for k in range(12):
        souffle = []
        if 5 <= k <= 8:                    # un petit souffle pâle sort sous le bord du chapeau
            r = k - 4
            souffle = [(31 + r, 25 - r // 2, "s"), (32 + r, 24 - r // 2, "s" if r < 3 else "S")]
        out.append(image(corps=(0, corps[k]), tete_d=(0, tetes[k]), sway=0.5 * corps[k], traces=souffle))
    return out


def toutes():
    ent, ten, cho, sor = parade()
    return [
        ("repos", repos(), True), ("marche", marche(), True), ("course", course(), True),
        ("saut", saut(), False), ("montee", montee(), False), ("chute", chute(), True),
        ("ouverture", ouverture(), False), ("planer", planer(), True), ("fermeture", fermeture(), False),
        ("atterrissage", atterrissage(), False), ("attaque", attaque(), False),
        ("parade", ent + ten * 2 + cho + ten + sor, False), ("parade_entree", ent, False),
        ("parade_tenue", ten, True), ("parade_choc", cho, False), ("parade_sortie", sor, False),
        ("soupir", soupir(), False),
    ]


def main():
    dossier = os.path.join(RACINE, "apercu-jeu", "personnage")
    ancien = json.load(open(os.path.join(dossier, "sprites.json"), encoding="utf-8"))
    durees = {a["nom"]: a["durees_ms"] for a in ancien["animations"]}
    anims = toutes()
    cols = max(len(f) for _, f, _ in anims)
    sheet = Image.new("RGBA", (FW * cols, FH * len(anims)), (0, 0, 0, 0))
    meta = {"taille_image": [FW, FH], "axe_x": AXE, "sol_y": SOL, "animations": []}
    for ligne, (nom, frames, boucle) in enumerate(anims):
        d = durees.get(nom)
        if nom == "marche":
            d = [MARCHE_MS] * MARCHE_N
        if nom == "course":
            d = [COURSE_MS] * COURSE_N
        durees[nom] = d
        assert len(d) == len(frames), (nom, len(d), len(frames))
        for k, g in enumerate(frames):
            sheet.alpha_composite(rendu(g), (k * FW, ligne * FH))
        meta["animations"].append({"nom": nom, "ligne": ligne, "images": len(frames), "boucle": boucle,
                                   "durees_ms": d})
    sheet.save(os.path.join(dossier, "sprites.png"))
    with open(os.path.join(dossier, "sprites.json"), "w", encoding="utf-8") as fh:
        json.dump(meta, fh, ensure_ascii=False)
    # aperçu animé (×4) : toutes les animations à la suite, sur fond gris
    images, temps = [], []
    for nom, frames, _ in anims:
        if nom.startswith("parade_"):
            continue
        for k, g in enumerate(frames):
            fond = Image.new("RGBA", (FW, FH), (96, 96, 102, 255))
            fond.alpha_composite(rendu(g))
            images.append(fond.resize((FW * 4, FH * 4), Image.NEAREST).convert("P", palette=Image.ADAPTIVE))
            temps.append(durees[nom][k])
    images[0].save(os.path.join(RACINE, "art", "personnage", "peuple", "heros-animations.gif"),
                   save_all=True, append_images=images[1:], duration=temps, loop=0, disposal=2)
    print("feuille :", len(anims), "animations →", os.path.relpath(dossier, RACINE))


if __name__ == "__main__":
    main()
