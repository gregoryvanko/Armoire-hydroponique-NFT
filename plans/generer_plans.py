#!/usr/bin/env python3
"""Génère les plans SVG de l'armoire hydroponique NFT.

Toutes les cotes sont en millimètres et proviennent des constantes ci-dessous :
modifier une valeur puis relancer `python3 generer_plans.py` met à jour tous
les plans. Les SVG sont dessinés en millimètres réels (viewBox) et s'impriment
à l'échelle 1:10 (vues d'ensemble) ou 1:5 (détails) indiquée dans le cartouche.
"""
from pathlib import Path

OUT = Path(__file__).resolve().parent

# ── Dimensions générales ──────────────────────────────────────────────────────
W, D, H = 850, 395, 2150      # extérieur (max autorisé : 850 × 400 × 2150)
T = 15                        # épaisseur contreplaqué
PIEDS = 30                    # hauteur des patins réglables
IW = W - 2 * T                # largeur intérieure : 820
ID = 365                      # profondeur des côtés (intérieur, du bord avant au dos)
Z_INT_BAS = PIEDS + T         # 45 : dessus du fond
Z_INT_HAUT = H - T            # 2135 : dessous du dessus

# ── Étagères (inclinées vers la droite : pente NFT) ──────────────────────────
ETAGERE_L = IW - 2            # 818
ETAGERE_P = 325               # profondeur (40 mm libres à l'avant pour l'air)
JEU_AVANT = ID - ETAGERE_P    # 40
PENTE = 16                    # dénivelé gauche → droite sur la longueur (≈ 2 %)
ETAGERES = {                  # nom : z du dessus, côté gauche (entrée de l'eau)
    "S1 (zone technique / niveau A1)": 510,
    "S2 (niveau A2)": 955,
    "S3 (niveau B)": 1420,
}
Z_S1, Z_S2, Z_S3 = ETAGERES.values()

# ── Gouttières (tubes PVC) ────────────────────────────────────────────────────
TUBE_L = 700
TUBE_X0 = 45                  # début du tube (intérieur, depuis le côté gauche)
BOUCHON = 20
DA, DB = 80, 110              # diamètres zone A / zone B
Y_TUBES_A = [95, 202, 310]    # axes des tubes A (depuis le bord avant des côtés)
Y_TUBES_B = [110, 285]

def trous(n, pas=None, debut=None):
    pas = pas if pas else TUBE_L / n
    debut = debut if debut is not None else pas / 2
    return [round(debut + i * pas, 1) for i in range(n)]

TROUS_SALADE = trous(4)                     # 87.5, 262.5, 437.5, 612.5
TROUS_SALADE_DECALES = [175, 350, 525]      # tube du milieu, en quinconce
TROUS_BASILIC = trous(5, 140, 70)
TROUS_TOMATE = [117, 350, 583]
TROUS_POIS = trous(6)
NIVEAUX = {
    "A1": dict(z=Z_S1, d=DA, tubes=[("Salades", TROUS_SALADE, 50), ("Salades", TROUS_SALADE_DECALES, 50),
                                    ("Salades", TROUS_SALADE, 50)]),
    "A2": dict(z=Z_S2, d=DA, tubes=[("Salades", TROUS_SALADE, 50), ("Salades", TROUS_SALADE_DECALES, 50),
                                    ("Basilic", TROUS_BASILIC, 50)]),
    "B": dict(z=Z_S3, d=DB, tubes=[("Tomates naines", TROUS_TOMATE, 75), ("Pois nains", TROUS_POIS, 50)]),
}

# ── Éclairage, ventilation, technique ─────────────────────────────────────────
LED_EP = 30
LED_A1 = (Z_S2 - T - LED_EP, Z_S2 - T)       # sous l'étagère S2
LED_A2 = (Z_S3 - T - LED_EP, Z_S3 - T)       # sous l'étagère S3
LED_B = (2010, 2045)                         # suspendue, réglable 1900 → 2055
LED_B_REGLAGE = (1900, 2055)
VENTILO = 120
VENTILO_X = [250, 570]                       # centres (intérieur)
CUVE = dict(x0=265, x1=815, y0=15, y1=355, z0=Z_INT_BAS, z1=Z_INT_BAS + 300)
EAU_MAX, EAU_MIN = 160, 50                   # hauteurs d'eau dans la cuve
BOITIER = dict(y0=60, y1=310, z0=150, z1=350, ep=100)
PORTE_BAS = (PIEDS, 505)
PORTE_HAUT = (508, H)
RETOUR_X, RETOUR_Y = 800, 345                # descente Ø40 (intérieur)
COLLECTEUR_Y = (70, 325)
COLONNE_X, COLONNE_Y = 12, 352               # colonne d'alimentation PE Ø20

# ── Style ─────────────────────────────────────────────────────────────────────
C_BOIS, C_BOIS_F = "#8a5a2b", "#f3e3c8"
C_PVC, C_PVC_F = "#455a64", "#e3e8eb"
C_EAU, C_EAU_F = "#1d6fb8", "#cfe5f7"
C_LED, C_LED_F = "#9a6b00", "#ffe680"
C_ELEC = "#b3261e"
C_COTE = "#c62828"
C_PLANTE = "#2e7d32"
FONT = "font-family:Helvetica,Arial,sans-serif"


class Svg:
    def __init__(self, largeur, hauteur, echelle, titre):
        self.w, self.h, self.echelle, self.titre = largeur, hauteur, echelle, titre
        self.el = []

    def add(self, s):
        self.el.append(s)

    def rect(self, x, y, w, h, stroke="#000", fill="none", sw=1.5, extra=""):
        self.add(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" '
                 f'stroke="{stroke}" fill="{fill}" stroke-width="{sw}" {extra}/>')

    def line(self, x1, y1, x2, y2, stroke="#000", sw=1.5, extra=""):
        self.add(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
                 f'stroke="{stroke}" stroke-width="{sw}" {extra}/>')

    def poly(self, pts, stroke="#000", fill="none", sw=1.5, extra=""):
        p = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
        self.add(f'<polygon points="{p}" stroke="{stroke}" fill="{fill}" stroke-width="{sw}" {extra}/>')

    def polyline(self, pts, stroke="#000", sw=1.5, extra=""):
        p = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
        self.add(f'<polyline points="{p}" stroke="{stroke}" fill="none" stroke-width="{sw}" {extra}/>')

    def circle(self, cx, cy, r, stroke="#000", fill="none", sw=1.5, extra=""):
        self.add(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" stroke="{stroke}" '
                 f'fill="{fill}" stroke-width="{sw}" {extra}/>')

    def text(self, x, y, s, size=22, anchor="start", color="#000", bold=False, rot=0):
        w = ' font-weight="bold"' if bold else ""
        r = f' transform="rotate({rot} {x:.1f} {y:.1f})"' if rot else ""
        s = s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        self.add(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" text-anchor="{anchor}" '
                 f'fill="{color}" style="{FONT}"{w}{r}>{s}</text>')

    def cote_h(self, x1, x2, y, yref=None, texte=None, size=20, dessous=False):
        """Cote horizontale entre x1 et x2, ligne à y, lignes d'attache depuis yref."""
        if yref is not None:
            for x in (x1, x2):
                self.line(x, yref, x, y + (6 if y > yref else -6), C_COTE, 0.8)
        self.line(x1, y, x2, y, C_COTE, 1, 'marker-start="url(#fl)" marker-end="url(#fl)"')
        t = texte if texte is not None else f"{abs(x2 - x1):g}"
        self.text((x1 + x2) / 2, y + (size + 4 if dessous else -5), t, size, "middle", C_COTE)

    def cote_v(self, y1, y2, x, xref=None, texte=None, size=20, droite=False):
        if xref is not None:
            for y in (y1, y2):
                self.line(xref, y, x + (6 if x > xref else -6), y, C_COTE, 0.8)
        self.line(x, y1, x, y2, C_COTE, 1, 'marker-start="url(#fl)" marker-end="url(#fl)"')
        t = texte if texte is not None else f"{abs(y2 - y1):g}"
        dx = size if droite else -6
        self.text(x + dx, (y1 + y2) / 2, t, size, "middle", C_COTE, rot=-90)

    def cartouche(self, sous_titre, notes=(), k=1.0):
        x, y = 20, self.h - (120 + 26 * len(notes)) * k
        self.rect(x, y, self.w - 40, self.h - y - 20, "#000", "#fff", 1.2 * k)
        self.text(x + 15 * k, y + 34 * k, f"Armoire hydroponique NFT · {self.titre}", 26 * k, bold=True)
        self.text(x + 15 * k, y + 64 * k, sous_titre, 19 * k)
        ech = "Sans échelle" if self.echelle == "sans échelle" else f"Échelle {self.echelle} · cotes en mm"
        self.text(self.w - 35 * k, y + 34 * k, ech, 19 * k, "end")
        for i, n in enumerate(notes):
            self.text(x + 15 * k, y + (92 + 26 * i) * k, n, 18 * k, color="#333")

    def save(self, nom, impression=10):
        defs = ('<defs><marker id="fl" viewBox="0 0 10 10" refX="5" refY="5" markerWidth="7" '
                'markerHeight="7" orient="auto-start-reverse"><path d="M0,1 L9,5 L0,9 z" '
                f'fill="{C_COTE}"/></marker>'
                '<pattern id="hach" width="12" height="12" patternUnits="userSpaceOnUse" '
                'patternTransform="rotate(45)"><line x1="0" y1="0" x2="0" y2="12" '
                f'stroke="{C_BOIS}" stroke-width="1.2"/></pattern></defs>')
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w / impression:.1f}mm" '
               f'height="{self.h / impression:.1f}mm" viewBox="0 0 {self.w} {self.h}">\n'
               f'<rect width="100%" height="100%" fill="#fff"/>\n{defs}\n'
               + "\n".join(self.el) + "\n</svg>\n")
        (OUT / nom).write_text(svg, encoding="utf-8")
        print("écrit", nom)


def z_etagere(z_gauche, x_int):
    """Dessus d'une étagère à l'abscisse intérieure x (pente vers la droite)."""
    return z_gauche - PENTE * x_int / ETAGERE_L


# ═════════════════════════════════════════════════════════════════════════════
# 1. Vue de face (portes retirées)
# ═════════════════════════════════════════════════════════════════════════════
def vue_face():
    OX, OY = 440, 120              # origine du dessin : coin bas-gauche extérieur à (OX, OY + H)
    s = Svg(1640, H + 520, "1:10", "Vue de face, portes retirées")
    X = lambda x_ext: OX + x_ext
    Xi = lambda x_int: OX + T + x_int
    Z = lambda z: OY + H - z

    # Caisson
    s.rect(X(0), Z(H), T, H - PIEDS, C_BOIS, "url(#hach)")
    s.rect(X(W - T), Z(H), T, H - PIEDS, C_BOIS, "url(#hach)")
    s.rect(X(T), Z(H), IW, T, C_BOIS, "url(#hach)")
    s.rect(X(T), Z(PIEDS + T), IW, T, C_BOIS, "url(#hach)")
    s.rect(X(T), Z(Z_INT_HAUT), IW, Z_INT_HAUT - Z_INT_BAS, "#ccc", "#fafafa", 0.8)
    for xp in (40, W - 80):
        s.rect(X(xp), Z(PIEDS), 40, PIEDS, "#555", "#bbb")

    # Bac de rétention + détecteur de fuite
    s.rect(Xi(0), Z(Z_INT_BAS + 12), IW, 12, C_PVC, C_PVC_F, 1)
    s.rect(Xi(150), Z(Z_INT_BAS + 14), 40, 3, C_ELEC, C_ELEC)
    s.text(Xi(196), Z(Z_INT_BAS + 14), "Détecteur de fuite", 15, color=C_ELEC)

    # Cuve
    c = CUVE
    s.rect(Xi(c["x0"]), Z(c["z1"]), c["x1"] - c["x0"], c["z1"] - c["z0"], C_PVC, "#eef1f3", 2)
    s.rect(Xi(c["x0"] + 5), Z(c["z0"] + 5 + EAU_MAX), c["x1"] - c["x0"] - 10, EAU_MAX, "none", C_EAU_F, 0)
    s.line(Xi(c["x0"] + 5), Z(c["z0"] + 5 + EAU_MAX), Xi(c["x1"] - 5), Z(c["z0"] + 5 + EAU_MAX), C_EAU, 1.2, 'stroke-dasharray="8 5"')
    s.line(Xi(c["x0"] + 5), Z(c["z0"] + 5 + EAU_MIN), Xi(c["x1"] - 5), Z(c["z0"] + 5 + EAU_MIN), C_EAU, 1.2, 'stroke-dasharray="3 5"')
    s.text(Xi(c["x1"] - 12), Z(c["z0"] + 5 + EAU_MAX) - 6, f"niveau max ({EAU_MAX})", 15, "end", C_EAU)
    s.text(Xi(c["x1"] - 12), Z(c["z0"] + 5 + EAU_MIN) - 6, f"niveau min ({EAU_MIN})", 15, "end", C_EAU)
    s.text(Xi((c["x0"] + c["x1"]) / 2), Z(c["z1"]) + 26, "Cuve opaque ≈ 30 L", 20, "middle", C_PVC, True)
    # Pompe
    s.rect(Xi(290), Z(c["z0"] + 95), 80, 90, C_PVC, "#90a4ae")
    s.text(Xi(330), Z(c["z0"] + 50), "Pompe", 15, "middle", "#fff")
    # Sonar sous S1
    s.rect(Xi(560), Z(Z_S1 - T - 2), 50, 28, C_ELEC, "#fff")
    s.text(Xi(615), Z(Z_S1 - T) + 22, "Sonar JSN-SR04T", 15, color=C_ELEC)
    s.cote_v(Z(Z_S1 - T - 30), Z(c["z0"] + 5 + EAU_MAX), Xi(585), texte="≥ 250 (zone morte)", size=14, droite=True)
    # Boîtier électronique (sur le côté gauche) et drivers
    s.rect(Xi(0), Z(BOITIER["z1"]), BOITIER["ep"], BOITIER["z1"] - BOITIER["z0"], C_ELEC, "#fdecea", 2)
    s.text(Xi(50), Z((BOITIER["z0"] + BOITIER["z1"]) / 2) - 8, "Boîtier", 16, "middle", C_ELEC, True)
    s.text(Xi(50), Z((BOITIER["z0"] + BOITIER["z1"]) / 2) + 14, "IP65", 16, "middle", C_ELEC, True)
    s.rect(Xi(115), Z(260), 130, 90, C_ELEC, "#fff", 1.2)
    s.text(Xi(180), Z(215) + 6, "Drivers LED", 14, "middle", C_ELEC)
    s.rect(Xi(115), Z(150), 130, 70, C_ELEC, "#fff", 1.2)
    s.text(Xi(180), Z(115) + 6, "Alim. 5 V / 12 V", 14, "middle", C_ELEC)

    # Étagères, tasseaux, tubes, trous, plantes
    for nom, zg in ETAGERES.items():
        zd = zg - PENTE
        s.poly([(Xi(1), Z(zg)), (Xi(1 + ETAGERE_L), Z(zd)), (Xi(1 + ETAGERE_L), Z(zd - T)), (Xi(1), Z(zg - T))],
               C_BOIS, C_BOIS_F, 1.5)
        s.rect(Xi(0), Z(zg - T), 22, 44, C_BOIS, C_BOIS_F, 1)
        s.rect(Xi(IW - 22), Z(zd - T), 22, 44, C_BOIS, C_BOIS_F, 1)
    for nom, niv in NIVEAUX.items():
        zg, d = niv["z"], niv["d"]
        x0, x1 = TUBE_X0, TUBE_X0 + TUBE_L
        za, zb = z_etagere(zg, x0), z_etagere(zg, x1)
        s.poly([(Xi(x0), Z(za)), (Xi(x1), Z(zb)), (Xi(x1), Z(zb + d)), (Xi(x0), Z(za + d))], C_PVC, C_PVC_F, 2)
        s.rect(Xi(x0 - BOUCHON), Z(za + d + 3), BOUCHON, d + 6, C_PVC, "#b0bec5", 1.2)
        s.rect(Xi(x1), Z(zb + d + 3), BOUCHON, d + 6, C_PVC, "#b0bec5", 1.2)
        s.line(Xi(x0), Z(za + 4), Xi(x1), Z(zb + 4), C_EAU, 3)  # film nutritif
        nomp, pos, pot = niv["tubes"][0]
        for p in pos:
            xc = x0 + p
            zt = z_etagere(zg, xc) + d
            s.rect(Xi(xc - pot / 2), Z(zt + 8), pot, 8 + d * 0.6, "#555", "#fff", 1, 'stroke-dasharray="4 3"')
            hp = 170 if nom != "B" else 260
            s.add(f'<ellipse cx="{Xi(xc):.1f}" cy="{Z(zt + 8 + hp / 2):.1f}" rx="{(55 if nom != "B" else 70)}" '
                  f'ry="{hp / 2:.1f}" fill="#c8e6c9" stroke="{C_PLANTE}" stroke-width="1.2" opacity="0.8"/>')
        s.text(Xi(IW / 2), Z(z_etagere(zg, IW / 2) + d) - 12 - (300 if nom == "B" else 190),
               f"Niveau {nom} · {', '.join(sorted(set(t[0] for t in niv['tubes'])))}", 20, "middle", C_PLANTE, True)
        # Collecteur Ø40 (vu en bout) et sortie
        s.circle(Xi(RETOUR_X), Z(z_etagere(zg, RETOUR_X) + 20), 20, C_PVC, C_PVC_F, 1.5)
        s.line(Xi(x1 + BOUCHON), Z(zb + 12), Xi(RETOUR_X - 20), Z(zb + 12), C_PVC, 6)

    # LED
    for (z0, z1), nom in ((LED_A1, "LED A1 ≈ 40 W"), (LED_A2, "LED A2 ≈ 40 W"), (LED_B, "LED B ≈ 65–80 W")):
        s.rect(Xi(60), Z(z1), IW - 120, z1 - z0, C_LED, C_LED_F, 1.5)
        s.text(Xi(IW / 2), Z(z0) - 8 + (z1 - z0) / 2 + 8, nom, 16, "middle", "#5d4300", True)
    s.line(Xi(150), Z(Z_INT_HAUT), Xi(150), Z(LED_B[1]), "#555", 1, 'stroke-dasharray="3 3"')
    s.line(Xi(IW - 150), Z(Z_INT_HAUT), Xi(IW - 150), Z(LED_B[1]), "#555", 1, 'stroke-dasharray="3 3"')
    s.text(Xi(IW - 140), Z(LED_B[1]) - 30, "suspentes réglables", 14, color="#555")
    # Ventilateurs
    for xv in VENTILO_X:
        s.rect(Xi(xv - VENTILO / 2), Z(Z_INT_HAUT), VENTILO, 25, "#333", "#cfd8dc", 1.5)
        s.line(Xi(xv), Z(Z_INT_HAUT) + 2, Xi(xv), Z(H) - 40, "#333", 2, 'marker-end="url(#fl)"')
    s.text(Xi(410), Z(Z_INT_HAUT) + 45, "2 ventilateurs 120 mm (extraction)", 15, "middle", "#333")

    # Colonne d'alimentation et descente de retour
    s.line(Xi(COLONNE_X), Z(CUVE["z1"] - 20), Xi(COLONNE_X), Z(Z_S3 + 60), C_EAU, 5)
    s.line(Xi(COLONNE_X), Z(CUVE["z1"] - 20), Xi(320), Z(CUVE["z1"] - 20), C_EAU, 5)
    s.line(Xi(320), Z(CUVE["z1"] - 20), Xi(320), Z(c["z0"] + 95), C_EAU, 5)
    s.text(Xi(COLONNE_X) + 14, Z(Z_S3 + 40), "Colonne PE Ø20", 15, color=C_EAU)
    s.line(Xi(RETOUR_X), Z(Z_S3 + 20), Xi(RETOUR_X), Z(Z_S1 - T - 40), C_PVC, 9, 'opacity="0.6"')
    s.line(Xi(RETOUR_X), Z(Z_S1 - T - 40), Xi(760), Z(CUVE["z1"] - 10), C_PVC, 9, 'opacity="0.6"')
    s.text(Xi(RETOUR_X) - 14, Z(Z_S2 + 200), "Retour PVC Ø40", 15, "end", C_PVC, rot=0)

    # Capteur d'air
    s.rect(Xi(3), Z(1660), 14, 40, C_ELEC, "#fff")
    s.text(Xi(22), Z(1640), "SHT31 (air)", 15, color=C_ELEC)

    # Cotes générales
    s.cote_h(X(0), X(W), Z(0) + 70, Z(0), "850 (extérieur)", dessous=True)
    s.cote_h(X(T), X(W - T), Z(0) + 130, Z(PIEDS + T), "820 (intérieur)", dessous=True)
    s.cote_v(Z(0), Z(H), X(0) - 230, X(0), "2150 (extérieur)")
    # Cotes de niveau (depuis le sol), à gauche
    niveaux = [("Patins", PIEDS), ("Fond", Z_INT_BAS), ("S1 dessus (gauche)", Z_S1),
               ("LED A1", LED_A1[0]), ("S2 dessus (gauche)", Z_S2), ("LED A2", LED_A2[0]),
               ("S3 dessus (gauche)", Z_S3), ("LED B (réglable)", LED_B[0]), ("Plafond intérieur", Z_INT_HAUT)]
    for lab, z in niveaux:
        s.line(X(0) - 150, Z(z), X(0), Z(z), C_COTE, 0.6, 'stroke-dasharray="4 4"')
        s.text(X(0) - 155, Z(z) + 6, f"{lab} : {z}", 17, "end", C_COTE)
    # Pente
    s.text(Xi(270), Z(Z_S1 - T) + 70, f"Pente {PENTE} mm sur {ETAGERE_L} mm ≈ 2 % (entrée à gauche, sortie à droite)",
           14, "middle", C_COTE)
    # Zones à droite
    zones = [("Zone technique", Z_INT_BAS, Z_S1 - T), ("Zone A : niveau A1", Z_S1, Z_S2 - T),
             ("Zone A : niveau A2", Z_S2, Z_S3 - T), ("Zone B", Z_S3, Z_INT_HAUT)]
    for lab, z0, z1 in zones:
        s.cote_v(Z(z0), Z(z1), X(W) + 60, X(W), f"{z1 - z0}", 17, droite=True)
        s.text(X(W) + 95, Z((z0 + z1) / 2) + 6, lab, 19, bold=True)

    s.cartouche("Façade sans portes. Hauteurs mesurées depuis le sol, côté gauche (côté entrée d'eau).",
                ["Hachures : contreplaqué 15 mm. Bleu : eau. Jaune : éclairage. Rouge : électronique.",
                 "Plantes dessinées à maturité indicative (salades ≈ 17 cm, tomates/pois nains ≈ 26 cm)."])
    s.save("01-vue-de-face.svg")


# ═════════════════════════════════════════════════════════════════════════════
# 2. Coupe latérale (vue depuis la droite)
# ═════════════════════════════════════════════════════════════════════════════
def coupe_laterale():
    OX, OY = 330, 120
    s = Svg(1150, H + 500, "1:10", "Coupe latérale (vue de droite)")
    # y : 0 = face avant de la porte ; porte 15, côtés 365, dos 15
    Y = lambda y_ext: OX + y_ext
    Yi = lambda y_int: OX + T + y_int          # y intérieur depuis le bord avant des côtés
    Z = lambda z: OY + H - z

    s.rect(Y(0), Z(PORTE_BAS[1]), T, PORTE_BAS[1] - PORTE_BAS[0], C_BOIS, C_BOIS_F)
    s.rect(Y(0), Z(PORTE_HAUT[1]), T, PORTE_HAUT[1] - PORTE_HAUT[0], C_BOIS, C_BOIS_F)
    s.text(Y(0) - 10, Z(1300), "Portes hautes (2)", 18, "end", C_BOIS, rot=0)
    s.text(Y(0) - 10, Z(270), "Porte basse", 18, "end", C_BOIS)
    s.rect(Y(T + ID), Z(H), T, H - PIEDS, C_BOIS, "url(#hach)")
    s.rect(Y(T), Z(H), ID, T, C_BOIS, "url(#hach)")
    s.rect(Y(T), Z(PIEDS + T), ID, T, C_BOIS, "url(#hach)")
    s.rect(Y(T), Z(Z_INT_HAUT), ID, Z_INT_HAUT - Z_INT_BAS, "#ccc", "#fafafa", 0.8)
    s.rect(Y(40), Z(PIEDS), 40, PIEDS, "#555", "#bbb")
    s.rect(Y(D - 80), Z(PIEDS), 40, PIEDS, "#555", "#bbb")

    # Grilles d'entrée d'air dans la porte basse
    for zg in (200, 380):
        s.rect(Y(0) - 2, Z(zg + 75), T + 4, 150, "#333", "#fff", 1.5, 'stroke-dasharray="5 3"')
    s.text(Y(0) - 10, Z(470), "Grilles d'aération", 16, "end", "#333")

    # Cuve et boîtier
    c = CUVE
    s.rect(Yi(c["y0"]), Z(c["z1"]), c["y1"] - c["y0"], c["z1"] - c["z0"], C_PVC, "#eef1f3", 2)
    s.rect(Yi(c["y0"] + 5), Z(c["z0"] + 5 + EAU_MAX), c["y1"] - c["y0"] - 10, EAU_MAX, "none", C_EAU_F, 0)
    s.text(Yi(185), Z(c["z1"]) + 26, "Cuve", 20, "middle", C_PVC, True)

    # Étagères à x = côté droit (coupe au niveau de la sortie) : on dessine le dessus côté gauche
    for nom, zg in ETAGERES.items():
        s.rect(Yi(JEU_AVANT), Z(zg), ETAGERE_P, T, C_BOIS, C_BOIS_F)
    for nom, niv in NIVEAUX.items():
        d = niv["d"]
        ys = Y_TUBES_A if nom != "B" else Y_TUBES_B
        for (lab, pos, pot), yc in zip(niv["tubes"], ys):
            s.circle(Yi(yc), Z(niv["z"] + d / 2), d / 2, C_PVC, C_PVC_F, 2)
            s.rect(Yi(yc - pot / 2), Z(niv["z"] + d + 8), pot, 8 + d * 0.6, "#555", "#fff", 1, 'stroke-dasharray="4 3"')
            hp = 170 if nom != "B" else 260
            s.add(f'<ellipse cx="{Yi(yc):.1f}" cy="{Z(niv["z"] + d + 8 + hp / 2):.1f}" rx="{48 if nom != "B" else 75}" '
                  f'ry="{hp / 2:.1f}" fill="#c8e6c9" stroke="{C_PLANTE}" stroke-width="1.2" opacity="0.8"/>')
        for yc in ys:
            s.text(Yi(yc), Z(niv["z"] + d / 2) + 6, f"Ø{d}", 15, "middle", C_PVC)
    for (z0, z1) in (LED_A1, LED_A2, LED_B):
        s.rect(Yi(JEU_AVANT + 15), Z(z1), ETAGERE_P - 30, z1 - z0, C_LED, C_LED_F, 1.5)
    s.rect(Yi(180 - VENTILO / 2), Z(Z_INT_HAUT), VENTILO, 25, "#333", "#cfd8dc", 1.5)

    # Flux d'air
    s.polyline([(Y(T) + 18, Z(300)), (Y(T) + 18, Z(1950)), (Yi(180), Z(2090)), (Yi(180), Z(H) - 50)],
               "#00897b", 3, 'stroke-dasharray="14 8" marker-end="url(#fl)"')
    s.text(Y(T) + 28, Z(1980), "air", 18, color="#00897b", bold=True)
    # Colonne et retour (derrière)
    s.line(Yi(COLONNE_Y), Z(CUVE["z1"]), Yi(COLONNE_Y), Z(Z_S3 + 60), C_EAU, 4, 'opacity="0.5"')
    s.line(Yi(RETOUR_Y), Z(Z_S3 + 20), Yi(RETOUR_Y), Z(Z_S1 - T - 40), C_PVC, 8, 'opacity="0.35"')
    s.text(Yi(ID) + 30, Z(Z_S2 + 300), "colonne PE Ø20 et retour Ø40", 15, color=C_PVC)
    s.text(Yi(ID) + 30, Z(Z_S2 + 278), "dans le coin arrière (gauche / droite)", 15, color=C_PVC)

    # Cotes
    s.cote_h(Y(0), Y(D), Z(0) + 70, Z(0), f"{D} (≤ 400)", dessous=True)
    s.cote_h(Y(T), Y(T + ID), Z(0) + 130, Z(PIEDS + T), f"{ID} (côtés)", dessous=True)
    s.cote_h(Yi(0), Yi(JEU_AVANT), Z(Z_S1 - T) + 70, Z(Z_S1 - T), f"{JEU_AVANT}", 16, dessous=True)
    s.cote_h(Yi(JEU_AVANT), Yi(ID), Z(Z_S1 - T) + 70, Z(Z_S1 - T), f"Étagère {ETAGERE_P}", 16, dessous=True)
    for nom, niv in NIVEAUX.items():
        if nom == "A2":
            continue  # identique à A1
        ys = Y_TUBES_A if nom != "B" else Y_TUBES_B
        zc = niv["z"] - T - 25
        prev = 0
        for yc in ys:
            s.cote_h(Yi(prev), Yi(yc), Z(zc), None, f"{yc - prev}", 14, dessous=True)
            prev = yc
    s.cote_v(Z(0), Z(H), Y(0) - 260, Y(0), "2150")

    s.cartouche("Coupe verticale près du côté droit. Axes des tubes cotés depuis le bord avant des côtés (A2 = A1).",
                ["Air (vert) : grilles de la porte basse → jeu avant de 40 mm le long des étagères → ventilateurs en haut.",
                 "Les portes se ferment devant les côtés (pose en applique). Prévoir des poignées encastrées",
                 "ou un système « push » : l'armoire fait 395 mm, il reste 5 mm sous la limite de 400 mm."])
    s.save("02-coupe-laterale.svg")


# ═════════════════════════════════════════════════════════════════════════════
# 3. Vues de dessus des trois niveaux (trous, quinconce, colonne, collecteur)
# ═════════════════════════════════════════════════════════════════════════════
def vues_dessus():
    s = Svg(1150, 3 * 470 + 300, "1:5", "Vues de dessus des niveaux")
    for k, (nom, niv) in enumerate(NIVEAUX.items()):
        OX, OY = 170, 80 + k * 470
        Xi = lambda x: OX + x
        Yi = lambda y: OY + y
        s.text(OX - 150, OY - 45, f"Niveau {nom} · tubes Ø{niv['d']} · longueur {TUBE_L}", 22, bold=True)
        s.rect(Xi(0), Yi(0), IW, ID, "#999", "#fafafa", 1)
        s.rect(Xi(1), Yi(JEU_AVANT), ETAGERE_L, ETAGERE_P, C_BOIS, C_BOIS_F, 1.5)
        # encoches
        s.rect(Xi(0), Yi(340), 25, 25, C_BOIS, "#fff", 1)
        s.rect(Xi(778), Yi(323), 42, 42, C_BOIS, "#fff", 1)
        s.rect(Xi(390), Yi(350), 40, 15, C_BOIS, "#fff", 1)
        ys = Y_TUBES_A if nom != "B" else Y_TUBES_B
        d = niv["d"]
        for (lab, pos, pot), yc in zip(niv["tubes"], ys):
            s.rect(Xi(TUBE_X0), Yi(yc - d / 2), TUBE_L, d, C_PVC, C_PVC_F, 1.8)
            s.rect(Xi(TUBE_X0 - BOUCHON), Yi(yc - d / 2 - 3), BOUCHON, d + 6, C_PVC, "#b0bec5", 1)
            s.rect(Xi(TUBE_X0 + TUBE_L), Yi(yc - d / 2 - 3), BOUCHON, d + 6, C_PVC, "#b0bec5", 1)
            for p in pos:
                s.circle(Xi(TUBE_X0 + p), Yi(yc), (pot + 1) / 2, "#333", "#fff", 1.2)
            s.text(Xi(TUBE_X0 + TUBE_L / 2), Yi(yc) + d / 2 + 2 - 4, "", 1)
            s.text(Xi(TUBE_X0 + TUBE_L + 30), Yi(yc) - 8, "", 1)
            s.text(Xi(-12), Yi(yc) + 6, f"{lab} ({len(pos)})", 15, "end", C_PLANTE, True)
            # sortie vers collecteur
            s.line(Xi(TUBE_X0 + TUBE_L + BOUCHON), Yi(yc), Xi(RETOUR_X - 20), Yi(yc), C_PVC, 5)
            # alimentation depuis la nourrice
            s.line(Xi(COLONNE_X), Yi(yc), Xi(TUBE_X0 - BOUCHON), Yi(yc), C_EAU, 3)
            s.circle(Xi(COLONNE_X + 3), Yi(yc), 5, C_EAU, "#fff", 1.5)
        # premières cotes de trous (premier tube)
        lab, pos, pot = niv["tubes"][0]
        prev = 0
        for p in pos:
            s.cote_h(Xi(TUBE_X0 + prev), Xi(TUBE_X0 + p), Yi(-6), None, f"{p - prev:g}", 14)
            prev = p
        if len(niv["tubes"]) > 1:
            lab2, pos2, _ = niv["tubes"][1]
            if pos2 != pos:
                prev = 0
                for p in pos2:
                    s.cote_h(Xi(TUBE_X0 + prev), Xi(TUBE_X0 + p), Yi(ID + 22), None, f"{p - prev:g}", 14, dessous=True)
                    prev = p
        # nourrice, collecteur, colonne, retour
        s.line(Xi(COLONNE_X), Yi(ys[0] - 15), Xi(COLONNE_X), Yi(COLONNE_Y), C_EAU, 5)
        s.circle(Xi(COLONNE_X), Yi(COLONNE_Y), 10, C_EAU, C_EAU_F, 2)
        s.rect(Xi(RETOUR_X - 20), Yi(COLLECTEUR_Y[0]), 40, COLLECTEUR_Y[1] - COLLECTEUR_Y[0], C_PVC, C_PVC_F, 1.8)
        s.circle(Xi(RETOUR_X), Yi(RETOUR_Y), 20, C_PVC, "#90a4ae", 2)
        s.text(Xi(IW) + 12, Yi(COLLECTEUR_Y[0] + 20), "Collecteur Ø40", 14, color=C_PVC)
        s.text(Xi(IW) + 12, Yi(RETOUR_Y + 5), "Descente Ø40", 14, color=C_PVC)
        s.text(Xi(IW) + 12, Yi(150), "Sortie Ø25 → Ø32", 14, color=C_PVC)
        s.text(Xi(COLONNE_X + 30), Yi(ID - 2), "Nourrice PE Ø16 + vannes", 14, color=C_EAU)
        s.text(Xi(410), Yi(ID - 2), "passage câbles", 12, "middle", C_BOIS)
        s.text(Xi(IW / 2), Yi(JEU_AVANT) - 6, "AVANT (jeu 40 mm pour l'air)", 14, "middle", "#00897b")
        if nom == "A1":
            s.cote_h(Xi(0), Xi(TUBE_X0), Yi(ID + 22), None, f"{TUBE_X0}", 14, dessous=True)
        if k == 0:
            prev = 0
            for yc in ys:
                s.cote_v(Yi(prev), Yi(yc), Xi(IW) + 220, None, f"{yc - prev}", 14, droite=True)
                prev = yc
    s.cartouche("Vue de dessus : l'avant (portes) est en haut de chaque vue. Trous de pots Ø51 (pots 2\") et Ø76 (pots 3\").",
                [f"Tubes : {TUBE_L} mm entre bouchons, posés à plat sur l'étagère inclinée. Trous cotés depuis l'extrémité côté entrée.",
                 "Salades en quinconce entre tubes voisins. Pois : 2 à 3 graines par pot."])
    s.save("03-vues-de-dessus.svg", impression=5)


# ═════════════════════════════════════════════════════════════════════════════
# 4. Plan de débit des panneaux
# ═════════════════════════════════════════════════════════════════════════════
PIECES = [  # nom, longueur, largeur, quantité
    ("Côté", H - PIEDS, ID, 2),
    ("Dos", H - PIEDS, W, 1),
    ("Dessus / fond", IW, ID, 2),
    ("Étagère S1–S3", ETAGERE_L, ETAGERE_P, 3),
    ("Porte haute", PORTE_HAUT[1] - PORTE_HAUT[0], (W - 3) / 2, 2),
    ("Porte basse", W, PORTE_BAS[1] - PORTE_BAS[0], 1),
]

def debit():
    PL, PW, K = 2440, 1220, 3  # panneau, trait de scie
    s = Svg(2 * PL + 300, 2 * PW + 700, "1:20", "Plan de débit · contreplaqué 15 mm")
    # Disposition manuelle (guillotine), coordonnées dans le panneau
    LH = H - PIEDS
    plans = [
        ("Panneau 1", [("Dos", 0, 0, LH, W), ("Côté", 0, W + K, LH, ID)]),
        ("Panneau 2", [("Côté", 0, 0, LH, ID),
                       ("Porte haute", 0, ID + K, 1642, 423.5), ("Porte haute", 0, ID + K + 423.5 + K, 1642, 423.5),
                       ("Porte basse", 1642 + K, ID + K, 475, 850)]),
        ("Panneau 3", [("Dessus", 0, 0, IW, ID), ("Fond", 0, ID + K, IW, ID),
                       ("Étagère S1", IW + K, 0, ETAGERE_L, ETAGERE_P), ("Étagère S2", IW + K, ETAGERE_P + K, ETAGERE_L, ETAGERE_P),
                       ("Étagère S3", IW + K, 2 * (ETAGERE_P + K), ETAGERE_L, ETAGERE_P)]),
    ]
    pos = [(80, 80), (PL + 220, 80), (80, PW + 260)]
    for (titre, pieces), (ox, oy) in zip(plans, pos):
        s.text(ox, oy - 20, f"{titre} · {PL} × {PW}", 40, bold=True)
        s.rect(ox, oy, PL, PW, "#666", "#f5f5f5", 3)
        for nom, x, y, l, w in pieces:
            assert x + l <= PL + 0.1 and y + w <= PW + 0.1, (titre, nom)
            s.rect(ox + x, oy + y, l, w, C_BOIS, C_BOIS_F, 3)
            s.text(ox + x + l / 2, oy + y + w / 2 - 6, nom, 42, "middle", "#5d3a14", True)
            s.text(ox + x + l / 2, oy + y + w / 2 + 44, f"{l:g} × {w:g}", 36, "middle", "#5d3a14")
    # Liste
    ox, oy = PL + 220, PW + 260
    s.text(ox, oy + 10, "Liste de débit (mm)", 44, bold=True)
    for i, (nom, l, w, q) in enumerate(PIECES):
        s.text(ox, oy + 80 + i * 60, f"{q} × {nom} : {l:g} × {w:g}", 38)
    s.text(ox, oy + 80 + len(PIECES) * 60 + 20, "Fil du bois dans la longueur. Trait de scie compté : 3 mm.", 32, color="#333")
    s.text(ox, oy + 80 + len(PIECES) * 60 + 70, "Si le magasin vend du 2500 × 1250, la disposition reste valable.", 32, color="#333")
    s.cartouche("Débit sur 3 panneaux 2440 × 1220 (format le plus courant). Faire couper en magasin si possible.",
                ["Le panneau 3 n'est utilisé qu'à moitié : un demi-panneau (1220 × 1220 ou 1250 × 1250) suffit.",
                 "Tasseaux d'appui (22 × 44) : 6 × 325 mm, achetés à part."], k=2.2)
    s.save("04-plan-de-debit.svg", impression=20)


# ═════════════════════════════════════════════════════════════════════════════
# 5. Schéma hydraulique
# ═════════════════════════════════════════════════════════════════════════════
def hydraulique():
    s = Svg(1400, 1250, "sans échelle", "Schéma hydraulique")
    def bloc(x, y, w, h, t, c=C_PVC, f=C_PVC_F, size=20):
        s.rect(x, y, w, h, c, f, 2, 'rx="8"')
        for i, ligne in enumerate(t.split("\n")):
            s.text(x + w / 2, y + h / 2 + 7 + (i - (t.count("\n")) / 2) * 24, ligne, size, "middle", "#000")
    # Cuve et pompe
    s.rect(420, 900, 560, 160, C_PVC, C_PVC_F, 2, 'rx="8"')
    s.text(950, 960, "Cuve ≈ 30 L (utile ≈ 18 L)", 19, "end")
    s.text(950, 990, "sonar · DS18B20 · sonde EC", 17, "end", "#333")
    s.rect(470, 980, 150, 60, "#263238", "#90a4ae", 2, 'rx="8"')
    s.text(545, 1017, "Pompe", 20, "middle", "#000")
    # Colonne
    s.line(545, 980, 545, 870, C_EAU, 6)
    s.line(545, 870, 160, 870, C_EAU, 6)
    s.line(545, 870, 760, 870, C_EAU, 4)
    s.circle(700, 870, 14, C_EAU, "#fff", 2)
    s.text(700, 850, "Vanne by-pass (aération / réglage)", 17, "middle", C_EAU)
    s.line(760, 870, 760, 910, C_EAU, 4, 'marker-end="url(#fl)"')
    s.line(160, 870, 160, 140, C_EAU, 8)
    s.text(140, 520, "Colonne PE Ø20", 19, "middle", C_EAU, rot=-90)
    ys = {"B": 160, "A2": 400, "A1": 640}
    for nom, niv in NIVEAUX.items():
        y = ys[nom]
        n = len(niv["tubes"])
        s.line(160, y + 20, 230, y + 20, C_EAU, 5)
        s.line(230, y + 20 - 0, 230, y + 20 + (n - 1) * 55, C_EAU, 5)
        for i, (lab, pos, pot) in enumerate(niv["tubes"]):
            yy = y + 20 + i * 55
            s.circle(280, yy, 12, C_EAU, "#fff", 2)
            s.line(230, yy, 268, yy, C_EAU, 4)
            s.line(292, yy, 340, yy, C_EAU, 4, 'marker-end="url(#fl)"')
            s.rect(345, yy - 18, 520, 36, C_PVC, C_PVC_F, 2)
            s.text(605, yy + 7, f"Tube {nom}-{i + 1} Ø{niv['d']} · {lab} ({len(pos)})", 17, "middle")
            s.line(865, yy, 1000, yy, C_PVC, 6)
        s.line(1000, y + 20, 1000, y + 20 + (n - 1) * 55, C_PVC, 10)
        s.line(1000, y + 20 + (n - 1) * 55, 1100, y + 20 + (n - 1) * 55, C_PVC, 8)
        s.text(1010, y + 6, "collecteur", 15, color=C_PVC)
        s.text(160 + 8, y + 10, f"niveau {nom}", 16, color=C_EAU)
    s.line(1100, 140, 1100, 830, C_PVC, 10)
    s.line(1100, 830, 900, 920, C_PVC, 10, 'marker-end="url(#fl)"')
    s.text(1125, 480, "Descente PVC Ø40 (gravité)", 19, "middle", C_PVC, rot=90)
    s.rect(880, 880, 50, 22, C_ELEC, "#fff", 1.5)
    s.text(905, 870, "Capteur retour", 15, "middle", C_ELEC)
    s.text(280, 120, "vannes 16 mm : équilibrer ≈ 1 L/min (A) et 1,5–2 L/min (B)", 17, "start", C_EAU)
    s.cartouche("Débit total visé ≈ 9,5 L/min (≈ 570 L/h) pour une hauteur manométrique ≈ 1,8 m.",
                ["Pompe : 1500 à 2500 L/h, Hmax ≥ 3 m. L'excédent retourne à la cuve par le by-pass et l'oxygène.",
                 "Toute l'eau qui sort des tubes redescend par gravité : aucune vanne sur le retour."])
    s.save("05-schema-hydraulique.svg", impression=5)


# ═════════════════════════════════════════════════════════════════════════════
# 6. Schéma électrique
# ═════════════════════════════════════════════════════════════════════════════
def electrique():
    s = Svg(1700, 1400, "sans échelle", "Schéma électrique")
    def bloc(x, y, w, h, titre, lignes=(), c=C_ELEC, f="#fdecea"):
        s.rect(x, y, w, h, c, f, 2, 'rx="8"')
        s.text(x + w / 2, y + 30, titre, 21, "middle", "#000", True)
        for i, l in enumerate(lignes):
            s.text(x + 14, y + 60 + i * 24, l, 16)
    bloc(60, 60, 300, 140, "Secteur 230 V", ["Prise protégée différentiel 30 mA", "Fusible 5 A en tête", "Bornier de répartition"],
         "#000", "#eee")
    bloc(60, 300, 300, 120, "Alim. 5 V 3 A", ["→ 2 ESP32 (VIN 5 V)", "→ capteurs 5 V, relais JD-VCC"], C_ELEC, "#fff")
    bloc(60, 470, 300, 100, "Alim. 12 V 2 A", ["→ ventilateurs (via relais 4)"], C_ELEC, "#fff")
    bloc(470, 300, 360, 380, "Module Capteur (ESP32)", [
        "GPIO 4   DS18B20 eau (+4,7 kΩ)", "GPIO 34  Sonde EC (TDS)", "GPIO 5/18 Sonar Trig/Echo (div. 5→3,3 V)",
        "GPIO 35  Présence eau (retour)", "GPIO 21/22 SHT31 SDA/SCL (air)", "GPIO 39  Détecteur de fuite (DO)",
        "GPIO 16/17 CAN RX/TX", "         → SN65HVD230", "Programme : PlatformIO-Capteur-Armoire"])
    bloc(470, 760, 360, 300, "Module Gateway (ESP32)", [
        "GPIO 16/17 CAN RX/TX → SN65HVD230", "GPIO 32  Relais 1 : pompe", "GPIO 33  Relais 2 : LED zone A",
        "GPIO 25  Relais 3 : LED zone B", "GPIO 26  Relais 4 : ventilation", "Wi-Fi → MQTT (armoire1/…)",
        "Programme : PlatformIO-Gateway-Armoire"])
    s.line(650, 680, 650, 760, "#6a1b9a", 5)
    s.text(665, 725, "Bus CAN 500 kbit/s (paire torsadée, 120 Ω aux 2 extrémités)", 16, color="#6a1b9a")
    bloc(960, 760, 330, 300, "Module 4 relais 5 V", ["Optocoupleurs, actifs à l'état bas", "VCC 3,3 V (ESP32), JD-VCC 5 V",
                                                       "Contacts 10 A / 250 V", "", "R1 → pompe 230 V",
                                                       "R2 → drivers LED A1 + A2", "R3 → driver LED B", "R4 → +12 V ventilateurs"],
         "#000", "#fff")
    s.line(830, 900, 960, 900, C_ELEC, 3, 'marker-end="url(#fl)"')
    for i, (nom, y) in enumerate([("Pompe 230 V ≈ 30 W", 120), ("Driver LED A (2 × 40 W)", 260),
                                  ("Driver LED B (65–80 W)", 400), ("Ventilateurs 2 × 12 V", 540)]):
        bloc(1380, y, 280, 90, nom, [], "#000", "#fffde7" if "LED" in nom else "#fff")
        xb = 1310 + i * 18
        s.polyline([(1290, 840 + i * 50), (xb, 840 + i * 50), (xb, y + 45), (1380, y + 45)], "#000", 2.5)
        s.text(1296, 834 + i * 50, f"R{i + 1}", 13)
    s.polyline([(360, 130), (1340, 130)], "#000", 2.5, 'stroke-dasharray="10 6"')
    s.text(900, 120, "Phase 230 V vers les contacts des relais 1 à 3 (neutre et terre directs vers les appareils)", 16, "middle")
    s.line(360, 360, 470, 360, C_ELEC, 3)
    s.polyline([(360, 360), (420, 360), (420, 820), (470, 820)], C_ELEC, 3)
    s.polyline([(360, 520), (440, 520), (440, 1110), (1180, 1110), (1180, 1060)], C_ELEC, 3)
    s.text(800, 1135, "+12 V → contact R4", 16, "middle", C_ELEC)
    s.line(210, 200, 210, 300, "#000", 2.5)
    s.line(210, 420, 210, 470, "#000", 2.5)
    s.cartouche("Basse tension dans le boîtier IP65. Le 230 V reste dans des borniers fermés, séparé du 5/12 V.",
                ["Câblage 230 V à faire réaliser ou contrôler par une personne qualifiée. GND communs entre ESP32, capteurs et relais.",
                 "Mêmes broches que HydroponX pour le CAN, les capteurs d'eau et les relais 1–2."])
    s.save("06-schema-electrique.svg", impression=5)


# ═════════════════════════════════════════════════════════════════════════════
# 7. Détails
# ═════════════════════════════════════════════════════════════════════════════
def details():
    s = Svg(1500, 1200, "sans échelle", "Détails")
    # A. Appui d'étagère sur tasseaux (pente)
    ox, oy = 80, 120
    s.text(ox, oy - 40, "A · Appui des étagères (vue de face)", 26, bold=True)
    s.rect(ox, oy, 15, 300, C_BOIS, "url(#hach)")
    s.rect(ox + 15, oy + 140, 22, 44, C_BOIS, C_BOIS_F)
    s.rect(ox + 15, oy + 125, 300, 15, C_BOIS, C_BOIS_F)
    s.text(ox + 60, oy + 210, "Tasseau 22 × 44 × 325", 18)
    s.text(ox + 60, oy + 235, "vissé (3 vis 4 × 40) + collé", 18)
    s.text(ox + 120, oy + 115, "Étagère 15 mm", 18)
    ox2 = 600
    s.rect(ox2 + 300, oy, 15, 300, C_BOIS, "url(#hach)")
    s.rect(ox2 + 278, oy + 156, 22, 44, C_BOIS, C_BOIS_F)
    s.rect(ox2, oy + 141, 300, 15, C_BOIS, C_BOIS_F)
    s.cote_v(oy + 140, oy + 156, ox2 + 360, None, "16", 18, droite=True)
    s.text(ox2, oy + 240, "Côté droit : tasseau 16 mm plus bas", 18)
    s.text(ox2, oy + 265, "→ pente ≈ 2 % vers la sortie", 18)
    s.line(ox + 315, oy + 125, ox2, oy + 141, "#999", 1, 'stroke-dasharray="6 6"')

    # B. Bouchon d'entrée et de sortie
    ox, oy = 80, 560
    s.text(ox, oy - 40, "B · Extrémités d'un tube (coupe longitudinale)", 26, bold=True)
    s.rect(ox + 100, oy + 60, 500, 80, C_PVC, C_PVC_F, 2)
    s.rect(ox + 80, oy + 55, 20, 90, C_PVC, "#b0bec5", 2)
    s.rect(ox + 600, oy + 55, 20, 90, C_PVC, "#b0bec5", 2)
    s.line(ox + 100, oy + 136, ox + 600, oy + 136, C_EAU, 4)
    s.line(ox + 20, oy + 75, ox + 80, oy + 75, C_EAU, 5, 'marker-end="url(#fl)"')
    s.text(ox + 10, oy + 20, "Entrée PE 16 (raccord cannelé + joint)", 17)
    s.rect(ox + 620, oy + 126, 70, 14, C_PVC, C_PVC_F, 1.5)
    s.text(ox + 620, oy + 175, "Sortie au ras du fond : trou Ø25 dans le bouchon,", 17)
    s.text(ox + 620, oy + 198, "raccord passe-paroi Ø25 → manchon Ø32 vers collecteur", 17)
    s.rect(ox + 250, oy + 40, 51, 30, "#333", "#fff", 1.5, 'stroke-dasharray="4 3"')
    s.text(ox + 275, oy + 30, "pot Ø51", 16, "middle")
    s.text(ox + 350, oy + 175, "film d'eau 2–5 mm", 17, "middle", C_EAU)

    # C. Pièges et sécurité
    ox, oy = 80, 860
    s.text(ox, oy - 20, "C · Points de vigilance", 26, bold=True)
    notes = [
        "1. Fixer l'armoire au mur (équerre anti-basculement en haut) : 2,15 m de haut pour 0,4 m de profondeur.",
        "2. Bac de rétention (ou feuille PVC relevée de 30 mm) au fond, détecteur de fuite au point bas.",
        "3. Peindre l'intérieur en blanc mat lessivable (ou film réfléchissant) et vernir les chants des étagères.",
        "4. Joint mousse EPDM sur les portes : la pièce est sombre, il s'agit surtout de limiter l'humidité.",
        "5. Câbles basse tension par l'encoche centrale arrière ; aucun bornier 230 V au-dessus de l'eau.",
    ]
    for i, n in enumerate(notes):
        s.text(ox, oy + 30 + i * 30, n, 19)
    s.cartouche("Détails de construction (dessins de principe, proportions approximatives).", [], k=0.9)
    s.save("07-details.svg", impression=2)


if __name__ == "__main__":
    vue_face()
    coupe_laterale()
    vues_dessus()
    debit()
    hydraulique()
    electrique()
    details()
