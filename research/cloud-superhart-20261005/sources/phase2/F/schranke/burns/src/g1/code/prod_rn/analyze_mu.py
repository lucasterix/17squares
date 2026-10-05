import sys, pickle, numpy as np
d = pickle.load(open(sys.argv[1], 'rb'))
L = d['L']; P = np.array(d['P']); mu = d['mu']
print('L', L, 'total mu', mu.sum(), 'support', (mu > 1e-6).sum())
S = mu > 1e-6
Ps = P[S]; ms = mu[S]
# fold by D4 into fundamental region x<=y<=L/2? just report distance to nearest wall and tilt
dx = np.minimum(Ps[:, 0], L - Ps[:, 0]); dy = np.minimum(Ps[:, 1], L - Ps[:, 1])
dmin = np.minimum(dx, dy); dmax = np.maximum(dx, dy)
th = np.degrees(Ps[:, 2])
bins_d = [0, 0.75, 1.0, 1.5, 2.0, 2.5]
print('mass by (distance of centre to nearest wall) and tilt:')
for i in range(len(bins_d) - 1):
    m = (dmin >= bins_d[i]) & (dmin < bins_d[i + 1])
    row = []
    for a, b in [(0, 5), (5, 15), (15, 30), (30, 45.01)]:
        mm = m & (th >= a) & (th < b)
        row.append('%.3f' % ms[mm].sum())
    print('  d in [%.2f,%.2f): tilt[0,5)=%s [5,15)=%s [15,30)=%s [30,45]=%s' % (bins_d[i], bins_d[i + 1], *row))
corner = (dmax < 1.0)
print('corner-ish mass (both wall distances < 1):', ms[corner].sum())
