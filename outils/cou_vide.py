"""Vrai vide au cou : dans la largeur du col (cx − 3 à cx + 4), un pixel transparent entre le bas de la capuche et le
corps. Toutes les images de toutes les animations, et les planches d'orientation."""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "art", "personnages", "outils"))
import numpy as np
import mouvement as mv, anim_heros as ah, anim_sepale as asp, orientation as ori
vrai_col = ori.col_fin
def capte(t, S, V):
    capte.cx, capte.y0 = S["cx"], S["epaules"][0]; return vrai_col(t, S, V)
ori.col_fin = capte
vraie_tete = ori.tete
def tete(t, S, V, hx, hy):
    m = vraie_tete(t, S, V, hx, hy); tete.m = m; return m
ori.tete = tete
n = 0; tous = 0
def verifier(t, nom):
    global n, tous
    tous += 1
    occ = t.occ; m = tete.m
    for x in range(int(round(capte.cx)) - 3, int(round(capte.cx)) + 5):
        ys = np.nonzero(m[:, x])[0]
        if not len(ys):
            continue
        for y in range(ys.max() + 1, capte.y0 + 2):
            if not occ[y, x]:
                n += 1; print("VIDE", nom, x, y); return
for M in (ah, asp):
    for nom, an in M.ANIMATIONS.items():
        for i, (P, _) in enumerate(an["images"]):
            verifier(mv.dessiner(P), f"{nom} {i}")
for a, _ in ori.ANGLES:
    verifier(ori.personnage("heros", a), f"angle {a}")
print(f"{n} images avec un vide au cou sur {tous}")
