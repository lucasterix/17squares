"""Validity checks and negative controls for grammar C3+k (turnbudget.py). FLOAT.
VAL : random FEASIBLE non-optimal packings (catalogue basins perturbed, then overlap-energy minimised at a larger side
      L' with strand C's engine, accepted only if SAT-feasible): the C3+k bound must be <= L' (k = 0..3).
NC1 : exact-turn term multiplied by 2 (invalid rule): must produce bound > L on some catalogue basins.
NC2 : propagation admitted with tol = 0.05 WITHOUT subtracting the overlap (invalid): must produce bound > L somewhere.
NC3 : catalogue basins declared to live in a container 1e-3 smaller (fake side): bound must exceed the fake side
      (at least for the tight ones)."""
import sys, os, json
import numpy as np
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
B2 = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b2-chain-census'
C_CODE = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/C/code'
sys.path.insert(0, C_CODE)
sys.path.insert(0, os.path.join(B2, 'src'))
sys.path.insert(0, HERE)
from run_census import load_items  # noqa: E402
from cclib import normalize, verts  # noqa: E402
import turnbudget as TB  # noqa: E402
from engine import minimize_E, FEAS  # noqa: E402
from core import sep_min  # noqa: E402

items = [it for it in load_items(4.70)]
rng = np.random.default_rng(20260925)
NREP = int(sys.argv[1]) if len(sys.argv) > 1 else 1
res = dict()
# VAL
nval, worst, nfeas = 0, -1e9, 0
for rep in range(NREP):
    for it in items:
        P, L, w, h = normalize(np.array(it['P'], float))
        n = len(P)
        Lp = L * rng.uniform(1.005, 1.05)
        X = np.concatenate([P[:, 0], P[:, 1], P[:, 2]]) * np.concatenate([np.full(2 * n, Lp / L), np.ones(n)])
        X[:2 * n] += rng.normal(0, 0.05, 2 * n)
        # rotate each tilt group by a common random angle (keeps the direction set small; per-square angle noise would
        # create up to 17 tilt groups and make the DP very slow)
        grp = np.round(np.degrees(P[:, 2]) % 90.0, 2)
        for gv in np.unique(grp):
            X[2 * n:][grp == gv] += rng.normal(0, 0.05)
        f = minimize_E(X, n, Lp)
        if f > FEAS or sep_min(X, n, Lp) < 0.0:
            continue
        Q = np.stack([X[:n], X[n:2 * n], X[2 * n:]], 1)
        V = verts(Q)
        if V.min() < -1e-12 or V.max() > Lp + 1e-12:
            continue
        nfeas += 1
        for k in (0, 1, 2):
            r = TB.budget_chain(Q, Lp, k)
            worst = max(worst, r['bound'] - Lp)
            nval += 1
res['VAL'] = dict(n_packings=nfeas, n_evals=nval, max_bound_minus_L=worst)
print('VAL', res['VAL'])
# NC1, NC2, NC3
nc1 = nc2 = nc3 = 0
m1 = m2 = -1e9
for it in items:
    P, L, w, h = normalize(np.array(it['P'], float))
    r = TB.budget_chain(P, L, 3, exfac=2.0)
    m1 = max(m1, r['bound'] - L); nc1 += r['bound'] > L + 1e-6
    r = TB.budget_chain(P, L, 1, tol=0.05, subov=0)
    m2 = max(m2, r['bound'] - L); nc2 += r['bound'] > L + 1e-6
    r = TB.budget_chain(P, L, 1)
    nc3 += r['bound'] > L - 1e-3
res['NC1_exfac2'] = dict(violations=int(nc1), of=len(items), max_excess=m1)
res['NC2_slop_tol0.05'] = dict(violations=int(nc2), of=len(items), max_excess=m2)
res['NC3_fake_side_minus_1e-3'] = dict(bound_exceeds_fake_side=int(nc3), of=len(items))
print(res)
json.dump(res, open(os.path.join(HERE, '..', 'runs', 'tb_checks.json'), 'w'), indent=1)
ok = res['VAL']['max_bound_minus_L'] <= 1e-9 and nc1 > 0 and nc2 > 0 and nc3 > 0
print('CHECKS_OK' if ok else 'CHECKS_FAIL')
sys.exit(0 if ok else 1)
