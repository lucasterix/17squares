"""Level-1 test of 'max tilt > alpha' at L=U: maximise mass of squares with tilt <= alpha."""
import sys, numpy as np, time
from kopt import scaled_system
from anchor_lp import MaxGenLP
L = 4.675530093604551
alpha = float(sys.argv[1])
osys, orbs = scaled_system(L)
ths = np.radians(np.linspace(0, alpha, max(5, int(alpha / 0.5) + 1)))
classes = [dict(n=17, thetas=ths, box=None, forbid=None)]
lp = MaxGenLP(osys, L, classes)
rng = np.random.default_rng(0)
for _ in range(300):
    th = rng.choice(ths); r = (np.cos(th) + np.sin(th)) / 2
    lp.add_row(0, (rng.uniform(r, L - r), rng.uniform(r, L - r), th))
t0 = time.time()
M = lp.loop(verbose=False)
print('RESULT alpha', alpha, 'max mass with all tilts <= alpha:', M, 'time', time.time() - t0, flush=True)
