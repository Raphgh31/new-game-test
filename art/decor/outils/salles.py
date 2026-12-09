"""Le Hameau des Ronces : les 30 salles, une fonction par salle (s01 … s30).

Chaque fonction reçoit une salle vide (region.Salle : grille de tuiles en air) et la remplit : terrain, décor,
plantes, eaux, lumières, choses à observer, souvenirs, portes. Les coordonnées sont en tuiles de 16 px (fractions
permises), y vers le bas ; l'ancre d'un dessin (le pied, en général) est posée au point donné.

Repères utiles : sauts du héros ≈ 5 tuiles de haut, 7 en longueur en marchant, 13 en courant (plus la ruée) ;
un seul saut mural avant de retoucher le sol. Les sorties sont creusées par s.ouvrir_sorties() ; le sol sous une
sortie latérale est à la rangée de fin de la jonction (region.sorties_de).

Grille : « # » plein, « . » air, « = » plateforme traversable, « a b c d » pentes douces (s.pente).
"""
import random

TUILE = 16

# --- Aides ----------------------------------------------------------------------------------------------------


def _r(s):
    return random.Random(int(s.id) * 7919 + 3)


def surface(s, x, y0=0, plein=False):
    """Première rangée non vide de la colonne x à partir de y0 (le dessus du sol). plein : ignore les
    plateformes traversables (pour enraciner un arbre dans le vrai sol)."""
    x = max(0, min(s.w - 1, int(x)))
    y = max(0, int(y0))
    while y < s.h and s.grille[y][x] != ".":          # un plafond au départ : on passe dessous
        y += 1
    for y in range(y, s.h):
        c = s.grille[y][x]
        if c == "." or (plein and c == "="):
            continue
        return y + (0.5 if c in "ad" else 0.0)
    return s.h


def poser(s, nom, x, y0=0, plan="fond", miroir=None, enfonce=0.25, r=None, plein=False, **o):
    """Un dessin posé sur le sol, sous la colonne x (cherché à partir de la rangée y0). Rien si pas de sol."""
    if miroir is None:
        miroir = (r or _r(s)).random() < 0.5
    y = surface(s, x, y0, plein)
    if y >= s.h:
        return
    s.d(nom, x, y + enfonce, plan, miroir, **o)


def semer(s, r, noms, x0, x1, pas=(3, 6), plan="sol", y0=0, proba=1.0, enfonce=0.2, eviter=(), plein=False):
    """Des dessins choisis au hasard, posés le long du sol entre x0 et x1."""
    x = x0 + r.uniform(0, pas[0])
    while x < x1:
        if r.random() < proba and not any(a <= x <= b for a, b in eviter):
            poser(s, r.choice(noms), x, y0, plan, r.random() < 0.5, enfonce, r, plein)
        x += r.uniform(*pas)


HERBES = ["herbes_%d" % i for i in range(1, 7)]
PETITES = ["herbes_1", "herbes_2", "herbes_4"]
ROCHERS = ["rocher_%d" % i for i in range(1, 7)]
PARAPLUIES_G = ["parapluie_g%d" % i for i in range(1, 7)]
PARAPLUIES_M = ["parapluie_m%d" % i for i in range(1, 5)]
PARAPLUIES_P = ["parapluie_p%d" % i for i in range(1, 4)]
VERRES = ["verre_%d" % i for i in range(1, 5)]
RACINES = ["racines_%d" % i for i in range(1, 7)]
VRILLES = ["vrilles_%d" % i for i in range(1, 5)]
VOILES = ["voile_%d" % i for i in range(1, 7)]
CHAMPIS = ["champignons_1", "champignons_2", "champignons_3"]
LUEURS = ["champignons_lueur_1", "champignons_lueur_2"]
COTES = ["cote_%d" % i for i in range(1, 7)]
ROSEAUX = ["roseaux_1", "roseaux_2", "roseaux_3"]
COQUES = ["coque_%d" % i for i in range(1, 5)]

CHAUD = "#ffd9a0"
DORE = "#ffe7b0"
FROID = "#cfe6e8"
MAUVE = "#e2c9ef"
VERT = "#d8efb8"


def sol_plat(s, y, x0=0, x1=None):
    s.sol(x0, s.w if x1 is None else x1, y)


def herbe_continue(s, r, x0=0, x1=None, densite=1.0, y0=0, devant=0.12):
    """L'herbe animée qui borde les sols (plan « sol », devant le terrain) ; quelques touffes au premier plan."""
    x1 = s.w if x1 is None else x1
    semer(s, r, HERBES, x0, x1, (2.2 / densite, 4.5 / densite), "sol", y0)
    if devant:
        semer(s, r, PETITES, x0, x1, (14, 26), "devant", y0, proba=devant * 4)


# --- 17 · La clairière du héros (salle de référence) ----------------------------------------------------------
def s17(s):
    """Un lieu intime dans un espace ouvert : le grand arbre-maison au centre, son potager, un banc, des chemins sur
    plusieurs niveaux dans la cime. Entrées à gauche (16) et à droite (19) au sol (rangée 40) ; porte vers 18."""
    r = _r(s)
    # terrain : on monte doucement vers le pied de l'arbre, une butte large, on redescend
    s.profil([(0, 40), (14, 39), (18, 38), (56, 39), (62, 40)])
    s.pente(12, 39, 1, 1)
    s.pente(16, 38, 1, 1)
    s.pente(55, 38, -1, 1)
    s.pente(61, 39, -1, 1)
    # à gauche, un éperon de racine où l'on grimpe (un autre chemin vers les branches)
    s.plateforme(9, 13, 36)
    s.plateforme(3, 9, 31)
    s.plateforme(12, 17, 27)
    # la cime : des branches praticables (plateformes traversables) qui montent en spirale autour de l'arbre
    s.plateforme(22, 29, 33)
    s.plateforme(31, 37, 29)
    s.plateforme(41, 49, 29)
    s.plateforme(44, 50, 24)
    s.plateforme(36, 42, 20)
    s.plateforme(27, 33, 17)
    s.plateforme(17, 24, 13)              # la plus haute branche : un souvenir
    # à droite, un bosquet de lanternes sur une petite terrasse de racines
    s.plateforme(62, 66, 36)
    s.bloc(66, 33, 75, 34)
    s.plateforme(67, 72, 28)
    s.ouvrir_sorties()

    # décor lointain : la lisière de la clairière (arbres dorés, parapluies), en arrière
    poser(s, "parapluie_or1", 3, 0, "loin", False, r=r)
    poser(s, "parapluie_g4", 14, 0, "loin", True, r=r, teinte="#d9d8c6")
    poser(s, "parapluie_or2", 63, 0, "loin", True, r=r)
    poser(s, "parapluie_g2", 72, 0, "loin", False, r=r, teinte="#d9d8c6")
    # l'arbre du héros, et sa grande ombre au sol
    s.d("ombre_260", 34.5, 38.15, "fond")
    s.d("arbre_heros", 34.5, 38.3, "fond")
    # autour de la maison : potager, banc, outils, l'ombrelle du père rangée sous l'auvent
    s.d("potager_1", 47, 38.3, "fond")
    s.d("potager_2", 53.2, 38.7, "fond")
    s.d("outil_1", 50.6, 38.25, "fond")
    s.d("banc", 22.5, 38.25, "fond")
    s.d("jarres_1", 26.3, 38.25, "fond")
    s.d("caisse_1", 42.2, 38.25, "fond", True)
    s.d("fruitier_2", 9, 40.25, "fond", False)
    s.d("lanternes_1", 70, 33.25, "fond", True)
    s.d("lanternes_2", 58.5, 39.75, "fond", False, capsules=True)
    # plantes basses, herbe, petites vies
    herbe_continue(s, r, 0, 75, 1.2, y0=34)
    semer(s, r, ["champignons_2", "champignons_3"], 2, 14, (6, 9), "sol", 34, 0.6)
    semer(s, r, VRILLES, 60, 74, (7, 10), "sol", 34)
    # plantes vivantes : clochettes près du potager, souffles au bord du chemin, bulbes le long de la montée
    s.p("clochettes", 56, 39.15, nom="clochettes_2", miroir=True)
    s.p("clochettes", 44.5, 38.15, nom="clochettes_4")
    s.p("souffle", 6, 40.1)
    s.p("souffle", 15.5, 39.1, nom="souffle_2")
    for i, (x, y) in enumerate([(5.5, 31), (14, 27), (25, 33), (34, 29), (46, 29), (39, 20), (30, 17)]):
        s.p("bulbe", x, y, chaine="cime", ordre=i)
    # coques suspendues aux branches (de vieux nids)
    s.d("coque_4", 47.5, 24.2, "fond")
    s.d("coque_2", 18, 13.2, "fond", True)
    # lumières : l'entrée chaude, la lucarne allumée, les lanternes
    s.lumiere(34.1, 35.5, 96, CHAUD, 0.75)
    s.lumiere(36.6, 27.3, 48, CHAUD, 0.5)
    s.lumiere(70, 27, 110, DORE, 0.45)
    s.lumiere(58.5, 34, 90, DORE, 0.4)
    # la porte de la maison
    s.porte(34.1, 38, "18", "entree", 3)
    s.arrivee("porte_18", 34.1, 38)
    s.arrivee("depart", 20, 38)
    # à regarder, à ramasser
    s.observer(47, 38, "Le potager. Les rangs sont tirés au cordeau, comme on le lui a appris ; "
                       "les feuilles se tournent toutes vers la porte.")
    s.observer(22.5, 38, "Un banc taillé dans un rondin. Deux places. "
                         "On ne s'assied qu'à une seule, l'autre garde la poussière.")
    s.souvenir(20.5, 13, "branche", "Tout en haut, une encoche dans l'écorce, à hauteur d'enfant. "
                                    "Puis une autre, plus haut. Puis plus rien.")
    # air : pollen doré, quelques lueurs autour de la maison, brume basse
    s.particules_("pollen", 0, 4, 75, 40)
    s.particules_("lueur", 24, 26, 48, 38, n=10)
    s.brume(41, alpha=0.16)
    s.brume(33, 0, 75, alpha=0.08)
    s.fond = dict(reperes_p2=(("arbre_heros", 0.5, 0.55),), premier_plan=0.7)


# --- 18 · L'intérieur du foyer --------------------------------------------------------------------------------
def s18(s):
    """L'intérieur du grand arbre : une pièce ronde sur deux niveaux, le lit dans la soupente, la table, les
    étagères de jarres, le support de l'ombrelle (vide), un dessin au mur."""
    r = _r(s)
    s.murs(True, True, True, 2)
    s.sol(0, s.w, 30)
    s.plafond(0, s.w, 4)
    # la paroi s'arrondit : coins remplis
    s.bloc(2, 4, 6, 8)
    s.bloc(44, 4, 48, 8)
    s.bloc(2, 26, 4, 30)
    s.bloc(46, 26, 48, 30)
    # la soupente : on y monte par des marches de racines
    s.plateforme(4, 18, 20)
    s.plateforme(19, 24, 23)
    s.plateforme(24, 29, 26)
    s.plateforme(31, 36, 26)
    s.plateforme(37, 46, 22)
    s.d("lit", 10.5, 20.1, "fond")
    s.d("etagere_1", 41, 22.15, "fond")
    s.d("table", 18, 30.15, "fond")
    s.d("jarres_2", 13, 30.15, "fond")
    s.d("caisse_2", 31, 30.15, "fond", True)
    s.d("support_ombrelle", 36.5, 30.15, "fond")
    s.d("etagere_2", 7, 30.15, "fond")
    s.d("outil_2", 42, 30.15, "fond")
    s.d("dessin", 27, 22, "fond")
    s.d("champignons_lueur_1", 44.5, 22.1, "sol", halo="halo_chaud", halo_dy=-6, halo_alpha=0.5)
    s.d("champignons_lueur_2", 4.5, 30.1, "sol", True)
    s.porte(25, 30, "17", "porte_18", 3)
    s.arrivee("entree", 25, 30)
    s.lumiere(25, 26, 120, CHAUD, 0.6)
    s.lumiere(10, 17, 70, CHAUD, 0.4)
    s.lumiere(41, 19, 60, DORE, 0.35)
    s.observer(36.5, 30, "Le support de l'ombrelle. Le crochet est poli par l'usage. "
                         "Il est vide : l'ombrelle ne quitte plus son épaule.")
    s.observer(27, 30, "Un dessin à la craie d'écorce : deux silhouettes, une grande et une petite, "
                       "sous un même cercle. La grande n'a pas de visage ; on l'a effacée, ou jamais finie.")
    s.souvenir(39, 22, "jarre", "Au fond d'une jarre, des graines triées par couleur. "
                                "Une écriture serrée sur l'étiquette : « pour plus tard ».")
    s.particules_("poussiere", 4, 6, 46, 29, n=24)
    s.habillage = 0.2
    s.pendants = 0.25
    s.fond = dict(mur="bois", ouvertures=((25 * 16, 9 * 16, 22, 16),), premier_plan=0.4)


# --- Peuplement par secteur -----------------------------------------------------------------------------------
# loin : grands arbres en retrait (plan de jeu, derrière le décor « fond ») ; fond : végétation moyenne et
# architecture ; sol : petites plantes posées sur les sols (devant le terrain, derrière le héros)
SECT = {
    "lisiere": dict(loin=PARAPLUIES_G + PARAPLUIES_M, fond=PARAPLUIES_M + PARAPLUIES_P + ["fruitier_3"],
                    sol=VRILLES + ROCHERS[:4] + CHAMPIS),
    "bassin": dict(loin=VERRES + PARAPLUIES_G[:3], fond=VERRES[1:] + PARAPLUIES_P, sol=ROSEAUX + ROCHERS[3:] + ["galet_1", "galet_2"]),
    "pierres": dict(loin=PARAPLUIES_G, fond=COTES + ["mur_1", "mur_3"] + PARAPLUIES_P,
                    sol=ROCHERS + ["dalle_1", "dalle_2", "dalle_3", "galet_3"]),
    "noeud": dict(loin=RACINES, fond=["nid_1", "nid_2", "coque_sol_1", "coque_sol_2", "tronc_creux_2", "lanternes_2"],
                  sol=CHAMPIS + ["jarres_1", "caisse_1"] + VRILLES[:2]),
    "foyer": dict(loin=["parapluie_or1", "parapluie_or2"] + PARAPLUIES_G[:3], fond=["fruitier_1", "fruitier_2", "lanternes_2"] + PARAPLUIES_P,
                  sol=VRILLES + CHAMPIS[:2]),
    "verger": dict(loin=PARAPLUIES_G + ["parapluie_or2"], fond=["fruitier_1", "fruitier_2", "fruitier_3", "lanternes_1", "lanternes_3"],
                   sol=["caisse_2", "jarres_2"] + VRILLES),
    "hauteurs": dict(loin=VERRES + PARAPLUIES_G[3:], fond=VERRES + PARAPLUIES_P, sol=ROCHERS + ["galet_2", "galet_3"]),
    "bois": dict(loin=RACINES, fond=RACINES[:4] + ["tronc_creux_1", "tronc_creux_2"], sol=CHAMPIS + LUEURS + LUEURS),
    "est": dict(loin=PARAPLUIES_G, fond=PARAPLUIES_M + PARAPLUIES_P, sol=ROCHERS + VRILLES),
}


def peupler(s, r, x0=0, x1=None, y0=0, loin=1.0, fond=1.0, sol=1.0, eviter=()):
    c = SECT[s.secteur]
    x1 = s.w if x1 is None else x1
    if loin:
        semer(s, r, c["loin"], x0 + r.uniform(0, 6), x1, (13 / loin, 21 / loin), "loin", y0, enfonce=0.35, eviter=eviter, plein=True)
    if fond:
        semer(s, r, c["fond"], x0 + r.uniform(2, 8), x1, (10 / fond, 17 / fond), "fond", y0, enfonce=0.3, eviter=eviter, plein=True)
    if sol:
        herbe_continue(s, r, x0, x1, sol, y0)
        semer(s, r, c["sol"], x0 + 1, x1, (7 / sol, 13 / sol), "sol", y0, proba=0.75, eviter=eviter)


def interieur(s, ep=2, sol=None, plafond=4):
    """Une pièce fermée : murs, sol, plafond ; coins arrondis."""
    sol = s.h - 4 if sol is None else sol
    s.murs(True, True, True, ep)
    s.sol(0, s.w, sol)
    s.plafond(0, s.w, plafond)
    s.bloc(ep, plafond, ep + 3, plafond + 3)
    s.bloc(s.w - ep - 3, plafond, s.w - ep, plafond + 3)
    s.bloc(ep, sol - 2, ep + 1, sol)
    s.bloc(s.w - ep - 1, sol - 2, s.w - ep, sol)
    s.habillage = 0.25
    s.pendants = 0.3
    return sol


def plafond_ouvert(s, x0, x1, ep=2):
    """Un plafond d'épaisseur ep entre x0 et x1 (sous une salle du dessus)."""
    s.bloc(x0, 0, x1, ep)


# --- 01 · La lisière ------------------------------------------------------------------------------------------
def s01(s):
    """Le départ. La forêt se referme derrière ; devant, la lumière et les premières formes du hameau. Un terrier
    sous une butte de racines (on s'y glisse accroupi) ; des branches pour voir plus loin."""
    r = _r(s)
    s.bloc(0, 0, 3, s.h)
    s.bloc(3, 0, 6, 12)
    s.bloc(3, 12, 4, 20)
    s.profil([(0, 26), (19, 27), (32, 28)])
    s.pente(18, 26, -1, 1)
    s.pente(31, 27, -1, 1)
    # la butte et son terrier (deux tuiles de haut : accroupi)
    s.bloc(38, 24, 50, 28)
    s.vide(38, 26, 48, 28)               # ouvert à gauche (9 décembre : il était muré des deux côtés)
    # les branches
    s.plateforme(20, 25, 22)
    s.plateforme(27, 32, 18)
    s.plateforme(34, 40, 14)
    s.ouvrir_sorties()
    s.arrivee("depart", 7, 26)
    s.d("racines_5", 1, 26.4, "loin")
    s.d("racines_2", 4.5, 26.3, "fond", True)
    s.d("vrilles_4", 4, 26.2, "devant")
    s.d("parapluie_g2", 23, 27.4, "fond")
    s.d("parapluie_m3", 33, 28.3, "fond", True)
    s.d("parapluie_g5", 55, 28.4, "loin")
    s.d("arche_racines_1", 44, 24.3, "fond")
    peupler(s, r, 8, 60, 20, loin=0.7, fond=0.6)
    s.p("souffle", 12, 26.1)
    s.p("souffle", 35, 28.1, nom="souffle_2")
    s.p("clochettes", 28.5, 28.15, nom="clochettes_1")
    s.d("champignons_lueur_1", 44, 28.1, "sol", halo="halo_mauve", halo_dy=-6, halo_alpha=0.5)
    s.observer(9, 26, "Derrière, la forêt s'est refermée. Devant, des toits ronds, et une poussière dorée qui "
                      "flotte sans jamais retomber : du pollen.")
    s.observer(37, 14, "D'ici on voit loin : des cimes plates comme des ombrelles, et tout au bout, une lueur "
                       "qui ne ressemble pas au soleil.")
    s.souvenir(44, 28, "terrier", "Sous la butte, un nid de fibres, encore tiède de forme. Quelqu'un dormait là, "
                                  "roulé en boule, il n'y a pas si longtemps.")
    s.lumiere(44, 27, 50, MAUVE, 0.35)
    s.particules_("pollen", 0, 2, 60, 28)
    s.particules_("graine", 0, 0, 60, 20, n=8)
    s.brume(29, alpha=0.18)


# --- 02 · Le sentier des ronces --------------------------------------------------------------------------------
def s02(s):
    """Un sentier entre des buttes hérissées de vrilles. Au milieu, une cuvette percée : on tombe vers le mur
    effondré (06). En haut, un passage visible mais hors d'atteinte pour l'instant."""
    r = _r(s)
    s.profil([(0, 28)])
    # la cuvette (sol mince autour du trou, pour pouvoir remonter depuis 06)
    s.vide(23, 28, 37, 32)
    s.bloc(23, 30, 25, 32)
    s.bloc(35, 30, 37, 32)
    # la butte aux ronces
    s.pente(44, 27, 1, 1)
    s.pente(46, 26, 1, 1)
    s.bloc(48, 26, 56, 28)
    s.pente(57, 26, -1, 1)
    s.pente(59, 27, -1, 1)
    s.plateforme(8, 13, 24)
    s.plateforme(14, 19, 20)
    # le passage du haut : une galerie de racines (on la voit, on n'y monte pas encore)
    s.bloc(40, 8, 75, 10)
    s.ouvrir_sorties()
    s.vide(28, 28, 32, 34)
    peupler(s, r, 0, 75, 12, loin=0.8, fond=0.7, eviter=((22, 38),))
    semer(s, r, VRILLES, 44, 60, (3, 5), "sol", 20)
    semer(s, r, VRILLES[:2], 42, 74, (8, 12), "fond", 4)
    s.d("vrilles_3", 52, 26.2, "devant")
    s.d("arche_racines_2", 64, 28.3, "fond")
    s.d("lianes_2", 60, 10, "fond")
    s.p("souffle", 6, 28.1)
    s.p("souffle", 39, 28.1, nom="souffle_2")
    s.p("bulbe", 16, 20, chaine="sentier", ordre=0)
    s.p("bulbe", 10, 24, chaine="sentier", ordre=1)
    s.observer(52, 26, "Les ronces d'ici n'ont pas d'épines : ce sont des vrilles enroulées sur elles-mêmes, "
                       "qui se déroulent la nuit pour boire la rosée.")
    s.observer(26, 32, "Un trou au fond de la cuvette. De l'air frais en monte, avec une odeur de pierre mouillée.")
    s.souvenir(49, 8, "galerie", "Sur la galerie, une semelle d'écorce taillée à la main. Trop grande pour lui.")
    s.particules_("pollen", 0, 0, 75, 28)
    s.brume(29, alpha=0.18)


# --- 03 · Le bassin des souffles -------------------------------------------------------------------------------
def s03(s):
    """Un bassin peu profond où poussent les souffles. L'eau s'écoule par un trou vers la cascade basse (05).
    Sous les racines de gauche, une cache (on y tombe par une fente cachée derrière les herbes). Une
    ouverture vers la chambre de la source (04)."""
    r = _r(s)
    s.profil([(0, 28), (30, 30), (37, 32), (45, 30), (48, 28), (50, 26)])
    # la cache sous les racines
    s.vide(4, 30, 20, 33)
    s.vide(14, 28, 16, 30)
    s.ouvrir_sorties()
    s.vide(39, 30, 43, 34)
    s.eau(30, 28.4, 37, 30)
    s.eau(45, 28.4, 48, 30)
    s.cascade(37.5, 28.6, 34, 2, devant=False)
    s.cascade(43, 28.6, 34, 2, devant=False)
    s.d("tronc_creux_1", 55, 26.3, "fond")
    s.porte(55, 26, "04", "depuis_03", 3)
    s.arrivee("depuis_04", 55, 26)
    peupler(s, r, 0, 60, 3, loin=0.9, fond=0.6, eviter=((50, 60),))
    semer(s, r, ROSEAUX, 29, 49, (2.5, 4), "devant", 3, proba=0.5)
    s.d("herbes_6", 15, 28.2, "devant")
    s.d("herbes_5", 13.6, 28.2, "devant", True)
    for x in (22, 25.5, 28):
        s.p("souffle", x, 28.1, nom="souffle_2" if x > 24 else "souffle_1")
    s.p("souffle", 49, 28.1, nom="souffle_2")
    s.p("souffle", 10, 33.05)
    s.p("clochettes", 49.5, 26.15, nom="clochettes_3")
    s.d("champignons_lueur_2", 7, 33.1, "sol", halo="halo_mauve", halo_dy=-6, halo_alpha=0.6)
    s.observer(36, 30, "L'eau est si claire qu'on voit les racines boire. Elles ont toutes poussé dans le même "
                       "sens : vers le trou, vers l'ombre.")
    s.souvenir(17, 33, "cache", "Dans la cache, sous les racines, un caillou plat poli par des doigts. "
                                "Quelqu'un l'a gardé longtemps dans sa poche.")
    s.lumiere(10, 31, 60, MAUVE, 0.4)
    s.lumiere(55, 23, 60, FROID, 0.35)
    s.particules_("graine", 20, 4, 50, 28, n=14)
    s.particules_("pollen", 0, 2, 60, 26, n=16)
    s.brume(29, 26, 52, alpha=0.24)


# --- 04 · La chambre de la source ------------------------------------------------------------------------------
def s04(s):
    r = _r(s)
    sol = interieur(s, 2, 30, 4)
    s.sol(0, s.w, 28)
    s.vide(12, 28, 28, 30)
    s.plateforme(4, 9, 23)
    s.plateforme(30, 36, 23)             # 23 et 18 (9 décembre) : à 22 et 17, il manquait 6 px au saut
    s.plateforme(20, 25, 18)
    s.eau(12, 28.3, 28, 30)
    s.d("rayon", 18, 4, "devant", ajout=True, alpha=0.9)
    s.d("verre_4", 33, 28.25, "fond")
    s.d("roseaux_1", 11, 28.2, "sol")
    s.d("roseaux_2", 29, 28.2, "sol", True)
    s.d("champignons_lueur_1", 6, 23.1, "sol", halo="halo_mauve", halo_dy=-6, halo_alpha=0.5)
    s.p("bulbe", 22, 18, chaine="source", ordre=0)
    s.p("bulbe", 33, 23, chaine="source", ordre=1)
    s.p("bulbe", 6, 23, chaine="source", ordre=2)
    s.porte(5, 28, "03", "depuis_04", 3)
    s.arrivee("depuis_03", 5, 28)
    s.observer(20, 28, "La source. L'eau sort du sol sans un bruit, et la lumière du haut tombe exactement "
                       "dessus, comme si on avait percé le toit pour elle.")
    s.souvenir(22.5, 18, "source", "Sur une racine, au-dessus de l'eau, des encoches comptées par cinq. "
                                   "Beaucoup de jours. Puis les encoches s'arrêtent.")
    s.lumiere(20, 20, 140, FROID, 0.55)
    s.particules_("poussiere", 14, 5, 26, 27, n=18)
    s.fond = dict(mur="racines", ouvertures=((20 * 16, 3 * 16, 30, 18),), premier_plan=0.4)


# --- 05 · La cascade basse ------------------------------------------------------------------------------------
def s05(s):
    """La gorge sous le bassin : l'eau du trou tombe en cascade dans une vasque. Derrière la cascade, un
    passage caché mène à une niche. À droite, une gorge ouverte au ciel, des corniches."""
    r = _r(s)
    s.plafond(0, 30, 2)
    s.profil([(0, 42), (4, 43), (13, 42), (26, 40)])
    s.bloc(13, 11, 26, 44)
    s.vide(13, 36, 26, 40)                 # le passage derrière la cascade, jusqu'à la gorge (il butait sur un mur)
    s.vide(19, 31, 25, 40)                 # la niche
    s.vide(4, 42, 13, 43)
    s.sol(4, 13, 43)
    # remonter vers le bassin : corniches de la falaise, puis une marche sous le trou
    for (a, b, y) in [(27, 31, 36), (31, 36, 32), (27, 31, 28), (31, 36, 24), (27, 31, 20), (26, 30, 16)]:
        s.plateforme(a, b, y)
    s.plateforme(14, 18, 6)
    s.plateforme(11, 16, 2)
    # à droite : la gorge, des marches de pierre jusqu'à une corniche haute
    s.bloc(40, 34, 47, 40)
    s.plateforme(36, 40, 37)
    s.plateforme(48, 53, 35)               # 9 décembre : la fosse entre les deux rochers était sans retour
    s.bloc(58, 28, 75, 40)
    s.plateforme(50, 55, 31)
    s.plateforme(62, 68, 24)
    s.plateforme(68, 74, 20)
    s.plateforme(63, 68, 16)
    s.ouvrir_sorties()
    s.eau(4, 41.4, 13, 43)
    s.cascade(9, 0, 41.6, 5, devant=True)
    peupler(s, r, 26, 75, 10, loin=0.9, fond=0.8)
    semer(s, r, ROSEAUX, 2, 13, (3, 4), "sol", 38)
    s.d("verre_2", 2, 42.25, "fond")
    s.d("champignons_lueur_1", 22, 40.1, "sol", halo="halo_mauve", halo_dy=-6, halo_alpha=0.6)
    s.p("souffle", 36, 40.1)
    s.p("souffle", 52, 31.1, nom="souffle_2")
    s.p("clochettes", 64, 24.15, nom="clochettes_1")
    s.observer(6, 42, "La vasque déborde par en dessous : l'eau repart sous la roche, ailleurs, plus bas.")
    s.souvenir(22, 40, "cascade", "Derrière la cascade, une niche sèche. Des marques de griffes très fines "
                                  "sur la pierre, à la hauteur d'une petite main.")
    s.observer(65, 16, "Le vent remonte la gorge et emporte les graines des souffles vers le haut, vers la "
                       "lumière. Aucune ne redescend.")
    s.lumiere(21, 36, 70, MAUVE, 0.45)
    s.lumiere(10, 40, 90, FROID, 0.4)
    s.particules_("goutte", 8, 30, 15, 42, n=20)
    s.particules_("graine", 30, 6, 75, 36, n=16)
    s.brume(42, 0, 26, alpha=0.3)
    s.brume(39, 26, 75, alpha=0.15)


# --- 06 · Le mur effondré -------------------------------------------------------------------------------------
def s06(s):
    """Les restes d'un rempart de plaques courbes, éboulé. On y arrive par le haut (la cuvette de 02) ; au fond
    à droite, une brèche descend vers la cour (07). Les éboulis servent d'escalier."""
    r = _r(s)
    s.plafond(0, s.w, 2)
    s.profil([(0, 30), (40, 32), (53, 30)])
    s.bloc(7, 22, 11, 30)
    s.plateforme(1, 6, 25)               # 9 décembre : derrière le pilier, on ne ressortait plus
    s.bloc(30, 26, 34, 30)
    for (a, b, y) in [(13, 18, 26), (18, 22, 22), (35, 40, 22), (30, 35, 18), (35, 40, 14), (30, 35, 10), (26, 31, 6)]:
        s.plateforme(a, b, y)
    s.plateforme(24, 29, 2)
    s.bloc(40, 30, 41, 32)
    s.bloc(52, 30, 53, 32)
    s.ouvrir_sorties()
    s.d("mur_2", 20, 30.3, "fond")
    s.d("mur_1", 46, 30.3, "loin")
    s.d("cote_3", 3, 30.3, "fond")
    s.d("cote_5", 57, 30.3, "fond", True)
    s.d("dalle_2", 24, 30.2, "sol")
    peupler(s, r, 0, 60, 3, loin=0.7, fond=0.5)
    s.observer(20, 30, "Les plaques du rempart sont courbes, comme des écailles. Elles ne s'emboîtent pas : "
                       "elles se chevauchent, à la manière d'une peau.")
    s.souvenir(37, 14, "rempart", "Coincé entre deux plaques, un fil de fibre tressé de trois couleurs. "
                                  "Le même nœud que celui de sa cape.")
    s.particules_("poussiere", 0, 3, 60, 30, n=20)
    s.brume(31, alpha=0.2)


# --- 07 · La cour des ruines ----------------------------------------------------------------------------------
def s07(s):
    """Une cour pavée entourée de ruines. Une chambre sans toit (08) ; à droite, en haut, une corniche vers la
    cascade (05) ; en bas à droite, une descente vers l'arche aux racines (09)."""
    r = _r(s)
    s.plafond(0, 37, 2)
    s.profil([(0, 28), (56, 32)])
    s.bloc(56, 28, 57, 32)
    s.bloc(64, 8, 75, 13)                 # la corniche haute (vers 05)
    for (a, b, y) in [(14, 19, 25), (19, 24, 21), (24, 29, 17), (19, 24, 13), (24, 29, 9), (27, 32, 6), (22, 27, 2),
                      (48, 53, 24), (53, 58, 20), (58, 63, 16), (61, 65, 12)]:
        s.plateforme(a, b, y)
    s.ouvrir_sorties()
    s.d("tour", 42, 28.3, "fond")
    s.porte(42, 28, "08", "depuis_07", 3)
    s.arrivee("depuis_08", 42, 28)
    s.arrivee("depart", 30, 28)
    s.d("mur_3", 18, 28.3, "fond")
    s.d("cote_1", 6, 28.3, "fond")
    s.d("mur_2", 66, 32.3, "loin")
    s.d("mecanisme", 52, 30, "loin", alpha=0.85)
    for x in range(14, 54, 5):
        s.d("dalle_%d" % (1 + x % 3), x + r.uniform(-1, 1), 28.2, "sol")
    peupler(s, r, 0, 75, 3, loin=0.7, fond=0.4, sol=0.6)
    s.p("bulbe", 16, 25, chaine="cour", ordre=0)
    s.p("bulbe", 21, 21, chaine="cour", ordre=1)
    s.p("bulbe", 26, 17, chaine="cour", ordre=2)
    s.p("bulbe", 29, 9, chaine="cour", ordre=3)
    s.observer(52, 28, "Une grande roue de pierre, à moitié enterrée. Ses dents sont usées d'un seul côté : "
                       "elle a tourné, longtemps, toujours dans le même sens.")
    s.particules_("poussiere", 0, 3, 75, 28, n=18)
    s.particules_("pollen", 37, 0, 75, 32, n=10)
    s.brume(29, alpha=0.16)


# --- 08 · La chambre sans toit --------------------------------------------------------------------------------
def s08(s):
    r = _r(s)
    sol = interieur(s, 2, 30, 0)
    s.vide(8, 0, 42, 3)                   # plus de toit : le ciel
    s.bloc(16, 25, 20, 30)                # piliers de 5 tuiles (9 décembre : à 10 et 14, on restait coincé à l'entrée)
    s.bloc(32, 25, 35, 30)
    for (a, b, y) in [(6, 11, 25), (10, 15, 20), (21, 26, 18), (26, 31, 14), (35, 40, 12), (40, 46, 8)]:
        s.plateforme(a, b, y)
    s.porte(25, 30, "07", "depuis_08", 3)
    s.arrivee("depuis_07", 25, 30)
    s.d("rayon", 24, 0, "devant", ajout=True)
    s.d("cote_2", 8, 30.25, "fond")
    s.d("galet_2", 28, 30.2, "sol")
    s.d("dalle_3", 22, 30.2, "sol")
    semer(s, r, HERBES, 3, 47, (3, 6), "sol", 20)
    s.d("lianes_3", 12, 3, "fond")
    s.observer(18, 25, "Un pilier taillé en spirale. Les marches tournent autour, puis s'arrêtent dans le vide, "
                       "à mi-hauteur. Ce qui était au-dessus est tombé, ou n'a jamais été construit.")
    s.souvenir(43, 8, "toit", "Au bord du mur, là où était le toit, une couronne de pétales séchés, "
                              "pâlis par le soleil. Comme les siens.")
    s.lumiere(25, 10, 150, "#fff1cf", 0.45)
    s.particules_("pollen", 6, 2, 44, 29, n=20)
    s.ambiance = "#f6efe2"
    s.fond = dict(mur="pierre", ouvertures=((25 * 16, 1 * 16, 240, 50),), premier_plan=0.5)


# --- 09 · L'arche aux racines ---------------------------------------------------------------------------------
def s09(s):
    """Une arche monumentale de vertèbres, tenue par les racines qui l'ont envahie. On arrive par le plateau
    de gauche ; on peut monter sur l'arche (un souvenir au sommet)."""
    r = _r(s)
    s.profil([(0, 22), (16, 38)])
    s.bloc(14, 22, 16, 30)
    for (a, b, y) in [(16, 21, 34), (19, 24, 30), (15, 19, 26)]:
        s.plateforme(a, b, y)
    for (a, b, y) in [(28, 33, 34), (33, 38, 30), (28, 34, 26), (35, 40, 22), (40, 46, 18), (47, 52, 22), (51, 56, 27)]:
        s.plateforme(a, b, y)
    s.ouvrir_sorties()
    s.d("arche", 41, 38.3, "fond")
    s.d("arche_racines_2", 8, 22.3, "fond", True)
    peupler(s, r, 0, 60, 6, loin=0.8, fond=0.4, eviter=((26, 56),))
    semer(s, r, HERBES + ROCHERS[:2], 16, 60, (3, 6), "sol", 30)
    s.p("clochettes", 7, 22.15, nom="clochettes_3")
    s.observer(41, 38, "Chaque pierre de l'arche a la forme d'une vertèbre. Les racines les ont trouvées "
                       "une à une, et les tiennent maintenant ensemble mieux que le mortier.")
    s.souvenir(43, 18, "arche", "Au sommet de l'arche, une petite cuvette où l'on a fait du feu. "
                                "Les cendres sont si vieilles qu'elles sont devenues de la terre.")
    s.particules_("pollen", 0, 0, 60, 38)
    s.particules_("graine", 20, 6, 60, 30, n=8)
    s.brume(39, 16, 60, alpha=0.2)


# --- 10 · L'entrée du Nœud ------------------------------------------------------------------------------------
def s10(s):
    """Les premières maisons : des nids de racines tressées, des coques posées au sol. Un fossé qu'une
    feuille-pont enjambe quand on s'en approche ; des bulbes qui s'allument en chaîne."""
    r = _r(s)
    s.profil([(0, 28)])
    s.vide(34, 28, 42, 32)
    s.bloc(34, 32, 42, 34)
    s.plateforme(8, 14, 23)
    s.plateforme(14, 20, 19)
    s.plateforme(22, 28, 16)
    s.plateforme(46, 52, 22)
    s.ouvrir_sorties()
    s.p("feuille_pont", 33.6, 28, longueur=80)
    s.d("arche_racines_1", 26, 28.3, "fond")
    s.d("nid_2", 11, 23.3, "fond")
    s.d("nid_1", 25, 16.3, "fond", True)
    s.d("coque_sol_1", 50, 28.3, "fond")
    s.d("lanternes_3", 57, 28.3, "fond", True)
    peupler(s, r, 0, 60, 3, loin=0.9, fond=0.3, eviter=((30, 44),))
    for i, (x, y) in enumerate([(4, 28), (17, 19), (25, 16), (44, 28), (49, 22)]):
        s.p("bulbe", x, y, chaine="entree", ordre=i)
    s.observer(38, 32, "Le fossé n'est pas un accident : il est trop droit. On l'a creusé pour qu'on ne "
                       "puisse entrer qu'en se faisant porter par la feuille.")
    s.lumiere(50, 25, 80, DORE, 0.45)
    s.lumiere(57, 22, 100, DORE, 0.4)
    s.particules_("spore", 0, 4, 60, 28, n=14)
    s.particules_("lueur", 40, 14, 60, 28, n=6)
    s.brume(29, alpha=0.18)


# --- 11 · La place organique ----------------------------------------------------------------------------------
def s11(s):
    """La place du Nœud : un espace rond, des terrasses de racines, une coque suspendue (12) où l'on monte
    par des passerelles."""
    r = _r(s)
    s.profil([(0, 38), (50, 35), (58, 31), (66, 28)])
    s.bloc(50, 35, 51, 38)
    for (a, b, y) in [(18, 24, 34), (24, 30, 30), (30, 36, 26), (36, 41, 22), (38, 45, 18), (8, 13, 34), (2, 7, 30)]:
        s.plateforme(a, b, y)
    s.ouvrir_sorties()
    s.d("coque_3", 41.5, 8.7, "fond")
    s.porte(41.5, 18, "12", "depuis_11", 3)
    s.arrivee("depuis_12", 41.5, 18)
    s.d("nid_3", 9, 38.3, "fond")
    s.d("nid_2", 61, 31.3, "fond", True)
    s.d("lanternes_1", 28, 38.3, "loin")
    s.d("lanternes_3", 70, 28.3, "fond")
    s.d("coque_1", 20, 3, "loin")
    s.d("coque_4", 58, 4, "loin")
    peupler(s, r, 0, 75, 10, loin=0.7, fond=0.3)
    for i, (x, y) in enumerate([(21, 34), (27, 30), (33, 26), (38, 22)]):
        s.p("bulbe", x, y, chaine="place", ordre=i)
    s.p("clochettes", 54, 35.15, nom="clochettes_2", miroir=True)
    s.observer(30, 38, "Au centre de la place, le sol est damé en cercle, et usé. "
                       "On se réunissait ici, nombreux. Il n'y a plus personne pour tourner autour.")
    s.lumiere(41.5, 15, 90, DORE, 0.5)
    s.lumiere(28, 30, 110, DORE, 0.35)
    s.lumiere(70, 22, 100, DORE, 0.35)
    s.particules_("spore", 0, 4, 75, 38, n=18)
    s.particules_("lueur", 20, 10, 60, 36, n=10)
    s.brume(39, alpha=0.18)


# --- 12 · La coque suspendue ----------------------------------------------------------------------------------
def s12(s):
    r = _r(s)
    sol = interieur(s, 2, 40, 4)
    s.profil([(2, 38), (10, 39), (20, 40), (40, 39), (50, 38)], fin=58)
    for (a, b, y) in [(6, 12, 34), (14, 20, 30), (8, 14, 26), (16, 23, 22), (36, 42, 35), (44, 50, 31),
                      (38, 44, 27), (46, 54, 23), (26, 34, 17)]:
        s.plateforme(a, b, y)
    s.porte(30, 40, "11", "depuis_12", 3)
    s.arrivee("depuis_11", 30, 40)
    s.d("lit", 51, 23.1, "fond")
    s.d("jarres_1", 9, 26.15, "fond")
    s.d("etagere_1", 20, 40.15, "fond")
    s.d("table", 38, 39.15, "fond")
    s.d("caisse_1", 44, 39.15, "fond", True)
    s.d("dessin", 30, 14, "fond")
    s.d("champignons_lueur_2", 18, 22.1, "sol")
    s.p("bulbe", 29, 17, chaine="coque", ordre=0)
    s.p("bulbe", 48, 31, chaine="coque", ordre=1)
    s.p("bulbe", 10, 34, chaine="coque", ordre=2)
    s.observer(30, 17, "Sur la paroi, des cercles tracés au doigt, l'un dans l'autre, jusqu'au plus petit. "
                       "Au centre, un point. On a appuyé fort.")
    s.souvenir(52, 23, "hamac", "Dans le hamac, une enveloppe de graine vide, gardée comme un trésor : "
                                "à l'intérieur, une mèche de pétales tressés.")
    s.lumiere(30, 34, 130, CHAUD, 0.45)
    s.lumiere(50, 20, 70, CHAUD, 0.35)
    s.particules_("poussiere", 4, 6, 56, 39, n=20)
    s.fond = dict(mur="fibres", ouvertures=((30 * 16, 7 * 16, 20, 14),), premier_plan=0.4)


# --- 13 · Les passerelles vivantes ----------------------------------------------------------------------------
def s13(s):
    """Un ravin entre deux quartiers du Nœud, traversé par des passerelles de feuilles et des piliers de racines.
    Tomber n'est pas grave : on remonte par les racines. Une maison d'habitants (14) à droite."""
    r = _r(s)
    s.profil([(0, 28), (20, 33), (68, 28)])
    s.bloc(33, 24, 37, 33)
    s.bloc(50, 22, 54, 33)
    for (a, b, y) in [(25, 30, 26), (41, 46, 23), (57, 62, 25), (41, 46, 28)]:   # (41, 46, 28) : sortir du ravin
        s.plateforme(a, b, y)
    for (a, b, y) in [(21, 25, 30), (64, 68, 30), (12, 18, 24), (18, 24, 20), (26, 32, 16), (40, 47, 17),
                      (51, 56, 18), (60, 66, 19), (68, 74, 23)]:
        s.plateforme(a, b, y)
    s.ouvrir_sorties()
    s.p("feuille_pont", 19.6, 28, longueur=64)
    s.p("feuille_pont", 68.4, 28, longueur=64, miroir=True)
    s.p("feuille_pont", 37.6, 24, longueur=48)
    s.d("nid_3", 78, 28.3, "fond")
    s.porte(78, 28, "14", "depuis_13", 3)
    s.arrivee("depuis_14", 78, 28)
    s.d("nid_1", 10, 28.3, "fond", True)
    s.d("coque_2", 29, 16.2, "fond")
    s.d("coque_4", 44, 17.2, "fond", True)
    s.d("lanternes_2", 84, 28.3, "fond", True)
    peupler(s, r, 0, 88, 3, loin=0.9, fond=0.25, sol=0.8)
    semer(s, r, LUEURS + CHAMPIS, 21, 67, (4, 7), "sol", 30)
    for i, (x, y) in enumerate([(15, 24), (21, 20), (31, 16), (43, 17), (63, 19), (71, 23)]):
        s.p("bulbe", x, y, chaine="passerelles", ordre=i)
    s.observer(43, 33, "Au fond du ravin, des champignons qui éclairent par en dessous. "
                       "Les passerelles ont été tressées pour qu'on ne les voie pas d'en haut.")
    s.souvenir(28, 16, "passerelle", "Accrochée à une coque, une petite clochette de bois sans battant. "
                                     "On l'a fait sonner si souvent que le battant est tombé.")
    s.lumiere(43, 31, 130, MAUVE, 0.4)
    s.lumiere(78, 25, 90, DORE, 0.4)
    s.particules_("spore", 18, 10, 70, 33, n=20)
    s.particules_("lueur", 20, 20, 68, 33, n=10)
    s.brume(33, 20, 68, alpha=0.3)
    s.brume(29, alpha=0.12, devant=True)


# --- 14 · La chambre des habitants ----------------------------------------------------------------------------
def s14(s):
    r = _r(s)
    sol = interieur(s, 2, 30, 4)
    for (a, b, y) in [(5, 12, 26), (12, 18, 22), (33, 40, 26), (40, 46, 22)]:
        s.plateforme(a, b, y)
    s.d("lit", 8, 26.1, "fond")
    s.d("lit", 43, 22.1, "fond", True)
    s.d("table", 24, 30.15, "fond")
    s.d("jarres_1", 16, 30.15, "fond")
    s.d("jarres_2", 36, 30.15, "fond", True)
    s.d("etagere_2", 6, 30.15, "fond")
    s.d("caisse_2", 41, 30.15, "fond")
    s.d("banc", 30, 30.15, "fond")
    s.porte(25, 30, "13", "depuis_14", 3)
    s.arrivee("depuis_13", 25, 30)
    s.observer(24, 30, "Quatre bols sur la table, retournés pour que la poussière n'y tombe pas. "
                       "On comptait revenir.")
    s.observer(8, 26, "Les lits sont petits, faits pour se rouler en boule. Le même que celui du terrier, à la lisière.")
    s.souvenir(43, 22, "chambre", "Sous un lit, une boîte de semences étiquetées d'une écriture d'enfant : "
                                  "« ne pas planter à la lumière ».")
    s.lumiere(24, 24, 120, CHAUD, 0.5)
    s.lumiere(43, 19, 60, CHAUD, 0.3)
    s.particules_("poussiere", 4, 6, 46, 29, n=18)
    s.fond = dict(mur="fibres", ouvertures=((12 * 16, 9 * 16, 12, 12), (38 * 16, 9 * 16, 12, 12)), premier_plan=0.4)


# --- 15 · Le jardin des racines -------------------------------------------------------------------------------
def s15(s):
    """Un jardin abandonné entre les racines : des carrés de culture que plus personne ne désherbe, une racine
    qui fait pont, un passage dessous."""
    r = _r(s)
    s.profil([(0, 28), (24, 30), (36, 28), (48, 26)])
    s.bloc(24, 28, 25, 30)
    s.bloc(35, 28, 36, 30)
    s.plateforme(26, 34, 22)
    s.plateforme(14, 20, 23)
    s.plateforme(38, 44, 18)
    s.plateforme(46, 52, 14)
    s.ouvrir_sorties()
    s.d("arche_racines_1", 30, 30.3, "fond")
    s.d("racines_4", 6, 28.4, "fond")
    s.d("potager_2", 30, 30.25, "fond")
    s.d("potager_1", 13, 28.25, "fond", True)
    s.d("racines_6", 55, 26.4, "loin", True)
    peupler(s, r, 0, 60, 3, loin=0.6, fond=0.3)
    semer(s, r, VRILLES, 8, 22, (4, 6), "sol", 20)
    s.p("clochettes", 42, 28.15, nom="clochettes_4")
    s.p("souffle", 20, 28.1)
    s.d("fruitier_1", 49, 14.25, "fond")
    s.observer(30, 30, "Les rangs du jardin sont encore visibles sous les vrilles. Au bout de chaque rang, un "
                       "piquet, et sur chaque piquet, un nom gravé.")
    s.souvenir(49, 14, "verger", "Un fruit tombé, intact, dur comme une pierre. Il attend la bonne saison "
                                 "depuis longtemps.")
    s.particules_("spore", 0, 4, 60, 28, n=12)
    s.particules_("pollen", 0, 0, 60, 26, n=10)
    s.brume(29, alpha=0.18)


# --- 16 · Le chemin du grand arbre ----------------------------------------------------------------------------
def s16(s):
    """Un chemin qui monte vers la clairière ; on aperçoit le grand arbre au loin. Des lanternes le long du
    chemin, des clochettes."""
    r = _r(s)
    s.profil([(0, 32), (14, 30), (26, 28), (38, 26), (50, 22)])
    s.pente(10, 31, 1, 2)
    s.pente(22, 29, 1, 2)
    s.pente(34, 27, 1, 2)
    s.bloc(48, 22, 50, 26)
    s.plateforme(44, 48, 24)
    s.plateforme(20, 26, 22)
    s.plateforme(28, 34, 18)
    s.ouvrir_sorties()
    s.d("lanternes_2", 9, 32.3, "fond")
    s.d("lanternes_3", 33, 28.3, "fond", True)
    s.d("parapluie_or2", 55, 22.4, "loin")
    peupler(s, r, 0, 60, 6, loin=0.7, fond=0.3)
    s.p("clochettes", 20, 30.15, nom="clochettes_1")
    s.p("clochettes", 42, 26.15, nom="clochettes_2", miroir=True)
    s.p("bulbe", 31, 18, chaine="chemin", ordre=0)
    s.p("bulbe", 22, 22, chaine="chemin", ordre=1)
    s.observer(31, 18, "Là-bas, au-dessus des autres, une cime en trois étages. "
                       "Le chemin est usé au milieu, comme si on l'avait pris tous les jours.")
    s.souvenir(23, 22, "chemin", "Une ombrelle d'enfant, en feuilles, cassée. Elle a été réparée trois fois "
                                 "avec un fil différent, puis on l'a laissée là.")
    s.lumiere(9, 26, 90, DORE, 0.4)
    s.lumiere(33, 22, 100, DORE, 0.4)
    s.particules_("pollen", 0, 0, 60, 30)
    s.particules_("lueur", 0, 16, 60, 30, n=8)
    s.brume(31, alpha=0.18)
    s.fond = dict(reperes_p2=(("arbre_heros", 0.8, 0.5),))


# --- 19 · Le jardin secret ------------------------------------------------------------------------------------
def s19(s):
    """Derrière la clairière, un jardin caché par un rideau de voiles. Une alcôve sous une racine (accroupi)."""
    r = _r(s)
    s.profil([(0, 30), (22, 28), (40, 26)])
    s.bloc(24, 22, 34, 25)
    s.vide(26, 26, 32, 28)
    s.bloc(26, 25, 32, 26)
    s.plateforme(10, 16, 24)
    s.plateforme(16, 22, 19)
    s.plateforme(42, 48, 21)
    s.plateforme(49, 55, 16)
    s.ouvrir_sorties()
    for i, x in enumerate((4, 7, 10, 13)):
        s.d(VOILES[i], x, 30.2, "devant" if i % 2 else "sol", i % 2 == 1)
    s.d("fruitier_3", 47, 26.3, "fond")
    s.d("parapluie_or1", 30, 22.3, "fond")
    peupler(s, r, 14, 60, 3, loin=0.6, fond=0.25)
    s.p("clochettes", 36, 28.15, nom="clochettes_3", miroir=True)
    for i, (x, y) in enumerate([(19, 19), (45, 21), (52, 16), (13, 24)]):
        s.p("bulbe", x, y, chaine="secret", ordre=i)
    s.d("champignons_lueur_1", 30, 28.1, "sol", halo="halo_chaud", halo_dy=-6, halo_alpha=0.5)
    s.observer(9, 30, "Les voiles sont tendues entre les tiges comme des draps à sécher. "
                      "Elles cachent le jardin à qui passe sans s'arrêter.")
    s.souvenir(29, 28, "alcove", "Dans l'alcôve, deux cailloux posés côte à côte : un grand, un petit. "
                                 "Quelqu'un est revenu les remettre droit, souvent.")
    s.lumiere(29, 26, 60, CHAUD, 0.45)
    s.particules_("pollen", 0, 0, 60, 30)
    s.particules_("lueur", 20, 14, 58, 28, n=8)
    s.brume(31, alpha=0.18)


# --- 20 · Les rangées suspendues ------------------------------------------------------------------------------
def s20(s):
    """Le verger : des rangées d'arbres fruitiers sur des terrasses, des passerelles suspendues qui montent
    vers le verger haut (22). La chambre des graines (21) dans un tronc creux."""
    r = _r(s)
    s.profil([(0, 30), (30, 28), (60, 26)])
    s.bloc(30, 28, 31, 30)
    s.bloc(60, 26, 61, 28)
    s.bloc(74, 16, 88, 19)                # 3 tuiles de haut (9 décembre) : dessous, la dernière rangée a la place
    for (a, b, y) in [(12, 18, 25), (22, 28, 21), (33, 40, 22), (44, 50, 18), (52, 58, 22), (62, 68, 22),
                      (67, 73, 18), (78, 84, 22)]:
        s.plateforme(a, b, y)
    s.ouvrir_sorties()
    s.d("tronc_creux_1", 40, 28.3, "fond")
    s.porte(40, 28, "21", "depuis_20", 3)
    s.arrivee("depuis_21", 40, 28)
    for x in (8, 22, 52, 70):
        poser(s, r.choice(["fruitier_1", "fruitier_2", "fruitier_3"]), x, 3, "fond", r=r, plein=True)
    s.d("lanternes_1", 30, 28.3, "loin")
    peupler(s, r, 0, 88, 3, loin=0.8, fond=0.0)
    s.d("coque_1", 47, 3, "fond")
    s.d("coque_2", 65, 2, "fond", True)
    s.p("clochettes", 58, 26.15, nom="clochettes_2")
    s.observer(14, 30, "Les fruits ne tombent pas : ils pendent, mûrissent, et pâlissent jusqu'à devenir "
                       "transparents. On voit les graines dedans, comme des lampes éteintes.")
    s.souvenir(81, 22, "rangee", "Sur la dernière rangée, un panier à moitié plein, abandonné en pleine "
                                 "cueillette. Les fruits ont séché sans pourrir.")
    s.lumiere(40, 24, 90, DORE, 0.4)
    s.particules_("pollen", 0, 0, 88, 30)
    s.particules_("graine", 0, 0, 88, 20, n=10)
    s.brume(31, alpha=0.16)


# --- 21 · La chambre des graines ------------------------------------------------------------------------------
def s21(s):
    r = _r(s)
    sol = interieur(s, 2, 30, 4)
    for (a, b, y) in [(4, 10, 26), (10, 16, 22), (24, 30, 26), (30, 36, 22)]:
        s.plateforme(a, b, y)
    s.d("etagere_1", 7, 26.15, "fond")
    s.d("etagere_2", 33, 22.15, "fond", True)
    s.d("caisse_1", 14, 30.15, "fond")
    s.d("caisse_2", 26, 30.15, "fond", True)
    s.d("jarres_1", 31, 30.15, "fond")
    s.d("jarres_2", 9, 30.15, "fond")
    s.porte(20, 30, "20", "depuis_21", 3)
    s.arrivee("depuis_20", 20, 30)
    s.observer(14, 30, "Des graines, par milliers, triées par taille, par couleur, par saison. "
                       "Certaines brillent faiblement dans le noir, comme si elles respiraient.")
    s.souvenir(13, 22, "graines", "Une graine plus grosse que les autres, dans un nid de mousse, "
                                  "avec une étiquette : « celle-ci, quand il sera grand ».")
    s.lumiere(20, 22, 110, CHAUD, 0.45)
    s.particules_("lueur", 4, 8, 36, 29, n=14)
    s.fond = dict(mur="bois", premier_plan=0.4)


# --- 22 · Le verger haut --------------------------------------------------------------------------------------
def s22(s):
    """Le haut du verger, en terrasses : on y arrive par le bas (20) ou on y tombe depuis le belvédère (25) ;
    on monte, par des branches, jusqu'à la mare des hauteurs (23)."""
    r = _r(s)
    s.plafond(0, s.w, 2)
    s.profil([(0, 42), (20, 40), (34, 38)])
    s.bloc(0, 10, 9, 13)
    s.pente(18, 41, 1, 1)
    s.pente(32, 39, 1, 1)
    for (a, b, y) in [(48, 53, 34), (53, 58, 30), (48, 53, 26), (53, 58, 22), (48, 53, 18), (52, 57, 14),
                      (47, 52, 10), (47, 51, 6), (46, 50, 2)]:
        s.plateforme(a, b, y)
    for (a, b, y) in [(10, 15, 38), (15, 20, 34), (9, 14, 30), (14, 19, 26), (9, 14, 22), (13, 17, 18), (8, 12, 14)]:
        s.plateforme(a, b, y)
    s.ouvrir_sorties()
    for x in (6, 24, 38):
        poser(s, r.choice(["fruitier_1", "fruitier_2", "fruitier_3"]), x, 14, "fond", r=r, plein=True)
    s.d("lanternes_3", 56, 38.3, "loin", True)
    peupler(s, r, 0, 60, 14, loin=0.6, fond=0.0)
    s.d(VOILES[4], 4, 10.2, "sol")
    s.p("clochettes", 30, 39.15, nom="clochettes_4")
    s.observer(16, 26, "Les branches du verger haut ont été guidées, année après année, pour devenir des marches.")
    s.lumiere(56, 30, 110, DORE, 0.35)
    s.particules_("pollen", 0, 2, 60, 42)
    s.particules_("graine", 30, 2, 60, 42, n=10)
    s.brume(43, alpha=0.18)


# --- 23 · La mare des hauteurs --------------------------------------------------------------------------------
def s23(s):
    """Une mare perchée, très calme, dans laquelle le ciel se reflète. On y arrive par un trou du sol (22) ;
    à gauche le belvédère, à droite le grand arbre creux."""
    r = _r(s)
    s.profil([(0, 40), (14, 42), (36, 40), (40, 42), (53, 40)])
    s.bloc(14, 40, 15, 42)
    s.bloc(36, 40, 37, 42)
    s.bloc(40, 41, 41, 42)
    s.bloc(52, 41, 53, 42)
    for (a, b, y) in [(4, 9, 35), (9, 15, 30), (17, 23, 26), (25, 31, 22), (33, 39, 18), (41, 47, 23), (49, 55, 28)]:
        s.plateforme(a, b, y)
    s.ouvrir_sorties()
    s.eau(15, 40.5, 36, 42)
    s.d("verre_3", 8, 40.25, "fond")
    s.d("verre_1", 47, 40.25, "fond", True)
    peupler(s, r, 0, 60, 10, loin=0.8, fond=0.3, eviter=((14, 37),))
    semer(s, r, ROSEAUX, 14, 37, (4, 6), "devant", 30, proba=0.4)
    s.p("souffle", 38, 40.1, nom="souffle_2")
    s.p("clochettes", 12, 40.15, nom="clochettes_1")
    s.observer(25, 40, "La mare reflète un ciel plus clair que celui qu'on voit au-dessus. "
                       "On se penche, et on se trouve plus grand.")
    s.souvenir(28, 22, "mare", "Sur une branche au-dessus de l'eau, un bâton de mesure planté droit : "
                               "des traits pour chaque hauteur. Le dernier est à sa taille exacte.")
    s.lumiere(25, 38, 120, FROID, 0.35)
    s.particules_("graine", 0, 2, 60, 40, n=12)
    s.particules_("pollen", 0, 2, 60, 40, n=12)
    s.brume(41, 14, 37, alpha=0.3)


# --- 24 · Le grand arbre creux --------------------------------------------------------------------------------
def s24(s):
    """L'intérieur d'un arbre immense, creux, ouvert vers le haut : un rayon de lumière, des étagères de
    champignons pour monter jusqu'à la sortie haute (26). En bas à droite, des lianes dormantes : on ne les
    réveille que de l'autre côté (raccourci depuis 29)."""
    r = _r(s)
    s.plafond(0, s.w, 2)
    s.profil([(0, 40), (64, 42)])
    s.bloc(64, 40, 65, 42)
    s.bloc(62, 12, 75, 16)
    s.bloc(0, 0, 3, 34)
    for (a, b, y) in [(10, 16, 36), (17, 23, 32), (26, 32, 28), (34, 40, 24), (42, 48, 20), (34, 40, 16),
                      (44, 50, 12), (52, 58, 9), (58, 62, 13)]:
        s.plateforme(a, b, y)
    s.ouvrir_sorties()
    s.p("lianes", 72.5, 36, nom="lianes_1", cote=1, hauteur=96)
    s.d("rayon", 34, 0, "devant", ajout=True)
    s.d("rayon", 52, 0, "devant", ajout=True, alpha=0.6, miroir=True)
    for (a, b, y) in [(10, 16, 36), (26, 32, 28), (42, 48, 20), (44, 50, 12)]:
        s.d("champignons_%d" % (1 + a % 3), (a + b) / 2, y + 0.1, "sol")
    s.d("champignons_lueur_2", 20, 32.1, "sol", halo="halo_mauve", halo_dy=-6, halo_alpha=0.5)
    s.d("champignons_lueur_1", 37, 16.1, "sol", halo="halo_mauve", halo_dy=-6, halo_alpha=0.5)
    semer(s, r, CHAMPIS + LUEURS, 4, 74, (5, 8), "sol", 30)
    s.observer(30, 40, "Le tronc est creux jusqu'au ciel. Les parois sont couvertes de marques : des mains, "
                       "des dizaines de mains, à toutes les hauteurs, comme un registre.")
    s.souvenir(55, 9, "arbre_creux", "Une main plus petite que les autres, tout en haut. Elle a été tracée, "
                                     "puis repassée, puis repassée encore.")
    s.lumiere(36, 20, 160, "#f4efe0", 0.4)
    s.lumiere(20, 30, 60, MAUVE, 0.35)
    s.particules_("poussiere", 20, 3, 60, 40, n=26)
    s.particules_("spore", 4, 20, 74, 42, n=12)
    s.ambiance = "#e6e4dc"
    s.fond = dict(mur="bois", ouvertures=((36 * 16, 1 * 16, 120, 30),), sans=("p1", "p2", "p3"), premier_plan=0.5)


# --- 25 · Le belvédère ----------------------------------------------------------------------------------------
def s25(s):
    """Un promontoire au bord du plateau : la vue sur tout le hameau. Une brèche dans le plancher de racines
    laisse tomber vers le verger haut (22)."""
    r = _r(s)
    s.sol(0, 60, 32)
    s.bloc(4, 18, 60, 21)
    s.vide(44, 18, 48, 21)
    s.bloc(0, 21, 4, 32)
    s.plateforme(10, 16, 13)
    s.plateforme(18, 24, 9)
    s.ouvrir_sorties()
    s.d("parapluie_g6", 20, 18.35, "fond")
    s.d("verre_4", 34, 18.25, "fond", True)
    s.d("racines_4", 30, 32.4, "loin")
    peupler(s, r, 4, 60, 10, loin=0.5, fond=0.3, eviter=((42, 50),))
    semer(s, r, CHAMPIS + LUEURS, 5, 60, (4, 7), "sol", 22)
    s.d("herbes_6", 43.5, 18.2, "devant")
    s.observer(7, 18, "D'ici on voit tout : le bassin, les ruines, le Nœud, la cime du grand arbre. Et vers "
                      "l'est, sur l'horizon, cette lueur fixe qui ne se couche jamais.")
    s.souvenir(21, 9, "belvedere", "Gravé dans la rambarde de racine : une flèche vers le bas, vers la "
                                   "terre, et un mot effacé par la pluie.")
    s.particules_("graine", 0, 0, 60, 18, n=14)
    s.particules_("pollen", 0, 0, 60, 18, n=10)
    s.brume(33, alpha=0.24)
    s.brume(19, 0, 60, alpha=0.12, devant=True)
    s.fond = dict(reperes_p2=(("arbre_heros", 0.3, 0.45),), reperes_p1=(("formes_est", 0.7, 0.5),))


# --- 26 · Le bois profond -------------------------------------------------------------------------------------
def s26(s):
    """Un bois sombre et dense, des arbres-racines énormes, des lueurs. Un chemin surélevé ; dessous, une
    caverne de racines où l'on se glisse accroupi par une fente cachée, et où un trou descend au refuge (29)."""
    r = _r(s)
    s.profil([(0, 38), (10, 30), (40, 32), (58, 35), (68, 38)])
    s.vide(14, 34, 36, 42)
    s.vide(9, 36, 14, 38)
    s.bloc(14, 38, 16, 42)
    s.plateforme(4, 9, 34)
    for (a, b, y) in [(16, 22, 25), (24, 30, 21), (44, 50, 26), (50, 56, 21), (60, 66, 28), (72, 78, 32)]:
        s.plateforme(a, b, y)
    s.ouvrir_sorties()
    s.d("racines_5", 26, 30.4, "fond")
    s.d("racines_3", 62, 35.4, "fond", True)
    s.d("racines_1", 82, 38.4, "loin")
    s.d("tronc_creux_2", 46, 32.3, "fond")
    s.d("herbes_6", 10.5, 38.2, "devant")
    s.d("vrilles_4", 12, 38.2, "devant", True)
    s.d("rayon", 52, 0, "devant", ajout=True, alpha=0.5)
    peupler(s, r, 36, 88, 3, loin=0.7, fond=0.3)
    semer(s, r, LUEURS + CHAMPIS, 15, 36, (4, 6), "sol", 34)
    s.d("champignons_lueur_1", 26, 42.1, "sol", halo="halo_mauve", halo_dy=-6, halo_alpha=0.6)
    s.observer(46, 32, "Le bois est si serré que la lumière arrive verte, par morceaux. "
                       "Les champignons ont appris à éclairer à sa place.")
    s.souvenir(31, 42, "caverne", "Dans la caverne, un collier de graines lumineuses, encore enfilé. "
                                  "Il ne brille que lorsqu'on le cache dans la main.")
    s.lumiere(25, 39, 110, MAUVE, 0.5)
    s.lumiere(52, 20, 100, VERT, 0.35)
    s.particules_("spore", 0, 2, 88, 38)
    s.particules_("lueur", 0, 10, 88, 38, n=16)
    s.brume(39, 36, 88, alpha=0.25)
    s.brume(31, 0, 40, alpha=0.2, devant=True)


# --- 27 · La tour oubliée -------------------------------------------------------------------------------------
def s27(s):
    """Une tour de vertèbres empilées, envahie de lierre, au fond du bois. On y entre par en bas (28) ; dehors,
    on peut grimper le long du flanc jusqu'à une corniche."""
    r = _r(s)
    s.profil([(0, 48), (20, 46), (44, 48)])
    for (a, b, y) in [(8, 13, 44), (12, 18, 40), (6, 12, 36), (12, 18, 32), (6, 12, 28), (13, 19, 24), (20, 25, 22),
                      (46, 52, 44), (50, 56, 40)]:
        s.plateforme(a, b, y)
    s.ouvrir_sorties()
    s.d("tour", 33, 46.3, "fond")
    s.porte(33, 46, "28", "depuis_27", 3)
    s.arrivee("depuis_28", 33, 46)
    s.d("racines_6", 8, 48.4, "loin")
    s.d("racines_2", 54, 48.4, "loin", True)
    s.d("cote_6", 50, 48.3, "fond")
    peupler(s, r, 0, 60, 30, loin=0.0, fond=0.3)
    s.d("lianes_2", 23, 11, "fond")
    s.observer(28, 46, "La tour n'a pas de fenêtres, seulement des trous ronds, tous à la même hauteur que "
                       "des yeux qui regarderaient vers l'est.")
    s.souvenir(22, 22, "tour", "Au bout de la corniche, une empreinte de main dans la mousse, et à côté, "
                               "une plus petite. La petite est récente.")
    s.particules_("spore", 0, 6, 60, 48)
    s.particules_("lueur", 0, 20, 60, 48, n=8)
    s.brume(49, alpha=0.26)


# --- 28 · L'intérieur de la tour ------------------------------------------------------------------------------
def s28(s):
    r = _r(s)
    sol = interieur(s, 2, 40, 3)
    for (a, b, y) in [(6, 12, 36), (12, 18, 32), (18, 24, 28), (24, 30, 24), (30, 36, 20), (36, 42, 16),
                      (30, 36, 12), (24, 30, 8)]:
        s.plateforme(a, b, y)
    s.bloc(2, 8, 22, 9)
    s.porte(25, 40, "27", "depuis_28", 3)
    s.arrivee("depuis_27", 25, 40)
    s.porte(6, 8, "30", "depuis_28", 3)
    s.arrivee("depuis_30", 6, 8)
    s.d("mecanisme", 40, 30, "fond")
    s.d("rayon", 20, 3, "devant", ajout=True, alpha=0.7)
    s.d("cote_4", 8, 40.25, "fond")
    s.d("galet_1", 30, 40.2, "sol")
    semer(s, r, HERBES, 4, 46, (4, 7), "sol", 30, proba=0.6)
    s.observer(40, 40, "Un mécanisme de pierre, des roues dans des roues. Si on le pousse, il ne bouge pas : "
                       "il attend autre chose qu'une main.")
    s.souvenir(39, 16, "mecanisme", "Glissé entre deux dents de pierre, un morceau de toile réfléchissante, "
                                    "le même tissu que la doublure de son ombrelle.")
    s.lumiere(20, 12, 150, "#f2e8d6", 0.4)
    s.particules_("poussiere", 4, 4, 46, 39, n=24)
    s.ambiance = "#e2dccf"
    s.fond = dict(mur="pierre", ouvertures=((6 * 16, 4 * 16, 18, 22),), premier_plan=0.5)


# --- 29 · Le refuge des racines -------------------------------------------------------------------------------
def s29(s):
    """Un abri sous les racines, où l'on tombe depuis le bois profond. Une seule sortie : à gauche, des lianes
    qui se rétractent devant celui qui vient d'ici (raccourci vers le grand arbre creux, 24)."""
    r = _r(s)
    s.profil([(0, 24), (10, 27), (18, 30)])
    s.bloc(34, 0, 40, 34)
    s.plafond(0, 24, 3)
    s.plafond(28, 40, 3)
    s.ouvrir_sorties()
    s.d("nid_2", 27, 30.3, "fond")
    s.d("racines_2", 6, 24.4, "loin")
    semer(s, r, LUEURS + CHAMPIS, 2, 33, (3, 5), "sol", 20)
    s.observer(27, 30, "Un nid fait pour une personne. Les fibres sont tressées serré, à l'abri du jour. "
                       "On peut dormir ici sans craindre la lumière.")
    s.souvenir(31, 30, "refuge", "Au fond du nid, une graine de lumière éteinte, et un dessin gravé dans "
                                 "l'écorce : un cercle barré d'un trait.")
    s.lumiere(27, 27, 90, MAUVE, 0.5)
    s.particules_("lueur", 2, 6, 34, 30, n=10)
    s.particules_("spore", 2, 4, 34, 30, n=8)
    s.brume(31, alpha=0.24)


# --- 30 · Le vieux chemin de l'est ----------------------------------------------------------------------------
def s30(s):
    """Au sortir de la tour, un vieux chemin vers l'est, à flanc de colline. Il s'arrête sur un éboulis de
    racines : la suite est pour plus tard."""
    r = _r(s)
    s.profil([(0, 28), (24, 27), (44, 26), (60, 25)])
    s.pente(23, 27, 1, 1)
    s.pente(43, 26, 1, 1)
    s.pente(59, 25, 1, 1)
    s.bloc(70, 10, 75, 25)
    s.bloc(66, 18, 70, 25)
    s.plateforme(28, 34, 22)             # 22 (9 décembre) : à 21, il manquait 6 px au saut
    s.plateforme(36, 42, 17)
    s.ouvrir_sorties()
    s.d("tour", 3, 28.3, "fond", alpha=1.0)
    s.porte(4, 28, "28", "depuis_30", 3)
    s.arrivee("depuis_28", 7, 28)
    s.d("arche_racines_2", 68, 25.3, "fond", True)
    peupler(s, r, 10, 66, 3, loin=0.8, fond=0.5)
    s.d("rocher_3", 64, 25.2, "sol")
    s.observer(64, 24, "Le chemin s'arrête sur un éboulis de racines. Derrière, il continue : on voit les "
                       "dalles reprendre plus loin, vers la lueur. Pas aujourd'hui.")
    s.souvenir(39, 17, "est", "Sur une branche, un ruban de toile claire noué en boucle, pour qu'on le "
                              "retrouve. Il flotte vers l'est.")
    s.particules_("pollen", 0, 0, 75, 28)
    s.particules_("graine", 0, 0, 75, 24, n=10)
    s.brume(29, alpha=0.2)
    s.fond = dict(reperes_p1=(("formes_est", 0.75, 0.6),))
