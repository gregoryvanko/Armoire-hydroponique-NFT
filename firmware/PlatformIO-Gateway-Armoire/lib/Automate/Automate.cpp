#include "Automate.h"

namespace armoire {

// Hystérésis (évite les marche/arrêt répétés autour d'un seuil)
static constexpr float HYST_TEMP     = 1.0f;  // °C
static constexpr float HYST_HUM      = 5.0f;  // %HR
static constexpr float HYST_NIVEAU   = 5.0f;  // %
static constexpr float TEMP_ALARME   = 4.0f;  // alarme à ventTempMax + 4 °C
static constexpr uint32_t MINUTE_MS  = 60000UL;

void Automate::setMode(Sortie s, Mode m) {
  if (s < NB_SORTIES) _mode[s] = m;
}

bool Automate::dansPlage(int16_t minute, uint16_t debut, uint16_t duree) {
  if (minute < 0 || duree == 0) return false;
  if (duree >= 1440) return true;
  uint16_t ecart = (uint16_t)((minute - (int16_t)(debut % 1440) + 1440) % 1440);
  return ecart < duree;
}

void Automate::majAlarmes(const Entrees& e) {
  // Acquittement : efface les alarmes mémorisées
  if (_acquitterDemande) {
    _acquitterDemande = false;
    _alarmes &= (uint8_t)~(ALARME_FUITE | ALARME_PAS_DE_RETOUR);
  }

  // Fuite : mémorisée tant qu'elle n'est pas acquittée
  if (e.fuiteValide && e.fuite) _alarmes |= ALARME_FUITE;

  // Niveau bas : se lève seule quand la cuve est remplie (avec hystérésis)
  if (e.niveauValide) {
    if (e.niveauPct < _reg.niveauMinPct) {
      _alarmes |= ALARME_NIVEAU_BAS;
    } else if (e.niveauPct >= _reg.niveauMinPct + HYST_NIVEAU) {
      _alarmes &= (uint8_t)~ALARME_NIVEAU_BAS;
    }
  }

  // Absence de retour d'eau : la pompe tourne depuis retourDelaiS, une mesure
  // a été reçue après la moitié de ce délai et elle indique « pas d'eau ».
  // Causes probables : gouttière bouchée (débordement) ou fuite sur le circuit.
  if (_etat[POMPE] && e.retourValide && !e.retour) {
    uint32_t delai = (uint32_t)_reg.retourDelaiS * 1000UL;
    bool assezLongtemps  = e.ms - _pompeDepuisMs >= delai;
    bool mesureRecente   = (int32_t)(e.retourRecuMs - (_pompeDepuisMs + delai / 2)) >= 0;
    if (assezLongtemps && mesureRecente) _alarmes |= ALARME_PAS_DE_RETOUR;
  }

  // Température haute (information)
  if (e.airValide) {
    if (e.airTemp >= _reg.ventTempMax + TEMP_ALARME) {
      _alarmes |= ALARME_TEMP_HAUTE;
    } else if (e.airTemp < _reg.ventTempMax + TEMP_ALARME - 2 * HYST_TEMP) {
      _alarmes &= (uint8_t)~ALARME_TEMP_HAUTE;
    }
  }

  // Heure
  if (e.minuteJour < 0) {
    _alarmes |= ALARME_HEURE_INCONNUE;
  } else {
    _alarmes &= (uint8_t)~ALARME_HEURE_INCONNUE;
  }
}

bool Automate::pompeAuto(const Entrees& e) {
  if (_reg.pompeArretMin == 0) return true;  // marche continue
  if (_reg.pompeMarcheMin == 0) return false;

  if (!_cycleDemarre) {
    _cycleDemarre = true;
    _cycleDebutMs = e.ms;
  }
  uint32_t periode = ((uint32_t)_reg.pompeMarcheMin + _reg.pompeArretMin) * MINUTE_MS;
  uint32_t phase   = (e.ms - _cycleDebutMs) % periode;
  return phase < (uint32_t)_reg.pompeMarcheMin * MINUTE_MS;
}

bool Automate::ventilationAuto(const Entrees& e, bool lumiere) {
  if (e.airValide) {
    if (e.airTemp >= _reg.ventTempMax) _ventTemp = true;
    else if (e.airTemp < _reg.ventTempMax - HYST_TEMP) _ventTemp = false;

    if (e.airHum >= _reg.ventHumMax) _ventHum = true;
    else if (e.airHum < _reg.ventHumMax - HYST_HUM) _ventHum = false;
  }

  // Purge : les ventPurgeMin premières minutes de chaque heure
  bool purge = false;
  if (_reg.ventPurgeMin > 0) {
    uint16_t minuteHeure = (e.minuteJour >= 0) ? (uint16_t)(e.minuteJour % 60)
                                               : (uint16_t)((e.ms / MINUTE_MS) % 60);
    purge = minuteHeure < _reg.ventPurgeMin;
  }

  return lumiere || _ventTemp || _ventHum || purge;
}

void Automate::calculer(const Entrees& e) {
  majAlarmes(e);

  // États automatiques
  bool autoEtat[NB_SORTIES];
  autoEtat[LUMIERE_A] = dansPlage(e.minuteJour, _reg.lumiereADebut, _reg.lumiereADuree);
  autoEtat[LUMIERE_B] = dansPlage(e.minuteJour, _reg.lumiereBDebut, _reg.lumiereBDuree);
  autoEtat[POMPE]     = pompeAuto(e);

  // Modes manuels (appliqués d'abord aux lumières : la ventilation en dépend)
  bool nouveau[NB_SORTIES];
  for (uint8_t i = 0; i < NB_SORTIES; i++) {
    if (i == VENTILATION) continue;
    nouveau[i] = (_mode[i] == Mode::Auto) ? autoEtat[i] : (_mode[i] == Mode::ForceOn);
  }
  autoEtat[VENTILATION] = ventilationAuto(e, nouveau[LUMIERE_A] || nouveau[LUMIERE_B]);
  nouveau[VENTILATION]  = (_mode[VENTILATION] == Mode::Auto) ? autoEtat[VENTILATION]
                                                             : (_mode[VENTILATION] == Mode::ForceOn);

  // Sécurité : la pompe est coupée en cas de fuite, niveau bas ou absence de
  // retour, même en mode forcé.
  if (pompeBloquee()) nouveau[POMPE] = false;

  if (nouveau[POMPE] && !_etat[POMPE]) _pompeDepuisMs = e.ms;

  for (uint8_t i = 0; i < NB_SORTIES; i++) _etat[i] = nouveau[i];
}

}  // namespace armoire
