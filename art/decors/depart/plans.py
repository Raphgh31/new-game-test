"""Les plans de parallaxe du lieu de départ, tirés de conversion.png et de la carte profondeurs.png.

Chaque plan garde ses pixels ; ce que cachent les plans plus proches est comblé avec sa propre matière (recopiée
d'un peu plus loin sur la même ligne), pour que rien ne se troue quand les plans glissent. La salle fait 1200 px :
au-delà de 960, chaque plan est prolongé en miroir (le grand arbre de droite cache la jonction dans le plan du
héros).

    uv run --with pillow --with numpy python art/decors/depart/plans.py

Sorties : apercu-jeu/decors/depart/<plan>.png et plans.json ; art/decors/depart/apercu-<caméra>.png.
"""
import json
import math
import os

import numpy as np
from PIL import Image

ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.dirname(os.path.dirname(os.path.dirname(ICI)))
SORTIE = os.path.join(RACINE, "apercu-jeu", "decors", "depart")
W, H = 960, 540
MONDE = 1200
CAM_MAX = MONDE - W

# nom, profondeur (carte), facteur de défilement, devant le héros
PLANS = [("ciel", 0, 0.05, False), ("chateau", 1, 0.12, False), ("vallee", 2, 0.3, False),
         ("foret", 3, 0.55, False), ("jeu", 4, 1.0, False), ("avant", 5, 1.0, True)]


def largeur(f):
    return W + int(math.ceil(CAM_MAX * f))


def remplir(rgb, connu, a_remplir, decalages):
    """Comble a_remplir en recopiant des pixels connus décalés (dx, dy), en boucle tant que ça avance."""
    rgb, connu = rgb.copy(), connu.copy()
    h, w = connu.shape
    for _ in range(40):
        reste = a_remplir & ~connu
        if not reste.any():
            break
        avance = False
        for (dx, dy) in decalages:
            reste = a_remplir & ~connu
            if not reste.any():
                break
            ys, xs = np.nonzero(reste)
            sy, sx = ys + dy, xs + dx
            ok = (sy >= 0) & (sy < h) & (sx >= 0) & (sx < w)
            ys, xs, sy, sx = ys[ok], xs[ok], sy[ok], sx[ok]
            bon = connu[sy, sx]
            if bon.any():
                rgb[ys[bon], xs[bon]] = rgb[sy[bon], sx[bon]]
                connu[ys[bon], xs[bon]] = True
                avance = True
        if not avance:
            break
    return rgb, connu


def diffuser(rgb, connu, a_remplir, palette, iterations=600):
    """Comble par diffusion (moyenne des voisins, répétée) puis ramène à la palette : des dégradés doux, sans
    rayures, pour le ciel et le lointain. Plus grossier d'abord (image réduite), puis affiné."""
    f = rgb.astype(float)
    k = connu.copy()
    out = f.copy()
    out[~k] = f[k].mean(0)
    for _ in range(iterations):
        p = np.pad(out, ((1, 1), (1, 1), (0, 0)), mode="edge")
        moy = (p[:-2, 1:-1] + p[2:, 1:-1] + p[1:-1, :-2] + p[1:-1, 2:]) / 4
        out = np.where(k[..., None], f, moy)
    res = rgb.copy()
    m = a_remplir & ~connu
    pal = np.array(palette).astype(int)
    px = out[m].astype(int)
    d = ((px[:, None, :] - pal[None]) ** 2).sum(-1)
    res[m] = pal[d.argmin(-1)]
    return res, connu | a_remplir


def prolonger(arr, w, decalage=150):
    """Prolonge un tableau (h, 960, …) jusqu'à w colonnes en continuant ce qui est juste à gauche (recopié, pas
    retourné) : pour les plans lointains, dont il ne se voit que quelques dizaines de pixels de plus."""
    if w <= W:
        return arr[:, :w]
    ext = arr[:, W - decalage + (np.arange(w - W) % decalage)]
    return np.concatenate([arr, ext], axis=1)


def coller(rgb, alpha, img, lab, k, src, dst, ys=(0, H)):
    """Recopie les pixels du plan k de la boîte source (x0, x1) vers x = dst, lignes ys (sans retourner)."""
    x0, x1 = src
    y0, y1 = ys
    bloc = lab[y0:y1, x0:x1] == k
    d = slice(dst, dst + (x1 - x0))
    zone_rgb = rgb[y0:y1, d]
    zone_a = alpha[y0:y1, d]
    n = zone_rgb.shape[1]
    zone_rgb[bloc[:, :n]] = img[y0:y1, x0:x0 + n][bloc[:, :n]]
    zone_a[bloc[:, :n]] = True


def suite_droite(k, rgb, alpha, img, lab, wk):
    """La suite de la salle, de 960 à 1200 (demande de Raph du 10 décembre : « prolonge-la toi-même avec les
    mêmes éléments », pas de symétrie). Le grand arbre de droite reçoit l'autre moitié de son tronc (son écorce
    recopiée), puis le rebord continue : herbe et roches moussues, un bout de barrière, de hautes fleurs ; en haut,
    le feuillage du grand arbre s'étend. Tout est pris dans l'image, recopié et décalé, jamais retourné."""
    ext_rgb = np.zeros((H, wk - W, 3), np.uint8)
    ext_a = np.zeros((H, wk - W), bool)
    rgb = np.concatenate([rgb, ext_rgb], axis=1)
    alpha = np.concatenate([alpha, ext_a], axis=1)
    if k == 4:
        # le sol : rebord, roches, fleurs basses (de 720-920 vers 1000-1200), sous la ligne d'herbe
        coller(rgb, alpha, img, lab, 4, (716, 916), 1000, (370, H))
        coller(rgb, alpha, img, lab, 4, (840, 900), 960, (370, H))
        # un bout de barrière (sans le poteau indicateur), posé sur le rebord
        coller(rgb, alpha, img, lab, 4, (784, 812), 1060, (330, 378))
        coller(rgb, alpha, img, lab, 4, (790, 812), 1088, (330, 378))
        coller(rgb, alpha, img, lab, 4, (790, 812), 1110, (330, 378))
        # le tronc : l'écorce de sa moitié visible recopiée à droite, puis son bord ombré
        for (s0, s1, d) in [(940, 958, 958), (942, 958, 976), (944, 958, 992)]:
            coller(rgb, alpha, img, lab, 4, (s0, s1), d, (56, 380))
        bord = rgb[56:380, 1004:1008]
        bord[:] = np.minimum(bord.astype(int), 40).astype(np.uint8)
        # racines qui s'étalent à droite du pied
        coller(rgb, alpha, img, lab, 4, (900, 930), 1010, (330, 384))
    if k == 5:
        # le feuillage du grand arbre continue en haut, et deux touffes de hautes fleurs devant le rebord
        coller(rgb, alpha, img, lab, 5, (780, 960), 1000, (0, 150))
        coller(rgb, alpha, img, lab, 5, (800, 900), 960, (0, 120))
        coller(rgb, alpha, img, lab, 5, (856, 930), 1120, (300, 440))
        coller(rgb, alpha, img, lab, 5, (880, 930), 1050, (330, 440))
    return rgb, alpha


def main():
    img = np.asarray(Image.open(os.path.join(ICI, "conversion.png")).convert("RGB"))  # convertir.py
    prof = np.asarray(Image.open(os.path.join(ICI, "profondeurs.png")))
    Y, X = np.mgrid[0:H, 0:W]
    crete = np.interp(np.arange(W), [0, 420, 440, 500, 560, 600, 640, 680, 700, 870, 890, 960],
                      [150, 150, 232, 226, 214, 202, 192, 182, 178, 178, 196, 196])
    # Où chaque plan doit exister : ses pixels, plus ce qui peut se découvrir quand les plans plus proches glissent
    # vers la gauche (de (1 - f) × 240 px au plus) : un pixel caché dont le premier pixel non caché, à sa droite et
    # à cette distance, est du même plan (la matière continue derrière l'objet qui passe devant).
    lab = np.where(prof == 9, 3, prof).astype(int)
    etendue = {}
    for nom, k, f, devant in PLANS:
        if k == 0:
            etendue[k] = np.ones((H, W), bool)
            continue
        D = int(math.ceil((1 - f) * CAM_MAX)) + 6
        cache = lab > k
        trouve = np.zeros((H, W), bool)
        resultat = lab == k
        for d in range(1, D + 1):
            voisin = np.full((H, W), 99)
            voisin[:, :W - d] = lab[:, d:]
            premier = cache & ~trouve & (voisin <= k)
            resultat |= premier & (voisin == k)
            trouve |= premier
        etendue[k] = resultat | (prof == 9) if k == 3 else resultat
    # Zones larges, derrière la forêt de gauche et derrière le grand arbre de droite : le lointain s'y prolonge
    # (colline, puis vallée) ; il s'y découvre jusqu'à une centaine de pixels quand la caméra va au bout.
    cachee = lab > 2
    etendue[1] |= (X >= 340) & (X < 580) & (Y >= np.maximum(crete[None, :] - 2, 214)) & (Y < 340) & cachee
    etendue[1] |= (X >= 850) & (Y >= 204) & (Y < 340) & (lab > 1)
    etendue[2] |= (X >= 340) & (X < 580) & (Y >= 200) & (Y < 420) & cachee
    etendue[2] |= (X >= 840) & (Y >= 120) & (Y < 380) & (lab > 2)
    etendue[3] |= (X >= 870) & (Y < 400) & (lab > 3)
    blocs = [(d, 0) for d in (96, 128, 160, 72, 192, -96, -128, -160, 48, -48, 224, -224, 32, -32)]
    decal = {0: "diffusion", 1: blocs + [(0, -12), (0, 12)],
             2: blocs + [(0, -24), (0, 24)],
             3: [(d, 0) for d in (-96, -128, -160, 96, 128, 160, -64, 64, -192, 192, -40, 40)] + [(0, -48), (0, 40)],
             4: [], 5: []}
    palette = np.unique(img.reshape(-1, 3), axis=0)
    os.makedirs(SORTIE, exist_ok=True)
    couches = []
    infos = []
    for nom, k, f, devant in PLANS:
        connu = prof == k
        if k == 0:  # le vrai ciel seulement (pas les éclats vus entre les feuilles, de couleur douteuse)
            connu = connu & ((X >= 500) | (Y < 30)) & (img.astype(int).sum(-1) > 330)
        rgb = img.copy()
        if k == 0:  # à gauche, la chaîne et le ciel se prolongent en miroir autour de x = 500 (un second sommet)
            ys, xs = np.nonzero(~connu & (X < 500))
            sx = 1000 - xs
            ok = (sx < W) & connu[ys, np.clip(sx, 0, W - 1)]
            rgb[ys[ok], xs[ok]] = img[ys[ok], sx[ok]]
            connu = connu.copy()
            connu[ys[ok], xs[ok]] = True
        if decal[k] == "diffusion":
            rgb, connu = diffuser(rgb, connu, etendue[k], np.unique(img[connu], axis=0))
        elif decal[k]:
            rgb, connu = remplir(rgb, connu, etendue[k], decal[k])
        alpha = connu & etendue[k]
        if k == 0:
            alpha[:] = True
        wk = largeur(f)
        if k >= 4:
            rgb, alpha = suite_droite(k, rgb, alpha, img, lab, wk)
        else:
            rgb = prolonger(rgb, wk)
            alpha = prolonger(alpha, wk)
        if k == 3:
            # le bout de la salle : la forêt se referme (matière de la forêt sombre derrière la cabane)
            # deux grands blocs d'un seul tenant (pas de petits décalages : ils font des piquets répétés) :
            # le haut de la forêt au-dessus de la cabane (x 230-450, y 0-156), puis sa partie dense en dessous
            foret = prof == 3   # pas la fumée (9)
            for (dy0, dy1, sy0, sdx) in [(40, 196, 0, 0), (196, 330, 30, 110), (330, 400, 50, 50)]:
                for y in range(dy0, dy1):
                    sy = sy0 + (y - dy0)
                    for x in range(892, wk):
                        sx = 230 + (x - 892 + sdx) % 220
                        if foret[sy, sx]:
                            rgb[y, x] = img[sy, sx]
                            alpha[y, x] = True
                        else:
                            alpha[y, x] = False
        rgba = np.dstack([rgb, alpha.astype(np.uint8) * 255])
        im = Image.fromarray(rgba, "RGBA")
        im.save(os.path.join(SORTIE, nom + ".png"))
        couches.append((nom, f, im))
        infos.append({"nom": nom, "facteur": f, "largeur": wk, "devant": devant})
        print(nom, wk, "comblés :", int((alpha[:, :W] & (prof != k)).sum()))
    with open(os.path.join(SORTIE, "plans.json"), "w", encoding="utf-8") as fh:
        json.dump({"monde": [MONDE, H], "plans": infos}, fh, ensure_ascii=False, indent=1)
    for cam in (0, CAM_MAX // 2, CAM_MAX):
        vue = Image.new("RGBA", (W, H), (0, 0, 0, 255))
        for nom, f, im in couches:
            dx = int(round(cam * f))
            vue.alpha_composite(im.crop((dx, 0, dx + W, H)))
        vue.convert("RGB").save(os.path.join(ICI, f"apercu-{cam}.png"))


if __name__ == "__main__":
    main()
