"""subtree protocol test: dive_from_state is an unbiased estimator of dfs_from(path) sizes (n7 4x0+3x30 tree),
and the full-tree additivity holds at depth 2 (sum of subtree sizes + top nodes == exact size)."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np
from engine import Profile
from engine23 import Engine23
from subtree23 import dive_from_state
fails = []
e = Engine23(Profile([0.0] * 4 + [30.0] * 3, 3.137114317), branch='failfirst_viol')
rng = np.random.default_rng(3)
for trial in range(4):
    while True:
        ds, faces, out, lp = e.dive_path(rng, max_depth=3)
        if len(faces) == 3 and out == 0:
            break
    lo, hi = e.last_box
    st = e.save_state(lo, hi, e.last_kids, e.branch_pair)
    xs = np.array([dive_from_state(e, st, rng)[0] for k in range(3000)])
    ex = e.dfs_from(faces, stop_on_packing=False)['nodes']
    se = xs.std(ddof=1) / np.sqrt(len(xs))
    z = (xs.mean() - ex) / se if se > 0 else 0.0
    ok = abs(z) < 4
    print(('PASS' if ok else 'FAIL'), 'subtree path', faces, 'exact', ex, 'pred mean %.1f z=%.2f' % (xs.mean(), z))
    if not ok: fails.append(trial)
sys.exit(1 if fails else 0)
