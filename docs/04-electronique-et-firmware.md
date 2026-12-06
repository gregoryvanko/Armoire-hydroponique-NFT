# 4. Électronique et firmware

L'armoire reprend l'architecture de [HydroponX](https://github.com/gregoryvanko/HydroponX) : **deux ESP32 reliés par un bus CAN**, un Module Capteur et un Module Gateway (Wi-Fi, MQTT, tableau de bord, OTA).

Le dépôt HydroponX est inclus comme **sous-module git** dans [`firmware/HydroponX`](../firmware/), figé sur le commit `ed4baf0`. Les bibliothèques sont utilisées **directement depuis le sous-module** (`lib_extra_dirs`), sans copie : une correction faite dans HydroponX profite à l'armoire après `git submodule update --remote`.

```
firmware/
├── HydroponX/                     sous-module (ESPConnect, CANManager, RelayController, capteurs d'eau)
├── PlatformIO-Capteur-Armoire/    Module Capteur : HydroponX + SHT31 (air) + détecteur de fuite
│   ├── src/main.cpp, src/Config.h
│   └── lib/SensorAir/             SHT31 (I2C)
└── PlatformIO-Gateway-Armoire/    Module Gateway : 3 relais utilisés (+1 libre) + automate local
    ├── src/main.cpp, src/Config.h, src/WebPage.h
    ├── lib/Automate/              logique pure (sans Arduino), testée sur PC
    └── test/test_automate/        15 tests Unity (pio test -e native)
```

## 4.1 Ce qui change par rapport à HydroponX

| | HydroponX (extérieur) | Armoire |
|---|---|---|
| Capteurs d'eau | DS18B20, EC, sonar, retour | **identiques** (mêmes broches, mêmes IDs CAN 0x101–0x104) |
| Air | — | **SHT31** (CAN 0x105 température, 0x106 humidité) |
| Fuite | — | **détecteur au fond** (CAN 0x107) |
| Relais | 2, pilotés uniquement par MQTT | **4**, pilotés par un **automate local**, forçables par MQTT ou web |
| Topics | `hydro1/…` | `armoire1/…` |
| Point d'accès de configuration | `HydroponX-Setup` | `Armoire-Setup` |

Pourquoi un automate local : à l'intérieur, une lumière qui reste allumée ou une pompe qui tourne pendant une fuite ont des conséquences plus graves qu'à l'extérieur. L'armoire doit donc continuer à suivre ses horaires et ses sécurités **même si le broker MQTT ou le Wi-Fi tombe**. Le pilotage MQTT reste possible (forçage, retour en AUTO).

## 4.2 Câblage

Schéma : [plan 06](../plans/06-schema-electrique.svg).

### Module Capteur

| Capteur | Broche ESP32 | Remarques |
|---|---|---|
| DS18B20 (eau) | GPIO 4 | pull-up 4,7 kΩ vers 5 V (comme HydroponX) |
| Sonde EC (TDS) | GPIO 34 | |
| JSN-SR04T Trig / Echo | GPIO 5 / GPIO 18 | Echo par diviseur 5 V → 3,3 V |
| Présence d'eau (retour) | GPIO 35 | |
| **SHT31 SDA / SCL** | **GPIO 21 / GPIO 22** | 3,3 V, câble ≤ 2 m, bus ralenti à 50 kHz |
| **Détecteur de fuite (DO)** | **GPIO 39** | module LM393 alimenté en 3,3 V ; sortie basse = mouillé |
| CAN RX / TX | GPIO 16 / GPIO 17 | SN65HVD230 en 3,3 V |

### Module Gateway

| Composant | Broche ESP32 | Remarques |
|---|---|---|
| Relais 1 : pompe | GPIO 32 | actif à l'état bas (comme HydroponX) |
| Relais 2 : LED zone A | GPIO 33 | coupe les deux drivers A1 et A2 |
| **Relais 3 : LED zone B** | **GPIO 25** | |
| Relais 4 : libre | GPIO 26 | réserve (ex. petit ventilateur de brassage, remplissage auto) : non câblé dans le firmware |
| CAN RX / TX | GPIO 16 / GPIO 17 | SN65HVD230 |

Module 4 relais : retirer le cavalier JD-VCC, alimenter **JD-VCC en 5 V** (bobines) et **VCC en 3,3 V** (entrées), comme sur HydroponX. Les GND de l'ESP32, des capteurs et du module relais sont communs.

### Bus CAN
Paire torsadée entre les deux SN65HVD230 (CANH–CANH, CANL–CANL), **résistance de 120 Ω à chaque extrémité** (souvent déjà présente sur les modules). Les deux modules sont dans le même boîtier : quelques dizaines de centimètres suffisent.

### 230 V
Phase → porte-fusible 5 A → contacts des relais 1 à 3 → pompe, drivers LED A, driver LED B. Neutre et terre directs. Prise sur un circuit protégé par un **différentiel 30 mA**. **Le câblage 230 V doit être réalisé ou contrôlé par une personne qualifiée.**

## 4.3 Compilation et téléversement

Prérequis : [PlatformIO](https://platformio.org/) (extension VS Code ou CLI), comme pour HydroponX.

```bash
# Récupérer le sous-module HydroponX (une seule fois)
git submodule update --init

# Module Capteur
cd firmware/PlatformIO-Capteur-Armoire
pio run -t upload
pio device monitor

# Module Gateway
cd ../PlatformIO-Gateway-Armoire
cp secrets.ini.example secrets.ini   # puis renseigner le mot de passe OTA et l'adresse IP
pio run -t upload                    # premier téléversement par USB
pio run -e esp32dev_ota -t upload    # mises à jour suivantes par le réseau

# Tests de l'automate, sur PC (sans carte)
pio test -e native
```

Premier démarrage du Gateway : se connecter au Wi-Fi **`Armoire-Setup`**, choisir le réseau, puis ouvrir `http://<ip>/status` pour configurer MQTT. Le tableau de bord est sur `http://<ip>/`.

## 4.4 MQTT

Préfixe : `armoire1` (constantes dans `src/Config.h`).

### Publiés par le Gateway

| Topic | Exemple | Description |
|---|---|---|
| `armoire1/waterTemp` | `21.50` | température de l'eau (°C) |
| `armoire1/waterEc` | `1480.00` | conductivité (µS/cm) |
| `armoire1/waterLevel` | `31.2` | distance sonar → eau (cm) |
| `armoire1/waterLevelPct` | `62` | remplissage (%), si la cuve est configurée |
| `armoire1/waterPresent` | `1` | retour d'eau présent |
| `armoire1/airTemp` | `24.3` | température de l'air (°C) |
| `armoire1/airHum` | `68.0` | humidité relative (%) |
| `armoire1/leak` | `0` | fuite détectée (`1`) |
| `armoire1/state/<sortie>` | `ON` | état réel de la sortie (retenu) |
| `armoire1/mode/<sortie>` | `AUTO` | `AUTO`, `ON` ou `OFF` (retenu) |
| `armoire1/alarm` | `OK` | `OK` ou liste : `FUITE,NIVEAU_BAS,PAS_DE_RETOUR,TEMP_HAUTE,HEURE_INCONNUE` (retenu) |
| `armoire1/error` | `OK` | `CAN_TIMEOUT: aucun message du capteur` (retenu, comme HydroponX) |
| `armoire1/status` | `online` | géré par ESPConnect (Last Will `offline`) |

`<sortie>` : `pompe`, `lumiereA`, `lumiereB`.

### Souscrits

| Topic | Valeurs | Effet |
|---|---|---|
| `armoire1/cmd/<sortie>` | `ON` / `1` | force la sortie en marche |
| | `OFF` / `0` | force la sortie à l'arrêt |
| | `AUTO` | rend la main à l'automate |
| `armoire1/cmd/acquitter` | (quelconque) | acquitte les alarmes mémorisées |

Les modes forcés ne sont pas mémorisés : après un redémarrage, toutes les sorties repartent en `AUTO`.

## 4.5 Logique de l'automate

Code : [`lib/Automate/Automate.cpp`](../firmware/PlatformIO-Gateway-Armoire/lib/Automate/Automate.cpp). Calcul chaque seconde.

| Sortie | Règle en AUTO |
|---|---|
| Lumière A | allumée de `début` à `début + durée` (défaut 06:00, 16 h) |
| Lumière B | idem, réglage séparé (défaut 06:00, 16 h) |
| Pompe | **marche continue** par défaut (NFT). Option cycle marche/arrêt en minutes |

### Sécurités de la pompe (prioritaires, même en mode forcé ON)

| Alarme | Déclenchement | Fin |
|---|---|---|
| `FUITE` | le détecteur au fond est mouillé | **acquittement manuel**, une fois le fond sec |
| `NIVEAU_BAS` | remplissage < 15 % | automatique à ≥ 20 % |
| `PAS_DE_RETOUR` | pompe en marche depuis 5 min et le capteur de retour ne voit pas d'eau (mesure reçue après 2 min 30) | **acquittement manuel** |

Une gouttière bouchée ou un tuyau déboîté se manifeste d'abord par l'absence de retour : couper la pompe évite de vider la cuve sur le sol.

### Autres alarmes (information)
- `TEMP_HAUTE` : air ≥ 28 °C (fin < 26 °C). Réglable.
- `HUM_HAUTE` : humidité ≥ 80 % (fin < 75 %). Réglable.

Sans ventilateurs, l'armoire **ne régule plus l'air** : ces deux alarmes servent seulement à prévenir (MQTT `armoire1/alarm` + bandeau). À vous d'agir sur la pièce (aération, déshumidificateur) ou sur les LED (variateurs).
- `HEURE_INCONNUE` : l'heure n'a jamais été synchronisée (pas de Wi-Fi au démarrage) → **lumières éteintes**, la pompe continue. Une fois synchronisée, l'ESP32 garde l'heure même si le Wi-Fi tombe.

### Mesures périmées
Une mesure de plus de 5 minutes n'est plus utilisée (capteur muet) : la sécurité correspondante ne se déclenche plus, mais elle ne bloque pas la pompe non plus. Le Gateway signale en parallèle `CAN_TIMEOUT` sur `armoire1/error`. C'est un choix : **les racines en NFT sèchent en quelques heures sans eau**, couper la pompe sur une simple perte de communication tuerait les plantes.

## 4.6 Tableau de bord

`http://<ip>/` (même style que HydroponX) :
- mesures eau, air, fuite ;
- bandeau d'alarme avec bouton **Acquitter** ;
- 3 cartes de sortie avec boutons **AUTO / ON / OFF** ;
- réglages de l'automate (horaires, cycle de pompe, seuils d'alarme température et humidité, niveau minimum), enregistrés en mémoire (NVS) ;
- calibration de la cuve (distances sonar « cuve pleine » et « cuve vide »).

## 4.7 Ce qui a été vérifié, et ce qui ne l'a pas été

- ✅ L'automate (toute la logique de décision) est couvert par 15 tests unitaires, qui passent sur PC.
- ✅ Les deux `main.cpp` ont été vérifiés syntaxiquement contre des en-têtes simplifiés, et le JavaScript du tableau de bord a été contrôlé.
- ⚠️ **Le firmware n'a pas été compilé pour l'ESP32 ni testé sur une carte réelle** : la chaîne de compilation Espressif n'était pas téléchargeable dans l'environnement où il a été écrit. Lancer `pio run` dans les deux dossiers avant le premier téléversement, et vérifier chaque sortie au banc avant de brancher le 230 V.
