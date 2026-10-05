import sys, time, pickle, numpy as np
from fractions import Fraction as F
from kopt import scaled_system
from interval_lp import IntervalLP, make_intervals
T = F(4675530093604551, 10**15)
alpha = float(sys.argv[1]); width = F(sys.argv[2]); tag = sys.argv[3]
tmax = F(np.tan(np.radians(alpha) / 2)).limit_denominator(10**6)
ivs = make_intervals(0, tmax, width)
print('intervals', len(ivs), 'tmax', tmax, float(tmax), 'min core ratio', float(min(iv['B'] for iv in ivs)), flush=True)
osys, orbs = scaled_system(float(T))
lp = IntervalLP(osys, float(T), [dict(n=17, intervals=ivs)])
rng = np.random.default_rng(0)
for _ in range(300):
    iv = ivs[rng.integers(len(ivs))]
    th = iv['theta']; r = iv['rf']
    lp.add_row(0, (rng.uniform(r, float(T) - r), rng.uniform(r, float(T) - r), th), iv['b'])
t0 = time.time()
M = lp.loop(verbose=True)
print('RESULT alpha', alpha, 'intervals', len(ivs), 'max mass (all tilts<=alpha)', M, 'time', time.time() - t0, flush=True)
pickle.dump({'w': lp.w, 'G': lp.G, 'M': M, 'alpha': alpha, 'tmax': tmax, 'width': width}, open(f'maxtilt_{tag}.pkl', 'wb'))
