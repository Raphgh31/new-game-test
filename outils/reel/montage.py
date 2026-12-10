"""Montage d'une vidéo verticale (1080 × 1920, 60 i/s) à partir d'un enregistrement de l'aperçu jouable.

Principe :
1. chaque image source est ramenée sur la grille du jeu (un échantillon au centre de chaque pixel du jeu) :
   l'enregistrement de l'iPad est flou et à une échelle non entière, l'image redevient nette ;
2. une caméra suit le héros (repéré par ses couleurs chaudes) et agrandit au plus proche, d'un facteur
   entier en temps normal ; elle se déplace au pixel de l'écran, sans flou ;
3. effets : arrêts sur image, secousse, éclair, zoom d'appui, vignette ; textes en police pixel ;
4. la liste des événements sonores (temps de sortie) est écrite pour `musique.py`.

Utilisation : voir `semaine_01.py`.
"""
import json
import math
import subprocess

import numpy as np

from police import rendre

L, H, FPS = 1080, 1920, 60
FOND = np.array([35, 34, 40], np.uint8)
IVOIRE = (241, 230, 208)
BEIGE = (222, 196, 150)
OMBRE = (16, 14, 20)


# ---------------------------------------------------------------- source et grille du jeu
class Source:
    def __init__(self, chemin, echelle, ox, oy, larg, haut):
        self.chemin, self.s, self.ox, self.oy = chemin, echelle, ox, oy
        self.larg, self.haut = larg, haut
        self.gw = int((larg - ox) / echelle) - 1
        self.gh = int((haut - oy) / echelle) - 1
        self.xs = (ox + (np.arange(self.gw) + 0.5) * echelle).astype(int)
        self.ys = (oy + (np.arange(self.gh) + 0.5) * echelle).astype(int)

    def images(self, t0, t1, brut=False):
        """Images (grille du jeu, ou brutes si `brut`) de t0 à t1, à 60 i/s."""
        n = int(round((t1 - t0) * FPS)) + 2
        cmd = ['ffmpeg', '-v', 'error', '-ss', f'{t0:.4f}', '-i', self.chemin, '-frames:v', str(n),
               '-vf', f'fps={FPS}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-']
        p = subprocess.run(cmd, capture_output=True, check=True).stdout
        taille = self.larg * self.haut * 3
        res = []
        for i in range(len(p) // taille):
            a = np.frombuffer(p, np.uint8, taille, i * taille).reshape(self.haut, self.larg, 3)
            res.append(a.copy() if brut else a[self.ys][:, self.xs])
        return res


def etendre(g, sol_y, marge=400):
    """Agrandit l'image du jeu : fond tout autour, sol prolongé en dessous et sur les côtés (motif de 32 px)."""
    h, w, _ = g.shape
    E = np.empty((h + 2 * marge, w + 2 * marge, 3), np.uint8)
    E[:] = FOND
    E[marge:marge + h, marge:marge + w] = g
    # sol : bande de 32 px prise sous la surface, répétée
    bande = g[sol_y + 2:sol_y + 34]
    for y in range(marge + sol_y + 2, E.shape[0]):
        ligne = bande[(y - marge - sol_y - 2) % 32]
        E[y, marge:marge + w] = ligne if y >= marge + h else E[y, marge:marge + w]
        # côtés : on répète la ligne avec la période des briques
        xx = (np.arange(E.shape[1]) - marge) % 32
        cote = ligne[np.clip(xx + 32 * 4, 0, w - 1)]
        E[y, :marge] = cote[:marge]
        E[y, marge + w:] = cote[marge + w:]
    # surface du sol (deux lignes plus claires) sur les côtés
    for y in (sol_y, sol_y + 1):
        E[marge + y, :marge] = g[y, 40]
        E[marge + y, marge + w:] = g[y, w - 40]
    return E


class Flux:
    """Images brutes lues au fil de l'eau (un plan large en pleine définition ne tient pas en mémoire)."""

    def __init__(self, src, t0, t1, pano):
        self.n = int(round((t1 - t0) * FPS)) + 2
        self.l, self.h = src.larg, pano['bas'] - pano['haut']
        # hauteur et décalage pairs : sinon ffmpeg arrondit le recadrage et les images glissent d'une ligne
        # à chaque lecture (le bas du monde réapparaît en haut)
        assert self.h % 2 == 0 and pano['haut'] % 2 == 0, 'panorama : haut et bas doivent être pairs'
        cmd = ['ffmpeg', '-v', 'error', '-ss', f'{t0:.4f}', '-i', src.chemin, '-frames:v', str(self.n),
               '-vf', f"fps={FPS},crop={src.larg}:{self.h}:0:{pano['haut']}", '-f', 'rawvideo',
               '-pix_fmt', 'rgb24', '-']
        self.p = subprocess.Popen(cmd, stdout=subprocess.PIPE)
        self.i, self.cour = -1, None

    def __len__(self):
        return self.n

    def __getitem__(self, j):
        taille = self.l * self.h * 3
        while self.i < j:
            b = self.p.stdout.read(taille)
            if len(b) < taille:
                break
            self.cour = np.frombuffer(b, np.uint8).reshape(self.h, self.l, 3)
            self.i += 1
        return self.cour


def rendre_panorama(a, pano, f):
    """Recadrage vertical glissant dans une image source nette (le monde peint) : centre x de x0 à x1,
    bande verticale [haut, bas] de la source ; agrandissement doux (le décor est déjà net à cette échelle)."""
    from PIL import Image
    x0, x1 = pano['x0'], pano['x1']
    haut, bas = 0, pano['bas'] - pano['haut']
    f = f * f * (3 - 2 * f)                      # départ et arrivée en douceur
    cx = x0 + (x1 - x0) * f
    hh = bas - haut
    zoom = pano.get('zoom', (1.0, 1.0))
    z = zoom[0] + (zoom[1] - zoom[0]) * f
    hh_v = hh / z
    ww = hh_v * L / H
    cy = pano.get('cy', (pano['haut'] + pano['bas']) / 2) - pano['haut']
    cy = min(max(cy, haut + hh_v / 2), bas - hh_v / 2)
    box = (cx - ww / 2, cy - hh_v / 2, cx + ww / 2, cy + hh_v / 2)
    im = Image.fromarray(a).resize((L, H), Image.LANCZOS, box=box)
    return np.asarray(im)


# ---------------------------------------------------------------- repérage du héros
def reperer(g, prec=None):
    r, gg, b = g[..., 0].astype(int), g[..., 1].astype(int), g[..., 2].astype(int)
    m = (r - b > 25) & (r > 70)
    ys, xs = np.nonzero(m)
    if len(xs) < 8:
        return prec
    return float(np.median(xs)), float(np.median(ys))


# ---------------------------------------------------------------- texte
def masque_texte(texte, echelle):
    m = rendre(texte)
    return np.kron(m, np.ones((echelle, echelle), np.uint8))


def poser_texte(img, texte, echelle, cy, couleur=IVOIRE, visibles=None, cx=None):
    """Texte centré horizontalement (ou en cx), centre vertical cy ; ombre décalée d'un pixel de police."""
    if visibles is not None:
        texte_v = texte[:visibles]
        if not texte_v.strip():
            return
    m_tot = masque_texte(texte, echelle)
    w = m_tot.shape[1]
    x0 = int((cx if cx is not None else L / 2) - w / 2)
    y0 = int(cy - m_tot.shape[0] / 2)
    m = masque_texte(texte[:visibles], echelle) if visibles is not None else m_tot
    for dx, dy, coul in ((echelle, echelle, OMBRE), (0, 0, couleur)):
        h_, w_ = m.shape
        zone = img[y0 + dy:y0 + dy + h_, x0 + dx:x0 + dx + w_]
        zone[m[:zone.shape[0], :zone.shape[1]] == 1] = coul


# ---------------------------------------------------------------- rendu
def vignette():
    y, x = np.mgrid[0:H, 0:L]
    d2 = ((x - L / 2) / L) ** 2 + ((y - H * 0.55) / H) ** 2
    return np.clip(1.0 - 0.55 * d2, 0, 1)[..., None].astype(np.float32)


def rendre_video(src, plans, textes, sortie, sol_y, marge=400, apercu=None):
    """plans : liste de dictionnaires (voir semaine_01.py). textes : fonction(t, img) qui pose les textes.

    Renvoie la liste des événements sonores [(temps de sortie, nom)].
    """
    vig = vignette()
    rng = np.random.default_rng(3)
    enc = None
    if sortie:
        enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24',
                                '-s', f'{L}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264',
                                '-preset', 'slow', '-crf', '14', '-pix_fmt', 'yuv420p',
                                '-x264-params', 'keyint=60', sortie], stdin=subprocess.PIPE)
    evenements = []
    t_sortie = 0.0
    n_img = 0
    src_defaut, sol_defaut = src, sol_y
    for plan in plans:
        src = plan.get('source', src_defaut)
        sol_y = plan.get('sol_y', sol_defaut)
        a, b = plan['de'], plan['a']
        vitesse = plan.get('vitesse', 1.0)
        k = plan.get('zoom', 6)
        arrets = plan.get('arrets', {})          # temps source -> durée de l'arrêt (s)
        chocs = plan.get('chocs', {})            # temps source -> force de la secousse
        appuis = plan.get('appuis', {})          # temps source -> zoom d'appui
        eclairs = set(plan.get('eclairs', []))
        cadre_y = plan.get('cadre_y', 0.60)      # où se tient le héros dans la hauteur
        suivi = plan.get('suivi', (7.0, 5.0))    # raideur du suivi (x, y)
        borne_x = plan.get('borne_x', True)
        decal_x = plan.get('decal_x', 0)         # décalage horizontal (px du jeu) de la cible
        panorama = plan.get('panorama')          # plan large : recadrage glissant, sans grille du jeu
        imgs = Flux(src, a - 0.02, b + 0.05, panorama) if panorama else src.images(a - 0.02, b + 0.05)
        t_img = [a - 0.02 + i / FPS for i in range(len(imgs))]
        # liste des temps source pour chaque image de sortie (vitesse, arrêts)
        seq, t = [], a
        arrets_restants = dict(arrets)
        while t <= b + 1e-6:
            seq.append((t, None))
            for ta in list(arrets_restants):
                if t <= ta < t + vitesse / FPS:
                    for j in range(int(round(arrets_restants[ta] * FPS))):
                        seq.append((ta, ('arret', j)))
                    del arrets_restants[ta]
            t += vitesse / FPS
        for ev_t, nom in plan.get('sons', []):
            # temps de sortie de l'événement : première image de la séquence qui l'atteint
            for i, (ts, _) in enumerate(seq):
                if ts >= ev_t - 1e-6:
                    evenements.append((round(t_sortie + i / FPS, 4), nom))
                    break
        cam = None
        pos = None
        effets = []  # (début en images, type, force)
        for i, (ts, etat) in enumerate(seq):
            j = min(range(len(t_img)), key=lambda q: abs(t_img[q] - ts))
            g = imgs[j]
            if panorama:
                img = rendre_panorama(g, panorama, i / max(1, len(seq) - 1)).astype(np.float32)
                img *= vig
                fe = plan.get('fondu_entree', 0)
                if fe and i / FPS < fe:
                    img *= (i / FPS / fe) ** 1.5
                img += rng.uniform(-1.2, 1.2, (H, L, 1)).astype(np.float32)
                img = np.clip(img, 0, 255).astype(np.uint8)
                textes(t_sortie + i / FPS, img)
                if enc:
                    enc.stdin.write(img.tobytes())
                if apercu and n_img % apercu[0] == 0:
                    from PIL import Image
                    Image.fromarray(img).resize((L // 3, H // 3)).save(f'{apercu[1]}/{n_img:04d}.png')
                n_img += 1
                continue
            pos = reperer(g, pos)
            cible = np.array([pos[0] + decal_x, pos[1]]) if pos else np.array([src.gw / 2, sol_y - 30])
            if plan.get('fixe_y') is not None:
                cible[1] = plan['fixe_y']
            if cam is None:
                cam = cible.copy()
            elif etat is None:
                cam[0] += (cible[0] - cam[0]) * (1 - math.exp(-suivi[0] / FPS))
                cam[1] += (cible[1] - cam[1]) * (1 - math.exp(-suivi[1] / FPS))
            if etat is None:
                for tc, f in chocs.items():
                    if abs(ts - tc) < vitesse / FPS / 2 + 1e-6:
                        effets.append((i, 'choc', f))
                for tc, f in appuis.items():
                    if abs(ts - tc) < vitesse / FPS / 2 + 1e-6:
                        effets.append((i, 'appui', f))
                for tc in eclairs:
                    if abs(ts - tc) < vitesse / FPS / 2 + 1e-6:
                        effets.append((i, 'eclair', 1))
            # effets en cours
            dx = dy = 0.0
            kk = k
            eclair = 0.0
            for (i0, typ, f) in effets:
                age = (i - i0) / FPS
                if typ == 'choc' and age < 0.32:
                    amp = f * (1 - age / 0.32) ** 2
                    dx += amp * math.sin(i * 2.7 + 1.3)
                    dy += amp * math.cos(i * 3.9)
                if typ == 'appui' and age < 0.35:
                    kk = k * (1 + f * (1 - age / 0.35) ** 2)
                if typ == 'eclair' and age < 0.10:
                    eclair = max(eclair, 0.32 * (1 - age / 0.10))
            # caméra : centre en pixels du jeu ; bornes de l'image source en x
            cx = cam[0]
            demi = L / 2 / kk
            if borne_x:
                cx = min(max(cx, demi), src.gw - demi)
            cy = cam[1] - (cadre_y - 0.5) * H / kk
            E = plan['_etendu'][j] if '_etendu' in plan else etendre(g, sol_y, marge)
            u = (cx + (np.arange(L) - L / 2 + dx) / kk + marge).astype(int)
            v = (cy + (np.arange(H) - H / 2 + dy) / kk + marge).astype(int)
            u = np.clip(u, 0, E.shape[1] - 1)
            v = np.clip(v, 0, E.shape[0] - 1)
            img = E[v][:, u].astype(np.float32)
            img *= vig
            if eclair:
                img += (np.array([255, 245, 225], np.float32) - img) * eclair
            img += rng.uniform(-1.2, 1.2, (H, L, 1)).astype(np.float32)  # tramage : pas de bandes dans le dégradé
            img = np.clip(img, 0, 255).astype(np.uint8)
            textes(t_sortie + i / FPS, img)
            if enc:
                enc.stdin.write(img.tobytes())
            if apercu and n_img % apercu[0] == 0:
                from PIL import Image
                Image.fromarray(img).resize((L // 3, H // 3)).save(f'{apercu[1]}/{n_img:04d}.png')
            n_img += 1
        t_sortie += len(seq) / FPS
    if enc:
        enc.stdin.close()
        enc.wait()
    return evenements, t_sortie
