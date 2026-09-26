"""a5-adversarial-review: extremise SLOT quantities over genuine packings (FLOAT falsification of a4b Table 1).

For rho in {0.005, 0.008, 0.01} and container side L <= U + 1e-4, core within the rho-box (identity labelling),
we minimise / maximise each quantity certified in a4b slot_exact.tex Table 1 (and the STRUT/SHELF slacks) over
genuine packings, from many random family-like starts. A genuine packing beyond a certified enclosure would refute
the SLOT certificate. Own code (a5_model, a5_break).
"""
import sys
import json
import time
import numpy as np
from scipy.optimize import minimize

from a5_model import E1, U, CORE, NONCORE, THB, verts, angdiff, check_packing, strut_S4, strut_S13, shelfmid
from a5_break import unpack, select_lines, build, core_bounds, NV, v_of

uB = np.array([np.cos(E1[8, 2]), np.sin(E1[8, 2])])


def q_strut(X, S, H, K):
    phi = angdiff(X[S, 2], X[H, 2])
    thS = X[H, 2] + phi
    uS = np.array([np.cos(thS), np.sin(thS)])
    P = verts(X, K)[1]
    beta = uS @ (P - X[S, :2])
    return 0.5 - abs(beta) - np.tan(abs(phi) / 2), phi, beta


def q_shelf(X):
    phi2 = angdiff(X[2, 2], 0.0)
    th6 = X[6, 2]
    M6x = X[6, 0] + 0.5 * np.sin(th6)
    return 0.5 * (np.cos(phi2) - abs(np.sin(phi2))) - abs(M6x - X[2, 0])


TARGETS = {
    # name: (function of X, sense) ; sense +1 = minimise f, -1 = maximise f
    'strut4_slack_min': (lambda X: q_strut(X, 4, 8, 16)[0], +1),
    'strut13_slack_min': (lambda X: q_strut(X, 13, 3, 12)[0], +1),
    'shelf_margin_min': (q_shelf, +1),
    'x2_max': (lambda X: X[2, 0], -1),
    'th2_max': (lambda X: angdiff(X[2, 2], 0.0), -1),
    'th2_min': (lambda X: angdiff(X[2, 2], 0.0), +1),
    'y2_max': (lambda X: X[2, 1], -1),
    'phi4_max': (lambda X: angdiff(X[4, 2], X[8, 2]), -1),
    'phi4_min': (lambda X: angdiff(X[4, 2], X[8, 2]), +1),
    'beta4_max': (lambda X: q_strut(X, 4, 8, 16)[2], -1),
    'beta4_min': (lambda X: q_strut(X, 4, 8, 16)[2], +1),
    'u4_max': (lambda X: uB @ (X[4, :2] - E1[8, :2]), -1),
    'u4_min': (lambda X: uB @ (X[4, :2] - E1[8, :2]), +1),
    'phi13_max': (lambda X: angdiff(X[13, 2], X[3, 2]), -1),
    'phi13_min': (lambda X: angdiff(X[13, 2], X[3, 2]), +1),
    'beta13_max': (lambda X: q_strut(X, 13, 3, 12)[2], -1),
    'beta13_min': (lambda X: q_strut(X, 13, 3, 12)[2], +1),
    'u13_max': (lambda X: uB @ (X[13, :2] - E1[3, :2]), -1),
    'u13_min': (lambda X: uB @ (X[13, :2] - E1[3, :2]), +1),
    'x9_min': (lambda X: X[9, 0], +1),
    'x9_max': (lambda X: X[9, 0], -1),
    'y9_max': (lambda X: X[9, 1], -1),
    'S4_min': (strut_S4, +1),
    'S13_min': (strut_S13, +1),
    'shelfmid_min': (shelfmid, +1),
}


def run(name, rho, nstart, seed):
    f, sense = TARGETS[name]
    rng = np.random.default_rng(seed)
    best = None
    bnds = core_bounds(rho, L_hi=U + 1e-4)
    lo = np.array([b[0] for b in bnds]); hi = np.array([b[1] for b in bnds])

    def obj(v):
        X, L = unpack(v)
        return sense * f(X)

    for s in range(nstart):
        X = E1.copy()
        for i in CORE:
            X[i] += rng.uniform(-rho, rho, 3)
        # family-like random start for non-core squares
        X[4, :2] += uB * rng.uniform(-0.05, 0.03) + rng.uniform(-0.01, 0.01, 2)
        X[13, :2] += uB * rng.uniform(-0.03, 0.05) + rng.uniform(-0.01, 0.01, 2)
        X[2, 0] += rng.uniform(0.0, 0.12)
        X[9, :2] += rng.uniform(-0.03, 0.03, 2)
        for i in NONCORE:
            X[i, 2] += rng.uniform(-0.08, 0.08)
        v = np.clip(v_of(X, U + 1e-4), lo, hi)
        active = list(range(17))
        for rd in range(3):
            Xc, L = unpack(v)
            rows = select_lines(Xc, active)
            cons, jac = build(rows, active)
            res = minimize(obj, v, bounds=bnds, constraints=[{'type': 'ineq', 'fun': cons, 'jac': jac}],
                           method='SLSQP', options={'maxiter': 300, 'ftol': 1e-13})
            v = res.x
        Xs, L = unpack(v)
        ok, wp, ww = check_packing(Xs, L, tol=1e-9)
        zc = []
        for i in CORE:
            zc += [Xs[i, 0] - E1[i, 0], Xs[i, 1] - E1[i, 1], angdiff(Xs[i, 2], E1[i, 2])]
        dz = float(np.abs(zc).max())
        if ok and dz <= rho + 1e-9 and L <= U + 1e-4 + 1e-12:
            val = float(f(Xs))
            if best is None or sense * val < sense * best['value']:
                best = dict(target=name, rho=rho, value=val, L_minus_U=float(L - U), delta=dz,
                            worst_pair=float(wp), worst_wall=float(ww), X=Xs.tolist(), L=float(L))
    return best


if __name__ == "__main__":
    rho, nstart, seed = float(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
    names = sys.argv[4].split(',') if len(sys.argv) > 4 else list(TARGETS)
    t0 = time.time()
    out = {}
    for nm in names:
        b = run(nm, rho, nstart, seed)
        out[nm] = b
        if b is None:
            print(f'{nm:20s} no genuine point found')
        else:
            extra = ''
            if nm.startswith(('th', 'phi')):
                extra = f' ({np.degrees(b["value"]):.4f} deg)'
            print(f'{nm:20s} {b["value"]:+.6f}{extra}  L-U={b["L_minus_U"]:+.2e} delta={b["delta"]:.4g}', flush=True)
    fn = f'target_rho{rho}_s{seed}.json'
    json.dump(out, open(fn, 'w'))
    print('time %.1fs wrote %s' % (time.time() - t0, fn))
