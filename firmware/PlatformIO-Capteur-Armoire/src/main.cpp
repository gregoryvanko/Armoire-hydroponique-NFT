// board : ESP32 (Arduino core)
//
// Module Capteur de l'armoire : même programme que le Module Capteur HydroponX
// (eau : température, conductivité, niveau, retour), plus l'air (SHT31) et un
// détecteur de fuite au fond de l'armoire. Toutes les mesures partent sur le
// bus CAN toutes les 60 s.

#include <Arduino.h>
#include "Config.h"
#include "SensorTemperature.h"
#include "SensorWaterPresent.h"
#include "SensorSonar.h"
#include "SensorTDS.h"
#include "SensorAir.h"
#include "CANManager.h"

CANManager can;

SensorTemperature  SensorTemperature1(CONFIG_PIN_DS18B20);
SensorWaterPresent SensorWaterPresent1(CONFIG_PIN_WaterPres, false);
SensorSonar        SensorSonar1(CONFIG_PIN_TRIG, CONFIG_PIN_ECHO);
SensorTDS          SensorTDS1(CONFIG_PIN_TDS);
SensorAir          SensorAir1(CONFIG_PIN_I2C_SDA, CONFIG_PIN_I2C_SCL);
// GPIO 39 n'a pas de pull-up interne : le module détecteur pilote lui-même sa sortie.
SensorWaterPresent SensorFuite(CONFIG_PIN_FUITE, false);

uint32_t lastMesure = 0;

void setup() {
  Serial.begin(CONFIG_BAUDRATE);
  delay(1000);
  Serial.println("\n[Setup] start (armoire)");

  SensorTemperature1.begin();
  SensorWaterPresent1.begin();
  SensorSonar1.begin();
  SensorTDS1.begin();
  SensorAir1.begin();
  SensorFuite.begin();

  if (!can.begin(CONFIG_PIN_CAN_RX, CONFIG_PIN_CAN_TX, CONFIG_CAN_BAUDRATE)) {
    Serial.println("[Setup] ERREUR: Impossible d'initialiser le CAN!");
    while (1) delay(100);
  }
  Serial.println("[Setup] done");
}

void loop() {
  uint32_t now = millis();
  if (now - lastMesure < CONFIG_MESURE_INTERVAL) return;
  lastMesure = now;

  float waterTemp    = SensorTemperature1.read();
  bool  waterPresent = SensorWaterPresent1.read();
  float waterLevel   = SensorSonar1.measureMedianCm(9);
  float waterEc      = SensorTDS1.readEC(waterTemp);
  float airTemp, airHum;
  SensorAir1.read(airTemp, airHum);
  bool niveauHaut = SensorFuite.read();
  bool fuite      = CONFIG_FUITE_ACTIVE_LOW ? !niveauHaut : niveauHaut;

  can.sendFloat(CONFIG_CAN_ID_waterTemp, waterTemp);       delay(10);
  can.sendFloat(CONFIG_CAN_ID_waterEc, waterEc);           delay(10);
  can.sendFloat(CONFIG_CAN_ID_waterLevel, waterLevel);     delay(10);
  can.sendBool(CONFIG_CAN_ID_waterPresent, waterPresent);  delay(10);
  can.sendFloat(CONFIG_CAN_ID_airTemp, airTemp);           delay(10);
  can.sendFloat(CONFIG_CAN_ID_airHum, airHum);             delay(10);
  can.sendBool(CONFIG_CAN_ID_leak, fuite);                 delay(10);

  Serial.printf("Send CAN => Eau %.2f°C EC=%.0fµS/cm Niveau=%.1fcm Retour=%s | Air %.1f°C %.0f%% | Fuite=%s\n",
                waterTemp, waterEc, waterLevel, waterPresent ? "OUI" : "NON",
                airTemp, airHum, fuite ? "OUI" : "NON");
}
