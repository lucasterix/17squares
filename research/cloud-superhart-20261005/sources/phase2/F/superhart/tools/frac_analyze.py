"""Fraktionale Packung eines Knotenzustands (Duale der Platzierungszeilen) je Klasse (F/schranke, 02.10.2026).  Nur lesend.

usage: source env.sh; python3 tools/frac_analyze.py STATE.pkl [--bins 6]
Das Dual mu der Platzierungszeilen ist eine fraktionale Packung: je Klasse k ist die Masse Summe mu = n_k (Klasse 0:
M).  Ausgabe je Klasse: Masse, Zahl der tragenden Lagen, Verteilung über x, y (kanonischer Klassenrahmen) und Neigung
(Grad, 0..90), Schwerpunkt und Streuung.  So sieht man, wo das LP die überzähligen Quadrate (M - need) unterbringt.
NUMERISCH.
"""
import sys, os, math, pickle, argparse
import numpy as np


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('state'); ap.add_argument('--bins', type=int, default=6)
    a = ap.parse_args()
    st = pickle.load(open(a.state, 'rb'))
    classes = st['classes']; order = st['order']; mu = np.asarray(st['vertex']['mu'])
    M = float(st['vertex']['M']); need = int(st['meta']['need'])
    print('Zustand %s: M = %.5f, need = %d, Lücke %+.5f, Zeilen %d, Duale > 0: %d' % (
        os.path.basename(a.state), M, need, M - need, len(st['placements']), int((mu > 1e-9).sum())))
    per = {}
    for r, (ci, p, b) in enumerate(st['placements']):
        if r < len(mu) and mu[r] > 1e-9:
            per.setdefault(order[ci], []).append((float(mu[r]), float(p[0]), float(p[1]), math.degrees(float(p[2])) % 90.0))
    for i, c in enumerate(classes):
        L = per.get(i, [])
        m = np.array([x[0] for x in L]) if L else np.zeros(0)
        tot = float(m.sum())
        head = '%-16s n=%d  Masse %.4f  Lagen %d' % (c.get('name'), c['n'], tot, len(L))
        if not L:
            print(head); continue
        xs = np.array([x[1] for x in L]); ys = np.array([x[2] for x in L]); ts = np.array([x[3] for x in L])
        def stats(v):
            mean = float((m * v).sum() / tot); sd = math.sqrt(max(0.0, float((m * (v - mean) ** 2).sum() / tot)))
            return mean, sd
        mx, sx = stats(xs); my, sy = stats(ys); mt, stt = stats(ts)
        print(head + '  x %.3f±%.3f  y %.3f±%.3f  Neigung %.1f°±%.1f°' % (mx, sx, my, sy, mt, stt))
        for nm, v, lo, hi in (('x', xs, xs.min(), xs.max()), ('y', ys, ys.min(), ys.max()), ('t', ts, 0.0, 90.0)):
            if hi - lo < 1e-9:
                continue
            h, e = np.histogram(v, bins=a.bins, range=(lo, hi), weights=m)
            print('    %s: ' % nm + '  '.join('[%.2f,%.2f) %.3f' % (e[k], e[k + 1], h[k]) for k in range(len(h))))


if __name__ == '__main__':
    main()
