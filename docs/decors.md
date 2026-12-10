# Décors

*Ouvert le 10 décembre 2026, après deux essais de paysage peints par code. La méthode détaillée (briques,
réglages, pièges) est dans le skill `atelier-decors` (`.claude/skills/atelier-decors/SKILL.md`).*

## Les deux essais
| Essai | Fichiers | Ce que c'était |
|---|---|---|
| Forêt et lac au coucher du soleil | `art/decors/essais/foret_lac.py` → `foret-lac.png` | Restitution d'une image de référence (`foret-lac-reference.png`), une dizaine de passes |
| Rivière au coucher du soleil | `art/decors/essais/riviere.py` → `riviere.png` | Scène **inventée** : même ambiance, composition entièrement nouvelle (soleil bas à gauche, rivière en S, crête boisée, grand sapin seul, arbre mort, branche qui entre par le haut, îlot, oiseaux), trois passes |

Les deux sont au format du jeu (960×540, pixels entiers, ~55-60 couleurs, aucun flou).

## Verdict de Raph (10 décembre) — à garder
- **L'eau au coucher du soleil est la priorité absolue à conserver**, surtout celle de la forêt et du lac
  (`foret_lac.py`) : le reflet de la scène en miroir, décalé par rangées, assombri puis ramené à la palette de
  l'eau, avec ses tirets clairs. « Elle fait de beaux reflets. » Ne pas changer cette recette sans qu'il le
  demande.
- **Les arbres du fond**, ombragés et tamisés dans la brume (rangées de sapins en dents de scie, perspective
  aérienne, brume au pied, ombre sous les étages, liseré côté soleil) : « vraiment excellent ».
- **Les arbres de premier plan** (troncs presque noirs à bande rouge, masses d'aiguilles éclairées par plaques
  sur le dessus) : « plutôt très bien », précision à garder. Les faire **un peu plus propres et simples** :
  moins de pixels isolés, formes plus lisibles, même esprit.
- **Les buissons de devant** : « un peu bizarres », pixels peu naturels (amas de touffes à lobes, lumière sur
  chaque touffe). Ça passe, mais c'est le point à reprendre en premier.
- La scène inventée a montré qu'on peut **composer des paysages originaux** avec ces briques, pas seulement
  recopier une image.

## En suspens
- Palette des décors (les personnages ont 20 couleurs ; les essais en ont ~55-60) : à fixer avec Raph.
- Plans séparés pour le parallaxe (un PNG par plan) et raccords des fonds qui défilent.
- Affichage des essais dans Godot (une copie de la forêt est dans `apercu-jeu/essais/`, pas encore de scène).
- Les fonctions sont recopiées d'un script à l'autre : en faire un module commun (`art/decors/briques.py`)
  quand on commencera les vrais décors.

## Le lieu de départ (10 décembre, après-midi) : convertir plutôt que repeindre
Premier vrai décor du jeu, d'après une référence de Raph (cabane au bord de la gorge) : la référence est **convertie**
en pixel art puis découpée en six plans de parallaxe, au lieu d'être repeinte par code (le premier essai repeint a été
écarté : moins fidèle, incohérent). Détail, méthode et ce qui reste imparfait → `docs/premier-monde.md` ; scripts dans
`art/decors/depart/` ; méthode dans le skill `atelier-decors` (« peindre ou convertir ? »).

## Le lieu de départ, version du soir : un écran, trois plans, allégé, boîte d'éléments
Après le retour de Raph : un seul écran ; trois plans nets (fond ±10 px, milieu ±5 px, premier plan fixe), chaque
objet entier dans le sien ; image restituée allégée (moins de fleurs et de petits objets, pixels inchangés) ; une
**boîte d'éléments** réutilisables (`art/decors/boite/aube/`) pour composer les autres salles de l'aube.
→ `docs/premier-monde.md`.
