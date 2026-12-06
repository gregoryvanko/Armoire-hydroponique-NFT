# Armoire hydroponique NFT

Armoire de culture d'intérieur en **bois et PVC**, en **NFT** (film nutritif), pour faire pousser **salades, basilic, petits pois et petites tomates** dans une pièce sombre à 20 °C.
Elle est pilotée par deux ESP32 sur le modèle de [HydroponX](https://github.com/gregoryvanko/HydroponX), le système hydroponique extérieur dont elle réutilise le code.

| | |
|---|---|
| Encombrement | **850 × 380 × 2150 mm** (L × P × H), façade ouverte, sans portes ni ventilateurs |
| Niveaux | 1 niveau salades/basilic + 1 grand niveau tomates/pois, tubes Ø100 |
| Capacité | 4 salades, 5 basilics, 3 tomates naines buissonnantes, ≈ 15 pieds de pois nains (50–60 cm) |
| Cuve | ≈ 30 L (≈ 18 L utiles) |
| Éclairage | ≈ 40 W + 40 W + 65–80 W LED, 16 h/jour |
| Consommation | ≈ 2,7 kWh/jour (≈ 19 €/mois) |
| Budget matériel | ≈ 710 à 1140 € |

| Perspective | Côté retiré | Zone B |
|---|---|---|
| ![Perspective](docs/3d/vues/vue-perspective.png) | ![Écorché](docs/3d/vues/vue-ecorche.png) | ![Zone B](docs/3d/vues/vue-zone-b.png) |

**Maquette 3D interactive** : ouvrir [`docs/3d/index.html`](docs/3d/index.html) dans un navigateur (vues prédéfinies, rotation, zoom, masquage du côté, des plantes, de l'éclairage…). Toutes les vues exportées sont dans [`docs/3d/vues/`](docs/3d/vues/).

## Contenu du dépôt

| Dossier / fichier | Contenu |
|---|---|
| [`docs/01-conception.md`](docs/01-conception.md) | Choix de conception et calculs : zones, hauteurs, débit, pompe, éclairage, air et humidité sans ventilation, nutriments, consommation |
| [`docs/02-liste-materiel.md`](docs/02-liste-materiel.md) | Liste de matériel avec quantités et prix indicatifs |
| [`docs/03-montage.md`](docs/03-montage.md) | Montage pas à pas : caisson, étagères, gouttières, circuit d'eau, éclairage |
| [`docs/04-electronique-et-firmware.md`](docs/04-electronique-et-firmware.md) | Câblage, firmware, topics MQTT, logique de l'automate, tableau de bord |
| [`docs/05-culture-mise-en-service.md`](docs/05-culture-mise-en-service.md) | Mise en service, solution nutritive, plan de culture, entretien, dépannage |
| [`plans/`](plans/) | 7 plans SVG générés par [`generer_plans.py`](plans/generer_plans.py) |
| [`docs/3d/`](docs/3d/) | Maquette 3D (three.js) générée par [`plans/generer_3d.py`](plans/generer_3d.py), et 9 vues PNG |
| [`firmware/HydroponX`](firmware/) | Sous-module git vers HydroponX (bibliothèques partagées) |
| [`firmware/PlatformIO-Capteur-Armoire`](firmware/PlatformIO-Capteur-Armoire) | Module Capteur : eau (HydroponX) + air + fuite |
| [`firmware/PlatformIO-Gateway-Armoire`](firmware/PlatformIO-Gateway-Armoire) | Module Gateway : 3 relais (+1 libre), automate local, MQTT, tableau de bord |
| [`impression3d/barrage-filtrant`](impression3d/barrage-filtrant) | Barrage amovible rigide en PETG imprimable en 3D (OpenSCAD + STL), passé sur la tranche par un trou de panier puis pivoté dans le tube, pour retenir l'eau après repiquage |

### Plans

| Plan | Échelle d'impression |
|---|---|
| [01 Vue de face](plans/01-vue-de-face.svg) | 1:10 |
| [02 Coupe latérale](plans/02-coupe-laterale.svg) | 1:10 |
| [03 Vues de dessus des niveaux](plans/03-vues-de-dessus.svg) | 1:5 |
| [04 Plan de débit](plans/04-plan-de-debit.svg) | 1:20 |
| [05 Schéma hydraulique](plans/05-schema-hydraulique.svg) | sans échelle |
| [06 Schéma électrique](plans/06-schema-electrique.svg) | sans échelle |
| [07 Détails](plans/07-details.svg) | sans échelle |

Pour modifier une cote : changer la constante dans `plans/generer_plans.py`, puis lancer depuis `plans/` : `python3 generer_plans.py` (plans SVG) et `python3 generer_3d.py` (maquette 3D, qui lit les mêmes constantes).

## Démarrage rapide (firmware)

```bash
git clone --recurse-submodules https://github.com/gregoryvanko/Armoire-hydroponique-NFT
cd Armoire-hydroponique-NFT/firmware/PlatformIO-Gateway-Armoire
pio test -e native          # tests de l'automate sur PC
cp secrets.ini.example secrets.ini
pio run -t upload
```

Détails : [docs/04-electronique-et-firmware.md](docs/04-electronique-et-firmware.md).

## Limites connues et hypothèses

Ce projet est une **conception sur papier, non encore construite**. Les points à garder en tête :

- **NFT et plantes à fruits** : le NFT convient très bien aux salades et au basilic, moins aux tomates et aux pois (racines volumineuses, besoins nutritifs différents). La conception reste en NFT partout, avec des tubes Ø100 et des **variétés naines** (30–60 cm). Les tomates à croissance indéterminée ne tiennent pas.
- **Une seule solution nutritive** pour quatre cultures : compromis à EC 1400–1600 µS/cm, défavorable aux tomates.
- **Deux niveaux seulement** : l'étage B gagne ≈ 46 cm pour les tomates et les pois, mais il ne reste que 4 salades. Les plantes de 40–60 cm sous une LED unique au-dessus reçoivent peu de lumière en bas.
- **Petite cuve** (≈ 18 L utiles), imposée par la zone morte du sonar JSN-SR04T repris de HydroponX : appoint tous les 3 à 5 jours.
- **Calculs basés sur des valeurs moyennes** (besoins en lumière, débit, évapotranspiration, efficacité des LED) tirées de la littérature horticole générale, pas de mesures sur prototype. Prévoir d'ajuster débits, hauteurs de LED et aération de la pièce à la mise en route.
- **Façade ouverte, sans ventilateurs** : la chaleur des LED et de la pompe (≈ 190 W) et 3 à 6 L d'eau évaporée par jour partent dans la pièce, qui doit être aérée ou déshumidifiée. L'air de l'armoire n'est plus brassé (risque de brûlures de bord de feuille et d'oïdium) et la lumière éclaire la pièce. Température et humidité sont surveillées par alarme, plus régulées.
- **Sorties par bague de réduction 40×100 à trou décentré** : à monter trou en bas, sinon les tubes se remplissent sur ≈ 5 cm. Hauteur du trou estimée sur photo, pas mesurée.
- **Prix indicatifs non vérifiés produit par produit.**
- **Firmware non compilé pour ESP32 ni testé sur carte** : l'automate est couvert par des tests unitaires sur PC, le reste a seulement été vérifié syntaxiquement (voir [§ 4.7](docs/04-electronique-et-firmware.md#47-ce-qui-a-été-vérifié-et-ce-qui-ne-la-pas-été)).
- **Le 230 V** doit être câblé ou contrôlé par une personne qualifiée.

## Licence

Documentation, plans et code propres à l'armoire : licence Apache 2.0 (voir [LICENSE](LICENSE)).
three.js (`docs/3d/three.min.js`) est sous licence MIT. Le sous-module HydroponX reste sous sa propre licence (GNU GPL v3). Le firmware de l'armoire est compilé avec des bibliothèques HydroponX : si le binaire est distribué, les conditions de la GPL v3 s'appliquent à l'ensemble.
