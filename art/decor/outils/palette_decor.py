"""Palette du décor du Hameau des Ronces (docs/hameau-des-ronces.md, « Palette »).

Six couleurs de référence (brief de Raph du 9 décembre 2026) :
  vert profond #263F37 · vert sauge #9BBE9B · or pâle #D4BD82 · bleu brume #9BBCC0 · mauve sourd #927B9E ·
  terre claire #B7A58B
Les rampes ci-dessous sont construites autour d'elles, à la main (du plus sombre au plus clair) : ombres vers le
bleu-violet, lumières vers le jaune, jamais de néon. Le héros (cape brune, peau ivoire, crème) garde sa palette
à lui ; le décor évite le brun de sa cape dans le plan jouable pour qu'il ressorte.
"""
from toile import hexa

R = {}


def _r(nom, *hexs):
    R[nom] = [hexa(h) for h in hexs]


# feuillages
_r("feuille", "#14211f", "#1d302b", "#263f37", "#35574a", "#4f7a62", "#749d7f", "#9bbe9b", "#c4d9b2")
_r("feuille_or", "#2a2a22", "#40402c", "#5e5a37", "#86784a", "#b09a62", "#d4bd82", "#e8d9a6")
_r("sauge", "#2b3b36", "#3e5449", "#5a7564", "#7c9a82", "#9bbe9b", "#bdd5b4")
_r("mousse", "#1f2a1f", "#2f3f27", "#46592f", "#66783a", "#8e9a4c", "#b7b866")
# bois et écorces
_r("ecorce", "#1b1a1d", "#2b2829", "#3d3836", "#544b44", "#6e6355", "#8c806b", "#ab9f86")
_r("ecorce_pale", "#2e2a2b", "#48423f", "#655c53", "#857a6a", "#a39783", "#b7a58b", "#d3c5a8")
_r("racine", "#1a1716", "#2a2421", "#3e332c", "#574739", "#715d48", "#8e7759", "#a8916e")
_r("bois_sec", "#2b231f", "#46382c", "#64513c", "#86704f", "#a88f66", "#c8b287", "#e0d0a8")
# terre et pierres
_r("terre", "#151416", "#1f1c1d", "#2c2726", "#3b3430", "#4e443c", "#62564a")
_r("terre_claire", "#2c2925", "#433d36", "#5e554a", "#7d725f", "#9a8c74", "#b7a58b", "#d0c2a6")
_r("os", "#24232a", "#36343c", "#4c4952", "#67636a", "#86817f", "#a59e95", "#c4bba9", "#ded5c0")
_r("pierre_bleue", "#1c2026", "#2a3038", "#3c4550", "#56626c", "#75838a", "#9bbcc0", "#c4d6d3")
_r("vase", "#1b1d1c", "#262a28", "#343935", "#454b44")
# translucides, fleurs, lumières
_r("verre", "#3e5a63", "#557780", "#6f959b", "#9bbcc0", "#bcd5d4", "#dcebe6", "#f3f8f2")
_r("seve_or", "#6d5a35", "#9a7f48", "#c2a35f", "#d4bd82", "#ead9a6", "#fbf0cc")
_r("seve_mauve", "#4a3d55", "#68587a", "#927b9e", "#b29fbb", "#d3c5d6")
_r("mauve", "#251f2c", "#3a3043", "#54465e", "#72617c", "#927b9e", "#b19dba", "#d1c3d3")
_r("clochette", "#2c2333", "#463751", "#655270", "#86708f", "#a891ae", "#c9b6c9", "#e6dbe0")
_r("voile", "#3b4f53", "#567077", "#76939a", "#9bbcc0", "#c0d6d6", "#e2eeea")
_r("capsule", "#4a3a26", "#6f5634", "#987848", "#c09a5c", "#d4bd82", "#ecdcac", "#fbf3d8")
_r("bulbe_eteint", "#1d2624", "#2d3a36", "#41524b", "#5a6f64")
_r("bulbe", "#4f5f3d", "#7d9455", "#b3c777", "#dde7a2", "#f6f7d6")
_r("eau", "#1d3236", "#26434a", "#335a60", "#4c7a7c", "#6f9c98", "#9bbcc0", "#d2e4de")
_r("fruit", "#5a3a4a", "#84566a", "#a9788a", "#cba0a5", "#e7cbc2", "#f8ebdf")
_r("fibre", "#2f2822", "#4a3f33", "#6a5b47", "#8e7c5f", "#b19f7d", "#d2c3a0")
_r("champi", "#2b2530", "#4a3e52", "#6f6079", "#9a88a0", "#c8b9c4")

# Les secteurs : ciel (haut, bas), brume, teinte d'ambiance (CanvasModulate), lumière.
SECTEURS = {
    "lisiere":  {"ciel": ("#a9c8c4", "#e6e2c4"), "brume": "#cfdccb", "ambiance": "#ffffff", "soleil": "#fff1cf"},
    "bassin":   {"ciel": ("#8fb2b5", "#d6e0d2"), "brume": "#bdd2cf", "ambiance": "#eef6f6", "soleil": "#e9f3ea"},
    "pierres":  {"ciel": ("#a3a9b0", "#d9d2c3"), "brume": "#c9c6bd", "ambiance": "#f3efe8", "soleil": "#f1e6cf"},
    "noeud":    {"ciel": ("#b1a98c", "#e6d6ad"), "brume": "#d6caa6", "ambiance": "#fff6e6", "soleil": "#ffe3b0"},
    "foyer":    {"ciel": ("#c7b38f", "#f0dcb1"), "brume": "#e3d0aa", "ambiance": "#fff4e0", "soleil": "#ffdca4"},
    "verger":   {"ciel": ("#b6a6b8", "#efd9c3"), "brume": "#dccbc8", "ambiance": "#fff4f2", "soleil": "#ffe6cc"},
    "hauteurs": {"ciel": ("#8aa6b8", "#dbe3de"), "brume": "#c6d4d6", "ambiance": "#f0f4f7", "soleil": "#f4efe0"},
    "bois":     {"ciel": ("#4f5d5f", "#8c9789"), "brume": "#6d7a74", "ambiance": "#c8d0d0", "soleil": "#c9d6c2"},
    "est":      {"ciel": ("#a8a0ad", "#e8d2b0"), "brume": "#d0c3b6", "ambiance": "#fbefe6", "soleil": "#ffd9a8"},
    "interieur": {"ciel": ("#3a3330", "#4a403a"), "brume": "#5a4e44", "ambiance": "#e6d8c4", "soleil": "#ffd9a0"},
}
