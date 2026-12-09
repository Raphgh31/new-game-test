"""Génère toutes les ressources du Hameau des Ronces pour Godot (apercu-jeu/monde/).

    cd art/decor/outils && python3 generer.py                # tout
    python3 generer.py --salles 17,18                         # seulement ces salles (fonds et données)
    python3 generer.py --decor                                # seulement les dessins partagés et les tuiles

Sorties (ne jamais les retoucher à la main : changer le générateur et relancer) :
  monde/images/tuiles/<matériau>.png, monde/images/tuiles/tuiles.json
  monde/images/decor/<nom>.png, monde/images/decor/catalogue.json
  monde/hameau/fonds/salle_XX_<plan>.png, monde/hameau/salles/salle_XX.json, monde/hameau/region.json
Puis, dans Godot : godot --headless --path apercu-jeu --script ../outils/construire_region.gd
"""
import argparse
import json
import os
import sys
import time

import numpy as np

import toile as T
import flore as F
import pierres as P
import habitat as Hb
import tuiles as TU
import fonds as FD
import region as RG
from palette_decor import SECTEURS

ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.normpath(os.path.join(ICI, "..", "..", ".."))
MONDE = os.path.join(RACINE, "apercu-jeu", "monde")
PAD = 3                      # marge transparente autour de chaque image (les ondulations des shaders)


def _dossier(*p):
    d = os.path.join(MONDE, *p)
    os.makedirs(d, exist_ok=True)
    return d


# --- Dessins partagés ------------------------------------------------------------------------------------------
CATALOGUE = {}


def _enreg(nom, images, ancre, anim="", **extra):
    """images : une image ou une liste (animation, en bande horizontale). Ajoute une marge PAD."""
    if not isinstance(images, list):
        images = [images]
    h = max(i.shape[0] for i in images) + 2 * PAD
    w = max(i.shape[1] for i in images) + 2 * PAD
    bande = T.toile(w * len(images), h)
    for k, im in enumerate(images):
        bande[PAD:PAD + im.shape[0], k * w + PAD:k * w + PAD + im.shape[1]] = im
    T.enregistrer(bande, os.path.join(_dossier("images", "decor"), nom + ".png"))
    CATALOGUE[nom] = dict(fichier="res://monde/images/decor/%s.png" % nom, l=w, h=h, images=len(images),
                          ancre=[int(ancre[0]) + PAD, int(ancre[1]) + PAD], anim=anim, **extra)


def dessins():
    t0 = time.time()
    # arbres-parapluies : grands (plan jouable), moyens, petits ; deux dorés (foyer, verger)
    for i, (h, l) in enumerate([(430, 240), (500, 270), (380, 210), (470, 250), (540, 290), (400, 220)]):
        img, a = F.parapluie(100 + i, h, l)
        _enreg("parapluie_g%d" % (i + 1), img, a, "balance", amplitude=2.0)
    for i, (h, l) in enumerate([(300, 180), (270, 160), (330, 190), (250, 150)]):
        img, a = F.parapluie(120 + i, h, l)
        _enreg("parapluie_m%d" % (i + 1), img, a, "balance", amplitude=1.5)
    for i, (h, l) in enumerate([(190, 110), (160, 100), (210, 120)]):
        img, a = F.parapluie(140 + i, h, l, etages=2)
        _enreg("parapluie_p%d" % (i + 1), img, a, "balance", amplitude=1.0)
    for i, (h, l) in enumerate([(360, 220), (300, 190)]):
        img, a = F.parapluie(150 + i, h, l, feuille="feuille_or")
        _enreg("parapluie_or%d" % (i + 1), img, a, "balance", amplitude=1.5)
    for l in (120, 180, 260):
        img, a = F.ombre_ronde(l)
        _enreg("ombre_%d" % l, img, a)
    # arbres de verre (la sève à part, animée)
    for i, (h, sv) in enumerate([(300, "seve_or"), (240, "seve_or"), (320, "seve_mauve"), (210, "seve_mauve")]):
        img, seve, a = F.verre(200 + i, h, sv)
        _enreg("verre_%d" % (i + 1), img, a, "")
        _enreg("verre_%d_seve" % (i + 1), seve, a, "seve")
    # arbres-racines
    for i, (l, h, s) in enumerate([(380, 460, 0.0), (320, 400, 0.0), (460, 540, 0.0), (280, 340, 0.0), (520, 620, -0.12), (420, 560, -0.12)]):
        img, a = F.arbre_racines(300 + i, l, h, sombre=s)
        _enreg("racines_%d" % (i + 1), img, a, "")
    for i, (l, h) in enumerate([(300, 200), (360, 240)]):
        img, a = F.arbre_racines(320 + i, l, h, haut_racines=0.75, cime=False)
        _enreg("arche_racines_%d" % (i + 1), img, a, "")
    # arbres à lanternes, fruitiers et leurs capsules (posées à part, en pendule)
    for i, (h, l) in enumerate([(250, 220), (210, 190), (290, 240)]):
        img, att, a = F.arbre_lanternes(400 + i, h, l)
        _enreg("lanternes_%d" % (i + 1), img, a, "balance", amplitude=1.0,
               capsules=[[int(x) + PAD, int(y) + PAD] for (x, y) in att])
    for i, (h, l) in enumerate([(230, 230), (200, 200), (260, 250)]):
        img, att, a = F.fruitier(420 + i, h, l)
        _enreg("fruitier_%d" % (i + 1), img, a, "balance", amplitude=1.0,
               capsules=[[int(x) + PAD, int(y) + PAD] for (x, y) in att])
    for i in range(6):
        img, a = F.capsule(500 + i, mure=True, taille=1.0 + (i % 3) * 0.2)
        _enreg("capsule_m%d" % (i + 1), img, a, "pendule")
    for i in range(3):
        img, a = F.capsule(510 + i, mure=False, taille=0.9)
        _enreg("capsule_v%d" % (i + 1), img, a, "pendule")
    for i in range(6):
        img, a = F.capsule(520 + i, mure=True, taille=1.0 + (i % 2) * 0.3, fruit=True)
        _enreg("fruit_%d" % (i + 1), img, a, "pendule")
    # petite flore
    for i, (n, h) in enumerate([(4, 60), (3, 48), (5, 72), (3, 40)]):
        imgs, a = F.clochettes(600 + i, n, h, sens=1 if i % 2 == 0 else -1)
        _enreg("clochettes_%d" % (i + 1), imgs, a, "balance", amplitude=1.0)
    for i, (l, hh, rp) in enumerate([(70, 14, "voile"), (56, 12, "voile"), (84, 16, "voile"), (60, 12, "mauve"), (48, 10, "mauve"), (64, 13, "sauge")]):
        img, a = F.voile(700 + i, l, hh, rp)
        _enreg("voile_%d" % (i + 1), img, a, "vague", amplitude=2.0)
    for i, d in enumerate([0.15, 0.45, 0.75, 1.0]):
        img, a = F.touffe_vrilles(800 + i, 4 + i % 2, 34 + i * 4, d)
        _enreg("vrilles_%d" % (i + 1), img, a, "balance", amplitude=0.6)
    imgs = [F.vrille(810, 40, d / 4)[0] for d in range(5)]
    _enreg("vrille_deploiement", imgs, F.vrille(810, 40, 0)[1], "")
    for i, r in enumerate([7, 9]):
        imgs, a = F.souffle(820 + i, r)
        _enreg("souffle_%d" % (i + 1), imgs, a, "")
    for L in (48, 64, 80):
        imgs, a = F.feuille_pont(L)
        _enreg("feuille_pont_%d" % L, imgs, a, "")
    imgs, a = F.bulbe(830)
    _enreg("bulbe", imgs, a, "")
    img, a = F.halo(12)
    _enreg("halo_bulbe", img, a, "")
    img, a = F.halo(18, (255, 214, 150))
    _enreg("halo_chaud", img, a, "")
    img, a = F.halo(10, (178, 159, 187))
    _enreg("halo_mauve", img, a, "")
    for i, (l, h) in enumerate([(40, 80), (48, 64), (64, 96)]):
        imgs, a = F.lianes(840 + i, l, h)
        _enreg("lianes_%d" % (i + 1), imgs, a, "")
    for i in range(6):
        img, a = F.herbes(850 + i, 20 + i * 4, 9 + i % 3 * 3, ["sauge", "feuille", "mousse"][i % 3], fleurs=i % 3)
        _enreg("herbes_%d" % (i + 1), img, a, "balance", amplitude=0.5)
    for i in range(3):
        img, a = F.roseaux(860 + i, 6 + i * 2, 44 + i * 10)
        _enreg("roseaux_%d" % (i + 1), img, a, "balance", amplitude=1.0)
    for i in range(3):
        img, a = F.champignons(870 + i, 3 + i)
        _enreg("champignons_%d" % (i + 1), img, a, "")
    for i in range(2):
        img, a = F.champignons(875 + i, 4, lueur=True)
        _enreg("champignons_lueur_%d" % (i + 1), img, a, "")
    # pierres
    for i, (w, h, rp) in enumerate([(50, 30, "os"), (34, 20, "os"), (70, 40, "os"), (40, 24, "pierre_bleue"), (60, 34, "pierre_bleue"), (24, 14, "os")]):
        img, a = P.rocher(900 + i, w, h, rp)
        _enreg("rocher_%d" % (i + 1), img, a, "")
    for i, (h, c, e, s) in enumerate([(180, 0.4, 20, 1), (140, 0.3, 16, -1), (230, 0.45, 24, 1), (120, 0.5, 14, -1), (260, 0.35, 26, -1), (160, 0.25, 18, 1)]):
        img, a = P.cote(910 + i, h, c, e, sens=s)
        _enreg("cote_%d" % (i + 1), img, a, "")
    for i, (l, h, n) in enumerate([(220, 150, 2), (300, 180, 3), (160, 110, 1)]):
        img, a = P.mur_courbe(920 + i, l, h, n)
        _enreg("mur_%d" % (i + 1), img, a, "")
    for i, l in enumerate((40, 56, 30)):
        img, a = P.dalle(930 + i, l)
        _enreg("dalle_%d" % (i + 1), img, a, "")
    for i in range(3):
        img, a = P.galet(940 + i, 7 + i * 2, 5 + i)
        _enreg("galet_%d" % (i + 1), img, a, "")
    img, a = P.arche(950, 560, 440)
    _enreg("arche", img, a, "")
    img, a = P.tour(960, 180, 290)
    _enreg("tour", img, a, "")
    img, a = P.mecanisme(970, 64)
    _enreg("mecanisme", img, a, "rotation")
    # habitat
    for i, (l, h) in enumerate([(70, 90), (56, 70), (84, 110), (46, 58)]):
        img, a = Hb.coque(1000 + i, l, h)
        _enreg("coque_%d" % (i + 1), img, a, "pendule")
    for i, (l, h) in enumerate([(80, 96), (64, 76)]):
        img, a = Hb.coque(1010 + i, l, h, suspendue=False)
        _enreg("coque_sol_%d" % (i + 1), img, a, "")
    for i, (l, h, lu) in enumerate([(160, 110, True), (130, 90, False), (200, 140, True)]):
        img, a = Hb.nid_racines(1020 + i, l, h, lueur=lu)
        _enreg("nid_%d" % (i + 1), img, a, "")
    for i, (l, h, lu) in enumerate([(150, 300, True), (120, 260, False)]):
        img, a = Hb.tronc_creux(1030 + i, l, h, lueur=lu)
        _enreg("tronc_creux_%d" % (i + 1), img, a, "")
    img, a = Hb.grand_arbre_heros(7, 520, 640)
    _enreg("arbre_heros", img, a, "")
    for nom, (img, a) in {"lit": Hb.lit_cosse(1), "table": Hb.table_champignon(2), "etagere_1": Hb.etagere(3),
                          "etagere_2": Hb.etagere(4), "support_ombrelle": Hb.support_ombrelle(), "jarres_1": Hb.jarres(5),
                          "jarres_2": Hb.jarres(6, 2), "caisse_1": Hb.caisse_graines(7), "caisse_2": Hb.caisse_graines(8),
                          "outil_1": Hb.outil(0), "outil_2": Hb.outil(1), "banc": Hb.banc_rondin(9),
                          "potager_1": Hb.carre_potager(10, 120), "potager_2": Hb.carre_potager(11, 90),
                          "dessin": Hb.dessin_mural(12)}.items():
        _enreg(nom, img, a, "")
    # particules (minuscules) et textures de lumière
    _enreg("p_graine", F.graine_volante(), (2, 2))
    for nom, couleur, taille in (("p_pollen", (232, 217, 166), 1), ("p_spore", (178, 159, 187), 1), ("p_goutte", (210, 228, 222), 1),
                                 ("p_poussiere", (183, 165, 139), 1), ("p_lueur", (221, 231, 162), 2)):
        img = T.toile(taille + 1, taille + 1)
        img[:taille, :taille, :3] = couleur
        img[:taille, :taille, 3] = 255
        _enreg(nom, img, (0, 0))
    for nom, paliers in (("lumiere_douce", False), ("lumiere_paliers", True)):
        r = 64
        img = T.toile(2 * r, 2 * r)
        yy, xx = np.mgrid[0:2 * r, 0:2 * r]
        d = np.sqrt((xx - r + 0.5) ** 2 + (yy - r + 0.5) ** 2) / r
        v = np.clip(1 - d, 0, 1) ** 1.6
        if paliers:
            seuil = np.tile(T.BAYER4, (r // 2, r // 2))
            v = np.floor(v * 4 + seuil * 0.999) / 4      # quatre paliers tramés : une lumière « pixel »
        img[..., :3] = 255
        img[..., 3] = (np.clip(v, 0, 1) * 255).astype(np.uint8)
        T.enregistrer(img, os.path.join(_dossier("images", "decor"), nom + ".png"))
        CATALOGUE[nom] = dict(fichier="res://monde/images/decor/%s.png" % nom, l=2 * r, h=2 * r, images=1, ancre=[r, r], anim="")
    # nappe de brume : une bande de bruit doux qui se répète sans raccord (période 256)
    bru = T.bruit(256, 48, 22, 1234, periodique=True, octaves=2)
    yy = np.arange(48)[:, None]
    prof = np.clip(1 - np.abs(yy - 30) / 22, 0, 1) * bru
    img = T.toile(256, 48)
    img[..., :3] = 255
    seuil = np.tile(T.BAYER4, (12, 64))
    img[..., 3] = (np.floor(prof * 4 + seuil * 0.999) / 4 * 255).astype(np.uint8)
    T.enregistrer(img, os.path.join(_dossier("images", "decor"), "brume.png"))
    CATALOGUE["brume"] = dict(fichier="res://monde/images/decor/brume.png", l=256, h=48, images=1, ancre=[0, 30], anim="")
    # rayon de lumière (salle 24, bois profond) : un fuseau oblique tramé, à mélanger en addition
    w, h = 120, 420
    img = T.toile(w, h)
    yy, xx = np.mgrid[0:h, 0:w]
    centre = 30 + yy * 0.18
    d = np.abs(xx - centre) / (14 + yy * 0.05)
    v = np.clip(1 - d, 0, 1) * np.clip(1 - yy / h, 0, 1) ** 0.6
    seuil = np.tile(T.BAYER4, (h // 4 + 1, w // 4 + 1))[:h, :w]
    v = np.floor(v * 3 + seuil * 0.999) / 3
    img[..., :3] = (255, 236, 196)
    img[..., 3] = (v * 70).astype(np.uint8)
    T.enregistrer(img, os.path.join(_dossier("images", "decor"), "rayon.png"))
    CATALOGUE["rayon"] = dict(fichier="res://monde/images/decor/rayon.png", l=w, h=h, images=1, ancre=[30, 0], anim="")
    with open(os.path.join(_dossier("images", "decor"), "catalogue.json"), "w", encoding="utf-8") as f:
        json.dump(CATALOGUE, f, ensure_ascii=False, indent=1, sort_keys=True)
    print("dessins : %d en %.0f s" % (len(CATALOGUE), time.time() - t0))


def tuiles():
    desc = None
    for mat in TU.MATERIAUX:
        img, desc = TU.atlas(mat)
        T.enregistrer(img, os.path.join(_dossier("images", "tuiles"), mat + ".png"))
    with open(os.path.join(_dossier("images", "tuiles"), "tuiles.json"), "w", encoding="utf-8") as f:
        json.dump(desc, f, ensure_ascii=False, indent=1)
    print("tuiles : %d matériaux" % len(TU.MATERIAUX))


# --- Salles ---------------------------------------------------------------------------------------------------
def salles(choix=None):
    import salles as SL
    dfonds = _dossier("hameau", "fonds")
    dsalles = _dossier("hameau", "salles")
    problemes = []
    nb_souvenirs = 0
    for sid in sorted(RG.SALLES):
        if choix and sid not in choix:
            continue
        t0 = time.time()
        s = RG.Salle(sid)
        getattr(SL, "s" + sid)(s)
        problemes += s.verifier_sorties()
        nb_souvenirs += len(s.souvenirs)
        L, H = s.w * 16, s.h * 16
        g = int(sid) * 101
        plans = {}
        if s.interieur or s.fond.get("mur"):
            mur, marge = FD.mur_interieur(L, H, s.fond.get("mur", "bois"), g, s.fond.get("ouvertures", ()))
            T.enregistrer(mur, os.path.join(dfonds, "salle_%s_mur.png" % sid))
            plans["mur"] = dict(fichier="res://monde/hameau/fonds/salle_%s_mur.png" % sid, decalage=[-marge, -20],
                                echelle=[0.92, 0.92])
        # une salle plus étroite que l'écran (caméra centrée) : les plans sont dessinés pour 960 px et décalés
        Lp = max(L, 960)
        cx = -(960 - L) // 2 if L < 960 else 0

        def _dec(p):
            return [int(round(cx * FD.ECHELLES[p][0])), 0]
        if not s.interieur:
            rec = FD.RECETTES.get(s.fond.get("recette", s.secteur), FD.RECETTES["lisiere"])
            sect_ciel = s.fond.get("ciel", s.secteur)
            img = FD.ciel(Lp, H, sect_ciel, g)
            T.enregistrer(img, os.path.join(dfonds, "salle_%s_p0.png" % sid))
            plans["p0"] = dict(fichier="res://monde/hameau/fonds/salle_%s_p0.png" % sid, echelle=list(FD.ECHELLES["p0"]),
                               decalage=_dec("p0"))
            for p in ("p1", "p2", "p3"):
                if p in s.fond.get("sans", ()):
                    continue
                img = FD.plan(p, Lp, H, s.secteur, g + int(p[1]), s.fond.get(p, rec[p]), s.fond.get("reperes_" + p, ()))
                T.enregistrer(img, os.path.join(dfonds, "salle_%s_%s.png" % (sid, p)))
                plans[p] = dict(fichier="res://monde/hameau/fonds/salle_%s_%s.png" % (sid, p), echelle=list(FD.ECHELLES[p]),
                                decalage=_dec(p))
        if s.fond.get("premier_plan", 0.8) > 0:
            img = FD.premier_plan(Lp, H, "interieur" if s.interieur else s.secteur, g + 9, s.fond.get("premier_plan", 0.8))
            T.enregistrer(img, os.path.join(dfonds, "salle_%s_p5.png" % sid))
            plans["p5"] = dict(fichier="res://monde/hameau/fonds/salle_%s_p5.png" % sid, echelle=list(FD.ECHELLES["p5"]),
                               decalage=_dec("p5"))
        cfg = SECTEURS["interieur" if s.interieur else s.secteur]
        donnees = dict(id=sid, nom=s.nom, secteur=s.secteur, materiau=s.materiau, interieur=s.interieur,
                       largeur=L, hauteur=H, origine=[s.org[0] * 16, s.org[1] * 16] if s.org else None,
                       grille=s.texte_grille(), decors=s.decors, plantes=s.plantes, eaux=s.eaux, cascades=s.cascades,
                       lumieres=s.lumieres, observables=s.observables, souvenirs=s.souvenirs, portes=s.portes,
                       arrivees={k: list(v) for k, v in s.arrivees.items()}, brumes=s.brumes, particules=s.particules,
                       plans=plans, ambiance=s.ambiance or cfg["ambiance"], brume_couleur=cfg["brume"],
                       habillage=s.habillage, pendants=s.pendants,
                       sorties=[dict(cote=c, debut=d * 16, fin=f * 16, vers=a) for (c, d, f, a) in RG.sorties_de(sid)])
        with open(os.path.join(dsalles, "salle_%s.json" % sid), "w", encoding="utf-8") as f:
            json.dump(donnees, f, ensure_ascii=False, indent=1)
        print("salle %s (%s) : %.1f s" % (sid, s.nom, time.time() - t0))
    for p in problemes:
        print("ATTENTION", p)
    if choix:          # une partie seulement : on garde le compte des souvenirs de la dernière génération complète
        try:
            with open(os.path.join(_dossier("hameau"), "region.json"), encoding="utf-8") as f:
                ancien = json.load(f)
            nb_souvenirs = ancien.get("souvenirs", nb_souvenirs) if len(choix) < len(RG.SALLES) else nb_souvenirs
        except FileNotFoundError:
            pass
    reg = dict(nom="Le Hameau des Ronces", depart=["01", "depart"], souvenirs=nb_souvenirs,
               salles={sid: dict(nom=v[0], secteur=v[1], largeur=v[3] * 16, hauteur=v[4] * 16,
                                 origine=[v[5][0] * 16, v[5][1] * 16] if v[5] else None,
                                 parent=RG.INTERIEURS.get(sid)) for sid, v in RG.SALLES.items()},
               jonctions=[dict(a=a, b=b, type=t, debut=d * 16, fin=f * 16) for (a, b, t, d, f) in RG.JONCTIONS])
    with open(os.path.join(_dossier("hameau"), "region.json"), "w", encoding="utf-8") as f:
        json.dump(reg, f, ensure_ascii=False, indent=1)
    return problemes


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--salles", default="")
    ap.add_argument("--decor", action="store_true")
    a = ap.parse_args()
    RG.verifier_disposition()
    if a.decor or not a.salles:
        tuiles()
        dessins()
    if not a.decor:
        pb = salles(set(a.salles.split(",")) if a.salles else None)
        sys.exit(1 if pb else 0)
