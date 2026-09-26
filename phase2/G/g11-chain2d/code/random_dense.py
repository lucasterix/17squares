"""random dense configurations: 17 squares with random orientations placed on random cells of a 5x5 grid of pitch 1.45
(always disjoint), separation type = for each pair the face with the largest gap; the fixed-angle LP of that type
compresses them into a jammed genuine packing.  Evaluate the universal candidates (soundness: bound <= L; slack).
usage: python random_dense.py OUT.jsonl N SEED"""
import sys, json, math, random
import numpy as np
from typefam import type_spec, lp_type
from g11core import min_sep
from candidates import evaluate

out, N, seed = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
rng = random.Random(seed)
with open(out, 'w') as fo:
    for t in range(N):
        cells = rng.sample(range(25), 17)
        mode = rng.choice(['uniform', 'mostly_axis', 'two_blocks'])
        ang = []
        for k in range(17):
            if mode == 'uniform':
                a = rng.uniform(0, math.pi / 2)
            elif mode == 'mostly_axis':
                a = 0.0 if rng.random() < 0.6 else rng.uniform(0, math.pi / 2)
            else:
                a = rng.choice([0.0, 0.70, 0.95]) + rng.gauss(0, 0.01)
            ang.append(a)
        P0 = np.array([[0.75 + 1.45 * (c % 5), 0.75 + 1.45 * (c // 5), ang[k]] for k, c in enumerate(cells)])
        spec = type_spec(P0)
        L, P = lp_type(np.array(ang), spec)
        if P is None:
            continue
        ms = min_sep(P, L)
        ev = evaluate(P, L, ('ac_sat', 'ac_dplus', 'lp_sat', 'lp_dplus', 'b1'))
        rec = {'t': t, 'mode': mode, 'L': L, 'minsep': ms}
        rec.update({k: float(v) for k, v in ev.items()})
        fo.write(json.dumps(rec) + '\n'); fo.flush()
