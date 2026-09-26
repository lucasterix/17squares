"""rev-b3: leverage of hypothesis (B) for S5. If S5 is NOT at the block angle but axis-parallel in the corner
[L-1,L]x[2,3] (S0 resting on its corner (L-1,3)), the strut bound becomes p0 >= v.(L-1,3)+1/2, i.e. P0 drops by
(1-c)(1-s) (~0.083 at E1).  FLOAT: smallest block angle at which the relaxed pocket (own code) is then feasible."""
import math, numpy as np
from rev_relax_search import obstacles, margin, f, TH0, best_pose
import rev_relax_search as R

def obstacles_axis5(th):
    c, s = math.cos(th), math.sin(th)
    L = f(th)
    obs, info = obstacles(th, general=True)
    P0 = -s*(L - 1) + 3*c + 0.5
    dP0 = P0 - info['P0']
    # rebuild H0 and Xr with the new P0 (clamped version as in obstacles())
    u = np.array([c, s]); v = np.array([-s, c]); u0 = info['u0']
    xstar = (c*(L - 1) - P0 - 0.5)/s
    offR = u @ np.array([xstar, L - 1]) - u0
    V1 = (u0 - 0.5)*u + (P0 + 0.5)*v
    Xr = (V1 + max(0.0, offR + 0.5)*u)[0] - 1
    obs['O10'] = np.array([[Xr, L - 1], [Xr + 20, L - 1], [Xr + 20, L + 19], [Xr, L + 19]], float)
    obs['H0'] = np.array([(u0 - .5)*u + (P0 + .5 - 20)*v, (u0 + .5)*u + (P0 + .5 - 20)*v, (u0 + .5)*u + (P0 + .5)*v, (u0 - .5)*u + (P0 + .5)*v])
    return obs, L, dP0, Xr, info['Xr'], offR

if __name__ == "__main__":
    E1pose = [0.6392056569382095, 1.430456380947585, 3.372493861493854]
    for thd in [50.195041, 49.5, 49.0, 48.5, 48.0, 47.5, 47.0, 46.0, 45.0]:
        th = math.radians(thd)
        obs, L, dP0, Xr, Xr_old, offR = obstacles_axis5(th)
        m, z = best_pose(obs, L, nsamp=150000, x0=E1pose, topk=25)
        print(f"th={thd:.4f}deg L=f={L:.6f} dP0={dP0:+.4f} Xr {Xr_old:.4f}->{Xr:.4f} offR={offR:+.3f} max margin={m:+.4e} pose={np.round(z,5)}", flush=True)
