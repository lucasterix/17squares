"""Level-1 test of 'at least m squares have tilt > alpha' at L=U with the (m-1) other squares
restricted to tilt >= alpha (high class): maximise low mass (tilt <= alpha); need 18-m."""
import sys, numpy as np, time
from kopt import scaled_system
from anchor_lp import MaxGenLP
L = 4.675530093604551
alpha = float(sys.argv[1]); m = int(sys.argv[2])
osys, orbs = scaled_system(L)
ths_low = np.radians(np.linspace(0, alpha, max(5, int(alpha / 0.5) + 1)))
ths_hi = np.radians(np.linspace(alpha, 45, max(5, int((45 - alpha) / 0.5) + 1)))
classes = [dict(n=18 - m, thetas=ths_low, box=None, forbid=None), dict(n=m - 1, thetas=ths_hi, box=None, forbid=None)]
lp = MaxGenLP(osys, L, classes)
rng = np.random.default_rng(0)
for ci, cl in enumerate(classes):
    for _ in range(200):
        th = rng.choice(cl['thetas']); r = (np.cos(th) + np.sin(th)) / 2
        lp.add_row(ci, (rng.uniform(r, L - r), rng.uniform(r, L - r), th))
t0 = time.time()
M = lp.loop(verbose=False)
print('RESULT alpha', alpha, 'm', m, 'max low-tilt mass', M, 'need', 18 - m, 'margin', M - (18 - m), 'G', lp.G, 'time', time.time() - t0, flush=True)
