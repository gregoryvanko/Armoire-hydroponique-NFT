# 1. Conception et calculs

Ce document explique **pourquoi** l'armoire a ces dimensions. Les cotes exactes sont dans les [plans](../plans/) et viennent toutes des constantes de [`plans/generer_plans.py`](../plans/generer_plans.py).

## 1.1 Cahier des charges

| Contrainte | Valeur |
|---|---|
| Encombrement extérieur maximum | 850 × 400 × 2150 mm (L × P × H) |
| Pièce | sombre, 20 °C toute l'année |
| Cultures | salades, basilic, petits pois, petites tomates |
| Système | NFT (film nutritif), piloté par ESP32 comme [HydroponX](https://github.com/gregoryvanko/HydroponX) |
| Matériaux | bois (caisson) et PVC (circuit d'eau) |

**Encombrement retenu : 850 × 380 × 2150 mm**, sans portes (côtés de 365 mm + dos de 15 mm). Il reste 20 mm sous la limite de profondeur.

## 1.2 Répartition verticale

| Zone | Hauteur (depuis le sol) | Contenu |
|---|---|---|
| Patins + fond | 0 → 45 | patins réglables 30 mm, fond 15 mm, bac de rétention, détecteur de fuite |
| **Zone technique** | 45 → 495 | cuve ≈ 30 L, pompe, sonar, boîtier IP65 (2 ESP32), drivers LED, alimentations |
| **Niveau A1** | 495 → 940 | étagère S1 (dessus à 510 côté gauche), 2 tubes Ø100, 8 salades, LED A1 sous S2 |
| **Niveau A2** | 940 → 1405 | étagère S2 (955), 2 tubes Ø100, 4 salades + 5 basilics, LED A2 sous S3 |
| **Zone B** | 1405 → 2135 | étagère S3 (1420), 2 tubes Ø100, 3 tomates naines + 6 pots de pois nains, LED B suspendue |

Pourquoi cet ordre :
- les **salades en bas** : c'est la partie la plus fraîche de l'armoire, et elles montent en graines au-delà de 24 °C environ ;
- les **tomates et pois en haut** : ils aiment la chaleur qui s'accumule sous le plafond, et c'est la seule zone qui offre ≈ 30 cm de hauteur de plante ;
- l'**étagère S1 sert à la fois de plafond technique et de support au niveau A1**, ce qui économise 30 à 40 mm.

### Le point le plus serré : la hauteur
Avec trois niveaux dans 2,09 m intérieurs, chaque niveau n'a que la place pour des plantes **compactes** :

| Niveau | Hauteur libre au-dessus du tube | Plante à maturité | Distance plante → LED |
|---|---|---|---|
| A1 | 300 mm | ≈ 170–200 mm | ≈ 100 mm |
| A2 | 320 mm | ≈ 200–220 mm | ≈ 100 mm |
| B | 490 mm (LED en position nominale) | ≈ 250–300 mm | ≈ 180 mm |

**Conséquence sur les variétés** (à respecter, sinon les plantes touchent les LED) :
- salades : laitues à couper, feuille de chêne, mini-romaines type « Little Gem » ;
- basilic : pincer régulièrement, à garder sous 20 cm ;
- tomates : **micro-naines** (Micro Tom, Red Robin, Pigmy… ≈ 15–30 cm) ;
- pois : **nains** type « Tom Thumb » / « Tom Pouce » (15–20 cm selon les grainetiers).

Si tu préfères des tomates cerises « normales », il faut renoncer à un niveau de salades.

## 1.3 Circuit NFT

### Gouttières
- Tubes PVC d'évacuation **Ø100 sur les trois niveaux**, longueur 650 mm. Un seul diamètre : mêmes bouchons, manchons et réductions partout. Par rapport à des Ø80 en zone A, chaque niveau A perd 20 mm de hauteur pour les plantes (voir tableau ci-dessus).
- Entrée par un bouchon Ø100. Sortie par un **manchon Ø100** dans lequel est collée une **bague de réduction Martens 40×100** (Brico, réf. 2027120), puis un court tronçon de PVC Ø40 vers le collecteur. Très compact : ≈ 45 mm au-delà du bout du tube.
- **Lame d'eau** : cette bague est **centrée**. Le fond du Ø40 se trouve ≈ 30 mm au-dessus du fond du tube, donc chaque tube garde en permanence une lame d'eau d'≈ 30 mm à la sortie et ≈ 17 mm à l'entrée (pente 2 % sur 650 mm), soit ≈ 0,9 L par tube et ≈ 5–6 L pour l'armoire. Ce n'est plus du NFT strict (film de quelques mm) mais un NFT « à lame d'eau » :
  - avantage : si la pompe s'arrête (panne, alarme de fuite), les racines restent dans l'eau plusieurs heures au lieu de sécher ;
  - inconvénients : eau moins oxygénée au fond, racines du bas qui baignent en permanence (risque de pourriture plus élevé, surtout au-delà de 22 °C dans la solution) ; les 5–6 L retenus dans les tubes ne reviennent pas à la cuve à l'arrêt de la pompe ; remplir la cuve **pompe en marche** ;
  - pour revenir à un vrai film : réduction **excentrée** 100×40 posée partie plate en bas (plus longue de ≈ 55 mm, tubes à raccourcir d'autant).
- **Pente 2 %** : 16 mm de dénivelé sur la longueur de l'étagère (818 mm). Le côté gauche (entrée) est plus haut. La pente est donnée par les tasseaux d'appui (le tasseau droit est 16 mm plus bas), les tubes sont posés à plat sur l'étagère.
- Trous : **Ø51 pour des pots 2" (5 cm) partout**, tomates comprises : un trou de 76 mm (pots 3") sur un tube de 100 mm affaiblit le tube et la collerette du pot n'y porte plus que sur deux points. Le fond d'un pot 2" se trouve ≈ 20 à 30 mm au-dessus de la lame d'eau : repiquer quand les racines dépassent d'au moins 3–4 cm sous le cube. Entre-axes : [plan 03](../plans/03-vues-de-dessus.svg).

| Niveau | Tube avant | Tube arrière |
|---|---|---|
| A1 | 4 salades | 4 salades |
| A2 | 4 salades | 5 basilics |
| B | 3 tomates naines (pots 2", tuteurées) | 6 pots de pois (2–3 graines/pot) |

Deux tubes par niveau partout, axes à 110 et 285 mm de l'avant : 175 mm entre tubes, ce qui laisse plus de place à chaque salade et facilite le nettoyage qu'avec trois tubes serrés.

**Total : 12 salades, 5 basilics, 3 tomates, ≈ 15 pieds de pois.**

### Débit et pompe
| | Débit par tube | Tubes | Total |
|---|---|---|---|
| Zone A | ≈ 1 L/min | 4 | 4 L/min |
| Zone B | 1,5–2 L/min | 2 | ≈ 3,5 L/min |
| **Total** | | 6 | **≈ 7,5 L/min ≈ 450 L/h** |

Hauteur manométrique : de la surface de l'eau (≈ 100 mm) à l'entrée du niveau B (≈ 1475 mm) ≈ 1,4 m, plus ≈ 0,4 m de pertes (tuyaux, vannes) → **≈ 1,8 m**.

→ **Pompe immergée 1500 à 2500 L/h, Hmax ≥ 3 m, ≤ 40 W.** À 1,8 m elle débite environ la moitié de son débit nominal. L'excédent repasse dans la cuve par une vanne de **by-pass**, ce qui oxygène la solution.

Le réglage fin se fait avec **une vanne 16 mm par tube** sur la nourrice. Le retour est entièrement gravitaire (collecteur Ø40 par niveau → descente Ø40 → cuve), sans vanne.

### Cuve et sonar
- Cuve opaque (≤ 560 × 345 × 320 mm), posée à droite de la zone technique.
- Le **JSN-SR04T a une zone morte d'environ 25 cm** (source : [Wolles Elektronikkiste](https://wolles-elektronikkiste.de/en/hc-sr04-and-jsn-sr04t-2-0-distance-sensors)). Fixé sous l'étagère S1, il impose une hauteur d'eau **maximale de 160 mm**.
- Volume : ≈ 26 L au niveau max, ≈ 8 L au niveau min (50 mm) → **≈ 18 L utiles**.
- Consommation estimée (évaporation + transpiration) : 3 à 6 L/jour à maturité → **remplissage tous les 3 à 5 jours**.

Si c'est trop contraignant : un capteur à ultrasons avec une zone morte plus courte (≈ 3 cm sur certains modèles étanches) permettrait de monter à ≈ 25 L utiles sans changer le reste. Une pompe d'appoint depuis un bidon extérieur est aussi possible (voir [§ 5.6](05-culture-mise-en-service.md#56-évolutions-possibles)).

## 1.4 Éclairage

Surface éclairée par niveau : 818 × 325 mm ≈ **0,27 m²**.

| Niveau | PPFD visé | Photopériode | DLI | Flux nécessaire* | Puissance LED |
|---|---|---|---|---|---|
| A1 (salades) | 200–250 µmol/m²/s | 16 h | 11,5–14,4 mol/m²/j | ≈ 85 µmol/s | **≈ 40 W** |
| A2 (salades, basilic) | 220–250 | 16 h | 12,7–14,4 | ≈ 85 µmol/s | **≈ 40 W** |
| B (tomates, pois) | 400–500 | 16 h | 23–29 | ≈ 150 µmol/s | **≈ 65–80 W** |

\* Flux = PPFD × surface / 0,8 (part de la lumière qui atteint les plantes, parois blanches). Puissance = flux / efficacité (≈ 2,3 µmol/J pour des barres, ≈ 2,7 µmol/J pour une bonne carte LED).

Choix pratiques :
- **Zone A** : barres LED horticoles « full spectrum » de 55 à 75 cm, montées à plat sous l'étagère du dessus. À 12 cm des plantes, des barres réparties sur toute la surface éclairent plus uniformément qu'un seul panneau.
- **Zone B** : barres ou carte LED de 65 à 80 W, **dimmable**, suspendue par des suspentes à cliquet pour la remonter quand les plantes grandissent (1900 → 2100 mm).
- Drivers LED placés dans la zone technique : moins de chaleur près des plantes.
- Pièce sombre : la photopériode est entièrement maîtrisée, pas besoin de pièges à lumière.

## 1.5 Façade ouverte : air, chaleur et humidité

L'armoire n'a **ni portes ni ventilateurs** : c'est une étagère ouverte sur l'avant. L'air de la pièce entre par la façade, se réchauffe au contact des LED et ressort en haut de chaque niveau par **convection naturelle**.

### Chaleur
Chaleur dégagée en période d'éclairage : LED ≈ 160 W + pompe ≈ 30 W → **≈ 190 W**, soit l'équivalent d'un petit radiateur d'appoint réglé au minimum. Avec la façade ouverte, cette chaleur part dans la pièce au lieu de s'accumuler dans un caisson fermé.

Ce qu'il faut attendre (estimation, sans mesure) :
- dans la pièce, à 20 °C : **≈ 22–24 °C au niveau des plantes** pendant l'éclairage, un peu plus en haut ;
- **sous chaque étagère**, l'air chaud des LED reste piégé (l'étagère du dessus fait couvercle). C'est l'endroit le plus chaud et le moins aéré de chaque niveau.

Le **jeu de 40 mm à l'avant** des étagères est conservé : il laisse l'air chaud monter d'un niveau à l'autre le long de la façade.

### Humidité
Les plantes et la solution rejettent **3 à 6 L d'eau par jour** sous forme de vapeur, qui part directement dans la pièce. Ordre de grandeur : l'air d'une pièce de 25 m³ à 20 °C ne peut contenir qu'environ 0,4 L de vapeur avant de saturer. **Sans renouvellement d'air, la pièce devient humide en quelques heures** (condensation sur les murs froids, risque de moisissures).

→ La pièce doit être **aérée** (VMC, grille d'aération, fenêtre entrouverte) ou équipée d'un **déshumidificateur**. La sonde SHT31 de l'armoire mesure l'humidité et déclenche une alarme `HUM_HAUTE` au-dessus de 80 % (réglable).

### Ce qu'on perd sans ventilateurs
- **Brassage de l'air entre les plantes** : sans mouvement d'air, les salades sont plus sujettes aux brûlures du bord des feuilles (manque de calcium localisé) et le basilic et les tomates à l'oïdium. Un petit ventilateur à pince, ajouté plus tard, règle ce point. Le relais 4 est laissé libre pour ça.
- **Pollinisation** des tomates : déjà manuelle de toute façon.
- **Régulation** : la température et l'humidité ne sont plus pilotées, seulement **surveillées** (alarmes `TEMP_HAUTE` à 28 °C et `HUM_HAUTE` à 80 %).

### Lumière
La pièce étant sombre, la lumière des LED s'y répand pendant 16 h par jour. Sans importance pour les plantes, mais à savoir si la pièce sert à autre chose (chambre, passage) ou si elle a une fenêtre visible de l'extérieur la nuit.

### Sécurité
Sans portes, la cuve, la pompe et les borniers de la zone technique sont accessibles. Garder la cuve fermée par son couvercle et le boîtier électrique vissé, surtout s'il y a des enfants ou des animaux.

## 1.6 Solution nutritive commune

Les quatre cultures partagent **une seule cuve**. C'est un compromis :

| Culture | EC habituelle (µS/cm) | pH |
|---|---|---|
| Salades | 800–1400 | 5,8–6,2 |
| Basilic | 1000–1600 | 5,8–6,2 |
| Pois | 800–1400 | 6,0–6,5 |
| Tomates (fructification) | 2000–3000 | 5,8–6,2 |

**Consigne retenue : EC 1400–1600 µS/cm, pH 5,8–6,2.** Les salades et le basilic sont dans leur zone, les pois aussi. Les tomates micro-naines produiront moins qu'avec une solution dédiée. HydroponX ne mesure pas le pH : contrôle manuel (stylo pH ou gouttes) deux fois par semaine.

## 1.7 Consommation électrique

| Poste | Puissance | Durée/jour | kWh/jour |
|---|---|---|---|
| LED (A1 + A2 + B) | ≈ 160 W | 16 h | 2,56 |
| Pompe (continu) | ≈ 30 W | 24 h | 0,72 |
| Électronique | ≈ 3 W | 24 h | 0,07 |
| **Total** | | | **≈ 3,4 kWh/jour ≈ 100 kWh/mois** |

Au prix moyen de ≈ 0,235 €/kWh relevé pour novembre 2026 en Belgique ([CallMePower](https://callmepower.be/fr/energie/guides/tarifs/prix-kwh)), cela fait **≈ 24 €/mois**. C'est probablement plus que la valeur marchande des légumes récoltés : l'intérêt est ailleurs (fraîcheur, culture en hiver, plaisir). Le poste principal est l'éclairage : passer à 14 h ou baisser le variateur réduit nettement la facture.
