"""Task 3: TA1 (thm:twoparameter) ingredients, exact.

 A. trapezoidal chord profile (vertical AND horizontal) equals the edge-
    inequality chord exactly, for many Pythagorean frames of both signs and
    all quadrants; both are piecewise linear with knots at the vertex
    abscissae, so agreement at knots and piece midpoints proves agreement
    on the whole line for that frame (COMPUTED_RIGOROUS per frame; the
    general statement is the analytic proof in REPORT.md);
 B. superlevel sets {chord > z} = centred open interval of length
    w - z(w^2-1), using the exact identity 2ac = w^2 - 1;
 C. one-dimensional band lemmas used by TA1 (meets exactly one band,
    containment in [ks,(k+1)s+d], |T| >= min(h, f-d), strictness), exact on
    a rational grid (supplementary to the proof);
 D. the pair-separation bound ||z1-z2||_inf >= p_12: per-normal identity of
    the half-width sum, l1-norm of normals, exact tight (touching)
    configurations, and a sampled exact test (COMPUTED);
 E. sign dependence of the relative angle (Correction 4): exact identity
    W(x+y) - W(y-x) = 2 sin x (cos y - sin y), witnesses that TA1 forces
    only ONE large tilt, and a pair whose TA1 status depends on the sign;
 F. axis-parallel partner exclusion (consequence of TA1), exact margin.

Own code; nothing imported from any producer.
Replay: /opt/homebrew/bin/python3 check_task3_ta1.py
"""
import json
import random
import sys
from fractions import Fraction as F

from kernel import (V, S, D_, GAMMA, DD, H, SQRT2_LO, SQRT2_HI, Sq, chord_len,
                    sat_gap, f_of_w, pyth)

results = []


def check(name, cond, detail=""):
    results.append((name, bool(cond), str(detail)))
    print(("PASS " if cond else "FAIL ") + name + ("  " + str(detail) if detail else ""))


def reduced(c, a):
    """(c', a') with c' >= a' >= 0: cos and sin of the unsigned tilt."""
    x, y = abs(c), abs(a)
    return (max(x, y), min(x, y))


def profile(c, a, dx):
    """Trapezoidal formula of TOKEN_STRUCTURE (plateau 1/cos t on
    |dx| <= (cos t - sin t)/2, tails of slope 1/(sin t cos t), 0 beyond w/2;
    at t = 0: 1 on the OPEN projection, 0 on its closed complement)."""
    cp, ap = reduced(c, a)
    w = cp + ap
    x = abs(dx)
    if ap == 0:
        return F(1) if x < F(1, 2) else F(0)
    if x >= w / 2:
        return F(0)
    if x <= (cp - ap) / 2:
        return 1 / cp
    return (w / 2 - x) / (ap * cp)


frames = [(F(1), F(0)), (F(0), F(1)), (F(-1), F(0))]
for (m, n) in [(2, 1), (3, 2), (4, 1), (5, 2), (7, 3), (12, 5), (41, 17), (99, 41),
               (128, 1), (129, 1), (240, 1), (29, 12), (70, 29), (239, 99), (6, 5),
               (11, 10), (100, 99)]:
    c, a = pyth(m, n)
    for (sc, sa) in [(1, 1), (1, -1), (-1, 1), (-1, -1)]:
        frames.append((sc * c, sa * a))
        frames.append((sa * a, sc * c))

bad_profile = 0
bad_super = 0
n_frames = 0
for (c, a) in frames:
    Q = Sq(0, 0, c, a)
    cp, ap = reduced(c, a)
    w = cp + ap
    n_frames += 1
    # knots: vertex abscissae +-(cp+ap)/2, +-(cp-ap)/2 ; plus points outside
    knots = sorted(set([-(w / 2), -(cp - ap) / 2, (cp - ap) / 2, w / 2]))
    pts = list(knots)
    for i in range(len(knots) - 1):
        pts.append((knots[i] + knots[i + 1]) / 2)
    pts += [w / 2 + F(1, 7), -(w / 2) - F(1, 7), F(0)]
    for dx in pts:
        if chord_len(Q.vchord(dx)) != profile(c, a, dx):
            bad_profile += 1
        if chord_len(Q.hchord(dx)) != profile(c, a, dx):
            bad_profile += 1
    # superlevel sets for several levels 0 <= z < 1
    for z in [F(0), GAMMA, D_, F(1, 2), F(99, 100)]:
        half = w / 2 - z * ap * cp
        if 2 * ap * cp != w * w - 1:
            bad_super += 1
        if 2 * half != f_of_w(w, z):
            bad_super += 1
        if ap > 0:
            # chord equals z at the two endpoints, exceeds z inside, below z outside
            for sgn in (1, -1):
                e = sgn * half
                if profile(c, a, e) != z or chord_len(Q.vchord(e)) != z:
                    bad_super += 1
                inside = sgn * (half - F(1, 10 ** 6))
                outside = sgn * (half + F(1, 10 ** 6))
                if not chord_len(Q.vchord(inside)) > z:
                    bad_super += 1
                if chord_len(Q.vchord(outside)) > z:   # outside: chord <= z
                    bad_super += 1
        else:
            # t = 0: {chord > z} = open projection (-1/2,1/2), length 1 = f(1)
            if f_of_w(w, z) != 1 or chord_len(Q.vchord(F(1, 2))) != 0 or \
               chord_len(Q.vchord(F(1, 2) - F(1, 10 ** 6))) != 1:
                bad_super += 1
    # level z = 1 (core chord property) for t > 0: {chord > 1} has length ell
    if ap > 0:
        ell = w - (w * w - 1)
        for sgn in (1, -1):
            if chord_len(Q.vchord(sgn * ell / 2)) != 1:
                bad_super += 1
        # the open core of side ell lies in int Q: corner local coords <= w*ell/2 <= 1/2
        if not (w * ell <= 1):
            bad_super += 1
check(f"A. chord profile = edge-inequality chord (vertical and horizontal), {n_frames} frames",
      bad_profile == 0, bad_profile)
check("B. superlevel {chord>z} = centred open interval of length w - z(w^2-1); z=1 gives ell; w*ell<=1",
      bad_super == 0, bad_super)

# ---------------------------------------------------------------- C. band lemmas
bands = [(k * S + D_, (k + 1) * S) for k in range(4)]


def bands_met(lo, hi):
    return [k for k, (b0, b1) in enumerate(bands) if max(lo, b0) < min(hi, b1)]


bad_c = 0
tested_c = 0
fs = [D_ + F(i, 400) * (1 - D_) for i in range(1, 401, 7)] + [SQRT2_LO - GAMMA, F(1)]
for f in fs:
    if not f > D_:
        continue
    for i in range(0, 801):
        alpha = F(i, 800) * (V - f)
        lo, hi = alpha, alpha + f          # open A inside (0,V) (closure in [0,V])
        tested_c += 1
        met = bands_met(lo, hi)
        if not met:
            bad_c += 1                      # A must meet J since f > d
            continue
        if len(met) >= 2:
            # consecutive, and A contains the closed gap between them
            k = met[0]
            if met[1] != k + 1 or not (lo < (k + 1) * S and hi > (k + 1) * S + D_):
                bad_c += 1
            continue
        k = met[0]
        if not (k * S <= lo and hi <= (k + 1) * S + D_):
            bad_c += 1
        T = (max(lo, k * S + D_) - k * S, min(hi, (k + 1) * S) - k * S)
        if not (D_ <= T[0] < T[1] <= S):
            bad_c += 1
        if not (T[1] - T[0] >= min(H, f - D_)):
            bad_c += 1
check(f"C1. fat interval (f>d) meets J; one band => A in [ks,(k+1)s+d] and |T|>=min(h,f-d); "
      f"two bands => consecutive with the gap inside ({tested_c} exact cases)", bad_c == 0,
      (tested_c, bad_c))

bad_s = 0
grid = [D_ + F(i, 300) * (1 - D_) for i in range(1, 301)]
for f1 in grid:
    for f2 in grid[::3]:
        if f1 + f2 > DD:
            if not (min(H, f1 - D_) + min(H, f2 - D_) > H):
                bad_s += 1
check("C2. strictness: f1+f2 > D, f_i > d  =>  min(h,f1-d)+min(h,f2-d) > h (grid)",
      bad_s == 0, bad_s)

# ------------------------------------------------------------- D. pair separation
def Wabs(cD, sD):
    return abs(cD) + abs(sD)


def p12(Q1, Q2):
    cD = Q1.c * Q2.c + Q1.a * Q2.a          # cos(theta1 - theta2)
    sD = Q1.a * Q2.c - Q1.c * Q2.a          # sin(theta1 - theta2)
    return (1 + Wabs(cD, sD)) / (2 * max(Q1.w, Q2.w)), cD, sD


bad_d = 0
pairs = 0
pyf = [pyth(m, n) for (m, n) in [(2, 1), (3, 2), (4, 1), (5, 2), (7, 3), (12, 5), (41, 17),
                                  (99, 41), (128, 1), (240, 1), (29, 12), (70, 29), (6, 5)]]
pyf += [(F(1), F(0))]
allf = []
for (c, a) in pyf:
    allf += [(c, a), (c, -a), (a, c), (-a, c)]
for (c1, a1) in allf:
    for (c2, a2) in allf:
        Q1 = Sq(0, 0, c1, a1)
        Q2 = Sq(5, 5, c2, a2)
        pv, cD, sD = p12(Q1, Q2)
        pairs += 1
        if cD * cD + sD * sD != 1:
            bad_d += 1
        # half-width sum along each normal equals (1 + W(Delta))/2
        for (n1, n2) in ((c1, a1), (-a1, c1), (c2, a2), (-a2, c2)):
            h1 = (abs(n1 * c1 + n2 * a1) + abs(-n1 * a1 + n2 * c1)) / 2
            h2 = (abs(n1 * c2 + n2 * a2) + abs(-n1 * a2 + n2 * c2)) / 2
            if h1 + h2 != (1 + Wabs(cD, sD)) / 2:
                bad_d += 1
        # l1 norms of the normals
        if abs(c1) + abs(a1) != Q1.w or abs(c2) + abs(a2) != Q2.w:
            bad_d += 1
        # tight configuration: displacement p12 * sign-vector of the normal of the
        # square with larger w, along its first edge normal
        Qm = Q1 if Q1.w >= Q2.w else Q2
        n1, n2 = Qm.c, Qm.a
        sx = 1 if n1 >= 0 else -1
        sy = 1 if n2 >= 0 else -1
        Q2t = Sq(Q1.X + pv * sx, Q1.Y + pv * sy, c2, a2)
        g, _ = sat_gap(Q1, Q2t)
        dz = max(abs(Q2t.X - Q1.X), abs(Q2t.Y - Q1.Y))
        if not (g == 0 and dz == pv):
            bad_d += 1
check(f"D1. p_12: per-normal half-width identity, l1-norms, exact touching tight pairs ({pairs} pairs)",
      bad_d == 0, (pairs, bad_d))

random.seed(1729)
bad_r = 0
nr = 0
for _ in range(3000):
    (c1, a1) = random.choice(allf)
    (c2, a2) = random.choice(allf)
    dx = F(random.randint(-3000, 3000), 1000)
    dy = F(random.randint(-3000, 3000), 1000)
    Q1 = Sq(0, 0, c1, a1)
    Q2 = Sq(dx, dy, c2, a2)
    g, _ = sat_gap(Q1, Q2)
    if g >= 0:
        nr += 1
        pv, _, _ = p12(Q1, Q2)
        if max(abs(dx), abs(dy)) < pv:
            bad_r += 1
check(f"D2. sampled exact test: interior-disjoint pairs satisfy ||dz||_inf >= p_12 ({nr} pairs, COMPUTED)",
      bad_r == 0 and nr > 500, (nr, bad_r))

# ---------------------------------------------------- E. sign dependence (Corr. 4)
bad_e = 0
for (cx, sx_) in pyf:
    for (cy, sy_) in pyf:
        # tilts x <= y with (cos, sin) reduced
        cxr, sxr = reduced(cx, sx_)
        cyr, syr = reduced(cy, sy_)
        # order by tilt: larger sin => larger tilt (both in [0,pi/4])
        if sxr > syr:
            (cxr, sxr), (cyr, syr) = (cyr, syr), (cxr, sxr)
        same = Sq(0, 0, cxr, sxr), Sq(0, 0, cyr, syr)
        opp = Sq(0, 0, cxr, -sxr), Sq(0, 0, cyr, syr)
        _, c1, s1 = p12(*same)
        _, c2, s2 = p12(*opp)
        Wsame, Wopp = Wabs(c1, s1), Wabs(c2, s2)
        if Wopp - Wsame != 2 * sxr * (cyr - syr):
            bad_e += 1
        if Wopp < Wsame:
            bad_e += 1
check("E1. W(x+y) - W(y-x) = 2 sin x (cos y - sin y) >= 0 exactly (opposite signs never help)",
      bad_e == 0, bad_e)


def ta1_status(fr1, fr2, same_sign=True):
    c1, a1 = reduced(*fr1)
    c2, a2 = reduced(*fr2)
    Q1 = Sq(0, 0, c1, a1)
    Q2 = Sq(0, 0, c2, a2 if same_sign else -a2)
    f1, f2 = f_of_w(Q1.w), f_of_w(Q2.w)
    pv, _, _ = p12(Q1, Q2)
    alt1 = DD - f1 - f2
    alt2 = 2 * DD - f1 - f2 - 2 * pv
    return Q1.w, Q2.w, alt1, alt2


w1, w2, a1s, a2s = ta1_status((F(99, 101), F(20, 101)), (F(4, 5), F(3, 5)))
check("E2. witness: w1 = 119/101 < 121/100 and ALT1 holds with slack 282946313/5100500000",
      w1 == F(119, 101) and w1 < F(121, 100) and a1s == F(282946313, 5100500000), a1s)
w1, w2, a1s, a2s = ta1_status((F(14399, 14401), F(240, 14401)), (F(21, 29), F(20, 29)))
check("E3. witness: w1 = 14639/14401 < 121/100, ALT1 fails, ALT2 (same sign) holds, "
      "slack 423375364396777/71509732472810000",
      w1 == F(14639, 14401) and a1s < 0 and a2s == F(423375364396777, 71509732472810000),
      (a1s, a2s))
# its first tilt 2*atan(1/120) exceeds 1/64: atan(x) >= x - x^3/3
check("E3'. that tilt exceeds 1/64 (atan(1/120) >= 1/120 - 1/(3*120^3) > 1/128)",
      F(1, 120) - F(1, 3 * 120 ** 3) > F(1, 128))
# sign dependence: search a Pythagorean pair with ALT1 failing, ALT2 holding for
# equal signs and failing for opposite signs
found = None
cands = [pyth(m, n) for m in range(2, 60) for n in range(1, m) if m % 2 != n % 2]
cands = [reduced(c, a) for (c, a) in cands]
cands.sort(key=lambda t: t[1])
for fr1 in cands[::3]:
    for fr2 in cands[::3]:
        _, _, s1, s2 = ta1_status(fr1, fr2, True)
        _, _, o1, o2 = ta1_status(fr1, fr2, False)
        if s1 < 0 and s2 >= 0 and o2 < 0 and fr1[1] > 0 and fr2[1] > 0:
            found = (fr1, fr2, s2, o2)
            break
    if found:
        break
check("E4. exact pair whose TA1 status depends on the orientation signs "
      "(ALT2 holds for equal signs, fails for opposite signs)", found is not None,
      found and (str(found[0]), str(found[1]), str(found[2]), str(found[3])))

# ------------------------------------------------ F. axis-parallel partner
g_min_lo = F(3, 2) * SQRT2_LO - GAMMA          # min over w of f(w) + 1/w, at w = sqrt2
check("F1. g(w) = f(w) + 1/w decreasing on [1,sqrt2] (g' = 1 - 2 gamma w - 1/w^2 < 0 as 2gamma > 1)",
      2 * GAMMA > 1)
check("F2. ALT1 fails for a tilt-0 partner: 1 + (sqrt2 - gamma) > D", 1 + SQRT2_LO - GAMMA > DD)
check("F3. ALT2 fails for a tilt-0 partner: (3/2)sqrt2 - gamma > 2D - 2 (margin ~2.03e-5)",
      g_min_lo > 2 * DD - 2 and F(9, 2) > F(21213, 10000) ** 2, float(g_min_lo - (2 * DD - 2)))

npass = sum(1 for r in results if r[1])
print(f"SUMMARY {npass}/{len(results)} PASS")
json.dump({"checks": [{"name": n, "pass": p, "detail": d} for n, p, d in results],
           "summary": f"{npass}/{len(results)}"},
          open("task3_ta1.json", "w"), indent=1)
sys.exit(0 if npass == len(results) else 1)
