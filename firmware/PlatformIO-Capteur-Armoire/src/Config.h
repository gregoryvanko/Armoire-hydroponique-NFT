#pragma once

// Configuration du Module Capteur de l'armoire.
// Broches et IDs 0x101–0x104 identiques à HydroponX/PlatformIO-Capteur/src/Config.h.

// ── PIN ───────────────────────────────────────────────────────────────────────
constexpr uint8_t CONFIG_PIN_DS18B20   = 4;
constexpr uint8_t CONFIG_PIN_WaterPres = 35;
constexpr uint8_t CONFIG_PIN_TRIG      = 5;
constexpr uint8_t CONFIG_PIN_ECHO      = 18;
constexpr uint8_t CONFIG_PIN_TDS       = 34;
constexpr uint8_t CONFIG_PIN_CAN_TX    = 17;
constexpr uint8_t CONFIG_PIN_CAN_RX    = 16;
// Ajouts armoire
constexpr uint8_t CONFIG_PIN_I2C_SDA   = 21;  // SHT31
constexpr uint8_t CONFIG_PIN_I2C_SCL   = 22;
constexpr uint8_t CONFIG_PIN_FUITE     = 39;  // sortie DO du détecteur de fuite (entrée seule)
// Module détecteur (comparateur LM393) : sortie à l'état bas quand la sonde est mouillée
constexpr bool    CONFIG_FUITE_ACTIVE_LOW = true;

// ── Loop ──────────────────────────────────────────────────────────────────────
constexpr uint16_t CONFIG_BAUDRATE        = 9600;
constexpr uint32_t CONFIG_MESURE_INTERVAL = 60000;

// ── CAN ───────────────────────────────────────────────────────────────────────
constexpr uint32_t CONFIG_CAN_BAUDRATE        = 500000;
constexpr uint32_t CONFIG_CAN_ID_waterTemp    = 0x101;
constexpr uint32_t CONFIG_CAN_ID_waterEc      = 0x102;
constexpr uint32_t CONFIG_CAN_ID_waterLevel   = 0x103;
constexpr uint32_t CONFIG_CAN_ID_waterPresent = 0x104;
constexpr uint32_t CONFIG_CAN_ID_airTemp      = 0x105;
constexpr uint32_t CONFIG_CAN_ID_airHum       = 0x106;
constexpr uint32_t CONFIG_CAN_ID_leak         = 0x107;
