"""Ce qu'on peut atteindre dans chaque salle du Hameau des Ronces : vérification grossière, sur la grille des tuiles.

python3 outils/atteignable.py [salle …]

Pour le guide des salles (docs/hameau-guide.md) et après une retouche de salles.py : depuis chaque entrée (sorties,
arrivées des portes, départ), on cherche les appuis atteignables avec les sauts du héros, puis on dit quels
souvenirs, portes, choses à observer et sorties restent hors d'atteinte, et s'il y a des pièges (des appuis\nd'où l'on ne rejoint plus aucune sortie ni porte). Modèle prudent : saut de 5 tuiles au plus,
9 tuiles de portée (plus en tombant), pas de saut mural, corps de 3 tuiles (boîte de 37 px ; 2 accroupi, en marchant seulement), on
traverse les plateformes « = » par en dessous. Ce n'est pas la physique du jeu : le test qui fait foi pour les
passages reste outils/test_region.gd ; ceci signale ce qu'il faut aller regarder.
"""
import json
import pathlib
import sys
from collections import deque

SALLES = pathlib.Path(__file__).resolve().parent.parent / "apercu-jeu" / "monde" / "hameau" / "salles"
SAUT, PORTEE, CORPS = 5, 9, 3


class Salle:
    def __init__(self, sid):
        self.d = json.loads((SALLES / f"salle_{sid}.json").read_text(encoding="utf-8"))
        self.g = self.d["grille"]
        self.h, self.w = len(self.g), len(self.g[0])
        self.ouvert = set()          # cases hors salle par où l'on passe (sorties)
        for s in self.d["sorties"]:
            a, b = int(s["debut"] // 16), int((s["fin"] - 1) // 16)
            for i in range(a, b + 1):
                self.ouvert.add({"gauche": (-1, i), "droite": (self.w, i), "haut": (i, -1),
                                 "bas": (i, self.h)}[s["cote"]])

    def c(self, x, y):
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.g[y][x]
        return "." if (x, y) in self.ouvert or y < 0 else "#"

    def bloque(self, x, y):
        return self.c(x, y) == "#"

    def sol(self, x, y):
        return self.c(x, y) in "#=abcd" and not (y >= self.h and (x, y) in self.ouvert)

    def libre(self, x, f, n=CORPS):
        return all(not self.bloque(x, f - i) for i in range(n))

    def debout(self, x, f, n=CORPS):
        """Le héros peut se tenir les pieds dans la case (x, f), posée sur la case du dessous."""
        return 0 <= x < self.w and self.sol(x, f + 1) and not self.bloque(x, f) and self.libre(x, f, n)

    def chute(self, x, f):
        """Où l'on retombe en lâchant tout depuis (x, f) ; None si l'on sort par le bas."""
        while f < self.h:
            if self.debout(x, f, 2):
                return f
            if self.bloque(x, f + 1) and not self.sol(x, f + 1):
                return None
            f += 1
        return None

    def voisins(self, x, f):
        n = []
        for dx in (-1, 1):                                 # marcher (accroupi s'il le faut), pentes
            for df in (0, -1, 1):
                if self.debout(x + dx, f + df, 2):
                    n.append((x + dx, f + df))
            if not self.sol(x + dx, f + 1) and not self.bloque(x + dx, f) and self.libre(x + dx, f, 2):
                g = self.chute(x + dx, f)                  # descendre d'un rebord
                if g is not None:
                    n.append((x + dx, g))
        if not self.libre(x, f):                           # accroupi : pas de saut
            return n
        for x2 in range(x - PORTEE - 6, x + PORTEE + 7):  # sauter : monter, passer, redescendre
            if not 0 <= x2 < self.w:
                continue
            for f2 in range(f - SAUT, self.h):
                if (x2, f2) == (x, f) or not self.debout(x2, f2):
                    continue
                portee = PORTEE + max(0, (f2 - f) // 2)
                if abs(x2 - x) > portee:
                    continue
                if self._trajet(x, f, x2, f2):
                    n.append((x2, f2))
        return n

    def _trajet(self, x, f, x2, f2):
        # monter en x jusqu'à fa, passer à l'horizontale, puis monter ou descendre en x2 (approche d'une courbe)
        for fa in range(max(f - SAUT, -1), max(f, f2) + 1):
            if min(fa, f2) < f - SAUT:
                continue
            if all(self.libre(x, k) for k in range(fa, f + 1)) \
                    and all(self.libre(k, fa) for k in range(min(x, x2), max(x, x2) + 1)) \
                    and all(self.libre(x2, k) for k in range(min(fa, f2), max(fa, f2) + 1)):
                return True
        return False

    def entrees(self):
        e = []
        for nom, (px, py) in self.d["arrivees"].items():
            x, f = int(px // 16), int(py // 16) - 1
            g = self.chute(x, f)
            e.append((nom, (x, g if g is not None else f)))
        for s in self.d["sorties"]:
            a, b = int(s["debut"] // 16), int((s["fin"] - 1) // 16)
            if s["cote"] in ("gauche", "droite"):
                x = 0 if s["cote"] == "gauche" else self.w - 1
                g = self.chute(x, b)
                if g is not None:
                    e.append(("depuis " + s["vers"], (x, g)))
            elif s["cote"] == "haut":
                g = self.chute((a + b) // 2, 0)
                if g is not None:
                    e.append(("depuis " + s["vers"], ((a + b) // 2, g)))
            else:                                          # par le bas : on arrive sur le sol mince du trou
                for f in range(self.h - 1, 0, -1):
                    pos = [(x, f) for x in range(a - 3, b + 4) if self.debout(x, f)]
                    if pos:
                        e.append(("depuis " + s["vers"], pos[0]))
                        break
        return e

    def parcours(self, depart):
        vu, file = {depart}, deque([depart])
        while file:
            p = file.popleft()
            for q in self.voisins(*p):
                if q not in vu:
                    vu.add(q)
                    file.append(q)
        return vu

    def atteint(self, vu, px, py, dx=2, dy=3):
        x, y = px / 16, py / 16
        return any(abs(a + 0.5 - x) <= dx and -dy <= (y - (f + 1)) <= dy for a, f in vu)

    def sortie_atteinte(self, vu, s):
        a, b = int(s["debut"] // 16), int((s["fin"] - 1) // 16)
        cote = s["cote"]
        for x, f in vu:
            if cote == "gauche" and x <= 1 and a - SAUT <= f <= b + 1:
                return True
            if cote == "droite" and x >= self.w - 2 and a - SAUT <= f <= b + 1 and f >= a - 1 - SAUT:
                return True
            if cote == "haut" and a - 1 <= x <= b + 1 and f <= SAUT + 1:
                return True
            if cote == "bas" and a - 2 <= x <= b + 2 and any(
                    self.chute(k, f) is None for k in range(a, b + 1) if abs(k - x) <= 2 and self.libre(k, f, 2)):
                return True
        return False

    def bilan(self, vu):
        manque = []
        for s in self.d["souvenirs"]:
            if not self.atteint(vu, s["x"], s["y"]):
                manque.append(f"souvenir « {s['nom']} »")
        for o in self.d["observables"]:
            if not self.atteint(vu, o["x"], o["y"]):
                manque.append(f"à observer ({o['x']:.0f}, {o['y']:.0f})")
        for p in self.d["portes"]:
            if not self.atteint(vu, p["x"], p["y"]):
                manque.append(f"porte vers {p['vers']}")
        for s in self.d["sorties"]:
            if not self.sortie_atteinte(vu, s):
                manque.append(f"sortie vers {s['vers']}")
        return manque

    def pieges(self, tout):
        """Les appuis atteignables d'où l'on ne peut plus rejoindre aucune sortie ni aucune porte."""
        inverse = {p: [] for p in tout}
        for p in tout:
            for q in self.voisins(*p):
                if q in inverse:
                    inverse[q].append(p)
        issues = [p for p in tout if any(self.sortie_atteinte({p}, s) for s in self.d["sorties"])
                  or any(self.atteint({p}, porte["x"], porte["y"]) for porte in self.d["portes"])]
        bon, file = set(issues), deque(issues)
        while file:
            for r in inverse[file.popleft()]:
                if r not in bon:
                    bon.add(r)
                    file.append(r)
        return sorted(tout - bon)


def main(ids):
    for sid in ids:
        s = Salle(sid)
        tout = set()
        lignes = []
        for nom, p in s.entrees():
            vu = s.parcours(p)
            tout |= vu
            m = s.bilan(vu)
            lignes.append(f"   depuis {nom:16} : " + ("tout" if not m else "manque " + ", ".join(m)))
        m = s.bilan(tout)
        print(f"{sid} {s.d['nom']:28} " + ("tout est atteignable" if not m else "JAMAIS : " + ", ".join(m)))
        piege = s.pieges(tout)
        if piege:
            print(f"   PIÈGE : {len(piege)} appuis sans retour, par exemple (colonne, ligne des pieds) {piege[:4]}")
        for ligne in lignes:
            print(ligne)


if __name__ == "__main__":
    main(sys.argv[1:] or [f"{i:02d}" for i in range(1, 31)])
