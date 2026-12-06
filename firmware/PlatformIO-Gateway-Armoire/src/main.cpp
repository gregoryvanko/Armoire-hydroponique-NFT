// board : ESP32 (Arduino core)
//
// Module Gateway de l'armoire hydroponique NFT, dérivé du Gateway HydroponX :
//  - ESPConnect (bibliothèque HydroponX) gère le Wi-Fi, MQTT, l'OTA et le
//    serveur web ;
//  - les mesures reçues sur le bus CAN (eau, air, fuite) sont publiées sur MQTT ;
//  - l'automate (lib/Automate) pilote localement les quatre relais : pompe,
//    lumière zone A, lumière zone B, ventilation. L'armoire continue donc de
//    fonctionner si le broker MQTT est indisponible ;
//  - chaque sortie peut être forcée (ON / OFF) ou remise en AUTO par MQTT ou
//    depuis le tableau de bord (http://<ip>/) ;
//  - les réglages (horaires, cycle de pompe, seuils) sont enregistrés en NVS.

#include <Arduino.h>
#include <ESPConnect.h>
#include <Preferences.h>
#include <time.h>
#include <math.h>
#include "Config.h"
#include "CANManager.h"
#include "RelayController.h"
#include "Automate.h"
#include "WebPage.h"

using armoire::Automate;
using armoire::Entrees;
using armoire::Mode;
using armoire::Reglages;
using armoire::Sortie;

// ── Objets globaux ────────────────────────────────────────────────────────────
CANManager can;
Automate   automate;

RelayController relais[armoire::NB_SORTIES] = {
    RelayController(CONFIG_PIN_RELAY_POMPE, CONFIG_RELAY_ACTIVE_LOW),
    RelayController(CONFIG_PIN_RELAY_LUMIERE_A, CONFIG_RELAY_ACTIVE_LOW),
    RelayController(CONFIG_PIN_RELAY_LUMIERE_B, CONFIG_RELAY_ACTIVE_LOW),
    RelayController(CONFIG_PIN_RELAY_VENTILATION, CONFIG_RELAY_ACTIVE_LOW),
};

// ── Dernières mesures reçues ──────────────────────────────────────────────────
struct Mesure {
  float    value      = 0;
  bool     valid      = false;  // au moins une mesure correcte reçue
  time_t   received   = 0;      // heure de réception (0 : heure non synchronisée)
  uint32_t receivedMs = 0;      // millis() de réception
};

static Mesure mesureTemp, mesureEc, mesureLevel, mesurePresent;
static Mesure mesureAirTemp, mesureAirHum, mesureFuite;
static time_t lastCanTime = 0;
static bool   canTimedOut = false;

static bool recente(const Mesure& m) {
  return m.valid && millis() - m.receivedMs < CONFIG_MESURE_VALIDITE_MS;
}

// ── Configuration de la cuve (NVS, même principe que HydroponX) ───────────────
static float niveauHaut = 0;  // distance capteur → eau, cuve pleine (cm)
static float niveauBas  = 0;  // distance capteur → eau, cuve vide (cm)

static bool cuveConfiguree() { return niveauHaut > 0 && niveauBas > niveauHaut; }

static float pourcentageCuve(float distance) {
  if (!cuveConfiguree() || distance < 0) return -1;
  float pct = (niveauBas - distance) / (niveauBas - niveauHaut) * 100.0f;
  return constrain(pct, 0.0f, 100.0f);
}

// ── Réglages de l'automate (NVS) ──────────────────────────────────────────────
static void chargerConfig() {
  Preferences p;
  p.begin(CONFIG_NVS_NAMESPACE, true);
  niveauHaut = p.getFloat("lvlHigh", 0);
  niveauBas  = p.getFloat("lvlLow", 0);

  Reglages r;  // valeurs par défaut de Automate.h
  r.lumiereADebut  = p.getUShort("aDeb", r.lumiereADebut);
  r.lumiereADuree  = p.getUShort("aDur", r.lumiereADuree);
  r.lumiereBDebut  = p.getUShort("bDeb", r.lumiereBDebut);
  r.lumiereBDuree  = p.getUShort("bDur", r.lumiereBDuree);
  r.pompeMarcheMin = p.getUShort("pOn", r.pompeMarcheMin);
  r.pompeArretMin  = p.getUShort("pOff", r.pompeArretMin);
  r.ventTempMax    = p.getFloat("vTMax", r.ventTempMax);
  r.ventHumMax     = p.getFloat("vHMax", r.ventHumMax);
  r.ventPurgeMin   = p.getUChar("vPurge", r.ventPurgeMin);
  r.niveauMinPct   = p.getUChar("nMin", r.niveauMinPct);
  p.end();
  automate.setReglages(r);
  Serial.printf("[Config] Cuve haut=%.1fcm bas=%.1fcm | Lumière A %u+%umin, B %u+%umin | "
                "Pompe %u/%umin | Vent %.1f°C %.0f%% purge %umin | Niveau min %u%%\n",
                niveauHaut, niveauBas, r.lumiereADebut, r.lumiereADuree, r.lumiereBDebut,
                r.lumiereBDuree, r.pompeMarcheMin, r.pompeArretMin, r.ventTempMax,
                r.ventHumMax, r.ventPurgeMin, r.niveauMinPct);
}

static bool enregistrerCuve(float haut, float bas) {
  Preferences p;
  if (!p.begin(CONFIG_NVS_NAMESPACE, false)) return false;
  bool ok = p.putFloat("lvlHigh", haut) == sizeof(float) && p.putFloat("lvlLow", bas) == sizeof(float);
  p.end();
  if (ok) {
    niveauHaut = haut;
    niveauBas  = bas;
  }
  return ok;
}

static bool enregistrerReglages(const Reglages& r) {
  Preferences p;
  if (!p.begin(CONFIG_NVS_NAMESPACE, false)) return false;
  bool ok = p.putUShort("aDeb", r.lumiereADebut) && p.putUShort("aDur", r.lumiereADuree) &&
            p.putUShort("bDeb", r.lumiereBDebut) && p.putUShort("bDur", r.lumiereBDuree) &&
            p.putUShort("pOn", r.pompeMarcheMin) && p.putUShort("pOff", r.pompeArretMin) &&
            p.putFloat("vTMax", r.ventTempMax) && p.putFloat("vHMax", r.ventHumMax) &&
            p.putUChar("vPurge", r.ventPurgeMin) && p.putUChar("nMin", r.niveauMinPct);
  p.end();
  if (ok) automate.setReglages(r);
  return ok;
}

// ── Heure (NTP) ───────────────────────────────────────────────────────────────
static bool ntpStarted = false;

static bool heureSynchronisee() { return time(nullptr) > 1704067200; }  // > 01/01/2024
static time_t maintenant() { return heureSynchronisee() ? time(nullptr) : 0; }

static void demarrerNtp() {
  if (ntpStarted || !espConnect.isWifiConnected()) return;
  configTzTime(CONFIG_NTP_TZ, CONFIG_NTP_SERVER1, CONFIG_NTP_SERVER2);
  ntpStarted = true;
  Serial.println("[NTP] Synchronisation démarrée (Europe/Bruxelles)");
}

// Minutes depuis minuit (heure locale), ou -1 si l'heure est inconnue.
static int16_t minuteDuJour() {
  if (!heureSynchronisee()) return -1;
  time_t t = time(nullptr);
  struct tm tmLocal;
  localtime_r(&t, &tmLocal);
  return (int16_t)(tmLocal.tm_hour * 60 + tmLocal.tm_min);
}

static String formaterHeure(time_t t) {
  if (t == 0) return "";
  struct tm tmLocal;
  localtime_r(&t, &tmLocal);
  char buf[24];
  strftime(buf, sizeof(buf), "%d/%m/%Y %H:%M:%S", &tmLocal);
  return String(buf);
}

// ── Textes ────────────────────────────────────────────────────────────────────
static const char* texteMode(Mode m) {
  switch (m) {
    case Mode::ForceOn:  return "ON";
    case Mode::ForceOff: return "OFF";
    default:             return "AUTO";
  }
}

static String texteAlarmes(uint8_t a) {
  if (a == armoire::ALARME_AUCUNE) return "OK";
  String s;
  auto ajouter = [&](uint8_t bit, const char* nom) {
    if (!(a & bit)) return;
    if (s.length()) s += ",";
    s += nom;
  };
  ajouter(armoire::ALARME_FUITE, "FUITE");
  ajouter(armoire::ALARME_NIVEAU_BAS, "NIVEAU_BAS");
  ajouter(armoire::ALARME_PAS_DE_RETOUR, "PAS_DE_RETOUR");
  ajouter(armoire::ALARME_TEMP_HAUTE, "TEMP_HAUTE");
  ajouter(armoire::ALARME_HEURE_INCONNUE, "HEURE_INCONNUE");
  return s;
}

// ── Tableau de bord : état envoyé par WebSocket ───────────────────────────────
static String jsonNombre(const Mesure& m, uint8_t decimals) {
  return m.valid ? String(m.value, (unsigned int)decimals) : String("null");
}
static String jsonTexte(const String& s) { return "\"" + s + "\""; }

static const char* etatMqtt() {
  switch (espConnect.mqttState()) {
    case ESPConnect::MqttState::Connected:  return "connected";
    case ESPConnect::MqttState::Connecting: return "connecting";
    case ESPConnect::MqttState::Error:      return "error";
    default:                                return "disabled";
  }
}

static String construireEtat() {
  const Reglages& r = automate.reglages();
  String j;
  j.reserve(900);
  j += "{\"temp\":"    + jsonNombre(mesureTemp, 2);
  j += ",\"ec\":"      + jsonNombre(mesureEc, 0);
  j += ",\"level\":"   + jsonNombre(mesureLevel, 1);
  j += ",\"present\":" + String(mesurePresent.valid ? (mesurePresent.value != 0 ? "true" : "false") : "null");
  j += ",\"airTemp\":" + jsonNombre(mesureAirTemp, 1);
  j += ",\"airHum\":"  + jsonNombre(mesureAirHum, 0);
  j += ",\"leak\":"    + String(mesureFuite.valid ? (mesureFuite.value != 0 ? "true" : "false") : "null");
  float pct = mesureLevel.valid ? pourcentageCuve(mesureLevel.value) : -1;
  j += ",\"levelPct\":" + (pct >= 0 ? String(pct, 0) : String("null"));
  j += ",\"lvlHigh\":"  + (niveauHaut > 0 ? String(niveauHaut, 1) : String("null"));
  j += ",\"lvlLow\":"   + (niveauBas > 0 ? String(niveauBas, 1) : String("null"));
  j += ",\"lastCan\":"  + jsonTexte(formaterHeure(lastCanTime));
  j += ",\"now\":"      + jsonTexte(formaterHeure(maintenant()));
  j += ",\"canOk\":"    + String(canTimedOut ? "false" : "true");
  j += ",\"mqtt\":"     + jsonTexte(etatMqtt());
  j += ",\"alarm\":"    + jsonTexte(texteAlarmes(automate.alarmes()));
  j += ",\"out\":[";
  for (uint8_t i = 0; i < armoire::NB_SORTIES; i++) {
    if (i) j += ",";
    j += "{\"on\":" + String(automate.etat((Sortie)i) ? "true" : "false");
    j += ",\"mode\":" + jsonTexte(texteMode(automate.mode((Sortie)i))) + "}";
  }
  j += "],\"reg\":[";
  j += String(r.lumiereADebut) + "," + String(r.lumiereADuree) + ",";
  j += String(r.lumiereBDebut) + "," + String(r.lumiereBDuree) + ",";
  j += String(r.pompeMarcheMin) + "," + String(r.pompeArretMin) + ",";
  j += String(r.ventTempMax, 1) + "," + String(r.ventHumMax, 0) + ",";
  j += String(r.ventPurgeMin) + "," + String(r.niveauMinPct) + "]}";
  return j;
}

static void diffuserEtat() {
  if (espConnect.wsClientCount() > 0) espConnect.wsSend(construireEtat());
}

static void surveillerMqtt() {
  static ESPConnect::MqttState dernier = ESPConnect::MqttState::Disabled;
  ESPConnect::MqttState etat = espConnect.mqttState();
  if (etat != dernier) {
    dernier = etat;
    diffuserEtat();
  }
}

// ── Publication MQTT des sorties et alarmes (retenues) ────────────────────────
// Les publications sont refaites tant qu'elles échouent (MQTT déconnecté) et à
// chaque reconnexion au broker.
static bool    publicationEnAttente = true;
static bool    dernierEtat[armoire::NB_SORTIES];
static Mode    dernierMode[armoire::NB_SORTIES];
static uint8_t dernieresAlarmes = 0xFF;

static void publierSorties() {
  static bool etaitConnecte = false;
  bool connecte = espConnect.isMqttConnected();
  if (connecte && !etaitConnecte) publicationEnAttente = true;  // nouvelle connexion
  etaitConnecte = connecte;
  if (!publicationEnAttente || !connecte) return;

  bool ok = true;
  for (uint8_t i = 0; i < armoire::NB_SORTIES; i++) {
    Sortie s = (Sortie)i;
    ok &= espConnect.publish(String(CONFIG_TOPIC_STATE_PREFIX) + CONFIG_NOMS_SORTIES[i],
                             automate.etat(s) ? "ON" : "OFF", true);
    ok &= espConnect.publish(String(CONFIG_TOPIC_MODE_PREFIX) + CONFIG_NOMS_SORTIES[i],
                             texteMode(automate.mode(s)), true);
  }
  ok &= espConnect.publish(CONFIG_TOPIC_alarm, texteAlarmes(automate.alarmes()), true);
  if (ok) publicationEnAttente = false;
}

// ── Automate ──────────────────────────────────────────────────────────────────
static void executerAutomate() {
  static uint32_t dernierCalcul = 0;
  uint32_t now = millis();
  if (now - dernierCalcul < CONFIG_AUTOMATE_INTERVAL_MS) return;
  dernierCalcul = now;

  Entrees e;
  e.ms         = now;
  e.minuteJour = minuteDuJour();
  e.airValide  = recente(mesureAirTemp) && recente(mesureAirHum);
  e.airTemp    = mesureAirTemp.value;
  e.airHum     = mesureAirHum.value;
  float pct    = pourcentageCuve(mesureLevel.value);
  e.niveauValide = recente(mesureLevel) && pct >= 0;
  e.niveauPct    = pct;
  e.fuiteValide  = recente(mesureFuite);
  e.fuite        = mesureFuite.value != 0;
  e.retourValide = recente(mesurePresent);
  e.retour       = mesurePresent.value != 0;
  e.retourRecuMs = mesurePresent.receivedMs;

  automate.calculer(e);

  bool change = false;
  for (uint8_t i = 0; i < armoire::NB_SORTIES; i++) {
    Sortie s = (Sortie)i;
    bool on  = automate.etat(s);
    if (on != relais[i].isOn()) on ? relais[i].turnOn() : relais[i].turnOff();
    if (on != dernierEtat[i] || automate.mode(s) != dernierMode[i]) {
      Serial.printf("[Sortie] %s : %s (%s)\n", CONFIG_NOMS_SORTIES[i], on ? "MARCHE" : "ARRÊT",
                    texteMode(automate.mode(s)));
      dernierEtat[i] = on;
      dernierMode[i] = automate.mode(s);
      change         = true;
    }
  }
  if (automate.alarmes() != dernieresAlarmes) {
    dernieresAlarmes = automate.alarmes();
    Serial.printf("[Alarme] %s\n", texteAlarmes(dernieresAlarmes).c_str());
    change = true;
  }
  if (change) {
    publicationEnAttente = true;
    diffuserEtat();
  }
}

// Change le mode d'une sortie et recalcule immédiatement.
static void commanderSortie(uint8_t i, Mode m, const char* source) {
  if (i >= armoire::NB_SORTIES) return;
  Serial.printf("Commande %s (%s) : %s\n", CONFIG_NOMS_SORTIES[i], source, texteMode(m));
  automate.setMode((Sortie)i, m);
  publicationEnAttente = true;
}

static bool lireMode(String payload, Mode& m) {
  payload.trim();
  payload.toUpperCase();
  if (payload == "ON" || payload == "1")  { m = Mode::ForceOn;  return true; }
  if (payload == "OFF" || payload == "0") { m = Mode::ForceOff; return true; }
  if (payload == "AUTO")                  { m = Mode::Auto;     return true; }
  return false;
}

// ── Réception MQTT ────────────────────────────────────────────────────────────
void onMqttMessage(const String& topic, const String& payload) {
  if (topic == CONFIG_TOPIC_CMD_ACK) {
    Serial.println("Acquittement des alarmes (MQTT)");
    automate.acquitter();
    return;
  }
  for (uint8_t i = 0; i < armoire::NB_SORTIES; i++) {
    if (topic == String(CONFIG_TOPIC_CMD_PREFIX) + CONFIG_NOMS_SORTIES[i]) {
      Mode m;
      if (lireMode(payload, m)) commanderSortie(i, m, "MQTT");
      else Serial.printf("Valeur ignorée sur %s : %s\n", topic.c_str(), payload.c_str());
      return;
    }
  }
  Serial.printf("Topic inconnu : %s\n", topic.c_str());
}

// ── Réception WebSocket ───────────────────────────────────────────────────────
static void repondreConfig(uint32_t clientId, const char* target, bool ok, const char* message) {
  espConnect.wsSend(clientId, String("{\"cfgResult\":") + (ok ? "true" : "false") +
                              ",\"cfgTarget\":\"" + target + "\"" +
                              ",\"cfgMessage\":\"" + message + "\"}");
}

// Découpe "a:b:c" en au plus n nombres ; renvoie le nombre de valeurs lues.
static uint8_t lireValeurs(const String& args, float* v, uint8_t n) {
  uint8_t count = 0;
  int debut = 0;
  while (count < n && debut <= (int)args.length()) {
    int sep = args.indexOf(':', debut);
    if (sep < 0) sep = args.length();
    String part = args.substring(debut, sep);
    if (part.length() == 0) return count;
    v[count++] = part.toFloat();
    debut = sep + 1;
  }
  return count;
}

// "config:<haut>:<bas>" : niveaux de la cuve (cm)
static void traiterCuve(uint32_t clientId, const String& args) {
  float v[2];
  if (lireValeurs(args, v, 2) != 2) return repondreConfig(clientId, "level", false, "Format invalide");
  float haut = v[0], bas = v[1];
  if (haut <= 0 || bas <= 0 || haut > CONFIG_LEVEL_MAX_CM || bas > CONFIG_LEVEL_MAX_CM)
    return repondreConfig(clientId, "level", false, "Valeurs hors limites (0 à 500 cm)");
  if (bas <= haut)
    return repondreConfig(clientId, "level", false,
                          "Le niveau bas (cuve vide) doit être une distance plus grande que le niveau haut");
  if (!enregistrerCuve(haut, bas)) return repondreConfig(clientId, "level", false, "Erreur d'écriture en mémoire");
  repondreConfig(clientId, "level", true, "Configuration enregistrée");
  diffuserEtat();
}

// "reglages:aDeb:aDur:bDeb:bDur:pOn:pOff:tMax:hMax:purge:nMin" (minutes, °C, %)
static void traiterReglages(uint32_t clientId, const String& args) {
  float v[10];
  if (lireValeurs(args, v, 10) != 10) return repondreConfig(clientId, "reg", false, "Format invalide");
  for (uint8_t i = 0; i < 4; i++)
    if (v[i] < 0 || v[i] > 1440) return repondreConfig(clientId, "reg", false, "Horaire hors limites");
  if (v[4] < 0 || v[4] > 720 || v[5] < 0 || v[5] > 720)
    return repondreConfig(clientId, "reg", false, "Cycle de pompe hors limites (0 à 720 min)");
  if (v[5] > 0 && v[4] == 0)
    return repondreConfig(clientId, "reg", false, "Durée de marche nulle : la pompe ne tournerait jamais");
  if (v[6] < 10 || v[6] > 40) return repondreConfig(clientId, "reg", false, "Température max hors limites (10 à 40 °C)");
  if (v[7] < 30 || v[7] > 100) return repondreConfig(clientId, "reg", false, "Humidité max hors limites (30 à 100 %)");
  if (v[8] < 0 || v[8] > 59) return repondreConfig(clientId, "reg", false, "Purge hors limites (0 à 59 min)");
  if (v[9] < 0 || v[9] > 90) return repondreConfig(clientId, "reg", false, "Niveau minimum hors limites (0 à 90 %)");

  Reglages r      = automate.reglages();
  r.lumiereADebut = (uint16_t)v[0] % 1440;
  r.lumiereADuree = (uint16_t)v[1];
  r.lumiereBDebut = (uint16_t)v[2] % 1440;
  r.lumiereBDuree = (uint16_t)v[3];
  r.pompeMarcheMin = (uint16_t)v[4];
  r.pompeArretMin  = (uint16_t)v[5];
  r.ventTempMax    = v[6];
  r.ventHumMax     = v[7];
  r.ventPurgeMin   = (uint8_t)v[8];
  r.niveauMinPct   = (uint8_t)v[9];
  if (!enregistrerReglages(r)) return repondreConfig(clientId, "reg", false, "Erreur d'écriture en mémoire");
  repondreConfig(clientId, "reg", true, "Réglages enregistrés");
  diffuserEtat();
}

void onWsMessage(uint32_t clientId, const String& message) {
  if (message == "get") {
    espConnect.wsSend(clientId, construireEtat());
  } else if (message == "ack") {
    Serial.println("Acquittement des alarmes (Web)");
    automate.acquitter();
  } else if (message.startsWith("mode:")) {  // "mode:<n°>:<AUTO|ON|OFF>"
    int sep = message.indexOf(':', 5);
    Mode m;
    if (sep > 5 && lireMode(message.substring(sep + 1), m))
      commanderSortie((uint8_t)message.substring(5, sep).toInt(), m, "Web");
  } else if (message.startsWith("config:")) {
    traiterCuve(clientId, message.substring(7));
  } else if (message.startsWith("reglages:")) {
    traiterReglages(clientId, message.substring(9));
  } else {
    Serial.printf("Message WebSocket inconnu : %s\n", message.c_str());
  }
}

// ── Traitement des messages CAN ───────────────────────────────────────────────
static void memoriser(Mesure& m, float value, time_t t) {
  m.value      = value;
  m.valid      = true;
  m.received   = t;
  m.receivedMs = millis();
}

void traiterCanMsg(const CANManager::CANMessage& rx) {
  time_t t = maintenant();

  switch (rx.id) {
    case CONFIG_CAN_ID_waterPresent: {
      bool v = CANManager::decodeBool(rx);
      memoriser(mesurePresent, v ? 1 : 0, t);
      espConnect.publish(CONFIG_TOPIC_waterPresent, v ? "1" : "0");
      break;
    }
    case CONFIG_CAN_ID_waterTemp: {
      float v = CANManager::decodeFloat(rx);
      if (v > -100) memoriser(mesureTemp, v, t);
      espConnect.publish(CONFIG_TOPIC_waterTemp, v);
      break;
    }
    case CONFIG_CAN_ID_waterEc: {
      float v = CANManager::decodeFloat(rx);
      memoriser(mesureEc, v, t);
      espConnect.publish(CONFIG_TOPIC_waterEc, v);
      break;
    }
    case CONFIG_CAN_ID_waterLevel: {
      float v = CANManager::decodeFloat(rx);
      if (v >= 0) memoriser(mesureLevel, v, t);  // -1 : échec de mesure
      espConnect.publish(CONFIG_TOPIC_waterLevel, v);
      float pct = pourcentageCuve(v);
      if (pct >= 0) espConnect.publish(CONFIG_TOPIC_waterLevelPct, (int)lroundf(pct));
      break;
    }
    case CONFIG_CAN_ID_airTemp: {
      float v = CANManager::decodeFloat(rx);
      if (v > -100 && !isnan(v)) memoriser(mesureAirTemp, v, t);
      espConnect.publish(CONFIG_TOPIC_airTemp, v);
      break;
    }
    case CONFIG_CAN_ID_airHum: {
      float v = CANManager::decodeFloat(rx);
      if (v >= 0 && !isnan(v)) memoriser(mesureAirHum, v, t);
      espConnect.publish(CONFIG_TOPIC_airHum, v);
      break;
    }
    case CONFIG_CAN_ID_leak: {
      bool v = CANManager::decodeBool(rx);
      memoriser(mesureFuite, v ? 1 : 0, t);
      espConnect.publish(CONFIG_TOPIC_leak, v ? "1" : "0");
      break;
    }
    default:
      Serial.printf("ID CAN inconnu : 0x%03lX\n", (unsigned long)rx.id);
      return;
  }

  lastCanTime = t;
  diffuserEtat();
}

// ── Surveillance du bus CAN (identique à HydroponX) ───────────────────────────
static uint32_t lastCanRxMs     = 0;
static bool     canStatePending = false;

void surveillerCan(bool messageRecu) {
  uint32_t now = millis();
  if (messageRecu) {
    lastCanRxMs = now;
    if (canTimedOut) {
      canTimedOut     = false;
      canStatePending = true;
      Serial.println("[CAN] Réception rétablie");
      diffuserEtat();
    }
  } else if (!canTimedOut && now - lastCanRxMs > CONFIG_CAN_TIMEOUT_MS) {
    canTimedOut     = true;
    canStatePending = true;
    Serial.printf("[CAN] Aucun message depuis %lu s\n", (unsigned long)((now - lastCanRxMs) / 1000));
    diffuserEtat();
  }
  if (canStatePending && espConnect.isMqttConnected()) {
    const char* payload = canTimedOut ? "CAN_TIMEOUT: aucun message du capteur" : "OK";
    if (espConnect.publish(CONFIG_TOPIC_error, payload, true)) canStatePending = false;
  }
}

// ── setup ─────────────────────────────────────────────────────────────────────
void setup() {
  Serial.begin(CONFIG_BAUDRATE);
  delay(1000);
  Serial.println("\n[Setup] start (armoire)");

  // Relais à l'arrêt au plus tôt
  for (auto& r : relais) r.begin();
  for (uint8_t i = 0; i < armoire::NB_SORTIES; i++) {
    dernierEtat[i] = false;
    dernierMode[i] = Mode::Auto;
  }

  chargerConfig();

  if (!can.begin(CONFIG_PIN_CAN_RX, CONFIG_PIN_CAN_TX, CONFIG_CAN_BAUDRATE)) {
    Serial.println("[Setup] ERREUR : impossible d'initialiser le CAN !");
    while (true) delay(100);
  }

  espConnect.addRoute("/", HTTP_GET, DASHBOARD_HTML);
  espConnect.onWsMessage(onWsMessage);
  espConnect.onMqttMessage(onMqttMessage);
  espConnect.subscribe(CONFIG_TOPIC_CMD, 1);
  espConnect.enableOTA(CONFIG_OTA_PASSWORD, CONFIG_OTA_PORT);
  espConnect.begin(CONFIG_DEVICE_NAME, CONFIG_AP_NAME);

  lastCanRxMs = millis();
  Serial.println("[Setup] done");
}

// ── loop ──────────────────────────────────────────────────────────────────────
void loop() {
  espConnect.loop();
  demarrerNtp();
  surveillerMqtt();

  CANManager::CANMessage rx;
  bool recu = can.receive(rx);
  if (recu) traiterCanMsg(rx);
  surveillerCan(recu);

  executerAutomate();
  publierSorties();

  delay(1);
}
