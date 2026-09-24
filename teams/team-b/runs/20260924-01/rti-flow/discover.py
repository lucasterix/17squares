"""discover.py -- FLOAT DISCOVERY ONLY (no certificate).  Worker rti-flow.

python discover.py phases FAMILY TAU_FRACTION_OF_TAU0 B GRID
    strip/cell flow over a GRID x GRID grid of phase pairs (alpha, beta) (floats).  Separates
    (i)  the strip-sum bounds  min_alpha sum_k nu(Y_k)  and  min_beta sum_m nu(X_m)  (no coupling)
    (ii) the coupled bound     min_(alpha, beta) maxflow
    and counts the phase pairs where the flow is below min(sum_v(alpha), sum_h(beta)) (a coupling
    gain at that pair).  e.g.  python discover.py phases H4 1 1 24
python discover.py grid FAMILY
    sanity grid at tau = TAU0, b = 1, alpha = 0: the vertical projections Y_k are computed EXACTLY
    (K arithmetic, flowgeo.Region); every float grid centre (step 1/64 in x, 1/512 in y) that a
    float separating-axis test finds free with margin > 1e-9 must have its height within 1e-9 of Y_k.
    A float test of the exact code, not a proof.
"""
import sys
import os
import time
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from families import config  # noqa: E402
from flowgeo import Region, flow_bound  # noqa: E402


def run_phases(name, frac, b, grid):
    _, _, tau0 = config(name, 'jet')
    tau = float(tau0) * frac
    bb_ = b(tau) if callable(b) else b
    L, obs, _ = config(name, 'float', tau)
    rv = Region(obs, L, bb_)
    rh = Region([o.transposed() for o in obs], L, bb_)
    hist = {}
    worst = None
    sv_min = sh_min = None
    gain_pairs = 0
    for i in range(grid):
        for j in range(grid):
            a, bb = bb_ * i / grid, bb_ * j / grid
            val, det = flow_bound(rv, rh, a, bb, detail=True)
            sv, sh = sum(det['cap_v']), sum(det['cap_h'])
            sv_min = sv if sv_min is None else min(sv_min, sv)
            sh_min = sh if sh_min is None else min(sh_min, sh)
            if val < min(sv, sh):
                gain_pairs += 1
            hist[val] = hist.get(val, 0) + 1
            if worst is None or val < worst[0]:
                worst = (val, a, bb, det['cap_v'], det['cap_h'], len(det['edges']))
    return tau, bb_, hist, worst, sv_min, sh_min, gain_pairs


def sat_free_f(x, y, b, ob, margin=1e-9):
    h = b / 2
    P = [(x - h, y - h), (x + h, y - h), (x + h, y + h), (x - h, y + h)]
    Q = ob.verts()
    for (nx, ny) in ((1.0, 0.0), (0.0, 1.0), (ob.c, ob.s), (-ob.s, ob.c)):
        p = [nx * u + ny * v for (u, v) in P]
        q = [nx * u + ny * v for (u, v) in Q]
        if max(p) <= min(q) - margin or max(q) <= min(p) - margin:
            return 'free'
        if max(p) <= min(q) + margin or max(q) <= min(p) + margin:
            return 'ambiguous'
    return 'blocked'


def run_grid(name):
    _, _, tau0 = config(name, 'jet')
    L, obs, _ = config(name, 'at', tau=tau0)
    reg = Region(obs, L, Fr(1))
    Lf, obsf, _ = config(name, 'float', float(tau0))
    lo, hi = 0.5, Lf - 0.5
    npts = nfree = namb = bad = 0
    k = 0
    while k < float(L):
        Y, _ = reg.projection(Fr(k), Fr(k + 1))
        Yf = [(float(a), float(e)) for (a, e) in Y]
        xa, xb = max(k, lo), min(k + 1, hi)
        nx = int(round((xb - xa) * 64))
        xs = [xa + (xb - xa) * i / nx for i in range(nx + 1)] if nx > 0 else [xa]
        ny = int((hi - lo) * 512)
        ys = [lo + j / 512 for j in range(ny + 1)] + [hi]
        for x in xs:
            for y in ys:
                npts += 1
                st = [sat_free_f(x, y, 1.0, o) for o in obsf]
                if 'blocked' in st:
                    continue
                if 'ambiguous' in st:
                    namb += 1
                    continue
                nfree += 1
                if not any(a - 1e-9 <= y <= e + 1e-9 for (a, e) in Yf):
                    bad += 1
        print(f'  strip [{k},{k + 1}]: exact Y = {[(round(a, 6), round(e, 6)) for (a, e) in Yf]}', flush=True)
        k += 1
    return npts, nfree, namb, bad


if __name__ == '__main__':
    mode = sys.argv[1]
    t0 = time.time()
    if mode == 'phases':
        name = sys.argv[2]
        frac = float(Fr(sys.argv[3]))
        barg = sys.argv[4]
        if barg.endswith('tau'):          # e.g. 1-2tau
            kk = float(Fr(barg[2:-3]))
            b = (lambda t, kk=kk: 1.0 - kk * t)
        else:
            b = float(Fr(barg))
        grid = int(sys.argv[5])
        tau, bb, hist, worst, svm, shm, gp = run_phases(name, frac, b, grid)
        print(f'[discovery/float] {name} tau={tau:.4g} b={bb:.8f} grid={grid}x{grid}: flow histogram {sorted(hist.items())}')
        print(f'  (i)  strip sums alone: min_alpha sum_v = {svm}, min_beta sum_h = {shm}')
        print(f'  (ii) coupled: min flow {worst[0]} (at alpha={worst[1]:.4f} beta={worst[2]:.4f} cap_v={worst[3]} '
              f'cap_h={worst[4]} edges={worst[5]}); phase pairs with flow < min(sum_v, sum_h): {gp}/{grid * grid}')
        print(f'  coupling gain over the best single-direction strip bound: {min(svm, shm) - worst[0]}')
    else:
        name = sys.argv[2]
        npts, nfree, namb, bad = run_grid(name)
        print(f'[discovery/float sanity] {name} tau=TAU0 b=1 alpha=0: {npts} grid centres, {nfree} free, '
              f'{namb} ambiguous (skipped), {bad} free centres outside the exact Y')
    print(f'  {time.time() - t0:.1f} s')
