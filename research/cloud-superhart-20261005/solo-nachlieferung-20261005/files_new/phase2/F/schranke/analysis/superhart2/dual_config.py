"""Duale (fraktionale Packung) eines Zustands als Lagenliste je Klasse: Masse, Schwerpunkt, Streuung; dazu paarweise
Überlappung der Einheitsquadrate an den Schwerpunkten (Trennachsentest).  NUMERISCH, nur lesend.
usage: dual_config.py STATE.pkl"""
import os, sys, pickle, math
import numpy as np
st = pickle.load(open(sys.argv[1], 'rb'))
classes = st['classes']; order = st['order']; mu = np.asarray(st['vertex']['mu'])
by = {}
for r, (ci, p, b) in enumerate(st['placements']):
    if r < len(mu) and mu[r] > 1e-7:
        by.setdefault(order[ci], []).append((float(mu[r]), float(p[0]), float(p[1]), float(p[2]), float(b)))
cen = []
for i, c in enumerate(classes):
    L = by.get(i, [])
    m = sum(t[0] for t in L)
    if m <= 0:
        print('%-34s n=%d  keine Masse' % (c['name'], c['n'])); continue
    x = sum(t[0] * t[1] for t in L) / m; y = sum(t[0] * t[2] for t in L) / m; th = sum(t[0] * abs(t[3]) for t in L) / m
    sx = math.sqrt(max(0, sum(t[0] * (t[1] - x) ** 2 for t in L) / m)); sy = math.sqrt(max(0, sum(t[0] * (t[2] - y) ** 2 for t in L) / m))
    sth = math.degrees(math.sqrt(max(0, sum(t[0] * (abs(t[3]) - th) ** 2 for t in L) / m)))
    print('%-34s n=%d Masse %.3f Lagen %3d  x %.3f±%.3f  y %.3f±%.3f  th %.1f°±%.1f°  b %.4f' % (c['name'], c['n'], m, len(L), x, sx, y, sy,
          math.degrees(th), sth, min(t[4] for t in L)))
    for t in sorted(L, reverse=True)[:3]:
        print('      mu %.3f  (%.4f, %.4f, %.2f°)' % (t[0], t[1], t[2], math.degrees(t[3])))
