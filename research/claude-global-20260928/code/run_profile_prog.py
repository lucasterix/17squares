"""Progressive two-class interval LP for 'at least two squares have tilt > alpha' at side T.
Low class: half-angle tangent in [0, tlo] (16 squares), high class: [tlo, thi] (1 square),
thi = 41422/100000 > tan(pi/8).  Excluded iff max low mass < 16 (and G_high <= 1 handled exactly later)."""
import sys, time, pickle, math, numpy as np
from fractions import Fraction as F
from kopt import scaled_system
from interval_lp import IntervalLP, make_intervals
T = F(4675530093604551, 10**15)
alpha = float(sys.argv[1]); tag = sys.argv[2]
widths = [F(s) for s in sys.argv[3].split(',')]
tq = math.tan(math.radians(alpha) / 2)
tlo = F(math.ceil(tq * 10**6), 10**6)
thi = F(41422, 100000)
assert float(thi) > math.tan(math.pi / 8)
osys, orbs = scaled_system(float(T))
rows = []
rng = np.random.default_rng(0)
for stage, width in enumerate(widths):
    lo_ivs = make_intervals(0, tlo, width); hi_ivs = make_intervals(tlo, thi, width)
    lp = IntervalLP(osys, float(T), [dict(n=16, intervals=lo_ivs), dict(n=1, intervals=hi_ivs)])
    th = [np.array([iv['theta'] for iv in ivs]) for ivs in (lo_ivs, hi_ivs)]
    ivl = [lo_ivs, hi_ivs]
    if not rows:
        for ci in (0, 1):
            for _ in range(300):
                iv = ivl[ci][rng.integers(len(ivl[ci]))]; r = iv['rf']
                rows.append((ci, (rng.uniform(r, float(T) - r), rng.uniform(r, float(T) - r), iv['theta'])))
    for ci, (x, y, t) in rows:
        k = int(np.argmin(np.abs(th[ci] - t)))
        lp.add_row(ci, (x, y, ivl[ci][k]['theta']), ivl[ci][k]['b'])
    t0 = time.time()
    M = lp.loop(verbose=True, K=3)
    print(f'STAGE {stage} width {width} intervals {len(lo_ivs)}+{len(hi_ivs)} max low mass {M:.6f} G {lp.G} rows {lp.nrows} time {time.time()-t0:.0f}', flush=True)
    rows = list(lp.placements)
    pickle.dump({'w': lp.w, 'G': lp.G, 'M': M, 'alpha': alpha, 'tlo': tlo, 'thi': thi, 'width': width, 'stage': stage}, open(f'profile_{tag}_s{stage}.pkl', 'wb'))
print('RESULT alpha', alpha, 'final max low mass', M, flush=True)
