"""Accès aux modules de dessin (art/personnages/outils) depuis les outils de vérification."""
import os
import sys

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DESSIN = os.path.join(RACINE, "art", "personnages", "outils")
sys.path.insert(0, DESSIN)

import anim_heros as ah        # noqa: E402
import mouvement as mv         # noqa: E402
import orientation as ori      # noqa: E402
import corps as co             # noqa: E402
import tete_fendue as tf       # noqa: E402
import capuche as cp           # noqa: E402
import sepale as sp            # noqa: E402
import anim_sepale as asp      # noqa: E402

MODULES = {"ah": ah, "anim_heros": ah, "mv": mv, "mouvement": mv, "ori": ori, "orientation": ori,
           "co": co, "corps": co, "tf": tf, "tete_fendue": tf,
           "cp": cp, "capuche": cp, "sp": sp, "sepale": sp, "asp": asp, "anim_sepale": asp}


def pose(spec):
    """« MARCHE:2 » → la pose (dict) ; « marche:2 » marche aussi (nom de ANIMATIONS)."""
    nom, i = spec.split(":")
    if nom in ah.ANIMATIONS:
        return ah.ANIMATIONS[nom]["images"][int(i)][0]
    return getattr(ah, nom)[int(i)][0]


def dessiner(spec):
    return mv.dessiner(pose(spec))


def appliquer(reglages):
    """« mv.LARG_JAMBE=(5,4); ori.STYLE_TETE='6c' » : change des réglages de module, rend les anciennes valeurs."""
    import ast
    anciens = []
    for morceau in filter(None, (m.strip() for m in reglages.split(";"))):
        cle, val = morceau.split("=", 1)
        mod, attr = cle.strip().split(".")
        m = MODULES[mod]
        anciens.append((m, attr, getattr(m, attr)))
        setattr(m, attr, ast.literal_eval(val.strip()))
    return anciens


def retablir(anciens):
    for m, attr, v in reversed(anciens):
        setattr(m, attr, v)
