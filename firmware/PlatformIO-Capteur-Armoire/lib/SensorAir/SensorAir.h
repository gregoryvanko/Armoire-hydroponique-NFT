#pragma once
#include <Arduino.h>
#include <Adafruit_SHT31.h>

// Température et humidité de l'air (SHT31 / SHT30, bus I2C).
// En cas d'absence du capteur : température -127 et humidité -1
// (même convention que le DS18B20 de HydroponX).
class SensorAir {
  public:
    SensorAir(uint8_t sda, uint8_t scl, uint8_t address = 0x44);
    void begin();
    void read(float& temperature, float& humidity);

  private:
    uint8_t _sda, _scl, _address;
    bool _ok = false;
    Adafruit_SHT31 _sht;
};
