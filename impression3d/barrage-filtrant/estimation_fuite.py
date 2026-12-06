# Estimation de la fuite sous le barrage rigide, par le jeu entre l'arc et le tube.
# Pour chaque bout d'arc : min(orifice Cd=0,6 ; écoulement visqueux dans une fente
# de 3 mm de long). « posé au fond » : le barrage repose au fond, le jeu est nul en
# bas et vaut 2 x jeu en haut des côtés. « centré » : jeu uniforme (pire cas).
import numpy as np
g=9.81; rho=1000; mu=1.0e-3; Cd=0.6
def fuite(h, jeu, Ri=47.0, t=3.0, centre=False):
    Ri_m=Ri/1000; zc=-Ri+h
    phi=np.linspace(-np.pi,np.pi,20001); dphi=phi[1]-phi[0]
    z=-Ri*np.cos(phi); depth=(zc - z)/1000
    m=depth>0
    gap = (jeu if centre else jeu*(1-np.cos(phi)))/1000
    ds=Ri_m*dphi
    q_or = Cd*gap*np.sqrt(2*g*np.clip(depth,0,None))*ds
    q_vis = gap**3*rho*g*np.clip(depth,0,None)/(12*mu*t/1000)*ds
    q=np.minimum(q_or,q_vis)
    return q[m].sum()*60000, q_or[m].sum()*60000, q_vis[m].sum()*60000
for h in (35,40,45):
    for jeu in (0.3,0.4,0.5):
        a=fuite(h,jeu); b=fuite(h,jeu,centre=True)
        print(f"lame {h} jeu {jeu}: posé au fond {a[0]:.2f} L/min | centré (pire) {b[0]:.2f} L/min  (orifice {b[1]:.2f}, visqueux {b[2]:.2f})")
