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
| **Niveau A** | 495 → 940 | étagère S1 (dessus à 510 côté gauche), 2 tubes Ø100, 4 salades + 5 basilics, LED A sous S2 |
| **Niveau B** | 940 → 2135 | étagère S2 (955), 2 tubes Ø100, 3 tomates + 6 pots de pois, LED B suspendue et réglable |

Deux niveaux seulement : un seul étage de salades et basilic, et un grand étage pour les tomates et les pois. Par rapport à la version à trois niveaux, l'étage B gagne **≈ 465 mm** de hauteur (il commençait à 1420 mm, il commence maintenant à 955 mm), au prix de 8 salades en moins.

Pourquoi cet ordre :
- les **salades en bas** : c'est la partie la plus fraîche de l'armoire, et elles montent en graines au-delà de 24 °C environ ;
- les **tomates et pois en haut** : ils aiment la chaleur qui s'accumule sous le plafond, et c'est la seule zone qui offre ≈ 30 cm de hauteur de plante ;
- l'**étagère S1 sert à la fois de plafond technique et de support au niveau A**, ce qui économise 30 à 40 mm.

### Le point le plus serré : la hauteur
Hauteurs disponibles :

| Niveau | Hauteur libre au-dessus du tube | Plante à maturité | Distance plante → LED |
|---|---|---|---|
| A | 300 mm | ≈ 170–220 mm | ≈ 100 mm |
| B | 795 mm (LED à 1850 mm) ; jusqu'à ≈ 1000 mm (LED remontée à 2100 mm) | ≈ 400–600 mm | ≈ 200–400 mm, à régler avec les suspentes |

**Variétés conseillées** (hauteurs annoncées par les grainetiers, non vérifiées en culture) :
- salades (niveau A, 30 cm libres) : laitues à couper, feuille de chêne, mini-romaines type « Little Gem » ;
- basilic : pincer régulièrement, à garder sous 20 cm ;
- tomates (niveau B) : variétés **naines à port buissonnant**, de 30 à 60 cm, par exemple « Maskotka » (cerise, port buissonnant, adaptée au pot) ou « Tiny Tim ». Les micro-naines (Micro Tom, Red Robin) restent possibles mais n'utilisent pas la hauteur gagnée. **Pas de tomates à croissance indéterminée** (cerises « classiques ») : elles dépassent 1,5 m ;
- pois (niveau B) : **pois nains** de 45 à 60 cm, par exemple « Merveille de Kelvedon » (≈ 50–60 cm selon [Bricomarché](https://www.bricomarche.com/p/pois-nain-grain-ride-merveille-de-kelvedon/3360899571089)), à palisser sur des ficelles. Les pois à rames (1,5 m et plus) ne tiennent pas.

## 1.3 Circuit NFT

### Gouttières
- Tubes PVC d'évacuation **Ø100 sur les deux niveaux**, longueur 650 mm. Un seul diamètre : mêmes bouchons, manchons et réductions partout.
- Entrée par un bouchon Ø100. Sortie par un **manchon Ø100** dans lequel est collée une **bague (tampon) de réduction 40×100 à trou décentré** (Girpi TR 100/40 ou Martens 40×100 de chez Brico, réf. 2027120), **trou tourné vers le bas**, puis un court tronçon de PVC Ø40 vers le collecteur. Très compact : ≈ 45 mm au-delà du bout du tube.
- **Lame d'eau** : le bord bas du trou reste ≈ 9–10 mm au-dessus du bord extérieur de la bague (estimé sur photo, pas mesuré), soit ≈ 5–10 mm au-dessus du fond intérieur du tube. Chaque tube garde donc une petite lame d'eau à la sortie, qui s'amincit vers l'entrée et disparaît après ≈ 35 cm (pente 2 %). Ailleurs, c'est un vrai film NFT. Volume retenu : ≈ 0,1 L par tube, négligeable.
  - Si le trou est tourné vers le haut par erreur, la lame monte à ≈ 50 mm et noie les racines : marquer le bas de la bague avant collage.
- **Pente 2 %** : 16 mm de dénivelé sur la longueur de l'étagère (818 mm). Le côté gauche (entrée) est plus haut. La pente est donnée par les tasseaux d'appui (le tasseau droit est 16 mm plus bas), les tubes sont posés à plat sur l'étagère.
- Trous : **Ø51 pour des pots 2" (5 cm) partout**, tomates comprises : un trou de 76 mm (pots 3") sur un tube de 100 mm affaiblit le tube et la collerette du pot n'y porte plus que sur deux points. Le fond d'un pot 2" se trouve ≈ 4 à 5 cm au-dessus du fond du tube : repiquer quand les racines dépassent d'au moins 4–5 cm sous le cube, ou arroser les cubes à la main les premiers jours. Entre-axes : [plan 03](../plans/03-vues-de-dessus.svg).

| Niveau | Tube avant | Tube arrière |
|---|---|---|
| A | 4 salades | 5 basilics |
| B | 3 tomates naines (pots 2", tuteurées) | 6 pots de pois (2–3 graines/pot) |

Deux tubes par niveau partout, axes à 110 et 285 mm de l'avant : 175 mm entre tubes, ce qui laisse plus de place à chaque salade et facilite le nettoyage qu'avec trois tubes serrés.

**Total : 4 salades, 5 basilics, 3 tomates, ≈ 15 pieds de pois.**

### Débit et pompe
| | Débit par tube | Tubes | Total |
|---|---|---|---|
| Niveau A | ≈ 1 L/min | 2 | 2 L/min |
| Niveau B | 1,5–2 L/min | 2 | ≈ 3,5 L/min |
| **Total** | | 4 | **≈ 5,5 L/min ≈ 330 L/h** |

Hauteur manométrique : de la surface de l'eau (≈ 100 mm) à l'entrée du niveau B (≈ 1040 mm) ≈ 0,95 m, plus ≈ 0,4 m de pertes (tuyaux, vannes) → **≈ 1,4 m**.

→ **Pompe immergée 1500 à 2500 L/h, Hmax ≥ 3 m, ≤ 40 W.** À 1,4 m elle débite largement plus que nécessaire. L'excédent repasse dans la cuve par une vanne de **by-pass**, ce qui oxygène la solution.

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
| A (salades, basilic) | 220–250 µmol/m²/s | 16 h | 12,7–14,4 mol/m²/j | ≈ 85 µmol/s | **≈ 40 W** |
| B (tomates, pois) | 400–500 | 16 h | 23–29 | ≈ 150 µmol/s | **≈ 65–80 W** |

\* Flux = PPFD × surface / 0,8 (part de la lumière qui atteint les plantes, parois blanches). Puissance = flux / efficacité (≈ 2,3 µmol/J pour des barres, ≈ 2,7 µmol/J pour une bonne carte LED).

Choix pratiques :
- **Niveau A** : barres LED horticoles « full spectrum » de 55 à 75 cm, montées à plat sous l'étagère du dessus. À 12 cm des plantes, des barres réparties sur toute la surface éclairent plus uniformément qu'un seul panneau.
- **Niveau B** : barres ou carte LED de 65 à 80 W, **dimmable**, **suspendue sous le panneau du dessus** par des suspentes à cliquet : on la descend près des jeunes plants puis on la remonte quand ils grandissent (bas de la LED de 1250 à 2100 mm, soit 85 cm de course). Avec des plantes de 40–60 cm, les feuilles du bas reçoivent nettement moins de lumière que le haut : effeuiller le bas des tomates, et envisager plus tard une barre LED verticale sur le côté si la production déçoit.
- Drivers LED placés dans la zone technique : moins de chaleur près des plantes.
- Pièce sombre : la photopériode est entièrement maîtrisée, pas besoin de pièges à lumière.

## 1.5 Façade ouverte : air, chaleur et humidité

L'armoire n'a **ni portes ni ventilateurs** : c'est une étagère ouverte sur l'avant. L'air de la pièce entre par la façade, se réchauffe au contact des LED et ressort en haut de chaque niveau par **convection naturelle**.

### Chaleur
Chaleur dégagée en période d'éclairage : LED ≈ 120 W + pompe ≈ 30 W → **≈ 150 W**, soit l'équivalent d'un petit radiateur d'appoint réglé au minimum. Avec la façade ouverte, cette chaleur part dans la pièce au lieu de s'accumuler dans un caisson fermé.

Ce qu'il faut attendre (estimation, sans mesure) :
- dans la pièce, à 20 °C : **≈ 22–24 °C au niveau des plantes** pendant l'éclairage, un peu plus en haut ;
- **sous l'étagère S2**, l'air chaud de la LED A reste piégé (l'étagère fait couvercle) : c'est l'endroit le plus chaud et le moins aéré du niveau A. En haut du niveau B, la chaleur de la LED B s'accumule sous le dessus de l'armoire.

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

**Consigne retenue : EC 1400–1600 µS/cm, pH 5,8–6,2.** Les salades et le basilic sont dans leur zone, les pois aussi. Les tomates naines produiront moins qu'avec une solution dédiée. HydroponX ne mesure pas le pH : contrôle manuel (stylo pH ou gouttes) deux fois par semaine.

## 1.7 Consommation électrique

| Poste | Puissance | Durée/jour | kWh/jour |
|---|---|---|---|
| LED (A + B) | ≈ 120 W | 16 h | 1,92 |
| Pompe (continu) | ≈ 30 W | 24 h | 0,72 |
| Électronique | ≈ 3 W | 24 h | 0,07 |
| **Total** | | | **≈ 2,7 kWh/jour ≈ 81 kWh/mois** |

Au prix moyen de ≈ 0,235 €/kWh relevé pour novembre 2026 en Belgique ([CallMePower](https://callmepower.be/fr/energie/guides/tarifs/prix-kwh)), cela fait **≈ 19 €/mois**. C'est probablement plus que la valeur marchande des légumes récoltés : l'intérêt est ailleurs (fraîcheur, culture en hiver, plaisir). Le poste principal est l'éclairage : passer à 14 h ou baisser le variateur réduit nettement la facture.
