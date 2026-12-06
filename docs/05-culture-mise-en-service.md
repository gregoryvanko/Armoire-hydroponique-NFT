# 5. Mise en service, culture et entretien

## 5.1 Mise en service (avant les plantes)

1. **Test à l'eau claire** terminé ([§ 3.5](03-montage.md#35-alimentation-et-retour)) : 24 h sans fuite, film régulier, vannes réglées.
2. **Électronique hors 230 V** : téléverser les deux firmwares, alimenter en 5 V seulement. Dans le moniteur série du Capteur, vérifier toutes les mesures (`Send CAN => …`). Sur le tableau de bord, chaque relais doit cliquer quand on force ON / OFF.
3. **Détecteur de fuite** : mouiller la sonde → alarme `FUITE`, pompe forcée à l'arrêt. Sécher, acquitter.
4. **Calibration de la cuve** : relever la distance sonar cuve pleine (niveau max 160 mm d'eau) et cuve vide (fond), les saisir dans « Cuve » sur le tableau de bord.
5. **Sonde EC** : contrôle avec la solution 1413 µS/cm (même procédure que HydroponX).
6. **230 V** : brancher pompe et drivers LED sur les relais 1 à 3. Contrôler les horaires d'éclairage pendant une journée complète.
7. **Contrôle thermique** : avec toutes les LED allumées depuis 2 h, la température de l'air (zone B) doit rester sous 26–27 °C. Sinon, baisser les variateurs, aérer la pièce ou ajouter un petit ventilateur de brassage. Surveiller aussi l'humidité de la **pièce** (hygromètre) : elle reçoit toute l'eau évaporée.

## 5.2 Solution nutritive

| Paramètre | Consigne | Contrôle |
|---|---|---|
| EC | **1400–1600 µS/cm** | automatique (tableau de bord / MQTT) |
| pH | **5,8–6,2** | manuel, stylo pH, 2 fois par semaine |
| Température de l'eau | 18–22 °C | automatique |
| Remplissage | entre 20 et 100 % | automatique, alarme à 15 % |

- **Appoint** (tous les 3–5 jours) : avec de l'eau seule si l'EC est monté, avec de la solution à 1400 µS/cm s'il est stable.
- **Renouvellement complet** toutes les 2 à 3 semaines (les cultures n'absorbent pas les éléments au même rythme, l'équilibre dérive).
- Engrais « croissance » pour démarrer. Quand les tomates fleurissent, passer à un mélange croissance/floraison à parts égales : c'est un compromis pour les salades.

## 5.3 Plan de culture

| Culture | Semis | Repiquage dans le NFT | Récolte |
|---|---|---|---|
| Salades compactes | cubes de laine de roche, 10–14 j | quand les racines dépassent de 4–5 cm sous le cube (le film d'eau est ≈ 4–5 cm sous le fond du pot) | 4–6 semaines après repiquage |
| Basilic | cubes, 2–3 graines, 14–21 j | 3–4 feuilles vraies | en continu, pincer au-dessus d'une paire de feuilles |
| Tomates naines buissonnantes | cubes, 7–10 j | 4–6 feuilles, racines de 4–5 cm sous le cube, pots 2" | 1re récolte ≈ 10–12 semaines après semis |
| Pois nains (Merveille de Kelvedon…) | directement en pot, 2–3 graines | — | ≈ 2 à 3 mois après semis selon la variété |

**Barrage après repiquage** : si les racines sont encore courtes, poser un [barrage imprimé en 3D](../impression3d/barrage-filtrant/README.md) par le dernier trou de panier du tube (côté sortie) pendant 1 à 2 semaines. C'est une pièce rigide en PETG qu'on passe sur la tranche puis qu'on fait pivoter dans le tube. Il retient 35 à 45 mm d'eau (40 conseillé) pour que les racines trempent, puis on le retire par le même trou.

**Échelonner les salades** : repiquer 1 salade par semaine plutôt que 4 d'un coup. On récolte alors environ 1 salade par semaine en régime établi.

Points de culture :
- **Tomates** : polliniser à la main (secouer les grappes fleuries ou utiliser une brosse à dents électrique) : il n'y a ni vent ni insectes. Tuteurer avec une ficelle attachée sous la LED B, remonter la LED au fur et à mesure.
- **Pois** : tendre un filet ou des ficelles contre le dos pour les vrilles.
- **Basilic** : ne pas le laisser fleurir.

## 5.4 Entretien

| Fréquence | Tâche |
|---|---|
| Chaque jour (tableau de bord) | alarmes, EC, niveau, température de l'air |
| 2 × / semaine | pH, appoint, coup d'œil aux racines (blanches = OK, brunes et visqueuses = problème) |
| Toutes les 2–3 semaines | renouvellement de la solution, nettoyage du filtre de la pompe |
| Entre deux cultures | vider, nettoyer tubes et cuve (eau + peroxyde d'hydrogène dilué), rincer |
| Tous les 2–3 mois | étalonner la sonde EC et le stylo pH, dépoussiérer les LED |

## 5.5 Dépannage

| Symptôme | Causes probables | Vérifier |
|---|---|---|
| Alarme `PAS_DE_RETOUR` | racines qui bouchent une sortie, tuyau déboîté, capteur de retour mal placé | sorties des tubes, nourrice, position du capteur |
| Alarme `FUITE` | débordement d'un tube, raccord qui suinte, condensation | bouchons d'entrée, manchons et réductions de sortie, collecteurs |
| Eau qui déborde à l'entrée d'un tube | débit trop fort ou racines trop denses | fermer un peu la vanne, tailler les racines |
| Salades qui montent en graines | trop chaud | température de l'air, baisser la LED A ou la photopériode |
| Brûlures du bord des feuilles (salades) | air immobile (pas de ventilateur), manque de calcium localement | ajouter un petit ventilateur clipsable (relais 4 libre), baisser un peu l'EC |
| EC qui monte vite | évaporation forte | appoint à l'eau claire |
| Lumières éteintes en journée | alarme `HEURE_INCONNUE` | Wi-Fi au démarrage du Gateway |

## 5.6 Évolutions possibles

- **Mesure de pH automatique** : une sonde pH analogique avec carte d'isolation sur le Module Capteur, un ID CAN supplémentaire (0x108). Plus cher et demande un étalonnage mensuel.
- **Remplissage automatique** : petite pompe 12 V depuis un bidon placé à côté de l'armoire, sur le relais 4 resté libre, commandée par l'automate quand le niveau passe sous un seuil.
- **Sonar à zone morte courte** pour une cuve plus haute (≈ 25 L utiles).
- **Ventilateur de brassage** sur le relais 4 si l'air immobile pose problème (brûlures de bord de feuille, oïdium).
- **Horloge temps réel DS3231** pour que les lumières suivent leur horaire même après un redémarrage sans Wi-Fi.
