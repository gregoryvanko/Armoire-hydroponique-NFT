#pragma once

// Automate de l'armoire hydroponique NFT.
//
// Logique pure (sans Arduino) : à partir des dernières mesures et de l'heure,
// calcule l'état voulu des quatre sorties (pompe, lumière zone A, lumière
// zone B, ventilation) et les alarmes. Le programme principal se contente de
// fournir les entrées et d'appliquer les états aux relais.
//
// Cette séparation permet de tester toute la logique sur PC
// (pio test -e native), sans carte ESP32.

#include <stdint.h>

namespace armoire {

// ── Sorties ───────────────────────────────────────────────────────────────────
enum Sortie : uint8_t {
  POMPE       = 0,
  LUMIERE_A   = 1,  // zone A : salades et basilic (niveaux A1 et A2)
  LUMIERE_B   = 2,  // zone B : tomates naines et petits pois nains
  VENTILATION = 3,
  NB_SORTIES  = 4
};

// Mode d'une sortie : automatique, ou forcée par l'utilisateur (MQTT / web).
enum class Mode : uint8_t { Auto, ForceOn, ForceOff };

// ── Alarmes (champ de bits) ──────────────────────────────────────────────────
enum Alarme : uint8_t {
  ALARME_AUCUNE         = 0,
  ALARME_FUITE          = 1 << 0,  // eau détectée au fond de l'armoire  → pompe coupée, à acquitter
  ALARME_NIVEAU_BAS     = 1 << 1,  // cuve sous le niveau minimum       → pompe coupée, se lève seule
  ALARME_PAS_DE_RETOUR  = 1 << 2,  // pompe en marche mais pas de retour → pompe coupée, à acquitter
  ALARME_TEMP_HAUTE     = 1 << 3,  // air trop chaud (information)
  ALARME_HEURE_INCONNUE = 1 << 4,  // heure non synchronisée : lumières éteintes
};

// ── Réglages (modifiables depuis le tableau de bord, enregistrés en NVS) ─────
struct Reglages {
  // Éclairage : heure d'allumage (minutes depuis minuit) et durée (minutes)
  uint16_t lumiereADebut = 6 * 60;
  uint16_t lumiereADuree = 16 * 60;
  uint16_t lumiereBDebut = 6 * 60;
  uint16_t lumiereBDuree = 16 * 60;

  // Pompe : marche / arrêt en minutes. pompeArretMin = 0 → marche continue
  // (recommandé en NFT : les racines ne sont baignées que par le film d'eau).
  uint16_t pompeMarcheMin = 15;
  uint16_t pompeArretMin  = 0;

  // Ventilation : seuils de mise en marche hors période d'éclairage,
  // et purge périodique (minutes de marche au début de chaque heure).
  float   ventTempMax  = 26.0f;  // °C
  float   ventHumMax   = 75.0f;  // %HR
  uint8_t ventPurgeMin = 10;     // 0 → pas de purge

  // Sécurités
  uint8_t  niveauMinPct = 15;   // % de remplissage sous lequel la pompe est coupée
  uint16_t retourDelaiS = 300;  // délai après démarrage pompe avant de contrôler le retour d'eau
};

// ── Entrées (fournies à chaque calcul) ───────────────────────────────────────
struct Entrees {
  uint32_t ms         = 0;   // millis()
  int16_t  minuteJour = -1;  // 0–1439, -1 si l'heure n'est pas synchronisée

  bool  airValide = false;
  float airTemp   = 0;  // °C
  float airHum    = 0;  // %HR

  bool  niveauValide = false;
  float niveauPct    = 0;  // remplissage de la cuve, 0–100

  bool fuiteValide = false;
  bool fuite       = false;

  bool     retourValide = false;
  bool     retour       = false;  // de l'eau revient des gouttières
  uint32_t retourRecuMs = 0;      // millis() de réception de la dernière mesure de retour
};

class Automate {
public:
  void            setReglages(const Reglages& r) { _reg = r; }
  const Reglages& reglages() const { return _reg; }

  void setMode(Sortie s, Mode m);
  Mode mode(Sortie s) const { return _mode[s]; }

  // Acquitte les alarmes mémorisées (fuite, absence de retour). Une fuite
  // toujours présente reste active.
  void acquitter() { _acquitterDemande = true; }

  // Calcule l'état des sorties. À appeler régulièrement (ex. chaque seconde).
  void calculer(const Entrees& e);

  bool    etat(Sortie s) const { return _etat[s]; }
  uint8_t alarmes() const { return _alarmes; }
  bool    pompeBloquee() const {
    return _alarmes & (ALARME_FUITE | ALARME_NIVEAU_BAS | ALARME_PAS_DE_RETOUR);
  }

  // true si minute ∈ [debut, debut + duree[ (modulo 24 h).
  static bool dansPlage(int16_t minute, uint16_t debut, uint16_t duree);

private:
  bool pompeAuto(const Entrees& e);
  bool ventilationAuto(const Entrees& e, bool lumiere);
  void majAlarmes(const Entrees& e);

  Reglages _reg;
  Mode     _mode[NB_SORTIES] = {Mode::Auto, Mode::Auto, Mode::Auto, Mode::Auto};
  bool     _etat[NB_SORTIES] = {false, false, false, false};
  uint8_t  _alarmes          = ALARME_AUCUNE;
  bool     _acquitterDemande = false;

  bool     _cycleDemarre   = false;
  uint32_t _cycleDebutMs   = 0;  // début du cycle marche/arrêt de la pompe
  uint32_t _pompeDepuisMs  = 0;  // dernier démarrage effectif de la pompe
  bool     _ventTemp       = false;  // hystérésis ventilation
  bool     _ventHum        = false;
};

}  // namespace armoire
