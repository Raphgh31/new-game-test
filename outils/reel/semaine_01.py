"""Week 1 : plans, textes et sons (voir docs/reseaux-sociaux.md, § 4).

python3 outils/reel/semaine_01.py <enregistrement.mov> <dossier de sortie> [--apercu]
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from montage import Source, rendre_video, poser_texte, IVOIRE, BEIGE  # noqa: E402

SOL_Y = 487  # surface du sol, en pixels du jeu, dans cet enregistrement

PLANS = [
    # 1. Plongeante : elle tombe du haut, impact à 0,50 s (temps de sortie), estoc en se relevant
    dict(de=23.43, a=24.85, zoom=7, suivi=(6, 9), cadre_y=0.62,
         arrets={23.93: 0.083}, chocs={23.93: 26}, appuis={23.93: 0.07}, eclairs=[23.93],
         sons=[(23.43, 'chute'), (23.93, 'impact'), (24.62, 'estoc')]),
    # 2. Estocs : droite, droite, demi-tour, fente (arrêt sur la fente)
    dict(de=19.30, a=20.72, zoom=8, fixe_y=SOL_Y - 28, cadre_y=0.62,
         arrets={20.37: 0.083}, appuis={20.37: 0.05}, chocs={20.37: 8},
         sons=[(19.36, 'estoc'), (19.92, 'estoc'), (20.19, 'estoc_court'), (20.31, 'fente')]),
    # 3. Planage, puis la colonne d'air le soulève (plan plus large)
    dict(de=7.60, a=8.90, zoom=6, suivi=(5, 5), cadre_y=0.56, borne_x=False,
         sons=[(7.60, 'corolle')]),
    dict(de=10.60, a=12.30, zoom=6, suivi=(5, 5), cadre_y=0.56,
         sons=[(10.60, 'vent')]),
    # 4. Parade des deux côtés
    dict(de=28.15, a=28.95, zoom=8, fixe_y=SOL_Y - 28, cadre_y=0.62,
         sons=[(28.22, 'parade')]),
    dict(de=29.10, a=29.55, zoom=8, fixe_y=SOL_Y - 28, cadre_y=0.62,
         sons=[(29.12, 'parade')]),
    # 5. Ruée (silhouettes), puis ruée suivie d'un estoc
    dict(de=18.28, a=18.70, zoom=7, cadre_y=0.60, suivi=(10, 6),
         sons=[(18.33, 'ruee')]),
    dict(de=30.22, a=31.05, zoom=8, fixe_y=SOL_Y - 28, cadre_y=0.62, suivi=(9, 5),
         sons=[(30.28, 'ruee'), (30.58, 'estoc')]),
    # 6. Trois estocs rapides, arrêt sur le dernier
    dict(de=31.08, a=31.80, zoom=8, fixe_y=SOL_Y - 28, cadre_y=0.62,
         arrets={31.73: 0.15}, appuis={31.73: 0.06}, chocs={31.73: 10},
         sons=[(31.15, 'estoc'), (31.38, 'estoc'), (31.68, 'fente')]),
    # 7. Repos (ralenti), puis saut qui sort par le haut : la vidéo reboucle sur la plongeante
    dict(de=0.00, a=1.35, vitesse=0.55, zoom=8, fixe_y=SOL_Y - 28, cadre_y=0.62),
    dict(de=1.36, a=2.20, zoom=8, cadre_y=0.66, suivi=(3, 3.5),
         sons=[(1.42, 'saut')]),
]


def bornes():
    """Temps de sortie du début de chaque plan (même calcul que le montage)."""
    t, res = 0.0, []
    for p in PLANS:
        res.append(round(t, 4))
        n = 0
        tt = p['de']
        while tt <= p['a'] + 1e-6:
            n += 1
            tt += p.get('vitesse', 1.0) / 60
        n += sum(int(round(d * 60)) for d in p.get('arrets', {}).values())
        t += n / 60
    return res, t


DEBUTS, DUREE = bornes()


def tape(t, t0, cps=28):
    return max(0, int((t - t0) * cps))


def textes(t, img):
    d = DEBUTS
    # accroche : présente dès la première image
    if t < 2.45:
        poser_texte(img, 'WEEK 1', 17, 400)
        poser_texte(img, 'OF MAKING MY VIDEO GAME', 7, 575, BEIGE)
    # planage
    if d[2] + 0.12 <= t < d[4]:
        poser_texte(img, 'HIS SWORD', 11, 380, visibles=tape(t, d[2] + 0.12))
        poser_texte(img, 'OPENS LIKE A FLOWER', 8, 495, BEIGE, visibles=tape(t, d[2] + 0.45))
    if d[4] <= t < d[6]:
        poser_texte(img, 'PARRY', 13, 430, visibles=tape(t, d[4] + 0.05, 40))
    if d[6] <= t < d[8]:
        poser_texte(img, 'DASH', 13, 430, visibles=tape(t, d[6] + 0.03, 40))
    if d[8] <= t < d[9]:
        # « POKE » à chaque coup, sur trois lignes qui s'empilent
        coups = [0.10, 0.33, 0.61]
        for n, tc in enumerate(coups):
            if t >= d[8] + tc - 0.03:
                poser_texte(img, 'POKE', 11, 360 + n * 115, IVOIRE if n < 2 else BEIGE,
                            cx=290 + n * 220)
    if t >= d[9] + 0.15:
        poser_texte(img, 'JUST A GREY ROOM', 9, 380, visibles=tape(t, d[9] + 0.15))
        poser_texte(img, 'FOR NOW.', 9, 470, visibles=tape(t, d[9] + 0.75))
        if t >= d[9] + 1.35:
            poser_texte(img, 'FOLLOW FOR WEEK 2', 8, 600, BEIGE, visibles=tape(t, d[9] + 1.35))


if __name__ == '__main__':
    entree, sortie = sys.argv[1], sys.argv[2]
    os.makedirs(sortie, exist_ok=True)
    apercu = None
    if '--apercu' in sys.argv:
        os.makedirs(os.path.join(sortie, 'apercu'), exist_ok=True)
        apercu = (6, os.path.join(sortie, 'apercu'))
    src = Source(entree, 2.133, 1.4, 0.5, 1114, 1134)
    video = None if '--sans-video' in sys.argv else os.path.join(sortie, 'week01_image.mp4')
    ev, duree = rendre_video(src, PLANS, textes, video, SOL_Y, apercu=apercu)
    json.dump({'duree': duree, 'debuts': DEBUTS, 'evenements': ev},
              open(os.path.join(sortie, 'week01_sons.json'), 'w'), indent=1)
    print('durée', round(duree, 3), 'débuts', DEBUTS)
    print(ev)
