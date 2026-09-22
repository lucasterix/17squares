"""AUDIT a-structural, test 5: DIRECT ATTACK on THEOREM A.

Try to FIND an admissible packing of 17 unit squares in [0,L]^2 with 16 of them
axis-parallel, for L < 4 + sqrt2/2.  Theorem A says none exists.

Objective = max over configurations of  min(all 136 pairwise separations, all wall
clearances).  A configuration is an admissible packing iff that value is >= 0.
POSITIVE CONTROL at L = 4.75 > 4+sqrt2/2: the search MUST find margin > 0 there,
otherwise a negative result at smaller L means nothing.
Label: COMPUTED_HEURISTIC (global optimisation gives a LOWER bound on the max only).
"""
import sys
import time
import numpy as np
from scipy.optimize import differential_evolution

N = 16
PAIRS = [(i, j) for i in range(N) for j in range(i + 1, N)]
PI, PJ = np.array([p[0] for p in PAIRS]), np.array([p[1] for p in PAIRS])
R2 = np.sqrt(2.0)


def margins(v, L):
    """v: (35, S) array.  rows 0..15 = x_m, 16..31 = y_m, 32=cx,33=cy,34=theta.
    returns (S,) array = min over all separations and wall clearances."""
    v = np.atleast_2d(v.T).T if v.ndim == 2 else v.reshape(-1, 1)
    x, y = v[0:N], v[N:2 * N]
    cx, cy, th = v[2 * N], v[2 * N + 1], v[2 * N + 2]
    S = v.shape[1]
    # axis-axis
    dx = x[PI] - x[PJ]
    dy = y[PI] - y[PJ]
    aa = np.maximum(np.maximum(dx - 1.0, -dx - 1.0), np.maximum(dy - 1.0, -dy - 1.0))
    m = aa.min(axis=0)
    # walls for axis squares
    wall_a = np.minimum(x.min(axis=0), y.min(axis=0))
    wall_b = np.minimum((L - 1.0 - x).min(axis=0), (L - 1.0 - y).min(axis=0))
    m = np.minimum(m, np.minimum(wall_a, wall_b))
    # tilted square: edge dirs u,v
    c, s = np.cos(th), np.sin(th)
    axes = [(np.ones(S), np.zeros(S)), (np.zeros(S), np.ones(S)), (c, s), (-s, c)]
    best = np.full((len(PAIRS) and N, S), -np.inf)
    best = np.full((N, S), -np.inf)
    for (nx, ny) in axes:
        nrm = np.sqrt(nx * nx + ny * ny)
        ux, uy = nx / nrm, ny / nrm
        hw_t = (np.abs(ux * c + uy * s) + np.abs(-ux * s + uy * c)) / 2.0
        hw_a = (np.abs(ux) + np.abs(uy)) / 2.0
        d = np.abs((cx - (x + 0.5)) * ux + (cy - (y + 0.5)) * uy)
        gap = d - (hw_t + hw_a)
        best = np.maximum(best, gap)
    m = np.minimum(m, best.min(axis=0))
    # walls for the tilted square: half-width in x and y is w(t)/2
    hw = (np.abs(c) + np.abs(s)) / 2.0
    m = np.minimum(m, np.minimum(np.minimum(cx - hw, L - cx - hw),
                                 np.minimum(cy - hw, L - cy - hw)))
    return m


def obj(v, L):
    return -margins(v, L)


def sharpness_seed(L):
    g = R2 / 2
    v = np.zeros(35)
    offs = [0.0, 1 + g, 2 + g, 3 + g]
    k = 0
    for X in offs:
        for Y in offs:
            v[k] = min(X, L - 1)
            v[N + k] = min(Y, L - 1)
            k += 1
    v[32] = v[33] = 1 + g / 2
    v[34] = np.pi / 4
    return v


def run(L, seed, maxiter, popsize, tag):
    lo = np.concatenate([np.zeros(N), np.zeros(N), [0.0, 0.0, 0.0]])
    hi = np.concatenate([np.full(N, L - 1), np.full(N, L - 1), [L, L, np.pi / 2]])
    bounds = list(zip(lo, hi))
    rng = np.random.default_rng(seed)
    init = rng.uniform(lo, hi, size=(popsize * 35, 35))
    sd = np.clip(sharpness_seed(L), lo, hi)
    init[0] = sd
    for q in range(1, 12):                      # perturbed copies of the sharp config
        init[q] = np.clip(sd + rng.normal(0, 0.02 * q, 35), lo, hi)
    t0 = time.time()
    res = differential_evolution(obj, bounds, args=(L,), vectorized=True,
                                 maxiter=maxiter, popsize=popsize, init=init,
                                 tol=1e-12, mutation=(0.3, 1.0), recombination=0.9,
                                 polish=True, seed=seed, updating='deferred')
    best = -res.fun
    dt = time.time() - t0
    print(f"  L = {L:.12f}  [{tag}]")
    print(f"        best min-margin found = {best:+.9f}   (>=0 means a packing EXISTS)")
    print(f"        solver success={res.success}  nit={res.nit}  nfev={res.nfev}  {dt:.1f}s")
    return best


fails, done, total = [], 0, 0


def check(name, got, want):
    global done, total
    total += 1
    if got == want:
        done += 1
        print(f"  PASS  {name}: {got}")
    else:
        fails.append(name)
        print(f"  FAIL  {name}: got {got} want {want}")


print("=" * 74)
print("SANITY: the exact S6 sharpness configuration must score margin 0 at L=4+sqrt2/2")
print("=" * 74)
Lsharp = 4 + R2 / 2
mm = float(margins(sharpness_seed(Lsharp), Lsharp)[0])
print(f"        margin of the exact sharp configuration = {mm:+.3e}")
check("sharp configuration scores >= -1e-12 (it is a legal packing)", mm >= -1e-12, True)
check("sharp configuration scores <= +1e-9 (it is tight, not slack)", mm <= 1e-9, True)

print()
print("=" * 74)
print("POSITIVE CONTROLS above 4+sqrt2/2 -- the search MUST find packings there,")
print("otherwise a negative result below the threshold would mean nothing.")
print("NB an admissible packing allows CONTACT, so the criterion is margin >= 0,")
print("not > 0.  I also hand-build a STRICTLY positive-margin packing to validate")
print("the objective function itself.")
print("=" * 74)


def cross_config(L, gap, inset=0.0):
    """cross packing at container side L: 4 columns/rows, one gap of width `gap`
    (the cross arm that houses the 45-degree square), the remaining slack split
    between the other two gaps, and `inset` clearance from each wall."""
    v = np.zeros(35)
    rest = (L - 2 * inset - 4.0 - gap) / 2.0
    offs = [inset, inset + 1 + gap, inset + 2 + gap + rest, inset + 3 + gap + 2 * rest]
    k = 0
    for X in offs:
        for Y in offs:
            v[k], v[N + k] = X, Y
            k += 1
    v[32] = v[33] = inset + 1 + gap / 2
    v[34] = np.pi / 4
    return v


for Lc, gp, ins in [(5.00, 0.75, 0.02), (4.90, 0.73, 0.01)]:
    hc = cross_config(Lc, gp, ins)
    mh = float(margins(hc, Lc)[0])
    print(f"  hand-built cross packing at L={Lc}, arm gap {gp}, wall inset {ins}:"
          f"  margin = {mh:+.6f}")
    check(f"hand-built packing at L={Lc} has STRICTLY positive margin "
          f"(objective function validated)", mh > 0, True)

b_ctrl = run(4.90, 11, 900, 24, "positive control, L=4.90")
check("positive control: search found an admissible packing (margin >= 0)",
      b_ctrl >= -1e-9, True)
b_ctrl2 = run(5.00, 13, 900, 24, "positive control, L=5.00")
check("positive control 2: search found an admissible packing (margin >= 0)",
      b_ctrl2 >= -1e-9, True)

print()
print("=" * 74)
print("ATTACK: L strictly below 4+sqrt2/2.  Theorem A predicts margin < 0 everywhere.")
print("=" * 74)
found = []
for L, tag, it in [(4.707106781186547 - 1e-9, "just below the sharp value", 1200),
                   (4.7071, "4.7071", 1200),
                   (4.70, "4.70", 1200),
                   (4.675530093604551, "L = U", 1200),
                   (4.60, "4.60", 800),
                   (4.50, "4.50", 800)]:
    # also report the best CROSS-family configuration at this L, the natural candidate
    bestcross = max(float(margins(cross_config(L, gp), L)[0])
                    for gp in np.linspace(0.0, max(L - 4.0, 0.0), 2001))
    b = run(L, 7, it, 24, tag)
    b = max(b, bestcross)
    pred = R2 - 2 * (L - 4)
    print(f"        best cross-family margin      = {bestcross:+.9f}")
    print(f"        Theorem A's length deficiency  sqrt2 - 2*gamma = {pred:+.9f}")
    if b >= 0:
        found.append((L, b))
check("packings with 16 axis-parallel found below 4+sqrt2/2 (must be 0)", len(found), 0)
if found:
    print("  *** THEOREM A REFUTED ***", found)

print()
print("=" * 74)
print(f"COVERAGE: {done}/{total} assertions passed; failures: {fails if fails else 'none'}")
print("  LABEL: COMPUTED_HEURISTIC.  Failure to find a packing is EVIDENCE, NOT a proof.")
print("  The positive control shows the search does find packings when they exist.")
print("=" * 74)
if fails or done != total:
    print("RESULT: NOT VERIFIED")
    sys.exit(1)
print("RESULT: no counterexample to Theorem A found; controls passed")
sys.exit(0)
