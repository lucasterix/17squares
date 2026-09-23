#!/usr/bin/env python3
"""Exact (Fraction) checks for resolver finding M10: lem:pinnedcols, the phase a = inf T.

Target: archive/legacy_workspace/SOLUTION.tex lines 1341-1357 (read-only).
Replay (from the worktree root):
    /opt/homebrew/bin/python3 teams/team-a/runs/20260923-01/resolve/verify-manuscript-repairs-f5/m10_check.py
All arithmetic is exact (fractions.Fraction). No floats are used except in the printout of E1 decimals,
which is labelled. Parts B and C are INTERVAL-DATA MODELS: they satisfy the standing interval
assumptions of the subsection (A_j = (x_j - f_j/2, x_j + f_j/2) with f_j = w_j - gamma(w_j^2 - 1),
1 <= w_j, w_j^2 <= 2, f_1 + f_2 > D, A_j in [ks, (k+1)s + d]). They are NOT packings, and they do not
claim that the same-cell regime is realised (Theorem thm:samecell says it is not). They only show
that the written case split does not cover a = inf T, and that the strict displayed inequality is
false there when k - k' = 1.
"""
from fractions import Fraction as F
import json, os, sys

L0 = F(11689, 2500)
s = F(3937, 4000)
d = L0 - 4 * s
gam = L0 - 4
D = s + d
assert d == F(3693, 5000) and gam == F(1689, 2500) and D == F(34457, 20000)

ok = True
def check(name, cond):
    global ok
    ok = ok and bool(cond)
    print(("PASS " if cond else "FAIL ") + name)

# ---------------- Part A: constants used by the step ----------------
print("== Part A: constants ==")
check("d < s (I = (d,s) is nonempty)", d < s)
check("4s < L0 < 5s", 4 * s < L0 < 5 * s)
check("s - gamma/2 = 12929/20000 > 0 (so gamma/2 < s, which gives strictness)",
      s - gam / 2 == F(12929, 20000) and s - gam / 2 > 0)
check("(gamma+d)^2 = (7071/5000)^2 < 2 (so f_j >= sqrt2-gamma > d)",
      (gam + d) == F(7071, 5000) and (gam + d) ** 2 < 2)

def f_of(w):
    return w - gam * (w * w - 1)

def C(k):
    return (k * s + d, (k + 1) * s)

def T_of(A1, A2, k):
    """T = ((A1 u A2) cap C_k) - ks, for overlapping open intervals A1, A2."""
    lo = min(A1[0], A2[0]); hi = max(A1[1], A2[1])
    assert max(A1[0], A2[0]) < min(A1[1], A2[1]), "A1, A2 must overlap"
    c0, c1 = C(k)
    L, R = max(lo, c0), min(hi, c1)
    assert L < R, "union must meet C_k"
    return (L - k * s, R - k * s), lo, hi

def model(k, w1, w2, left1, left2):
    f1, f2 = f_of(w1), f_of(w2)
    A1 = (left1, left1 + f1); A2 = (left2, left2 + f2)
    x1, x2 = left1 + f1 / 2, left2 + f2 / 2
    return dict(w=(w1, w2), f=(f1, f2), A=(A1, A2), x=(x1, x2))

def standing(m, k):
    (w1, w2), (f1, f2), (A1, A2) = m["w"], m["f"], m["A"]
    conds = [1 <= w1, w1 * w1 <= 2, 1 <= w2, w2 * w2 <= 2, f1 + f2 > D]
    for A in (A1, A2):
        conds.append(k * s <= A[0] and A[1] <= (k + 1) * s + d)
        conds.append(0 < A[0] and A[1] < L0)
    return all(conds)

# ---------------- Part B: left case k' < k, the phase a = inf T ----------------
print("== Part B: case k' < k at a = inf T (interval-data model, not a packing) ==")
k = 1
w1 = w2 = F(21, 20)
left1 = k * s + d + F(1, 1000)
left2 = left1 + F(1, 1000)
m = model(k, w1, w2, left1, left2)
check("model B satisfies the standing interval assumptions", standing(m, k))
(T, lo, hi) = T_of(*m["A"], k)
infT = T[0]
check("inf T > d in model B", infT > d)
check("inf T + ks = min_i(x_i - f_i/2)", infT + k * s == lo == min(m["x"][i] - m["f"][i] / 2 for i in (0, 1)))
a = infT
kp = 0
probe = a + kp * s
check("a = inf T lies in I = (d,s)", d < a < s)
check("a = inf T > inf T is FALSE (first branch does not apply)", not (a > infT))
check("a = inf T < inf T is FALSE (second branch, as written, does not apply)", not (a < infT))
check("displayed strict bound a+k's < min_i(x_i-f_i/2)-s is FALSE at a=inf T, k-k'=1",
      not (probe < lo - s) and probe == lo - s)
check("repaired non-strict bound a+k's <= inf T+ks-s = min_i(x_i-f_i/2)-s holds",
      probe <= infT + k * s - s == lo - s)
for i in (0, 1):
    xl = m["x"][i] - m["w"][i] / 2
    check(f"left end x_{i+1}-w_{i+1}/2 > min_i(x_i-f_i/2)-s, strictly (model B)", xl > lo - s)
    check(f"probe a+k's < x_{i+1}-w_{i+1}/2 (column strictly left of square {i+1})", probe < xl)

# identity for general k, k': a + k's - (inf T + ks - s) = (k' - k + 1) s at a = inf T
print("== Part B': identity (k'-k+1)s over all k in 1..3, k' < k ==")
allid = True
for kk in range(1, 4):
    for kpp in range(0, kk):
        diff = (infT + kpp * s) - (infT + kk * s - s)
        allid &= (diff == (kpp - kk + 1) * s) and (diff <= 0) and ((diff == 0) == (kpp == kk - 1))
check("a=inf T: a+k's-(inf T+ks-s) = (k'-k+1)s <= 0, equality iff k-k'=1", allid)

# ---------------- Part C: right case k' > k, the phase a = sup T ----------------
print("== Part C: symmetric case k' > k at a = sup T (interval-data model, not a packing) ==")
k = 1
left1 = k * s + F(2, 1000)
left2 = left1 + F(1, 1000)
m = model(k, w1, w2, left1, left2)
check("model C satisfies the standing interval assumptions", standing(m, k))
(T, lo, hi) = T_of(*m["A"], k)
supT = T[1]
check("sup T < s in model C", supT < s)
check("sup T + ks = max_i(x_i + f_i/2)", supT + k * s == hi)
a = supT
kp = 2
probe = a + kp * s
check("strict mirror bound a+k's > max_i(x_i+f_i/2)+s is FALSE at a=sup T, k'-k=1",
      not (probe > hi + s) and probe == hi + s)
for i in (0, 1):
    xr = m["x"][i] + m["w"][i] / 2
    check(f"right end x_{i+1}+w_{i+1}/2 < max_i(x_i+f_i/2)+s, strictly (model C)", xr < hi + s)
    check(f"probe a+k's > x_{i+1}+w_{i+1}/2 (column strictly right of square {i+1})", probe > xr)

# ---------------- Part D: the algebraic step w - f = gamma(w^2-1) <= gamma ----------------
print("== Part D: w - f = gamma(w^2 - 1) <= gamma on [1, sqrt2] (identity plus exact samples) ==")
samp = [F(1), F(21, 20), F(6, 5), F(4, 3), F(1414, 1000), F(14142135, 10000000)]
check("identity and bound at rational samples with w^2 <= 2",
      all(w * w <= 2 and w - f_of(w) == gam * (w * w - 1) and w - f_of(w) <= gam and (w - f_of(w)) / 2 < s
          for w in samp))

# ---------------- Part E: negative control E1 (information only) ----------------
print("== Part E: E1 negative control (the repair changes no statement) ==")
p = os.path.join(os.path.dirname(__file__), "..", "..", "..", "..", "..", "..",
                 "archive", "legacy_workspace", "candidate_data.json")
p = os.path.normpath(p)
try:
    E = json.load(open(p))
    Lx = F(E["L"])
    big = small = unclear = 0
    thr_hi = F(1, 32)                      # sin(1/32) <= 1/32
    thr_lo = F(1, 32) - F(1, 32) ** 3 / 6  # sin(1/32) >= 1/32 - (1/32)^3/6
    for q in E["squares"]:
        c, sn = F(q["cos"]), F(q["sin"])
        s2 = abs(2 * c * sn)  # = sin(2 tau) for the archived decimal rotation
        if s2 > thr_hi: big += 1
        elif s2 < thr_lo: small += 1
        else: unclear += 1
    print(f"E1 decimal L = {float(Lx):.12f} (< V: {Lx < L0}); tilts > 1/64: {big}, <= 1/64: {small}, "
          f"unclear: {unclear}")
    check("E1 L < V", Lx < L0)
except FileNotFoundError:
    print("E1 file not found (information only)")

print("OVERALL:", "PASS" if ok else "FAIL")
sys.exit(0 if ok else 1)
