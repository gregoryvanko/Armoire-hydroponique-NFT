// ─────────────────────────────────────────────────────────────────────────────
// Barrage amovible rigide, tout en PETG, introduit par un trou de panier
// (tubes NFT Ø100)
// ─────────────────────────────────────────────────────────────────────────────
// Deux pièces, toutes deux en PETG :
//   1. « barrage » : UNE seule pièce rigide. Segment de disque (moins d'un
//      demi-disque), un peu plus petit que l'intérieur du tube (jeu radial
//      « jeu »). On le passe par le trou de panier Ø51 sur la tranche, corde
//      verticale, puis on le fait pivoter dans le tube (voir piece="manoeuvre").
//      Un bossage à trou carré, sous la crête et sur une seule face, reçoit la tige.
//   2. « tige » : tige carrée + collerette qui se centre dans le trou + chapeau
//      qui ferme le trou. Elle sert à tourner le barrage en travers du tube, le
//      tient droit et sert à le retirer. Elle ne fait pas partie du barrage :
//      une tige fixe empêcherait le pivot (voir README).
//
// Le barrage se pose dans le DERNIER trou de panier, côté sortie.
// Toutes les cotes en mm. Les cotes du tube N'ONT PAS ÉTÉ MESURÉES.
// La manœuvre a été vérifiée par calcul (verif_manoeuvre.py) pour ces valeurs.
// ─────────────────────────────────────────────────────────────────────────────

/* [Pièce à générer] */
piece = "barrage";          // [barrage, tige, ensemble, manoeuvre]

/* [Tube (à mesurer !)] */
d_ext_tube  = 100;          // diamètre extérieur du tube
paroi_tube  = 3.0;          // épaisseur de paroi (2,2 à 3,2 selon la série)
jeu         = 0.4;          // le barrage est plus petit que l'intérieur du tube de cette valeur (au rayon)

/* [Barrage] */
hauteur_lame = 40;          // hauteur de la crête au-dessus du fond intérieur (barrage posé au fond)
epaisseur    = 3;           // épaisseur de la plaque
bossage_l    = 14;          // largeur du bossage (le long de la crête)
bossage_h    = 14;          // hauteur du bossage (sous la crête)
bossage_e    = 10;          // épaisseur totale au bossage (plaque comprise)
carre        = 6.0;         // côté de la tige carrée
jeu_carre    = 0.3;         // jeu tige / bossage (PETG sur PETG : glissant)
prof_carre   = 10;          // profondeur du trou carré
jeu_bas      = 2;           // la tige s'arrête 2 mm avant le fond du trou : le barrage repose sur le tube, pas sur la tige

/* [Tige et chapeau] */
d_trou       = 51;          // trou de panier
collerette_h = 3;           // dans l'épaisseur de la paroi
chapeau_d    = 60;
chapeau_h    = 2.4;

$fn = 180;

R_int  = (d_ext_tube - 2 * paroi_tube) / 2;
R_seg  = R_int - jeu;
// repère du barrage : centre de son cercle en (0,0), crête en y = vc, arc vers le bas
y_crete = -R_seg + hauteur_lame;    // crête, dans le repère centré sur le cercle du barrage
corde  = 2 * sqrt(R_seg * R_seg - y_crete * y_crete);
// barrage posé au fond : crête à (hauteur_lame - R_int) du centre du tube
z_crete_tube = -R_int + hauteur_lame;
L_tige = (d_ext_tube / 2) - (z_crete_tube - prof_carre + jeu_bas);

module segment2d() {
    intersection() {
        circle(r = R_seg);
        translate([-R_seg - 1, -R_seg - 1]) square([2 * R_seg + 2, (y_crete + R_seg + 1)]);
    }
}

// Barrage imprimé à plat : X = le long de la crête, Y = vertical dans le tube, Z = épaisseur
module barrage() {
    difference() {
        union() {
            linear_extrude(epaisseur) segment2d();
            // bossage sous la crête, sur la face du dessus (impression sans support)
            translate([-bossage_l / 2, y_crete - bossage_h, 0]) cube([bossage_l, bossage_h, bossage_e]);
        }
        // trou carré pour la tige, ouvert sur la crête (axe Y = vertical dans le tube)
        translate([-(carre + jeu_carre) / 2, y_crete - prof_carre, (bossage_e - carre - jeu_carre) / 2])
            cube([carre + jeu_carre, prof_carre + 1, carre + jeu_carre]);
        // repère gravé : hauteur de lame
        translate([0, y_crete - bossage_h - 13, epaisseur - 0.6])
            linear_extrude(1) text(str(hauteur_lame), size = 8, halign = "center",
                                   font = "Liberation Sans:style=Bold");
    }
}

// Tige imprimée debout, chapeau sur le plateau
module tige() {
    s = carre;
    difference() {
        union() {
            cylinder(d = chapeau_d, h = chapeau_h);
            translate([0, 0, chapeau_h]) cylinder(d = d_trou - 1.5, h = collerette_h);
            translate([-s / 2, -s / 2, chapeau_h]) cube([s, s, L_tige]);
        }
        // trait gravé sous le chapeau (face visible une fois posé) : parallèle au barrage
        translate([-1, -chapeau_d / 2 + 4, -0.01]) cube([2, chapeau_d - 8, 0.8]);
    }
}

// --- vues d'assemblage ------------------------------------------------------
module tube_coupe(l = 150) {
    %rotate([0, 90, 0]) difference() {
        cylinder(r = d_ext_tube / 2, h = l, center = true);
        cylinder(r = R_int, h = l + 2, center = true);
        rotate([0, -90, 0]) cylinder(d = d_trou, h = d_ext_tube);
    }
}
// barrage placé dans le repère du tube (X = axe du tube, Y = travers, Z = vertical)
// pose « finale » : en travers, posé au fond
module barrage_en_travers() {
    translate([-bossage_e / 2, 0, -jeu]) rotate([90, 0, 90]) barrage();   // posé au fond
}
module ensemble() {
    color("SteelBlue") barrage_en_travers();
    color("LightGray") translate([0, 0, d_ext_tube / 2 + chapeau_h]) rotate([180, 0, 0]) tige();
    tube_coupe();
}
// les 4 temps de la pose, côte à côte (un tronçon de tube par temps)
module manoeuvre() {
    pas = 190;
    // 1. sur la tranche, corde verticale, dans l'axe du tube, à moitié dans le trou
    translate([0, 0, 0]) {
        tube_coupe();
        color("SteelBlue") translate([-(R_seg - y_crete) / 2, 0, 35]) rotate([90, 0, 0]) rotate([0, 0, 90])
            translate([0, 0, -epaisseur / 2]) barrage();
    }
    // 2. entré dans le tube, toujours corde verticale
    translate([pas, 0, 0]) {
        tube_coupe();
        color("SteelBlue") rotate([90, 0, 0]) rotate([0, 0, 90]) translate([0, 0, -epaisseur / 2]) barrage();
    }
    // 3. pivoté d'un quart de tour dans le plan du tube : arc au fond, crête horizontale
    translate([2 * pas, 0, 0]) {
        tube_coupe();
        color("SteelBlue") rotate([90, 0, 0]) translate([0, 0, -epaisseur / 2]) barrage();
    }
    // 4. tige plantée, quart de tour : barrage en travers
    translate([3 * pas, 0, 0]) ensemble();
}

if (piece == "barrage") barrage();
else if (piece == "tige") tige();
else if (piece == "manoeuvre") manoeuvre();
else ensemble();

echo(str("Rayon du barrage : ", R_seg, " mm, corde : ", corde, " mm"));
echo(str("Longueur de tige : ", L_tige, " mm"));
