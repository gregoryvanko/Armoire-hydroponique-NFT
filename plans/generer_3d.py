#!/usr/bin/env python3
"""Génère la maquette 3D interactive de l'armoire (docs/3d/index.html).

La géométrie vient des mêmes constantes que les plans (generer_plans.py) :
une cote modifiée là-bas se retrouve ici après `python3 generer_3d.py`.
La page utilise three.js (fichier docs/3d/three.min.js, licence MIT).
"""
import json
import math
from pathlib import Path

import generer_plans as P

OUT = Path(__file__).resolve().parent.parent / "docs" / "3d"

# Repère 3D (mm) : x = largeur depuis l'extérieur gauche, y = hauteur depuis le
# sol, z = profondeur depuis l'extérieur du dos (avant des portes à z = D).
FACE_AVANT_COTES = P.T + P.ID           # 380 : bord avant des côtés
ANGLE = math.atan2(P.PENTE, P.ETAGERE_L)  # pente des étagères (rad)

objets = []


def xi(x_int):
    return P.T + x_int


def zi(y_int):
    """Profondeur intérieure (depuis le bord avant des côtés) → z du repère."""
    return FACE_AVANT_COTES - y_int


def boite(groupe, nom, x0, x1, y0, y1, z0, z1, couleur, rot=0.0, opacite=1.0, emissif=False):
    objets.append(dict(t="b", g=groupe, n=nom, c=[(x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2],
                       s=[abs(x1 - x0), abs(y1 - y0), abs(z1 - z0)], col=couleur, r=rot, o=opacite, e=emissif))


def cylindre(groupe, nom, centre, rayon, longueur, axe, couleur, rot=0.0, opacite=1.0, rayon2=None):
    o = dict(t="c", g=groupe, n=nom, c=list(centre), rad=rayon, l=longueur, ax=axe, col=couleur, r=rot, o=opacite)
    if rayon2 is not None:
        o["rad2"] = rayon2          # cône excentré (fond plat), axe x, gros diamètre à gauche
    objets.append(o)


def ellipsoide(groupe, nom, centre, rayons, couleur):
    objets.append(dict(t="e", g=groupe, n=nom, c=list(centre), rad=list(rayons), col=couleur))


BOIS, BOIS_CLAIR, BLANC = "#c8a274", "#e8d2ae", "#f4f4f2"
PVC, PVC_GRIS, EAU = "#e9eef1", "#90a4ae", "#4f9ad8"
LED, ELEC, VERT, ROUGE = "#ffe680", "#c0392b", "#5cae4a", "#d9534f"

# ── Caisson ───────────────────────────────────────────────────────────────────
W, D, H, T = P.W, P.D, P.H, P.T
HC = H - P.PIEDS
boite("caisson", "Côté gauche", 0, T, P.PIEDS, H, T, FACE_AVANT_COTES, BOIS)
boite("cote_droit", "Côté droit", W - T, W, P.PIEDS, H, T, FACE_AVANT_COTES, BOIS)
boite("caisson", "Dos", 0, W, P.PIEDS, H, 0, T, BOIS)
boite("caisson", "Fond", T, W - T, P.PIEDS, P.PIEDS + T, T, FACE_AVANT_COTES, BOIS)
boite("plafond", "Dessus", T, W - T, H - T, H, T, FACE_AVANT_COTES, BOIS)
for x in (40, W - 80):
    for z in (40, D - 80):
        boite("caisson", "Patin", x, x + 40, 0, P.PIEDS, z, z + 40, "#555555")
# Intérieur blanc (fines peaux devant le bois)
boite("caisson", "Peinture intérieure (dos)", T, W - T, P.Z_INT_BAS, P.Z_INT_HAUT, T, T + 1, BLANC)
boite("caisson", "Bac de rétention", T, W - T, P.Z_INT_BAS, P.Z_INT_BAS + 12, T + 1, FACE_AVANT_COTES, "#cfd8dc")

# ── Étagères et tasseaux ──────────────────────────────────────────────────────
for nom, zg in P.ETAGERES.items():
    y_milieu = zg - P.PENTE / 2 - T / 2
    boite("structure", f"Étagère {nom}", xi(1), xi(1 + P.ETAGERE_L), y_milieu - T / 2, y_milieu + T / 2,
          zi(P.ID), zi(P.JEU_AVANT), BOIS_CLAIR, rot=-ANGLE)
    for xc, dz in ((xi(0), 0), (xi(P.IW - 22), P.PENTE)):
        y1 = zg - T - dz
        boite("structure", "Tasseau 22 × 44", xc, xc + 22, y1 - 44, y1, zi(P.ID), zi(P.JEU_AVANT), BOIS)

# ── Gouttières, pots, plantes ─────────────────────────────────────────────────
def y_tube_bas(zg, x_int):
    return P.z_etagere(zg, x_int)

for nom, niv in P.NIVEAUX.items():
    d, zg = niv["d"], niv["z"]
    ys = P.Y_TUBES_A if nom != "B" else P.Y_TUBES_B
    x_mid = P.TUBE_X0 + P.TUBE_L / 2
    for (lab, pos, pot), yc in zip(niv["tubes"], ys):
        cy = y_tube_bas(zg, x_mid) + d / 2
        cylindre("eau", f"Tube {nom} Ø{d} · {lab}", (xi(x_mid), cy, zi(yc)), d / 2, P.TUBE_L, "x", PVC, rot=-ANGLE)
        xb = P.TUBE_X0 - P.BOUCHON / 2
        cylindre("eau", "Bouchon", (xi(xb), y_tube_bas(zg, xb) + d / 2, zi(yc)), d / 2 + 3, P.BOUCHON, "x", PVC_GRIS)
        # sortie : manchon Ø100 + bague 40×100 à trou décentré (en bas) → Ø40 → té du collecteur
        xe = P.TUBE_X0 + P.TUBE_L
        xm = xe + P.MANCHON_L / 2 - 12
        cylindre("eau", f"Manchon Ø{d}", (xi(xm), y_tube_bas(zg, xe) + d / 2, zi(yc)), d / 2 + 3, P.MANCHON_L + 25,
                 "x", PVC_GRIS)
        xr0 = xe + P.MANCHON_L
        xr = xr0 + P.REDUC_L / 2
        xs0, xs1 = xr0 + P.REDUC_L, P.RETOUR_X - 20
        cylindre("eau", "Sortie PVC Ø40 (bague 40×100 décentrée)", (xi((xs0 + xs1) / 2), y_tube_bas(zg, xe) + P.SORTIE_Z, zi(yc)),
                 P.D_SORTIE / 2, xs1 - xs0, "x", PVC_GRIS)
        cylindre("eau", "Té Ø40", (xi(P.RETOUR_X), y_tube_bas(zg, xe) + P.SORTIE_Z, zi(yc)), 23, 70, "z", PVC_GRIS)
        # entrée depuis la nourrice
        cylindre("eau", "Entrée PE 16", (xi((P.COLONNE_X + P.TUBE_X0 - P.BOUCHON) / 2), y_tube_bas(zg, 0) + d - 15,
                                         zi(yc)), 8, P.TUBE_X0 - P.BOUCHON - P.COLONNE_X, "x", "#2c3e50")
        for i, p in enumerate(pos):
            xc = P.TUBE_X0 + p
            ytop = y_tube_bas(zg, xc) + d
            cylindre("plantes", "Pot", (xi(xc), ytop - 10, zi(yc)), pot / 2, 45, "y", "#333333")
            if lab.startswith("Tomates"):
                ellipsoide("plantes", "Tomate naine", (xi(xc), ytop + 300, zi(yc)), (100, 290, 85), "#4e8f3a")
                for k in range(8):
                    a = k * 1.3
                    ellipsoide("plantes", "Tomate", (xi(xc) + 85 * math.cos(a), ytop + 150 + 45 * k,
                                                    zi(yc) + 75 * math.sin(a)), (16, 16, 16), ROUGE)
            elif nom == "B":
                ellipsoide("plantes", "Pois", (xi(xc), ytop + 280, zi(yc)), (45, 270, 45), "#7cc46a")
            elif lab == "Basilic" or (lab == "Salades + basilic" and i in (1, 2)):
                ellipsoide("plantes", "Basilic", (xi(xc), ytop + 95, zi(yc)), (55, 90, 45), "#3f9b3f")
            else:
                ellipsoide("plantes", "Salade", (xi(xc), ytop + 70, zi(yc)), (68, 70, 52), "#9fd36b")
    # collecteur Ø40 le long du côté droit
    yc0, yc1 = P.COLLECTEUR_Y
    cylindre("eau", f"Collecteur {nom} Ø40", (xi(P.RETOUR_X), y_tube_bas(zg, P.TUBE_X0 + P.TUBE_L) + P.SORTIE_Z, zi((yc0 + yc1) / 2)),
             20, yc1 - yc0, "z", PVC_GRIS)
    # nourrice PE 16
    cylindre("eau", f"Nourrice {nom} PE 16", (xi(P.COLONNE_X), y_tube_bas(zg, 0) + d - 15,
                                              zi((ys[0] + P.COLONNE_Y) / 2)), 8, P.COLONNE_Y - ys[0], "z", "#2c3e50")

# Colonne d'alimentation et descente de retour
c = P.CUVE
y_col0, y_col1 = c["z1"] - 20, P.Z_S2 + 80
cylindre("eau", "Colonne PE Ø20", (xi(P.COLONNE_X), (y_col0 + y_col1) / 2, zi(P.COLONNE_Y)), 10, y_col1 - y_col0, "y",
         "#2c3e50")
cylindre("eau", "Liaison pompe → colonne", (xi((P.COLONNE_X + 320) / 2), y_col0, zi(P.COLONNE_Y)), 10, 320 - P.COLONNE_X,
         "x", "#2c3e50")
y_ret0, y_ret1 = P.Z_S1 - T - 40, P.Z_S2 + 30
cylindre("eau", "Descente retour Ø40", (xi(P.RETOUR_X), (y_ret0 + y_ret1) / 2, zi(P.RETOUR_Y)), 20, y_ret1 - y_ret0, "y",
         PVC_GRIS)

# ── Zone technique ────────────────────────────────────────────────────────────
boite("technique", "Cuve ≈ 30 L", xi(c["x0"]), xi(c["x1"]), c["z0"] + 12, c["z1"], zi(c["y1"]), zi(c["y0"]), "#37474f",
      opacite=0.35)
boite("technique", "Solution nutritive", xi(c["x0"] + 6), xi(c["x1"] - 6), c["z0"] + 17, c["z0"] + 17 + P.EAU_MAX,
      zi(c["y1"] - 6), zi(c["y0"] + 6), EAU, opacite=0.6)
boite("technique", "Pompe", xi(290), xi(370), c["z0"] + 17, c["z0"] + 107, zi(300), zi(200), "#263238")
boite("technique", "Sonar JSN-SR04T", xi(560), xi(610), P.Z_S1 - T - 30, P.Z_S1 - T - 2, zi(200), zi(150), ELEC)
b = P.BOITIER
boite("technique", "Boîtier électronique IP65", xi(0), xi(b["ep"]), b["z0"], b["z1"], zi(b["y1"]), zi(b["y0"]), "#eceff1")
boite("technique", "Drivers LED", xi(115), xi(245), 170, 260, zi(P.ID), zi(P.ID - 60), "#78909c")
boite("technique", "Alimentation 5 V", xi(115), xi(245), 80, 150, zi(P.ID), zi(P.ID - 60), "#78909c")
boite("technique", "Détecteur de fuite", xi(150), xi(190), P.Z_INT_BAS + 12, P.Z_INT_BAS + 15, zi(330), zi(300), ELEC)
boite("technique", "Sonde SHT31 (air)", xi(3), xi(17), 1660, 1700, zi(200), zi(180), ELEC)

# ── Éclairage ─────────────────────────────────────────────────────────────────
# suspentes à cliquet de la LED B (2 pitons sous le dessus, 4 brins)
for xs in P.SUSP_X:
    for zz in (P.JEU_AVANT + 60, P.JEU_AVANT + 255):
        yb = P.LED_B[1]
        cylindre("lumiere", "Suspente à cliquet", (xi(xs), (yb + P.Z_INT_HAUT) / 2, zi(zz)), 2, P.Z_INT_HAUT - yb, "y",
                 "#333333")
for (y0, y1), nom in ((P.LED_A, "LED A ≈ 40 W"), (P.LED_B, "LED B ≈ 65–80 W")):
    for k in range(3):
        z0 = P.JEU_AVANT + 30 + k * 95
        boite("lumiere", nom, xi(60), xi(P.IW - 60), y0 + 5, y1 - 5, zi(z0 + 60), zi(z0), LED, emissif=True)

GROUPES = {
    "plafond": "Dessus de l'armoire",
    "cote_droit": "Côté droit",
    "plantes": "Plantes",
    "lumiere": "Éclairage",
    "eau": "Circuit d'eau",
    "technique": "Zone technique",
}

PAGE = r"""<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Armoire hydroponique NFT · maquette 3D</title>
<style>
html,body{margin:0;height:100%;overflow:hidden;background:#eef1f4;
font:14px/1.4 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;color:#1d2329}
#c{display:block;width:100%;height:100%}
.panel{position:absolute;top:12px;left:12px;background:rgba(255,255,255,.94);border:1px solid #d9dee3;
border-radius:12px;padding:12px 14px;max-width:270px;box-shadow:0 2px 10px rgba(0,0,0,.06)}
h1{font-size:16px;margin:0 0 2px}
.sub{color:#6b7680;font-size:12px;margin-bottom:10px}
.label{font-size:11px;text-transform:uppercase;letter-spacing:.06em;color:#6b7680;margin:10px 0 6px}
.views{display:grid;grid-template-columns:repeat(3,1fr);gap:6px}
button{font:inherit;font-size:13px;border:1px solid #d0d6dc;background:#fff;border-radius:8px;padding:6px 4px;cursor:pointer}
button.sel{background:#2563eb;border-color:#2563eb;color:#fff}
label.tg{display:flex;align-items:center;gap:8px;margin:3px 0;cursor:pointer}
#info{position:absolute;bottom:12px;left:12px;background:rgba(29,35,41,.85);color:#fff;border-radius:8px;
padding:6px 10px;font-size:13px;pointer-events:none;display:none}
.help{position:absolute;bottom:12px;right:12px;color:#6b7680;font-size:12px;text-align:right}
</style>
</head>
<body>
<canvas id="c"></canvas>
<div class="panel">
  <h1>Armoire hydroponique NFT</h1>
  <div class="sub">850 × 380 × 2150 mm · façade ouverte · maquette générée depuis les plans</div>
  <div class="label">Vues</div>
  <div class="views" id="views"></div>
  <div class="label">Afficher</div>
  <div id="toggles"></div>
</div>
<div id="info"></div>
<div class="help">Glisser : tourner · Clic droit ou Maj + glisser : déplacer · Molette : zoom<br>Survoler une pièce pour son nom</div>
<script src="three.min.js"></script>
<script>
const OBJETS = __OBJETS__;
const GROUPES = __GROUPES__;
const DIM = {w: __W__, d: __D__, h: __H__};

const canvas = document.getElementById('c');
const renderer = new THREE.WebGLRenderer({canvas, antialias: true, preserveDrawingBuffer: true});
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
renderer.shadowMap.enabled = true;
const scene = new THREE.Scene();
scene.background = new THREE.Color('#eef1f4');
const camera = new THREE.PerspectiveCamera(32, 1, 10, 20000);

scene.add(new THREE.HemisphereLight('#ffffff', '#b0a89a', 1.6));
const sun = new THREE.DirectionalLight('#ffffff', 1.4);
sun.position.set(2200, 3500, 2600);
scene.add(sun);
const fill = new THREE.DirectionalLight('#ffffff', 0.5);
fill.position.set(-2000, 1500, -1500);
scene.add(fill);
const sol = new THREE.Mesh(new THREE.CircleGeometry(2200, 64), new THREE.MeshLambertMaterial({color: '#dfe3e7'}));
sol.rotation.x = -Math.PI / 2; sol.position.set(DIM.w / 2, -1, DIM.d / 2);
scene.add(sol);

const groupes = {};
const pickables = [];
function groupe(g) {
  if (!groupes[g]) { groupes[g] = new THREE.Group(); scene.add(groupes[g]); }
  return groupes[g];
}
OBJETS.forEach(function (o) {
  const mat = new THREE.MeshStandardMaterial({color: o.col, roughness: 0.75, metalness: 0.02,
    transparent: o.o < 1 || false, opacity: o.o === undefined ? 1 : o.o,
    emissive: o.e ? new THREE.Color(o.col) : new THREE.Color('#000'), emissiveIntensity: o.e ? 0.8 : 0});
  let geo;
  if (o.t === 'b') geo = new THREE.BoxGeometry(o.s[0], o.s[1], o.s[2]);
  else if (o.t === 'c' && o.rad2 !== undefined) {
    // cône excentré : génératrice inférieure horizontale (réduction excentrée posée à plat)
    geo = new THREE.CylinderGeometry(o.rad, o.rad2, o.l, 32);
    const p = geo.attributes.position;
    for (let i = 0; i < p.count; i++) {
      const t = (o.l / 2 - p.getY(i)) / o.l;            // 0 côté gros diamètre, 1 côté petit
      const rt = o.rad + (o.rad2 - o.rad) * t;
      p.setX(i, p.getX(i) + (rt - o.rad));
    }
    geo.computeVertexNormals();
  }
  else if (o.t === 'c') geo = new THREE.CylinderGeometry(o.rad, o.rad, o.l, 32);
  else geo = new THREE.SphereGeometry(1, 24, 16);
  const m = new THREE.Mesh(geo, mat);
  m.position.set(o.c[0], o.c[1], o.c[2]);
  if (o.t === 'c' && o.ax === 'x') m.rotation.z = Math.PI / 2;
  if (o.t === 'c' && o.ax === 'z') m.rotation.x = Math.PI / 2;
  if (o.t === 'e') m.scale.set(o.rad[0], o.rad[1], o.rad[2]);
  if (o.r) {  // pente : rotation autour de l'axe de profondeur
    const q = new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 0, 1), o.r);
    m.quaternion.premultiply(q);
  }
  m.userData.nom = o.n;
  groupe(o.g).add(m);
  pickables.push(m);
});

// ── Commandes de caméra (orbite autour d'une cible) ──
const cible = new THREE.Vector3(DIM.w / 2, DIM.h / 2, DIM.d / 2);
let rayon = 5200, theta = 0.6, phi = 1.32;  // azimut, angle depuis la verticale
function placer() {
  camera.position.set(cible.x + rayon * Math.sin(phi) * Math.sin(theta), cible.y + rayon * Math.cos(phi),
                      cible.z + rayon * Math.sin(phi) * Math.cos(theta));
  camera.lookAt(cible);
}
const VUES = {
  'Perspective': {t: 0.6, p: 1.32, r: 5200, c: [DIM.w / 2, DIM.h / 2, DIM.d / 2], cacher: []},
  'Face': {t: 0, p: Math.PI / 2, r: 5600, c: [DIM.w / 2, DIM.h / 2, DIM.d / 2], cacher: []},
  'Côté': {t: Math.PI / 2, p: Math.PI / 2, r: 5600, c: [DIM.w / 2, DIM.h / 2, DIM.d / 2], cacher: ['cote_droit']},
  'Dessus': {t: 0, p: 0.0001, r: 4200, c: [DIM.w / 2, 0, DIM.d / 2], cacher: ['plafond', 'lumiere']},
  'Arrière': {t: Math.PI + 0.5, p: 1.3, r: 5200, c: [DIM.w / 2, DIM.h / 2, DIM.d / 2], cacher: []},
  'Zone B': {t: 0.45, p: 1.2, r: 2700, c: [DIM.w / 2, 1450, DIM.d / 2], cacher: []},
  'Zone A': {t: -0.45, p: 1.25, r: 1900, c: [DIM.w / 2, 720, DIM.d / 2], cacher: []},
  'Technique': {t: 0.5, p: 1.15, r: 2100, c: [DIM.w / 2, 280, DIM.d / 2], cacher: []},
  'Écorché': {t: 0.6, p: 1.32, r: 5200, c: [DIM.w / 2, DIM.h / 2, DIM.d / 2], cacher: ['cote_droit']},
};
const visible = {};
Object.keys(GROUPES).forEach(function (g) { visible[g] = true; });

const vuesDiv = document.getElementById('views');
Object.keys(VUES).forEach(function (nom) {
  const b = document.createElement('button');
  b.textContent = nom;
  b.onclick = function () { vue(nom); };
  b.dataset.vue = nom;
  vuesDiv.appendChild(b);
});
const togglesDiv = document.getElementById('toggles');
Object.keys(GROUPES).forEach(function (g) {
  const l = document.createElement('label');
  l.className = 'tg';
  l.innerHTML = '<input type="checkbox" checked data-g="' + g + '"> ' + GROUPES[g];
  l.querySelector('input').onchange = function (e) { visible[g] = e.target.checked; appliquer(); };
  togglesDiv.appendChild(l);
});
function appliquer() {
  Object.keys(groupes).forEach(function (g) { groupes[g].visible = visible[g] !== false; });
  document.querySelectorAll('input[data-g]').forEach(function (i) { i.checked = visible[i.dataset.g] !== false; });
  rendre();
}
function vue(nom) {
  const v = VUES[nom];
  theta = v.t; phi = v.p; rayon = v.r; cible.set(v.c[0], v.c[1], v.c[2]);
  Object.keys(visible).forEach(function (g) { visible[g] = v.cacher.indexOf(g) < 0; });
  document.querySelectorAll('[data-vue]').forEach(function (b) { b.classList.toggle('sel', b.dataset.vue === nom); });
  placer(); appliquer();
}
window.vue = vue;

let drag = null;
canvas.addEventListener('pointerdown', function (e) {
  drag = {x: e.clientX, y: e.clientY, pan: e.button === 2 || e.shiftKey};
  canvas.setPointerCapture(e.pointerId);
});
canvas.addEventListener('pointerup', function () { drag = null; });
canvas.addEventListener('contextmenu', function (e) { e.preventDefault(); });
canvas.addEventListener('pointermove', function (e) {
  if (drag) {
    const dx = e.clientX - drag.x, dy = e.clientY - drag.y;
    drag.x = e.clientX; drag.y = e.clientY;
    if (drag.pan) {
      const k = rayon / 900;
      const droite = new THREE.Vector3().setFromMatrixColumn(camera.matrix, 0);
      const haut = new THREE.Vector3().setFromMatrixColumn(camera.matrix, 1);
      cible.addScaledVector(droite, -dx * k).addScaledVector(haut, dy * k);
    } else {
      theta -= dx * 0.006;
      phi = Math.min(Math.PI - 0.01, Math.max(0.0001, phi - dy * 0.006));
    }
    document.querySelectorAll('[data-vue]').forEach(function (b) { b.classList.remove('sel'); });
    placer(); rendre();
  } else survol(e);
});
canvas.addEventListener('wheel', function (e) {
  e.preventDefault();
  rayon = Math.min(12000, Math.max(600, rayon * Math.exp(e.deltaY * 0.001)));
  placer(); rendre();
}, {passive: false});

const ray = new THREE.Raycaster(), souris = new THREE.Vector2(), info = document.getElementById('info');
function survol(e) {
  const r = canvas.getBoundingClientRect();
  souris.set((e.clientX - r.left) / r.width * 2 - 1, -(e.clientY - r.top) / r.height * 2 + 1);
  ray.setFromCamera(souris, camera);
  const hit = ray.intersectObjects(pickables.filter(function (m) { return m.parent.visible; }))[0];
  info.style.display = hit ? 'block' : 'none';
  if (hit) info.textContent = hit.object.userData.nom;
}

function redim() {
  const w = canvas.clientWidth, h = canvas.clientHeight;
  renderer.setSize(w, h, false);
  camera.aspect = w / h;
  camera.updateProjectionMatrix();
  rendre();
}
function rendre() { renderer.render(scene, camera); }
window.addEventListener('resize', redim);
if (new URLSearchParams(location.search).has('capture'))
  document.querySelectorAll('.panel,.help').forEach(function (e) { e.style.display = 'none'; });
const depart = new URLSearchParams(location.search).get('vue');
vue(VUES[depart] ? depart : 'Perspective');
redim();
</script>
</body>
</html>
"""


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    page = (PAGE.replace("__OBJETS__", json.dumps(objets, ensure_ascii=False, separators=(",", ":")))
            .replace("__GROUPES__", json.dumps(GROUPES, ensure_ascii=False))
            .replace("__W__", str(W)).replace("__D__", str(D)).replace("__H__", str(H)))
    (OUT / "index.html").write_text(page, encoding="utf-8")
    print(f"écrit docs/3d/index.html ({len(objets)} pièces)")


if __name__ == "__main__":
    main()
