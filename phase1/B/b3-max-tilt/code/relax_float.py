"""FLOAT exploration of the relaxed pocket: F(th, L) = max over 7-poses of min signed separation
between square 7 and the relaxed obstacles (O1, O15, O10, H3, H8, H0, container)."""
import numpy as np
from scipy.optimize import minimize, differential_evolution

BIG = 50.0
def obst_polys(th, L):
    c, s = np.cos(th), np.sin(th)
    u = np.array([c, s]); v = np.array([-s, c])
    u3 = c + 2*s + .5; u8 = u3 + 1; u0 = u3 + 2
    P3 = -s*(L-2) + c + 1.5; P8 = -s*(L-1) + 2*c + 1.5; P0 = -s*L + 2*c + (c+s)**2/2 + 1
    Yq = 1 + (P3 + .5 + s)/c
    Xr = (c*(L-1) - P0 - .5)/s - 1
    polys = {}
    polys['O1'] = np.array([[0, L-1], [1, L-1], [1, L], [0, L]])
    polys['O15'] = np.array([[0, -BIG], [1, -BIG], [1, Yq], [0, Yq]])
    polys['O10'] = np.array([[Xr, L-1], [L+BIG, L-1], [L+BIG, L+BIG], [Xr, L+BIG]])
    for nm, uk, Pk in [('H3', u3, P3), ('H8', u8, P8), ('H0', u0, P0)]:
        a = (uk-.5)*u + (Pk+.5)*v; b = (uk+.5)*u + (Pk+.5)*v
        polys[nm] = np.array([a - BIG*v, b - BIG*v, b, a])
    # band hypothesis: 7 inside {u3-1/2 <= u.z <= u0+1/2}
    a = (u3-.5)*u
    polys['BL'] = np.array([a - BIG*v, a + BIG*v, a - BIG*u + BIG*v, a - BIG*u - BIG*v])
    b = (u0+.5)*u
    polys['BH'] = np.array([b + BIG*v, b - BIG*v, b + BIG*u - BIG*v, b + BIG*u + BIG*v])
    return polys, dict(Yq=Yq, Xr=Xr, P3=P3, P8=P8, P0=P0, u3=u3, u8=u8, u0=u0)

def sqpoly(cx, cy, phi):
    cp, sp = np.cos(phi), np.sin(phi)
    return np.array([[cx + (e1*cp - e2*sp)/2, cy + (e1*sp + e2*cp)/2] for e1, e2 in [(1,1),(-1,1),(-1,-1),(1,-1)]])

def edges_normals(P):
    n = []
    for i in range(len(P)):
        d = P[(i+1) % len(P)] - P[i]
        nn = np.array([d[1], -d[0]]); nn /= np.linalg.norm(nn)
        n.append(nn)
    return n

def sep(A, B):
    best = -np.inf
    for n in edges_normals(A) + edges_normals(B):
        pa = A @ n; pb = B @ n
        best = max(best, pb.min() - pa.max(), pa.min() - pb.max())
    return best

def slack(x, th, L, polys=None):
    cx, cy, phi = x
    if polys is None: polys, _ = obst_polys(th, L)
    S = sqpoly(cx, cy, phi)
    vals = [sep(S, P) for P in polys.values()]
    vals += [S[:, 0].min(), S[:, 1].min(), L - S[:, 0].max(), L - S[:, 1].max()]
    return min(vals)

def F(th, L, x0s=None, de=True, seed=0):
    polys, _ = obst_polys(th, L)
    fun = lambda x: -slack(x, th, L, polys)
    best = (np.inf, None)
    if de:
        r = differential_evolution(fun, [(0, L), (0, L), (0, np.pi/2)], seed=seed, tol=1e-10, maxiter=600, popsize=40, polish=False)
        best = min(best, (r.fun, r.x), key=lambda t: t[0])
    for x0 in (x0s or []) + ([best[1]] if best[1] is not None else []):
        r = minimize(fun, x0, method='Nelder-Mead', options=dict(xatol=1e-13, fatol=1e-15, maxiter=20000))
        best = min(best, (r.fun, r.x), key=lambda t: t[0])
    return -best[0], best[1]

if __name__ == "__main__":
    import sys
    th0 = np.radians(50.1950410202322); phi0 = np.radians(36.6237863834466)
    x7 = [1.430456380947585, 3.372493861493854, phi0]
    f = lambda th: (3 + 2*np.cos(th) + 3*np.sin(th))/(np.cos(th) + np.sin(th))
    print("slack at E1:", slack(x7, th0, f(th0)))
    for dth in [0.5, 0.2, 0.1, 0.0, -0.1, -0.2, -0.5, -1, -2, -3, -5.195]:
        th = th0 + np.radians(dth)
        val, x = F(th, f(th), x0s=[x7])
        print(f"th={np.degrees(th):.4f} L=f={f(th):.6f}  Fmax={val:+.6e}  pose=({x[0]:.4f},{x[1]:.4f},{np.degrees(x[2]):.3f})", flush=True)
