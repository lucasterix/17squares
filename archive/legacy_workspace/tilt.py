"""Check the tilt-forcing lemma numerically before writing it up.

LEMMA.  Let Q_1..Q_n be interior-disjoint unit squares in [0,L]^2, and let
    delta = max_i dist(theta_i, (pi/2) Z)   in [0, pi/4]
be the largest tilt.  If n > k^2 for a positive integer k, then
    L >= 1 + k / w(delta),      w(t) = cos t + sin t.

Proof sketch to be validated here:
 (1) centres lie in [w_i/2, L - w_i/2]^2 subset [1/2, L-1/2]^2, since w_i >= 1.
 (2) for any two of the squares, by the separation criterion there are an owner o and an
     edge normal m = u(theta_o + k pi/2) with  m . (a_other - a_o) >= (1 + w_ij)/2 >= 1,
     where w_ij = w(dist(theta_i - theta_j, (pi/2)Z)) >= 1.
 (3) m makes angle at most delta with a coordinate axis, so |cos| + |sin| of its angle is
     at most w(delta), whence  1 <= m.Delta <= w(delta) * max(|Delta_x|, |Delta_y|).
     So any two centres differ by at least rho := 1/w(delta) in the sup-norm.
 (4) partition the centre square of side L-1 into k^2 cells of side (L-1)/k.  If
     (L-1)/k < rho, two centres share a cell, contradiction.  Hence (L-1)/k >= rho.
"""
import math, random

def w(t):
    return math.cos(t) + math.sin(t)

def tilt(th):
    t = th % (math.pi / 2)
    return min(t, math.pi / 2 - t)

def verts(x, y, th):
    c, s = math.cos(th), math.sin(th)
    ux, uy, vx, vy = c/2, s/2, -s/2, c/2
    return [(x+ux+vx, y+uy+vy), (x-ux+vx, y-uy+vy), (x-ux-vx, y-uy-vy), (x+ux-vx, y+uy-vy)]

def disjoint(A, B):
    """exact SAT test; returns (ok, best_margin)"""
    best = -1e18
    for (o, p) in ((A, B), (B, A)):
        x, y, th = o
        c, s = math.cos(th), math.sin(th)
        for (nx, ny) in ((c, s), (-s, c), (-c, -s), (s, -c)):
            m = min(nx*(px-x) + ny*(py-y) - 0.5 for (px, py) in verts(*p))
            best = max(best, m)
    return best >= -1e-12, best

# ---- step (3): verify  max(|dx|,|dy|) >= 1/w(delta)  on random disjoint pairs
print("step (3): sup-norm centre separation vs 1/w(delta)")
worst = 1e18
random.seed(7)
for trial in range(400000):
    d = random.uniform(0, math.pi/4)             # the delta we test against
    th1 = random.uniform(0, 2*math.pi); th2 = random.uniform(0, 2*math.pi)
    if tilt(th1) > d or tilt(th2) > d:
        continue
    A = (0.0, 0.0, th1)
    B = (random.uniform(-3, 3), random.uniform(-3, 3), th2)
    ok, marg = disjoint(A, B)
    if not ok:
        continue
    dx, dy = B[0]-A[0], B[1]-A[1]
    lhs = max(abs(dx), abs(dy)) * w(d)
    worst = min(worst, lhs)
    if lhs < 1 - 1e-9:
        print("  VIOLATION", d, th1, th2, dx, dy, lhs)
        break
print(f"  min over trials of w(delta)*max(|dx|,|dy|) = {worst:.9f}   (must be >= 1)")

# ---- the resulting bound, and the tilt threshold forced by L < U
U = 4.675530093604550951634
print("\nbound L >= 1 + 4/w(delta) for 17 squares (k=4):")
for deg in (0, 2, 4, 5, 5.34, 6, 10, 20, 39.805, 45):
    d = math.radians(deg)
    print(f"  delta = {deg:6.3f} deg -> L >= {1 + 4/w(d):.6f}")

lo, hi = 0.0, math.pi/4
for _ in range(200):
    mid = (lo+hi)/2
    if 1 + 4/w(mid) > U: lo = mid
    else: hi = mid
print(f"\nthreshold: L < U forces delta > {math.degrees(lo):.6f} deg = {lo:.9f} rad")
print(f"  check: 1 + 4/w(delta*) = {1 + 4/w(lo):.15f}  vs U = {U:.15f}")
print(f"  all-axis-parallel (delta=0): L >= {1 + 4/w(0):.6f}")

# sanity: the actual optimal packing has delta = 39.805 deg
d_actual = math.radians(39.80495897976776)
print(f"\ncandidate packing: delta = 39.805 deg, bound gives L >= {1 + 4/w(d_actual):.6f} <= U ok")
