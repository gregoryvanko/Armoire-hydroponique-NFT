# Vérification géométrique de la manœuvre du barrage rigide (voir README).
# Échantillonne le volume du barrage (pas 0,5 mm) et le déplace, à l'envers,
# de la pose finale jusqu'à la sortie par le trou de panier. À chaque pas, chaque
# point doit être dans le vide intérieur du tube, dans le trou Ø51 (épaisseur de
# paroi comprise) ou à l'extérieur du tube. « marge mini » = plus petite distance
# à une paroi sur tout le mouvement (en mm). Usage : python3 verif_manoeuvre.py
import numpy as np, sys

def run(h=45, jeu=0.4, Ro=50, paroi=3.0, d_trou=51, t=3, boss_w=14, boss_t=11, boss_h=14, verbose=True):
    Ri = Ro - paroi; Rt = d_trou/2
    Rp = Ri - jeu
    vc = Rp - h               # centre du cercle du barrage au-dessus de la crête (sagitta = h)
    # échantillonnage du volume : u le long de la corde, v vers le haut (crête=0), w épaisseur
    g = 0.5
    u = np.arange(-Rp, Rp+g, g); v = np.arange(-(h), 0+g, g)
    U, V = np.meshgrid(u, v); U=U.ravel(); V=V.ravel()
    inside = U**2 + (V - vc)**2 <= Rp**2  # repère : centre du cercle en v=vc
    # le cercle du barrage est centré sur l'axe du tube quand la crête est à z=-(Ri-h)=-vc ... => centre à v=vc ? on vérifie : z = v - vc
    U2, V2 = U[inside], V[inside]
    pts = []
    for w in np.linspace(0, t, 4):
        pts.append(np.c_[U2, V2, np.full_like(U2, w)])
    # bossage : |u|<=boss_w/2, -boss_h<=v<=0, 0<=w<=boss_t
    bu = np.arange(-boss_w/2, boss_w/2+g, g); bv = np.arange(-boss_h, 0+g, g); bw = np.arange(0, boss_t+g, g)
    BU,BV,BW = np.meshgrid(bu,bv,bw); 
    pts.append(np.c_[BU.ravel(), BV.ravel(), BW.ravel()])
    P = np.vstack(pts)
    # contour exact de l'arc (points du bord) pour la précision
    a = np.linspace(-np.pi, np.pi, 2000); cu = Rp*np.sin(a); cv = vc - Rp*np.cos(a)
    m = cv <= 0
    for w in (0, t):
        P = np.vstack([P, np.c_[cu[m], cv[m], np.full(m.sum(), w)]])
    e = boss_t/2          # axe de la tige : au milieu du bossage en w
    # Coordonnées monde : x axe du tube, y travers, z vertical, centre du tube (0,0,0)
    def pose_finale(P, theta_z=0.0):
        # barrage en travers : u->y, v->z, w->x ; axe tige en (x=0,y=0) ; posé au fond (descendu de jeu)
        x = P[:,2] - e; y = P[:,0]; z = P[:,1] - vc - jeu
        c, s = np.cos(theta_z), np.sin(theta_z)
        return np.c_[c*x - s*y, s*x + c*y, z]
    def checkz(X):
        return max(check(X + [0,0,dz]) for dz in np.arange(-0.6, 3.01, 0.05))
    def check(X):
        x,y,z = X.T
        r = np.hypot(y, z); rho = np.hypot(x, y)
        in_hole = (rho <= Rt) & (z > 0)
        # marge : intérieur du tube -> Ri - r ; dans le trou -> Rt - rho ; dehors -> r - Ro
        m_int = Ri - r
        m_hole = np.where(in_hole, Rt - rho, -1e9)
        m_out = r - Ro
        marge = np.maximum.reduce([m_int, m_hole, m_out])

        return marge.min()
    worst = []
    # A) quart de tour autour de la tige (vertical)
    for th in np.linspace(0, np.pi/2, 91):
        worst.append(('A rotation verticale', checkz(pose_finale(P, th))))
    # pose B0 : barrage dans le plan x-z (u->x, v->z, w->y)
    def plan_xz(P, dy, dz, phi, dx):
        x0 = P[:,0]; z0 = P[:,1] - vc; y0 = P[:,2] - e + dy
        # rotation dans le plan x-z autour du centre du cercle (0,0)
        c, s = np.cos(phi), np.sin(phi)
        x = c*x0 - s*z0; z = s*x0 + c*z0
        return np.c_[x + dx, y0, z + dz]
    # B) remonter de jeu et recentrer en y (plaque centrée sur y=0)
    yc = -(t/2 - e)   # décalage pour centrer la plaque (pas le bossage)
    for k in np.linspace(0,1,21):
        worst.append(('B recentrage', checkz(plan_xz(P, k*yc, -jeu*(1-k), 0, 0))))
    # C) pivot de 90° dans le plan x-z (corde verticale)
    for phi in np.linspace(0, np.pi/2, 181):
        worst.append(('C pivot dans le plan du tube', check(plan_xz(P, yc, 0, phi, 0))))
    # D) centrer sous le trou : en x et en y ; chercher le meilleur décalage
    X = plan_xz(P, yc, 0, np.pi/2, 0)
    best = None
    for dx in np.arange(-40, 41, 0.5):
        for dy in np.arange(-12, 12.1, 0.5):
            Y = X + [dx, dy - yc, 0]
            x,y = Y[:,0], Y[:,1]
            mm = (Rt - np.hypot(x,y)).min()
            if best is None or mm > best[0]: best = (mm, dx, dy)
    mm, dx, dy = best
    for k in np.linspace(0,1,41):
        worst.append(('D recentrage sous le trou', check(X + [k*dx, k*(dy - yc), 0])))
    # E) sortie verticale
    for dz in np.arange(0, 110, 1.0):
        worst.append(('E sortie par le trou', check(X + [dx, dy - yc, dz])))
    phases = {}
    for n, mval in worst:
        phases[n] = min(phases.get(n, 1e9), mval)
    ok = all(v >= 0 for v in phases.values())
    if verbose:
        print(f"lame {h} mm, jeu {jeu} mm, paroi {paroi} -> R barrage {Rp:.2f}, corde {2*np.sqrt(Rp**2-vc**2):.1f}")
        for n, mval in phases.items(): print(f"   {n:32s} marge mini {mval:+.2f} mm")
        print("   =>", "PASSE" if ok else "BLOQUE", f"(centrage sous trou dx={dx}, dy={dy})")
    return ok, phases
if __name__ == "__main__":
    for h in (35, 40, 45):
        run(h, 0.4, boss_t=10)
    run(40, 0.4, boss_t=10, paroi=2.2); run(40, 0.4, boss_t=10, paroi=3.2)
