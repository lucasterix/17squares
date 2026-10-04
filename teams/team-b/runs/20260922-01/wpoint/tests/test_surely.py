#!/usr/bin/env python3
"""Randomised self-test of wp_verify.py's exact 'surely in' decision (Lemma lem:surely) and
of its clip value rlow (Lemma lem:clip).  For random boxes and points, every point that
process_box counts as surely-in is checked, with exact Fractions, to lie in the closed unit
square S(c, 2 atan t) for the 8 corners of the box and 40 random rational points of the box.
Also checks rlow(t0) <= r(t0) exactly.  Expected output ends with 'ALL OK'."""
import sys, os, random
from fractions import Fraction as F
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
import wp_verify as W

def inside(px, py, cx, cy, t):
    c = (1 - t * t) / (1 + t * t); s = 2 * t / (1 + t * t)
    dx, dy = px - cx, py - cy
    return abs(dx * c + dy * s) <= F(1, 2) and abs(-dx * s + dy * c) <= F(1, 2)

rng = random.Random(7)
K = 14; Lint = 75264; W0 = 1
pts = [(rng.randrange(0, Lint + 1), rng.randrange(0, Lint + 1), 1) for _ in range(4000)]
W.init_globals(pts, K, Lint, W0)
S, T = W.G['S'], W.G['T']
ok = True; nsure = 0; nchecks = 0
for trial in range(300):
    # random box in the half domain
    half = Lint << (S - K - 1)
    w = rng.choice([1 << (S - 3), 1 << (S - 6), 1 << (S - 9), 1 << (S - 12)])
    x0 = rng.randrange(0, half - w); y0 = rng.randrange(0, half - w)
    tw = rng.choice([1 << (T - 4), 1 << (T - 7), 1 << (T - 10)])
    t0 = rng.randrange(0, (1697 << (T - 12)) - tw)
    st, sure, und, cx0, cy0 = W.process_box(x0, x0 + w, y0, y0 + w, t0, t0 + tw, W.G['PTS'])
    # rlow check
    tf = F(t0, 1 << T)
    r = (1 - tf * tf + 2 * tf) / (2 * (1 + tf * tf))
    if F(W.rlow(t0), 1 << S) > r:
        print("rlow too large"); ok = False
    if st == -1:
        continue
    und_set = set(und)
    box = (F(cx0, 1 << S), F(x0 + w, 1 << S), F(cy0, 1 << S), F(y0 + w, 1 << S), tf, F(t0 + tw, 1 << T))
    samples = [(a, b, c) for a in box[0:2] for b in box[2:4] for c in box[4:6]]
    for _ in range(40):
        samples.append((box[0] + (box[1] - box[0]) * F(rng.randrange(0, 1001), 1000),
                        box[2] + (box[3] - box[2]) * F(rng.randrange(0, 1001), 1000),
                        box[4] + (box[5] - box[4]) * F(rng.randrange(0, 1001), 1000)))
    for p in W.G['PTS']:
        if p in und_set:
            continue
        px, py = F(p[0], 1 << S), F(p[1], 1 << S)
        # was it counted as surely in?  recompute: counted = not undecided and not surely-out
        ex = max(box[0] - px, px - box[1], 0); ey = max(box[2] - py, py - box[3], 0)
        if ex * ex + ey * ey > F(1, 2):
            continue           # dropped as surely out (never counted)
        nsure += 1
        for (a, b, c) in samples:
            nchecks += 1
            if not inside(px, py, a, b, c):
                print("VIOLATION: point", px, py, "not in square", a, b, c); ok = False; break
print(f"surely-in points tested {nsure}, exact membership checks {nchecks}")
print("ALL OK" if ok else "FAILURES")
