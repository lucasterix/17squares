#!/usr/bin/env python3
"""audit_statement.py -- wp147-kernel-audit (Team A run 20260923-02), items 1, 2 and 4.

Own code; imports NOTHING from wp_indep.py or the producer.  Exact integers /
fractions.Fraction only.

Checks
 S1  certificate identity: sha256 equals PROVENANCE.json at 04b96a7 (read from
     the kernel's frozen copy and compared to the literal pinned hash).
 S2  own parse; L' = Lint/2^K == 147/32; W0 >= 1; all weights >= 1; points in
     [0,L']^2; distinct; total < 17 W0.
 S3  invariance of the weighted set under EACH of the 8 symmetries of the
     square [0,L']^2, generated here as all signed permutation matrices A with
     b chosen so that g maps the square onto itself (no hand-written list).
 S4  the rotation rule g S(c,theta) = S(g c, det(A) theta) for all 8 A, checked
     exactly at 50 random Pythagorean angles: A R_theta A^-1 == R_{det A theta}.
 S5  top grid: the kernel's recorded parameters define breakpoints; own
     recomputation shows the 20x20x8 closed boxes tile [1/2,L'/2]^2 x [0,1]
     (consecutive breakpoints, first = lo, last = hi) and the index map is a
     bijection onto 0..3199.
 S6  root-EMPTY tasks: (i) own exact test "box meets Omega" (Omega = required
     placements) iff x1 >= r(m0) and y1 >= r(m0) (r nondecreasing);
     (ii) the kernel's floor clip; (iii) the author's full run per_task entries
     with nodes == 1 and no slack.  Reports the three counts and inclusions.
Replay: /opt/homebrew/bin/python3 audit_statement.py   (from this directory)
"""
import hashlib
import itertools
import json
import math
import os
import random
import sys
from fractions import Fraction as F

HERE = os.path.dirname(os.path.abspath(__file__))
RUN = os.path.dirname(HERE)
CERT = os.path.join(RUN, "wp147-kernel", "inputs", "WP_L1176_256.txt")
FULL = os.path.join(RUN, "wp147-kernel", "out", "full_author_run.json")
PINNED = "b91dc884d03bf37afb95693596fb163094d0dccad32d2d43f41054e9125d588f"

out = {"checks": {}}
fails = []


def rec(name, ok, info=None):
    out["checks"][name] = {"ok": bool(ok), "info": info}
    print(("PASS " if ok else "FAIL ") + name + ("" if info is None else "  " + str(info)))
    if not ok:
        fails.append(name)


raw = open(CERT, "rb").read()
sha = hashlib.sha256(raw).hexdigest()
rec("S1-certificate-sha256-pinned", sha == PINNED, sha)

toks = raw.decode("ascii").split()
vals = [int(t) for t in toks]
K, Lint, W0, n = vals[:4]
assert len(vals) == 4 + 3 * n
pts = [tuple(vals[4 + 3 * i: 7 + 3 * i]) for i in range(n)]
Lp = F(Lint, 2 ** K)
rec("S2-Lprime-equals-147/32", Lp == F(147, 32), str(Lp))
rec("S2-W0-positive", W0 >= 1, W0)
rec("S2-weights-positive", all(w >= 1 for (_, _, w) in pts))
rec("S2-points-in-square", all(0 <= x <= Lint and 0 <= y <= Lint for (x, y, _) in pts))
rec("S2-points-distinct", len({(x, y) for (x, y, _) in pts}) == n, n)
tot = sum(w for (_, _, w) in pts)
rec("S2-total-lt-17W0", tot < 17 * W0, "%d < %d, deficit %d" % (tot, 17 * W0, 17 * W0 - tot))

# S3: generate the 8 symmetries from signed permutation matrices
wmap = {(x, y): w for (x, y, w) in pts}
mats = []
for perm in ((0, 1), (1, 0)):
    for sx in (1, -1):
        for sy in (1, -1):
            A = [[0, 0], [0, 0]]
            A[0][perm[0]] = sx
            A[1][perm[1]] = sy
            mats.append(A)
sym_ok = []
for A in mats:
    # g(x) = A x + b maps [0,Lint]^2 onto itself: b_i = Lint if row i has a -1 else 0
    b = [Lint if min(A[i]) < 0 else 0 for i in range(2)]
    def g(x, y, A=A, b=b):
        return (A[0][0] * x + A[0][1] * y + b[0], A[1][0] * x + A[1][1] * y + b[1])
    corners = {g(0, 0), g(Lint, 0), g(0, Lint), g(Lint, Lint)}
    assert corners == {(0, 0), (Lint, 0), (0, Lint), (Lint, Lint)}
    ok = all(wmap.get(g(x, y)) == w for (x, y, w) in pts)
    sym_ok.append(ok)
rec("S3-invariant-under-each-of-8-symmetries", all(sym_ok) and len(mats) == 8, sym_ok)

# S4: A R_theta A^-1 = R_{det A theta} at Pythagorean angles
rng = random.Random(20260923)
bad = 0
for _ in range(50):
    t = F(rng.randint(-1000, 1000), rng.randint(1, 1000))
    co, si = (1 - t * t) / (1 + t * t), 2 * t / (1 + t * t)
    for A in mats:
        det = A[0][0] * A[1][1] - A[0][1] * A[1][0]
        Ainv = [[A[0][0], A[1][0]], [A[0][1], A[1][1]]]  # orthogonal: inverse = transpose
        R = [[co, -si], [si, co]]
        Rd = [[co, -det * si], [det * si, co]]
        M = [[sum(A[i][k] * R[k][j] for k in range(2)) for j in range(2)] for i in range(2)]
        M = [[sum(M[i][k] * Ainv[k][j] for k in range(2)) for j in range(2)] for i in range(2)]
        if M != Rd:
            bad += 1
rec("S4-conjugation-rule-8-matrices-50-angles", bad == 0, bad)

# S5: top grid (parameters as recorded in the author's full run)
full = json.load(open(FULL))
params = full["params"]
rec("S5-recorded-params-default", params == {"grid": [20, 20, 8], "extra_s": 36, "t_bits": 48,
                                             "split_kappa": [3, 4], "min_log2": 32,
                                             "node_budget": 2000000}, params)
gx, gy, gm = params["grid"]
S = K + params["extra_s"]
T = params["t_bits"]
lo = 2 ** (S - 1)                      # 1/2
hi = Lint * 2 ** (S - K) // 2          # L'/2 (exact: S-K >= 1)
assert F(hi, 2 ** S) == Lp / 2 and F(lo, 2 ** S) == F(1, 2)
bx = [lo + (hi - lo) * i // gx for i in range(gx + 1)]
by = [lo + (hi - lo) * i // gy for i in range(gy + 1)]
bm = [2 ** T * i // gm for i in range(gm + 1)]
tile = (bx[0] == lo and bx[-1] == hi and by[0] == lo and by[-1] == hi and bm[0] == 0
        and bm[-1] == 2 ** T and all(bx[i] <= bx[i + 1] for i in range(gx))
        and all(by[i] <= by[i + 1] for i in range(gy)) and all(bm[i] <= bm[i + 1] for i in range(gm)))
rec("S5-breakpoints-tile-domain", tile)
idx = set()
boxes = {}
for ix in range(gx):
    for iy in range(gy):
        for im in range(gm):
            i = (ix * gy + iy) * gm + im
            idx.add(i)
            boxes[i] = (bx[ix], bx[ix + 1], by[iy], by[iy + 1], bm[im], bm[im + 1])
rec("S5-index-bijection-0..N-1", idx == set(range(gx * gy * gm)) and len(idx) == 3200, len(idx))


# S6: root-empty tasks
def r_exact_ge(v, m):
    """v >= r(m) for Fractions v >= 0, 0 <= m <= 1: 4 v^2 (1+m^2) >= (1+m)^2."""
    return v >= 0 and 4 * v * v * (1 + m * m) >= (1 + m) ** 2


outside_exact = set()
kernel_floor_empty = set()
for i, (x0, x1, y0, y1, m0, m1) in boxes.items():
    m = F(m0, 2 ** T)
    # box meets Omega iff there are c_x in [x0,x1], c_y in [y0,y1], mm in [m0,m1] with
    # c_x, c_y >= r(mm) (upper bounds c <= L'/2 hold on the domain); r nondecreasing,
    # so iff x1 >= r(m0) and y1 >= r(m0).
    if not (r_exact_ge(F(x1, 2 ** S), m) and r_exact_ge(F(y1, 2 ** S), m)):
        outside_exact.add(i)
    num = 2 ** (2 * S) * (2 ** T + m0) ** 2
    den = 4 * (2 ** (2 * T) + m0 * m0)
    R = math.isqrt(num // den)
    # own check that R = floor(2^S r(m0)): R^2 <= x < (R+1)^2 with x = num/den
    assert R * R * den <= num < (R + 1) * (R + 1) * den
    if x1 < R or y1 < R:
        kernel_floor_empty.add(i)
full_root_empty = {t for (t, st, nd, sl) in full["per_task"] if nd == 1 and sl is None}
full_root_closed = {t for (t, st, nd, sl) in full["per_task"] if nd == 1 and sl is not None}
rec("S6-kernel-root-empty-subset-of-exact-outside", kernel_floor_empty <= outside_exact,
    "kernel %d, exact outside %d" % (len(kernel_floor_empty), len(outside_exact)))
rec("S6-author-run-root-empty-equals-kernel-floor-empty", full_root_empty == kernel_floor_empty,
    "author-run root-empty %d" % len(full_root_empty))
rec("S6-count-345", len(kernel_floor_empty) == 345 and len(outside_exact) == 345,
    (len(kernel_floor_empty), len(outside_exact)))
out["counts"] = {"root_empty_kernel": len(kernel_floor_empty), "outside_exact": len(outside_exact),
                 "root_closed": len(full_root_closed),
                 "root_finished": len(full_root_closed) + len(full_root_empty)}
print("root closed %d, root finished %d" % (len(full_root_closed), len(full_root_closed) + len(full_root_empty)))
out["certificate"] = {"sha256": sha, "K": K, "Lint": Lint, "L": str(Lp), "W0": W0, "n": n,
                      "total": tot}
out["verdict"] = "PASS" if not fails else "FAIL"
with open(os.path.join(HERE, "audit_statement_out.json"), "w") as f:
    json.dump(out, f, indent=1, sort_keys=True)
print("AUDIT-STATEMENT %s (%d checks, %d fail)" % (out["verdict"], len(out["checks"]), len(fails)))
sys.exit(0 if not fails else 1)
