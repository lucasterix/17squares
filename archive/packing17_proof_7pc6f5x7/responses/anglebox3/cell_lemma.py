#!/usr/bin/env python
"""
Generalised cell lemma for boxes of angle vectors, and certificate emission.
Generator side: proposes rational data, verifies every proposal with arb.
The independent checker check_exact.py re-verifies the SAME rational data with
exact rational arithmetic only (no arb, no floats).

THEOREM (generalised cell lemma).  Let n unit squares have pairwise disjoint
interiors inside [0,L]^2, angles t_1..t_n, and let k be a positive integer with
k^2 < n.  Write w(t) = |cos t| + |sin t|  (>= 1, pi/2-periodic, even, increasing
on [0,45 deg]).  Let B = prod_i J_i be an angle box and for i<j put

    Wij = sup_{t_i in J_i, t_j in J_j} max(w(t_i), w(t_j)),
    Vij = inf_{t_i in J_i, t_j in J_j} w(t_i - t_j),
    pij = (1 + Vij) / (2 Wij).

If the angle vector lies in B then     L >= 1 + k * min_{i<j} pij.

Proof.
(1) Q_i inside [0,L]^2 forces the centre a_i into [w(t_i)/2, L-w(t_i)/2]^2,
    hence (w >= 1) into the closed square S = [1/2, L-1/2]^2 of side s = L-1.
(2) Partition S into k^2 cells of side p = s/k (half-open, last one closed).
    n > k^2 centres give two distinct centres a_i, a_j in one cell, so for
    d = a_j - a_i both |dx| <= p and |dy| <= p.
(3) Disjoint interiors + separating-axis theorem for convex polygons: some
    edge normal separates, i.e. one of u1 = R_{t_i}e1, u2 = R_{t_i}e2,
    v1 = R_{t_j}e1, v2 = R_{t_j}e2.  Projection of Q_i on u1 has length 1, of
    Q_j has length w(t_j - t_i); likewise on u2, and symmetrically on v1,v2.
    Hence
        max( |u1.d|, |u2.d|, |v1.d|, |v2.d| ) >= (1 + w(t_i - t_j))/2.      (*)
(4) For each of those u, |u.d| <= |u_x||dx| + |u_y||dy| <= p(|u_x|+|u_y|), and
    |u_x|+|u_y| = w(t_i) for u1,u2 and w(t_j) for v1,v2.  So the left side of
    (*) is <= p max(w(t_i), w(t_j)) <= p Wij.
(5) p Wij < (1+Vij)/2, i.e. p < pij, contradicts (*).  The pigeonhole does not
    say which pair it produces, so we need p >= min_{i<j} pij.  Then
    s = k p >= k min pij and L >= 1 + k min pij.  QED

HOW THE SEPARATION DISJUNCTION IS HANDLED (the critical subtlety).
Admissibility of a pair is a DISJUNCTION over separating branches.  Step (4)
bounds EVERY branch value from above by one and the same quantity, hence bounds
the MAXIMUM over branches from above; refuting a disjunction is refuting every
disjunct, and max_b (upper bound of G_b) is a valid upper bound of max_b G_b.
No branch is assumed tight, no branch constraint sets are intersected, and no
min over branches is used where a max is required.  The branch cover is
therefore complete WITHOUT enumerating 8^{#pairs} assignments: all four (eight
with signs) separating axes of the pigeonholed pair are refuted at once and
uniformly over the whole box B.

Specialisation: J_i = [-delta,delta] for all i gives Wij = w(delta), Vij = 1,
pij = 1/w(delta) and L >= 1 + k/w(delta) -- the proved tilt bound is recovered
exactly, with zero loss, for every k and every delta.
"""

import json
import sys
from fractions import Fraction as F

from flint import arb, fmpq, ctx

ctx.prec = 400

DEN = 10 ** 15          # denominator used for all emitted rational data


def Q(x):
    return arb(fmpq(x.numerator, x.denominator))


def w_at(t_deg):
    """arb enclosure of w(t) at the exact rational angle t_deg (degrees)."""
    q = F(t_deg) / 180
    qq = fmpq(q.numerator, q.denominator)
    return abs(arb.cos_pi_fmpq(qq)) + abs(arb.sin_pi_fmpq(qq))


def rat_upper(x):
    """Rational R with R >= x, verified by arb comparison."""
    r = F(int((F(float(x.upper())) * DEN).__ceil__()) + 1, DEN)
    assert x <= Q(r), "rat_upper not certified"
    return r


def rat_lower(x):
    r = F(int((F(float(x.lower())) * DEN).__floor__()) - 1, DEN)
    assert Q(r) <= x, "rat_lower not certified"
    return r


def sup_w(lo, hi):
    """Rational upper bound for max_{t in [lo,hi] deg} w(t).
    w is even, pi/2-periodic and increasing on [0,45]; we require
    -45 <= lo <= hi <= 45, so the max is at the endpoint of larger |t|."""
    assert -45 <= lo <= hi <= 45, (lo, hi)
    return rat_upper(w_at(max(abs(F(lo)), abs(F(hi)))))


def inf_w_diff(lo, hi):
    """Rational lower bound for min_{phi in [lo,hi] deg} w(phi)."""
    assert -45 <= lo <= hi <= 45, (lo, hi)
    if lo <= 0 <= hi:
        return F(1)                      # w(0)=1 is the global minimum of w
    return rat_lower(w_at(min(abs(F(lo)), abs(F(hi)))))


def certificate(box, n=17, k=4, name="B", note="", degenerate_ok=False):
    assert len(box) == n
    pairs, pstar, argmin = [], None, None
    for i in range(n):
        for j in range(i + 1, n):
            ai, bi = F(box[i][0]), F(box[i][1])
            aj, bj = F(box[j][0]), F(box[j][1])
            A = max(sup_w(ai, bi), sup_w(aj, bj))      # >= Wij
            lo, hi = ai - bj, bi - aj
            V = inf_w_diff(lo, hi)                      # <= Vij
            p = (1 + V) / (2 * A)
            pairs.append(dict(i=i, j=j,
                              A=[A.numerator, A.denominator],
                              V=[V.numerator, V.denominator],
                              p=[p.numerator, p.denominator]))
            if pstar is None or p < pstar:
                pstar, argmin = p, (i, j)
    c = 1 + k * pstar
    return dict(name=name, note=note, n=n, k=k, degenerate_ok=degenerate_ok,
                box=[[str(F(a)), str(F(b))] for a, b in box],
                pairs=pairs,
                pstar=[pstar.numerator, pstar.denominator],
                argmin=list(argmin),
                c=[c.numerator, c.denominator],
                c_float=float(c))


# U to 39 digits (root of the degree-18 polynomial), exact rational truncation
U = F(4675530093604550951634111270483146648767, 10 ** 39)
LB = F(45625, 10000)          # certified baseline s_17 >= 4.5625


def report(cert):
    c = F(*cert["c"])
    tag = "EXCLUDES (c(B) > U)" if c > U else (
        "beats baseline only" if c > LB else "weaker than baseline")
    print(f"  {cert['name']:<34s} c(B) = {float(c):.9f}   {tag:22s}"
          f" binding pair {tuple(cert['argmin'])}")
    return c


if __name__ == "__main__":
    import math
    out = {}

    print("REGRESSION: uniform box J_i=[-d,d] must reproduce 1 + 4/w(d) exactly")
    for delta in [F(0), F(1), F(3), F(53116, 10000)]:
        b = [(-delta, delta)] * 17
        cert = certificate(b, name=f"uniform delta={float(delta):.4f}",
                           note="tilt-bound regression", degenerate_ok=True)
        out[f"tilt_{float(delta):.4f}"] = cert
        wd = math.cos(math.radians(float(delta))) + math.sin(math.radians(float(delta)))
        ref = 1 + 4 / wd
        print(f"    delta={float(delta):8.4f}  cell lemma {cert['c_float']:.12f}"
              f"   tilt bound {ref:.12f}   loss {ref - cert['c_float']:.3e}")
        assert ref - cert['c_float'] < 1e-12, "regression FAILED: lemma weaker than tilt bound"
    print("    regression PASSED (loss is only the rational rounding at 1e-15)\n")

    print("DELIVERABLE BOXES")
    eps = F(3, 2)
    out["B1"] = certificate(
        [(F(6), F(15, 2)), (-F(15, 2), -F(6))] + [(-eps, eps)] * 15,
        name="B1  two tilted, opposite signs",
        note="t1 in [6,7.5], t2 in [-7.5,-6], t3..t17 in [-1.5,1.5] degrees")
    report(out["B1"])

    out["B2"] = certificate(
        [(F(6), F(15, 2))] + [(-eps, eps)] * 16,
        name="B2  one tilted square",
        note="t1 in [6,7.5], t2..t17 in [-1.5,1.5] degrees")
    report(out["B2"])

    out["B3"] = certificate(
        [(F(6), F(8)), (-F(8), -F(6))] + [(-F(1), F(1))] * 15,
        name="B3  wider tilt, narrower rest",
        note="t1 in [6,8], t2 in [-8,-6], t3..t17 in [-1,1] degrees")
    report(out["B3"])

    out["B4"] = certificate(
        [(F(6), F(15, 2)), (F(6), F(15, 2))] + [(-eps, eps)] * 15,
        name="B4  CONTROL two tilted SAME sign",
        note="two squares share [6,7.5]: expected to FAIL to exclude")
    report(out["B4"])

    out["B5"] = certificate(
        [(F(12), F(13)), (-F(13), -F(12))] + [(-F(1, 4), F(1, 4))] * 15,
        name="B5  CONTROL tilt near the 12.55 frontier",
        note="expected to fail: single-square tilt beyond the frontier")
    report(out["B5"])

    out["B6"] = certificate(
        [(F(11, 2), F(6)), (-F(6), -F(11, 2))] + [(-F(4), F(4))] * 15,
        name="B6  WIDEST: two tilted, fat rest",
        note="t1 in [5.5,6], t2 in [-6,-5.5], t3..t17 in [-4,4] degrees")
    report(out["B6"])

    out["B7"] = certificate(
        [(F(627, 50), F(2509, 200)), (-F(2509, 200), -F(627, 50))]
        + [(-F(1, 200), F(1, 200))] * 15,
        name="B7  DEEPEST: tilt at the tau* frontier",
        note="t1 in [12.54,12.545], t2 in [-12.545,-12.54], rest in [-0.005,0.005] deg")
    report(out["B7"])

    json.dump(out, open(sys.argv[1] if len(sys.argv) > 1 else "certificates.json", "w"),
              indent=1)
    print("\nwrote certificates")
