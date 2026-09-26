"""FLOAT cross-check of the D4 correspondence M2 h-word <-> Burns pocket sub-word (links L1, L6-L11 of
p2-s4-burns-scout/code/word.py, imported read-only, no bytecode written).
Reflection (x, y) -> (L - y, L - x): square angle phi -> -phi (mod pi/2); squares
  M2 15, 3, 8, 0, 14, 13, 12, 11  ->  Burns 16, 10, 11, 14, 3, 4, 9, 13.
At random angle vectors (block b + deviations, frame tilts) compare G_h (m2word) with the Burns pocket G (cells on and off).
Exit code 0 iff max |difference| < 1e-9 over all samples."""
import sys, math
sys.dont_write_bytecode = True
import numpy as np
sys.path.insert(0, '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g4a-atlas-m2/code')
from m2word import G as Gm2, m2_angles, LINKS_H, SQ_H, D2R
sys.path.insert(0, '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S4/s4-burns-scout/code')
import word as bw

MAP = {15: 16, 3: 10, 8: 11, 0: 14, 14: 3, 13: 4, 12: 9, 11: 13}
POCKET = [l for l in bw.LINKS if l[0] in ('L1', 'L6', 'L7', 'L8', 'L9', 'L10', 'L11')]
rng = np.random.default_rng(1)
worst = 0.0
n = 0
for k in range(120):
    b = (30 + 20 * rng.random()) * D2R
    w = [0.0, 0.1, 0.3, 1.0][k % 4] * D2R
    dev = {q: w * (2 * rng.random() - 1) for q in SQ_H}
    am = m2_angles(b, dev=dev)
    ab = {q: 0.0 for q in bw.SQ}
    for q in SQ_H:
        ab[MAP[q]] = -am[q]
    # block squares of the Burns frame live near +50 deg: shift by +pi/2 (squares are pi/2-periodic)
    for q in (10, 11, 14, 4):
        ab[q] += math.pi / 2
    for cells in (True, False):
        g1 = Gm2(am, LINKS_H, SQ_H, cells=cells)
        saved = bw.LINKS
        bw.LINKS = POCKET
        try:
            act = [l[0] for l in POCKET if l[3] == 'pp' and abs(ab[l[1]] - ab[l[2]]) > 1e-15]
            g2 = bw.G(ab, active=act, cells=cells)
        finally:
            bw.LINKS = saved
        worst = max(worst, abs(g1 - g2)); n += 1
print('samples %d  max |G_M2h - G_Burns_pocket| = %.3e' % (n, worst))
print('SYM_OK' if worst < 1e-9 else 'SYM_FAIL')
sys.exit(0 if worst < 1e-9 else 1)
