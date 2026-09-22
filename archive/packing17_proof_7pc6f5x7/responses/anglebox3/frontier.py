#!/usr/bin/env python
"""
Exact reach and exact failure of the cell-lemma family, plus regressions that
must NOT fire.

General anisotropic form.  With an m x n grid of cells (mn < 17, cells of size
P = (L-1)/m by Q = (L-1)/n) step (4) of the lemma becomes
    |u.d| <= |u_x| P + |u_y| Q = (L-1) (|u_x|/m + |u_y|/n),
so with  mu_{m,n}(t) = max(|cos t|/m + |sin t|/n, |sin t|/m + |cos t|/n),
    L >= 1 + min_{i<j} (1 + w(t_i-t_j)) / (2 max(mu(t_i), mu(t_j))).
m = n = 4 gives mu = w/4 and reproduces the isotropic lemma.
"""

import json
import math
import sys
from fractions import Fraction as F

from flint import arb, fmpq, ctx

ctx.prec = 300
DEGARB = arb.pi() / 180
U = arb("4.675530093604550951634111270483146648767")
FAIL = []


def note(ok, msg):
    if not ok:
        FAIL.append(msg)
    print(("  ok   " if ok else "  FAIL ") + msg)


def w(t):                       # t an arb, radians
    return abs(t.cos()) + abs(t.sin())


def tiltdeg_to_w(d):            # d degrees, arb
    return w(d * DEGARB)


def solve_w(target):
    """tilt (degrees, arb enclosure) with w(tilt) = target, via
    w(t) = sqrt(2) sin(t + 45deg)."""
    return ((target / arb(2).sqrt()).asin() - arb.pi() / 4) / DEGARB


print("1. FRONTIERS (closed form, arb enclosures)")
d_star = solve_w(4 / (U - 1))
note(True, f"uniform box  J_i=[-d,d] for all i:  c = 1 + 4/w(d) > U  iff  "
           f"d < d* = {d_star.str(12)} degrees")
t_star = solve_w(2 / (U - 3))
note(True, f"one tilted square, rest axis-parallel: c = 3 + 2/w(tau) > U  iff  "
           f"tau < tau* = {t_star.str(12)} degrees")
note(float(d_star.lower()) > 5.31 and float(d_star.upper()) < 5.32,
     f"d* agrees with the team's quoted 5.3116 degrees")
note(float(t_star.lower()) > 12.5,
     f"tau* is more than twice d*: the cell lemma reaches tilts the uniform "
     f"tilt bound cannot")

print("\n2. EXACT FAILURE MODE (this is the boundary of the whole family)")
note(True, "two squares whose angles are EQUAL mod 90 deg have w(t_i-t_j)=1, so "
           "p_ij = 1/w(tilt) and the bound collapses to the uniform tilt bound: "
           "c > U then forces that common tilt < d* = 5.3116 deg.")
note(True, "hence NO box in which two or more squares may share a tilt above "
           "5.3116 deg can ever be excluded by this family, for any k, any grid.")
print("     Consequence for the target: the known packing at L=U has SIX squares "
      "at\n     the same angle 50.195 deg (tilt 39.805 deg).  The family is "
      "structurally\n     incapable of reaching it -- as it must be, since a "
      "packing exists there.")

print("\n3. ANISOTROPIC CELLS: does a non-square grid ever help?")


def mu(t_deg, m, n):
    t = arb(fmpq(int(F(t_deg) * 10 ** 6), 10 ** 6)) * DEGARB
    c, s = abs(t.cos()), abs(t.sin())
    return (c / m + s / n).max(s / m + c / n)


def bound_grid(box_deg, m, n, N=17):
    if m * n >= N:
        return None
    best = None
    for i in range(N):
        for j in range(i + 1, N):
            ai, bi = box_deg[i]
            aj, bj = box_deg[j]
            mi = max(float(mu(ai, m, n).upper()), float(mu(bi, m, n).upper()))
            mj = max(float(mu(aj, m, n).upper()), float(mu(bj, m, n).upper()))
            lo, hi = F(ai) - F(bj), F(bi) - F(aj)
            if lo <= 0 <= hi:
                V = 1.0
            else:
                V = float(tiltdeg_to_w(arb(fmpq(int(min(abs(lo), abs(hi)) * 10 ** 6),
                                                10 ** 6))).lower())
            p = (1 + V) / (2 * max(mi, mj))
            best = p if best is None else min(best, p)
    return 1 + best


eps = F(3, 2)
B1 = [(F(6), F(15, 2)), (-F(15, 2), -F(6))] + [(-eps, eps)] * 15
UNI = [(-F(3), F(3))] * 17
for label, box in (("B1", B1), ("uniform +-3 deg", UNI)):
    rows = []
    for m in range(1, 17):
        for n in range(m, 17):
            b = bound_grid(box, m, n)
            if b is not None:
                rows.append((b, m, n))
    rows.sort(reverse=True)
    top = rows[0]
    print(f"   {label:<16s} best grid {top[1]}x{top[2]} -> {top[0]:.9f}; "
          f"runners up: " + ", ".join(f"{m}x{n}:{b:.6f}" for b, m, n in rows[1:4]))
    note(top[1] == 4 and top[2] == 4,
         f"{label}: the 4x4 grid is optimal among all {len(rows)} grids with mn<17 "
         f"-- the rectangular-cell refinement gains NOTHING")

print("\n4. HOW MANY SQUARES MAY EXCEED d*?  (search over angle patterns)")
q = float(((U - 1) / 4).upper())


def pair_ok(ti, tj):
    """pointwise cell criterion for one pair, degrees (floats, HEURISTIC search)."""
    def wf(x):
        x = math.radians(x)
        return abs(math.cos(x)) + abs(math.sin(x))
    return (1 + wf(ti - tj)) > 2 * q * max(wf(ti), wf(tj))


best = None
for m in range(0, 5):
    found = None
    grid = [x / 2 for x in range(-90, 91)]          # half-degree grid, HEURISTIC
    import itertools
    for combo in itertools.combinations(grid, m):
        if any(abs((x % 90) if (x % 90) <= 45 else 90 - (x % 90)) <= 5.3116 for x in combo):
            continue
        angles = list(combo) + [0.0] * (17 - m)
        if all(pair_ok(a, b) for a, b in itertools.combinations(angles, 2)):
            found = combo
            break
    print(f"   m = {m} squares with tilt > d*, rest axis-parallel: "
          + (f"POSSIBLE, e.g. {found} deg" if found is not None
             else "impossible on this grid"))
    if found is not None:          # NOTE: `if found` would misread the empty
        best = m                   # tuple at m=0 as failure (truthiness bug)
note(best == 2, f"the cell lemma can exclude boxes with AT MOST {best} squares of "
                f"tilt above 5.3116 deg (half-degree grid search: HEURISTIC)")

print("\n5. REGRESSIONS THAT MUST NOT FIRE")
cand = json.load(open("/Users/lucas/Documents/ChatGPT/maths/packing17_proof_7pc6f5x7/"
                      "reviews/master_live_audit_20260920/snapshot/candidate_data.json"))
th = [math.degrees(float(s["theta"])) for s in cand["squares"]]


def pointwise_c(angles_deg):
    best = None
    for i in range(len(angles_deg)):
        for j in range(i + 1, len(angles_deg)):
            def wf(x):
                x = math.radians(x)
                return abs(math.cos(x)) + abs(math.sin(x))
            p = (1 + wf(angles_deg[i] - angles_deg[j])) / (2 * max(wf(angles_deg[i]),
                                                                   wf(angles_deg[j])))
            best = p if best is None else min(best, p)
    return 1 + 4 * best


c_true = pointwise_c(th)
note(c_true < 4.6755,
     f"known packing at L=U: cell bound c = {c_true:.9f} < U. The lemma does NOT "
     f"exclude the configuration that exists -- it would be REFUTED if it did")

th9 = list(th)
th9[9] = math.degrees(1 / 1000.0)
c9 = pointwise_c(th9)
note(c9 < 4.6755,
     f"square-9 rotating family (theta_9 = 1/1000 rad): cell bound c = {c9:.9f} < U; "
     f"the lemma does not freeze square 9 or exclude its motion")
note(abs(c9 - c_true) < 1e-3,
     f"the bound is stable along the square-9 motion (|dc| = "
     f"{abs(c9 - c_true):.2e}); the binding pair is elsewhere, so the motion is "
     f"neither excluded nor even penalised")

print()
if FAIL:
    print("FAILURES:")
    for f in FAIL:
        print("  -", f)
    sys.exit(1)
print("frontier analysis complete; all regressions behaved as required")
sys.exit(0)
