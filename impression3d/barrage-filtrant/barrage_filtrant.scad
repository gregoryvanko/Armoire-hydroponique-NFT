// ─────────────────────────────────────────────────────────────────────────────
// Barrage filtrant amovible pour les tubes NFT Ø100 de l'armoire hydroponique
// ─────────────────────────────────────────────────────────────────────────────
// Disque glissé dans le manchon de sortie Ø100, entre le bout du tube et la
// bague de réduction 40×100 décentrée. Il retient une lame d'eau dans le tube
// pendant 1 à 2 semaines après le repiquage (racines courtes), puis on le retire.
//
//   - partie basse pleine  : le barrage (hauteur de lame réglable) ;
//   - partie haute ajourée : grille qui laisse passer l'eau mais retient
//     racines et débris ;
//   - encoche de trop-plein en haut, sans grille : si la grille se bouche,
//     l'eau passe quand même avant de déborder à l'entrée du tube ;
//   - couronne pleine : serrée entre le bout du tube et le fond du manchon ;
//   - languette de préhension côté amont, repère « HAUT ».
//
// Impression : à plat, face marquée vers le haut, PETG, sans support.
// Toutes les cotes en mm. Les cotes du manchon et du tube N'ONT PAS ÉTÉ
// MESURÉES : imprimer d'abord l'anneau de test (piece = "test").
// ─────────────────────────────────────────────────────────────────────────────

/* [Pièce à générer] */
piece = "barrage";          // [barrage, joint, test]

/* [Tube et manchon (à mesurer !)] */
d_manchon   = 100.3;        // diamètre intérieur de l'emboîture du manchon
jeu         = 0.6;          // jeu diamétral (glissant sans forcer)
paroi_tube  = 3.0;          // épaisseur de paroi du tube Ø100 (2,2 à 3,2 selon série)

/* [Barrage] */
hauteur_lame = 45;          // hauteur d'eau retenue au-dessus du fond intérieur du tube
epaisseur    = 3;           // épaisseur du disque

/* [Grille filtrante] */
fente        = 2.5;         // largeur des fentes (retient racines et billes d'argile)
nervure      = 1.6;         // largeur des barreaux (≥ 4 largeurs de buse 0,4)
marge_grille = 2.5;         // bande pleine entre la crête et la grille

/* [Trop-plein] */
tp_largeur   = 30;          // largeur de l'encoche de trop-plein, en haut
tp_hauteur   = 10;          // hauteur de l'encoche

/* [Languette] */
lang_largeur = 22;
lang_hauteur = 10;          // saillie côté amont (dans le tube)
lang_ep      = 2.4;

/* [Joint TPU optionnel] */
joint_ep     = 1.2;         // épaisseur du joint plat (TPU 95A)

$fn = 160;

D   = d_manchon - jeu;              // diamètre extérieur du disque
R   = D / 2;
Ri  = (d_manchon - 2 * paroi_tube) / 2 - 0.5;   // rayon de la zone utile (≈ intérieur du tube)
y_fond  = -R + paroi_tube;          // fond intérieur du tube, repère disque centré
y_crete = y_fond + hauteur_lame;    // crête du barrage

module disque() { cylinder(r = R, h = epaisseur); }

// Zone ouverte au-dessus de la crête (dans le cercle intérieur du tube)
module zone_ouverte() {
    intersection() {
        translate([0, 0, -1]) cylinder(r = Ri, h = epaisseur + 2);
        translate([-R, y_crete, -1]) cube([D, R - y_crete + 1, epaisseur + 2]);
    }
}

// Fentes verticales de la grille
module fentes() {
    pas = fente + nervure;
    n = ceil(2 * Ri / pas) + 1;
    intersection() {
        offset_zone();
        for (i = [-n : n])
            translate([i * pas - fente / 2, -R, -1]) cube([fente, D, epaisseur + 2]);
    }
}

// Zone de grille = zone ouverte réduite d'une marge (bande pleine autour)
module offset_zone() {
    intersection() {
        translate([0, 0, -1]) cylinder(r = Ri - marge_grille, h = epaisseur + 2);
        translate([-R, y_crete + marge_grille, -1]) cube([D, R, epaisseur + 2]);
    }
}

// Barre horizontale de renfort au milieu de la grille
module renfort() {
    y_mid = (y_crete + marge_grille + Ri - tp_hauteur) / 2;
    translate([-R, y_mid - nervure / 2, 0]) cube([D, nervure, epaisseur]);
}

module trop_plein() {
    translate([-tp_largeur / 2, Ri - tp_hauteur, -1]) cube([tp_largeur, tp_hauteur, epaisseur + 2]);
}

module languette() {
    // côté amont = face z = epaisseur ; placée sous le trop-plein
    y0 = Ri - tp_hauteur - marge_grille - lang_ep;
    translate([-lang_largeur / 2, y0, epaisseur - 0.01])
        difference() {
            cube([lang_largeur, lang_ep, lang_hauteur]);
            translate([lang_largeur / 2, -1, lang_hauteur * 0.55])
                rotate([-90, 0, 0]) cylinder(r = 4, h = lang_ep + 2, $fn = 40);
        }
}

module marquages() {
    // gravés 0,6 mm sur la face amont (face du dessus à l'impression)
    y_txt = y_fond + hauteur_lame / 2 - 4;
    translate([0, y_txt, epaisseur - 0.6])
        linear_extrude(1) text(str("HAUT ↑  ", hauteur_lame, " mm"), size = 6, halign = "center",
                               font = "Liberation Sans:style=Bold");
}

module barrage() {
    difference() {
        disque();
        difference() {
            zone_ouverte();
            // on garde la grille : on retire seulement les fentes + le trop-plein
            translate([0, 0, -2]) cylinder(r = R + 1, h = epaisseur + 4);
        }
        fentes();
        trop_plein();
        marquages();
    }
    // le renfort ne doit pas fermer le trop-plein
    difference() {
        intersection() { renfort(); translate([0, 0, 0]) cylinder(r = Ri, h = epaisseur); }
        trop_plein();
    }
    languette();
}

// Joint plat : anneau à placer entre le disque et le bout du tube
module joint() {
    difference() {
        cylinder(r = R, h = joint_ep);
        translate([0, 0, -1]) cylinder(r = Ri, h = joint_ep + 2);
    }
}

// Anneau de test : vérifier le glissement dans le manchon avant d'imprimer le barrage
module test() {
    difference() {
        cylinder(r = R, h = 4);
        translate([0, 0, -1]) cylinder(r = R - 4, h = 6);
    }
    translate([0, -R + 6, 0]) linear_extrude(1.2)
        text(str("Ø", D), size = 5, halign = "center", font = "Liberation Sans:style=Bold");
}

if (piece == "barrage") barrage();
else if (piece == "joint") joint();
else if (piece == "test") test();
