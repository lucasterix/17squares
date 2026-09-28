import os
import sys, json, numpy as np, time
from kopt import scaled_system
from anchor_lp import MaxGenLP
L = 4.675530093604551
d = json.load(open(os.environ.get('E1_EXACT', 'e1_exact.json')))
sq = {s['i']: s['float'] for s in d['squares']}
frame = [1, 2, 6, 9, 10, 11, 12, 14, 15, 16]
dxy = float(sys.argv[1]); dth = float(sys.argv[2]); nth = int(sys.argv[3])
osys, orbs = scaled_system(L)
classes = []
# generic: 7 interior squares avoiding frame sure regions
pts = []
for i in frame:
    x, y, c, s = sq[i]
    m = dxy + 0.5 * (1 - np.cos(np.radians(dth)) + np.sin(np.radians(dth))) + 0.02
    g = np.arange(-0.5 + m, 0.5 - m + 1e-9, 0.05)
    for a in g:
        for bb in g:
            pts.append((x + a, y + bb))
forbid = np.array(pts)
thg = np.linspace(0, np.pi / 2, nth, endpoint=False)
classes.append(dict(n=7, thetas=thg, box=None, forbid=forbid))
for i in frame:
    x, y, c, s = sq[i]
    ths = np.radians(np.linspace(-dth, dth, 5)) % (np.pi / 2)
    classes.append(dict(n=1, thetas=ths, box=(x - dxy, x + dxy, y - dxy, y + dxy), forbid=None))
lp = MaxGenLP(osys, L, classes)
rng = np.random.default_rng(0)
for _ in range(300):
    th = rng.uniform(0, np.pi / 2); r = (abs(np.cos(th)) + abs(np.sin(th))) / 2
    lp.add_row(0, (rng.uniform(r, L - r), rng.uniform(r, L - r), th))
for ci, cl in enumerate(classes[1:], start=1):
    bx = cl['box']
    for _ in range(20):
        lp.add_row(ci, (rng.uniform(bx[0], bx[1]), rng.uniform(bx[2], bx[3]), rng.choice(cl['thetas'])))
t0 = time.time()
M = lp.loop(verbose=True)
print('RESULT frame anchors dxy', dxy, 'dth', dth, 'max generic mass t*', M, '(need 7)', 'time', time.time() - t0, flush=True)
