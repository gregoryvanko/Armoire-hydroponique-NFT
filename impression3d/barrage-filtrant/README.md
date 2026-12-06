# Barrage amovible rigide en PETG, posé par un trou de panier (impression 3D)

Petit barrage qui se pose **dans le dernier trou de panier d'un tube, côté sortie**, sans démonter le tube ni le manchon. Il retient une **lame d'eau** dans le tube pendant **1 à 2 semaines après le repiquage**, le temps que les racines descendent jusqu'au film d'eau. On le retire ensuite par le même trou.

![Ensemble](apercu_ensemble.png)

## Principe

| Pièce | Matériau | Rôle |
|---|---|---|
| **Barrage** : **une seule pièce rigide**, segment de disque (moins d'un demi-disque), avec un bossage à trou carré sous la crête | **PETG** | retient l'eau jusqu'à la crête. Il est **0,4 mm plus petit que l'intérieur du tube** (au rayon) : ce jeu est ce qui lui permet de pivoter dans le tube |
| **Tige-bouchon** : tige carrée 6 × 6 mm, collerette Ø49,5 et chapeau Ø60 | **PETG** | se plante dans le bossage, sert à tourner le barrage en travers du tube, le tient droit, ferme le trou (lumière, algues) et sert à le retirer |

Tout est en PETG, sans TPU. La tige ne fait pas partie du barrage, car une tige fixe empêcherait le pivot : pendant le basculement (temps 2 → 3 ci-dessous), elle devrait pencher de 90° alors que le trou ne la laisse pencher que d'environ 25°.

**Pas de grille filtrante** : une grille au-dessus de la crête ferait dépasser le demi-disque, et la pièce ne passerait plus par le trou. L'eau passe par-dessus la crête, à l'air libre.

## La manœuvre

![Les 4 temps de la pose](apercu_manoeuvre.png)

1. **Sur la tranche** : le barrage entre par le trou Ø51 **corde verticale, à plat dans l'axe du tube**. Sur la tranche, il ne fait que 40 mm de large (la hauteur de lame), plus 10 mm d'épaisseur au bossage : ça passe dans 51 mm.
2. **Dans le tube** : on le descend tout entier, toujours corde verticale. Il fait 92 mm de haut pour 94 mm de vide intérieur.
3. **Pivot d'un quart de tour dans l'axe du tube** : l'arc va au fond, la crête devient horizontale, le bossage se retrouve sous le trou. Le pivot est possible parce que l'arc a presque le même centre que le tube (rayon 46,6 mm pour 47 mm).
4. **Tige plantée, quart de tour** avec le chapeau : le barrage se met **en travers du tube**. Le trait sur le chapeau indique le sens du barrage.

### Vérification par calcul

[`verif_manoeuvre.py`](verif_manoeuvre.py) découpe le barrage en points tous les 0,5 mm et le fait sortir à l'envers, de la pose finale jusqu'au-dessus du tube. À chaque pas, aucun point ne doit entrer dans la paroi du tube. L'épaisseur de la paroi au trou et la courbure du tube sont prises en compte. Le script donne la **plus petite distance à une paroi** sur tout le mouvement :

| Lame | Jeu | Paroi | Quart de tour en travers | Pivot dans l'axe | Passage dans le trou | Résultat |
|---|---|---|---|---|---|---|
| 35 mm | 0,4 | 3,0 | 0,71 mm | 0,38 mm | 1,65 mm | passe |
| **40 mm** | 0,4 | 3,0 | **0,43 mm** | **0,38 mm** | **0,65 mm** | **passe** |
| 45 mm | 0,4 | 3,0 | 0,16 mm | 0,38 mm | 0,21 mm | passe, très juste |
| 40 mm | 0,4 | 2,2 | 0,47 mm | 0,38 mm | 0,86 mm | passe |
| 40 mm | 0,4 | 3,2 | 0,42 mm | 0,38 mm | 0,71 mm | passe |

La lame de **40 mm est conseillée** : celle de 45 mm passe en théorie, mais avec 0,2 mm de marge, c'est moins que l'imprécision d'une scie cloche et d'une impression.

## Fuite et débit

Le jeu de 0,4 mm laisse passer de l'eau sous le barrage. [`estimation_fuite.py`](estimation_fuite.py) la calcule :

| Lame (jeu 0,4) | Barrage posé au fond | Barrage centré (pire cas) |
|---|---|---|
| 35 mm | ≈ 0,06 L/min | ≈ 1,1 L/min |
| **40 mm** | **≈ 0,12 L/min** | **≈ 1,3 L/min** |
| 45 mm | ≈ 0,21 L/min | ≈ 1,5 L/min |

En réglage normal, un tube reçoit **≈ 1 L/min au niveau A et 1,5–2 L/min au niveau B**. Tant que la fuite reste inférieure à ce débit, la lame se maintient et le surplus passe par-dessus la crête.

- **Posé au fond** (cas normal, le PETG coule) : le jeu est nul en bas, là où la pression est la plus forte. La fuite (≈ 0,1 L/min) est faible devant le débit, donc la lame tient.
- **Centré** (le barrage est coincé en hauteur, par exemple par une tige trop longue) : la fuite est du même ordre que le débit du niveau A, donc la lame ne se formerait pas bien. C'est pourquoi la tige s'arrête 2 mm avant le fond du trou carré : **le barrage repose sur le tube, pas sur la tige**.

## Fichiers

| Fichier | Contenu |
|---|---|
| [`barrage_filtrant.scad`](barrage_filtrant.scad) | modèle OpenSCAD paramétrique (`piece = "barrage"`, `"tige"`, `"ensemble"` ou `"manoeuvre"`) |
| [`barrage_petg_lame40.stl`](barrage_petg_lame40.stl) + [`tige_petg_lame40.stl`](tige_petg_lame40.stl) | lame de 40 mm (**conseillé**) |
| [`barrage_petg_lame35.stl`](barrage_petg_lame35.stl) + [`tige_petg_lame35.stl`](tige_petg_lame35.stl) | lame de 35 mm (plus de marge de manœuvre, moins d'eau) |
| [`barrage_petg_lame45.stl`](barrage_petg_lame45.stl) + [`tige_petg_lame45.stl`](tige_petg_lame45.stl) | lame de 45 mm (passage très juste, à essayer seulement si la 40 passe facilement) |
| [`verif_manoeuvre.py`](verif_manoeuvre.py), [`estimation_fuite.py`](estimation_fuite.py) | calculs ci-dessus (Python + numpy) |

La tige a une longueur différente pour chaque hauteur de lame : **utiliser la tige qui va avec le barrage** (le chiffre est gravé sur le barrage). Il faut une paire par tube, soit **4 paires** pour l'armoire.

## Hauteur de la lame

Elle se mesure au-dessus du fond intérieur du tube, à l'endroit du barrage. Avec la pente de 2 %, elle baisse d'environ 11 mm vers l'entrée du tube.

| Lame | Au barrage | Vers l'entrée | Fond d'un pot 2" (≈ 47 mm au-dessus du fond) |
|---|---|---|---|
| 35 mm | 35 mm | ≈ 24 mm | 12 à 23 mm au-dessus de l'eau |
| 40 mm | 40 mm | ≈ 29 mm | 7 à 18 mm au-dessus de l'eau |
| 45 mm | 45 mm | ≈ 34 mm | 2 à 13 mm au-dessus de l'eau |

## Impression sur Bambu X1C

| Réglage | Barrage | Tige-bouchon |
|---|---|---|
| Matériau | **PETG** (Bambu PETG Basic ou HF), opaque, foncé | idem |
| Plaque | Textured PEI | Textured PEI |
| Orientation | **à plat, bossage vers le haut**. Le trou carré est horizontal : un pont de 6 mm, **aucun support** | **chapeau sur le plateau**, tige vers le haut. **Aucun support** |
| Couche / parois | 0,2 mm, 3 parois, remplissage 100 % (pièce fine, elle doit rester plane) | 0,2 mm, 3 parois, remplissage 40 % |
| Matière (estimation) | ≈ 12 g | ≈ 19 g |

Le PETG supporte l'eau, la solution nutritive à pH 5,5–6,5 et le peroxyde d'hydrogène dilué du nettoyage. Éviter le PLA.

Contrôler que le barrage sort **bien plat** : un barrage voilé de plus de 0,5 mm frotte pendant le pivot. Ébavurer l'arc au cutter (pas de bourrelet de première couche, « elephant foot »).

## Avant d'imprimer les 4 paires

1. Mesurer au pied à coulisse l'**épaisseur de paroi** du tube et corriger `paroi_tube` (2,2 à 3,2 mm selon la série). Mesurer aussi le **trou de panier** : une scie cloche « 51 » coupe souvent 51 à 52 mm.
2. Imprimer **une seule paire** et l'essayer dans un tube **hors de l'armoire**, rempli d'eau et bouché d'un côté :
   - le barrage accroche pendant le pivot : augmenter `jeu` (0,4 → 0,6), au prix d'un peu plus de fuite ;
   - la lame ne se forme pas, alors que le barrage repose bien au fond : diminuer `jeu` (0,4 → 0,3) ;
   - le chapeau ne touche pas le tube : la tige est trop longue, corriger `paroi_tube`.

## Pose (pompe arrêtée)

1. Retirer le panier du **dernier trou** du tube (côté sortie). Ce trou reste sans plante pendant 1 à 2 semaines. Sur le tube de **pois** (trous tous les 60 mm), soulever aussi le panier voisin : le barrage balaie un disque de 47 mm de rayon pendant le pivot.
2. Tenir le barrage par le bossage, **corde verticale, à plat dans l'axe du tube**, arc vers l'avant-dernier trou. L'enfoncer par le trou jusqu'au fond.
3. Avec deux doigts, le **faire pivoter d'un quart de tour** dans l'axe du tube : l'arc descend au fond, la crête devient horizontale, le bossage remonte sous le trou.
4. **Planter la tige** dans le bossage, puis **tourner le chapeau d'un quart de tour** : le barrage se met en travers du tube. Le trait du chapeau doit être perpendiculaire au tube.
5. Relancer la pompe : la lame se forme en quelques minutes, puis l'eau passe par-dessus la crête.

## Retrait (pompe arrêtée)

1. **Tourner le chapeau d'un quart de tour** : le barrage se remet dans l'axe du tube.
2. **Retirer la tige** (elle glisse dans le bossage).
3. Avec deux doigts, **basculer le barrage** d'un quart de tour (corde verticale), puis le sortir par le trou sur la tranche.
4. Remettre un panier dans le trou.

## Limites

- **Cotes non mesurées** : diamètre extérieur 100 mm et paroi 3,0 mm sont des valeurs typiques du PVC d'évacuation, pas des mesures de tes tubes. Un tube ovalisé (ça arrive après stockage) de plus de 0,4 mm suffit à bloquer le pivot.
- **Vérifié par calcul, pas en vrai** : les marges sont de 0,4 à 0,7 mm pour la lame de 40. C'est peu : un bourrelet d'impression, un trou mal percé ou une bavure de PVC suffisent à bloquer.
- **Manœuvre à l'aveugle** : le pivot se fait avec deux doigts dans un trou de 51 mm, dans l'eau restante, sans voir le barrage. Le calcul dit qu'un chemin existe, pas qu'il est facile à trouver.
- **Fuite** : ≈ 0,1 L/min si le barrage repose au fond, jusqu'à ≈ 1,3 L/min s'il est coincé en hauteur. Les racines et le biofilm la réduisent avec le temps.
- **Tenue** : c'est la tige qui tient le barrage droit, et la collerette dans le trou qui tient la tige. Sans tige, un barrage avec du jeu peut basculer vers la sortie. La poussée de 40 mm d'eau est faible (≈ 0,5 N).
- **Un trou de panier perdu** pendant la période du barrage, et un panier voisin à soulever sur le tube de pois.
- **Oubli** : un barrage laissé en place transforme le tube en bac d'eau stagnante. Le retirer dès que les racines touchent le fond.
