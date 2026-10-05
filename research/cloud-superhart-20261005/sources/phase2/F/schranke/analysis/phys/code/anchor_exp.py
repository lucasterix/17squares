import sys, numpy as np, time, pickle
from kopt import scaled_system
from anchor_lp import AnchorLP, MaxGenLP
L = 4.675530093604551
mode = sys.argv[1]
osys, orbs = scaled_system(L)
thg = np.linspace(0, np.pi/4, int(sys.argv[-1]) if sys.argv[-1].isdigit() else 46)
classes = []
if mode == 'none':
    classes = [dict(n=17, thetas=thg, box=None, forbid=None)]
elif mode.startswith('corners'):
    d = float(sys.argv[2]); tmax = float(sys.argv[3])  # centre half-width, max tilt deg
    # sure region of corner square [0,1]^2 with centre perturbation d and tilt tmax: approx [d', 1-d']^2
    m = d + 0.5 * (1 - np.cos(np.radians(tmax)) + np.sin(np.radians(tmax))) + 0.02
    g = np.arange(m, 1 - m + 1e-9, 0.1)
    pts = []
    for x in g:
        for y in g:
            for (X, Y) in [(x, y), (L - x, y), (x, L - y), (L - x, L - y)]:
                pts.append((X, Y))
    forbid = np.array(pts)
    classes = [dict(n=13, thetas=thg, box=None, forbid=forbid),
               dict(n=4, thetas=np.radians(np.linspace(0, tmax, 5)), box=(0.5 - d, 0.5 + d, 0.5 - d, 0.5 + d), forbid=None)]
lp = MaxGenLP(osys, L, classes)
rng = np.random.default_rng(0)
for _ in range(300):
    th = rng.uniform(0, np.pi/4); r = (np.cos(th)+np.sin(th))/2
    lp.add_row(0, (rng.uniform(r, L-r), rng.uniform(r, L-r), th))
for ci, cl in enumerate(classes):
    if cl.get('box') is not None:
        bx = cl['box']
        for _ in range(50):
            th = rng.choice(cl['thetas'])
            lp.add_row(ci, (rng.uniform(bx[0], bx[1]), rng.uniform(bx[2], bx[3]), th))
t0 = time.time()
M = lp.loop()
print('RESULT mode', mode, sys.argv[2:], 'max generic mass t*', M, 'G', lp.G, 'time', time.time()-t0, flush=True)
