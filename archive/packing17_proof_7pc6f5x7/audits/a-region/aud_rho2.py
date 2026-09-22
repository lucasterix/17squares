"""INDEPENDENT audit re-derivation of rho_2 = inf over interior-disjoint pairs of unit squares in
the closed quadrant of  max_i dist(0,Q_i).   Written from scratch; the ONLY thing reused from the
target is the mathematical statement, not the code.

Parametrisation (t in [0,pi/2] ENFORCED -- the target's corner2.py does NOT enforce it, which is
why its log reports rho_2 = 2.2e-16):
    square = (a,b,t), a,b >= 0 gaps to the y- and x-axis, w = cos t + sin t,
    centre c = (a + w/2, b + w/2).  Q(c,t) subset [0,inf)^2  <=>  a,b >= 0.

Separation is a DISJUNCTION over 8 half-plane branches (4 axis directions, 2 signs).  We solve one
smooth NLP PER BRANCH and take the minimum, instead of feeding a nonsmooth max to SLSQP.
"""
import numpy as np, itertools, sys
from scipy.optimize import minimize

def verts(a, b, t):
    ct, st = np.cos(t), np.sin(t)
    w = ct + st
    c = np.array([a + w/2, b + w/2])
    e1 = np.array([ct, st]) / 2
    e2 = np.array([-st, ct]) / 2
    return np.array([c + e1 + e2, c + e1 - e2, c - e1 - e2, c - e1 + e2]), c

def dist0(a, b, t):
    V, c = verts(a, b, t)
    # origin outside the square whenever a,b>=0 and the square is in the quadrant; but compute the
    # honest polygon distance anyway (0 if the origin is inside).
    # inside test
    inside = True
    for k in range(4):
        P, Qv = V[k], V[(k+1) % 4]
        ex, ey = Qv - P
        fx, fy = -P
        if ex*fy - ey*fx < 0:
            inside = False
            break
    if inside:
        return 0.0
    best = np.inf
    for k in range(4):
        P, Qv = V[k], V[(k+1) % 4]
        d = Qv - P
        s = np.clip(-(P @ d)/(d @ d), 0, 1)
        best = min(best, np.hypot(*(P + s*d)))
    return best

def Wfun(x):
    return abs(np.cos(x)) + abs(np.sin(x))

def sepvals(z):
    a1, b1, t1, a2, b2, t2 = z
    _, c1 = verts(a1, b1, t1)
    _, c2 = verts(a2, b2, t2)
    dc = c2 - c1
    out = []
    for th in (t1, t1+np.pi/2, t2, t2+np.pi/2):
        n = np.array([np.cos(th), np.sin(th)])
        h = (Wfun(th-t1) + Wfun(th-t2))/2
        out.append((dc @ n, h))
    return out

def sep_max(z):
    return max(abs(v) - h for v, h in sepvals(z))

# ---- independent SAT check by exact polygon SAT (no octagon formula) ----------------------------
def overlap_sat(z, eps=0.0):
    a1, b1, t1, a2, b2, t2 = z
    V1, _ = verts(a1, b1, t1)
    V2, _ = verts(a2, b2, t2)
    axes = []
    for V in (V1, V2):
        for k in range(4):
            e = V[(k+1) % 4] - V[k]
            n = np.array([-e[1], e[0]])
            n = n/np.hypot(*n)
            axes.append(n)
    for n in axes:
        p1 = V1 @ n
        p2 = V2 @ n
        if p1.min() >= p2.max() - eps or p2.min() >= p1.max() - eps:
            return False           # separated on this axis -> interiors disjoint
    return True

def solve_branch(z0, br):
    """br = (k, s): require s * <dc, n_k> >= h_k   (one branch of the disjunction)."""
    k, s = br
    def obj(z):
        return max(dist0(z[0], z[1], z[2]), dist0(z[3], z[4], z[5]))
    def gsep(z):
        v, h = sepvals(z)[k]
        return s*v - h
    cons = [{'type': 'ineq', 'fun': gsep}]
    bnds = [(0, 2.0), (0, 2.0), (0, np.pi/2)]*2
    r = minimize(obj, z0, constraints=cons, bounds=bnds, method='SLSQP',
                 options=dict(maxiter=400, ftol=1e-14))
    return r

if __name__ == '__main__':
    ntry = int(sys.argv[1]) if len(sys.argv) > 1 else 400
    rng = np.random.default_rng(20260920)
    best = (np.inf, None, None)
    for it in range(ntry):
        z0 = np.array([rng.uniform(0, 1.0), rng.uniform(0, 1.0), rng.uniform(0, np.pi/2),
                       rng.uniform(0, 1.0), rng.uniform(0, 1.0), rng.uniform(0, np.pi/2)])
        for br in itertools.product(range(4), (1, -1)):
            try:
                r = solve_branch(z0, br)
            except Exception:
                continue
            z = r.x
            if np.any(z[[0, 1, 3, 4]] < -1e-12):
                continue
            if not (-1e-12 <= z[2] <= np.pi/2+1e-12 and -1e-12 <= z[5] <= np.pi/2+1e-12):
                continue
            # accept only if the INDEPENDENT SAT test says the interiors are disjoint
            if overlap_sat(z, eps=1e-9):
                continue
            v = max(dist0(z[0], z[1], z[2]), dist0(z[3], z[4], z[5]))
            if v < best[0]:
                best = (v, z.copy(), br)
    v, z, br = best
    print("INDEPENDENT rho_2 upper bound (heuristic global search) =", repr(v))
    print("  argmin a1,b1,t1,a2,b2,t2 =", np.array2string(z, precision=12))
    print("  t deg =", np.degrees(z[2]), np.degrees(z[5]), " branch =", br)
    print("  dist1,dist2 =", dist0(z[0], z[1], z[2]), dist0(z[3], z[4], z[5]))
    print("  sep_max (>=0 means interior-disjoint) =", sep_max(z))
    print("  independent SAT overlap verdict =", overlap_sat(z))
    print("  target REPORT value rho_2 = 0.87292460691286502425 ; difference =",
          v - 0.87292460691286502425)
