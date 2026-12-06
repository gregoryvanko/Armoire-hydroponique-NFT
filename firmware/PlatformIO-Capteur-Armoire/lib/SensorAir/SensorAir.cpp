#include "SensorAir.h"
#include <Wire.h>
#include <math.h>

SensorAir::SensorAir(uint8_t sda, uint8_t scl, uint8_t address)
  : _sda(sda), _scl(scl), _address(address) {}

void SensorAir::begin() {
  Wire.begin(_sda, _scl);
  Wire.setClock(50000);  // fréquence réduite : câble de 1 à 2 m jusqu'au capteur
  _ok = _sht.begin(_address);
  Serial.println(_ok ? "[Air] Capteur initialisé." : "[Air] ERREUR : SHT31 introuvable");
}

void SensorAir::read(float& temperature, float& humidity) {
  if (!_ok) _ok = _sht.begin(_address);  // nouvelle tentative (capteur rebranché)
  float t = _ok ? _sht.readTemperature() : NAN;
  float h = _ok ? _sht.readHumidity() : NAN;
  temperature = isnan(t) ? -127.0f : t;
  humidity    = isnan(h) ? -1.0f : h;
}
