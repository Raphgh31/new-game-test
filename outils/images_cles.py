#!/usr/bin/env python3
"""Planche d'images clés d'un film de outils/film.sh, centrée sur le héros (position lue dans le journal du même passage).

  python3 outils/images_cles.py /tmp/verif/film 96 176 229 258        → /tmp/verif/film/cles.png
  python3 outils/images_cles.py /tmp/verif/film --etats arret_marche   → les images de ces états
  python3 outils/images_cles.py /tmp/verif/film --mp4 60 400          → vidéo recadrée des images 60 à 400
"""
import argparse
import os
import subprocess
from PIL import Image, ImageDraw

p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
p.add_argument("dossier")
p.add_argument("images", nargs="*", type=int)
p.add_argument("--etats", default="", help="états à montrer (toutes leurs images, 12 au plus)")
p.add_argument("--mp4", action="store_true", help="vidéo des images [début fin]")
p.add_argument("-z", "--zoom", type=int, default=3)
a = p.parse_args()

J = {}
for ligne in open(os.path.join(a.dossier, "journal.txt"), encoding="utf-8", errors="replace"):
    q = ligne.split()
    if q and q[0] == "J":
        J[int(q[1])] = (q[2], q[3], float(q[5]), float(q[6]))
# le journal est écrit (apercu.gd) avant que l'animateur ne passe dans la même image : l'état dessiné dans
# l'image N du film est celui que le journal note à N + 1
J = {f: J.get(f + 1, v) for f, v in J.items()}
films = sorted(int(f[1:9]) for f in os.listdir(a.dossier) if f.startswith("f") and f.endswith(".png"))
Z = a.zoom


def vignette(f):
    nom, im, x, y = J[f]
    fr = Image.open(os.path.join(a.dossier, f"f{f:08d}.png")).convert("RGB")
    return nom, im, fr.crop((int(x) - 48, int(y) - 76, int(x) + 48, int(y) + 8)).resize((96 * Z, 84 * Z), Image.NEAREST)


if a.mp4:
    d0, d1 = (a.images + [films[0], films[-1]])[:2]
    tmp = os.path.join(a.dossier, "mp4")
    os.makedirs(tmp, exist_ok=True)
    for k, f in enumerate(range(d0, d1)):
        if f in J and f in films:
            vignette(f)[2].save(os.path.join(tmp, f"{k:05d}.png"))
    sortie = os.path.join(a.dossier, f"film_{d0}_{d1}.mp4")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-framerate", "60", "-i", os.path.join(tmp, "%05d.png"),
                    "-pix_fmt", "yuv420p", sortie], check=True)
    print(sortie)
    raise SystemExit

choix = a.images or [f for f in sorted(J) if J[f][0] in a.etats.split(",")][:12]
choix = [f for f in choix if f in J and f in films]
n = min(6, len(choix)) or 1
img = Image.new("RGB", (n * 96 * Z, ((len(choix) + n - 1) // n) * (84 * Z + 14)), (20, 20, 24))
d = ImageDraw.Draw(img)
for k, f in enumerate(choix):
    nom, im, v = vignette(f)
    X, Y = (k % n) * 96 * Z, (k // n) * (84 * Z + 14)
    img.paste(v, (X, Y + 14))
    d.text((X + 4, Y + 1), f"{f} {nom} {im}", fill=(220, 220, 220))
sortie = os.path.join(a.dossier, "cles.png")
img.save(sortie)
print(sortie)
