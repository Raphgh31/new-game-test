# Personnages : planches et sprites

La bible graphique est dans [`docs/personnages.md`](../../docs/personnages.md).

```
art/personnages/
  outils/     générateur Python (Pillow + NumPy)
  planches/   planches de référence 0, A à I, essai d'échelle 960 × 540, aperçu Steam Deck
  sprites/    feuilles de sprites (cellules 96 × 96), images seules, feuilles.json
```

Tout se régénère en quelques secondes :

```bash
cd art/personnages/outils && python3 planches.py
```

| Fichier | Rôle |
|---|---|
| `moteur.py` | palette de 20 couleurs, masques, ombrage en bandes, contour, agrandissement au plus proche |
| `yeux.py` | yeux de l'espèce et les 12 expressions ; yeux du héros d'après la référence (variantes A, B, C, planche C2) |
| `heros.py` | le héros : tête, pétales, rousseurs, col, cape, vues face / ¾ / profil / dos |
| `poses.py` | poses de côté (marche, course, attitudes, ombrelle) |
| `ombrelle.py` | l'ombrelle, fermée ou ouverte, à n'importe quel angle |
| `mouvement.py` | le héros en mouvement, vu de côté : dessine une pose (tête du gabarit, cape, jambes articulées) |
| `anim_heros.py` | les animations de déplacement, pose par pose, et leur export (planche I, `heros_deplacements`) |
| `orientation.py` | la pose de base de chacun « en volume », sous n'importe quel angle (planches A, B, C, G, sprites) |
| `peuple.py` | gabarit de l'espèce pour les études (planche D) |
| `planches.py` | planches, feuilles de sprites, vérification de la palette |
| `apercu.py` | aperçu de travail sur fond sombre et clair |

Pour modifier un personnage, changer ses paramètres dans `orientation.py` (pose de base), `poses.py` (poses) ou `peuple.py` (études), puis relancer `planches.py`. Ne jamais retoucher les PNG à la main : ils seraient écrasés.
