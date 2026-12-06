#pragma once

// Tableau de bord de l'armoire, servi sur "/" (même style que HydroponX).
// Mise à jour en direct par le WebSocket "/ws" d'ESPConnect.
//
// Protocole WebSocket (texte) :
//  - page → passerelle : "get"                         état complet
//                        "mode:<n°>:<AUTO|ON|OFF>"     mode d'une sortie (0 pompe, 1 lumière A,
//                                                      2 lumière B, 3 ventilation)
//                        "ack"                         acquitter les alarmes
//                        "config:<haut>:<bas>"         niveaux de la cuve (cm)
//                        "reglages:<10 valeurs>"       voir traiterReglages() dans main.cpp
//  - passerelle → page : objet JSON d'état (construireEtat()) ou réponse {cfgResult,…}

const char DASHBOARD_HTML[] PROGMEM = R"rawliteral(<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Armoire NFT</title>
<style>
:root{--bg:#f3f5f7;--card:#fff;--text:#1d2329;--muted:#6b7680;--line:#e1e5e9;
--ok:#1f9d55;--warn:#d97706;--err:#dc2626;--on:#2563eb}
@media (prefers-color-scheme:dark){:root{--bg:#14181c;--card:#1e2328;--text:#e6e9ec;
--muted:#9aa4ad;--line:#2d343a;--on:#3b82f6}}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--text);
font:15px/1.4 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}
main{max-width:760px;margin:0 auto;padding:16px}
header{display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap}
h1{font-size:22px;margin:4px 0}
h2{font-size:13px;text-transform:uppercase;letter-spacing:.06em;color:var(--muted);margin:22px 0 8px}
.pill{display:inline-flex;align-items:center;gap:6px;font-size:13px;padding:4px 10px;
border-radius:99px;background:var(--card);border:1px solid var(--line)}
.dot{width:8px;height:8px;border-radius:50%;background:var(--muted)}
.ok .dot{background:var(--ok)}.err .dot{background:var(--err)}.warn .dot{background:var(--warn)}
.info{margin-top:8px;color:var(--muted);font-size:14px}
.info b{color:var(--text);font-weight:600}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:12px}
.card{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:14px 16px}
.label{color:var(--muted);font-size:13px}
.value{font-size:28px;font-weight:600;margin:4px 0 2px;font-variant-numeric:tabular-nums}
.value small{font-size:15px;font-weight:400;color:var(--muted);margin-left:3px}
.alarm{display:none;align-items:center;justify-content:space-between;gap:12px;margin-top:14px;
border-color:var(--err);color:var(--err);font-weight:600}
.alarm.show{display:flex}
.out .state{font-size:13px;color:var(--muted);margin:2px 0 10px}
.out.on .state{color:var(--on);font-weight:600}
.seg{display:flex;gap:4px}
button{font:inherit;font-weight:600;border:0;border-radius:8px;padding:8px 10px;
cursor:pointer;background:var(--line);color:var(--text);flex:1}
.seg button.sel{background:var(--on);color:#fff}
button:disabled{opacity:.5;cursor:default}
.field{display:block;margin-bottom:10px}
.field input{display:block;width:100%;margin-top:4px;font:inherit;padding:8px 10px;
border:1px solid var(--line);border-radius:8px;background:var(--bg);color:var(--text)}
form .grid{gap:0 16px}
form button[type=submit]{margin-top:8px;background:var(--on);color:#fff;width:100%;padding:10px}
.msg{margin-top:8px;font-size:13px;min-height:1.2em}
.msg.ok{color:var(--ok)}.msg.err{color:var(--err)}
.stack .card+.card{margin-top:12px}
h3{font-size:16px;margin:0 0 12px;padding-bottom:10px;border-bottom:1px solid var(--line)}
footer{margin-top:24px;font-size:12px;color:var(--muted);text-align:center}
footer a{color:inherit}
</style>
</head>
<body>
<main>
<header>
  <h1>Armoire NFT</h1>
  <span id="ws" class="pill"><span class="dot"></span><span>Connexion…</span></span>
</header>
<div class="info">Heure : <b id="now">—</b> · MQTT
  <span id="mqtt" class="pill"><span class="dot"></span><span>—</span></span> · Capteur
  <span id="can" class="pill"><span class="dot"></span><span>—</span></span></div>

<div class="card alarm" id="alarm"><span id="alarmTxt"></span>
  <button id="ack" style="flex:none;background:var(--err);color:#fff">Acquitter</button></div>

<h2>Eau</h2>
<div class="grid">
  <div class="card"><div class="label">Température</div><div class="value"><span id="temp">—</span><small>°C</small></div></div>
  <div class="card"><div class="label">Conductivité</div><div class="value"><span id="ec">—</span><small>µS/cm</small></div></div>
  <div class="card"><div class="label">Cuve</div><div class="value"><span id="levelPct">—</span><small>%</small></div></div>
  <div class="card"><div class="label">Retour d'eau</div><div class="value" id="present">—</div></div>
</div>

<h2>Air et sécurité</h2>
<div class="grid">
  <div class="card"><div class="label">Température air</div><div class="value"><span id="airTemp">—</span><small>°C</small></div></div>
  <div class="card"><div class="label">Humidité air</div><div class="value"><span id="airHum">—</span><small>%</small></div></div>
  <div class="card"><div class="label">Fuite (fond)</div><div class="value" id="leak">—</div></div>
</div>

<h2>Sorties</h2>
<div class="grid" id="outs"></div>

<h2>Réglages</h2>
<div class="stack">
<div class="card">
  <h3>Automate</h3>
  <form id="regForm">
    <div class="grid">
      <label class="field"><span class="label">Lumière A : allumage</span><input id="r0" type="time" required></label>
      <label class="field"><span class="label">Lumière A : durée (h)</span><input id="r1" type="number" min="0" max="24" step="0.25" required></label>
      <label class="field"><span class="label">Lumière B : allumage</span><input id="r2" type="time" required></label>
      <label class="field"><span class="label">Lumière B : durée (h)</span><input id="r3" type="number" min="0" max="24" step="0.25" required></label>
      <label class="field"><span class="label">Pompe : marche (min)</span><input id="r4" type="number" min="0" max="720" step="1" required></label>
      <label class="field"><span class="label">Pompe : arrêt (min, 0 = continu)</span><input id="r5" type="number" min="0" max="720" step="1" required></label>
      <label class="field"><span class="label">Ventilation : temp. max (°C)</span><input id="r6" type="number" min="10" max="40" step="0.5" required></label>
      <label class="field"><span class="label">Ventilation : humidité max (%)</span><input id="r7" type="number" min="30" max="100" step="1" required></label>
      <label class="field"><span class="label">Purge (min par heure)</span><input id="r8" type="number" min="0" max="59" step="1" required></label>
      <label class="field"><span class="label">Niveau min cuve (%)</span><input id="r9" type="number" min="0" max="90" step="1" required></label>
    </div>
    <button type="submit" id="regSave" disabled>Enregistrer</button>
    <div class="msg" id="regMsg"></div>
  </form>
</div>
<div class="card">
  <h3>Cuve</h3>
  <div class="label">Distance mesurée capteur → eau : <b id="level">—</b> cm</div>
  <form id="cfgForm" style="margin-top:10px">
    <div class="grid">
      <label class="field"><span class="label">Cuve pleine (cm)</span><input id="lvlHigh" type="number" min="1" max="500" step="0.1" required></label>
      <label class="field"><span class="label">Cuve vide (cm)</span><input id="lvlLow" type="number" min="1" max="500" step="0.1" required></label>
    </div>
    <button type="submit" id="cfgSave" disabled>Enregistrer</button>
    <div class="msg" id="cfgMsg"></div>
  </form>
</div>
</div>

<footer><a href="/status">Statut Wi-Fi / MQTT</a></footer>
</main>

<script>
(function () {
  var ws = null, connected = false, regDirty = false, cfgDirty = false;
  var NOMS = ['Pompe', 'Lumière zone A', 'Lumière zone B', 'Ventilation'];
  var MQTT_STATES = { connected: ['ok', 'Connecté'], connecting: ['warn', 'Connexion…'],
                      error: ['err', 'Erreur'], disabled: ['', 'Désactivé'] };
  var ALARMES = { FUITE: 'Fuite détectée : pompe coupée', NIVEAU_BAS: 'Cuve presque vide : pompe coupée',
                  PAS_DE_RETOUR: "Pas de retour d'eau : pompe coupée", TEMP_HAUTE: 'Air trop chaud',
                  HEURE_INCONNUE: 'Heure non synchronisée : lumières éteintes' };

  function $(id) { return document.getElementById(id); }
  function setPill(id, cls, text) { var el = $(id); el.className = 'pill ' + cls; el.lastElementChild.textContent = text; }
  function num(id, v, d) { $(id).textContent = (v === null || v === undefined) ? '—' : Number(v).toFixed(d); }
  function yesNo(id, v, yes, no) { $(id).textContent = v === null ? '—' : (v ? yes : no); }
  function hhmm(m) { return ('0' + Math.floor(m / 60)).slice(-2) + ':' + ('0' + (m % 60)).slice(-2); }
  function minutes(s) { var p = s.split(':'); return parseInt(p[0], 10) * 60 + parseInt(p[1], 10); }

  // Cartes des sorties : état + boutons AUTO / ON / OFF
  NOMS.forEach(function (nom, i) {
    var c = document.createElement('div');
    c.className = 'card out'; c.id = 'out' + i;
    c.innerHTML = '<div class="label">' + nom + '</div><div class="state">—</div><div class="seg">' +
      ['AUTO', 'ON', 'OFF'].map(function (m) {
        return '<button data-out="' + i + '" data-mode="' + m + '" disabled>' + m + '</button>';
      }).join('') + '</div>';
    $('outs').appendChild(c);
  });
  document.querySelectorAll('button[data-out]').forEach(function (b) {
    b.addEventListener('click', function () {
      if (connected) ws.send('mode:' + b.getAttribute('data-out') + ':' + b.getAttribute('data-mode'));
    });
  });

  function render(s) {
    $('now').textContent = s.now || 'non synchronisée';
    var mq = MQTT_STATES[s.mqtt] || MQTT_STATES.disabled; setPill('mqtt', mq[0], mq[1]);
    if (!s.lastCan) setPill('can', 'warn', 'En attente');
    else setPill('can', s.canOk ? 'ok' : 'err', s.canOk ? 'OK' : 'Muet');

    num('temp', s.temp, 1); num('ec', s.ec, 0); num('levelPct', s.levelPct, 0); num('level', s.level, 1);
    yesNo('present', s.present, 'Oui', 'Non');
    num('airTemp', s.airTemp, 1); num('airHum', s.airHum, 0);
    yesNo('leak', s.leak, 'OUI', 'Non');

    var al = s.alarm === 'OK' ? [] : s.alarm.split(',');
    $('alarm').classList.toggle('show', al.length > 0);
    $('alarmTxt').textContent = al.map(function (a) { return ALARMES[a] || a; }).join(' · ');
    $('ack').disabled = !connected;

    s.out.forEach(function (o, i) {
      var c = $('out' + i);
      c.classList.toggle('on', o.on);
      c.querySelector('.state').textContent = (o.on ? 'En marche' : 'Arrêté') + (o.mode === 'AUTO' ? ' (auto)' : ' (forcé)');
      c.querySelectorAll('button').forEach(function (b) {
        b.classList.toggle('sel', b.getAttribute('data-mode') === o.mode);
        b.disabled = !connected;
      });
    });

    if (!regDirty) {
      var r = s.reg;
      $('r0').value = hhmm(r[0]); $('r1').value = r[1] / 60; $('r2').value = hhmm(r[2]); $('r3').value = r[3] / 60;
      for (var k = 4; k < 10; k++) $('r' + k).value = r[k];
    }
    if (!cfgDirty) {
      $('lvlHigh').value = s.lvlHigh === null ? '' : s.lvlHigh;
      $('lvlLow').value = s.lvlLow === null ? '' : s.lvlLow;
    }
    $('regSave').disabled = !connected; $('cfgSave').disabled = !connected;
  }

  function showMsg(id, ok, text) { var el = $(id); el.className = 'msg ' + (ok ? 'ok' : 'err'); el.textContent = text; }

  for (var k = 0; k < 10; k++) $('r' + k).addEventListener('input', function () { regDirty = true; });
  $('lvlHigh').addEventListener('input', function () { cfgDirty = true; });
  $('lvlLow').addEventListener('input', function () { cfgDirty = true; });

  $('regForm').addEventListener('submit', function (e) {
    e.preventDefault();
    if (!connected) return showMsg('regMsg', false, 'Non connecté');
    var v = [minutes($('r0').value), Math.round(parseFloat($('r1').value) * 60),
             minutes($('r2').value), Math.round(parseFloat($('r3').value) * 60)];
    for (var k = 4; k < 10; k++) v.push(parseFloat($('r' + k).value));
    if (v.some(isNaN)) return showMsg('regMsg', false, 'Valeur manquante');
    $('regSave').disabled = true;
    ws.send('reglages:' + v.join(':'));
  });

  $('cfgForm').addEventListener('submit', function (e) {
    e.preventDefault();
    var high = parseFloat($('lvlHigh').value), low = parseFloat($('lvlLow').value);
    if (!(high > 0) || !(low > 0)) return showMsg('cfgMsg', false, 'Saisir deux valeurs positives');
    if (low <= high) return showMsg('cfgMsg', false, 'La distance « cuve vide » doit être plus grande que « cuve pleine »');
    if (!connected) return showMsg('cfgMsg', false, 'Non connecté');
    $('cfgSave').disabled = true;
    ws.send('config:' + high + ':' + low);
  });

  $('ack').addEventListener('click', function () { if (connected) ws.send('ack'); });

  function onCfgResult(d) {
    if (d.cfgTarget === 'reg') { showMsg('regMsg', d.cfgResult, d.cfgMessage); if (d.cfgResult) regDirty = false; }
    else { showMsg('cfgMsg', d.cfgResult, d.cfgMessage); if (d.cfgResult) cfgDirty = false; }
    $('regSave').disabled = !connected; $('cfgSave').disabled = !connected;
  }

  function connect() {
    ws = new WebSocket('ws://' + location.host + '/ws');
    ws.onopen = function () { connected = true; setPill('ws', 'ok', 'Connecté'); ws.send('get'); };
    ws.onmessage = function (e) {
      var d;
      try { d = JSON.parse(e.data); } catch (err) { return; }
      if (d.cfgResult !== undefined) onCfgResult(d); else render(d);
    };
    ws.onclose = function () {
      connected = false; setPill('ws', 'err', 'Déconnecté');
      document.querySelectorAll('button').forEach(function (b) { b.disabled = true; });
      setTimeout(connect, 2000);
    };
    ws.onerror = function () { ws.close(); };
  }
  connect();
})();
</script>
</body>
</html>
)rawliteral";
