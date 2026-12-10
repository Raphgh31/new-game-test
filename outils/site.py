"""Le site provisoire « The Sun Shadow » : l'écran de jeu seul, tiré de l'aperçu web (apercu-jeu/web/index.html).

python3 outils/site.py [dossier, _site par défaut]

Même code de jeu que l'aperçu (physique, animations, manette) ; on retire la page autour (titre, état, commandes,
animations à regarder) : l'écran remplit la fenêtre, agrandi en nombre entier quand la place le permet, sur fond
noir. Sur écran tactile seulement, quelques boutons discrets par-dessus. Les images du héros sont copiées à côté.
Publié par .github/workflows/site.yml (GitHub Pages).
"""
import pathlib
import re
import shutil
import sys

RACINE = pathlib.Path(__file__).resolve().parent.parent
SOURCE = RACINE / "apercu-jeu" / "web" / "index.html"
IMAGES = RACINE / "apercu-jeu" / "personnage"
DECORS = RACINE / "apercu-jeu" / "decors"
LIEUX = ("debut", "depart")      # le début (ouvert par défaut) et l'ancien lieu de départ (?salle=depart)
TITRE = "The Sun Shadow"

STYLE = """<style>
*{box-sizing:border-box}
html,body{margin:0;height:100%;background:#000;overflow:hidden}
#cadre{position:fixed;inset:0;display:flex;align-items:center;justify-content:center}
canvas{display:block;image-rendering:pixelated;image-rendering:crisp-edges;outline:none}
.cache{display:none}
.tactile{display:none;position:fixed;left:0;right:0;bottom:0;padding:12px max(12px,env(safe-area-inset-left));
  justify-content:space-between;pointer-events:none}
.tactile div{display:flex;gap:10px;pointer-events:auto}
.tactile button{width:58px;height:58px;border-radius:50%;border:1px solid rgba(232,224,204,.35);
  background:rgba(20,19,17,.45);color:rgba(232,224,204,.85);font:500 12px system-ui,sans-serif;
  touch-action:none;user-select:none;-webkit-user-select:none}
.tactile button:active{background:rgba(196,160,145,.55)}
@media(pointer:coarse){.tactile{display:flex}}
</style>"""

CORPS = """<body>
<div id="cadre"><canvas id="jeu" width="960" height="540" tabindex="0" aria-label="The Sun Shadow"></canvas></div>
<div class="tactile" id="tactile">
  <div><button data-t="gauche" aria-label="Gauche">←</button><button data-t="droite" aria-label="Droite">→</button><button data-t="bas" aria-label="Bas">↓</button></div>
  <div><button data-t="courir" aria-pressed="false">Courir</button><button data-t="ruee">Ruée</button><button data-t="saut">Saut</button></div>
</div>
<div class="cache"><b id="nom"></b><b id="img"></b><b id="vit"></b><b id="zoom"></b><span id="lent"></span><span id="echelle"></span><div id="anims"></div></div>
"""

# l'échelle : toute la fenêtre, entière dès que la place le permet
AJUSTER = """function ajuster() {
  let s = Math.min(innerWidth / L, innerHeight / H);
  if (s >= 1) s = Math.floor(s);
  cv.style.width = Math.round(L * s) + "px";
  cv.style.height = Math.round(H * s) + "px";
}"""


def construire(sortie: pathlib.Path) -> None:
    s = SOURCE.read_text(encoding="utf-8")
    tete, reste = s.split("<style>", 1)
    _, reste = reste.split("</style>", 1)
    tete = re.sub(r"<title>.*?</title>", f"<title>{TITRE}</title>", tete)
    tete = re.sub(r'<link [^>]*fonts\.(googleapis|gstatic)[^>]*>\n?', "", tete)
    _, script = reste.split("<script>", 1)
    script = "<script>" + script
    # l'échelle à la fenêtre ; la grille d'atelier éteinte (G la rallume)
    debut = script.index("function ajuster() {")
    fin = script.index("\n}", debut) + 2
    script = script[:debut] + AJUSTER + script[fin:]
    script = script.replace("let grille = true,", "let grille = false,", 1)
    assert "let grille = false," in script
    # le site s'ouvre sur le début du jeu (640 × 360) ; ?salle=depart l'ancien lieu, ?salle=grise la salle de démonstration
    script = '<script>window.SALLE = "debut";</script>\n' + script
    html = tete + STYLE + "\n</head>\n" + CORPS + script
    sortie.mkdir(parents=True, exist_ok=True)
    (sortie / "index.html").write_text(html, encoding="utf-8")
    for f in ("heros_deplacements.json", "heros_deplacements.png", "heros_sepale.json", "heros_sepale.png"):
        shutil.copy(IMAGES / f, sortie / f)
    for lieu in LIEUX:
        decors = sortie / "decors" / lieu
        if decors.exists():
            shutil.rmtree(decors)
        shutil.copytree(DECORS / lieu, decors, ignore=shutil.ignore_patterns("*.import"))
    (sortie / ".nojekyll").write_text("")
    print(f"{TITRE} : {sortie / 'index.html'}")


if __name__ == "__main__":
    construire(pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "_site").resolve())
