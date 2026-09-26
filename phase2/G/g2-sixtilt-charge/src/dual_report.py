# summarize the dual measure (fractional obstruction) of a class LP run (_last.npz from cp2.py)
import sys, json, math
sys.path.insert(0, 'src')
import numpy as np
from design import interval_chain
z = np.load(sys.argv[1])
pos, kind, dual = z['pos'], z['kind'], np.abs(z['dual'])
rows = interval_chain(2048)
L = float(sys.argv[2]) if len(sys.argv) > 2 else 4.6756
tot = dual.sum()
print('total dual mass %.4f  small %.4f  large %.4f  support %d' % (tot, dual[kind].sum(), dual[~kind].sum(), (dual > 1e-9).sum()))
# by angle bins
deg = np.array([rows[int(j)]['lo_deg'] for j in pos[:, 0]])
bins = [0, 1, 5, 10, 15, 20, 25, 30, 35, 38, 41, 45.1]
h = np.histogram(deg, bins=bins, weights=dual)[0]
print('mass by tilt bin:', ' '.join('[%g,%g):%.3f' % (bins[i], bins[i + 1], h[i]) for i in range(len(h)) if h[i] > 1e-6))
# by region: distance of centre to nearest wall (quarter coords)
x, y = pos[:, 1], pos[:, 2]
dw = np.minimum(x, y)
reg = np.where((x < 0.9) & (y < 0.9), 'corner', np.where(dw < 0.9, 'wall', 'interior'))
for r in ('corner', 'wall', 'interior'):
    print('%-8s mass %.3f (small %.3f)' % (r, dual[reg == r].sum(), dual[(reg == r) & kind].sum()))
idx = np.argsort(-dual)[:int(sys.argv[3]) if len(sys.argv) > 3 else 20]
for i in idx:
    print('  %s mu %.3f deg %.2f centre (%.3f, %.3f)' % ('S' if kind[i] else 'L', dual[i], deg[i], x[i], y[i]))
