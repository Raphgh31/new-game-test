import math
import numpy as np
from moteur import Toile
from apercu import apercu

OEIL = [".XX.", "XXXX", "XXXX", "XXXX", "XXXX", ".XX."]


def meche(t, bx, by, ang, L, W, courbe=0.35):
    a = math.radians(ang)
    dx, dy = math.cos(a), math.sin(a)
    px, py = -dy, dx
    tip = (bx + dx * L + px * L * courbe, by + dy * L + py * L * courbe)
    mid = (bx + dx * L * 0.5 + px * L * courbe * 0.5, by + dy * L * 0.5 + py * L * courbe * 0.5)
    pts = [(bx + px * W / 2, by + py * W / 2),
           (mid[0] + px * W * 0.3, mid[1] + py * W * 0.3), tip,
           (mid[0] - px * W * 0.25, mid[1] - py * W * 0.25),
           (bx - px * W / 2, by - py * W / 2)]
    return t.poly(pts)


def heros_face():
    t = Toile()
    tete = t.ellipse(31.5, 31.5, 11, 9.5) | t.ellipse(29.5, 27.5, 8.5, 6.5)
    meches = t.vide()
    for bx, by, ang, L in [(25, 24, 215, 6), (29, 22, 245, 6), (33, 22, 275, 5),
                           (37, 23, 300, 5), (22, 27, 195, 5)]:
        meches |= meche(t, bx, by, ang, L, 4)
    cape = t.poly([(24, 40), (39, 40), (42, 53), (38, 54), (35, 53), (31, 54), (26, 53), (21, 53)])
    jambes = t.trait([(28, 54), (28, 61)], 2) | t.trait([(34, 54), (34, 61)], 2)
    t.ombrer(jambes, "peau_heros")
    t.tissu(cape, "cape_heros")
    t.ombre_portee(cape, tete, dy=2, rampe="cape_heros")
    t.ombrer(tete, "peau_heros")
    t.ombrer(meches & ~tete, "meche")
    t.remplir(meches & tete, "ivoire_ch_o")
    t.grille(OEIL, 25, 32, {"X": "noir"})
    t.grille(OEIL, 34, 32, {"X": "noir"})
    for x, y in [(23, 34), (24, 36), (22, 37), (39, 35), (40, 33), (38, 37), (30, 29), (33, 28)]:
        t.c[y, x] = "rousseur"
    t.contour()
    return t


if __name__ == "__main__":
    h = heros_face()
    print(h.boite())
    apercu([h], "/tmp/claude-0/-home-user-new-game-test/7d0aedb3-2c08-52ba-a328-29828914b9f8/scratchpad/a1.png", k=8)
