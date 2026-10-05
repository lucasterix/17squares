"""Progressive interval LP for 'all tilts <= alpha is impossible at side T'."""
import sys, time, pickle, numpy as np
from fractions import Fraction as F
from kopt import scaled_system
from interval_lp import IntervalLP, make_intervals
T = F(4675530093604551, 10**15)
alpha = float(sys.argv[1]); tag = sys.argv[2]
widths = [F(s) for s in sys.argv[3].split(',')]
import math
# smallest rational with denominator 10^6 that is >= tan(alpha/2): gives the clean claim tilt > alpha
tq = math.tan(math.radians(alpha) / 2)
tmax = F(math.ceil(tq * 10**6), 10**6)
assert float(tmax) >= tq
osys, orbs = scaled_system(float(T))
rows = []   # placements
rng = np.random.default_rng(0)
for stage, width in enumerate(widths):
    ivs = make_intervals(0, tmax, width)
    lp = IntervalLP(osys, float(T), [dict(n=17, intervals=ivs)])
    thetas = np.array([iv['theta'] for iv in ivs])
    if not rows:
        for _ in range(300):
            iv = ivs[rng.integers(len(ivs))]; r = iv['rf']
            rows.append((rng.uniform(r, float(T) - r), rng.uniform(r, float(T) - r), iv['theta']))
    # re-add previous placements, snapped to the interval containing their angle, with that core
    for (x, y, th) in rows:
        k = int(np.argmin(np.abs(thetas - th)))
        lp.add_row(0, (x, y, ivs[k]['theta']), ivs[k]['b'])
    t0 = time.time()
    M = lp.loop(verbose=True, K=3)
    print(f'STAGE {stage} width {width} intervals {len(ivs)} max mass {M:.6f} rows {lp.nrows} time {time.time()-t0:.0f}', flush=True)
    rows = [p for (ci, p) in lp.placements]
    pickle.dump({'w': lp.w, 'G': lp.G, 'M': M, 'alpha': alpha, 'tmax': tmax, 'width': width, 'stage': stage}, open(f'maxtilt_{tag}_s{stage}.pkl', 'wb'))
print('RESULT alpha', alpha, 'final max mass', M, flush=True)
