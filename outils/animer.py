#!/usr/bin/env python3
"""Anime des animations du héros à la vitesse du jeu, sur un sol qui défile (glissades visibles), en GIF ou MP4.

  python3 outils/animer.py -a "avant=MARCHE_8@6.5" -a "après=marche" --vitesse 125 -o /tmp/verif/marche.mp4
  python3 outils/animer.py -a arret -a arret_marche -o /tmp/verif/arrets.gif

Chaque -a : « étiquette=ANIM[@px par image][|réglages] » (ANIM : nom de ANIMATIONS ou liste de anim_heros).
Une animation au pas (px par image) avance d'après --vitesse ; les autres d'après leurs durées.
"""
import argparse
import os
import shutil
import subprocess
import tempfile
from PIL import Image, ImageDraw
import _commun as c

p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
p.add_argument("-a", "--anim", action="append", required=True)
p.add_argument("--vitesse", type=float, default=0, help="px/s pour les animations au pas (défaut : celle du jeu)")
p.add_argument("--duree", type=float, default=2.4, help="secondes")
p.add_argument("-z", "--zoom", type=int, default=3)
p.add_argument("--ips", type=int, default=50, help="images par seconde de la vidéo")
p.add_argument("-o", "--sortie", default="/tmp/verif/animation.gif")
a = p.parse_args()

# vitesses du jeu, lues dans heros.gd
import re
_h = open(os.path.join(c.RACINE, "apercu-jeu", "heros.gd"), encoding="utf-8").read()
VITESSES = {k.lower(): float(re.search(rf"const {k} := ([0-9.]+)", _h).group(1)) for k in ("MARCHE", "COURSE")}
rangees = []
for spec in a.anim:
    tete_, _, reglages = spec.partition("|")         # les réglages (après « | ») contiennent aussi des « = »
    etiquette, _, reste = tete_.partition("=") if "=" in tete_ else ("", "", tete_)
    nom, _, px = reste.partition("@")
    anciens = c.appliquer(reglages)
    if nom in c.ah.ANIMATIONS:
        A = c.ah.ANIMATIONS[nom]
        poses, px = A["images"], float(px or c.ah.px_par_image(A) or 0)
    else:
        poses, px = getattr(c.ah, nom), float(px or 0)
    images = [c.mv.dessiner(q).image() for q, _ in poses]
    c.retablir(anciens)
    durees = [(d or 70) / 1000 for _, d in poses]
    v = (a.vitesse or VITESSES.get(nom.lower().split("_")[0], 0)) if px else 0
    rangees.append((etiquette or nom, images, px, v, durees))

Z = a.zoom
L, Hc = 96 * Z, 80 * Z
img = []
for k in range(int(a.duree * a.ips)):
    t = k / a.ips
    F = Image.new("RGB", (L * len(rangees), Hc + 18), (40, 40, 44))
    d = ImageDraw.Draw(F)
    for r, (etq, ims, px, v, durees) in enumerate(rangees):
        X = r * L
        if px:
            dist = v * t
            i = int(dist / px) % len(ims)
            info = f"{len(ims)} im. · {v / px:.1f} im./s · {v:.0f} px/s"
        else:
            dist, tt, i = 0.0, t % sum(durees), 0
            while tt >= durees[i]:
                tt -= durees[i]
                i += 1
            info = f"{len(ims)} im. · {sum(durees):.2f} s"
        d.text((X + 6, 3), f"{etq}  ({info})", fill=(220, 220, 210))
        sol = 18 + (93 - 18) * Z
        d.rectangle([X, sol, X + L - 4, sol + 3 * Z], fill=(72, 72, 78))
        dec = (dist * Z) % (16 * Z)
        for g in range(-1, L // (16 * Z) + 2):
            x = X + g * 16 * Z - dec
            if X <= x < X + L - 4:
                d.line([x, sol, x, sol + 3 * Z], fill=(110, 110, 116))
        s = ims[i].crop((0, 18, 96, 96)).resize((96 * Z, 78 * Z), Image.NEAREST)
        F.paste(s, (X, 18), s)
    img.append(F)

os.makedirs(os.path.dirname(os.path.abspath(a.sortie)), exist_ok=True)
if a.sortie.endswith(".mp4"):
    tmp = tempfile.mkdtemp()
    for k, F in enumerate(img):
        F.save(os.path.join(tmp, f"{k:05d}.png"))
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-framerate", str(a.ips), "-i", os.path.join(tmp, "%05d.png"),
                    "-vf", "pad=ceil(iw/2)*2:ceil(ih/2)*2", "-pix_fmt", "yuv420p", a.sortie], check=True)
    shutil.rmtree(tmp)
else:
    img[0].save(a.sortie, save_all=True, append_images=img[1:], duration=1000 // a.ips, loop=0)
print(a.sortie)
