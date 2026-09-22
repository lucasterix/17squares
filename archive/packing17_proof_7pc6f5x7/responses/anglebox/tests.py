"""Adversarial tests for core.py.  Everything asserts explicit status codes."""
import numpy as np, itertools, sys
from core import *

rng = np.random.default_rng(20260920)

# ---------- independent geometry: polygon clipping (Sutherland-Hodgman) ----------
def sq_poly(a, th):
    c, s = np.cos(th), np.sin(th)
    R = np.array([[c,-s],[s,c]])
    V = np.array([[-.5,-.5],[.5,-.5],[.5,.5],[-.5,.5]])
    return (V @ R.T) + np.asarray(a)

def cross2(a, b):
    return a[0]*b[1] - a[1]*b[0]

def clip(subject, clipper):
    """Sutherland-Hodgman. clipper must be convex and counter-clockwise."""
    out = [np.asarray(p, float) for p in subject]
    n = len(clipper)
    for k in range(n):
        A = np.asarray(clipper[k], float); B = np.asarray(clipper[(k+1) % n], float)
        e = B - A
        inside = lambda P: cross2(e, P - A) >= 0.0     # left of A->B == interior for CCW
        inp = out; out = []
        if not inp: return []
        S = inp[-1]
        for E in inp:
            cS, cE = cross2(e, S - A), cross2(e, E - A)
            if cE >= 0.0:
                if cS < 0.0:
                    t = cS/(cS - cE)
                    out.append(S + t*(E - S))
                out.append(E)
            elif cS >= 0.0:
                t = cS/(cS - cE)
                out.append(S + t*(E - S))
            S = E
    return out

def poly_area(P):
    if len(P) < 3: return 0.0
    P = np.array(P); x, y = P[:,0], P[:,1]
    return 0.5*abs(np.dot(x, np.roll(y,-1)) - np.dot(y, np.roll(x,-1)))

def overlap_area(a1, t1, a2, t2):
    return poly_area(clip(sq_poly(a1,t1), sq_poly(a2,t2)))

def sep_disjunction_holds(a1,t1,a2,t2, tol=0.0):
    d = pair_dirs(t1,t2); r = pair_r(t1,t2); z = np.asarray(a2)-np.asarray(a1)
    return max(float(np.dot(dd,z)) for dd in d) >= r - tol

FAIL = []
def check(name, cond, extra=""):
    print(("PASS " if cond else "FAIL ")+name+("  "+extra if extra else ""))
    if not cond: FAIL.append(name)

# ---- T1: [SEP] disjunction vs independent polygon-clipping overlap area ----
bad = 0; worst = 0.0; nt = 40000
for _ in range(nt):
    t1, t2 = rng.uniform(0, np.pi, 2)
    a1 = np.zeros(2); a2 = rng.uniform(-2.0, 2.0, 2)
    A = overlap_area(a1,t1,a2,t2)
    S = sep_disjunction_holds(a1,t1,a2,t2)
    if A > 1e-9 and S: bad += 1; worst = max(worst, A)
    if A == 0.0 and not S:
        # allow only razor-thin numerical ties
        d = pair_dirs(t1,t2); r = pair_r(t1,t2); z = a2-a1
        if max(float(np.dot(dd,z)) for dd in d) < r - 1e-9: bad += 1
check("T1 [SEP] disjunction == interior-overlap (40k random pairs)", bad == 0,
      f"violations={bad} worstArea={worst:.2e}")

# ---- T1b: hostile near-tangency cases ----
bad = 0
for _ in range(20000):
    t1, t2 = rng.uniform(0, np.pi, 2)
    d = pair_dirs(t1,t2); r = pair_r(t1,t2)
    b = rng.integers(0,8); eps = rng.choice([-1e-6, 1e-6, -1e-3, 1e-3])
    # place a2 exactly on the branch-b supporting line, perturbed
    perp = np.array([-d[b][1], d[b][0]])
    a2 = (r+eps)*d[b] + rng.uniform(-1,1)*perp
    A = overlap_area(np.zeros(2),t1,a2,t2); S = sep_disjunction_holds(np.zeros(2),t1,a2,t2)
    if A > 1e-9 and S: bad += 1
check("T1b hostile near-tangency (20k)", bad == 0, f"violations={bad}")

# ---- T2: LP solution really is an admissible packing ----
def verify_packing(z, thetas, tol=1e-7):
    n = len(thetas); L = z[2*n]; a = z[:2*n].reshape(n,2)
    for i in range(n):
        wi = w(thetas[i])
        if a[i,0] < wi/2 - tol or a[i,0] > L - wi/2 + tol: return False, f"wall x {i}"
        if a[i,1] < wi/2 - tol or a[i,1] > L - wi/2 + tol: return False, f"wall y {i}"
    for i in range(n):
        for j in range(i+1,n):
            if overlap_area(a[i],thetas[i],a[j],thetas[j]) > 1e-7:
                return False, f"overlap {i},{j}"
    return True, "ok"

ths = [0.0, 0.0]; sig = [0]
val, z = solve_LP(ths, sig)
ok, msg = verify_packing(z, ths)
check("T2 n=2 LP solution is an admissible packing", ok, msg + f" L={val:.12f}")

# ---- T3: dual feasibility and b^T y == cert_value ----
bad = 0; maxres = 0.0; maxdiff = 0.0
for _ in range(300):
    n = rng.integers(2,5); th = rng.uniform(0, np.pi/2, n)
    P = pairs_of(n); sig = {p:int(rng.integers(0,8)) for p in P}
    lam = {p: float(rng.random()) for p in P}
    val, y = cert_value(lam, th, sig)
    if y is None: continue
    res, bty = check_dual_feasible(y, th, sig)
    maxres = max(maxres, res); maxdiff = max(maxdiff, abs(bty-val))
check("T3 dual feasibility A^T y = c and b^T y = Val (300 random)",
      maxres < 1e-9 and maxdiff < 1e-9, f"max|A^Ty-c|={maxres:.2e} max|b^Ty-Val|={maxdiff:.2e}")

# ---- T4: Val(lam) <= v(theta,sigma) always (weak duality), with equality at the LP dual optimum ----
bad = 0; gaps = []
for _ in range(200):
    n = rng.integers(2,5); th = rng.uniform(0, np.pi/2, n)
    P = pairs_of(n); sig = {p:int(rng.integers(0,8)) for p in P}
    try:
        val_p, z = solve_LP(th, sig)
    except AssertionError:
        continue
    lam = {p: float(rng.random()) for p in P}
    val_d, y = cert_value(lam, th, sig)
    if val_d > val_p + 1e-7: bad += 1
    gaps.append(val_p - val_d)
check("T4 weak duality Val(lam) <= v(theta,sigma) (200 random)", bad == 0,
      f"violations={bad} min gap={min(gaps):.2e}")

# ---- T5: MILP == brute force over all sigma, n=2 and n=3 ----
for n, lab in [(2,"n=2"), (3,"n=3")]:
    th = list(rng.uniform(0, np.pi/2, n))
    bf, _, sbf = brute_min_over_sigma(th)
    mv, mz, ms = solve_MILP(th, Lmax=12.0)
    check(f"T5 MILP == brute force, {lab}", abs(bf-mv) < 1e-6,
          f"brute={bf:.10f} milp={mv:.10f}")

# ---- T6: hostile -- MILP must not return 0 / must not silently succeed on an
#          infeasible model.  Feed a deliberately infeasible cyclic sigma to the LP. ----
th3 = [0.0,0.0,0.0]
# cyclic: d12=+e1 (a2-a1 >= r), d23=+e1, d13 = -e1 applied to (a3-a1) -> branch 1 (-u_i)
sig_cyc = {(0,1):0, (1,2):0, (0,2):1}
infeas = False
try:
    solve_LP(th3, sig_cyc)
except AssertionError as e:
    infeas = True
check("T6 infeasible cyclic sigma is detected, not reported as 0", infeas)

# ---- T7: monotonicity sanity -- v(theta) must be >= max_i w_i and >= 1 ----
bad = 0
for _ in range(20):
    n = 3; th = rng.uniform(0, np.pi/2, n)
    mv,_,_ = solve_MILP(th, Lmax=12.0)
    if mv < max(w(t) for t in th) - 1e-9: bad += 1
    if mv < 2.0 - 1e-9: bad += 1        # n=3 needs L>=2 (contains n=2)
check("T7 v(theta) >= max_i w_i and >= s_2 = 2 for n=3", bad == 0)

print()
print("FAILURES:", FAIL if FAIL else "none")
sys.exit(1 if FAIL else 0)
