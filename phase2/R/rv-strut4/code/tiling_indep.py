"""rv-strut4: independent tiling test for a STRUT-4 certificate (different method from both s12a checkers).
(1) exact volume sum with Python integers == (2^40)^9; (2) all leaves inside the root and non-degenerate;
(3) M random integer points of [0,2^40)^9 (plus the 2^9 root corners shifted inside): each must be contained in
EXACTLY one half-open leaf [a,b) (tests both cover and non-overlap at those points); (4) duplicate-leaf test by hashing.
Exit 0 iff all pass.   Usage: tiling_indep.py cert.npz M seed
"""
import sys, json, time, math
import numpy as np
path, M, seed = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
t0 = time.process_time()
Z = np.load(path)
A = Z["a"].astype(np.int64); B = Z["b"].astype(np.int64)
full = 1 << 40
res = {"cert": path, "leaves": int(len(A))}
res["inside_root"] = bool(np.all(A >= 0) and np.all(B <= full) and np.all(A < B))
W = [(B[:, k] - A[:, k]).tolist() for k in range(9)]
vol = sum(math.prod(r) for r in zip(*W))
res["volume_exact"] = (vol == full ** 9)
res["volume_ratio_minus_1"] = float((vol - full ** 9) / full ** 9)
# duplicates
h = np.zeros(len(A), np.int64)
for k in range(9):
    h = h * 1000003 + A[:, k] * 7 + B[:, k] * 13
    h &= (1 << 62) - 1
u, cnt = np.unique(h, return_counts=True)
dup = 0
if (cnt > 1).any():
    for hv in u[cnt > 1]:
        idx = np.where(h == hv)[0]
        rows = np.concatenate([A[idx], B[idx]], 1)
        dup += len(rows) - len(np.unique(rows, axis=0))
res["duplicate_leaves"] = int(dup)
rng = np.random.default_rng(seed)
pts = rng.integers(0, full, (M, 9), dtype=np.int64)
corners = np.array([[(full - 1) if (i >> k) & 1 else 0 for k in range(9)] for i in range(512)], np.int64)
pts = np.concatenate([pts, corners], 0)
counts = np.zeros(len(pts), np.int64)
for i, p in enumerate(pts):
    counts[i] = int(np.count_nonzero(np.all((A <= p) & (p < B), axis=1)))
res["points"] = int(len(pts)); res["points_covered_once"] = int((counts == 1).sum())
res["points_uncovered"] = int((counts == 0).sum()); res["points_multiply_covered"] = int((counts > 1).sum())
res["cpu_s"] = round(time.process_time() - t0, 1)
res["exit"] = 0 if (res["inside_root"] and res["volume_exact"] and dup == 0 and res["points_covered_once"] == len(pts)) else 1
print(json.dumps(res))
sys.exit(res["exit"])
