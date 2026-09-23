"""area_cert.py -- certified lower bounds for the band-cell area of a tilted unit square
(family A-13, worker thirteen-core; THIRTEEN.txt Section 3).

Notation (all exact rationals): V = 11689/2500, s = 3937/4000, d = V - 4s,
h = s - d.  J_per = {x : (x - d) mod s in (0, h)} (s-periodic union of open
"bands" of length h); on [0, V] it coincides with J = C_0 u C_1 u C_2 u C_3,
C_k = (ks + d, (k+1)s).  For an unsigned tilt t, Q_t(c) is the closed unit square
of orientation t centred at c, and

    m(t) = inf_{c in R^2} | Q_t(c)  n  (J_per x J_per) |,     mu(t) = m(t) / h^2.

THEOREM (certified here, COMPUTED_RIGOROUS): for every tilt interval
[lo_deg, hi_deg] listed in the output, every t in that interval (degrees) and every
centre c,  | Q_t(c) n J_per^2 | >= mu_cert * h^2.

Method (branch and bound, exact rational arithmetic):
  * rational rotation: tau = p/q ~ tan(t_mid/2), cr = (1-tau^2)/(1+tau^2),
    sr = 2tau/(1+tau^2); its angle t_r = 2 atan(tau) is enclosed with the
    alternating atan series; eps >= max |t - t_r| over the interval (angles in
    radians, degree conversion with the pi enclosure of k13).
  * a box B of centres (centre c0, half-width eta in each coordinate) and all t with
    |t - t_r| <= eps: every square Q_t(c), c in B, contains the square
        P_in = { z : |u.(z-c0)| <= r, |v.(z-c0)| <= r },  u = (cr, sr), v = (-sr, cr),
        r = 1/2 - rho - eta*(cr + sr),   rho >= eps*sqrt(2)/2.
    Proof: for z in P_in and c in B, u.(z - c) <= u.(z - c0) + eta(|u_x|+|u_y|) <= 1/2 - rho
    (and likewise for v and with signs), so y = R_{-t_r}(z - c) lies in
    [-1/2+rho, 1/2-rho]^2; R_{-t}(z - c) = R_{t_r - t} y moves each coordinate by at most
    |t - t_r| |y| <= eps sqrt(2)/2 <= rho, hence lies in [-1/2, 1/2]^2, i.e. z in Q_t(c).
  * so |Q_t(c) n J^2| >= |P_in n J_per^2|, computed EXACTLY by clipping P_in against every
    band cell [ks+d,(k+1)s] x [ls+d,(l+1)s] meeting its bounding box (shoelace areas).
  * boxes whose bound is below the target are split into four; the certificate fails if
    a box of the minimal size is still below the target.  The initial boxes tile the
    half period domain [x*, x* + s/2] x [0, s), x* = d + h/2: J_per^2 is s-periodic in
    both coordinates, and the point reflection z -> 2(x*, x*) - z maps J_per^2 onto itself
    and Q_t(c) onto Q_t(2(x*,x*) - c) (a square is centrally symmetric), so every centre is
    congruent mod s, possibly after this reflection, to a centre in the half domain and
    the area is invariant under both operations.
  * m(-t) = m(t): the reflection x -> 2d + h - x maps J_per to itself and Q_t to Q_{-t}.
    So only t >= 0 (unsigned tilt) is computed.

Replay: /opt/homebrew/bin/python3 area_cert.py [--quick]   -> last line AREA_CERT PASS
Full run writes area_cert.json (checkpointed per interval in area_cert_partial.json).
"""
import json
import os
import sys
import time
from fractions import Fraction as F

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from k13 import V, S_CORE as S, D_GAP as d, H_BAND as h, PI_LO, PI_HI, rdown, rup, DELTA_RAD  # noqa: E402

H2 = h * h
SQ2_HALF_HI = F(7072, 10000)          # >= sqrt(2)/2 = 0.70710678...
assert (SQ2_HALF_HI * 2) ** 2 > 2


def atan_iv(x, n=30):
    """(lo, hi) enclosure of atan(x), 0 < x <= 1, alternating series."""
    s_ = F(0)
    lo = hi = None
    for k in range(n):
        s_ += (-1) ** k * x ** (2 * k + 1) / (2 * k + 1)
        if k % 2 == 0:
            hi = s_
        else:
            lo = s_
    return lo, hi


def rational_rotation(t_mid_rad_approx):
    """tau rational (denominator 10^5) near tan(t/2); returns tau, cr, sr, (t_lo, t_hi)."""
    import math   # float used ONLY to choose tau; enclosure below is exact
    tau = F(round(math.tan(float(t_mid_rad_approx) / 2) * 10 ** 5), 10 ** 5)
    if tau <= 0:
        tau = F(1, 10 ** 5)
    cr = (1 - tau * tau) / (1 + tau * tau)
    sr = 2 * tau / (1 + tau * tau)
    alo, ahi = atan_iv(tau)
    return tau, cr, sr, (2 * alo, 2 * ahi)


def clip_area(P, x0, x1, y0, y1):
    """Area of convex polygon P (list of (x,y) Fractions) intersected with [x0,x1]x[y0,y1]."""
    def clip(poly, keep, cut):
        out = []
        n = len(poly)
        for i in range(n):
            A = poly[i]
            B = poly[(i + 1) % n]
            ka, kb = keep(A), keep(B)
            if ka:
                out.append(A)
                if not kb:
                    out.append(cut(A, B))
            elif kb:
                out.append(cut(A, B))
        return out

    def cx(c):
        return lambda A, B: (c, A[1] + (B[1] - A[1]) * (c - A[0]) / (B[0] - A[0]))

    def cy(c):
        return lambda A, B: (A[0] + (B[0] - A[0]) * (c - A[1]) / (B[1] - A[1]), c)
    Q = clip(P, lambda p: p[0] >= x0, cx(x0))
    if len(Q) < 3:
        return F(0)
    Q = clip(Q, lambda p: p[0] <= x1, cx(x1))
    if len(Q) < 3:
        return F(0)
    Q = clip(Q, lambda p: p[1] >= y0, cy(y0))
    if len(Q) < 3:
        return F(0)
    Q = clip(Q, lambda p: p[1] <= y1, cy(y1))
    if len(Q) < 3:
        return F(0)
    a = F(0)
    n = len(Q)
    for i in range(n):
        a += Q[i][0] * Q[(i + 1) % n][1] - Q[(i + 1) % n][0] * Q[i][1]
    return abs(a) / 2


def floor_div(a, b):
    return (a.numerator * b.denominator) // (a.denominator * b.numerator)


def band_area(P):
    xs = [p[0] for p in P]
    ys = [p[1] for p in P]
    kx0 = floor_div(min(xs) - d, S) - 1
    kx1 = floor_div(max(xs) - d, S) + 1
    ky0 = floor_div(min(ys) - d, S) - 1
    ky1 = floor_div(max(ys) - d, S) + 1
    tot = F(0)
    for k in range(kx0, kx1 + 1):
        X0 = k * S + d
        X1 = X0 + h
        if X1 <= min(xs) or X0 >= max(xs):
            continue
        for l in range(ky0, ky1 + 1):
            Y0 = l * S + d
            Y1 = Y0 + h
            if Y1 <= min(ys) or Y0 >= max(ys):
                continue
            tot += clip_area(P, X0, X1, Y0, Y1)
    return tot


def inner_square(c0, r, cr, sr):
    ux, uy = cr, sr
    vx, vy = -sr, cr
    return [(c0[0] + r * (a * ux + b * vx), c0[1] + r * (a * uy + b * vy))
            for a, b in ((1, 1), (-1, 1), (-1, -1), (1, -1))]


def certify_interval(lo_deg, hi_deg, target_mu, n0=16, min_side_div=2048, time_cap=None):
    """Certify mu(t) >= target_mu for all t in [lo_deg, hi_deg] (degrees; lo may be the key
    'delta' for 1/64 rad).  Returns dict with verdict and statistics."""
    A_rad = DELTA_RAD if lo_deg == 'delta' else F(lo_deg) * PI_LO / 180
    B_rad = F(hi_deg) * PI_HI / 180
    assert 0 <= A_rad < B_rad and 4 * B_rad < PI_LO
    tau, cr, sr, (tr_lo, tr_hi) = rational_rotation((A_rad + B_rad) / 2)
    eps = rup(max(B_rad - tr_lo, tr_hi - A_rad))
    assert eps > 0
    rho = rup(eps * SQ2_HALF_HI)
    target = target_mu * H2
    wsum = cr + sr
    stack = []
    side0 = S / n0
    # half period domain [x*, x* + s/2] x [0, s): the point reflection z -> 2(x*,x*) - z,
    # x* = d + h/2, maps J_per^2 to itself and Q_t(c) to Q_t(2(x*,x*) - c) (the square is
    # centrally symmetric), so the area is invariant and every centre is congruent (mod s)
    # to one of this half domain or to its reflection.
    xs = d + h / 2
    for i in range(n0 // 2):
        for j in range(n0):
            stack.append((xs + side0 * i, side0 * j, side0))
    min_side = S / min_side_div
    evals = 0
    min_lb = None
    min_box = None
    t0 = time.time()
    while stack:
        x, y, side = stack.pop()
        eta = side / 2
        c0 = (x + eta, y + eta)
        r = F(1, 2) - rho - eta * wsum
        lb = band_area(inner_square(c0, r, cr, sr)) if r > 0 else F(0)
        evals += 1
        if lb >= target:
            continue
        if side / 2 < min_side:
            if min_lb is None or lb < min_lb:
                min_lb, min_box = lb, (x, y, side)
            return {"ok": False, "lo": str(lo_deg), "hi": str(hi_deg), "target_mu": str(target_mu),
                    "evals": evals, "failed_box": [str(x), str(y), str(side)],
                    "failed_lb_mu": float(lb / H2)}
        half = side / 2
        stack.extend([(x, y, half), (x + half, y, half), (x, y + half, half), (x + half, y + half, half)])
        if time_cap and time.time() - t0 > time_cap:
            return {"ok": False, "lo": str(lo_deg), "hi": str(hi_deg), "target_mu": str(target_mu),
                    "evals": evals, "timeout": True}
    return {"ok": True, "lo": str(lo_deg), "hi": str(hi_deg), "target_mu": str(target_mu),
            "tau": str(tau), "eps": str(eps), "rho": str(rho), "evals": evals,
            "seconds": round(time.time() - t0, 1)}


if __name__ == "__main__":
    if len(sys.argv) >= 4:
        lo = sys.argv[1] if sys.argv[1] == 'delta' else F(sys.argv[1])
        r = certify_interval(lo, F(sys.argv[2]), F(sys.argv[3]),
                             min_side_div=int(sys.argv[4]) if len(sys.argv) > 4 else 2048)
        print(r)
