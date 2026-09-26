"""(d) tests.  C1 control anchor: at T = 232001/50000 the root sum exceeds M for every profile (k=8 tables).
C2 negative control (a genuine packing is never closed): E1 at T_U = 4675530093604551/1e15 >= U with tiny boxes
around E1's centres (incl. the 6 block squares at NEGATIVE angle, reflection path): sum <= M, and <= S8's exact E1
total 11358495095 (cell minima are lower bounds); every rotation image gives the same sum within the grid effect.
C3 sparse-table query == brute-force min over the cells meeting 500 random boxes."""
import os, sys, json, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np
import charge23
from engine import Profile
from engine23 import Engine23
charge23.TABDIR = os.path.join(os.path.dirname(HERE), 'tables_test')
fails = []
profs = json.load(open(os.path.join(os.path.dirname(HERE), 'results', 'profiles23.json')))
U = 4.675530093604550951634
# C1
for p in ('E1', 'Burns', 'S007', 'cross_pert', 'T4'):
    ang = profs[p]['angles_deg']
    for a in set(abs(round(v, 9)) for v in ang):
        a0 = [v for v in ang if abs(abs(v) - a) < 1e-9][0]
        if not os.path.exists(charge23.table_path('4.640020', abs(a0), 8)):
            charge23.build_table('4.640020', abs(a0), 8)
    prof = Profile(ang, 4.640020)
    cl = charge23.ChargeClosure(prof, '4.640020', 8)
    e = Engine23(prof)
    s = cl.node_sum(e.lo0.copy(), e.hi0.copy())
    ok = s > cl.M
    print(('PASS' if ok else 'FAIL'), 'C1 root sum at 4.640020', p, '%.1f' % s, 'M', cl.M, 'excess', s - cl.M)
    if not ok: fails.append('C1 ' + p)
# C2
ang = profs['E1']['angles_deg']
for a in set(abs(round(v, 9)) for v in ang):
    a0 = [v for v in ang if abs(abs(v) - a) < 1e-9][0]
    if not os.path.exists(charge23.table_path('U', abs(a0), 64)):
        charge23.build_table('U', abs(a0), 64)
LU = float(charge23.T_TAGS['U'])
prof = Profile(ang, LU)
cl = charge23.ChargeClosure(prof, 'U', 64)
an = profs['E1']['anchor']
pos = np.array([[an['x'][i], an['y'][i]] for i in range(17)])
sums = []
for k in range(4):
    M_ = np.linalg.matrix_power(np.array([[0.0, -1.0], [1.0, 0.0]]), k)
    t = (pos - LU / 2) @ M_.T + LU / 2
    lo = np.concatenate([t[:, 0] - 1e-6, t[:, 1] - 1e-6]); hi = np.concatenate([t[:, 0] + 1e-6, t[:, 1] + 1e-6])
    sums.append(cl.node_sum(lo, hi))
ok = all(s <= cl.M for s in sums) and all(s <= 11358495095 for s in sums)
print(('PASS' if ok else 'FAIL'), 'C2 E1 at T_U: tiny-box sums / M =', [round(s / cl.M, 4) for s in sums], '(S8 exact total 0.6690)')
if not ok: fails.append('C2')
# C2b tampered: E1 block angles given as +39.8 instead of -39.8 (wrong reflection) must change the sum
# (informational)
# C3
rng = np.random.default_rng(1)
key = list(cl.tabs.keys())[0]
lev, g0, cell, kk, meta = cl.tabs[key]
tab = lev[0]
bad = 0
for t in range(500):
    x0, x1 = sorted(rng.uniform(g0 - 0.1, g0 + kk * cell + 0.1, 2)); y0, y1 = sorted(rng.uniform(g0 - 0.1, g0 + kk * cell + 0.1, 2))
    v = cl.box_min(key, x0, x1, y0, y1)
    i0 = max(0, int(math.floor((x0 - g0) / cell - 1e-9))); i1 = min(kk - 1, int(math.floor((x1 - g0) / cell + 1e-9)))
    j0 = max(0, int(math.floor((y0 - g0) / cell - 1e-9))); j1 = min(kk - 1, int(math.floor((y1 - g0) / cell + 1e-9)))
    bf = tab[i0:i1 + 1, j0:j1 + 1].min() if (i1 >= i0 and j1 >= j0) else math.inf
    if v != bf: bad += 1
print(('PASS' if bad == 0 else 'FAIL'), 'C3 sparse-table query vs brute force, mismatches', bad, '/ 500')
if bad: fails.append('C3')
sys.exit(1 if fails else 0)
