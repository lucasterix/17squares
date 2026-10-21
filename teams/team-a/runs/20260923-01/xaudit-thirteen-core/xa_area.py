"""xa_area.py -- auditor's independent exact band-area certificate (xaudit-thirteen-core).

Own code; nothing imported from the producer.  Different algorithm from the producer's
Sutherland-Hodgman clipping: the weighted area of a convex polygon P,
    A_phi(P) = integral over P of phi(x) phi(y) dx dy,
is computed as the horizontal-slice integral
    A_phi(P) = integral_y phi(y) [Phi(x_r(y)) - Phi(x_l(y))] dy,     Phi' = phi,
(Fubini + fundamental theorem of calculus in x; Phi is Lipschitz), where x_l, x_r are the
piecewise-linear left/right boundaries of P.  All breakpoints (vertex heights, jumps of phi(y),
heights where x_l or x_r crosses a kink of Phi) are collected; on each piece the integrand is
(constant) x (linear), so the exact integral is length x value at the midpoint.

phi (s-periodic, anchored at d): uniform  phi = 1 on the bands (d + ks, (k+1)s), 0 elsewhere;
edge weight phi = 13/10, 2/5, 13/10 on the three thirds of each band.  Both have integral h per
period.

Containment (own derivation, tighter than the producer's rho = eps*sqrt2/2):
  For a tilt interval [A, B] (radians) pick a rational rotation (C, S) = ((1-tau^2)/(1+tau^2),
  2tau/(1+tau^2)), angle t_r = 2 atan(tau) enclosed by the alternating series, and
  eps >= max(B - t_r, t_r - A).  For |t - t_r| <= eps and |c - c0|_inf <= eta, the square
      P_in = {c0 + x u + y v : |x|, |y| <= r},  u = (C,S), v = (-S,C),
      r <= (1 - eps)/2 - eta (C + S)
  lies in Q_t(c): for z in P_in, z - c = x' u + y' v with |x'|,|y'| <= r + eta(C+S) <= (1-eps)/2;
  then |u_t.(z-c)| = |x' cos e + y' sin e| <= (1-eps)/2 (1 + eps) < 1/2 (cos e <= 1,
  |sin e| <= |e| <= eps, e = t - t_r), and likewise |v_t.(z-c)| <= 1/2.
  Since phi >= 0, A_phi(Q_t(c)) >= A_phi(P_in).

Centre domain: the full period [0, s)^2 (J_per^2 and W are s-periodic in both coordinates); no
reflection symmetry is used.  Tilt symmetry t -> -t (m depends on the unsigned tilt) is proved in
the report (mirror x -> 2d + h - x maps J_per and phi onto themselves).
"""
import math
import sys
import time
from fractions import Fraction as F

from xa_kernel import S as SP, D as DG, H as HB, PI_LO, PI_HI, atan_br, rdn, rup

H2 = HB * HB
THIRD = HB / 3
UNIFORM = "uniform"
EDGE = "edge"
PHI_EDGE = (F(13, 10), F(2, 5), F(13, 10))
assert sum(PHI_EDGE) == 3
R_GRID = 2 ** 64


def fl(a, b):
    """floor(a / b) for Fractions, b > 0."""
    return (a.numerator * b.denominator) // (a.denominator * b.numerator)


def make_weight(kind):
    if kind == UNIFORM:
        offs = [F(0), HB]

        def phi(y):
            u = y - DG
            r = u - fl(u, SP) * SP
            return 1 if 0 < r < HB else 0

        def Phi(x):
            u = x - DG
            q = fl(u, SP)
            r = u - q * SP
            return HB * q + (r if r < HB else HB)
    elif kind == EDGE:
        offs = [F(0), THIRD, 2 * THIRD, HB]
        p0, p1, p2 = PHI_EDGE

        def phi(y):
            u = y - DG
            r = u - fl(u, SP) * SP
            if r <= 0 or r >= HB:
                return 0
            if r < THIRD:
                return p0
            if r < 2 * THIRD:
                return p1
            return p2

        def Phi(x):
            u = x - DG
            q = fl(u, SP)
            r = u - q * SP
            v = p0 * min(r, THIRD)
            if r > THIRD:
                v += p1 * (min(r, 2 * THIRD) - THIRD)
            if r > 2 * THIRD:
                v += p2 * (min(r, HB) - 2 * THIRD)
            return HB * q + v
    elif kind == "one":            # test weight phi = 1 everywhere: area
        offs = []

        def phi(y):
            return 1

        def Phi(x):
            return x
    else:
        raise ValueError(kind)
    return offs, phi, Phi


def kinks(offs, lo, hi):
    """all points d + k s + o (o in offs) in the open interval (lo, hi)."""
    out = []
    if not offs:
        return out
    k0 = fl(lo - DG, SP) - 1
    k1 = fl(hi - DG, SP) + 1
    for k in range(k0, k1 + 1):
        base = DG + k * SP
        for o in offs:
            x = base + o
            if lo < x < hi:
                out.append(x)
    return out


def square_area(cx, cy, r, C, Sn, weight):
    """exact integral of phi(x)phi(y) over the square {c + x u + y v : |x|,|y| <= r},
    u = (C, Sn), v = (-Sn, C), C > Sn > 0."""
    offs, phi, Phi = weight
    rC, rS = r * C, r * Sn
    Bx, By = cx - rC + rS, cy - rS - rC        # bottom
    Rx, Ry = cx + rC + rS, cy + rS - rC        # right
    Tx, Ty = cx + rC - rS, cy + rS + rC        # top
    Lx, Ly = cx - rC - rS, cy - rS + rC        # left
    assert By < Ry < Ly < Ty and Lx < Bx < Tx < Rx
    k_CS = C / Sn        # dx/dy along u
    k_SC = Sn / C        # -dx/dy along v
    bps = {By, Ry, Ly, Ty}
    bps.update(kinks(offs, By, Ty))
    for X in kinks(offs, Bx, Rx):              # right boundary, lower part B->R
        bps.add(By + (X - Bx) / k_CS)
    for X in kinks(offs, Tx, Rx):              # right boundary, upper part R->T
        bps.add(Ry + (Rx - X) / k_SC)
    for X in kinks(offs, Lx, Bx):              # left boundary, lower part B->L
        bps.add(By + (Bx - X) / k_SC)
    for X in kinks(offs, Lx, Tx):              # left boundary, upper part L->T
        bps.add(Ly + (X - Lx) / k_CS)
    ys = sorted(bps)
    tot = F(0)
    for ya, yb in zip(ys, ys[1:]):
        ym = (ya + yb) / 2
        p = phi(ym)
        if not p:
            continue
        if ym <= Ry:
            xr = Bx + (ym - By) * k_CS
        else:
            xr = Rx - (ym - Ry) * k_SC
        if ym <= Ly:
            xl = Bx - (ym - By) * k_SC
        else:
            xl = Lx + (ym - Ly) * k_CS
        tot += (yb - ya) * p * (Phi(xr) - Phi(xl))
    return tot


def rotation(A, B):
    """rational rotation near the middle of [A, B] (radians) and eps >= max |t - t_r| on [A,B].
    Floats only choose tau; the enclosure is exact."""
    mid = float((A + B) / 2)
    tau = F(round(math.tan(mid / 2) * 2 ** 24), 2 ** 24)
    assert 0 < tau < 1
    C = (1 - tau * tau) / (1 + tau * tau)
    Sn = 2 * tau / (1 + tau * tau)
    lo, hi = atan_br(tau)
    tr_lo, tr_hi = 2 * lo, 2 * hi
    eps = rup(max(B - tr_lo, tr_hi - A))
    assert eps > 0
    return tau, C, Sn, eps


def deg_interval(lo, hi):
    A = F(1, 64) if lo == "delta" else rdn(F(lo) * PI_LO / 180)
    B = rup(F(hi) * PI_HI / 180)
    assert 0 < A < B and 4 * B < PI_LO
    return A, B


def certify(lo, hi, target_mu, kind, n0=16, max_depth=10):
    """branch and bound over centre boxes of the full period [0,s)^2.  Returns a dict."""
    weight = make_weight(kind)
    A, B = deg_interval(lo, hi)
    tau, C, Sn, eps = rotation(A, B)
    target = F(target_mu) * H2
    base = (1 - eps) / 2
    CS = C + Sn
    side0 = SP / n0
    stack = [(i, j, 0) for i in range(n0) for j in range(n0)]   # box (i, j) at depth k: side side0/2^k
    evals = 0
    minlb = None
    maxdepth_used = 0
    while stack:
        i, j, k = stack.pop()
        side = side0 / (2 ** k)
        eta = side / 2
        cx = i * side + eta
        cy = j * side + eta
        r = F(math.floor((base - eta * CS) * R_GRID), R_GRID)      # rounded DOWN (exact floor)
        rr = base - eta * CS
        if r > rr:                                                   # guard the float floor
            r -= F(1, R_GRID)
        while r > rr:
            r -= F(1, R_GRID)
        assert 0 < r <= rr
        lb = square_area(cx, cy, r, C, Sn, weight)
        evals += 1
        if lb >= target:
            continue
        if k >= max_depth:
            return {"ok": False, "lo": lo, "hi": hi, "target": str(target_mu), "evals": evals,
                    "fail_box": [str(cx), str(cy), str(side)], "fail_lb_mu": float(lb / H2)}
        maxdepth_used = max(maxdepth_used, k + 1)
        for a in (0, 1):
            for b in (0, 1):
                stack.append((2 * i + a, 2 * j + b, k + 1))
    return {"ok": True, "lo": lo, "hi": hi, "target": str(target_mu), "tau": str(tau),
            "eps": str(eps), "evals": evals, "depth": maxdepth_used}


if __name__ == "__main__":
    t0 = time.time()
    print(certify(sys.argv[1], sys.argv[2], F(sys.argv[3]), sys.argv[4] if len(sys.argv) > 4 else UNIFORM))
    print("seconds", round(time.time() - t0, 1))
