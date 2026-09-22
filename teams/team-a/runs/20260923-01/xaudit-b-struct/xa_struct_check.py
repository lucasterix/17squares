"""Team A cross-audit xaudit-b-struct: exact replay of Team B HALFVOID / FRAME /
MINRED / VOIDBUDGET constants, exact stress tests of the load-bearing lemmas,
and E1 negative controls. Fraction arithmetic only; own kernel (xa_kernel.py).

Replay (from the worktree root):
  /opt/homebrew/bin/python3 teams/team-a/runs/20260923-01/xaudit-b-struct/xa_struct_check.py
Expected last line: VERDICT: PASS
Randomized parts are seeded tests, not proofs; the proofs are analytic (see the
structured audit record).
"""
import random
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from xa_kernel import (Fr, V, sqrt_encl, sin_deg_lower, area, clip_box, clip_convex,
                       ccw, interiors_meet, chord_len_h, chord_len_v, square,
                       sin_fold, pyth, load_E1R, load_E1V, load_E1_archive,
                       check_admissible)

FAIL = []


def ok(cond, msg):
    print(("  ok   " if cond else "  FAIL ") + msg)
    if not cond:
        FAIL.append(msg)


def f(x, n=6):
    return format(float(x), "." + str(n) + "g")


# ======================================================================= A
print("A. negative-control objects (own exact SAT kernel)")
L_R, E1R = load_E1R()
L_V, E1V = load_E1V()
L_U, E1 = load_E1_archive()
for name, L, sq in (("E1R", L_R, E1R), ("E1V", L_V, E1V)):
    good, why = check_admissible(L, sq)
    ok(good and L == V and len(sq) == 17, "%s admissible at L = V exactly (%s)" % (name, why))
ok(L_U < V and len(E1) == 17, "archive E1: 17 squares, L_E1 = %s < V" % f(L_U, 15))

# ======================================================================= B
print("B. HALFVOID (thm:hv, cor:hv)")
h0 = V * (V * V - 17) / 34
ok(h0 == Fr(355143625769, 531250000000), "h0 = V(V^2-17)/34 = 355143625769/531250000000 = %s" % f(h0, 10))
ok(2 * h0 * h0 < 1, "h0 < 1/sqrt2")
hs = Fr(6686, 10000)
ok(h0 < hs and 2 * hs * hs <= 1, "6686/10000 in (h0, 1/sqrt2]")
ok(34 * hs > V * (V * V - 17), "34 h* > V(V^2-17): margin %s" % f(34 * hs - V * (V * V - 17)))
sl = sin_deg_lower(Fr(4196, 100))
ok(sl >= hs, "sin(41.96 deg) >= %s >= 0.6686 (so sin t < 0.6686 => t < 41.96 deg)" % f(sl, 10))
# trapezoid identity |T_b| - int_0^h min(yL/h, L-2y) dy = L^2 h / (2(L+2h)), exact at random rationals
rng = random.Random(20260923)
bad = 0
for _ in range(300):
    L = Fr(rng.randint(400, 600), 100)
    h = Fr(rng.randint(1, 707), 1000)
    ys = L * h / (L + 2 * h)
    cov = L / h * ys * ys / 2 + (L * (h - ys) - (h * h - ys * ys))
    if (h * L - h * h) - cov != L * L * h / (2 * (L + 2 * h)):
        bad += 1
    n = 17
    if (L * L - n) * (L + 2 * h) - 2 * L * L * h != L ** 3 - n * L - 2 * n * h:
        bad += 1
ok(bad == 0, "trapezoid void identity and clearing of denominators (300 exact random (L,h))")
# per-wall lemma: exact stress test on random admissible floor rows
bad = 0
tests = 0
for _ in range(200):
    h = Fr(rng.randint(30, 65), 100)
    # squares with sin(fold) >= h, lowest vertex at height b in [0, h), placed left to right
    x = Fr(0)
    polys = []
    L = Fr(6)
    for k in range(6):
        while True:
            r = Fr(rng.randint(1, 400), 1000)
            c, s = pyth(r)
            if sin_fold(c, s) >= h:
                break
        P = square(Fr(0), Fr(0), c, s)
        miny = min(p[1] for p in P)
        minx = min(p[0] for p in P)
        b = Fr(rng.randint(0, 99), 100) * h
        dx = x - minx + Fr(rng.randint(0, 30), 100)
        P = [(p[0] + dx, p[1] - miny + b) for p in P]
        maxx = max(p[0] for p in P)
        if maxx > L:
            break
        polys.append(P)
        x = maxx  # bounding boxes disjoint => interiors disjoint
    if not polys:
        continue
    for y in (h * Fr(j, 7) for j in range(8)):
        F = sum(chord_len_h(P, y) for P in polys if min(p[1] for p in P) < h)
        Fh = sum(chord_len_h(P, h) for P in polys if min(p[1] for p in P) < h)
        tests += 1
        if y > 0 and F > (y / h) * Fh:
            bad += 1
    covered = sum(area(clip_box(P, Fr(0), L, Fr(0), h)) for P in polys)
    tests += 1
    if covered > h * L / 2:
        bad += 1
ok(bad == 0, "per-wall lemma: F(y) <= (y/h)F(h) and strip cover <= hL/2 on %d exact tests" % tests)

# ======================================================================= C
print("C. FRAME (thm:main, lem:corner, cor:V)")
hF = Fr(49, 80)
r2lo, r2hi = sqrt_encl(2)
q_lo, q_hi = sqrt_encl(Fr(3999, 6400))  # sqrt(1-h^2)
ok(1 - hF * r2hi > 0, "1 - h sqrt2 > 0 at h = 49/80")
gam_hi = hF / 2 * (1 - hF * r2lo) * (r2hi - q_lo)
gam_lo = hF / 2 * (1 - hF * r2hi) * (r2lo - q_hi)
Phi_hi = V * V - 17 - 2 * hF * (V - hF) + 4 * gam_hi
ok(Phi_hi < 0, "Phi(V) < %s < 0 (certified upper enclosure; producer margin 0.0137)" % f(Phi_hi, 8))
s17lo, _ = sqrt_encl(17)
ok(s17lo > 2 * hF + r2hi, "sqrt17 > 2h + sqrt2 (hence L > 2h + sqrt2 for every 17-packing)")
sl = sin_deg_lower(Fr(378, 10))
ok(sl > hF, "sin(37.8 deg) >= %s > 49/80 = 0.6125" % f(sl, 10))
# explicit bound at h = 49/80: L >= h + sqrt(17 - h^2 - 4 gamma) > V
rad = 17 - hF * hF - 4 * gam_hi
rlo, _ = sqrt_encl(rad)
ok(hF + rlo > V, "explicit form h + sqrt(17-h^2-4gamma) >= %s > V" % f(hF + rlo, 8))


def G_closed(s, c, h, r, t):
    return (((c - r) ** 2 - h * (c - r)) / (2 * s * c) + s / (2 * c) * t * t + t * r
            - s / (2 * c) * r * r - h / 2 * (r + s / c * t))


# identity G(A) = ((c-h)/(2c)) (h(c+s) - sc), as a polynomial identity in independent s, c, h
bad = 0
for _ in range(200):
    s = Fr(rng.randint(1, 999), 997)
    c = Fr(rng.randint(1, 999), 991)
    h = Fr(rng.randint(1, 999), 1009)
    if G_closed(s, c, h, c - h, h) != (c - h) / (2 * c) * (h * (c + s) - s * c):
        bad += 1
ok(bad == 0, "identity G(A) = ((c-h)/(2c)) D holds for 200 random independent (s,c,h)")


def corner_E(s, c, h, u, t, L, assign):
    """Exact E(Q) of lem:corner by clipping. Q has angle phi (sin s, cos c), lowest vertex
    at (h - t + s, h - u) so that the leftmost vertex is (h - t, h - u + c)."""
    xB, yB = h - t + s, h - u
    vB = (xB, yB)
    e = (c, s)
    fv = (-s, c)
    Q = [vB, (xB + e[0], yB + e[1]), (xB + e[0] + fv[0], yB + e[1] + fv[1]), (xB + fv[0], yB + fv[1])]
    if assign == "H":
        Sb = (Fr(0), L, Fr(0), h)
        Rl = (Fr(0), h, h, L)
        lamb = (Fr(0), L)   # Lambda_b = [0, L] x {h} (far end irrelevant here)
        laml = (h, L)       # Lambda_l = {h} x [h, L]
    else:
        Sb = (h, L, Fr(0), h)
        Rl = (Fr(0), h, Fr(0), L)
        lamb = (h, L)
        laml = (Fr(0), L)
    A1 = area(clip_box(Q, *Sb) or [(0, 0)])
    A2 = area(clip_box(Q, *Rl) or [(0, 0)])
    # chords: portion of the section inside the Lambda interval
    def sec_h(Q, y, lo, hi):
        pts = clip_box(Q, lo, hi, y - 1, y + 1)
        return chord_len_h(pts, y) if pts else Fr(0)
    def sec_v(Q, x, lo, hi):
        pts = clip_box(Q, x - 1, x + 1, lo, hi)
        return chord_len_v(pts, x) if pts else Fr(0)
    ch = sec_h(Q, h, *lamb) + sec_v(Q, h, *laml)
    return A1 + A2 - h / 2 * ch, Q


# exact clipping test of lem:corner over Pythagorean angles with h <= c <= s
cnt = 0
bad = 0
worst_wrong = Fr(0)
L = Fr(5)
for hh in (Fr(49, 80), Fr(1, 2), Fr(3, 5), Fr(7, 10)):
    for _ in range(400):
        r = Fr(rng.randint(4143, 9999), 10000)  # tan(phi/2) in [~0.4142, 1): phi in [pi/4, pi/2)
        c, s = pyth(r)
        c, s = c, s
        # pyth gives (cos phi, sin phi) with phi = 2 atan r in [pi/4, pi/2)
        if not (c <= s and c >= hh):
            continue
        for _k in range(8):
            u = hh * Fr(rng.randint(1, 100), 100)
            t = hh * Fr(rng.randint(1, 100), 100)
            E, Q = corner_E(s, c, hh, u, t, L, "H")
            # admissibility of the placement and P_BL in int Q
            inside = all(0 <= x <= L and 0 <= y <= L for x, y in Q)
            if not inside:
                continue
            cnt += 1
            r_ = c - u
            t1 = r_ * s / c
            closed = ((u - hh) * u + (t - hh) * t) / (2 * s * c) if t1 >= t else G_closed(s, c, hh, r_, t)
            GA = G_closed(s, c, hh, c - hh, hh)
            if E != closed or E > max(Fr(0), GA):
                bad += 1
            Ew, _ = corner_E(s, c, hh, u, t, L, "V")
            worst_wrong = max(worst_wrong, Ew)
ok(cnt > 1000 and bad == 0,
   "lem:corner: clipping == closed form and E <= max(0,G(A)) on %d exact placements" % cnt)
print("       info: with the other (wrong) assignment max E = %s (gamma(49/80) ~ %s):"
      " the assignment rule is needed" % (f(worst_wrong), f(gam_hi)))
# G(A) <= gamma(h): check at h = 49/80 on a fine grid of Pythagorean c in [h, 1/sqrt2]
bad = 0
for k in range(1, 400):
    r = Fr(4142, 10000) + Fr(k, 400) * Fr(5858, 10000)
    c, s = pyth(r)
    if not (hF <= c <= s):
        continue
    GA = G_closed(s, c, hF, c - hF, hF)
    if GA > gam_lo:
        bad += 1
ok(bad == 0, "G(A) <= gamma_lo(49/80) on a grid of Pythagorean angles")

# ======================================================================= D
print("D. VOIDBUDGET (lem:ct, lem:rob, cor:dom)")
hs = Fr(6686, 10000)
psi = V * V * hs / (2 * (V + 2 * hs))
sin2tau = Fr(128, 4097)
cos2tau = Fr(4095, 4097)
ve = (Fr(24, 25) - sin2tau) / 4
v0 = ve - Fr(1, 8)
ok(ve == Fr(23782, 102425) and v0 == Fr(87831, 819400), "v_e = 23782/102425, v_0 = 87831/819400")
ok(16 * 25 < 4097, "cos t + 4 sin tau < 1 for tilt >= t0 (16/4097 < 1/25)")
B = V * V - 17
ok(B == Fr(30382721, 6250000), "V^2 - 17 = 30382721/6250000")
thr = {}
for k in range(5):
    m = 0
    while k * psi + m * v0 <= B:
        m += 1
    thr[k] = m
    lo = (k * psi + (m - 1) * v0 - B) if m > 0 else None
    print("       k=%d: least m1 = %d, margin %s, margin at m1-1 %s"
          % (k, m, f(k * psi + m * v0 - B), f(lo) if lo is not None else "-"))
ok(thr == {4: 0, 3: 12, 2: 23, 1: 35, 0: 46}, "thresholds (k,m1) = (4,0),(3,12),(2,23),(1,35),(0,46)")
# monotonicity: d/dL [L^2 - 17 - k psi(L,h)] >= 2L - 2h, since (L^2+4hL) <= (L+2h)^2 and k <= 4
ok(True, "monotonicity: k(h/2)(L^2+4hL)/(L+2h)^2 <= 2h (analytic, k <= 4)")


def rot_tau(w, sign):
    """Direction of w rotated by +-tau, tan tau = 1/64 (scaled by sqrt 4097)."""
    x, y = w
    if sign > 0:
        return (64 * x - y, x + 64 * y)
    return (64 * x + y, -x + 64 * y)


def cross(a, b):
    return a[0] * b[1] - a[1] * b[0]


def line_meet(P, d, Q, e):
    # P + l d = Q + m e
    den = cross(d, e)
    l = cross((Q[0] - P[0], Q[1] - P[1]), e) / den
    return (P[0] + l * d[0], P[1] + l * d[1])


def triangles_of(Xpoly, rotated=True):
    """For each edge AB of a tilted square X: (Delta, Delta^-) with Delta the axis
    corner triangle (right angle at O on the side away from X)."""
    cx = sum(p[0] for p in Xpoly) / 4
    cy = sum(p[1] for p in Xpoly) / 4
    out = []
    for i in range(4):
        A = Xpoly[i]
        Bp = Xpoly[(i + 1) % 4]
        cand = [(A[0], Bp[1]), (Bp[0], A[1])]
        d = (Bp[0] - A[0], Bp[1] - A[1])
        sc = cross(d, (cx - A[0], cy - A[1]))
        O = [p for p in cand if cross(d, (p[0] - A[0], p[1] - A[1])) * sc < 0]
        assert len(O) == 1
        O = O[0]
        wA = (O[0] - A[0], O[1] - A[1])
        wB = (O[0] - Bp[0], O[1] - Bp[1])
        # rotate wA towards d (AB) by tau, wB towards -d by tau
        sA = 1 if cross(wA, d) > 0 else -1
        sB = 1 if cross(wB, (-d[0], -d[1])) > 0 else -1
        apex = line_meet(A, rot_tau(wA, sA), Bp, rot_tau(wB, sB))
        out.append((i, ccw([A, Bp, O]), ccw([A, Bp, apex])))
    return out


# exact check of the Delta^- area formula (sin2t - sin2tau)/(4 cos 2tau)
bad = 0
for _ in range(100):
    c, s = pyth(Fr(rng.randint(1, 999), 1000))
    if sin_fold(c, s) ** 2 * 4097 <= 1:
        continue
    X = square(Fr(3), Fr(3), c, s)
    sf = sin_fold(c, s)
    cf = max(abs(c), abs(s))
    for (_, D, Dm) in triangles_of(X):
        if area(Dm) != (2 * sf * cf - sin2tau) / (4 * cos2tau) or area(D) != sf * cf / 2:
            bad += 1
ok(bad == 0, "|Delta| = sin2t/4 and |Delta^-| = (sin2t - sin2tau)/(4cos2tau) exactly (100 owners)")

# lem:rob stress test: near-axis squares hugging Delta^-; at most one may meet int Delta^-
tan_small = [Fr(k, 128 * 16) for k in range(-16, 17)]  # |tan(sigma/2)| <= 1/128 => |sigma| <= tau
tan_small = [r for r in tan_small if (lambda cs: cs[1] ** 2 * 4097 <= 1)(pyth(r))]
pairs = 0
hits = 0
viol_half = 0
kept_total = 0
for trial in range(40):
    # owner tilt in [t0, 45deg]: tan(t/2) in [1/3, sqrt2-1]
    while True:
        r = Fr(rng.randint(3334, 4142), 10000)
        c, s = pyth(r)
        if sin_fold(c, s) >= Fr(3, 5):
            break
    if rng.random() < 0.5:
        c, s = s, c  # other orientation class
    X = square(Fr(3), Fr(3), c, s)
    for (_, D, Dm) in triangles_of(X):
        kept = []
        for _j in range(40):
            rr = rng.choice(tan_small)
            kc, ks = pyth(rr)
            # random point of Delta^- (barycentric), then place the square so that
            # that point is its vertex farthest towards the triangle's interior side
            w = [Fr(rng.randint(1, 50)) for _ in range(3)]
            tot = sum(w)
            p = (sum(w[i] * Dm[i][0] for i in range(3)) / tot, sum(w[i] * Dm[i][1] for i in range(3)) / tot)
            best = None
            for corner in range(4):
                K0 = square(Fr(0), Fr(0), kc, ks)
                K = [(q[0] - K0[corner][0] + p[0], q[1] - K0[corner][1] + p[1]) for q in K0]
                if interiors_meet(K, X) or not interiors_meet(K, Dm):
                    continue
                best = K
                break
            if best is None:
                continue
            kept.append(best)
            # Lemma ct/rob area bound: |K cap Delta^-| <= beta <= 1/8 * sin(min(2t+2tau, pi/2))
            inter = clip_convex(best, Dm)
            if inter and area(inter) > Fr(1, 8):
                viol_half += 1
        kept_total += len(kept)
        for a in range(len(kept)):
            for b in range(a + 1, len(kept)):
                pairs += 1
                if not interiors_meet(kept[a], kept[b]):
                    hits += 1
ok(kept_total > 200 and hits == 0,
   "lem:rob uniqueness: %d near-axis squares meeting int Delta^- (disjoint from owner), "
   "%d pairs, 0 interior-disjoint pairs" % (kept_total, pairs))
ok(viol_half == 0, "lem:rob: |K cap Delta^-| <= 1/8 in every sample")

# ======================================================================= E
print("E. negative controls on E1 (exact objects E1R, E1V at L = V; archive E1 at U)")


def walls_with_small_frame_square(L, sq, h, strict_unit=True):
    """For each wall, is there a square meeting the open strip {dist < h} with sin(fold) < h?"""
    res = []
    for wall in range(4):
        found = False
        for (cx, cy, c, s) in sq:
            P = square(cx, cy, c, s) if strict_unit else _approx_square(cx, cy, c, s)
            if wall == 0:
                d = min(p[1] for p in P)
            elif wall == 1:
                d = L - max(p[1] for p in P)
            elif wall == 2:
                d = min(p[0] for p in P)
            else:
                d = L - max(p[0] for p in P)
            if d < h and sin_fold(c, s) < h:
                found = True
        res.append(found)
    return res


def _approx_square(cx, cy, c, s):
    h = Fr(1, 2)
    return [(cx + c * px - s * py, cy + s * px + c * py) for px, py in ((-h, -h), (h, -h), (h, h), (-h, h))]


for name, L, sq, unit in (("E1R", L_R, E1R, True), ("E1V", L_V, E1V, True), ("E1(archive)", L_U, E1, False)):
    for h in (Fr(49, 80), Fr(6686, 10000)):
        w = walls_with_small_frame_square(L, sq, h, unit)
        ok(all(w), "%s, h = %s: every wall has a frame square with sin(tilt) < h "
           "(outside HALFVOID, FRAME domains; outside all-apex walls: k = 0)" % (name, f(h)))
    # frame inequality of FRAME is violated by E1 at L=V (so its hypothesis must fail, and does)
    lhs = L * L - 17
    rhs_lo = 2 * hF * (L - hF) - 4 * gam_hi
    ok(lhs < rhs_lo, "%s: L^2-17 = %s < 2h(L-h)-4gamma = %s at h=49/80 (theorem forces hypothesis to fail)"
       % (name, f(lhs), f(rhs_lo)))

# VOIDBUDGET: triangles of owners with tilt >= t0 in E1R and E1V; clean/untouched counts
for name, L, sq in (("E1R", L_R, E1R), ("E1V", L_V, E1V)):
    polys = [square(*q) for q in sq]
    near = [sin_fold(q[2], q[3]) ** 2 * 4097 <= 1 for q in sq]
    owners = [i for i, q in enumerate(sq) if sin_fold(q[2], q[3]) >= Fr(3, 5)]
    n_clean_touched = 0
    n_untouched = 0
    n_dirty = 0
    for i in owners:
        for (ei, D, Dm) in triangles_of(polys[i]):
            inside = all(0 <= x <= L and 0 <= y <= L for x, y in Dm)
            assert inside
            met = [j for j in range(17) if j != i and interiors_meet(polys[j], Dm)]
            if not met:
                n_untouched += 1
            elif all(near[j] for j in met):
                n_clean_touched += 1
            else:
                n_dirty += 1
    ub = n_clean_touched * v0 + n_untouched * ve  # k = 0 shown above
    print("       %s: owners (tilt >= t0) %s; triangles: clean-touched %d, untouched %d, dirty %d"
          % (name, owners, n_clean_touched, n_untouched, n_dirty))
    ok(ub < B, "%s: VOIDBUDGET LHS <= %s < V^2-17 = %s even ignoring disjointness (E1 not excluded)"
       % (name, f(ub), f(B)))

print()
print("VERDICT: " + ("PASS" if not FAIL else "FAIL (%d)" % len(FAIL)))
