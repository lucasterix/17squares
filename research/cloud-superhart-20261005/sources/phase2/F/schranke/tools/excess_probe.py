"""Überdeckungs-Überschuss der Dualpackung (F/schranke, 03.10.2026).  NUMERISCH, nur lesend.
V = ∫ max(0, Tiefe - 1) dx (D4-symmetrisierte Tiefe auf dem Gitter T/N) und Fläche mit Tiefe > 1.  Eine Mischung echter
Packungen hat V = 0; V misst, wie viel Überlappung (Splitter zwischen den Sites) die Dualpackung ausnutzt.
usage: python3 tools/excess_probe.py STATE.pkl [N ...]"""
import os, sys, pickle
import numpy as np
sys.path.insert(0, os.path.join(os.environ['S'], 'tools'))
import geomlib as gl
st = pickle.load(open(sys.argv[1], 'rb'))
for N in [int(x) for x in (sys.argv[2:] or ['1169', '2338'])]:
    C, g = gl.coverage_grid(st['placements'], np.asarray(st['vertex']['mu']), N)
    h = gl.T / N
    ex = np.clip(C - 1.0, 0, None)
    print('%s N=%d (h=%.4f): max %.4f, V = %.5f, Fläche Tiefe>1 %.5f, Tiefe>1.01 %.5f, Gesamtmasse·Kernfläche %.4f' % (
        os.path.basename(sys.argv[1]), N, h, C.max(), ex.sum() * h * h, (C > 1 + 1e-9).sum() * h * h, (C > 1.01).sum() * h * h,
        C.sum() * h * h), flush=True)
