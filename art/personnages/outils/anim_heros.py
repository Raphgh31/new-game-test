"""Animations de déplacement du héros : repos, marche, course, saut, réception, transitions.

Chaque image est une pose écrite à la main (dictionnaire lu par mouvement.dessiner) :
  x, bob      : décalage du corps (bob > 0 : plus bas) ;
  penche      : le haut du corps (col et tête) avance de n pixels ;
  incline     : le vêtement penche avec lui (le bas reste au-dessus des hanches) ;
  cou_dy      : écrasement (+) ou étirement (−) du buste ;
  tete        : retard de la tête sur le corps (dx, dy), d'un pixel au plus ;
  pieds       : (x, y) du pied lointain puis du pied proche, depuis (48, 93) ;
  genoux      : genou imposé (sinon il se place seul, vers l'avant) ;
  jambe_devant: la jambe proche passe devant la cape (genou levé du saut) ;
  angle_tete  : angle de la tête (45° par défaut ; 30° au demi-tour, quand il se tourne vers nous) ;
  cape        : forme de la cape (voir mouvement.cape) ;
  vent        : (degrés, direction) pour coucher à peine les pétales.
Le pied d'appui recule exactement de la distance que parcourt le corps : aucune glissade
quand le jeu fait avancer l'image d'après la distance parcourue (px_par_image).
"""

# --- Repos ------------------------------------------------------------------------------------------------
# À l'arrêt, il se tourne à demi vers nous : la pose « trois-quarts » (45°) de la planche des orientations
# (demande de Raph, 3 décembre). Une respiration lente : le buste et la tête se soulèvent d'un pixel.
# Depuis le 3 décembre, toutes les animations sont à 45° : on passe au repos sans image intermédiaire.
def _vue(d, **k):
    return (dict(vue=k), d)


_INSPIRE = dict(souffle=1, dy_tete=-1)     # le buste se soulève d'un pixel (epaules=(59, 84) avant le tassement)
REPOS = [_vue(560), _vue(420, **_INSPIRE), _vue(560, **_INSPIRE), _vue(420)]

# --- Regard (au bout de quelques secondes de repos) -----------------------------------------------------
# Il lève la tête vers le ciel (émerveillé), la redescend, regarde le sol, ferme les yeux un instant
# (apaisé), puis regarde autour de lui (curieux) : vers nous, puis au loin devant. Chaque mouvement de tête
# se fait par pas d'un pixel en 150 à 180 ms ; les regards durent de 0,9 à 1,8 s. Toute commande l'interrompt.
REGARD = [
    _vue(170, dy_tete=-1, y_yeux=-2),                                          # la tête se lève
    _vue(1300, expr="emerveille", dy_tete=-2, y_yeux=-3, souffle=1),          # le ciel
    _vue(500, expr="emerveille", dy_tete=-2, y_yeux=-3),
    _vue(180, dy_tete=-1, y_yeux=-1),                                          # redescend
    _vue(160),
    _vue(1200, dy_tete=1, dx_tete=1, y_yeux=1),                                # le sol
    _vue(550, expr="apaise", dy_tete=1, dx_tete=1, y_yeux=1),                  # yeux fermés un instant
    _vue(450, dy_tete=1, dx_tete=1, y_yeux=1),
    _vue(170, y_yeux=-1),                                                      # se redresse
    _vue(150, a_tete=35, expr="curieux"),                                      # regarde vers nous…
    _vue(1000, a_tete=25, expr="curieux"),
    _vue(170, a_tete=35),                                                      # et revient au repos
]
# Le regard « au loin devant » (tête à 65°, un seul œil visible) a été retiré le 3 décembre (retour de Raph).
ATTENTE_REGARD = 2.5     # secondes de repos avant le premier regard (5 s jusqu'au 3 décembre)
ENTRE_REGARDS = 4.5      # puis entre deux regards (9 s)

# --- Marche ----------------------------------------------------------------------------------------------
# 8 images, deux pas de 16 px : contact, recul (le plus bas), passage, élan (le plus haut).
# Le pied d'appui recule de 4 px par image ; la jambe libre passe en se pliant.
# Pas allongé (3 décembre, demande de Raph : 1,5 fois plus vite, cadence un peu plus lente) :
# le pied d'appui recule de 6 px par image sur quatre images ; le jeu avance l'image tous les 6,5 px
# (99 px/s : 15 images/s au lieu de 16,5). Le demi-pixel d'écart par image ne se cumule pas.
PAS_MARCHE_8 = 6.5
_appui = [(9, 0), (3, 0), (-3, 0), (-9, 0), (-7, -2), (-1, -5), (5, -4), (10, -2)]
_bob = [1, 2, 1, 0]
_tete = [-1, -1, 0, 0]
# la cape, image par image : le genou qui passe pousse le pan avant (la jambe proche plus que la
# lointaine), l'arrière traîne et se balance avec un temps de retard sur le pas, l'ourlet remonte
# quand le corps descend et redescend quand il remonte
_cape_marche = [
    dict(leve=24, devant=6, long=0, avant=(2, -1)),                    # contact, jambe proche devant
    dict(leve=27, devant=7, long=-1, avant=(1, 0)),                    # recul : l'ourlet remonte
    dict(leve=26, devant=6, long=0, avant=(0, 0), onde=0.5),           # passage
    dict(leve=23, devant=5, long=1, avant=(1, -1), ourlet=(1, 0)),     # élan : l'ourlet retombe
    dict(leve=24, devant=6, long=0, avant=(1, -1)),                    # contact, jambe lointaine devant
    dict(leve=27, devant=7, long=-1, avant=(0, 0)),
    dict(leve=26, devant=6, long=0, avant=(1, -1), onde=0.5),          # passage : le genou proche pousse le pan avant
    dict(leve=23, devant=5, long=1, avant=(2, -2), ourlet=(1, 0)),     # la jambe proche file vers l'avant
]
# Buste penché (retour de Raph, 3 décembre : « il ne se penche pas assez, la marche paraît bizarre à côté de
# la course ») : le haut du corps avance de 3 px au contact et de 4 px pendant la poussée, le vêtement penche
# avec lui, la tête précède le corps d'un pixel. La cape, entraînée par le buste, traîne un peu plus haut.
_penche_marche = [3, 3, 4, 4]
MARCHE_8 = []
for i in range(8):
    proche, loin = _appui[i], _appui[(i + 4) % 8]
    cape = dict(_cape_marche[i], leve=_cape_marche[i]["leve"] + 5)
    MARCHE_8.append((dict(pieds=[loin, proche], bob=_bob[i % 4], tete=(1, _tete[i % 4]), penche=_penche_marche[i % 4],
                          incline=3, cape=cape), 0))

# Marche plus lente à lire (retour de Raph, 3 décembre : « lue un peu trop vite, ralentis-la à ×0,7 ») sans
# changer la vitesse du corps. La longueur du pas est limitée par les jambes (le pied d'appui va déjà de +9 à
# -9 px, à la limite de ce que la jambe atteint) : on garde ce pas, mais en 6 images au lieu de 8.
# Le pied d'appui recule de 9 px par image et le jeu avance l'image tous les 9,3 px (10,6 images/s au lieu de
# 15, soit ×0,7) : chaque pose reste plus longtemps à l'écran, sans glissade.
# Par pas : contact (pied avant posé), passage (le corps au plus bas, l'autre pied passe), poussée (au plus haut).
# Plus vite (même jour, retour suivant : « la marche surtout est trop lente ») : 125 px/s au lieu de 99. Le pas
# s'allonge jusqu'au bout de la jambe (pied d'appui de +10 à -10 px), une image tous les 10,5 px : 11,9 images/s.
PAS_MARCHE = 10.5
_appui6 = [(10, 0), (0, 0), (-10, 0), (-9, -2), (1, -5), (10, -3)]
_bob6 = [1, 2, 0]
_tete6 = [-1, -1, 0]
_penche6 = [3, 3, 4]
_cape6 = [0, 2, 3, 4, 6, 7]          # images de _cape_marche reprises
MARCHE = []
for i in range(6):
    proche, loin = _appui6[i], _appui6[(i + 3) % 6]
    c = _cape_marche[_cape6[i]]
    MARCHE.append((dict(pieds=[loin, proche], bob=_bob6[i % 3], tete=(1, _tete6[i % 3]), penche=_penche6[i % 3],
                        incline=3, cape=dict(c, leve=c["leve"] + 5)), 0))

# --- Course ----------------------------------------------------------------------------------------------
# 8 images, deux foulées de 28 px. Le buste penche franchement, la tête précède le corps ;
# chaque pied ne touche le sol que trois images (contact, écrasement, poussée), puis vient une
# image de suspension où aucun pied ne touche : c'est elle qui donne la vitesse.
# La cape se couche derrière comme un drapeau : elle ondule (le creux court de l'épaule à l'ourlet),
# ses pointes claquent, le pan avant s'envole sous l'effet de l'air.
# Foulée allongée : 9 px par image dessinés, une image tous les 10 px (180 px/s : 18 images/s au lieu de 19).
_foulee = [(9, 0), (0, 0), (-9, 0), (-13, -3), (-10, -8), (-2, -10), (6, -8), (11, -3)]
_bob_course = [1, 2, 0, -1]
_cape_course = [
    dict(leve=60, devant=12, long=1, onde=2.5, ourlet=(0, 1), gonfle=1, avant=(2, -1)),
    dict(leve=64, devant=13, long=0, onde=0.5, ourlet=(-1, 0), gonfle=1, avant=(1, 0), pointes=(2, 1)),
    dict(leve=67, devant=14, long=1, onde=-0.5, ourlet=(-1, -1), gonfle=2, avant=(1, -1)),
    dict(leve=63, devant=12, long=2, onde=-1.5, ourlet=(0, -1), gonfle=1, avant=(2, -1), pointes=(1, 2)),
    dict(leve=59, devant=11, long=1, onde=2.5, ourlet=(0, 1), gonfle=1, avant=(2, 0)),
    dict(leve=63, devant=13, long=0, onde=0.5, ourlet=(-1, 0), gonfle=1, avant=(1, -1), pointes=(2, 1)),
    dict(leve=67, devant=13, long=1, onde=-0.5, ourlet=(-1, -1), gonfle=2, avant=(1, -1)),
    dict(leve=62, devant=12, long=2, onde=-1.5, ourlet=(0, -1), gonfle=1, avant=(2, -1), pointes=(1, 2)),
]
# en courant, la tunique remonte avec les cuisses : on ne voit qu'une bande sous la cape
_tunique_course = [(-3, 3), (5, 3), (8, 9), (8, 19), (5, 21), (1, 21), (-4, 20), (-5, 10)]
COURSE_8 = []
for i in range(8):
    proche, loin = _foulee[i], _foulee[(i + 4) % 8]
    COURSE_8.append((dict(pieds=[loin, proche], bob=_bob_course[i % 4], penche=5, incline=5,
                          tete=(2, 1 if i % 4 == 1 else 0), cape=_cape_course[i], tunique=_tunique_course,
                          vent=(14, 180)), 0))
PAS_COURSE_8 = 10

# Course lue ×0,8 (même retour) : 6 images au lieu de 8, une tous les 12,5 px (14,4 images/s au lieu de 18).
# Par foulée : contact, poussée (le pied d'appui recule de 13 px), suspension (aucun pied au sol).
# Les contacts tombent sur les mêmes images que la marche (0 et 3) : passer de l'une à l'autre garde le pas.
# Plus vite (même retour) : 215 px/s au lieu de 180. La poussée s'allonge (de +8 à -7 px), une image tous les
# 15 px : la lecture reste à 14,3 images/s.
PAS_COURSE = 15
_foulee6 = [(8, 0), (-7, 0), (-14, -3), (-10, -9), (2, -10), (11, -4)]
_bob_course6 = [2, 0, -1]
_cape_course6 = [0, 1, 3, 4, 5, 7]
COURSE = []
for i in range(6):
    proche, loin = _foulee6[i], _foulee6[(i + 3) % 6]
    COURSE.append((dict(pieds=[loin, proche], bob=_bob_course6[i % 3], penche=5, incline=5, foulee="course",
                        tete=(2, 1 if i % 3 == 0 else 0), cape=_cape_course[_cape_course6[i]], tunique=_tunique_course,
                        vent=(14, 180)), 0))

# --- Saut ------------------------------------------------------------------------------------------------
# Le jeu donne l'impulsion à l'instant même où l'on appuie : l'élan (accroupi) ne dure qu'une image,
# le corps décolle déjà. Puis l'étirement du décollage, la montée (la cape traîne vers le bas),
# le sommet (jambes repliées, la cape flotte), la descente (la cape remonte au-dessus des épaules).
_pieds_sol = [(-3, 0), (4, 0)]
ELAN = [
    (dict(pieds=[(-4, 0), (4, 0)], bob=3, cou_dy=1, hanche_dy=0, tete=(0, 1), penche=1,
          cape=dict(leve=6, long=-1, avant=(1, 0))), 50),
]
DECOLLAGE = [
    # étirement : jambes tendues, pointes vers le bas ; la cape, plus lente, est encore tirée vers le sol
    (dict(pieds=[(-3, 1), (2, 2)], bob=-1, cou_dy=-1, tete=(0, 1), penche=1,
          cape=dict(leve=4, devant=-2, long=2, avant=(0, 1), ourlet=(1, 1)), vent=(8, 90)), 85),
    (dict(pieds=[(-3, -1), (3, -3)], bob=-1, cou_dy=-1, tete=(0, 1), penche=1,
          cape=dict(leve=10, devant=-1, long=2, avant=(0, 1), ourlet=(1, 1)), vent=(10, 90)), 95),
]
MONTEE = [
    # le genou proche monte devant la cape, la jambe lointaine traîne ; la cape pend en arrière, vers le bas
    (dict(pieds=[(-3, -2), (5, -4)], genoux=[None, (10, -10)], jambe_devant=True, bob=-1, cou_dy=-1, penche=1,
          cape=dict(leve=16, devant=2, long=2, onde=0.5, ourlet=(1, 1), avant=(0, 1)), vent=(10, 90)), 130),
    (dict(pieds=[(-3, -2), (5, -4)], genoux=[None, (10, -10)], jambe_devant=True, bob=-1, cou_dy=-1, penche=1,
          cape=dict(leve=19, devant=3, long=2, onde=-0.5, ourlet=(0, 1), avant=(1, 1)), vent=(10, 90)), 130),
]
SOMMET = [
    # en apesanteur : les deux genoux remontent, la cape se gonfle et flotte autour du corps
    (dict(pieds=[(0, -5), (6, -5)], genoux=[(4, -10), (11, -11)], jambe_devant=True, tete=(0, 0), penche=1,
          cape=dict(leve=28, devant=5, long=0, onde=-1, gonfle=2, avant=(1, -1))), 110),
    (dict(pieds=[(0, -4), (6, -5)], genoux=[(4, -10), (11, -11)], jambe_devant=True, tete=(0, -1), penche=1,
          cape=dict(leve=36, devant=7, long=0, onde=-1.5, gonfle=3, avant=(1, -1), ourlet=(0, -1))), 110),
]
DESCENTE = [
    # les jambes se déplient vers le sol ; la cape remonte derrière les épaules, les pétales se relèvent
    (dict(pieds=[(-2, -3), (3, -2)], tete=(0, -1), penche=1,
          cape=dict(leve=44, devant=8, long=0, onde=-1.5, gonfle=3, avant=(1, -2)), vent=(10, -90)), 120),
    (dict(pieds=[(-3, -2), (3, -1)], tete=(0, -1), penche=1,
          cape=dict(leve=54, devant=9, long=0, onde=1, gonfle=3, avant=(1, -2), ourlet=(0, -1)), vent=(12, -90)), 120),
]
CHUTE = [
    # une chute qui dure : jambes pendantes un peu écartées, la cape claque au-dessus des épaules
    (dict(pieds=[(-4, -1), (4, 0)], tete=(0, -1), cou_dy=1,
          cape=dict(leve=74, devant=11, long=-1, onde=-3, gonfle=3, avant=(2, -2), pointes=(2, 1)), vent=(18, -90)), 110),
    (dict(pieds=[(-4, 0), (4, -1)], tete=(0, -1), cou_dy=1,
          cape=dict(leve=90, devant=12, long=0, onde=2.5, gonfle=2, avant=(1, -3), pointes=(1, 2)), vent=(20, -90)), 110),
    (dict(pieds=[(-4, -1), (4, 0)], tete=(0, -1), cou_dy=1,
          cape=dict(leve=86, devant=11, long=-1, onde=-1, gonfle=3, avant=(2, -2), ourlet=(1, 0)), vent=(18, -90)), 110),
]

# Le même saut, lancé en marchant ou en courant : la vitesse couche la cape vers l'arrière pendant
# tout le vol (elle ne retombe pas d'un coup en passant de la course au saut), le buste reste penché.
def _en_avant(images, leve_min, devant_min, penche=3, vent=(12, 180)):
    sortie = []
    for pose, duree in images:
        p = dict(pose)
        c = dict(p.get("cape", {}))
        c["leve"] = max(c.get("leve", 0) * 0.5 + leve_min, leve_min)
        c["devant"] = max(c.get("devant", 0), devant_min)
        c["avant"] = (c.get("avant", (0, 0))[0] + 1, c.get("avant", (0, 0))[1])
        p["cape"] = c
        p["penche"] = max(p.get("penche", 0), penche)
        p["incline"] = max(p.get("incline", 0), penche)
        p["tete"] = (p.get("tete", (0, 0))[0] + 1, p.get("tete", (0, 0))[1])
        if not p.get("vent"):
            p["vent"] = vent
        sortie.append((p, duree))
    return sortie


ELAN_C = [
    # l'appui de la dernière foulée : le pied avant se plante, la cape garde son élan
    (dict(pieds=[(-7, -2), (4, 0)], bob=3, cou_dy=1, penche=5, incline=5, tete=(2, 1), vent=(12, 180),
          cape=dict(leve=58, devant=12, long=0, onde=-1, gonfle=1, avant=(2, -1))), 50),
]
DECOLLAGE_C = _en_avant(DECOLLAGE, 44, 8)
MONTEE_C = _en_avant(MONTEE, 40, 8)
SOMMET_C = _en_avant(SOMMET, 46, 10, penche=2)
DESCENTE_C = _en_avant(DESCENTE, 38, 10, penche=2, vent=(12, -120))

# --- Réception -------------------------------------------------------------------------------------------
# L'impact écrase le corps (genoux pliés, buste tassé) ; la cape, encore en l'air, retombe après lui,
# dépasse un peu vers le bas puis se pose. Les commandes restent libres : marcher ou sauter interrompt.
RECEPTION = [
    (dict(pieds=[(-5, 0), (5, 0)], bob=4, cou_dy=2, tete=(0, 1), penche=1,
          cape=dict(leve=46, devant=10, long=-1, gonfle=1, avant=(1, -1))), 60),
    (dict(pieds=[(-5, 0), (5, 0)], bob=3, cou_dy=1, tete=(0, 2), penche=1,
          cape=dict(leve=16, devant=4, long=-1, onde=-1, avant=(1, 0))), 70),
    (dict(pieds=[(-4, 0), (4, 0)], bob=1, cou_dy=0, tete=(0, 1), penche=1,
          cape=dict(leve=2, devant=-1, long=2, ourlet=(1, 1), avant=(0, 1))), 90),
    (dict(pieds=[(-3, 0), (4, 0)], bob=0, tete=(0, 0),
          cape=dict(leve=4, devant=1, long=0)), 100),
]
# En pleine course, on n'arrête pas l'enfant : une seule image d'écrasement, puis la course reprend.
RECEPTION_COURSE = [
    (dict(pieds=[(-6, -2), (5, 0)], bob=3, cou_dy=1, penche=5, incline=5, tete=(2, 1), vent=(10, 180),
          cape=dict(leve=58, devant=12, long=0, onde=-1, gonfle=1, avant=(2, -1))), 70),
]

# --- Réception lourde (8 décembre) ---------------------------------------------------------------------------
# docs/locomotion.md § 5 : « genoux très pliés, buste qui plonge, cape et Sépale qui rebondissent ». Elle jouait la
# réception normale (« ça fait comme un saut normal »). Quatre images : l'impact (le corps arrive, la cape et
# l'arme sont encore en l'air), le fond (le plus bas, la cape retombe et s'étale derrière jusqu'au sol, l'arme
# cogne le dos), le rebond (le corps remonte à moitié, la cape et l'arme repartent un peu vers le haut), le relevé.
# Retour de Raph (8 décembre) : les genoux n'ont pas à se voir, la tunique est longue ; mais la posture doit se
# lire. Accroupi, la tunique ne pend pas comme un sac : elle s'évase et se pose juste au-dessus des pieds
# (_tunique_basse), les pieds dépassent devant et derrière.
# « dos » : (dx, dy, degrés) du Sépale sanglé, en plus de sa place normale (anim_sepale.porte_dos).
def _tunique_basse(bob, cou, avant=11, arriere=-7, plis=1, ourlet=91):
    """La tunique d'un corps accroupi : évasée, l'ourlet à 2 px du sol (les pieds dépassent), un pli au milieu."""
    import corps as co
    b = ourlet - (co.col(93) + bob + cou)
    b = b / co.KY
    return [(-3, 3), (5, 3), (8, 8), (avant, b - 2), (avant - 2, b), (3, b - plis), (-1, b), (arriere, b - 1),
            (arriere + 1, 10)]


def _lourde(pieds, bob, penche, tete, cape, dos=(0, 0, 0), cou=2, incline=None, tunique=True, **k):
    p = dict(pieds=pieds, bob=bob, penche=penche, incline=penche if incline is None else incline, cou_dy=cou,
             tete=tete, cape=cape, dos=dos)
    if tunique is True:
        p["tunique"] = _tunique_basse(bob, cou)
    elif tunique:
        p["tunique"] = tunique
    p.update(k)
    return p


# la cape, image par image : encore levée par la chute ; retombée, étalée derrière jusqu'au sol ; rebond ; posée
_CL_IMPACT = dict(leve=80, devant=12, long=-3, onde=-2, gonfle=2, avant=(1, -2))
_CL_FOND = dict(leve=2, devant=0, long=-6, onde=-1, ourlet=(-3, 1), avant=(1, -1), gonfle=1)
_CL_REBOND = dict(leve=24, devant=6, long=-2, onde=1, avant=(1, -1))
_CL_POSE = dict(leve=4, devant=1, long=1, ourlet=(1, 1))
RECEPTIONS_LOURDES = {
    # « accroupi » : tassé sur place, pieds écartés, buste presque droit, la tête rentrée dans les épaules
    "accroupi": [
        (_lourde([(-7, 0), (7, 0)], 5, 1, (0, 2), _CL_IMPACT, dos=(0, -2, -4)), 50),
        (_lourde([(-8, 0), (8, 0)], 7, 2, (0, 3), _CL_FOND, dos=(0, 2, 5), cou=3), 120),
        (_lourde([(-7, 0), (7, 0)], 4, 1, (0, 2), _CL_REBOND, dos=(0, -1, -2)), 100),
        (_lourde([(-4, 0), (5, 0)], 1, 0, (0, 1), _CL_POSE, cou=1, tunique=None), 120),
    ],
    # « plonge » : le buste plonge en avant au fond de l'impact, la tête basse, devant les pieds
    "plonge": [
        (_lourde([(-7, 0), (6, 0)], 5, 3, (1, 2), _CL_IMPACT, dos=(0, -2, -4)), 50),
        (_lourde([(-9, 0), (7, 0)], 7, 7, (3, 4), _CL_FOND, dos=(1, 2, 6), cou=3), 120),
        (_lourde([(-8, 0), (6, 0)], 4, 4, (2, 2), _CL_REBOND, dos=(0, -1, -3)), 100),
        (_lourde([(-4, 0), (5, 0)], 1, 1, (0, 1), _CL_POSE, cou=1, tunique=None), 120),
    ],
    # « genou » : le pied proche planté devant, le genou lointain presque au sol derrière, le buste sur la cuisse
    "genou": [
        (_lourde([(-6, 0), (6, 0)], 5, 3, (1, 2), _CL_IMPACT, dos=(0, -2, -4)), 50),
        (_lourde([(-11, -1), (8, 0)], 8, 6, (2, 4), _CL_FOND, dos=(1, 2, 6), cou=3, genoux=[(-4, -1), None]), 130),
        (_lourde([(-9, 0), (7, 0)], 4, 4, (1, 2), _CL_REBOND, dos=(0, -1, -3)), 100),
        (_lourde([(-4, 0), (5, 0)], 1, 1, (0, 1), _CL_POSE, cou=1, tunique=None), 120),
    ],
}


# Choix de Raph (8 décembre) : « garde l'actuel mais plie un tout petit peu plus les jambes et le corps sous
# l'effet de la chute ». La réception normale, enfoncée de PLI_LOURDE px de plus (jambes : bob ; buste : cou_dy),
# un peu moins au rebond et pas du tout à la dernière image. Le Sépale suit le buste comme dans la réception.
# Les trois variantes ci-dessus restent pour mémoire.
PLI_LOURDE = 2
_PLI_IMAGES = [(1, 1), (1, 1), (0.5, 0), (0, 0)]     # part du pli (jambes, buste) par image


def _plus_plie(images, pli):
    sortie = []
    for (pose, d), (kj, kb) in zip(images, _PLI_IMAGES):
        p = dict(pose)
        p["bob"] = p.get("bob", 0) + round(pli * kj)
        p["cou_dy"] = p.get("cou_dy", 0) + round(pli * kb / 2)
        # la tunique ne passe pas sous le sol : elle s'évase et se pose au-dessus des pieds (_tunique_basse)
        # la cape descend avec le corps : elle se raccourcit d'autant, pour ne pas cacher les pieds
        dy = round(pli * kj) + round(pli * kb / 2)
        if dy:
            p["cape"] = dict(p.get("cape", {}), long=p.get("cape", {}).get("long", 0) - dy)
        if round(pli * kj):
            p["tunique"] = _tunique_basse(p["bob"], p["cou_dy"], avant=9, arriere=-5, ourlet=90)
        sortie.append((p, d))
    return sortie


RECEPTIONS_LOURDES["actuel_plie"] = _plus_plie(RECEPTION, PLI_LOURDE)
RECEPTION_LOURDE_STYLE = "actuel_plie"
RECEPTION_LOURDE = RECEPTIONS_LOURDES[RECEPTION_LOURDE_STYLE]

# --- Accroupi (8 décembre, demande de Raph) ------------------------------------------------------------------
# « Passer sous des obstacles un peu trop bas » : il se recroqueville et avance plus lentement. La capuche, rigide,
# fait près de la moitié de sa hauteur : c'est le corps dessous qui se replie. Les hanches descendent presque au
# sol (bob 7 à 8, les jambes de 12 px sont pliées à fond), le buste se tasse (cou_dy) et se penche, la capuche
# s'enfonce dans les épaules (tete dy) et avance un peu : le dos s'arrondit. La tunique, basse et évasée, couvre les
# genoux (retour de Raph : ils n'ont pas à se voir) ; l'ourlet s'arrête un pixel plus haut que debout pour que les
# pieds se voient trotter dessous. La cape couvre le dos comme une carapace et tombe jusqu'au sol derrière.
# La cape est raccourcie (long -9) : à sa longueur debout, son pan proche descendait jusqu'au sol et cachait la
# tunique et les pieds ; la pointe arrière est abaissée (ourlet) pour que le dos reste couvert jusque près du sol.
# Essais écartés : la cape courte et à peine levée (leve 10), « en aile » à l'horizontale, illisible ; la cape
# entière (long -4), une carapace jusqu'au sol, mais plus de pieds du tout : on ne voit plus qu'il marche.
# Styles (ACCROUPI_STYLE) : la hauteur dessinée, capuche comprise, est donnée pour la pose de repos.
ACCROUPIS = {
    # le dos rond, la capuche en avant, la cape en carapace (37 px)
    "coque": dict(bob=8, cou=5, penche=5, tete=(2, 4), cape=dict(leve=40, devant=4, long=-9, ourlet=(-1, 5),
                                                                  avant=(1, -1), gonfle=2), pointe=(2, 0)),
    # plus bas : le buste écrasé, la pointe de la capuche couchée en arrière (35 px)
    "bas": dict(bob=8, cou=6, penche=6, tete=(3, 5), cape=dict(leve=44, devant=4, long=-10, ourlet=(-1, 6),
                                                                avant=(1, -1), gonfle=2), pointe=(3, -1)),
    # moins penché, plus haut, la cape drapée plutôt qu'en carapace (39 px)
    "redresse": dict(bob=7, cou=4, penche=3, tete=(1, 3), cape=dict(leve=24, devant=3, long=-9, ourlet=(-2, 4),
                                                                     avant=(1, -1), onde=0.5), pointe=(1, 0)),
}
ACCROUPI_STYLE = "coque"


def _acc(st, pieds, dbob=0, dcou=0, dtete=(0, 0), dpenche=0, cape=None, pointe=None, ourlet=90, **k):
    """Une pose accroupie du style st, avec ses écarts (en pixels entiers)."""
    a = ACCROUPIS[st]
    bob, cou = a["bob"] + dbob, a["cou"] + dcou
    c = dict(a["cape"])
    c.update(cape or {})
    p = dict(pieds=[tuple(x) for x in pieds], bob=bob, cou_dy=cou, penche=a["penche"] + dpenche,
             incline=a["penche"] + dpenche, tete=(a["tete"][0] + dtete[0], a["tete"][1] + dtete[1]), cape=c,
             tunique=_tunique_basse(bob, cou, avant=8, arriere=-5, ourlet=ourlet),
             capuche=pointe if pointe is not None else a["pointe"])
    p.update(k)
    return p


def _accroupi_anims(st):
    """Entrée, repos (il respire), marche (8 images, deux petits pas), sortie, pour un style."""
    a = ACCROUPIS[st]
    pt = a["pointe"]
    lc = a["cape"]["leve"]
    pieds_repos = [(-5, 0), (6, 0)]
    # entrée : il plie d'un coup (à mi-hauteur, la cape encore haute), descend un pixel trop bas, se pose
    mi = dict(pieds=pieds_repos, bob=4, cou_dy=2, penche=2, incline=2, tete=(1, 1),
              cape=dict(leve=lc - 10, devant=3, long=-2, avant=(1, -1), onde=-1), capuche=(pt[0] - 1, 1))
    entree = [(mi, 50), (_acc(st, pieds_repos, dbob=1, dcou=1, cape=dict(leve=lc + 8, onde=1), pointe=(pt[0], 1)), 70),
              (_acc(st, pieds_repos, cape=dict(leve=lc - 4), pointe=(pt[0], pt[1])), 90)]
    # repos : le buste se soulève d'un pixel à l'inspiration, la cape se gonfle à peine, la pointe suit en retard
    repos = [(_acc(st, pieds_repos), 520),
             (_acc(st, pieds_repos, dcou=-1, cape=dict(gonfle=3), pointe=pt), 420),
             (_acc(st, pieds_repos, dcou=-1, cape=dict(gonfle=3, leve=lc + 2), pointe=pt), 520),
             (_acc(st, pieds_repos, cape=dict(leve=lc + 1), pointe=(pt[0], pt[1] - 1)), 420)]
    # marche : petits pas trottinés sous la tunique. Le pied d'appui recule de 4 px par image (avant KF) ;
    # le pied levé ne monte que de 2 à 3 px (les genoux sont déjà pliés à fond). Le corps tangue d'un pixel
    # (le plus bas quand l'appui passe sous lui), la capuche suit avec une image de retard, la cape se balance.
    # accroupi, les pieds travaillent devant les hanches : l'appui va de +9 à -3 (ils sortent de la tunique à l'avant)
    appui = [(9, 0), (5, 0), (1, 0), (-3, 0), (-2, -2), (2, -3), (6, -3), (10, -1)]
    dbob = [0, 1, 0, -1]
    dtet = [0, 0, 1, 0]
    marche = []
    for i in range(8):
        proche, loin = appui[i], appui[(i + 4) % 8]
        marche.append((_acc(st, [loin, proche], ourlet=89, dbob=dbob[i % 4], dtete=(0, dtet[i % 4]), dpenche=1,
                            cape=dict(leve=lc + (2 if i % 4 in (1, 2) else -1), onde=(0.5 if i % 4 < 2 else -0.5),
                                      ourlet=(a["cape"].get("ourlet", (0, 0))[0] - (1 if i % 4 in (2, 3) else 0),
                                              a["cape"].get("ourlet", (0, 0))[1])),
                            pointe=(pt[0] + (1 if i % 4 in (2, 3) else 0), pt[1] - (1 if i % 4 == 1 else 0))), 0))
    # sortie : il se redresse (le buste d'abord, la cape retombe en dernier)
    sortie = [(dict(pieds=pieds_repos, bob=4, cou_dy=2, penche=2, incline=2, tete=(1, 1),
                    cape=dict(leve=lc - 6, devant=3, long=-2, avant=(1, -1)), capuche=(pt[0], 0)), 60),
              (dict(pieds=[(-4, 0), (5, 0)], bob=1, cou_dy=0, penche=0, tete=(0, 0),
                    cape=dict(leve=14, devant=2, long=0, ourlet=(1, 1)), capuche=(1, 1)), 80)]
    return dict(entree=entree, repos=repos, marche=marche, sortie=sortie)


ACCROUPI_ANIMS = {st: _accroupi_anims(st) for st in ACCROUPIS}
PAS_ACCROUPI = 4.0       # px par image dessinés (avant KF) ; vitesse du jeu : MARCHE_ACCROUPI dans heros.gd

# --- Arrêt après la course, demi-tour --------------------------------------------------------------------
# L'enfant plante le pied avant et se redresse ; la cape, lancée, continue vers l'avant, le dépasse
# un peu, puis revient pendre. Le demi-tour : on freine dans l'ancien sens, la cape passe devant,
# puis on repart dans l'autre (l'image est retournée par le jeu).
ARRET = [
    (dict(pieds=[(-4, -1), (7, 0)], bob=2, cou_dy=1, penche=-1, incline=-2, tete=(1, 1),
          cape=dict(leve=30, devant=4, long=0, onde=1, avant=(1, -1))), 70),
    (dict(pieds=[(-3, 0), (6, 0)], bob=2, cou_dy=1, penche=-1, incline=-1, tete=(1, 0),
          cape=dict(leve=6, devant=-6, long=1, avant=(3, -1), ourlet=(2, 0))), 80),
    (dict(pieds=[(-3, 0), (5, 0)], bob=1, penche=0, tete=(0, 0),
          cape=dict(leve=-6, devant=-10, long=1, avant=(4, -1), ourlet=(3, 0))), 90),
    (dict(pieds=[(-3, 0), (4, 0)], bob=0, tete=(0, 0),
          cape=dict(leve=-2, devant=-4, long=1, avant=(2, 0), ourlet=(1, 0))), 110),
    (dict(pieds=[(-2, 0), (3, 0)], bob=0, tete=(0, 0),
          cape=dict(leve=1, devant=0, long=0)), 120),
]
# Arrêt après la marche (retour de Raph, 3 décembre : « la marche n'a pas d'arrêt ») : le même mouvement que
# l'arrêt de course, à peu près aux deux tiers : le pied se plante moins loin, le corps se redresse moins,
# la cape part moins haut vers l'avant et revient plus tôt. On comprend que l'allure était plus lente.
ARRET_MARCHE = [
    (dict(pieds=[(-3, -1), (6, 0)], bob=1, cou_dy=1, penche=0, incline=-1, tete=(1, 1),
          cape=dict(leve=28, devant=4, long=0, onde=0.5, avant=(1, -1))), 70),
    (dict(pieds=[(-3, 0), (5, 0)], bob=1, penche=0, incline=-1, tete=(1, 0),
          cape=dict(leve=8, devant=-4, long=1, avant=(2, -1), ourlet=(1, 0))), 80),
    (dict(pieds=[(-3, 0), (4, 0)], bob=0, tete=(0, 0),
          cape=dict(leve=-3, devant=-7, long=1, avant=(3, -1), ourlet=(2, 0))), 90),
    (dict(pieds=[(-3, 0), (4, 0)], bob=0, tete=(0, 0),
          cape=dict(leve=-1, devant=-3, long=1, avant=(1, 0), ourlet=(1, 0))), 110),
    (dict(pieds=[(-2, 0), (3, 0)], bob=0, tete=(0, 0),
          cape=dict(leve=1, devant=0, long=0)), 120),
]
DEMI_TOUR = [
    # encore tourné vers l'ancien sens : appui sur le pied avant, le buste se redresse, la cape file devant
    (dict(pieds=[(-5, 0), (6, 0)], bob=2, penche=-2, incline=-2, tete=(0, 1),
          cape=dict(leve=4, devant=-10, long=1, avant=(3, -1), ourlet=(3, 0))), 60),
    # déjà retourné : la cape, restée en arrière du mouvement, s'enroule devant puis se rabat
    (dict(pieds=[(-4, 0), (3, 0)], bob=1, penche=0, tete=(0, 0), angle_tete=30,
          cape=dict(leve=34, devant=6, long=0, onde=1, avant=(1, -1))), 80),
]

# --- Ruée (7 décembre, retour de Raph) -----------------------------------------------------------------------------------
# Retour de Raph : « les animations du dash sont bien mais trop légères », le personnage doit être plus bas.
# Plus basse que la course : le corps descend de 7 px, le buste se couche (penché de 10), la jambe lointaine file
# tendue derrière, le genou proche remonte devant ; la cape se couche à l'horizontale et claque. Une image de
# départ (il se tasse), deux de tenue (la cape ondule), une de sortie (il se relève vers la course).
# Variantes gardées (RUEE_STYLE) : « fente » (fente basse, plus haute), « ramasse » (jambes repliées sous lui).
_T_RUEE = [(-3, 3), (5, 3), (8, 9), (8, 19), (5, 21), (1, 21), (-4, 20), (-5, 10)]
_CAPE_RUEE = dict(leve=86, devant=14, long=1, onde=-1, gonfle=1, avant=(2, -1), pointes=(2, 1))


def _ruee(pieds, bob, penche, genoux=None, cape=_CAPE_RUEE, cou=1, **k):
    p = dict(pieds=pieds, bob=bob, penche=penche, incline=penche, cou_dy=cou, tete=(2, 1), cape=cape,
             tunique=_T_RUEE, vent=(20, 180), foulee="course", **k)
    if genoux:
        p["genoux"] = genoux
    return p


_DEPART_RUEE = _ruee([(-6, 0), (6, 0)], 5, 4, cou=2, cape=dict(_CAPE_RUEE, leve=60))
_SORTIE_RUEE = _ruee([(-10, -3), (6, -1)], 4, 6, cape=dict(_CAPE_RUEE, leve=70))
RUEES = {
    "plonge": [_ruee([(-17, -5), (5, -3)], 7, 10, genoux=[None, (11, -9)], cou=2),
               _ruee([(-17, -6), (5, -3)], 7, 10, genoux=[None, (11, -9)], cou=2, cape=dict(_CAPE_RUEE, leve=80, onde=1))],
    "fente": [_ruee([(-15, -3), (8, -2)], 5, 7),
              _ruee([(-14, -4), (8, -3)], 4, 7, cape=dict(_CAPE_RUEE, leve=80, onde=1))],
    "ramasse": [_ruee([(-8, -7), (7, -6)], 7, 8, genoux=[(0, -12), (13, -12)], jambe_devant=True),
                _ruee([(-8, -6), (7, -6)], 7, 8, genoux=[(0, -12), (13, -12)], jambe_devant=True,
                      cape=dict(_CAPE_RUEE, leve=80, onde=1))],
}
RUEE_STYLE = "plonge"
RUEE = [(_DEPART_RUEE, 30), (RUEES[RUEE_STYLE][0], 60), (RUEES[RUEE_STYLE][1], 60), (_SORTIE_RUEE, 60)]

# --- Glissade murale (7 décembre, retour de Raph) -------------------------------------------------------------------------
# Retour de Raph : elle « ressemble trop au personnage debout » ; plus travaillée, plus cohérente, et une fin.
# Il tourne le dos au mur (le jeu le regarde à l'opposé) : le pied lointain plaqué contre la paroi, genou plié,
# la jambe proche pendante, le corps tassé de 4 px et un peu renversé vers le mur. Le frottement tire la cape vers
# le HAUT, à plat contre la paroi (leve 120 ; au-delà de 140 elle disparaît derrière la capuche, en deçà elle
# entre dans le mur) ; les pétales se couchent vers le haut. Trois images qui ondulent, en boucle.
# Quand les mains cèdent (fin de l'endurance, heros.gd) : le pied glisse plus bas, il se tasse, la cape monte
# encore et tremble ; deux images serrées, en boucle, jusqu'à ce qu'il lâche.
_J_MUR = dict(pieds=[(-9, -12), (5, -3)], genoux=[(1, -16), (9, -9)])


def _mur(leve, onde, bob=4, penche=-1, x=0, **k):
    p = dict(_J_MUR, x=x, bob=bob, penche=penche, incline=penche, cou_dy=1, tete=(0, 1), vent=(14, -90),
             cape=dict(leve=leve, devant=-4, long=1, onde=onde, avant=(0, -1), ourlet=(1, -1), gonfle=1))
    p.update(k)
    return p


GLISSADE_MUR = [(_mur(120, 1), 110), (_mur(126, -1), 110), (_mur(123, 0), 110)]
_J_CEDE = dict(pieds=[(-9, -6), (5, -1)], genoux=[(0, -12), (9, -7)])
GLISSADE_CEDE = [(_mur(128, -1, bob=6, penche=0, tete=(0, 2), **_J_CEDE), 60),
                 (_mur(132, 1, bob=6, penche=0, x=1, tete=(0, 2), **_J_CEDE), 60)]

ANIMATIONS = {
    "repos": dict(images=REPOS, boucle=True),
    "regard": dict(images=REGARD, boucle=False),
    "marche": dict(images=MARCHE, boucle=True, px_par_image=PAS_MARCHE),
    "course": dict(images=COURSE, boucle=True, px_par_image=PAS_COURSE),
    "elan": dict(images=ELAN, boucle=False),
    "decollage": dict(images=DECOLLAGE, boucle=False),
    "montee": dict(images=MONTEE, boucle=True),
    "sommet": dict(images=SOMMET, boucle=False),
    "descente": dict(images=DESCENTE, boucle=False),
    "chute": dict(images=CHUTE, boucle=True),
    "elan_c": dict(images=ELAN_C, boucle=False),
    "decollage_c": dict(images=DECOLLAGE_C, boucle=False),
    "montee_c": dict(images=MONTEE_C, boucle=True),
    "sommet_c": dict(images=SOMMET_C, boucle=False),
    "descente_c": dict(images=DESCENTE_C, boucle=False),
    "reception": dict(images=RECEPTION, boucle=False),
    "reception_course": dict(images=RECEPTION_COURSE, boucle=False),
    "reception_lourde": dict(images=RECEPTION_LOURDE, boucle=False),
    "arret": dict(images=ARRET, boucle=False),
    "arret_marche": dict(images=ARRET_MARCHE, boucle=False),
    "demi_tour": dict(images=DEMI_TOUR, boucle=False),
    "ruee": dict(images=RUEE, boucle=False),
    "glissade_mur": dict(images=GLISSADE_MUR, boucle=True),
    "glissade_cede": dict(images=GLISSADE_CEDE, boucle=True),
}
# la pointe de la capuche, image par image (capuche.POINTES)
import capuche as _cp
_cp.poser(ANIMATIONS)


# --- Export : une feuille (une rangée par animation) et sa description --------------------------------
def px_par_image(a):
    """Pas du jeu d'une animation au pas : il suit la foulée (corps.KF), sinon les pieds glisseraient."""
    import corps as co
    v = a.get("px_par_image", 0)
    kf = co.KF_COURSE if a["images"][0][0].get("foulee") == "course" else co.KF
    return round(v * kf, 3) if v else 0


def _retard_dos(a, i):
    """Décalage vertical de l'arme portée : la hauteur du col à l'image d'avant moins l'actuelle (±1 px)."""
    import anim_sepale as asp
    imgs = a["images"]
    if "dos" in imgs[i][0]:
        return 0                     # rebond dessiné pose par pose (réception lourde)
    if i == 0 and not a["boucle"]:
        return 0
    avant = asp.col_de(imgs[i - 1][0])[1]
    return max(-1, min(1, avant - asp.col_de(imgs[i][0])[1]))


def exporter(dossier, nom="heros_deplacements"):
    """Écrit <nom>.png et <nom>.json dans `dossier` ; rend les toiles (pour vérifier la palette)."""
    import json
    import os
    from PIL import Image
    import mouvement as mv
    n = max(len(a["images"]) for a in ANIMATIONS.values())
    feuille = Image.new("RGBA", (mv.W * n, mv.H * len(ANIMATIONS)), (0, 0, 0, 0))
    doc = {"taille_image": [mv.W, mv.H], "axe_x": mv.CX, "sol_y": mv.SOL,
           "note": "Une rangée par animation, le héros tourné vers la droite (retourner l'image pour la gauche). "
                   "Pieds en (axe_x, sol_y). Quand px_par_image est donné, l'image avance d'après la distance "
                   "parcourue (pas de glissade) ; sinon d'après durees_ms.",
           "animations": []}
    import anim_sepale as asp
    toiles = []
    for ligne, (an, a) in enumerate(ANIMATIONS.items()):
        for i, (pose, _) in enumerate(a["images"]):
            # le Sépale rangé dans le dos (anim_sepale.ARME_PORTEE), derrière l'image validée, sans la toucher ;
            # il suit le buste avec une image de retard (un pixel au plus), comme un objet sanglé
            t = asp.dessiner_porte(pose, _retard_dos(a, i))
            toiles.append(t)
            feuille.paste(t.image(), (i * mv.W, ligne * mv.H))
        doc["animations"].append({"nom": an, "ligne": ligne, "images": len(a["images"]), "boucle": a["boucle"],
                                  "durees_ms": [d or 70 for _, d in a["images"]],
                                  "px_par_image": px_par_image(a)})
    doc["attente_regard"], doc["entre_regards"] = ATTENTE_REGARD, ENTRE_REGARDS
    os.makedirs(dossier, exist_ok=True)
    feuille.save(os.path.join(dossier, nom + ".png"))
    with open(os.path.join(dossier, nom + ".json"), "w", encoding="utf-8") as fh:
        json.dump(doc, fh, ensure_ascii=False, indent=1)
    return toiles
