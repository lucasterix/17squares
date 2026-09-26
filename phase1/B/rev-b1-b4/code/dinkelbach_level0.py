"""rev-b1-b4 adversarial check of b4's level-0 refutation (FLOAT).
b4's DP (turnbudget.py, vendored copy) selects, at every node, the mechanism with the largest value AT L = side of the
stored packing, then reports bound = P0/(wfac-P1) of that mechanism.  Since node values are affine in L with slope <= 0,
the mechanism maximising the value at L minimises (wfac-P1)*(L-bound), NOT (L-bound).  The true best bound over the
same grammar/direction set is the root of G(L) = max_M g_M(L) and is found by Dinkelbach iteration
L_{t+1} = bound of the mechanism selected at L_t (each selected mechanism's bound is valid whatever L_t is).
Also: enlarge the direction set by a uniform grid (b4 caveat: directions outside D+ not excluded).
Usage: python dinkelbach_level0.py <id> [grid_step_deg ...]"""
import sys, os, json, math, time
sys.dont_write_bytecode = True
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'vendor'))
import turnbudget as TB  # vendored, unchanged except import path
from cclib import normalize

B2DATA = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b2-chain-census/data/basins_all_copy.json'
U = 4.675530093604550951634


def load(idq):
    B = json.load(open(B2DATA))
    B.sort(key=lambda r: r['L'])
    q = int(idq[1:])
    return B[q]


def exact_normals(P):
    EX = sorted({round(math.degrees(t) % 90.0, 9) for t in P[:, 2]
                 if min(math.degrees(t) % 90.0, 90 - math.degrees(t) % 90.0) > 0.05})
    return EX + [x + 90.0 for x in EX]


def dinkel(P, L, k, extra, maxit=30):
    hist = []
    Lv = L
    r = TB.budget_chain(P, Lv, k, extra_deg=tuple(extra))
    hist.append((Lv, r['bound']))
    best = r
    for it in range(maxit):
        Lv = r['bound']
        r2 = TB.budget_chain(P, Lv, k, extra_deg=tuple(extra))
        hist.append((Lv, r2['bound']))
        if r2['bound'] > best['bound'] + 1e-13:
            best = r2
        if abs(r2['bound'] - r['bound']) < 1e-12:
            break
        r = r2
    return best, hist


if __name__ == '__main__':
    idq = sys.argv[1]
    grids = [float(x) for x in sys.argv[2:]]
    rec = load(idq)
    P, L, w, h = normalize(np.array(rec['sq'], float))
    EX = exact_normals(P)
    out = dict(id=idq, L=L, margin=L - U, runs=[])
    for g in [None] + grids:
        extra = list(EX)
        if g:
            extra += list(np.arange(0.0, 180.0, g))
        t0 = time.time()
        r0 = TB.budget_chain(P, L, 0, extra_deg=tuple(extra))
        best, hist = dinkel(P, L, 0, extra)
        out['runs'].append(dict(grid=g, ndirs_extra=len(extra), bound_at_L=r0['bound'], slack_at_L=L - r0['bound'],
                                dinkel_bound=best['bound'], dinkel_slack=L - best['bound'], squares=best['squares'],
                                dir=best['dir'], turns=best['turns'], hist=hist, secs=time.time() - t0))
        print(idq, 'grid', g, 'slack(b4 selection) %.6f  slack(Dinkelbach) %.6f  dir %.3f  nsq %d  %.1fs' % (
            L - r0['bound'], L - best['bound'], best['dir'], len(best['squares']), time.time() - t0), flush=True)
    os.makedirs(os.path.join(HERE, '..', 'runs'), exist_ok=True)
    json.dump(out, open(os.path.join(HERE, '..', 'runs', 'dinkel_%s.json' % idq), 'w'), indent=1)
