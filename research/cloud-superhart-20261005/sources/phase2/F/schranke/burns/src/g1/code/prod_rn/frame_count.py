"""Level-1 test of frame-count profiles at L=U: classes by centre wall distance d=min(x,y,L-x,L-y).
frame: d <= D (represented by the bottom strip, all angles in [0,90)), interior: d >= D.
Maximise interior mass given f frame squares; profile (f,17-f) excluded iff max < 17-f."""
import sys, numpy as np, time
from kopt import scaled_system
from anchor_lp import MaxGenLP
L = 4.675530093604551
f = int(sys.argv[1]); D = float(sys.argv[2])
osys, orbs = scaled_system(L)
th_int = np.linspace(0, np.pi / 4, 91)
th_frm = np.linspace(0, np.pi / 2, 180, endpoint=False)
classes = [dict(n=17 - f, thetas=th_int, box=(D, L - D, D, L - D), forbid=None),
           dict(n=f, thetas=th_frm, box=(0, L, 0, D), forbid=None)]
lp = MaxGenLP(osys, L, classes)
rng = np.random.default_rng(0)
for ci, cl in enumerate(classes):
    bx = cl['box']
    for _ in range(300):
        th = rng.choice(cl['thetas']); r = (np.cos(th) + np.sin(th)) / 2
        x0, x1, y0, y1 = max(r, bx[0]), min(L - r, bx[1]), max(r, bx[2]), min(L - r, bx[3])
        if x0 <= x1 and y0 <= y1:
            lp.add_row(ci, (rng.uniform(x0, x1), rng.uniform(y0, y1), th))
t0 = time.time()
M = lp.loop(verbose=False)
print('RESULT f', f, 'D', D, 'max interior mass', M, 'need', 17 - f, 'margin', M - (17 - f), 'G', lp.G, 'time', time.time() - t0, flush=True)
