"""ca_sacdec.py -- non-author exact audit checks of the sac-decision lemmas (Team A run 20260924-14,
producer commit 179d77b1): BS (with consequence (b)), VS, VS-R, signed TS2, the moving-row / chord-endpoint
identity, the fixture VS3/VS3-R, and the controls (E1V, E1, Prop. 3).

Own code (ca_geom, ca_kernel), standard library, fractions.Fraction for every decision.  sd_check.py was
READ but is not imported or run; sd_results.json values are compared as data only.  Random rational
instances are exact tests of algebraic identities and sampled controls, never a substitute for the proofs
written in REPORT.txt.  Never run with python -O.

Replay (from this directory):  PYTHONDONTWRITEBYTECODE=1 /opt/homebrew/bin/python3 ca_sacdec.py
Expected last line:            CA-SACDEC EXACT CHECKS PASS <N>
"""
import hashlib
import json
import os
import random
import sys
from fractions import Fraction as Fr

from ca_geom import (Rect, unit_square, sat, gap, wall_margin, frame_m, J, dot, neg, sgn, HALF,
                     interior_chord_vertical, interior_chord_horizontal)
from ca_kernel import (common_sine, branches, interval, rows_walls, union, meet, EPS, CSTAR)

HERE = os.path.dirname(os.path.abspath(__file__))
V = Fr(11689, 2500)
S_CORE = Fr(3937, 4000)
N = [0]
OUT = {}
RNG = random.Random(15092024)


def check(cond, msg):
    N[0] += 1
    if not cond:
        print("FAIL:", msg)
        sys.exit(1)


def sha(path):
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def wb(n, zero_sign=1):
    """w(n), b(n) of SHARED_ANGLE.tex eq. (corner); at a zero coordinate the sign is zero_sign."""
    sx = sgn(n[0]) if n[0] != 0 else zero_sign
    sy = sgn(n[1]) if n[1] != 0 else zero_sign
    return abs(n[0]) + abs(n[1]), n[1] * sx - n[0] * sy


def rfr(lo, hi, den=10 ** 6):
    return Fr(RNG.randint(int(lo * den), int(hi * den)), den)


def support_exact(u, n):
    """h_A(n) of a unit square with frame u, relative to its centre."""
    return (abs(dot(n, u)) + abs(dot(n, J(u)))) / 2


# ------------------------------------------------------------------------------------------------------
def part_BS():
    print("BS  b-sign lemma: exhaustive exact check on rational frames, corner bound, consequence (b)")
    cnt = 0
    for k in range(-414, 415):
        if k == 0:
            continue
        m = Fr(k, 1000)                          # |m| < sqrt2 - 1 <=> signed tilt 2 atan m in (-pi/4, pi/4)
        check(m * m + 2 * abs(m) - 1 < 0, "m inside (-(sqrt2-1), sqrt2-1)")
        u = frame_m(m)
        c, s = u
        theta_sign = sgn(m)
        for n in (u, neg(u), J(u), neg(J(u))):
            w, b = wb(n)
            check(w == c + abs(s), "w = cos|theta| + sin|theta|")
            check(b == -theta_sign * (c - abs(s)), "b = -sgn(theta)(cos|theta| - sin|theta|)")
            check(-sgn(b) == theta_sign, "Theorem 2 demand sgn(alpha) = sgn(theta)")
            cnt += 1
    # corner bound 2 h_A(n) >= w cos(alpha) + b sin(alpha) (equality at the selected corner), exact samples
    for _ in range(300):
        ua = frame_m(rfr(-Fr(1, 129), Fr(1, 129)))          # |alpha| <= 2 atan(1/129) < 1/64
        n = frame_m(rfr(-Fr(2, 5), Fr(2, 5)))
        for nn in (n, neg(n), J(n), neg(J(n))):
            w, b = wb(nn)
            check(2 * support_exact(ua, nn) >= w * ua[0] + b * ua[1], "corner bound")
            cnt += 1
    # zero-coordinate normals: BOTH sign selections give valid corner rows
    for _ in range(100):
        ua = frame_m(rfr(-Fr(1, 129), Fr(1, 129)))
        for nn in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            for zs in (1, -1):
                w, b = wb(nn, zs)
                check(2 * support_exact(ua, nn) >= w * ua[0] + b * ua[1], "corner bound, zero coordinate")
                cnt += 1
    OUT["BS_checks"] = cnt
    # consequence (b), logic: one-sign family of individually feasible rows => sine system feasible
    for _ in range(300):
        k = RNG.randint(1, 6)
        sgnb = RNG.choice((1, -1))
        rows = []
        for _ in range(k):
            b = sgnb * rfr(Fr(1, 100), Fr(1, 1))
            r = rfr(-abs(b) * EPS, Fr(1, 10))
            rows.append((b, r))
        t = -EPS if sgnb > 0 else EPS
        check(all(b * t <= r for b, r in rows), "one-sign family feasible at the endpoint t = -sgn(b) eps")
    # SCOPE NOTE for the exception clause: a wall row (zero-coordinate normal, both b signs) and ONE
    # tilted obstacle of one signed tilt give a Theorem-1 contradiction.  Exact geometric instance.
    C, S = Fr(320868544865, 501219115393), Fr(385050618168, 501219115393)
    n = (S, -C)                     # obstacle frame F, signed tilt < 0, b(n) = S - C > 0
    w, b = wb(n)
    check(b > 0 and abs(b) * CSTAR > w * EPS, "b > 0 and Theorem 2 monotone hypothesis")
    eta = Fr(1, 2000)
    a = (HALF, Fr(5, 2))            # moving square touching the wall x = 0 at angle 0
    p = (a[0] + ((1 + w) / 2 - eta) * n[0], a[1] + ((1 + w) / 2 - eta) * n[1])
    P = unit_square(p, (C, S))
    h_obst = common_sine(a, [P])                 # obstacle alone
    h_wall = common_sine(a, [], L=V)             # container alone
    h_both = common_sine(a, [P], L=V)            # both
    check(h_obst[-1][0] != [] and h_wall[-1][0] != [], "each constraint alone leaves a nonempty sine set")
    check(h_both[-1][0] == [], "obstacle + wall: empty (contradiction)")
    alive = [(kind, nn) for (kind, nn, r) in branches(a, P) if interval(r, CSTAR, EPS) is not None]
    check(alive == [("O", n)], "the obstacle-owned branch n is the only surviving branch at pass 1")
    # the explicit Theorem-1 cross condition: wall rows (w=1, b=+-1, g=1/2) and the obstacle row
    g_obst = dot(n, (p[0] - a[0], p[1] - a[1])) - HALF
    r_obst = 2 * g_obst - w * CSTAR
    r_wall = 2 * HALF - CSTAR
    check(r_obst >= -b * EPS and r_wall >= -EPS, "each Theorem-1 row individually feasible")
    check(1 * r_obst + b * r_wall < 0, "cross condition (-b_j) r_i + b_i r_j >= 0 violated (b_j = -1)")
    # actual geometry: at alpha = 0 A overlaps P; at alpha = -2 atan(1/200) A misses P but leaves the container
    A0 = unit_square(a, (1, 0))
    Am = unit_square(a, frame_m(Fr(1, 200), -1))
    check(sat(A0, P)[0] == -eta and wall_margin(A0, V) >= 0, "alpha = 0: contained, overlaps P by eta")
    check(sat(Am, P)[0] > 0 and wall_margin(Am, V) < 0, "alpha < 0: misses P, violates the wall")
    print("   %d exact BS/corner checks; wall + one-sign obstacle: each alone feasible, together empty"
          " (Theorem-1 cross condition %.3e < 0)" % (cnt, float(r_obst + b * r_wall)))
    OUT["BS_wall_scope_example"] = {"a": [str(a[0]), str(a[1])], "p": [str(p[0]), str(p[1])], "eta": str(eta),
                                    "r_obst": str(r_obst), "r_wall": str(r_wall), "b": str(b),
                                    "cross": str(r_obst + b * r_wall)}


# ------------------------------------------------------------------------------------------------------
def part_VS():
    print("VS  vertex-sign lemma: exact random instances (algebra check; proof in REPORT)")
    cnt = 0
    for _ in range(2000):
        ua = frame_m(rfr(-Fr(1, 2), Fr(1, 2)))           # |alpha| <= 2 atan(1/2) < pi/2
        a = (rfr(-1, 1), rfr(-1, 1))
        n0 = RNG.choice(((1, 0), (-1, 0), (0, 1), (0, -1)))
        X = rfr(-1, Fr(1, 2) - Fr(1, 10 ** 6))
        cosA, sinA = ua
        if sinA == 0:
            continue
        # choose Y so that the moving-owned row X cos + Y sin >= 1/2 holds
        Ymin = (HALF - X * cosA) / sinA
        Y = Ymin + sgn(sinA) * rfr(0, 1)
        z = (a[0] + X * n0[0] + Y * J(n0)[0], a[1] + X * n0[1] + Y * J(n0)[1])
        m = (cosA * n0[0] + sinA * J(n0)[0], cosA * n0[1] + sinA * J(n0)[1])     # R_alpha n0
        check(m == (cosA * n0[0] - sinA * n0[1], sinA * n0[0] + cosA * n0[1]), "R_alpha n0 = cos n0 + sin J n0")
        zz = (z[0] - a[0], z[1] - a[1])
        check(dot(m, zz) >= HALF and dot(n0, zz) == X and dot(J(n0), zz) == Y, "row holds at z")
        check(Y * sinA >= HALF - X * cosA > 0, "Y sin(alpha) >= 1/2 - X cos(alpha) > 0")
        check(Y != 0 and sgn(sinA) == sgn(Y), "sgn(alpha) = sgn(Y)")
        check(abs(sinA) >= (HALF - max(X, 0)) / abs(Y), "|sin alpha| >= (1/2 - max(X,0))/|Y|")
        cnt += 1
    # alpha = 0: the row forces X >= 1/2, so no z with X < 1/2 can satisfy it
    for _ in range(200):
        X, Y = rfr(-1, Fr(1, 2) - Fr(1, 10 ** 6)), rfr(-2, 2)
        check(not (X * 1 + Y * 0 >= HALF), "alpha = 0 boundary case")
        cnt += 1
    print("   %d exact instances" % cnt)
    OUT["VS_checks"] = cnt


# ------------------------------------------------------------------------------------------------------
def vs3_fixture():
    m0 = Fr(497689, 1280000)
    u = frame_m(m0, -1)
    offs = []
    for sa in (1, -1):
        for sb in (1, -1):
            offs.append(((sa * u[0] + sb * J(u)[0]) / 2, (sa * u[1] + sb * J(u)[1]) / 2))
    right = max(offs, key=lambda o: o[0])
    low = min(offs, key=lambda o: o[1])
    z0 = (-HALF + Fr(1, 1000), Fr(1, 4))
    z1 = (-Fr(1, 4), HALF - Fr(1, 1000))
    q0 = (z0[0] - right[0], z0[1] - right[1])
    q1 = (z1[0] - low[0], z1[1] - low[1])
    return m0, u, unit_square(q0, u), unit_square(q1, u), z0, z1


def part_VSR():
    print("VS-R  robust vertex forcing: own derivation on the VS3-R fixture (rho = 1/100000)")
    m0, u, T0, T1, z0, z1 = vs3_fixture()
    ref = json.load(open(os.path.join(HERE, "inputs", "sd_results.author.json")))["P4_kernel"]["VS3"]
    check([str(T0.p[0]), str(T0.p[1])] == ref["q0"] and [str(T1.p[0]), str(T1.p[1])] == ref["q1"],
          "own fixture centres equal the author's recorded centres")
    rho = Fr(1, 100000)
    ell = 1 - 6 * rho
    a0 = (Fr(0), Fr(0))
    res = {}
    for name, T, n0 in (("T0", T0, (-1, 0)), ("T1", T1, (0, 1))):
        P0 = Rect(T.p, T.u, ell / 2, ell / 2)
        # (F-O): each directed normal n of P0
        fo = []
        for n in (P0.u, neg(P0.u), J(P0.u), neg(J(P0.u))):
            w, b = wb(n)
            lhs = dot(n, (P0.p[0] - a0[0], P0.p[1] - a0[1])) + rho * w
            rhs = (w * CSTAR - abs(b) * EPS) / 2 + ell / 2
            fo.append(rhs - lhs)
        check(all(x > 0 for x in fo), "(F-O) excludes the four obstacle-owned branches (%s)" % name)
        # (F-M): each other moving normal n0' has a vertex z of P0 with the stated strict bound
        fm = []
        for n1 in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if n1 == n0:
                continue
            best = None
            for z in P0.verts():
                Ahi = dot(n1, z) + rho
                val = (Ahi if Ahi >= 0 else CSTAR * Ahi) + (abs(dot(J(n1), z)) + rho) * EPS
                best = HALF - val if best is None else max(best, HALF - val)
            fm.append(best)
        check(all(x > 0 for x in fm), "(F-M) excludes the other three moving-owned branches (%s)" % name)
        # (D): a vertex with uniform strict deficit and uniform offset sign
        dcand = [(HALF - dot(n0, z) - rho, sgn(dot(J(n0), z)), z) for z in P0.verts()
                 if dot(n0, z) + rho < HALF and abs(dot(J(n0), z)) > rho]
        check(len(dcand) == 1, "(D) holds at exactly one vertex (%s)" % name)
        res[name] = {"FO_min": str(min(fo)), "FM_min": str(min(fm)), "deficit": str(dcand[0][0]),
                     "demand": dcand[0][1]}
    check(res["T0"]["demand"] == -1 and res["T1"]["demand"] == 1, "opposite demands: T0 alpha<0, T1 alpha>0")
    ref6 = json.load(open(os.path.join(HERE, "inputs", "sd_results.author.json")))["P6_VS3R"]
    check(Fr(res["T0"]["deficit"]) == Fr(ref6["T0"]["uniform_deficit_lower_bound"]), "deficit equals author value")
    check(Fr(res["T0"]["FO_min"]) >= 0 and min(Fr(res["T0"]["FO_min"]), Fr(res["T0"]["FM_min"])) ==
          Fr(ref6["T0"]["min_exclusion_margin_other_branches"]), "min exclusion margin equals author value (T0)")
    # uniform pairwise feasibility (fixed normal, loss <= |n|_1 * (rho + 2 rho) <= 9 rho / 2)
    Am = unit_square((0, 0), frame_m(Fr(1, 200), -1))
    Ap = unit_square((0, 0), frame_m(Fr(1, 200), 1))
    g0, g1, g01 = sat(Am, T0)[0], sat(Ap, T1)[0], sat(T0, T1)[0]
    check(g0 == g1 == Fr(59001, 40001000), "pair margins 59001/40001000")
    check(min(g0, g1) > Fr(9, 2) * rho and g01 > 6 * rho, "pairwise feasibility uniform over the rho-domain")
    check(sat(unit_square((0, 0), (1, 0)), T0)[0] < 0 and sat(unit_square((0, 0), (1, 0)), T1)[0] < 0,
          "angle 0 overlaps both")
    # Theorems 1-2 silent: same frame, same b > 0 for every obstacle-owned normal
    bs = set(wb(n)[1] for n in (u, neg(u), J(u), neg(J(u))))
    check(len(bs) == 1 and next(iter(bs)) > 0, "one b value > 0 for both T squares (Theorems 1-2 silent)")
    # own kernel at the reference pose: empty after one pass; single obstacles nonempty; survivors
    h = common_sine((Fr(0), Fr(0)), [T0, T1])
    check(len(h) == 1 and h[0][0] == [], "kernel empty after one pass")
    surv = {}
    for name, T in (("T0", T0), ("T1", T1)):
        check(common_sine((Fr(0), Fr(0)), [T])[-1][0] != [], "%s alone nonempty" % name)
        al = [(k, n, interval(r, CSTAR, EPS)) for (k, n, r) in branches((Fr(0), Fr(0)), T)]
        al = [(k, n, iv) for (k, n, iv) in al if iv is not None]
        surv[name] = al
    check(len(surv["T0"]) == 1 and surv["T0"][0][:2] == ("M", (-1, 0)) and surv["T0"][0][2][1] < 0, "T0 survivor")
    check(len(surv["T1"]) == 1 and surv["T1"][0][:2] == ("M", (0, 1)) and surv["T1"][0][2][0] > 0, "T1 survivor")
    # sampled control of the VS-R conclusion (NOT a proof): random poses in the domain; whenever A and T0
    # are disjoint, alpha < 0; whenever A and T1 are disjoint, alpha > 0.
    cnt_dis = [0, 0]
    mref = u[1] / (1 + u[0])
    for _ in range(400):
        am = rfr(-Fr(1, 129), Fr(1, 129))
        ua = frame_m(am)
        ac = (rfr(-rho, rho, 10 ** 10), rfr(-rho, rho, 10 ** 10))
        A = unit_square(ac, ua)
        for idx, (T, want) in enumerate(((T0, -1), (T1, 1))):
            while True:
                uf = frame_m(mref + rfr(-rho / 4, rho / 4, 10 ** 10))
                if abs(uf[0] - u[0]) <= rho and abs(uf[1] - u[1]) <= rho:
                    break
            Tp = unit_square((T.p[0] + rfr(-rho, rho, 10 ** 10), T.p[1] + rfr(-rho, rho, 10 ** 10)), uf)
            if sat(A, Tp)[0] >= 0:
                cnt_dis[idx] += 1
                check(sgn(ua[1]) == want, "sampled: disjoint pair has the demanded angle sign")
    check(cnt_dis[0] > 0 and cnt_dis[1] > 0, "sampled control found disjoint poses for both obstacles")
    print("   (F-O) min %.4f, (F-M) min %.4f / %.4f, deficit %.6f; demands (-,+); kernel empty at pass 1;"
          " sampled disjoint poses %s all with the demanded sign"
          % (float(min(Fr(res[k]["FO_min"]) for k in res)), float(Fr(res["T0"]["FM_min"])),
             float(Fr(res["T1"]["FM_min"])), float(Fr(res["T0"]["deficit"])), cnt_dis))
    OUT["VSR_fixture"] = res
    OUT["VSR_sampled_disjoint"] = cnt_dis
    return T0, T1


# ------------------------------------------------------------------------------------------------------
def part_TS2():
    print("TS2  signed TS2: chord endpoints (ATC (v) with N1) and random sandwich instances, exact")
    cnt, fired = 0, [0, 0]
    for _ in range(400):
        m = rfr(-Fr(1, 129), Fr(1, 129))
        u = frame_m(m)
        c, s = u
        tn, sec = s / c, 1 / c
        A = unit_square((Fr(0), Fr(0)), u)
        t = rfr(-S_CORE / 2 + Fr(1, 10 ** 6), S_CORE / 2 - Fr(1, 10 ** 6))
        tp = rfr(-S_CORE / 2 + Fr(1, 10 ** 6), S_CORE / 2 - Fr(1, 10 ** 6))
        cv, cvp = interior_chord_vertical(A, t), interior_chord_vertical(A, tp)
        check(cv == (t * tn - sec / 2, t * tn + sec / 2), "vertical chord endpoints, slope +tan")
        ch, chp = interior_chord_horizontal(A, t), interior_chord_horizontal(A, tp)
        check(ch == (-t * tn - sec / 2, -t * tn + sec / 2), "horizontal chord endpoints, slope -tan (N1)")
        check(cvp[1] - cv[0] == sec + (tp - t) * tn, "vertical identity y_T(t') - y_B(t)")
        check(chp[1] - ch[0] == sec - (tp - t) * tn, "horizontal identity x_R(t') - x_L(t)")
        cnt += 4
        # a random obstacle below on x=t and above on x=t' (rejection sampled, exact disjointness)
        for trial in range(30):
            T = unit_square((t + rfr(-Fr(3, 5), Fr(3, 5)), rfr(-Fr(3, 2), -Fr(1, 2))), frame_m(rfr(-Fr(2, 5), Fr(2, 5))))
            Tp = unit_square((tp + rfr(-Fr(3, 5), Fr(3, 5)), rfr(Fr(1, 2), Fr(3, 2))), frame_m(rfr(-Fr(2, 5), Fr(2, 5))))
            if sat(A, T)[0] < 0 or sat(A, Tp)[0] < 0:
                continue
            k1, k2 = interior_chord_vertical(T, t), interior_chord_vertical(Tp, tp)
            if k1 is None or k2 is None or not (k1[0] < S_CORE / 2) or not (k2[1] > -S_CORE / 2):
                continue
            g = k2[0] - k1[1]
            check(g >= sec + (tp - t) * tn, "TS2 (signed form) inequality")
            if g < 1:
                fired[0] += 1
                check(tp != t and sgn(tn) == -sgn(tp - t), "g < 1 forces sgn(tau) = -sgn(t'-t)")
                check(abs(tn) >= (1 - g) / abs(tp - t), "|tan tau| >= (1-g)/|t'-t|")
            cnt += 1
            break
        # horizontal: obstacle left on y=t, right on y=t'
        for trial in range(30):
            T = unit_square((rfr(-Fr(3, 2), -Fr(1, 2)), t + rfr(-Fr(3, 5), Fr(3, 5))), frame_m(rfr(-Fr(2, 5), Fr(2, 5))))
            Tp = unit_square((rfr(Fr(1, 2), Fr(3, 2)), tp + rfr(-Fr(3, 5), Fr(3, 5))), frame_m(rfr(-Fr(2, 5), Fr(2, 5))))
            if sat(A, T)[0] < 0 or sat(A, Tp)[0] < 0:
                continue
            k1, k2 = interior_chord_horizontal(T, t), interior_chord_horizontal(Tp, tp)
            if k1 is None or k2 is None or not (k1[0] < S_CORE / 2) or not (k2[1] > -S_CORE / 2):
                continue
            g = k2[0] - k1[1]
            check(g >= sec - (tp - t) * tn, "horizontal signed TS2 inequality")
            if g < 1:
                fired[1] += 1
                check(tp != t and sgn(tn) == sgn(tp - t), "g < 1 forces sgn(tau) = +sgn(t'-t) (horizontal)")
            cnt += 1
            break
    # targeted sandwiches: T = A - Ju + lam u - delta Ju (below, sharing or parallel to A's bottom edge) and
    # T' = A + Ju + lam' u + delta' Ju (above); both interior-disjoint from A; then g can be < 1.
    for _ in range(400):
        m = rfr(-Fr(1, 129), Fr(1, 129))
        if m == 0:
            continue
        u = frame_m(m)
        c, s = u
        tn, sec = s / c, 1 / c
        A = unit_square((Fr(0), Fr(0)), u)
        Ju = J(u)
        for horizontal in (False, True):
            ax1, ax2 = (u, Ju) if not horizontal else (Ju, u)
            lam, lamp = rfr(-Fr(1, 3), Fr(1, 3)), rfr(-Fr(1, 3), Fr(1, 3))
            dl, dlp = rfr(0, Fr(1, 1000)), rfr(0, Fr(1, 1000))
            # below/left: centre -ax2*(1+dl) + lam*ax1 ; above/right: +ax2*(1+dlp) + lamp*ax1
            if not horizontal:
                cT = (-(1 + dl) * Ju[0] + lam * u[0], -(1 + dl) * Ju[1] + lam * u[1])
                cTp = ((1 + dlp) * Ju[0] + lamp * u[0], (1 + dlp) * Ju[1] + lamp * u[1])
            else:
                cT = (-(1 + dl) * u[0] + lam * Ju[0], -(1 + dl) * u[1] + lam * Ju[1])
                cTp = ((1 + dlp) * u[0] + lamp * Ju[0], (1 + dlp) * u[1] + lamp * Ju[1])
            T, Tp = unit_square(cT, u), unit_square(cTp, u)
            check(sat(A, T)[0] >= 0 and sat(A, Tp)[0] >= 0, "targeted obstacles interior-disjoint from A")
            t = rfr(-S_CORE / 2 + Fr(1, 10 ** 6), S_CORE / 2 - Fr(1, 10 ** 6))
            tp = rfr(-S_CORE / 2 + Fr(1, 10 ** 6), S_CORE / 2 - Fr(1, 10 ** 6))
            chord = interior_chord_horizontal if horizontal else interior_chord_vertical
            k1, k2 = chord(T, t), chord(Tp, tp)
            if k1 is None or k2 is None:
                continue
            check(k1[0] < S_CORE / 2 and k2[1] > -S_CORE / 2, "TS2 ordering hypotheses")
            g = k2[0] - k1[1]
            bound = sec - (tp - t) * tn if horizontal else sec + (tp - t) * tn
            check(g >= bound, "signed TS2 inequality (targeted)")
            if g < 1:
                fired[1 if horizontal else 0] += 1
                want = sgn(tp - t) if horizontal else -sgn(tp - t)
                check(tp != t and sgn(tn) == want, "g < 1 forces the stated sign (targeted)")
                check(abs(tn) >= (1 - g) / abs(tp - t), "|tan tau| >= (1-g)/|t'-t| (targeted)")
            cnt += 1
    check(fired[0] > 0 and fired[1] > 0, "the sign rule was exercised in both directions")
    print("   %d exact checks; sign rule exercised %d (vertical) / %d (horizontal) times" % (cnt, fired[0], fired[1]))
    OUT["TS2_checks"] = cnt
    OUT["TS2_fired"] = fired


# ------------------------------------------------------------------------------------------------------
def part_ID():
    print("ID  identity: moving-owned row at z <=> z beyond the n0-side chord endpoint (all four n0)")
    cnt = 0
    for _ in range(600):
        m = rfr(-Fr(1, 129), Fr(1, 129))
        u = frame_m(m)
        c, s = u
        tn, sec = s / c, 1 / c
        a = (rfr(-1, 1), rfr(-1, 1))
        A = unit_square(a, u)
        n0 = RNG.choice(((1, 0), (-1, 0), (0, 1), (0, -1)))
        off = rfr(-S_CORE / 2 + Fr(1, 10 ** 6), S_CORE / 2 - Fr(1, 10 ** 6))   # <Jn0, z-a>, |.| < s/2
        X = rfr(-Fr(3, 2), Fr(3, 2))
        zz = (X * n0[0] + off * J(n0)[0], X * n0[1] + off * J(n0)[1])
        z = (a[0] + zz[0], a[1] + zz[1])
        row = dot(n0, zz) * c + dot(J(n0), zz) * s >= HALF
        if n0[0] != 0:      # horizontal line y = z_y
            ch = interior_chord_horizontal(A, z[1])
            end = ch[1] if n0[0] > 0 else ch[0]
            beyond = z[0] >= end if n0[0] > 0 else z[0] <= end
            check(ch == (a[0] - (z[1] - a[1]) * tn - sec / 2, a[0] - (z[1] - a[1]) * tn + sec / 2), "N1 chord")
        else:               # vertical line x = z_x
            ch = interior_chord_vertical(A, z[0])
            end = ch[1] if n0[1] > 0 else ch[0]
            beyond = z[1] >= end if n0[1] > 0 else z[1] <= end
        check(row == beyond, "row(n0) <=> beyond the n0-side endpoint")
        # repaired implication: z outside A's open chord and <n0, z-a> >= 0  =>  row(n0)
        inside = ch[0] < (z[0] if n0[0] != 0 else z[1]) < ch[1]
        if not inside and dot(n0, zz) >= 0:
            check(row, "repaired implication")
        cnt += 1
    # the literal third bullet without the side condition is false: exact counterexample
    A = unit_square((Fr(0), Fr(0)), (1, 0))
    T = unit_square((-Fr(11, 10), Fr(0)), (1, 0))       # chord on y=0 is (-8/5, -3/5)
    check(sat(A, T)[0] > 0, "A and T disjoint")
    ch = interior_chord_horizontal(T, Fr(0))
    z = (ch[1], Fr(0))                                   # in the closure of T's chord
    check(dot((1, 0), z) * 1 + dot((0, 1), z) * 0 < HALF, "row(+e_x) fails at z although z is in cl(T chord)")
    check(dot((-1, 0), z) * 1 >= HALF, "row(-e_x) holds: ATC gives only the disjunction")
    print("   %d exact instances; literal unsided implication refuted by an exact 2-square instance" % cnt)
    OUT["ID_checks"] = cnt


# ------------------------------------------------------------------------------------------------------
def part_controls(T0, T1):
    print("CTL controls: E1V exact packing and kernel retention, E1 outside SAC17 domain, Prop. 3 fixture")
    p = os.path.join(HERE, "inputs", "e1v.json")
    check(sha(p) == "80517f416215e07ae4202a28d53c9fdbb0f3e6d27ebf00de9d059d82ddbddc70", "E1V sha256 pin")
    e = json.load(open(p))
    E = [unit_square((Fr(r["x"]), Fr(r["y"])), (Fr(r["cos"]), Fr(r["sin"]))) for r in e["squares"]]
    check(Fr(e["L"]) == V and len(E) == 17, "E1V header")
    for i in range(17):
        for j in range(i + 1, 17):
            check(sat(E[i], E[j])[0] >= 0, "E1V pair %d,%d interior-disjoint" % (i, j))
    check(min(wall_margin(q, V) for q in E) >= 0, "E1V contained in [0,V]^2")
    near = [i for i in range(17) if E[i].u == (1, 0)]
    check(len(near) == 10, "E1V has ten axis-parallel squares")
    for i in near:
        h = common_sine(E[i].p, [E[k] for k in range(17) if k != i], L=V)
        check(all(any(lo <= 0 <= hi for lo, hi in S) for S, _ in h), "E1V square %d keeps t = 0 (with walls)" % i)
    # VS3-R does not touch E1V: no E1V frame (any quarter-turn representative) within rho of u
    u = T0.u
    umir = (u[0], -u[1])                                   # mirror image of the fixture frame
    dmin = min(max(abs(g[0] - uu[0]), abs(g[1] - uu[1])) for q in E for uu in (u, umir)
               for g in (q.u, J(q.u), neg(q.u), neg(J(q.u))))
    check(dmin > Fr(1, 100000), "no E1V frame within the VS3-R frame box (fixture or its mirror image)")
    # information: E1V margins of the two pairs that SAC17 pushes into overlap
    OUT["e1v_margins_3_15_7_15"] = [str(sat(E[3], E[15])[0]), str(sat(E[7], E[15])[0])]
    print("   E1V SAT margins (3,15) %.3e, (7,15) %.3e (SAC17 = E1V with square 15 moved into both)"
          % (float(sat(E[3], E[15])[0]), float(sat(E[7], E[15])[0])))
    # E1 (60-digit decimals as exact rationals) is not in any isometric image of the SAC17 rho-domain:
    # in the domain, centres 2 and 14 differ by > L_E1 - 1 in each coordinate; in E1 all centres lie in
    # [1/2, L_E1 - 1/2]^2, so all centre distances are <= sqrt2 (L_E1 - 1).
    pe1 = os.path.join(HERE, "inputs", "e1_candidate_data.json")   # git show b90787a:archive/legacy_workspace/...
    check(sha(pe1) == "3928c7e56f612e1aa44228ba4c20013e3cc2d9d84ba4b8ef60407cbff7496f53", "E1 data sha256 pin")
    e1 = json.load(open(pe1))
    LE1 = Fr(e1["L"])
    check(Fr(46755, 10000) < LE1 < Fr(46756, 10000), "E1 side in (4.6755, 4.6756)")
    xs = [Fr(r["x"]) for r in e1["squares"]]
    ys = [Fr(r["y"]) for r in e1["squares"]]
    check(min(xs + ys) >= HALF and max(xs + ys) <= LE1 - HALF, "E1 centres in [1/2, L-1/2]^2")
    sac = json.load(open(os.path.join(HERE, "inputs", "SAC17_POSES.json")))["squares"]
    rho17 = Fr(1, 10 ** 8)
    dx = Fr(sac[14]["x"]) - Fr(sac[2]["x"]) - 2 * rho17
    dy = Fr(sac[14]["y"]) - Fr(sac[2]["y"]) - 2 * rho17
    check(dx > LE1 - 1 and dy > LE1 - 1, "SAC17 domain centres 2,14 are farther apart than any two E1 centres")
    d15 = abs(Fr(sac[15]["x"]) - Fr(e["squares"][15]["x"]))
    check(d15 > rho17, "E1V square 15 is outside the SAC17 rho-box (E1V is not in the domain)")
    # Prop. 3 fixture (rho = 1/8192): exclusion inequalities and pair realizations, exact
    c5, s5, D = Fr(4, 5), Fr(3, 5), Fr(1199, 1000)
    rho = Fr(1, 8192)
    ell = 1 - 6 * rho
    w = c5 + s5
    check((1 + ell) / 2 - (D * (c5 + EPS * s5) + (1 + EPS) * rho) == Fr(9525391, 327680000), "Prop3 bound 1")
    check((1 + ell) / 2 - (D * (s5 + EPS * c5) + (1 + EPS) * rho) == Fr(86875279, 327680000), "Prop3 bound 2")
    check((c5 + s5) * rho < (1 + ell) / 2 and D > (c5 + s5) * rho, "Prop3 tangent and wrong-normal bounds")
    check(w * CSTAR - (2 * D - ell + 2 * s5 * rho) == Fr(973, 1024000), "Prop3 contradiction margin")
    Bp = unit_square((D * c5, D * s5), (c5, s5))
    Bm = unit_square((-D * c5, D * s5), (c5, -s5))
    Ap = unit_square((0, 0), frame_m(Fr(1, 128), 1))
    Am = unit_square((0, 0), frame_m(Fr(1, 128), -1))
    check(sat(Ap, Bp)[0] >= Fr(2123, 3277000) and sat(Am, Bm)[0] >= Fr(2123, 3277000), "Prop3 pair realizations")
    check(sat(Bp, Bm)[0] > 0, "Prop3 obstacles disjoint")
    h = common_sine((Fr(0), Fr(0)), [Bp, Bm])
    check(h[0][0] == [], "Prop3 reference: own kernel empty at pass 1")
    print("   E1V: packing, 10 near squares keep t=0 (walls included); E1 outside SAC17 domain; Prop.3 excluded")
    OUT["controls"] = {"e1v_near_retained": near, "e1_side": str(LE1), "sac17_2_14_dx_minus_2rho": str(dx),
                       "e1v_vs_sac17_square15_dx": str(d15), "vs3r_e1v_min_frame_distance": float(dmin)}


def main():
    src = os.path.join(HERE, "inputs", "sd_results.author.json")
    check(sha(src) == "2c43c2a9490b5a5285b8162d57ac2a13cb3a9bc2d8eab7025098b0ba26981e8f", "author results pin")
    part_BS()
    part_VS()
    T0, T1 = part_VSR()
    part_TS2()
    part_ID()
    part_controls(T0, T1)
    OUT["n_checks"] = N[0]
    with open(os.path.join(HERE, "ca_sacdec_results.json"), "w") as fh:
        json.dump(OUT, fh, indent=1, sort_keys=True, default=str)
    print("CA-SACDEC EXACT CHECKS PASS %d" % N[0])


if __name__ == "__main__":
    main()
