"""Item 4: 5-chain leaf at common tilt phi in [0, pi/4].

Leaf: walls w/2 <= x_r, y_r <= V - w/2 (r=1..5) and <e1(phi), a_{r+1}-a_r> >= 1
(tau = 1 for parallel squares).  Claim: feasible iff (V - w) w >= 4.

  (=>) exact Farkas multipliers: 1 on each chain row, c on x_1 >= w/2 and on
       -x_5 >= w/2 - V, s on y_1 >= w/2 and on -y_5 >= w/2 - V.  The
       combination reads 0 >= 4 - (c+s)(V-w) = 4 - w(V-w); checked exactly
       (A^T y = 0 and b^T y = 4 - w(V-w)) at sample rational t.
  (<=) explicit exact witness a_r = (w/2,w/2) + (r-1)/w (1,1), checked with real
       squares (containment by vertices, disjointness by clipping + SAT).
  Threshold: exact rational bracket of t* = tan(phi*/2), phi* displayed in
  degrees (float display only).

Replay:  python adv_check_chain.py
Expected last line:  ADV CHAIN CHECK PASS
"""
import math
from fractions import Fraction as F
from adv_core import V, rot_from_t, inside_box, interiors_meet, sat_branches, w_cs

BAD = []


def req(c, m):
    if not c:
        BAD.append(m)
        print("FAIL:", m)


def g(t):
    c, s = rot_from_t(t)
    w = w_cs(c, s)
    return (V - w) * w - 4


def farkas_combo(t):
    """Return (A^T y, b^T y) for the chain leaf with the multipliers above."""
    c, s = rot_from_t(t)
    w = c + s
    n = 5
    rows = []   # (coef dict var->value, rhs)
    for r in range(n - 1):
        rows.append(({(r + 1, 0): c, (r + 1, 1): s, (r, 0): -c, (r, 1): -s}, F(1), F(1)))
    rows.append(({(0, 0): F(1)}, w / 2, c))          # x_1 >= w/2
    rows.append(({(0, 1): F(1)}, w / 2, s))          # y_1 >= w/2
    rows.append(({(4, 0): F(-1)}, w / 2 - V, c))     # -x_5 >= w/2 - V
    rows.append(({(4, 1): F(-1)}, w / 2 - V, s))     # -y_5 >= w/2 - V
    ATy = {}
    bTy = F(0)
    for coef, rhs, y in rows:
        assert y >= 0
        for k, v in coef.items():
            ATy[k] = ATy.get(k, F(0)) + y * v
        bTy += y * rhs
    return ATy, bTy, (V - w) * w


def witness(t):
    c, s = rot_from_t(t)
    w = c + s
    pts = [(w / 2 + F(r) / w, w / 2 + F(r) / w) for r in range(5)]
    ok = all(inside_box(p, c, s, V) for p in pts)
    ok &= all(c * (pts[r + 1][0] - pts[r][0]) + s * (pts[r + 1][1] - pts[r][1]) == 1 for r in range(4))
    for a in range(5):
        for b in range(a + 1, 5):
            ok &= not interiors_meet(pts[a], c, s, pts[b], c, s)
            ok &= bool(sat_branches(pts[a], c, s, pts[b], c, s))
    return ok


def main():
    # Farkas identity at sample points
    for t in [F(0), F(1, 100), F(6, 100), F(69, 1000), F(1, 4), F(2, 5)]:
        ATy, bTy, prod = farkas_combo(t)
        req(all(v == 0 for v in ATy.values()), "A^T y = 0 at t=%s" % t)
        req(bTy == 4 - prod, "b^T y = 4 - w(V-w) at t=%s" % t)
        feasible_pred = prod >= 4
        req(witness(t) == feasible_pred, "witness valid iff (V-w)w >= 4 at t=%s" % t)
    # exact bracket of t*: g increasing on [0, sqrt2-1] where w increasing and w < V/2
    lo, hi = F(0), F(1, 5)
    req(g(lo) < 0 and g(hi) > 0, "bracket ends")
    for _ in range(40):
        mid = (lo + hi) / 2
        if g(mid) >= 0:
            hi = mid
        else:
            lo = mid
    lo_r = F(int(lo * 10**9), 10**9)
    hi_r = F(int(hi * 10**9) + 1, 10**9)
    req(g(lo_r) < 0 <= g(hi_r), "rational bracket")
    req(witness(hi_r) and not (g(lo_r) >= 0), "witness at upper end")
    d_lo = 2 * math.degrees(math.atan(float(lo_r)))
    d_hi = 2 * math.degrees(math.atan(float(hi_r)))
    wstar = (float(V) - math.sqrt(float(V) ** 2 - 16)) / 2
    print("t* in [%s, %s]; phi* in (%.5f, %.5f) deg (float display); w* ~ %.6f; upper root ~ %.4f > sqrt2"
          % (lo_r, hi_r, d_lo, d_hi, wstar, (float(V) + math.sqrt(float(V) ** 2 - 16)) / 2))
    c, s = rot_from_t(F(1, 4))
    print("t=1/4: (cos,sin) = (%s,%s), w = %s, (V-w)w = %s >= 4" % (c, s, c + s, (V - c - s) * (c + s)))
    print("ADV CHAIN CHECK", "PASS" if not BAD else "FAIL (%d)" % len(BAD))


if __name__ == "__main__":
    main()
