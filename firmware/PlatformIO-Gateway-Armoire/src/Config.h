#pragma once

#include <Arduino.h>

// Configuration du Module Gateway de l'armoire hydroponique NFT.
// Même structure que HydroponX/PlatformIO-Gateway/src/Config.h, avec quatre
// relais, les mesures d'air et de fuite, et les topics "armoire1/…".

// ── Appareil ──────────────────────────────────────────────────────────────────
// Nom d'appareil : hostname, identifiant client MQTT et topic de statut
// ("armoire1/status"). Peut être modifié depuis la page /status d'ESPConnect,
// mais les topics ci-dessous restent préfixés par "armoire1".
constexpr const char* CONFIG_DEVICE_NAME = "armoire1";
constexpr const char* CONFIG_AP_NAME     = "Armoire-Setup";

// ── OTA ───────────────────────────────────────────────────────────────────────
#ifndef CONFIG_OTA_PASSWORD
#error "CONFIG_OTA_PASSWORD non défini : créer secrets.ini à partir de secrets.ini.example"
#endif
static_assert(sizeof(CONFIG_OTA_PASSWORD) > 1, "Le mot de passe OTA ne doit pas être vide");
constexpr uint16_t CONFIG_OTA_PORT = 3232;

// ── PIN ───────────────────────────────────────────────────────────────────────
constexpr uint8_t CONFIG_PIN_CAN_TX = 17;
constexpr uint8_t CONFIG_PIN_CAN_RX = 16;
// Module 4 relais à optocoupleurs, actifs à l'état bas (comme HydroponX)
constexpr uint8_t CONFIG_PIN_RELAY_POMPE       = 32;  // relais 1 : pompe 230 V
constexpr uint8_t CONFIG_PIN_RELAY_LUMIERE_A   = 33;  // relais 2 : drivers LED zone A (230 V)
constexpr uint8_t CONFIG_PIN_RELAY_LUMIERE_B   = 25;  // relais 3 : driver LED zone B (230 V)
constexpr uint8_t CONFIG_PIN_RELAY_VENTILATION = 26;  // relais 4 : ventilateurs 12 V
constexpr bool    CONFIG_RELAY_ACTIVE_LOW      = true;

// ── Série ─────────────────────────────────────────────────────────────────────
constexpr uint32_t CONFIG_BAUDRATE = 115200;

// ── MQTT Topics ───────────────────────────────────────────────────────────────
// Mesures (mêmes noms que HydroponX, préfixe armoire1)
constexpr const char* CONFIG_TOPIC_waterTemp     = "armoire1/waterTemp";
constexpr const char* CONFIG_TOPIC_waterEc       = "armoire1/waterEc";
constexpr const char* CONFIG_TOPIC_waterLevel    = "armoire1/waterLevel";
constexpr const char* CONFIG_TOPIC_waterPresent  = "armoire1/waterPresent";
constexpr const char* CONFIG_TOPIC_waterLevelPct = "armoire1/waterLevelPct";
constexpr const char* CONFIG_TOPIC_airTemp       = "armoire1/airTemp";
constexpr const char* CONFIG_TOPIC_airHum        = "armoire1/airHum";
constexpr const char* CONFIG_TOPIC_leak          = "armoire1/leak";
// Diagnostic
constexpr const char* CONFIG_TOPIC_error         = "armoire1/error";  // CAN_TIMEOUT / OK (retenu)
constexpr const char* CONFIG_TOPIC_alarm         = "armoire1/alarm";  // OK ou liste d'alarmes (retenu)
// Sorties : état et mode publiés (retenus), commandes reçues
constexpr const char* CONFIG_TOPIC_STATE_PREFIX  = "armoire1/state/";  // + nom de sortie : ON / OFF
constexpr const char* CONFIG_TOPIC_MODE_PREFIX   = "armoire1/mode/";   // + nom de sortie : AUTO / ON / OFF
constexpr const char* CONFIG_TOPIC_CMD           = "armoire1/cmd/#";
constexpr const char* CONFIG_TOPIC_CMD_PREFIX    = "armoire1/cmd/";    // + nom de sortie : ON|1 / OFF|0 / AUTO
constexpr const char* CONFIG_TOPIC_CMD_ACK       = "armoire1/cmd/acquitter";

// Noms des sorties dans les topics (même ordre que armoire::Sortie)
constexpr const char* CONFIG_NOMS_SORTIES[] = {"pompe", "lumiereA", "lumiereB", "ventilation"};

// ── CAN ───────────────────────────────────────────────────────────────────────
// 0x101–0x104 : identiques à HydroponX. 0x105–0x107 : ajoutés pour l'armoire.
constexpr uint32_t CONFIG_CAN_BAUDRATE        = 500000;
constexpr uint32_t CONFIG_CAN_ID_waterTemp    = 0x101;
constexpr uint32_t CONFIG_CAN_ID_waterEc      = 0x102;
constexpr uint32_t CONFIG_CAN_ID_waterLevel   = 0x103;
constexpr uint32_t CONFIG_CAN_ID_waterPresent = 0x104;
constexpr uint32_t CONFIG_CAN_ID_airTemp      = 0x105;  // float, °C (-127 : capteur absent)
constexpr uint32_t CONFIG_CAN_ID_airHum       = 0x106;  // float, %HR (-1 : capteur absent)
constexpr uint32_t CONFIG_CAN_ID_leak         = 0x107;  // bool, eau au fond de l'armoire

constexpr uint32_t CONFIG_CAN_TIMEOUT_MS = 3 * 60000;

// Une mesure plus ancienne que ce délai n'est plus utilisée par l'automate
// (le capteur émet toutes les 60 s).
constexpr uint32_t CONFIG_MESURE_VALIDITE_MS = 5 * 60000;

// Période de calcul de l'automate
constexpr uint32_t CONFIG_AUTOMATE_INTERVAL_MS = 1000;

// ── NVS ───────────────────────────────────────────────────────────────────────
constexpr const char* CONFIG_NVS_NAMESPACE = "armoire_cfg";
constexpr float       CONFIG_LEVEL_MAX_CM  = 500.0f;

// ── NTP ───────────────────────────────────────────────────────────────────────
// Heure de Bruxelles (CET/CEST). Sans heure synchronisée, les lumières restent
// éteintes (alarme HEURE_INCONNUE) ; la pompe et la ventilation continuent.
constexpr const char* CONFIG_NTP_TZ      = "CET-1CEST,M3.5.0,M10.5.0/3";
constexpr const char* CONFIG_NTP_SERVER1 = "be.pool.ntp.org";
constexpr const char* CONFIG_NTP_SERVER2 = "pool.ntp.org";
