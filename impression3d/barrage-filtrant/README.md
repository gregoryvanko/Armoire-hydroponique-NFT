# Barrage filtrant amovible (impression 3D)

Disque imprimé en 3D qui se glisse dans le **manchon de sortie Ø100** d'un tube NFT, entre le bout du tube et la bague de réduction 40×100 décentrée. Il retient une **lame d'eau** dans le tube pendant **1 à 2 semaines après le repiquage**, le temps que les racines descendent jusqu'au film d'eau. On le retire ensuite pour revenir à un NFT normal.

![Aperçu](apercu_barrage_lame45.png)

| Zone | Rôle |
|---|---|
| Partie basse pleine | barrage : retient l'eau jusqu'à la crête (`hauteur_lame`) |
| Grille à fentes de 2,5 mm | laisse passer l'eau, retient racines, cubes de laine de roche et billes d'argile |
| Encoche de trop-plein (haut, sans grille) | si la grille se bouche, l'eau passe là avant de déborder à l'entrée du tube |
| Couronne pleine | serrée entre le bout du tube et le fond du manchon |
| Languette (côté amont) | pour retirer le disque avec un doigt ou un crochet |

## Fichiers

| Fichier | Contenu |
|---|---|
| [`barrage_filtrant.scad`](barrage_filtrant.scad) | modèle OpenSCAD paramétrique (toutes les cotes en tête de fichier, éditables dans le Customizer) |
| [`barrage_filtrant_lame45.stl`](barrage_filtrant_lame45.stl) | lame de 45 mm : l'eau arrive juste sous le fond des pots 2" près de la sortie (**conseillé**) |
| [`barrage_filtrant_lame35.stl`](barrage_filtrant_lame35.stl) | lame de 35 mm : plus prudent, l'eau reste ≈ 1–2 cm sous les pots |
| [`joint_tpu.stl`](joint_tpu.stl) | joint plat optionnel, en TPU, à poser entre le disque et le bout du tube |
| [`anneau_test.stl`](anneau_test.stl) | anneau de 4 mm, même diamètre que le disque : **à imprimer en premier** pour vérifier l'ajustement |

Il faut un disque par tube : **4** pour l'armoire (2 par niveau).

## Hauteur de la lame

La lame se mesure au-dessus du **fond intérieur du tube**, au droit de la sortie. Avec la pente de 2 %, elle diminue d'environ 13 mm vers l'entrée du tube (650 mm).

| `hauteur_lame` | Près de la sortie | Près de l'entrée | Fond d'un pot 2" (≈ 47 mm au-dessus du fond) |
|---|---|---|---|
| 35 mm | 35 mm | ≈ 22 mm | 12 à 25 mm au-dessus de l'eau |
| 45 mm | 45 mm | ≈ 32 mm | 2 à 15 mm au-dessus de l'eau |

Avec 45 mm, des racines qui dépassent de 1,5–2 cm sous le pot trempent sur toute la longueur. Ne pas monter au-delà de ≈ 50 mm : le fond des pots serait noyé près de la sortie.

## Impression sur Bambu X1C

| Réglage | Valeur |
|---|---|
| Matériau | **PETG** (Bambu PETG Basic ou HF). Supporte l'eau, la solution nutritive à pH 5,5–6,5 et le peroxyde d'hydrogène dilué utilisé au nettoyage. Éviter le PLA (vieillit dans l'eau tiède) |
| Couleur | opaque, de préférence noir ou gris foncé (moins d'algues) |
| Plaque | Textured PEI (le PETG colle trop sur la plaque lisse) |
| Orientation | **à plat**, face gravée « HAUT » vers le haut, languette vers le haut. **Aucun support** |
| Buse / couche | 0,4 mm, couches de 0,2 mm |
| Parois / remplissage | 3 parois, remplissage 100 % (pièce fine : pleine de toute façon) |
| Temps / matière | ≈ 25–35 min et ≈ 23 g par disque (estimation, à confirmer dans Bambu Studio) |
| Joint (optionnel) | TPU 95A (Bambu TPU 95A HF), 1,2 mm, à plat, vitesse réduite |

## Ajustement et étanchéité

1. Imprimer **`anneau_test.stl`** et l'essayer dans le manchon : il doit glisser jusqu'au fond **sans forcer** et sans jeu visible.
   - trop serré : diminuer `d_manchon` de 0,2 mm ;
   - trop lâche : augmenter `d_manchon` de 0,2 mm ;
   puis régénérer les STL (OpenSCAD → Rendu F6 → Exporter STL).
2. Mesurer l'**épaisseur de paroi** du tube au pied à coulisse et corriger `paroi_tube` (2,2 à 3,2 mm selon la série) : la crête est placée par rapport au fond intérieur du tube.
3. Le disque est **serré entre le bout du tube et le fond du manchon** (ou la bague de réduction si le manchon n'a pas de butée). Ce serrage suffit : une petite fuite sous le disque n'est pas grave, elle abaisse juste un peu la lame. Si la lame descend trop, ajouter le joint TPU côté tube.

## Pose et retrait

1. Arrêter la pompe (mode forcé OFF sur le tableau de bord).
2. Déboîter le tube du manchon (il n'est pas collé).
3. Glisser le disque dans le manchon, **« HAUT » en haut**, languette côté tube.
4. Remboîter le tube, relancer la pompe et vérifier que l'eau passe par la grille.
5. Après 1 à 2 semaines, quand les racines touchent le fond du tube, refaire l'opération dans l'autre sens.

Surveiller l'**entrée** du tube pendant la période avec barrage : si la grille se bouche, le niveau monte jusqu'au trop-plein (≈ 10 mm sous le haut du tube). L'alarme `PAS_DE_RETOUR` signale un tube complètement bouché.

## Limites

- **Cotes non mesurées** : le diamètre intérieur du manchon (100,3 mm) et l'épaisseur de paroi du tube (3,0 mm) sont des valeurs typiques du PVC d'évacuation Ø100, pas des mesures de tes pièces. D'où l'anneau de test.
- **Modèle vérifié dans OpenSCAD** (rendu sans erreur, volumes calculés) mais **pas imprimé ni essayé** dans un tube.
- La grille retient les gros débris, pas les particules fines.
- Un disque qui reste en place après la reprise des racines transforme le tube en bac à eau stagnante : penser à le retirer.
