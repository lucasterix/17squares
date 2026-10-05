"""Level-1 test of 'at most m squares with tilt > eps' at L=U:
maximise mass of near-axis squares (tilt<=eps) given m free squares."""
import sys, numpy as np, time
from kopt import scaled_system
from anchor_lp import MaxGenLP
L = float(sys.argv[4]) if len(sys.argv) > 4 else 4.675530093604551
eps = float(sys.argv[1]); m = int(sys.argv[2]); nth = int(sys.argv[3])
osys, orbs = scaled_system(L)
th_axis = np.radians(np.linspace(0, eps, max(3, int(eps / 0.25) + 1)))
th_free = np.linspace(0, np.pi / 4, nth)
classes = [dict(n=17 - m, thetas=th_axis, box=None, forbid=None),
           dict(n=m, thetas=th_free, box=None, forbid=None)]
lp = MaxGenLP(osys, L, classes)
rng = np.random.default_rng(0)
for ci, cl in enumerate(classes):
    for _ in range(200):
        th = rng.choice(cl['thetas']); r = (np.cos(th) + np.sin(th)) / 2
        lp.add_row(ci, (rng.uniform(r, L - r), rng.uniform(r, L - r), th))
t0 = time.time()
M = lp.loop(verbose=True)
print('RESULT eps', eps, 'free', m, 'max near-axis mass', M, 'need', 17 - m, 'L', L, 'time', time.time() - t0, flush=True)
import pickle
sol = lp.h.getSolution()
duals = np.abs(np.array(sol.row_dual))
pickle.dump({'rows': lp.rowlog, 'mu': duals[-len(lp.rowlog):], 'L': L}, open('kclass_primal.pkl', 'wb'))
