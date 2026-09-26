"""negative controls for bb_ring_proto: feasible FULL-RING configurations (runs/t2_ring.jsonl) must never be pruned."""
import json, math, sys
import numpy as np
from bb_ring_proto import box_infeasible, K
D = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S6/s6-scout'
rows = [json.loads(l) for l in open(D + '/runs/t2_ring.jsonl')]
rows = [r for r in rows if r.get('valid')]
n = 17
bad = 0; tested = 0
for r in rows:
    X = np.array(r['X']); L = r['L'] + 1e-9
    free = list(range(12, 17))
    poses = []
    for i in free:
        t = X[2 * n + i] % (math.pi / 2)
        poses.append((X[i], X[n + i], t))
    poses.sort()
    for w in (0.0, 1e-6, 1e-3):
        B = np.empty((K, 6))
        for k, (x, y, t) in enumerate(poses):
            B[k] = (x - w, x + w, y - w, y + w, max(0.0, t - w), min(math.pi / 2, t + w))
        tested += 1
        if box_infeasible(B.copy(), L, 1e-12):
            bad += 1
            print('PRUNED feasible config!', r['L'], w, poses)
print('tested', tested, 'wrongly pruned', bad)
# positive control: an obviously overlapping box must be pruned
B = np.array([[1.5, 1.5, 1.5, 1.5, 0, 0]] * 5, float)
print('overlap-box pruned:', box_infeasible(B.copy(), 4.7, 1e-12))
sys.exit(1 if bad else 0)
