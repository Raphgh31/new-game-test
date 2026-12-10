"""Week 2 : nouvelle arme (la lance qui s'ouvre), le rampage, un aperçu du premier monde.
Voir docs/reseaux-sociaux.md, § 7.

python3 outils/reel/semaine_02.py <enregistrement.mov> <dossier de sortie> [--apercu]
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from montage import Source, rendre_video, poser_texte, IVOIRE, BEIGE  # noqa: E402

GRIS = (188, 182, 196)

# Trois vues dans l'enregistrement du 10 décembre (2232 × 1670) :
#   A, 0 – 21,3 s : salle grise large, un pixel du jeu = 3,705 px ; sol à la ligne 405 du jeu
#   B, 21,6 – 48,8 s : salle grise du rampage, 3,474 px ; sol à la ligne 437
#   M, 49 – 65 s : le premier monde (cabane, montagne, cascade), bande utile y = 133 … 1572
ENTREE = sys.argv[1] if len(sys.argv) > 1 else ''
A = Source(ENTREE, 3.705, 1.60, 3.39, 2232, 1670)
B = Source(ENTREE, 3.474, 0.97, 0.81, 2232, 1670)
SOL_A, SOL_B = 405, 437

PLANS = [
    # 1. Plongeante à la lance : impact à 0,50 s (temps de sortie)
    dict(source=A, sol_y=SOL_A, de=9.10, a=10.00, zoom=7, suivi=(6, 9), cadre_y=0.62,
         arrets={9.60: 0.083}, chocs={9.60: 24}, appuis={9.60: 0.07}, eclairs=[9.60],
         sons=[(9.12, 'saut'), (9.30, 'chute'), (9.60, 'impact')]),
    # 1 bis. Ruée (silhouettes) : le titre reste plus longtemps à l'écran
    dict(source=A, sol_y=SOL_A, de=13.72, a=14.17, zoom=8, fixe_y=SOL_A - 28, cadre_y=0.62, suivi=(9, 5),
         sons=[(13.76, 'ruee')]),
    # 2. Nouvelle arme : estoc, parade à gauche, estoc, longue fente, estocs, grand balayage (arrêt)
    dict(source=A, sol_y=SOL_A, de=11.95, a=13.22, zoom=8, fixe_y=SOL_A - 28, cadre_y=0.62,
         arrets={13.00: 0.10}, appuis={13.00: 0.05}, chocs={13.00: 9},
         sons=[(11.98, 'estoc'), (12.08, 'parade'), (12.28, 'estoc'), (12.45, 'fente'),
               (12.78, 'estoc_court'), (12.88, 'estoc_court'), (12.98, 'balayage')]),
    # 3. Parade à droite : la corolle s'ouvre devant lui
    dict(source=A, sol_y=SOL_A, de=11.05, a=11.62, vitesse=0.7, zoom=8, fixe_y=SOL_A - 28, cadre_y=0.62,
         sons=[(11.08, 'estoc'), (11.18, 'parade')]),
    # 4. En l'air, la lance pointe vers le ciel et s'ouvre : il plane
    dict(source=B, sol_y=SOL_B, de=43.18, a=44.40, vitesse=0.75, zoom=7, suivi=(5, 5), cadre_y=0.60,
         sons=[(43.25, 'mecanisme'), (43.48, 'corolle')]),
    # 5. Le rampage sous le rebord (accéléré ×1,5)
    dict(source=B, sol_y=SOL_B, de=38.85, a=41.60, vitesse=1.5, zoom=7, fixe_y=SOL_B - 28, cadre_y=0.62,
         suivi=(6, 5), sons=[(38.90, 'accroupi'), (39.3, 'rampe'), (41.50, 'releve')]),
    # 6. Estoc, estoc, balayage
    dict(source=A, sol_y=SOL_A, de=6.62, a=7.22, zoom=8, fixe_y=SOL_A - 28, cadre_y=0.62,
         arrets={7.05: 0.08}, appuis={7.05: 0.04},
         sons=[(6.66, 'estoc_court'), (6.86, 'estoc_court'), (6.98, 'balayage')]),
    # 7. Il plane et s'éloigne
    dict(source=A, sol_y=SOL_A, de=0.00, a=0.95, zoom=6, suivi=(4, 4), cadre_y=0.55, borne_x=False,
         sons=[(0.0, 'vent_court')]),
    # 8. Le premier monde : lent travelling de la cabane vers la montagne et la cascade
    dict(source=A, de=49.30, a=53.90, fondu_entree=0.45,
         panorama=dict(x0=760, x1=1540, haut=134, bas=1572, zoom=(1.0, 1.0)),
         sons=[(49.30, 'monde')]),
]


def bornes():
    t, res = 0.0, []
    for p in PLANS:
        res.append(round(t, 4))
        n, tt = 0, p['de']
        while tt <= p['a'] + 1e-6:
            n += 1
            tt += p.get('vitesse', 1.0) / 60
        n += sum(int(round(d * 60)) for d in p.get('arrets', {}).values())
        t += n / 60
    return res, t


DEBUTS, DUREE = bornes()


def tape(t, t0, cps=26):
    return max(0, int((t - t0) * cps))


def textes(t, img):
    d = DEBUTS
    if t < d[3] + 0.05:
        poser_texte(img, 'WEEK 2', 17, 400)
        poser_texte(img, 'OF MAKING MY VIDEO GAME', 7, 575, BEIGE)
    if d[3] + 0.10 <= t < d[5]:
        poser_texte(img, 'WEAPON REDESIGN', 10, 390, visibles=tape(t, d[3] + 0.10, 30))
        poser_texte(img, 'SAME SPEAR, NEW LOOK', 8, 500, BEIGE, visibles=tape(t, d[3] + 0.65, 30))
    if d[5] + 0.10 <= t < d[6]:
        poser_texte(img, 'NEW MOVE', 11, 390, visibles=tape(t, d[5] + 0.10))
        poser_texte(img, 'CRAWL', 8, 500, BEIGE, visibles=tape(t, d[5] + 0.45))
    m = d[8]                      # le monde : on le laisse respirer avant le premier mot
    if t >= m + 1.00:
        poser_texte(img, 'AND A FIRST LOOK', 9, 360, visibles=tape(t, m + 1.00))
        poser_texte(img, 'AT HIS WORLD', 9, 450, visibles=tape(t, m + 1.60))
        if t >= m + 2.20:
            poser_texte(img, 'STILL A ROUGH SKETCH', 6, 545, GRIS, visibles=tape(t, m + 2.20))
        if t >= m + 2.90:
            poser_texte(img, 'FOLLOW FOR WEEK 3', 8, 660, BEIGE, visibles=tape(t, m + 2.90))


if __name__ == '__main__':
    sortie = sys.argv[2]
    os.makedirs(sortie, exist_ok=True)
    apercu = None
    if '--apercu' in sys.argv:
        os.makedirs(os.path.join(sortie, 'apercu'), exist_ok=True)
        apercu = (6, os.path.join(sortie, 'apercu'))
    video = os.path.join(sortie, 'week02_image.mp4')
    ev, duree = rendre_video(A, PLANS, textes, video, SOL_A, apercu=apercu)
    d = DEBUTS
    sections = {'rampe': [d[5], d[6]], 'plane': [d[7], d[8]], 'monde': d[8]}
    json.dump({'duree': duree, 'debuts': DEBUTS, 'sections': sections, 'evenements': ev},
              open(os.path.join(sortie, 'week02_sons.json'), 'w'), indent=1)
    print('durée', round(duree, 3), 'débuts', DEBUTS)
    print(ev)
