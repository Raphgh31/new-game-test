"""Tête fendue : le crâne du héros, ouvert en haut par une pousse (planche de design, 4e concept).

Le crâne est décrit en volume et « lancé de rayons » pixel par pixel (projection orthographique) :
  - un œuf : 22 px de large comme l'ancienne tête-bulbe, plus haut que large, un peu plus étroit vers le haut ;
  - deux pics : deux lobes en goutte (un de chaque côté de la fente), fondus dans l'œuf ;
  - la fente : un coin en V qui traverse le haut du crâne d'avant en arrière ;
  - la pousse : une tige qui sort du fond de la fente et deux feuilles (la gauche plus grande).

Repère du crâne (celui d'orientation.py) : x3 vers la gauche du personnage, y vers le bas, z3 vers l'avant.
La fente est un plan vertical ; u mesure l'écart à ce plan (u < 0 : pic gauche), w court le long de la fente.
Sur la référence, de côté, la fente n'était qu'une petite ligne : Raph veut deux pics nets sous tous les angles.
On triche donc comme un dessinateur : la fente suit en partie le regard (`suivi`), si bien qu'on la voit
presque de face à 18° comme sur le concept, et encore bien ouverte en profil. En jeu, la tête ne tourne que
de 25 à 45° : la triche ne se voit pas.
"""
import math
import numpy as np

# Variantes (planche K, 4 décembre). Unités : pixels ; y négatif = vers le haut, depuis le centre de la tête.
#   ry_haut / ry_bas : demi-hauteurs de l'œuf ; etroit : l'œuf s'amincit vers le haut (0 = ellipse) ;
#   carre_haut / carre_bas : exposant du profil (2 = ellipse, plus = épaules plus pleines) ;
#   pic_u : écart des pics à la fente ; pic_y, pic_r, pic_h, pic_w : centre, demi-largeur, demi-hauteur et
#   demi-longueur (le long de la fente) d'un lobe ; pointe : le lobe s'effile vers le haut (0 = rond) ;
#   galbe : profil des flancs des pics (1 = cône, < 1 = creusés comme une corne, > 1 = bombés) ;
#   raccord : rayon du congé entre l'œuf et les pics (grand = la corne naît en douceur du crâne) ;
#   pic_inc : inclinaison des pics (degrés ; négatif = vers la fente, demandé par Raph le 4 décembre) ;
#   fond : profondeur de la fente (y de la pointe du V) ; ouvre : demi-largeur ajoutée par pixel de hauteur ;
#   profil_h, profil_pointe, profil_inc : supplément de hauteur, de pointe et d'écart des pics à 90° ;
#   fond_sombre : on ne voit pas le fond à travers la fente (comme le concept : intérieur brun) ;
#   beta : orientation de la fente à 0° (degrés) ; suivi : part du regard que suit la fente (0 = rigide) ;
#   feuilles : (direction u, y, w ; longueur ; largeur) ; tige : hauteur de la tige au-dessus du fond ;
#   pousse : False = pas de plante (ni tige ni feuilles), le crâne seul ;
#   paroi : "peau" = la paroi de la fente dans les tons de la peau (sans tige), sinon dorée avec un fond brun.
BASE = dict(rx=11.0, rz=10.5, ry_haut=11.0, ry_bas=11.0, etroit=0.0, carre_haut=2.3, carre_bas=2.15,
            pic_u=5.0, pic_y=-7.5, pic_r=5.0, pic_h=6.2, pic_w=5.5, pointe=0.45, pic_inc=-10,
            galbe=1.0, raccord=2.5, fente_min=0.45, profil_h=1.0, profil_pointe=0.25, profil_inc=-4, fond_sombre=False,
            fond=-4.5, ouvre=0.22, beta=30, suivi=0.85,
            pousse=True, tige=13.5, feuilles=[((-1.0, -0.72, 0.2), 8.0, 3.8, 0.35), ((1.0, -0.5, -0.15), 6.5, 3.0, -0.3)])
VARIANTES = {
    # 4 décembre, 1er retour de Raph : fente plus étroite (ouvre 0,34 → 0,22), pics plus proches, penchés vers
    # la fente (pic_inc +8 → −10), 1 px plus hauts (pic_h 5,2 → 6,2) ; la profondeur de la fente ne change pas.
    # 2e retour (« un mix entre corne et fente », comme Hornet de Silksong, en bien plus court) : le crâne garde
    # ses épaules rondes (carre_haut 2,6), les pics s'effilent en petites cornes qui partent du dessus de la tête
    # (pointe 0,8, pic_h 7,2), la fente est étroite dès sa base (ouvre 0,14 ; fente_min 0,35).
    "A": dict(carre_haut=2.6, pointe=0.8, pic_h=7.2, pic_y=-8.0, ouvre=0.14, fente_min=0.35, tige=15.0,
              galbe=0.7),                                                                          # retenue
    "A_cone": dict(carre_haut=2.6, pointe=0.8, pic_h=7.2, pic_y=-8.0, ouvre=0.14, fente_min=0.35, tige=15.0),
    "A_corne": dict(carre_haut=2.6, pointe=0.85, pic_h=7.2, pic_y=-8.0, ouvre=0.14, fente_min=0.35, tige=15.0,
                    galbe=0.55),                                                  # cornes plus fines (« oreilles »)
    # 4 décembre, choix de Raph dans le balayage « h1 » (étiquette « H1F10 corner R3,6 H 7.5 raccord 3.5 » ;
    # la valeur réelle était pic_h 7,0) : pics plus proches (pic_u 3,8) et plus fins (pic_r 3,6), crâne moins haut,
    # raccord doux (3,5). Sans plante, pour régler le problème de hauteur. À METTRE PAR DÉFAUT (VARIANTE = "h1")
    # en même temps que le corps compacté : voir docs/reprise-personnages.md, « Prochaine tâche ».
    # Sans la tige, la paroi dorée de la fente descendait en traînée sur le front (« fissure ») : elle prend les
    # tons de la peau (paroi="peau"), un pli d'ombre ; même profondeur, même silhouette. Essais : fond −6 (la
    # traînée reste à 90°), −7 (propre, mais fente moins profonde et cornes moins séparées), −8. "h1_or" : la paroi
    # d'origine.
    "h1": dict(tige=15.0, ry_haut=10.0, pic_u=3.8, pic_y=-8.0, pic_r=3.6, pic_h=7.0, pointe=0.65, pic_inc=-6,
               raccord=3.5, ouvre=0.16, fente_min=0.3, pousse=False, paroi="peau"),
    "h1_or": dict(tige=15.0, ry_haut=10.0, pic_u=3.8, pic_y=-8.0, pic_r=3.6, pic_h=7.0, pointe=0.65, pic_inc=-6,
                  raccord=3.5, ouvre=0.16, fente_min=0.3, pousse=False),
    "h1_f7": dict(tige=15.0, ry_haut=10.0, pic_u=3.8, pic_y=-8.0, pic_r=3.6, pic_h=7.0, pointe=0.65, pic_inc=-6,
                  raccord=3.5, ouvre=0.16, fente_min=0.3, pousse=False, fond=-7.0),
    "h1_pousse": dict(tige=15.0, ry_haut=10.0, pic_u=3.8, pic_y=-8.0, pic_r=3.6, pic_h=7.0, pointe=0.65,
                      pic_inc=-6, raccord=3.5, ouvre=0.16, fente_min=0.3),        # la même avec la plante
    "A1": dict(),                                                      # 1er retour : pics arrondis, fente étroite
    "D": dict(carre_haut=2.6, pointe=0.8, pic_h=7.2, pic_y=-8.0, ouvre=0.14, fente_min=0.35, tige=15.0,
              galbe=0.7, fond_sombre=True),                            # A, fente bouchée (intérieur sombre)
    "E": dict(carre_haut=2.6, pointe=0.8, pic_h=7.2, pic_y=-8.0, ouvre=0.14, fente_min=0.35, tige=15.0,
              galbe=0.7, suivi=0.0, beta=40),                          # A sans triche (fente rigide)
    # pousse tassée : 67 px au lieu de 70 (les feuilles se posent sur les pics, moins lisible)
    "compacte": dict(carre_haut=2.6, pointe=0.8, pic_h=7.2, pic_y=-8.0, ouvre=0.14, fente_min=0.35, galbe=0.7,
                     pousse=True, tige=13.5, feuilles=[((-1.0, -0.55, 0.2), 7.0, 3.6, 0.35), ((1.0, -0.38, -0.15), 5.5, 2.8, -0.3)]),
    # première proposition : fente en V large, pics écartés et penchés vers l'extérieur
    "avant": dict(pic_u=5.0, pic_h=5.2, pic_inc=8, pointe=0.3, ouvre=0.34, fente_min=0.35, tige=12.5,
                  profil_h=1.6, profil_pointe=0.35, profil_inc=6,
                  feuilles=[((-1.0, -0.62, 0.2), 9.5, 4.4, 0.25), ((1.0, -0.36, -0.15), 7.5, 3.6, -0.2)]),
}
VARIANTE = "h1"


def params(nom=None):
    return dict(BASE, **VARIANTES[nom or VARIANTE])


def _smin(a, b, k):
    h = np.clip(k - np.abs(a - b), 0, None)
    return np.minimum(a, b) - h * h / (4 * k)


def _repere(P, a):
    """Orientation de la fente (radians) pour une tête vue à l'angle a (degrés)."""
    b = P["beta"] + P["suivi"] * (a - P["beta"])
    return math.radians(b)


def champ(P, beta, x3, y, z3, detail=False):
    """Fonction implicite (≈ distance en px, négative dedans)."""
    cb, sb = math.cos(beta), math.sin(beta)
    u = x3 * cb + z3 * sb
    w = -x3 * sb + z3 * cb
    # l'œuf
    ry = np.where(y < 0, P["ry_haut"], P["ry_bas"])
    p = np.where(y < 0, P["carre_haut"], P["carre_bas"])
    s = 1 + P["etroit"] * np.minimum(y, 0) / P["ry_haut"]
    r = np.sqrt((x3 / (P["rx"] * s)) ** 2 + (z3 / (P["rz"] * s)) ** 2)
    q = (r ** p + np.abs(y / ry) ** p) ** (1 / p)
    f = (q - 1) * 10.5
    # les deux pics : gouttes inclinées vers l'extérieur
    for cote in (-1, 1):
        inc = math.radians(P["pic_inc"]) * cote
        du, dy = u - cote * P["pic_u"], y - P["pic_y"]
        lu = du * math.cos(inc) + dy * math.sin(inc)
        ly = -du * math.sin(inc) + dy * math.cos(inc)
        tt = np.clip(-ly / P["pic_h"], 0, 1)                 # 0 au centre du lobe, 1 à la pointe
        sp = 1 - P["pointe"] * tt ** P["galbe"]               # galbe < 1 : flancs creusés (corne)
        sp = np.maximum(sp, 0.05)
        ql = np.sqrt((lu / (P["pic_r"] * sp)) ** 2 + (w / (P["pic_w"] * sp)) ** 2 + (ly / P["pic_h"]) ** 2)
        f = _smin(f, (ql - 1) * P["pic_r"], P["raccord"])
    # la fente : un coin en V
    demi = (P["fond"] - y) * P["ouvre"] + np.where(y < P["fond"], P["fente_min"], 0)
    fente = demi - np.abs(u)
    tot = np.maximum(f, fente)
    if detail:
        return tot, fente >= f
    return tot


def selon_angle(P, a):
    """Exagération de côté : les pics grandissent et s'effilent quand la tête tourne (maximum à 90°)."""
    k = abs(math.sin(math.radians(a)))
    return dict(P, pic_h=P["pic_h"] + P["profil_h"] * k, pointe=P["pointe"] + P["profil_pointe"] * k,
                pic_inc=P["pic_inc"] + P["profil_inc"] * k)


def lancer(P, V, hx, hy, w, h, a):
    """Lance un rayon par pixel : masque, profondeur, normale (écran) et « dans la fente »."""
    beta = _repere(P, a)
    x0, x1 = int(hx - 18), int(hx + 19)
    y0, y1 = int(hy - 22), int(hy + 14)
    xs = np.arange(x0, x1) + 0.5 - hx
    ys = np.arange(y0, y1) + 0.5 - hy
    zs = np.arange(16, -16, -0.25)
    X, Y, Z = np.meshgrid(xs, ys, zs, indexing="ij")          # (nx, ny, nz)
    x3 = X * V.c - Z * V.s
    z3 = X * V.s + Z * V.c
    F = champ(P, beta, x3, Y, z3)
    dedans = F <= 0
    touche = dedans.any(axis=2)
    k = np.argmax(dedans, axis=2)
    ix, iy = np.nonzero(touche)
    Xh, Yh, Zh = xs[ix], ys[iy], zs[k[ix, iy]]
    # normale : gradient du champ au point touché
    e = 0.35
    def g(dx, dy, dz):
        x3_ = (Xh + dx) * V.c - (Zh + dz) * V.s
        z3_ = (Xh + dx) * V.s + (Zh + dz) * V.c
        return champ(P, beta, x3_, Yh + dy, z3_)
    nX = g(e, 0, 0) - g(-e, 0, 0)
    nY = g(0, e, 0) - g(0, -e, 0)
    nZ = g(0, 0, e) - g(0, 0, -e)
    n = np.sqrt(nX ** 2 + nY ** 2 + nZ ** 2) + 1e-9
    x3h = Xh * V.c - Zh * V.s
    z3h = Xh * V.s + Zh * V.c
    _, dans_fente = champ(P, beta, x3h, Yh, z3h, detail=True)
    m = np.zeros((h, w), bool)
    prof = np.full((h, w), -99.0)
    nrm = np.zeros((h, w, 3))
    fen = np.zeros((h, w), bool)
    px, py = ix + x0, iy + y0
    ok = (px >= 0) & (px < w) & (py >= 0) & (py < h)
    px, py = px[ok], py[ok]
    m[py, px] = True
    prof[py, px] = Zh[ok]
    nrm[py, px] = np.stack([nX / n, nY / n, nZ / n], axis=1)[ok]
    fen[py, px] = dans_fente[ok]
    return m, prof, nrm, fen, beta


def vers_ecran(V, beta, u, y, w):
    """Point du repère de la fente → (X, Y, Z) à l'écran, relatif au centre de la tête."""
    cb, sb = math.cos(beta), math.sin(beta)
    x3 = u * cb - w * sb
    z3 = u * sb + w * cb
    return V.x(x3, z3), y, V.z(x3, z3)
