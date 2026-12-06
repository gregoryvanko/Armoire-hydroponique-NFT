// ─────────────────────────────────────────────────────────────────────────────
// Barrage amovible introduit par un trou de panier (tubes NFT Ø100)
// ─────────────────────────────────────────────────────────────────────────────
// Deux pièces :
//   1. « barrage » : segment de disque (moins d'un demi-disque) en TPU 95A,
//      légèrement plus grand que l'intérieur du tube. Souple : on le plie en U
//      pour le passer par un trou de panier Ø51, il se déplie dans le tube et
//      son arc s'appuie contre la paroi (c'est ce serrage qui fait l'étanchéité).
//      Un bossage à trou carré au milieu de la crête reçoit la tige.
//   2. « tige » : tige carrée en PETG + collerette qui se centre dans le trou
//      de panier + chapeau qui ferme le trou. Elle tient le barrage droit et
//      en travers du tube, et sert à le retirer.
//
// Le barrage se pose dans le DERNIER trou de panier, côté sortie.
// Toutes les cotes en mm. Les cotes du tube N'ONT PAS ÉTÉ MESURÉES.
// ─────────────────────────────────────────────────────────────────────────────

/* [Pièce à générer] */
piece = "barrage";          // [barrage, tige, ensemble]

/* [Tube (à mesurer !)] */
d_ext_tube  = 100;          // diamètre extérieur du tube
paroi_tube  = 3.0;          // épaisseur de paroi (2,2 à 3,2 selon la série)
serrage     = 0.6;          // le barrage dépasse l'intérieur du tube de cette valeur (au rayon)

/* [Barrage] */
hauteur_lame = 45;          // hauteur d'eau retenue au-dessus du fond intérieur du tube
epaisseur    = 3;           // épaisseur du segment (TPU 95A)
bossage      = 14;          // côté du bossage sur la crête
bossage_h    = 10;          // hauteur du bossage au-dessus de la crête
carre        = 6.0;         // côté de la tige carrée
jeu_carre    = 0.0;         // jeu tige/bossage (0 = emmanché serré dans le TPU)
prof_carre   = 8;           // profondeur du trou carré

/* [Tige et chapeau (PETG)] */
d_trou       = 51;          // trou de panier
collerette_h = 3;           // dans l'épaisseur de la paroi
chapeau_d    = 60;
chapeau_h    = 2;

$fn = 180;

R_int  = (d_ext_tube - 2 * paroi_tube) / 2;
R_seg  = R_int + serrage;
y_crete = -R_int + hauteur_lame;              // repère : centre du tube en (0,0), fond intérieur à -R_int
// longueur de tige : du fond du trou carré au dessus extérieur du tube
L_tige = (d_ext_tube / 2) - (y_crete + bossage_h - prof_carre);

module segment2d() {
    intersection() {
        circle(r = R_seg);
        translate([-R_seg - 1, -R_seg - 1]) square([2 * R_seg + 2, (y_crete + R_seg + 1)]);
    }
}

// Barrage imprimé à plat : X = largeur du tube, Y = hauteur dans le tube, Z = épaisseur
module barrage() {
    difference() {
        union() {
            linear_extrude(epaisseur) segment2d();
            // bossage centré sur la crête, en saillie vers le haut
            translate([-bossage / 2, y_crete - 0.01, 0]) cube([bossage, bossage_h, max(epaisseur, bossage)]);
        }
        // trou carré pour la tige (axe Y = vertical dans le tube)
        translate([-(carre + jeu_carre) / 2, y_crete + bossage_h - prof_carre, (bossage - carre - jeu_carre) / 2])
            cube([carre + jeu_carre, prof_carre + 1, carre + jeu_carre]);
        // repère gravé
        translate([0, -R_int + hauteur_lame * 0.4, epaisseur - 0.6])
            linear_extrude(1) text(str(hauteur_lame), size = 7, halign = "center",
                                   font = "Liberation Sans:style=Bold");
    }
}

// Tige imprimée debout, chapeau sur le plateau
module tige() {
    // chapeau
    cylinder(d = chapeau_d, h = chapeau_h);
    // collerette (centre la tige dans le trou)
    translate([0, 0, chapeau_h]) cylinder(d = d_trou - 1.5, h = collerette_h);
    // nervures de préhension sur le chapeau (côté extérieur = face plateau : on les met dessous ? non, sur la collerette)
    // tige carrée
    translate([-carre / 2, -carre / 2, chapeau_h]) cube([carre, carre, L_tige]);
    // repère d'orientation : la tige est carrée, un trait sur le chapeau indique l'axe du barrage
}

module ensemble() {
    color("DimGray") rotate([90, 0, 0]) translate([0, 0, -epaisseur / 2]) barrage();
    color("LightGray") translate([0, 0, d_ext_tube / 2 + chapeau_h]) rotate([180, 0, 0]) tige();
    // tube (transparent) pour visualiser
    %rotate([90, 0, 0]) difference() {
        cylinder(r = d_ext_tube / 2, h = 160, center = true);
        cylinder(r = R_int, h = 162, center = true);
        translate([0, d_ext_tube / 2, 0]) rotate([90, 0, 0]) cylinder(d = d_trou, h = 20, center = true);
    }
}

if (piece == "barrage") barrage();
else if (piece == "tige") tige();
else ensemble();

echo(str("Corde du segment : ", 2 * sqrt(R_seg * R_seg - y_crete * y_crete), " mm"));
echo(str("Longueur de tige : ", L_tige, " mm"));
