"""Poses du héros vues de côté (tourné vers la droite), avec ou sans ombrelle.

Le corps de côté reprend la vue de trois-quarts ; chaque pose ne règle que
quelques paramètres : décalage, inclinaison, vent dans la cape, jambes, bras,
regard, ombrelle. Cellule 96 × 96, pieds sur y = 93, axe x = 48.
"""
from moteur import Toile
import heros as h
import ombrelle as omb

CX, SOL, Y0, Y1, HY = h.CX, h.SOL, h.Y0, h.Y1, h.HY

# Cape vue de côté (repère : axe CX, épaules Y0, ourlet Y1)
TUNIQUE = [(-4, 6), (7, 6), (9, 25), (3, 26), (-3, 25)]
PAN_ARRIERE = [(3, 0), (-8, 1), (-11, 9), (-16, 26), (-11, 24), (-6, 25), (-1, 24), (1, 14), (1, 7)]
PAN_AVANT = [(4, 0), (9, 1), (11, 10), (12, 25), (9, 23), (6, 24), (5, 9)]
LISERE = [(1, 7), (1, 14), (-1, 24)]
PLIS = [[(-6, 7), (-9, 23)], [(-2, 9), (-3, 23)]]


class Pose:
    def __init__(self, **k):
        self.dx = k.get("dx", 0)
        self.dy = k.get("dy", 0)
        self.pente = k.get("pente", 0.0)      # inclinaison du buste vers l'avant
        self.vent = k.get("vent", 0)          # la cape part vers l'arrière
        self.levee = k.get("levee", 0)        # l'ourlet arrière se soulève
        self.sol_cape = k.get("sol_cape", None)  # l'ourlet s'écrase au sol (assis)
        self.jambes = k.get("jambes", [])     # [(hanche, genou, pied, sens), …] arrière puis avant
        self.bras_ar = k.get("bras_ar")       # (épaule, coude, main) derrière la cape
        self.bras_av = k.get("bras_av")       # (épaule, coude, main) devant
        self.expr = k.get("expr", "neutre")
        self.regard = k.get("regard", (0, 0))
        self.tete_d = k.get("tete_d", (0, 0))
        self.petales_vent = k.get("petales_vent", 0)
        self.ombrelle = k.get("ombrelle")     # (fonction, « arriere » | « avant »)
        self.rayons = k.get("rayons")
        self.jambes_devant = k.get("jambes_devant", False)  # jambes tendues hors de la cape

    def T(self, x, y):
        """Repère cape → toile : inclinaison, vent, soulèvement."""
        w = max(0.0, min(1.0, y / 25))
        arr = 1.0 if x < 2 else 0.35
        X = CX + x + self.dx + self.pente * (25 - y) - self.vent * w ** 1.5 * arr
        Y = Y0 + y + self.dy - self.levee * w * w * arr
        if self.sol_cape is not None:
            Y = min(Y, self.sol_cape)
        return (round(X), round(Y))

    def haut(self):
        """Position du haut du buste (col)."""
        return self.T(0, 0)


def dessiner(P):
    t = Toile(h.W, h.H)
    if P.ombrelle and P.ombrelle[1] == "arriere":
        P.ombrelle[0](t)
    if P.bras_ar:
        h.bras(t, *P.bras_ar)
    if not P.jambes_devant:
        for hanche, genou, pied, sens in P.jambes:
            h.jambe(t, hanche, genou, pied, sens)
    h.pan(t, [P.T(*p) for p in TUNIQUE], "tunique", ombre=0.35, lisiere=False)
    h.pan(t, [P.T(*p) for p in PAN_ARRIERE], ombre=0.2,
          liseres=[[P.T(*p) for p in LISERE]], plis=[[P.T(*p) for p in pl] for pl in PLIS])
    h.pan(t, [P.T(*p) for p in PAN_AVANT], ombre=0.5)
    if P.jambes_devant:
        for hanche, genou, pied, sens in P.jambes:
            h.jambe(t, hanche, genou, pied, sens)
    cx0, y0 = P.haut()
    h.medaillon(t, cx0 + 2, y0 + 7)
    h.col_roule(t, "tq", cx0, y0 - 2)
    h.cou(t, cx0 + 1, y0 - 2)
    hx = cx0 + P.tete_d[0]
    hy = HY + (y0 - Y0) + P.tete_d[1]
    if P.bras_av and P.ombrelle and P.ombrelle[1] == "sous_tete":
        P.ombrelle[0](t)
    h.tete(t, "tq", hx, hy, P.expr, vent=P.petales_vent, regard=P.regard)
    if P.bras_av:
        h.bras(t, *P.bras_av)
    if P.ombrelle and P.ombrelle[1] == "avant":
        P.ombrelle[0](t)
    if P.rayons:
        P.rayons(t)
    t.contour()
    return t


def J(hx, hy, gx, gy, px, py, sens=1):
    return ((CX + hx, hy), (CX + gx, gy), (CX + px, py), sens)


DEBOUT = [J(-4, 82, -5, 87, -5, SOL, -1), J(3, 82, 4, 87, 4, SOL)]

POSES = {
    # --- déplacements -------------------------------------------------------------
    "marche_1": dict(vent=2, pente=0.04, jambes=[J(-2, 82, -4, 87, -7, SOL), J(2, 82, 5, 87, 7, SOL)]),
    "marche_2": dict(dy=-1, vent=3, pente=0.04, jambes=[J(0, 81, 2, 86, -1, 91), J(1, 81, 1, 87, 0, SOL)]),
    "marche_3": dict(vent=2, pente=0.04, jambes=[J(2, 82, 5, 87, 7, SOL), J(-2, 82, -4, 87, -7, SOL)]),
    "marche_4": dict(dy=-1, vent=3, pente=0.04, jambes=[J(1, 81, 1, 87, 0, SOL), J(0, 81, 3, 86, 1, 91)]),
    "course_1": dict(dy=-1, pente=0.22, vent=7, levee=3, petales_vent=-10, expr="determine",
                     jambes=[J(-2, 80, -6, 85, -11, 88), J(2, 80, 8, 84, 7, 91)]),
    "course_2": dict(dy=1, pente=0.2, vent=6, levee=2, petales_vent=-8, expr="determine",
                     jambes=[J(-1, 82, 1, 87, -1, SOL), J(1, 82, 5, 85, 3, 89)]),
    "course_3": dict(dy=-2, pente=0.22, vent=8, levee=4, petales_vent=-12, expr="determine",
                     jambes=[J(2, 79, 8, 83, 7, 90), J(-2, 79, -6, 84, -11, 87)]),
    "course_4": dict(dy=1, pente=0.2, vent=6, levee=2, petales_vent=-8, expr="determine",
                     jambes=[J(1, 82, 5, 85, 3, 89), J(-1, 82, 1, 87, -1, SOL)]),
    # --- attitudes -------------------------------------------------------------------
    "debout": dict(jambes=DEBOUT),
    "accroupi": dict(dy=8, pente=0.06, vent=2, sol_cape=SOL - 1, regard=(1, 0),
                     jambes=[J(-3, 88, 1, 88, -1, SOL), J(1, 88, 6, 89, 5, SOL)]),
    "assis": dict(dy=11, vent=4, sol_cape=SOL, expr="neutre", tete_d=(0, 1), regard=(1, 0),
                  jambes_devant=True,
                  jambes=[J(4, 90, 9, 85, 11, 92), J(6, 90, 12, 86, 14, 92)],
                  bras_av=((CX + 5, 77), (CX + 9, 82), (CX + 11, 85))),
    "regard_haut": dict(jambes=DEBOUT, tete_d=(-1, -1), regard=(1, -3), expr="curieux"),
    "tete_inclinee": dict(jambes=DEBOUT, tete_d=(1, 0), expr="curieux", regard=(0, 1)),
    "surprise": dict(dy=-3, expr="etonne", petales_vent=0,
                     jambes=[J(-4, 79, -5, 84, -6, 90, -1), J(3, 79, 4, 84, 5, 90)],
                     bras_ar=((CX - 6, 64), (CX - 11, 66), (CX - 13, 62)),
                     bras_av=((CX + 6, 64), (CX + 11, 66), (CX + 13, 62))),
    "triste": dict(dy=1, jambes=DEBOUT, tete_d=(1, 2), expr="triste", regard=(0, 1)),
}


def _p(**k):
    return k


# --- ombrelle ---------------------------------------------------------------------------
POSES.update({
    "ombrelle_fermee": dict(jambes=DEBOUT,
                            bras_av=((CX + 5, 64), (CX + 9, 68), (CX + 11, 64)),
                            ombrelle=(lambda t: omb.fermee(t, CX + 12, 64, 90, cote=-1), "avant")),
    "ombrelle_ouverte": dict(jambes=DEBOUT, regard=(1, -1),
                             bras_av=((CX + 5, 64), (CX + 10, 60), (CX + 12, 53)),
                             ombrelle=(lambda t: omb.ouverte(t, CX + 12, 54, -96, dessous=2), "avant")),
    "ombrelle_epaule": dict(jambes=[J(-2, 82, -4, 87, -7, SOL), J(2, 82, 5, 87, 7, SOL)], vent=2,
                            bras_av=((CX + 5, 64), (CX + 8, 68), (CX + 8, 70)),
                            ombrelle=(lambda t: omb.fermee(t, CX + 9, 70, -152, cote=-1), "sous_tete")),
    "parade": dict(dy=3, pente=0.1, vent=3, expr="concentre",
                   jambes=[J(-3, 84, -7, 88, -9, SOL), J(2, 84, 6, 88, 6, SOL)],
                   bras_av=((CX + 6, 66), (CX + 9, 70), (CX + 13, 70)),
                   ombrelle=(lambda t: omb.ouverte(t, CX + 13, 70, -4, dessous=2), "avant")),
    "attaque": dict(dy=3, pente=0.25, vent=6, levee=2, expr="determine", petales_vent=-8,
                    jambes=[J(-3, 84, -9, 88, -14, SOL), J(2, 84, 8, 87, 9, SOL)],
                    bras_av=((CX + 7, 66), (CX + 12, 68), (CX + 16, 68)),
                    ombrelle=(lambda t: omb.fermee(t, CX + 16, 68, 0), "avant")),
    "eblouir": dict(jambes=DEBOUT, expr="determine", regard=(1, 0),
                    bras_av=((CX + 5, 64), (CX + 10, 60), (CX + 13, 54)),
                    ombrelle=(lambda t: omb.ouverte(t, CX + 13, 55, -52, dessous=4, eclat=True), "avant"),
                    rayons=lambda t: omb.rayons(t, CX + 33, 42, 15, n=5, long=9)),
    "vol_plane": dict(dy=-9, vent=-2, levee=-5, expr="neutre", regard=(0, -1), petales_vent=6,
                      jambes=[J(-3, 73, -4, 78, -5, 84, -1), J(2, 73, 2, 78, 2, 84)],
                      bras_av=((CX + 4, 55), (CX + 7, 46), (CX + 6, 37)),
                      ombrelle=(lambda t: omb.ouverte(t, CX + 6, 37, -92, dessous=3), "avant")),
})


def pose(nom):
    return dessiner(Pose(**POSES[nom]))
