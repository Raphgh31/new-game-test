"""Le site provisoire « The Sun Shadow » : le Hameau des Ronces, le vrai jeu Godot, exporté pour le navigateur.

python3 outils/site.py [dossier, _site par défaut]

Depuis le 9 décembre 2026, le site ne montre plus la salle grise de test (l'aperçu web en JavaScript, qui reste dans
apercu-jeu/web pour l'artefact « Aperçu du Vagabond ») : il exporte le projet Godot (apercu-jeu, préréglage « Web »
d'export_presets.cfg, sans fils d'exécution : aucun en-tête spécial n'est nécessaire sur GitHub Pages) et met la page
en français. Il faut Godot 4.7.2 (commande `godot`, ou la variable GODOT) et son modèle d'export web
(python3 outils/modeles_web.py). Publié par .github/workflows/site.yml (GitHub Pages).
"""
import os
import pathlib
import shutil
import subprocess
import sys

RACINE = pathlib.Path(__file__).resolve().parent.parent
PROJET = RACINE / "apercu-jeu"
TITRE = "The Sun Shadow"
GODOT = os.environ.get("GODOT", "godot")

CHARGEMENT = ('<progress id="status-progress"></progress>\n'
              '<div id="chargement">Le Hameau des Ronces se charge…</div>\n'
              '<style>#chargement{position:absolute;left:0;right:0;top:62%;text-align:center;'
              'font:500 15px system-ui,sans-serif;color:#cfc6b0}</style>')

TRADUCTIONS = (
    ('<html lang="en">', '<html lang="fr">'),
    ('<progress id="status-progress"></progress>', CHARGEMENT),
    ("Your browser does not support the canvas tag.", "Ce navigateur n’affiche pas les canevas."),
    ("Your browser does not support JavaScript.", "JavaScript est nécessaire pour jouer."),
    ("The following features required to run Godot projects on the Web are missing:",
     "Ce navigateur n’a pas tout ce qu’il faut pour faire tourner le jeu :"),
)


def construire(sortie: pathlib.Path) -> None:
    if sortie.exists():
        shutil.rmtree(sortie)
    sortie.mkdir(parents=True)
    # importer d'abord : les fichiers .import ne sont pas dans le dépôt
    subprocess.run([GODOT, "--headless", "--path", str(PROJET), "--import"], check=True,
                   stdout=subprocess.DEVNULL)
    subprocess.run([GODOT, "--headless", "--path", str(PROJET), "--export-release", "Web",
                    str(sortie / "index.html")], check=True, stdout=subprocess.DEVNULL)
    page = sortie / "index.html"
    html = page.read_text(encoding="utf-8")
    debut, fin = html.index("<title>"), html.index("</title>") + len("</title>")
    html = html[:debut] + f"<title>{TITRE}</title>" + html[fin:]
    for avant, apres in TRADUCTIONS:
        assert avant in html, avant
        html = html.replace(avant, apres, 1)
    page.write_text(html, encoding="utf-8")
    (sortie / ".nojekyll").write_text("")
    for f in sorted(sortie.iterdir()):
        print(f"{f.name:32} {f.stat().st_size / 1e6:6.2f} Mo")
    print(f"{TITRE} : {page}")


if __name__ == "__main__":
    construire(pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "_site").resolve())
