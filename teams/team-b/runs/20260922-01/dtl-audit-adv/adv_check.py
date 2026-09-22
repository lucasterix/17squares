"""Independent EXACT checks of the adversary `dtl-audit-adv` (Team B, round 20260922-01).

Replay (from this directory, Python 3.12 stdlib):   python -B adv_check.py
Expected last line:  ADV CHECKS: ALL PASSED

Nothing from ../dtl-audit/ is imported.  Every decision is exact (Fraction / int / Q(sqrt2)).
Floats appear only inside f-strings for printing.

P1  TEAM-B-R01-DTLCOMMON
    P1a  the four certified (beta2, eps) instances satisfy the hypotheses exactly;
         bracket of b*; FC1 non-coverage remark.
    P1b  the proof's explicit lines (phi = theta0, h = 1, rho, t0) re-evaluated with a
         BRUTE-FORCE chord of [0,V]^2 (half-plane clipping, no chord formula), for signed
         theta0 in all eight fold-symmetric positions and a Pythagorean grid of fold(theta0)
         in [0, beta2]: N(V) <= 16.  (Sampling test of the analytic proof, not needed by it.)
    P1c  covering test: squares of signed angle theta0 + a, |a| <= eps, at pseudo-random
         rational positions in [0,V]^2 each meet a line of the progression in an open chord
         >= 1 (brute force).  (Sampling test of Fact 2 / window, not needed by the proof.)
    P1d  E1 negative control from archive/legacy_workspace/candidate_data.json.
    P1e  sanity constructions: exact admissible packings with common tilt beta2 (and a
         spread-eps variant) at L = 504/100 and 51/10; DTL inequality consistency on them.
P2  Riemann-sum no-go
    P2a  universal no-go by a closed-form bound: g(h) >= 16 on (0,1] iff
         L^2 - 2L >= 17/2 (and a trivial small-h case); certified for L = 41/10 and for the
         sharper L = 40823/10000 (> 1 + sqrt(19/2) = 4.08221...).
    P2b  tilt-spread no-go (T_spr = {k pi/34}) via a discriminant, exact.
    P2c  axis direction (phi = 0): exact finite argument that N <= 16 forces L < 5/sqrt2,
         and the producer's part-A instance re-evaluated with brute-force chords.
P3  diagonal obstruction: EXACT exhaustive cell sweep over (rho, u0) for rho in [1/4, 1]
    (all offsets via periodicity, all k), plus a layer bound for rho <= 1/4.
"""
import json
import os
import random
import sys
from fractions import Fraction as Fr
from math import floor, ceil

from adv_exact import (Q2, sqrt2_bracket, pyth, rot_mul, rot_neg, square_halfplanes,
                       square_vertices, box_halfplanes, open_chord, support_min,
                       check_packing)

V = Fr(11689, 2500)
S2LO, S2HI = sqrt2_bracket()
FAILS = []


def check(cond, msg):
    if not cond:
        FAILS.append(msg)
        print("   FAIL:", msg)
    return cond


def fl(x):
    return float(x) if not isinstance(x, Q2) else x.approx()


# ============================================================== P1
INSTANCES = [(Fr(131, 2000), Fr(3, 2500)), (Fr(42, 625), Fr(1, 2000)),
             (Fr(681, 10000), Fr(1, 10000)), (Fr(343, 5000), Fr(0))]


def lam1(cs):
    c, s = cs
    return c + s - 2 * s * c           # lambda(a,1) = cos a + sin a - sin 2a


def Fbeta(cs, L=V):
    c, s = cs
    return L * (c + s) - 2 * s * c      # F(beta) = L w(beta) - sin 2 beta


def P1a():
    print("P1a: hypotheses of the four certified instances (exact)")
    for tb, te in INSTANCES:
        cb, sb = pyth(tb)
        ce, se = pyth(te)
        check(tb >= 0 and cb >= sb, "beta2 in [0, pi/4]")
        check(te >= 0 and ce > se, "eps in [0, pi/4)")
        lhs, rhs = Fbeta((cb, sb)), 5 * lam1((ce, se))
        check(lhs < rhs, f"F(beta2) < 5 lambda(eps,1) for {tb},{te}")
        check(V < 5 * cb, "V/cos beta2 < 5")
        fc1 = 2 + Fr(3) / (cb + sb)
        print(f"   tau_b={tb}, tau_e={te}: 5 lam - F = {fl(rhs - lhs):.3e} > 0;"
              f" 5 - V/cos = {fl(5 - V / cb):.4f};  FC1 bound 2+3/w = {fl(fc1):.5f} (< V: {fc1 < V})")
    lo, hi = pyth(Fr(686, 10000)), pyth(Fr(687, 10000))
    check(Fbeta(lo) < 5 < Fbeta(hi), "b* bracket")
    # FC1 threshold: 2 + 3/w(b) = V  <=>  w = 3/(V-2); bracket by Pythagorean angles
    f1, f2 = pyth(Fr(6511, 100000)), pyth(Fr(6513, 100000))
    check(2 + 3 / (f1[0] + f1[1]) > V > 2 + 3 / (f2[0] + f2[1]), "FC1 threshold bracket")
    print("   b* in (2atan .0686, 2atan .0687); FC1 threshold in (2atan .06511, 2atan .06513)"
          " ~ (7.4507, 7.4530) deg")


def eight_positions(cs):
    """(cos, sin) of theta0 for the 8 signed angles with the same fold."""
    c, s = cs
    return [(c, s), (c, -s), (-s, c), (s, c), (-c, -s), (-c, s), (s, -c), (-s, -c)]


def proof_lines(theta0, tb_cs_fold, te_cs):
    """The proof's parameters: rho, t0 (offset above m_B), for B = [0,V]^2."""
    cb, sb = tb_cs_fold
    sig = sb * cb
    E = V * (cb + sb)
    lo_rho, hi_rho = Fbeta((cb, sb)) / 5, lam1(te_cs)
    assert lo_rho < hi_rho
    rho = (lo_rho + hi_rho) / 2
    if sb == 0:
        t0 = V - 4 * rho
    else:
        a = max(Fr(0), E - sig - 5 * rho)
        assert a < sig
        t0 = (a + sig) / 2
    return rho, t0


def count_N(L, u, rho, c0, weights_h=Fr(1)):
    """N = sum_k floor(S(c0 + k rho)/h) with S by brute force (all lines meeting int B)."""
    B = box_halfplanes(L)
    corners = [(Fr(0), Fr(0)), (L, Fr(0)), (L, L), (Fr(0), L)]
    mB = support_min(corners, u)
    MB = -support_min(corners, (-u[0], -u[1]))
    k1 = floor((mB - c0) / rho) - 1
    k2 = ceil((MB - c0) / rho) + 1
    N, rows = 0, []
    for k in range(k1, k2 + 1):
        c = c0 + k * rho
        S = open_chord(B, u, c)
        m = floor(S / weights_h)
        N += m
        rows.append((k, c, S, m))
    return N, rows


def P1b():
    print("P1b: proof's explicit lines, brute-force chords, 8 signed positions x grid of fold")
    worst = 0
    ntest = 0
    for tb, te in INSTANCES:
        ce_se = pyth(te)
        for j in range(0, 13):
            tau = tb * Fr(j, 12)                       # fold(theta0) = 2atan(tau) <= beta2
            fcs = pyth(tau)
            for u in eight_positions(fcs):
                rho, t0 = proof_lines(u, fcs, ce_se)
                corners = [(Fr(0), Fr(0)), (V, Fr(0)), (V, V), (Fr(0), V)]
                c0 = support_min(corners, u) + t0
                N, rows = count_N(V, u, rho, c0)
                ntest += 1
                worst = max(worst, N)
                check(N <= 16, f"P1b N={N} tau={tau} u={u}")
                check(rho < lam1(ce_se), "rho < lambda(eps,1)")
    print(f"   {ntest} (instance, fold, signed position) cases: max N(V) = {worst} <= 16")


def P1c():
    print("P1c: covering test (h = 1): every sampled square meets a line with open chord >= 1")
    rnd = random.Random(20260922)
    ntest = 0
    for tb, te in INSTANCES:
        ce_se = pyth(te)
        for j in (0, 6, 12):
            fcs = pyth(tb * Fr(j, 12))
            for u in eight_positions(fcs)[:4]:
                rho, t0 = proof_lines(u, fcs, ce_se)
                corners = [(Fr(0), Fr(0)), (V, Fr(0)), (V, V), (Fr(0), V)]
                c0 = support_min(corners, u) + t0
                for k in range(-2, 3):
                    a_cs = pyth(te * Fr(k, 2)) if te else (Fr(1), Fr(0))
                    th = rot_mul(u, a_cs)                  # signed angle theta0 + a
                    ext = (abs(th[0]) + abs(th[1])) / 2
                    for _ in range(6):
                        x = ext + (V - 2 * ext) * Fr(rnd.randrange(10 ** 6), 10 ** 6)
                        y = ext + (V - 2 * ext) * Fr(rnd.randrange(10 ** 6), 10 ** 6)
                        Q = square_halfplanes((x, y), th)
                        vs = square_vertices((x, y), th)
                        m = support_min(vs, u)
                        M = -support_min(vs, (-u[0], -u[1]))
                        kk = range(floor((m - c0) / rho) - 1, ceil((M - c0) / rho) + 2)
                        best = max(open_chord(Q, u, c0 + q * rho) for q in kk)
                        ntest += 1
                        check(best >= 1, f"P1c square not covered u={u} a={a_cs}")
    print(f"   {ntest} squares tested: all covered")


def E1_classes():
    root = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                         *[".."] * 5))
    d = json.load(open(os.path.join(root, "archive", "legacy_workspace",
                                    "candidate_data.json")))
    sq = [(Fr(s["cos"]), Fr(s["sin"])) for s in d["squares"]]
    for c, s in sq:
        assert abs(c * c + s * s - 1) < Fr(1, 10 ** 50)
    return sq, Fr(d["L"])


def P1d():
    print("P1d: E1 negative control (60-digit data)")
    sq, L = E1_classes()
    check(L <= V, "E1 at L <= V")
    ce, se = pyth(INSTANCES[0][1])                   # widest eps
    c2, s2 = rot_mul((ce, se), (ce, se))
    c4, s4 = rot_mul((c2, s2), (c2, s2))             # sin(4 eps_max) exactly
    # fold(x) > 2 eps  <=>  |sin 2x| > sin 4 eps   (both sides in [0, pi/2])
    best = Fr(0)
    for i in range(17):
        for j in range(17):
            cr = sq[i][0] * sq[j][0] + sq[i][1] * sq[j][1]
            sr = sq[i][1] * sq[j][0] - sq[i][0] * sq[j][1]
            best = max(best, abs(2 * sr * cr))
    # data error: |c^2+s^2-1| < 1e-50, so |2 sr cr| is within 1e-45 of the true |sin 2x|
    check(best - Fr(1, 10 ** 45) > s4, "E1 has a pair at folded distance > 2 eps_max")
    print(f"   max_ij |sin 2(theta_i - theta_j)| = {fl(best):.6f} > sin(4 eps_max) = {fl(s4):.6f}:"
          " E1 (and every image under the square's symmetry group) is outside every domain")
    # classes of signed angles mod pi/2 (printing only)
    import math
    angs = sorted({round(math.degrees(math.atan2(float(s), float(c))) % 90, 3) for c, s in sq})
    print(f"   E1 signed angle classes mod 90 deg (float, printing): {angs}")


def row_packing(L, cs, y1, gap=Fr(0), xgap=Fr(0), spread=None, nrows=5):
    """Common-tilt row packing in [0,L]^2 (frame X along e1=(c,s), Y along e2=(-s,c)).
    Row r occupies Y in [y_r, y_r + 1], y_r = y1 + r (1 + gap); squares at X = lo + i (1 + xgap).
    Rational data; admissibility is checked separately by the exact SAT checker."""
    c, s = cs
    out = []
    for r in range(nrows):
        y = y1 + r * (1 + gap)
        lo = max((y + 1) * s / c, -y * c / s) + xgap
        hi = min((L + y * s) / c, (L - (y + 1) * c) / s) - xgap
        i = 0
        while lo + i * (1 + xgap) + 1 <= hi:
            X = lo + i * (1 + xgap) + Fr(1, 2)
            Y = y + Fr(1, 2)
            center = (X * c - Y * s, X * s + Y * c)
            ang = cs
            if spread is not None:
                ang = rot_mul(cs, spread[len(out) % len(spread)])
            out.append((center, ang))
            i += 1
    return out


def P1e():
    print("P1e: sanity constructions (exact packings in the domain's angle class, L > V)")
    tb, te = INSTANCES[0]
    cs = pyth(tb)
    Ldtl = (5 + 2 * cs[0] * cs[1]) / (cs[0] + cs[1])
    # (i) exact common tilt beta2, L = 504/100
    L1 = Fr(504, 100)
    P = row_packing(L1, cs, Fr(-2686, 10000))[:17]
    ok, why = check_packing(P, L1)
    check(ok and len(P) == 17, f"P1e common-tilt packing: {why}, {len(P)}")
    print(f"   17 squares, all signed angles = beta2 = 2atan({tb}), admissible in [0, {L1}]^2 (exact SAT)")
    # (ii) spread variant: angles beta2 + a, a in {-eps, 0, +eps}, L = 51/10, small gaps
    ce = pyth(te)
    spread = [rot_neg(ce), (Fr(1), Fr(0)), ce]
    L2 = Fr(51, 10)
    P2 = row_packing(L2, cs, Fr(-13, 50), gap=Fr(1, 100), xgap=Fr(1, 50), spread=spread)[:17]
    ok2, why2 = check_packing(P2, L2)
    check(ok2 and len(P2) == 17, f"P1e spread packing: {why2}, {len(P2)}")
    print(f"   17 squares, signed angles beta2 + {{-eps,0,+eps}} (eps = 2atan({te})),"
          f" admissible in [0, {L2}]^2 (exact SAT)")
    # consistency: the generalized corollary must NOT apply at these L (it would be false):
    for L in (L1, L2):
        FL = Fbeta(cs, L)
        cond = FL < 5 * lam1(ce) and L < 5 * cs[0]
        check(not cond, "generalized corollary hypothesis fails at a feasible L")
        print(f"   L = {L}: L w - sin2b = {fl(FL):.5f} >= 5 lam(eps,1) = {fl(5 * lam1(ce)):.5f}"
              f" (hypothesis false, consistent)")
    # sharpness at beta2 = 0 (eps = 0): the generalized hypothesis L w(0) - 0 < 5 is L < 5, and
    # 17 axis-parallel squares fit in [0,5]^2 (5x5 grid, first 17 cells): exact, tight.
    G = [((Fr(2 * i + 1, 2), Fr(2 * j + 1, 2)), (Fr(1), Fr(0))) for i in range(5) for j in range(5)][:17]
    okg, _ = check_packing(G, Fr(5))
    check(okg, "axis-parallel packing at L = 5")
    print("   beta2 = 0: generalized statement excludes exactly L < 5; exact packing at L = 5 exists (tight)")
    print(f"   DTL common-tilt bound at beta2: (5 + sin 2b)/w = {fl(Ldtl):.5f} (> V = {fl(V)});"
          " rows need ~5.033 (float, disc_rows_float.py): the bound is valid, not sharp")
    # DTL inequality on the actual packing P (h = 1, phi = beta2): each square covered and
    # N(L1) >= 17 for a sample of admissible (rho, c0)
    u = cs
    for rho in (Fr(1, 2), Fr(9, 10), Fr(99, 100)):
        for j in range(7):
            c0 = rho * Fr(j, 7)
            N, rows = count_N(L1, u, rho, c0)
            pairs = 0
            for (k, c, S, m) in rows:
                lens = [open_chord(square_halfplanes(*A), u, c) for A in P]
                check(sum(lens) <= S, "capacity (Fact 3) on an actual packing")
                pairs += sum(1 for x in lens if x >= 1)
            check(pairs >= 17 and N >= pairs, "DTL chain on an actual packing")
    print("   DTL chain 17 <= #pairs <= N verified on the exact packing for 21 (rho, c0)")


# ============================================================== P2
def P2a():
    print("P2a: universal no-go, closed form")
    # For 0 < h <= 1, rho < r*(h) = min(1, sqrt2 - h), Riemann bound:
    #   N > g(h) = (L^2/h - sqrt2 L)/r*(h) - sqrt2 L/h - 1.
    # (i) h <= sqrt2 - 1: r* = 1, g decreasing in h, g >= (L^2 - sqrt2 L)(sqrt2 + 1) - sqrt2 L - 1.
    # (ii) h in [sqrt2-1, 1]: h(sqrt2-h)(g - 16) = 17 h^2 - 17 sqrt2 h + L^2 - 2L
    #      >= L^2 - 2L - 17/2   (minimum at h = sqrt2/2).
    for L in (Fr(41, 10), Fr(40823, 10000)):
        s2 = Q2(0, 1)
        gA = (L * L - s2 * L) * (s2 + 1) - s2 * L - 1
        check(gA >= 16, f"P2a case (i) L={L}")
        check(L * L - 2 * L >= Fr(17, 2), f"P2a case (ii) L={L}")
        check(L * L - S2HI * L > 0, "positivity")
        print(f"   L = {L}: case(i) g >= {gA.approx():.4f}; case(ii) L^2-2L-17/2 = "
              f"{fl(L * L - 2 * L - Fr(17, 2)):.5f} >= 0  =>  N >= 17")
    # sharpness of the closed form at L < 1 + sqrt(19/2): g(sqrt2/2) < 16
    L = Fr(4082, 1000)
    check(L * L - 2 * L < Fr(17, 2), "closed form threshold")
    print("   the Riemann bound alone is decisive exactly for L >= 1 + sqrt(19/2) ~ 4.08221")


def P2b():
    print("P2b: tilt-spread no-go T_spr = {k pi/34}, closed form")
    L = Fr(41, 10)
    dhi = Fr(22, 7 * 68)                    # delta = pi/68 <= 22/476
    klo = 1 - 2 * dhi * dhi                 # cos 2 delta >= 1 - 2 delta^2 >= klo
    hmax = 1 / (1 - dhi * dhi / 2)          # >= 1/cos delta >= h
    # case r = sqrt2 - h k : h(sqrt2 - hk)(g-16) = 17k h^2 - sqrt2(17 + L(1-k)) h + L^2 - 2L,
    # nonnegative for all h when Delta(k) = 2(17 + L(1-k))^2 - 68 k (L^2 - 2L) <= 0;
    # Delta is decreasing in k, so Delta(klo) <= 0 suffices.
    Delta = 2 * (17 + L * (1 - klo)) ** 2 - 68 * klo * (L * L - 2 * L)
    check(Delta < 0, "P2b discriminant")
    # case r = 1 + delta: g decreasing in h (needs L/(1+delta) > sqrt2), reduces to the switch point
    check(L / (1 + dhi) > S2HI, "P2b small-h monotonicity")
    check(L * L / hmax - S2HI * L > 0, "P2b positivity")
    check(S2LO - hmax * 1 > 0, "sqrt2 - h k > 0")
    print(f"   Delta(k_lo) = {fl(Delta):.4f} < 0  =>  N >= 17 for every admissible parameter set at 41/10")
    L2 = Fr(4091, 1000)                     # sharpened: same argument at L = 4.091
    Delta2 = 2 * (17 + L2 * (1 - klo)) ** 2 - 68 * klo * (L2 * L2 - 2 * L2)
    check(Delta2 < 0 and L2 / (1 + dhi) > S2HI and L2 * L2 / hmax - S2HI * L2 > 0, "P2b sharpened")
    print(f"   sharpened: Delta(k_lo) at L = {L2} is {fl(Delta2):.4f} < 0 (Phi(T_spr) <= 4.091)")


def P2c():
    print("P2c: axis direction phi = 0 (exact finite argument) + producer's part-A instance")
    # N = K * q with K = #lines in (0,L) >= ceil(L/rho) - 1, q = floor(L/h).
    # N <= 16, rho < min(1, sqrt2 - h), 0 < h <= 1  =>  rho >= L/(K+1), h > L/(q+1).
    # If h < sqrt2 - 1: q+1 > L/h > L/(sqrt2-1) and K+1 >= L/rho > L, so for L >= 3:
    #   q >= 8, K >= 3, K q >= 24 > 16.  Else rho + h < sqrt2  =>  L (1/(K+1) + 1/(q+1)) < sqrt2.
    L = Fr(35356, 10000)                                   # > 5/sqrt2 = 3.535533...
    check(L * L * 2 > 25, "L > 5/sqrt2")
    for K in range(1, 17):
        for q in range(1, 17):
            if K * q <= 16:
                val = L * (Fr(1, K + 1) + Fr(1, q + 1))
                check(val * val >= 2, f"P2c (K,q)=({K},{q})")
    check(L / (S2HI - 1) >= 7 + 1 and L >= 3, "P2c small-h branch")
    print(f"   no (K, q) with K q <= 16 admits L = {L}: sup over phi = 0 is 5/sqrt2 (not attained)")
    # the part-A instance with brute-force chords: phi = 0, h = 70711/100000, rho = c0 = 7071/10000
    h, rho = Fr(70711, 100000), Fr(7071, 10000)
    check(rho < 1 and rho + h < S2LO and h <= 1, "part-A admissibility")
    N, _ = count_N(Fr(35355, 10000), (Fr(1), Fr(0)), rho, rho, h)
    check(N == 16, "part-A N")
    print(f"   part A (phi=0, h=70711/1e5, rho=c0=7071/1e4, L=3.5355): N = {N}")


# ============================================================== P3
def P3():
    print("P3: diagonal obstruction, exact cell sweep (h = 1, all offsets, all k)")
    D = Q2(0, V)                                  # D = V sqrt2
    check(D < 7 and D > 6, "6 < D < 7")
    J = range(1, 7)
    a = {j: (D - j) / 2 for j in J}               # |u| <= a_j  <=>  S >= j  (u = t - D/2)
    check(all(a[j] > 0 for j in J), "a_6 > 0")
    RLO = Fr(1, 4)

    def N_at(rho, u0):
        tot = 0
        for j in J:
            hi = ((a[j] - u0) / rho).floor()
            lo = ((-a[j] - u0) / rho).ceil()
            tot += max(0, hi - lo + 1)
        return tot

    # critical rho: two breakpoints +-a_j coincide mod rho
    diffs = set()
    for j in J:
        for jj in J:
            if j != jj:
                diffs.add(Q2(Fr(abs(j - jj), 2)))
            diffs.add(a[j] + a[jj])
    crit = [Q2(RLO), Q2(1)]
    for X in diffs:
        m = 1
        while True:
            r = X / m
            if r < RLO:
                break
            if r <= 1:
                crit.append(r)
            m += 1
    # exact sort (Q2 comparisons) and dedupe
    import functools
    crit.sort(key=functools.cmp_to_key(lambda x, y: (x - y).sign()))
    uniq = [crit[0]]
    for r in crit[1:]:
        if not (r == uniq[-1]):
            uniq.append(r)
    best, arg, ncells = None, None, 0
    for r1, r2 in zip(uniq, uniq[1:]):
        rs = Fr((r1.approx() + r2.approx()) / 2).limit_denominator(10 ** 12)
        assert r1 < Q2(rs) < r2
        bps = []
        for j in J:
            for x in (a[j], -a[j]):
                bps.append(x - Q2(rs) * (x / rs).floor())
        bps.sort(key=functools.cmp_to_key(lambda x, y: (x - y).sign()))
        for i in range(len(bps)):
            p = bps[i]
            q = bps[i + 1] if i + 1 < len(bps) else bps[0] + rs
            assert p < q
            u0 = (p + q) / 2
            n = N_at(rs, u0)
            ncells += 1
            if best is None or n < best:
                best, arg = n, (rs, u0)
    check(best >= 17, "P3 sweep min >= 17")
    print(f"   rho in [1/4, 1]: {len(uniq) - 1} rho-strips, {ncells} cells, exact minimum of N = {best}"
          f" at rho ~ {fl(arg[0]):.5f}, u0 ~ {arg[1].approx():.5f}")
    # layer bound for rho <= 1/4: a closed interval of length 2 a_j holds >= floor(2 a_j / rho)
    lay = sum(((2 * a[j]) / RLO).floor() for j in J)
    check(lay >= 17, "P3 layer bound")
    print(f"   rho <= 1/4: layer bound N >= {lay}")
    # tightness witness recomputed with the brute-force-free formula at the argmin
    return best


if __name__ == "__main__":
    P1a(); P1b(); P1c(); P1d(); P1e()
    P2a(); P2b(); P2c()
    P3()
    print("ADV CHECKS: ALL PASSED" if not FAILS else f"ADV CHECKS: {len(FAILS)} FAILURES")
    sys.exit(1 if FAILS else 0)
