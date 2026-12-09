"""Installe le modèle d'export web de Godot (sans fils d'exécution), sans télécharger toute l'archive des modèles.

python3 outils/modeles_web.py [version, 4.7.2 par défaut]

L'archive officielle des modèles pèse 1,3 Go ; elle est au format zip et GitHub accepte les requêtes par plages :
on lit seulement son sommaire puis les deux fichiers utiles (≈ 10 Mo), installés dans
~/.local/share/godot/export_templates/<version>.stable/. Sert au site (outils/site.py, .github/workflows/site.yml).
"""
import io
import pathlib
import sys
import urllib.request
import zipfile

VOULUS = ("templates/version.txt", "templates/web_nothreads_release.zip")


class Distant(io.RawIOBase):
    """Un fichier distant qu'on lit par plages d'octets."""

    def __init__(self, url: str):
        self.url = url
        tete = urllib.request.urlopen(urllib.request.Request(url, method="HEAD"))
        self.taille = int(tete.headers["Content-Length"])
        self.pos = 0

    def seekable(self): return True

    def readable(self): return True

    def tell(self): return self.pos

    def seek(self, decalage, depuis=0):
        self.pos = (decalage, self.pos + decalage, self.taille + decalage)[depuis]
        return self.pos

    def readinto(self, tampon):
        if self.pos >= self.taille or len(tampon) == 0:
            return 0
        fin = min(self.taille, self.pos + len(tampon)) - 1
        req = urllib.request.Request(self.url, headers={"Range": f"bytes={self.pos}-{fin}"})
        donnees = urllib.request.urlopen(req).read()
        tampon[:len(donnees)] = donnees
        self.pos += len(donnees)
        return len(donnees)


def installer(version: str) -> pathlib.Path:
    dossier = pathlib.Path.home() / ".local/share/godot/export_templates" / f"{version}.stable"
    if all((dossier / v.split("/")[-1]).exists() for v in VOULUS):
        print(f"modèles web déjà là : {dossier}")
        return dossier
    url = (f"https://github.com/godotengine/godot/releases/download/{version}-stable/"
           f"Godot_v{version}-stable_export_templates.tpz")
    archive = zipfile.ZipFile(io.BufferedReader(Distant(url), buffer_size=1 << 20))
    dossier.mkdir(parents=True, exist_ok=True)
    for nom in VOULUS:
        (dossier / nom.split("/")[-1]).write_bytes(archive.read(nom))
    print(f"modèles web installés : {dossier}")
    return dossier


if __name__ == "__main__":
    installer(sys.argv[1] if len(sys.argv) > 1 else "4.7.2")
