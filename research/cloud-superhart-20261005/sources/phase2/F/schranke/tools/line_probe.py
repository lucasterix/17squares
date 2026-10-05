"""Diagnose (F/schranke, 03.10.2026): Ganzzahligkeit entlang von Geraden in der Dualpackung.  NUMERISCH, nur lesend.

Für waagrechte Geraden y = c (D4-symmetrisierte Dualpackung, also gilt dasselbe für senkrechte): je Quadrat (volles
Einheitsquadrat, nicht der Kern) die Sehnenlänge auf der Geraden.  In jeder Packung sind die Sehnen disjunkt, also
Σ Sehnen ≤ T, und die Zahl der Quadrate mit Sehne ≥ s ist ≤ floor(T / s).  Ausgabe je c: E[Σ Sehnen] (Kern und voll),
E[#Sehne ≥ s] für s = 0,9 / 1,0 / 1,1, verglichen mit floor(T/s).
usage: python3 tools/line_probe.py STATE.pkl
"""
import os, sys, math, pickle
import numpy as np
SDIR = os.environ['S']
sys.path.insert(0, os.path.join(SDIR, 'tools'))
import geomlib as gl

T = gl.T


def chords(Q, c, half):
    """Sehnenlänge der Quadrate (Halbseite half bzw. Spalte) auf y = c"""
    x, y, th = Q[:, 0], Q[:, 1], Q[:, 2]
    h = half if np.ndim(half) else np.full(len(Q), half)
    # Quadrat = {z : |u| <= h, |v| <= h}, u = cos*dx + sin*dy, v = -sin*dx + cos*dy; auf y = c: dy = c - y fest
    co, si = np.cos(th), np.sin(th); dy = c - y
    lo = np.full(len(Q), -np.inf); hi = np.full(len(Q), np.inf)
    # |co*dx + si*dy| <= h  und  |-si*dx + co*dy| <= h, lineare Ungleichungen in dx
    for a, b0 in ((co, si * dy), (-si, co * dy)):
        nz = np.abs(a) > 1e-12
        l1 = np.where(nz, (-h - b0) / np.where(nz, a, 1), -np.inf)
        l2 = np.where(nz, (h - b0) / np.where(nz, a, 1), np.inf)
        lo_ = np.minimum(l1, l2); hi_ = np.maximum(l1, l2)
        bad = (~nz) & (np.abs(b0) > h)
        lo = np.maximum(lo, lo_); hi = np.minimum(hi, hi_)
        hi = np.where(bad, -np.inf, hi)
    return np.clip(hi - lo, 0, None)


def main():
    st = pickle.load(open(sys.argv[1], 'rb'))
    pl = st['placements']; mu = np.asarray(st['vertex']['mu'])
    Q = gl.symmetrize(pl, mu)
    m = Q[:, 4]
    print('Zustand %s: M %.5f, Gesamtmasse %.4f' % (os.path.basename(sys.argv[1]), st['vertex']['M'], m.sum()))
    print('   c      Σ Sehnen Kern  Σ Sehnen voll   #≥0,9 (≤%d)   #≥1,0 (≤%d)   #≥1,05 (≤%d)  #>0' % (int(T / 0.9), int(T / 1.0), int(T / 1.05)))
    worst = []
    for c in np.arange(0.02, T / 2 + 1e-9, 0.02):
        ck = chords(Q, c, Q[:, 3]); cf = chords(Q, c, 0.5)
        n09 = float(m[cf >= 0.9].sum()); n10 = float(m[cf >= 1.0 - 1e-9].sum()); n105 = float(m[cf >= 1.05].sum())
        worst.append((n10 - int(T / 1.0), c))
        if abs((c / 0.1) - round(c / 0.1)) < 1e-6:
            print('  %.2f   %8.4f       %8.4f        %6.3f        %6.3f        %6.3f      %6.3f' % (c, (m * ck).sum(), (m * cf).sum(), n09, n10, n105, float(m[cf > 0].sum())))
    worst.sort(reverse=True)
    print('größte Überschreitung #Sehne≥1 − 4: ' + ', '.join('c=%.2f: %+.3f' % (c, v) for v, c in worst[:6]))


if __name__ == '__main__':
    main()
