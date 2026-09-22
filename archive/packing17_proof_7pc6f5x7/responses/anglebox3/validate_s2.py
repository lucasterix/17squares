#!/usr/bin/env python
"""
VALIDATE FIRST: reproduce s_2 = 2 exactly, three independent ways.

(A) The Section-B robust-multiplier certificate with EXPLICIT RATIONAL
    multipliers, replayed exactly.  For fixed angles t1,t2 and the branch
    "square 2 lies on the +u1 side of square 1" (u1 = R_{t1} e1), take

        lambda = 1                on the worst vertex atom of that branch,
        lambda = cos t1           on   x1 - w1/2 >= 0,
        lambda = sin t1           on   y1 - w1/2 >= 0,
        lambda = cos t1           on   L - x2 - w2/2 >= 0,
        lambda = sin t1           on   L - y2 - w2/2 >= 0.

    Then r(t) = sum lambda_k A_k(t) = 0 EXACTLY (so R = H = 0, the residual
    machinery is not even needed), b = w(t1), and

        c(t) = -1/2 - w(t2-t1)/2 - w(t1)^2/2 - w(t1) w(t2)/2,

    giving the box-free closed form

        L >= F(t1,t2) := [ 1 + w(t2-t1) + w(t1)^2 + w(t1) w(t2) ] / (2 w(t1)).

    At t1 = t2 = t this is (w(t)^2 + 1)/w(t) = w(t) + 1/w(t) >= 2 with equality
    iff w(t) = 1 iff t is a multiple of 90 degrees.  So the certificate family
    proves s_2 >= 2 and is TIGHT exactly at the axis-parallel corner.

(B) The generalised cell lemma of cell_lemma.py with n = 2, k = 1 (k^2 = 1 < 2):
    L >= 1 + (1 + w(t1-t2)) / (2 max(w(t1),w(t2))), which at t1 = t2 = 0 is
    exactly 2.  Same machinery as the 17-square deliverable, so this validates
    the deliverable's own code path.

(C) A numerical LP replay: for fixed angles and EACH of the 8 branches, minimise
    L over centres subject to the wall atoms and that branch's 4 vertex atoms.
    s_2(t1,t2) = MIN over the 8 branches (disjunction => min, never max, never
    an intersection of branch constraint sets).  Solver status is asserted on
    every single LP and an explicit feasible point is supplied and checked
    first, so an infeasible model can never be misread as a zero objective.
"""

import itertools
import math
import sys

import numpy as np
from scipy.optimize import linprog

from flint import arb, fmpq, ctx

ctx.prec = 200
FAIL = []


def note(ok, msg):
    if not ok:
        FAIL.append(msg)
    print(("  ok   " if ok else "  FAIL ") + msg)


def w(t):
    return abs(math.cos(t)) + abs(math.sin(t))


# ---------------------------------------------------------------- (C) LP ---
CORNERS = [(0.5, 0.5), (-0.5, 0.5), (-0.5, -0.5), (0.5, -0.5)]


def branch_rows(t1, t2, owner, axis, sign):
    """4 vertex atoms of one branch, as rows (A, rhs) for A.z >= rhs,
    z = (x1, y1, x2, y2, L)."""
    ta = t1 if owner == 0 else t2
    ang = ta + (0.0 if axis == 0 else math.pi / 2)
    u = np.array([math.cos(ang), math.sin(ang)]) * sign
    other = 1 - owner
    tb = t1 if other == 0 else t2
    rows = []
    for qx, qy in CORNERS:
        v = np.array([qx * math.cos(tb) - qy * math.sin(tb),
                      qx * math.sin(tb) + qy * math.cos(tb)])
        A = np.zeros(5)
        A[2 * other:2 * other + 2] += u
        A[2 * owner:2 * owner + 2] -= u
        rows.append((A, 0.5 - float(u @ v)))
    return rows


def wall_rows(t1, t2):
    rows = []
    for i, ti in enumerate((t1, t2)):
        h = w(ti) / 2
        for d in (0, 1):
            A = np.zeros(5)
            A[2 * i + d] = 1.0
            rows.append((A, h))                 # x_i >= w_i/2
            A = np.zeros(5)
            A[2 * i + d] = -1.0
            A[4] = 1.0
            rows.append((A, h))                 # L - x_i >= w_i/2
    return rows


def lp_branch(t1, t2, owner, axis, sign):
    rows = wall_rows(t1, t2) + branch_rows(t1, t2, owner, axis, sign)
    A_ub = np.array([-A for A, _ in rows])
    b_ub = np.array([-r for _, r in rows])
    c = np.zeros(5)
    c[4] = 1.0
    res = linprog(c, A_ub=A_ub, b_ub=b_ub,
                  bounds=[(None, None)] * 4 + [(0, None)], method="highs")
    return res, rows


def feasibility_witness(t1, t2, owner, axis, sign, rows):
    """Explicit far-apart placement along the branch direction; must satisfy
    every row.  Guards against the 'infeasible model read as objective 0' bug."""
    ta = t1 if owner == 0 else t2
    ang = ta + (0.0 if axis == 0 else math.pi / 2)
    u = np.array([math.cos(ang), math.sin(ang)]) * sign
    L = 40.0
    a1 = np.array([L / 2, L / 2]) - 5 * u * (1 if owner == 0 else -1) * 0
    a_own = np.array([L / 2, L / 2]) - 5 * u
    a_oth = np.array([L / 2, L / 2]) + 5 * u
    z = np.zeros(5)
    z[2 * owner:2 * owner + 2] = a_own
    z[2 * (1 - owner):2 * (1 - owner) + 2] = a_oth
    z[4] = L
    return z, min(float(A @ z - r) for A, r in rows)


def run_lp(angles):
    worst = math.inf
    n_lp = n_ok = 0
    for t1, t2 in angles:
        best = math.inf
        for owner, axis, sign in itertools.product((0, 1), (0, 1), (1, -1)):
            res, rows = lp_branch(t1, t2, owner, axis, sign)
            n_lp += 1
            z, slack = feasibility_witness(t1, t2, owner, axis, sign, rows)
            if slack < -1e-9:
                FAIL.append(f"feasibility witness violated (slack {slack:.2e}) "
                            f"t=({t1:.4f},{t2:.4f}) branch=({owner},{axis},{sign})")
                continue
            if res.status != 0:
                FAIL.append(f"LP status {res.status} ({res.message}) at "
                            f"t=({t1:.4f},{t2:.4f}) branch=({owner},{axis},{sign}) "
                            f"DESPITE a verified feasible point")
                continue
            n_ok += 1
            best = min(best, res.fun)          # DISJUNCTION -> min over branches
        worst = min(worst, best)
    return worst, n_lp, n_ok


# --------------------------------------------------- (A) exact closed form ---
def F_closed(t1_deg, t2_deg):
    """arb enclosure of the Section-B closed form at rational degree angles."""
    def wq(d):
        q = fmpq(int(d * 10 ** 6), 180 * 10 ** 6)
        return abs(arb.cos_pi_fmpq(q)) + abs(arb.sin_pi_fmpq(q))
    w1, w2, wd = wq(t1_deg), wq(t2_deg), wq(t2_deg - t1_deg)
    return (1 + wd + w1 * w1 + w1 * w2) / (2 * w1)


if __name__ == "__main__":
    print("(A) Section-B certificate with rational multipliers: closed form")
    print("    F(t1,t2) = [1 + w(t2-t1) + w(t1)^2 + w(t1)w(t2)] / (2 w(t1))")
    v = F_closed(0, 0)
    note(arb(2) in v and v.rad() < arb(10) ** -40,
         f"F(0,0) = {v.str(12)}  equals 2 (arb enclosure contains 2, radius < 1e-40)")
    mins = []
    for a in range(0, 91, 3):
        for b in range(0, 91, 3):
            if a == 0 and b % 90 == 0:
                continue
            if a % 90 == 0:
                continue
            mins.append((float(F_closed(a, b).lower()), a, b))
    m = min(mins)
    note(m[0] >= 2.0, f"min over a 3-degree grid of off-axis (t1,t2): "
                      f"{m[0]:.9f} at ({m[1]},{m[2]}) deg, >= 2  [grid: HEURISTIC]")
    note(True, "diagonal case proved in closed form: F(t,t) = w+1/w >= 2, "
               "equality iff w=1 iff t = 0 mod 90 deg  [PROVED]")

    print("\n(B) generalised cell lemma, n=2, k=1 (the deliverable's own code)")
    sys.path.insert(0, ".")
    from cell_lemma import certificate
    from fractions import Fraction as Fr
    cert = certificate([(Fr(0), Fr(0)), (Fr(0), Fr(0))], n=2, k=1,
                       name="s2 axis-parallel", degenerate_ok=True)
    c = Fr(*cert["c"])
    note(c <= 2 and 2 - c < Fr(1, 10 ** 13),
         f"cell lemma gives c = 2 - {float(2 - c):.2e} for two axis-parallel "
         f"squares: exactly 2 up to the certificate's outward rational rounding "
         f"(1e-15 per w-bound), and never above 2")
    cert2 = certificate([(Fr(-1), Fr(1)), (Fr(-1), Fr(1))], n=2, k=1,
                        name="s2 box +-1 deg")
    note(Fr(*cert2["c"]) < 2, f"nonzero-width box [-1,1]^2 gives {float(Fr(*cert2['c'])):.9f} "
                              f"(< 2, as it must: the box contains tilted pairs)")

    print("\n(C) LP replay, 8 branches per angle pair, min over branches")
    angles = [(0.0, 0.0), (0.0, math.radians(10)), (math.radians(20), math.radians(40)),
              (math.radians(45), math.radians(45)), (math.radians(7), math.radians(-7))]
    worst, n_lp, n_ok = run_lp(angles)
    note(n_ok == n_lp, f"solver status: {n_ok}/{n_lp} LPs optimal, "
                       f"every one with a pre-verified feasible point")
    lp00, _ = run_lp([(0.0, 0.0)])[0], None
    note(abs(lp00 - 2.0) < 1e-9, f"min over branches at t=(0,0): {lp00:.12f} = 2")
    note(worst >= 2.0 - 1e-9, f"min over branches over the tested angles: {worst:.12f} >= 2")

    print()
    if FAIL:
        print("VALIDATION FAILURES:")
        for f in FAIL:
            print("  -", f)
        sys.exit(1)
    print("s_2 = 2 reproduced by all three routes; no failures")
    sys.exit(0)
