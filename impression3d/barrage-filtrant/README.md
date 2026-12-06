# Barrage amovible introduit par un trou de panier (impression 3D)

Petit barrage qui se pose **dans le dernier trou de panier d'un tube, côté sortie**, sans démonter le tube ni le manchon. Il retient une **lame d'eau** dans le tube pendant **1 à 2 semaines après le repiquage**, le temps que les racines descendent jusqu'au film d'eau. On le retire ensuite par le même trou.

![Ensemble](apercu_ensemble.png)

## Principe

| Pièce | Matériau | Rôle |
|---|---|---|
| **Barrage** : segment de disque (moins d'un demi-disque) avec un bossage à trou carré sur la crête | **TPU 95A** (souple) | retient l'eau jusqu'à la crête. Il est **0,6 mm plus grand que l'intérieur du tube** : son arc frotte contre la paroi, c'est ce serrage qui fait l'étanchéité. Sa souplesse permet de le plier en U pour le passer par le trou Ø51 |
| **Tige-bouchon** : tige carrée 6 × 6 mm, collerette Ø49,5 et chapeau Ø60 | **PETG** | se plante dans le bossage, se centre dans le trou de panier, tient le barrage droit et en travers du tube, ferme le trou (lumière, algues) et sert à le retirer |

Pourquoi du TPU et pas un barrage rigide : un disque rigide doit avoir du jeu pour passer et tourner dans le tube. Avec 0,5 mm de jeu sur le pourtour, la fuite estimée est d'environ **1,7 L/min** sous 45 mm d'eau, soit autant que le débit d'un tube : la lame ne se formerait pas. Le TPU en léger serrage ferme ce jeu.

**Pas de grille filtrante** : une grille au-dessus de la crête ferait dépasser le demi-disque, et la pièce ne passerait plus par le trou. L'eau passe par-dessus la crête, à l'air libre. Le collecteur et la descente Ø40 suffisent à évacuer les petits débris.

## Fichiers

| Fichier | Contenu |
|---|---|
| [`barrage_filtrant.scad`](barrage_filtrant.scad) | modèle OpenSCAD paramétrique (`piece = "barrage"`, `"tige"` ou `"ensemble"`) |
| [`barrage_tpu_lame45.stl`](barrage_tpu_lame45.stl) + [`tige_petg_lame45.stl`](tige_petg_lame45.stl) | lame de 45 mm (**conseillé**) : l'eau arrive juste sous le fond des pots 2" |
| [`barrage_tpu_lame35.stl`](barrage_tpu_lame35.stl) + [`tige_petg_lame35.stl`](tige_petg_lame35.stl) | lame de 35 mm (plus prudent) |

La tige a une longueur différente pour chaque hauteur de lame : **utiliser la tige qui va avec le barrage**. Il faut une paire par tube, soit **4 paires** pour l'armoire.

## Hauteur de la lame

La lame se mesure au-dessus du fond intérieur du tube, à l'endroit du barrage (dernier trou, 65 à 110 mm avant la sortie). Avec la pente de 2 %, elle baisse d'environ 11 mm vers l'entrée du tube.

| Lame | Au barrage | Vers l'entrée | Fond d'un pot 2" (≈ 47 mm au-dessus du fond) |
|---|---|---|---|
| 35 mm | 35 mm | ≈ 24 mm | 12 à 23 mm au-dessus de l'eau |
| 45 mm | 45 mm | ≈ 34 mm | 2 à 13 mm au-dessus de l'eau |

Le tube garde aussi la petite lame de 5–10 mm due à la bague décentrée, entre le barrage et la sortie.

## Impression sur Bambu X1C

| Réglage | Barrage | Tige-bouchon |
|---|---|---|
| Matériau | **TPU 95A** (Bambu TPU 95A HF), bobine sur le support externe : le TPU ne passe pas par l'AMS | **PETG** (Bambu PETG Basic ou HF), opaque, foncé |
| Plaque | Textured PEI | Textured PEI |
| Orientation | à plat, chiffre gravé vers le haut. Le bossage est un bloc posé sur le plateau : **aucun support** | **chapeau sur le plateau**, tige vers le haut. **Aucun support** |
| Couche / parois | 0,2 mm, 3 parois, remplissage 100 % | 0,2 mm, 3 parois, remplissage 40 % |
| Vitesse | profil TPU de Bambu Studio (lent) | profil standard |
| Matière (estimation) | ≈ 14 g | ≈ 16 g |

Le TPU et le PETG supportent l'eau, la solution nutritive à pH 5,5–6,5 et le peroxyde d'hydrogène dilué du nettoyage. Éviter le PLA.

## Avant d'imprimer les 4 paires

1. Mesurer au pied à coulisse l'**épaisseur de paroi** du tube et corriger `paroi_tube` (2,2 à 3,2 mm selon la série). Elle fixe le rayon du barrage et la longueur de la tige.
2. Imprimer **une seule paire** et l'essayer dans un tube **hors de l'armoire**, rempli d'eau et bouché d'un côté :
   - le barrage glisse difficilement ou gondole : diminuer `serrage` (0,6 → 0,3) ;
   - l'eau fuit nettement sous le barrage : augmenter `serrage` (0,6 → 0,9) ;
   - le chapeau ne touche pas le tube, ou le barrage ne touche pas le fond : corriger `paroi_tube`.

## Pose (pompe arrêtée)

1. Retirer le panier du **dernier trou** du tube (côté sortie). Ce trou reste sans plante pendant 1 à 2 semaines.
2. **Plier le barrage en U** (les deux pointes de la crête vers le haut, bossage au fond du U) et l'introduire par le trou, arc en premier.
3. Une fois dans le tube, il se déplie. Avec un doigt, le **mettre en travers du tube**, arc contre le fond, crête horizontale, bossage vers le trou.
4. **Planter la tige** dans le bossage par le trou, en tournant le chapeau pour aligner le carré. Pousser jusqu'à ce que le chapeau repose sur le tube.
5. Relancer la pompe : la lame se forme en quelques minutes, puis l'eau passe par-dessus la crête.

## Retrait (pompe arrêtée)

1. **Tourner le chapeau d'un quart de tour** : le barrage se met dans l'axe du tube.
2. **Tirer la tige vers le haut** : le TPU se replie contre les bords du trou et sort avec la tige.
3. Si la tige sort seule du bossage, rattraper le barrage avec une pince à long bec par le trou.
4. Remettre un panier dans le trou.

## Limites

- **Cotes non mesurées** : diamètre extérieur 100 mm et paroi 3,0 mm sont des valeurs typiques du PVC d'évacuation, pas des mesures de tes tubes.
- **Modèle vérifié dans OpenSCAD** (rendu sans erreur, cotes et volumes calculés) mais **ni imprimé ni essayé**. La manœuvre (pliage, rotation, retrait) est vérifiée géométriquement seulement : corde du segment 92–95 mm pour un tube de 94 mm intérieur, trou de 51 mm.
- **Étanchéité** : elle dépend du serrage du TPU contre la paroi. Une petite fuite abaisse un peu la lame sans la supprimer.
- **Tenue** : le barrage tient par le serrage de son arc et par la tige. La poussée de 45 mm d'eau est faible (≈ 1,5 N), mais un barrage trop lâche peut basculer vers la sortie.
- **Tige qui se déboîte** : le carré de la tige est emmanché serré dans le TPU, sans verrouillage. Au retrait, il peut sortir seul (voir pince).
- **Un trou de panier perdu** pendant la période du barrage.
- **Oubli** : un barrage laissé en place transforme le tube en bac d'eau stagnante. Le retirer dès que les racines touchent le fond.
