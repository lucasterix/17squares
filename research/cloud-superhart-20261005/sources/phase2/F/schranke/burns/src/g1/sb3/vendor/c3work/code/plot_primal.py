import pickle, sys, numpy as np
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon
d = pickle.load(open(sys.argv[1], 'rb')); out = sys.argv[2]
L = d['L']; rows = d['rows']; mu = d['mu']
c = L / 2
def d4(p):
    x, y, th = p; X, Y = x - c, y - c
    res = []
    for (a, b, flip) in [(X, Y, 0), (-X, Y, 1), (X, -Y, 1), (-X, -Y, 0), (Y, X, 1), (-Y, X, 0), (Y, -X, 0), (-Y, -X, 1)]:
        res.append((a + c, b + c, (-th if flip else th)))
    return res
fig, axes = plt.subplots(1, 2, figsize=(14, 7))
tot = [0.0, 0.0]
for (ci, p), m in zip(rows, mu):
    if m < 1e-6:
        continue
    tot[ci] += m
    ax = axes[ci]
    for (x, y, th) in d4(p):   # D4-symmetric weights -> symmetrised solution; show all images with mu/8
        cs, sn = np.cos(th), np.sin(th)
        pts = [(x + (e1 * cs - e2 * sn) / 2, y + (e1 * sn + e2 * cs) / 2) for e1, e2 in [(1, 1), (-1, 1), (-1, -1), (1, -1)]]
        ax.add_patch(Polygon(pts, closed=True, fill=True, alpha=min(1, m / 8 * 3), fc='C0' if ci == 0 else 'C3', ec='k', lw=0.2))
for k, ax in enumerate(axes):
    ax.plot([0, L, L, 0, 0], [0, 0, L, L, 0], 'k-'); ax.set_aspect('equal'); ax.set_xlim(-0.1, L + 0.1); ax.set_ylim(-0.1, L + 0.1)
    ax.set_title(['near-axis class (mass %.3f)' % tot[0], 'free class (mass %.3f)' % tot[1]][k])
plt.savefig(out, dpi=70)
print('masses', tot)
