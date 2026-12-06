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

**Encombrement retenu : 850 × 395 × 2150 mm.** Les 5 mm de marge en profondeur absorbent les butées de porte. Les poignées doivent être encastrées ou de type « push ».

## 1.2 Répartition verticale

| Zone | Hauteur (depuis le sol) | Contenu |
|---|---|---|
| Patins + fond | 0 → 45 | patins réglables 30 mm, fond 15 mm, bac de rétention, détecteur de fuite |
| **Zone technique** | 45 → 495 | cuve ≈ 30 L, pompe, sonar, boîtier IP65 (2 ESP32), drivers LED, alimentations |
| **Niveau A1** | 495 → 940 | étagère S1 (dessus à 510 côté gauche), 3 tubes Ø80, 11 salades, LED A1 sous S2 |
| **Niveau A2** | 940 → 1405 | étagère S2 (955), 3 tubes Ø80, 7 salades + 5 basilics, LED A2 sous S3 |
| **Zone B** | 1405 → 2135 | étagère S3 (1420), 2 tubes Ø100, 3 tomates naines + 6 pots de pois nains, LED B suspendue, 2 ventilateurs |

Pourquoi cet ordre :
- les **salades en bas** : c'est la partie la plus fraîche de l'armoire, et elles montent en graines au-delà de 24 °C environ ;
- les **tomates et pois en haut** : ils aiment la chaleur qui s'accumule sous le plafond, et c'est la seule zone qui offre ≈ 30 cm de hauteur de plante ;
- l'**étagère S1 sert à la fois de plafond technique et de support au niveau A1**, ce qui économise 30 à 40 mm.

### Le point le plus serré : la hauteur
Avec trois niveaux dans 2,09 m intérieurs, chaque niveau n'a que la place pour des plantes **compactes** :

| Niveau | Hauteur libre au-dessus du tube | Plante à maturité | Distance plante → LED |
|---|---|---|---|
| A1 | 320 mm | ≈ 170–200 mm | ≈ 120 mm |
| A2 | 340 mm | ≈ 200–220 mm | ≈ 120 mm |
| B | 490 mm (LED en position nominale) | ≈ 250–300 mm | ≈ 180 mm |

**Conséquence sur les variétés** (à respecter, sinon les plantes touchent les LED) :
- salades : laitues à couper, feuille de chêne, mini-romaines type « Little Gem » ;
- basilic : pincer régulièrement, à garder sous 20 cm ;
- tomates : **micro-naines** (Micro Tom, Red Robin, Pigmy… ≈ 15–30 cm) ;
- pois : **nains** type « Tom Thumb » / « Tom Pouce » (15–20 cm selon les grainetiers).

Si tu préfères des tomates cerises « normales », il faut renoncer à un niveau de salades.

## 1.3 Circuit NFT

### Gouttières
- Tubes PVC d'évacuation : **Ø80 en zone A** (Ø75 convient si c'est ce que vend ton magasin), **Ø100 en zone B** (diamètre courant en France ; en Belgique le Ø110 est plus répandu et convient aussi, les plans gardent alors 10 mm de moins en hauteur), longueur 700 mm entre bouchons.
- **Pente 2 %** : 16 mm de dénivelé sur la longueur de l'étagère (818 mm). Le côté gauche (entrée) est plus haut. La pente est donnée par les tasseaux d'appui (le tasseau droit est 16 mm plus bas), les tubes sont posés à plat sur l'étagère.
- Trous : Ø51 pour pots 2" (salades, basilic, pois), Ø76 pour pots 3" (tomates). Entre-axes et quinconce : [plan 03](../plans/03-vues-de-dessus.svg).

| Niveau | Tube avant | Tube milieu | Tube arrière |
|---|---|---|---|
| A1 | 4 salades | 3 salades (quinconce) | 4 salades |
| A2 | 4 salades | 3 salades (quinconce) | 5 basilics |
| B | 3 tomates naines (pots 3") | — | 6 pots de pois (2–3 graines/pot) |

**Total : 18 salades, 5 basilics, 3 tomates, ≈ 15 pieds de pois.**

### Débit et pompe
| | Débit par tube | Tubes | Total |
|---|---|---|---|
| Zone A | ≈ 1 L/min | 6 | 6 L/min |
| Zone B | 1,5–2 L/min | 2 | ≈ 3,5 L/min |
| **Total** | | 8 | **≈ 9,5 L/min ≈ 570 L/h** |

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
- **Zone B** : barres ou carte LED de 65 à 80 W, **dimmable**, suspendue par des suspentes à cliquet pour la remonter quand les plantes grandissent (1900 → 2055 mm).
- Drivers LED placés dans la zone technique : moins de chaleur près des plantes.
- Pièce sombre : la photopériode est entièrement maîtrisée, pas besoin de pièges à lumière.

## 1.5 Ventilation et température

Chaleur dégagée en période d'éclairage : LED ≈ 160 W + pompe ≈ 30 W → **≈ 190 W**.

Débit d'air pour limiter l'échauffement à ΔT :
`Q = P / (ρ · cp · ΔT) = 190 / (1,2 × 1005 × 4) ≈ 0,039 m³/s ≈ 140 m³/h` pour ΔT = 4 °C.

→ **2 ventilateurs 120 mm 12 V** (≈ 100 m³/h chacun à l'air libre, ≈ 130 m³/h ensemble une fois montés) en extraction sous le plafond. Température attendue : **≈ 24–25 °C** dans la zone B avec 20 °C dans la pièce, un peu moins en bas.

Circulation : 2 grilles 150 × 150 dans la porte basse → zone technique → **jeu de 40 mm à l'avant** de chaque étagère → ventilateurs. Les étagères pleines empêchent l'air chaud d'un niveau de monter au travers du suivant.

L'automate gère la ventilation (voir [§ 4.5](04-electronique-et-firmware.md#45-logique-de-lautomate)) : en marche quand une lumière est allumée, au-dessus de 26 °C ou 75 % HR, et 10 min par heure la nuit (purge de l'humidité).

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
| Ventilateurs + électronique | ≈ 10 W | 24 h | 0,24 |
| **Total** | | | **≈ 3,5 kWh/jour ≈ 105 kWh/mois** |

Au prix moyen de ≈ 0,235 €/kWh relevé pour novembre 2026 en Belgique ([CallMePower](https://callmepower.be/fr/energie/guides/tarifs/prix-kwh)), cela fait **≈ 25 €/mois**. C'est probablement plus que la valeur marchande des légumes récoltés : l'intérêt est ailleurs (fraîcheur, culture en hiver, plaisir). Le poste principal est l'éclairage : passer à 14 h ou baisser le variateur réduit nettement la facture.
