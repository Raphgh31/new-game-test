"""Aperçu de travail : sprites agrandis (au plus proche) sur fond sombre et clair."""
import sys
from PIL import Image
from moteur import agrandir

FONDS = [(29, 24, 28), (232, 225, 211)]


def apercu(toiles, chemin, k=6, natif=True):
    ims = [t.image() for t in toiles]
    w = sum(i.width for i in ims) * k + 8 * (len(ims) + 1)
    h = max(i.height for i in ims) * k + 16
    rang_natif = max(i.height for i in ims) * 2 + 8 if natif else 0
    out = Image.new("RGB", (w, (h + rang_natif) * len(FONDS)), (0, 0, 0))
    for f, fond in enumerate(FONDS):
        y0 = f * (h + rang_natif)
        bande = Image.new("RGB", (w, h + rang_natif), fond)
        x = 8
        for im in ims:
            bande.paste(agrandir(im, k), (x, 8), agrandir(im, k))
            if natif:
                bande.paste(agrandir(im, 2), (x, h), agrandir(im, 2))
                bande.paste(im, (x + im.width * 2 + 6, h), im)
            x += im.width * k + 8
        out.paste(bande, (0, y0))
    out.save(chemin)
    return chemin


if __name__ == "__main__":
    print(sys.argv)
