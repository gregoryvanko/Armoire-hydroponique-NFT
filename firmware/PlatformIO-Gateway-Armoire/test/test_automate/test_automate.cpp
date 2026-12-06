// Tests de la logique de l'armoire, exécutés sur PC : pio test -e native
#include <unity.h>
#include "Automate.h"

using namespace armoire;

static const uint32_t MIN = 60000UL;

static Entrees entreesNormales(int16_t minuteJour, uint32_t ms = 0) {
  Entrees e;
  e.ms           = ms;
  e.minuteJour   = minuteJour;
  e.airValide    = true;
  e.airTemp      = 22;
  e.airHum       = 60;
  e.niveauValide = true;
  e.niveauPct    = 70;
  e.fuiteValide  = true;
  e.fuite        = false;
  e.retourValide = true;
  e.retour       = true;
  e.retourRecuMs = ms;
  return e;
}

void setUp() {}
void tearDown() {}

// ── Plages horaires ───────────────────────────────────────────────────────────
void test_plage_simple() {
  TEST_ASSERT_TRUE(Automate::dansPlage(6 * 60, 6 * 60, 16 * 60));
  TEST_ASSERT_TRUE(Automate::dansPlage(21 * 60 + 59, 6 * 60, 16 * 60));
  TEST_ASSERT_FALSE(Automate::dansPlage(22 * 60, 6 * 60, 16 * 60));
  TEST_ASSERT_FALSE(Automate::dansPlage(5 * 60 + 59, 6 * 60, 16 * 60));
}

void test_plage_passe_minuit() {
  // 20:00 → 12:00 le lendemain
  TEST_ASSERT_TRUE(Automate::dansPlage(23 * 60, 20 * 60, 16 * 60));
  TEST_ASSERT_TRUE(Automate::dansPlage(3 * 60, 20 * 60, 16 * 60));
  TEST_ASSERT_FALSE(Automate::dansPlage(12 * 60, 20 * 60, 16 * 60));
}

void test_plage_heure_inconnue() {
  TEST_ASSERT_FALSE(Automate::dansPlage(-1, 6 * 60, 16 * 60));
  TEST_ASSERT_TRUE(Automate::dansPlage(0, 0, 1440));
}

// ── Lumières ──────────────────────────────────────────────────────────────────
void test_lumieres_suivent_horaire() {
  Automate a;
  a.calculer(entreesNormales(12 * 60));
  TEST_ASSERT_TRUE(a.etat(LUMIERE_A));
  TEST_ASSERT_TRUE(a.etat(LUMIERE_B));
  a.calculer(entreesNormales(23 * 60));
  TEST_ASSERT_FALSE(a.etat(LUMIERE_A));
  TEST_ASSERT_FALSE(a.etat(LUMIERE_B));
}

void test_lumieres_eteintes_si_heure_inconnue() {
  Automate a;
  a.calculer(entreesNormales(-1));
  TEST_ASSERT_FALSE(a.etat(LUMIERE_A));
  TEST_ASSERT_TRUE(a.alarmes() & ALARME_HEURE_INCONNUE);
}

void test_mode_force() {
  Automate a;
  a.setMode(LUMIERE_A, Mode::ForceOn);
  a.setMode(LUMIERE_B, Mode::ForceOff);
  a.calculer(entreesNormales(23 * 60));
  TEST_ASSERT_TRUE(a.etat(LUMIERE_A));
  a.calculer(entreesNormales(12 * 60));
  TEST_ASSERT_FALSE(a.etat(LUMIERE_B));
  a.setMode(LUMIERE_B, Mode::Auto);
  a.calculer(entreesNormales(12 * 60));
  TEST_ASSERT_TRUE(a.etat(LUMIERE_B));
}

// ── Pompe ─────────────────────────────────────────────────────────────────────
void test_pompe_continue_par_defaut() {
  Automate a;
  a.calculer(entreesNormales(3 * 60));
  TEST_ASSERT_TRUE(a.etat(POMPE));
}

void test_pompe_cycle() {
  Automate a;
  Reglages r;
  r.pompeMarcheMin = 15;
  r.pompeArretMin  = 15;
  a.setReglages(r);
  a.calculer(entreesNormales(0, 0));
  TEST_ASSERT_TRUE(a.etat(POMPE));
  a.calculer(entreesNormales(14, 14 * MIN));
  TEST_ASSERT_TRUE(a.etat(POMPE));
  a.calculer(entreesNormales(16, 16 * MIN));
  TEST_ASSERT_FALSE(a.etat(POMPE));
  a.calculer(entreesNormales(31, 31 * MIN));
  TEST_ASSERT_TRUE(a.etat(POMPE));
}

void test_fuite_coupe_pompe_meme_forcee() {
  Automate a;
  a.setMode(POMPE, Mode::ForceOn);
  Entrees e = entreesNormales(12 * 60);
  e.fuite   = true;
  a.calculer(e);
  TEST_ASSERT_FALSE(a.etat(POMPE));
  TEST_ASSERT_TRUE(a.alarmes() & ALARME_FUITE);

  // La fuite disparaît : l'alarme reste mémorisée jusqu'à l'acquittement
  e.fuite = false;
  a.calculer(e);
  TEST_ASSERT_FALSE(a.etat(POMPE));
  a.acquitter();
  a.calculer(e);
  TEST_ASSERT_TRUE(a.etat(POMPE));
  TEST_ASSERT_FALSE(a.alarmes() & ALARME_FUITE);
}

void test_acquitter_fuite_toujours_presente() {
  Automate a;
  Entrees e = entreesNormales(12 * 60);
  e.fuite   = true;
  a.calculer(e);
  a.acquitter();
  a.calculer(e);
  TEST_ASSERT_TRUE(a.alarmes() & ALARME_FUITE);
  TEST_ASSERT_FALSE(a.etat(POMPE));
}

void test_niveau_bas_avec_hysteresis() {
  Automate a;  // niveauMinPct = 15
  Entrees e   = entreesNormales(12 * 60);
  e.niveauPct = 10;
  a.calculer(e);
  TEST_ASSERT_FALSE(a.etat(POMPE));
  e.niveauPct = 17;  // < 15 + 5 : toujours bloquée
  a.calculer(e);
  TEST_ASSERT_FALSE(a.etat(POMPE));
  e.niveauPct = 21;
  a.calculer(e);
  TEST_ASSERT_TRUE(a.etat(POMPE));
}

void test_niveau_inconnu_ne_bloque_pas() {
  Automate a;
  Entrees e      = entreesNormales(12 * 60);
  e.niveauValide = false;
  e.niveauPct    = 0;
  a.calculer(e);
  TEST_ASSERT_TRUE(a.etat(POMPE));
}

void test_pas_de_retour() {
  Automate a;  // retourDelaiS = 300
  Entrees e = entreesNormales(12 * 60, 0);
  a.calculer(e);  // pompe démarre à 0
  TEST_ASSERT_TRUE(a.etat(POMPE));

  // Pas d'eau mesurée, mais trop tôt (60 s)
  e.ms = 60000; e.retour = false; e.retourRecuMs = 60000;
  a.calculer(e);
  TEST_ASSERT_TRUE(a.etat(POMPE));

  // Après 300 s, avec une mesure ancienne (60 s) : pas encore d'alarme
  e.ms = 300000;
  a.calculer(e);
  TEST_ASSERT_TRUE(a.etat(POMPE));

  // Mesure récente toujours sans eau → alarme et pompe coupée
  e.ms = 301000; e.retourRecuMs = 300500;
  a.calculer(e);
  TEST_ASSERT_TRUE(a.alarmes() & ALARME_PAS_DE_RETOUR);
  TEST_ASSERT_FALSE(a.etat(POMPE));

  // Acquittement : la pompe redémarre et le délai repart de zéro
  e.retour = true;
  a.acquitter();
  e.ms = 400000; e.retourRecuMs = 400000;
  a.calculer(e);
  TEST_ASSERT_TRUE(a.etat(POMPE));
  TEST_ASSERT_FALSE(a.alarmes() & ALARME_PAS_DE_RETOUR);
}

// ── Ventilation ───────────────────────────────────────────────────────────────
void test_ventilation_avec_lumiere() {
  Automate a;
  Reglages r;
  r.ventPurgeMin = 0;
  a.setReglages(r);
  a.calculer(entreesNormales(12 * 60 + 30));
  TEST_ASSERT_TRUE(a.etat(VENTILATION));
  a.calculer(entreesNormales(23 * 60 + 30));
  TEST_ASSERT_FALSE(a.etat(VENTILATION));
}

void test_ventilation_purge_nocturne() {
  Automate a;  // ventPurgeMin = 10
  a.calculer(entreesNormales(23 * 60 + 5));
  TEST_ASSERT_TRUE(a.etat(VENTILATION));
  a.calculer(entreesNormales(23 * 60 + 15));
  TEST_ASSERT_FALSE(a.etat(VENTILATION));
}

void test_ventilation_temperature_hysteresis() {
  Automate a;
  Reglages r;
  r.ventPurgeMin = 0;
  a.setReglages(r);
  Entrees e = entreesNormales(23 * 60 + 30);  // nuit
  e.airTemp = 26.5f;
  a.calculer(e);
  TEST_ASSERT_TRUE(a.etat(VENTILATION));
  e.airTemp = 25.5f;  // > 26 - 1 : reste en marche
  a.calculer(e);
  TEST_ASSERT_TRUE(a.etat(VENTILATION));
  e.airTemp = 24.9f;
  a.calculer(e);
  TEST_ASSERT_FALSE(a.etat(VENTILATION));
}

void test_ventilation_humidite() {
  Automate a;
  Reglages r;
  r.ventPurgeMin = 0;
  a.setReglages(r);
  Entrees e = entreesNormales(23 * 60 + 30);
  e.airHum  = 80;
  a.calculer(e);
  TEST_ASSERT_TRUE(a.etat(VENTILATION));
  e.airHum = 72;  // > 75 - 5
  a.calculer(e);
  TEST_ASSERT_TRUE(a.etat(VENTILATION));
  e.airHum = 69;
  a.calculer(e);
  TEST_ASSERT_FALSE(a.etat(VENTILATION));
}

void test_alarme_temperature_haute() {
  Automate a;
  Entrees e = entreesNormales(12 * 60);
  e.airTemp = 30.5f;  // ≥ 26 + 4
  a.calculer(e);
  TEST_ASSERT_TRUE(a.alarmes() & ALARME_TEMP_HAUTE);
  e.airTemp = 28.5f;  // ≥ 30 - 2 : reste
  a.calculer(e);
  TEST_ASSERT_TRUE(a.alarmes() & ALARME_TEMP_HAUTE);
  e.airTemp = 27.5f;
  a.calculer(e);
  TEST_ASSERT_FALSE(a.alarmes() & ALARME_TEMP_HAUTE);
}

int main(int, char**) {
  UNITY_BEGIN();
  RUN_TEST(test_plage_simple);
  RUN_TEST(test_plage_passe_minuit);
  RUN_TEST(test_plage_heure_inconnue);
  RUN_TEST(test_lumieres_suivent_horaire);
  RUN_TEST(test_lumieres_eteintes_si_heure_inconnue);
  RUN_TEST(test_mode_force);
  RUN_TEST(test_pompe_continue_par_defaut);
  RUN_TEST(test_pompe_cycle);
  RUN_TEST(test_fuite_coupe_pompe_meme_forcee);
  RUN_TEST(test_acquitter_fuite_toujours_presente);
  RUN_TEST(test_niveau_bas_avec_hysteresis);
  RUN_TEST(test_niveau_inconnu_ne_bloque_pas);
  RUN_TEST(test_pas_de_retour);
  RUN_TEST(test_ventilation_avec_lumiere);
  RUN_TEST(test_ventilation_purge_nocturne);
  RUN_TEST(test_ventilation_temperature_hysteresis);
  RUN_TEST(test_ventilation_humidite);
  RUN_TEST(test_alarme_temperature_haute);
  return UNITY_END();
}
