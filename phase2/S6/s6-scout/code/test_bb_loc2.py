"""negative control for bb_ring_loc.infeasible_loc: known feasible FULL-RING configurations (runs/t2_ring.jsonl), with
each non-protruding free square assigned its own centre as 'point', must never be pruned."""
import json, math, sys
import numpy as np
from bb_ring_loc2 import infeasible2 as infeasible_loc; from bb_ring_proto import K
D = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S6/s6-scout'
rows = [json.loads(l) for l in open(D + '/runs/t2_ring.jsonl') if '"valid": true' in l]
n = 17; bad = 0; tested = 0
for r in rows:
    X = np.array(r['X']); L = r['L'] + 1e-9
    sq = []
    for i in range(12, 17):
        x, y, t = X[i], X[n + i], X[2 * n + i] % (math.pi / 2)
        h = 0.5 * (math.cos(t) + math.sin(t))
        walls = []
        if y - h < 1 - 1e-9: walls.append(0)
        if y + h > L - 1 + 1e-9: walls.append(1)
        if x - h < 1 - 1e-9: walls.append(2)
        if x + h > L - 1 + 1e-9: walls.append(3)
        sq.append((len(walls) > 0, walls[0] if walls else -1, x, y, t))
    sq.sort(key=lambda s: s[0])  # interior first
    na = sum(1 for s in sq if not s[0])
    Px = np.zeros(K); Py = np.zeros(K); wm = np.full(K, -1, np.int64)
    B = np.empty((K, 6))
    for k, (pr, w, x, y, t) in enumerate(sq):
        if not pr:
            Px[k], Py[k] = x, y
        else:
            wm[k] = w
    for wdt in (0.0, 1e-6, 1e-3):
        for k, (pr, w, x, y, t) in enumerate(sq):
            B[k] = (x - wdt, x + wdt, y - wdt, y + wdt, max(0.0, t - wdt), min(math.pi / 2, t + wdt))
        tested += 1
        if infeasible_loc(B.copy(), L, 1e-12, Px, Py, na, wm):
            bad += 1
            print('PRUNED feasible', r['L'], wdt, sq)
print('tested', tested, 'wrongly pruned', bad)
sys.exit(1 if bad else 0)
