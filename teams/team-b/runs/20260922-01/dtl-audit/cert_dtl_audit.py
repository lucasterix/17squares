"""EXACT certificates of the dtl-audit worker (Fraction / int arithmetic only).

Replay:  python -B cert_dtl_audit.py         (expected last line: ALL CERTIFICATES PASSED)

Mathematical content (proofs in DTL_REPAIRED.tex; this program only checks the finite inequalities):

 A  Universal DTL lower bound, exact:  with phi = 0, h = 70711/100000, rho = c0 = 7071/10000
    (admissible for EVERY tilt set: h in [1/2,1], rho < min(1, sqrt2 - h)),
    N(35355/10000) = 16.  So DTL alone gives every packing L > 3.5355 (< sqrt17!).
 B  Universal NO-GO:  for every universally admissible (phi, h, rho, c0) and every L >= 41/10,
    N >= 17.  (Riemann-sum bound, exact subdivision in h.)  So universally admissible DTL
    can never certify any L >= 4.1; in particular never 4.5625 (L1) nor sqrt17.
 C  Tilt-dependent NO-GO:  T_spread = {k pi/34 : k = 0..16} (mod pi/2).  For every (phi,h,rho,c0)
    admissible for T_spread and every L >= 41/10, N >= 17.  So even tilt-dependent single-
    direction DTL cannot give a universal bound >= 4.1.
 D  Common-tilt corollary (repaired special case), instances at V = 11689/2500:
    F(beta) := V (cos beta + sin beta) - sin 2beta is nondecreasing on [0, pi/4];
    if F(beta2) < 5 lambda(eps, 1) and V / cos beta2 < 5, then no packing with L <= V has all
    signed angles within eps of a common theta0 with fold(theta0) <= beta2.
    Also: reach boundary b* (eps = 0) bracketed by Pythagorean angles; FC1 does not cover
    beta2; E1 negative control.
 E  Diagonal obstruction (aligned family planned in the draft): beta = pi/4, h = 1, any
    0 < rho < 1, any c0:  N(V) >= 17.  (layer bound for rho <= 9/10, exact 2-D branch and
    bound for 9/10 <= rho <= 1.)  So 'common tilt 45 deg via u = diagonal' excludes nothing at V.
 G  E1-like tilt sets: every packing whose signed angles lie in three small Pythagorean
    intervals around E1's angles (E1 inside, checked) has L > 357/100.  Consistent with U.
"""
import json, os, sys
from fractions import Fraction as Fr
from math import floor
from dtl_exact import (pyth, lam, dtl_count, sqrt2_bounds, fold_cs, rel_cs, unit_chord,
                       lattice_ks)

V = Fr(11689, 2500)
S2LO, S2HI = sqrt2_bounds()
FAILS = []


def check(cond, msg):
    if not cond:
        FAILS.append(msg)
        print("  FAIL:", msg)
    return cond


# ---------------------------------------------------------------- A
def part_A():
    print("A: universal DTL lower bound (exact)")
    L = Fr(35355, 10000)
    h = Fr(70711, 100000)
    rho = Fr(7071, 10000)
    c0 = Fr(7071, 10000)
    check(Fr(1, 2) <= h <= 1, "A h in [1/2,1]")
    check(0 < rho < 1 and rho + h < S2LO, "A rho < min(1, sqrt2 - h)")
    N, rows = dtl_count(L, Fr(1), Fr(0), h, rho, c0, detail=True)
    check(N == 16, "A count")
    print(f"   L = {L}, h = {h}, rho = c0 = {rho}: lines {[str(r[1]) for r in rows]},"
          f" floor(L/h) = {floor(L / h)}, N = {N} <= 16.  (sup over phi = 0 is 5/sqrt2 = 3.53553...)")


# ---------------------------------------------------------------- B, C
def riemann_nogo(L, r_upper, h_max, h_split, pieces, label):
    """Checks g(h) := (L^2/h - s2 L)/r(h) - s2 L/h - 1 >= 16 for all h in (0, h_max], where
    r_upper(h1) >= r(h) for h >= h1 (r nonincreasing upper envelope), and on (0, h_split]
    r_upper(0) is used (constant).  Returns min lower bound found."""
    L = Fr(L)
    worst = None
    # (0, h_split]: g >= (L^2/r0 - s2hi L)/h - s2hi L/r0 - 1, decreasing in h when L^2/r0 > s2hi L
    r0 = r_upper(Fr(0))
    check(L * L / r0 - S2HI * L > 0, label + " small-h monotonicity")
    gs = (L * L / r0 - S2HI * L) / h_split - S2HI * L / r0 - 1
    check(gs >= 16, label + " small h")
    worst = gs
    # [h_split, h_max] in `pieces` equal parts
    w = (h_max - h_split) / pieces
    for i in range(pieces):
        h1 = h_split + i * w
        h2 = h1 + w
        P = L * L / h2 - S2HI * L
        r = r_upper(h1)
        check(P > 0 and r > 0, label + " positivity")
        g = P / r - S2HI * L / h1 - 1
        if g < worst:
            worst = g
        if not check(g >= 16, f"{label} piece [{float(h1):.4f},{float(h2):.4f}] g={float(g):.4f}"):
            break
    return worst


def part_B():
    print("B: universal no-go at L = 41/10")
    L = Fr(41, 10)
    r_univ = lambda h1: min(Fr(1), S2HI - h1)
    worst = riemann_nogo(L, r_univ, Fr(1), Fr(2, 5), 3000, "B")
    check(Fr(2, 5) < S2LO - 1, "B: r* = 1 on (0, 2/5]")
    print(f"   min over (0,1] of the certified lower bound g = {float(worst):.5f} >= 16  =>  N >= 17")


def part_C():
    print("C: tilt-dependent no-go for T_spread = {k pi/34} at L = 41/10")
    L = Fr(41, 10)
    dhi = Fr(22, 7 * 68)                       # delta = pi/68 < 22/476 (pi < 22/7)
    h_max = 1 / (1 - dhi * dhi / 2)            # >= 1/cos(delta)
    c2lo = 1 - 2 * dhi * dhi                   # <= cos(2 delta)
    r_T = lambda h1: min(1 + dhi, S2HI - h1 * c2lo)
    worst = riemann_nogo(L, r_T, h_max, Fr(2, 5), 3000, "C")
    print(f"   delta <= {dhi} ~ {float(dhi):.6f}; h <= {float(h_max):.6f};"
          f" certified min g = {float(worst):.5f} >= 16  =>  N >= 17")


# ---------------------------------------------------------------- D
def F_beta(cb, sb):
    return V * (cb + sb) - 2 * sb * cb


def common_instance(tau_b, tau_e):
    cb, sb = pyth(tau_b)
    ce, se = pyth(tau_e)
    lam_e = lam(ce, se, 1)
    ok = check(F_beta(cb, sb) < 5 * lam_e, f"D F < 5 lam tau_b={tau_b} tau_e={tau_e}")
    ok &= check(V / cb < 5, "D plateau floor 4")
    # FC1 does NOT cover the endpoint: 2 + 3/(cos b + sin b) < V at beta2
    ok &= check(2 + Fr(3) / (cb + sb) < V, "D FC1 does not reach beta2")
    # explicit lines at the endpoint (illustration of the analytic proof)
    rho = (F_beta(cb, sb) / 5 + lam_e) / 2
    t0_lo = V * (cb + sb) - sb * cb - 5 * rho
    t0 = (max(t0_lo, Fr(0)) + sb * cb) / 2
    check(max(t0_lo, Fr(0)) < t0 < sb * cb, "D t0 window")
    N, rows = dtl_count(V, cb, sb, 1, rho, t0, detail=True)
    ok &= check(N <= 16, "D explicit count")
    import math
    b_deg = math.degrees(2 * math.atan(float(tau_b)))
    e_deg = math.degrees(2 * math.atan(float(tau_e)))
    print(f"   beta2 = 2atan({tau_b}) ~ {b_deg:.4f} deg, eps = 2atan({tau_e}) ~ {e_deg:.4f} deg:"
          f" F/5 ~ {float(F_beta(cb, sb) / 5):.7f} < lambda(eps,1) ~ {float(lam_e):.7f};"
          f" explicit lines give N = {N} (row floors {[r[3] for r in rows]})")
    return ok


def part_D():
    print("D: common-tilt corollary at V")
    # reach boundary for eps = 0:  F(b_lo) < 5 < F(b_hi)
    cl, sl = pyth(Fr(686, 10000))
    ch, sh = pyth(Fr(687, 10000))
    check(F_beta(cl, sl) < 5 < F_beta(ch, sh), "D bracket b*")
    print("   b* in (2atan(0.0686), 2atan(0.0687)) ~ (7.8491, 7.8605) deg  [F(b*) = 5]")
    # F nondecreasing: F' = (c - s)(V - 2(c + s)) >= 0 needs V > 2 sqrt2
    check(V * V > 8, "D V > 2 sqrt2")
    for tb, te in [(Fr(655, 10000), Fr(12, 10000)), (Fr(672, 10000), Fr(5, 10000)),
                   (Fr(681, 10000), Fr(1, 10000)), (Fr(686, 10000), Fr(0))]:
        common_instance(tb, te)
    # E1 negative control: E1 has two signed angle classes at circular distance ~39.80 deg,
    # hence cannot lie within eps (< 1 deg) of one theta0 (fold is a metric on R/(pi/2)Z).
    d = json.load(open(E1_PATH))
    cls = sorted({(Fr(s["cos"]), Fr(s["sin"])) for s in d["squares"]})
    c_rel, s_rel = fold_cs(*rel_cs(*cls[0], *cls[-1]))
    ce, se = pyth(Fr(12, 10000))
    check(s_rel > 2 * se * ce, "D E1 control")       # sin(dist) > sin(2 eps_max)
    print(f"   E1 control: two E1 angle classes at folded distance with sin = {float(s_rel):.5f}"
          f" > sin(2 eps_max) = {float(2*se*ce):.6f}: E1 is in none of these domains")


# ---------------------------------------------------------------- E
def part_E():
    print("E: diagonal aligned obstruction at V (beta = pi/4, h = 1, 0 < rho < 1)")
    Dlo = V * S2LO                                # D = V sqrt2 >= Dlo
    # (i) rho <= 9/10: layer-cake bound  N = sum_j #{k : t_k in [j/2, D - j/2]}
    #     >= sum_j floor((D - j)/rho) >= sum_j floor((Dlo - j)/(9/10))
    lay = sum(floor((Dlo - j) / Fr(9, 10)) for j in range(1, 7) if Dlo - j > 0)
    check(lay >= 17, "E layer bound")
    print(f"   rho <= 9/10: layer bound gives N >= {lay}")
    # (ii) 9/10 <= rho <= 1, 0 <= t0 <= 1: branch and bound with exact per-box lower bounds
    stack = [(Fr(9, 10), Fr(1), Fr(0), Fr(1))]
    nbox, worst_leaf = 0, None
    while stack:
        r1, r2, p1, p2 = stack.pop()
        nbox += 1
        lb, k = 0, 0
        while p1 + k * r1 < Dlo:
            a, b = p1 + k * r1, p2 + k * r2
            if a > 0 and b < Dlo:
                m = min(a, Dlo - b)
                if m > 0:
                    lb += floor(2 * m)
            k += 1
        if lb >= 17:
            worst_leaf = lb if worst_leaf is None else min(worst_leaf, lb)
            continue
        if nbox > 400000:
            check(False, "E branch and bound did not close")
            return
        kmax = k
        if (r2 - r1) * kmax > (p2 - p1):
            rm = (r1 + r2) / 2
            stack += [(r1, rm, p1, p2), (rm, r2, p1, p2)]
        else:
            pm = (p1 + p2) / 2
            stack += [(r1, r2, p1, pm), (r1, r2, pm, p2)]
    print(f"   9/10 <= rho <= 1: {nbox} exact boxes, every leaf lower bound >= 17 (min leaf {worst_leaf})")
    print("   => for every 0 < rho < 1 and every c0: N(V) >= 17 (aligned diagonal DTL excludes nothing)")


# ---------------------------------------------------------------- G
def part_G():
    print("G: E1-like signed tilt sets, L = 357/100")
    d = json.load(open(E1_PATH))
    cls = sorted({(Fr(s["cos"]), Fr(s["sin"])) for s in d["squares"]})   # (c,s) of 3 classes
    # Pythagorean brackets [tau_lo, tau_hi] (tau = tan(theta/2)) around each class angle
    br = {}
    for (c, s) in cls:
        # tan(theta/2) = s/(1+c) for the data point (exact rational, data accuracy ~1e-58)
        tau = s / (1 + c)
        lo = Fr(floor(tau * 10 ** 7) - 1, 10 ** 7) if tau > 0 else Fr(-1, 10 ** 7)
        hi = lo + Fr(2, 10 ** 7) if tau > 0 else Fr(1, 10 ** 7)
        check(lo < tau < hi, "G bracket")
        br[(c, s)] = (lo, hi)
    tau_phi = Fr(2208, 10000)                     # phi ~ 24.9 deg
    cp, sp = pyth(tau_phi)
    h = Fr(985, 1000)
    lam_min, M_ok = None, True
    for key, (lo, hi) in br.items():
        # relative angles theta - phi at both bracket ends; folded angle alpha is monotone in
        # theta inside the bracket as long as it does not cross 0 or pi/4 (checked: same fold
        # branch at both ends and both ends strictly inside (0, pi/4)).
        ends = []
        for t in (lo, hi):
            ct, st = pyth(t)
            cr, sr = rel_cs(ct, st, cp, sp)
            ends.append(((cr, sr), fold_cs(cr, sr)))
        (r0, f0), (r1, f1) = ends
        same_branch = (abs(r0[0]) >= abs(r0[1])) == (abs(r1[0]) >= abs(r1[1])) and \
            (r0[0] > 0) == (r1[0] > 0) and (r0[1] > 0) == (r1[1] > 0)
        check(same_branch and f0[1] > 0 and f1[1] > 0 and f0[0] > f0[1] and f1[0] > f1[1],
              "G folded angle stays inside (0, pi/4)")
        a_max = max(f0, f1, key=lambda cs: cs[1])     # larger sin = larger alpha
        a_min = min(f0, f1, key=lambda cs: cs[1])
        if h * a_min[0] > 1:
            M_ok = False
        lm = lam(a_max[0], a_max[1], h)               # lambda nonincreasing (h >= 1/2)
        lam_min = lm if lam_min is None else min(lam_min, lm)
    check(M_ok and h >= Fr(1, 2), "G h admissible")
    rho = Fr(floor(lam_min * 10 ** 6) - 1, 10 ** 6)
    check(0 < rho < lam_min, "G rho")
    L = Fr(357, 100)
    best = None
    for j in range(0, 2000):
        c0 = rho * Fr(j, 2000)
        N = dtl_count(L, *fold_cs(cp, sp), h, rho, c0)
        if best is None or N < best[0]:
            best = (N, c0)
    check(best[0] <= 16, "G count")
    print(f"   phi = 2atan({tau_phi}) ~ 24.90 deg, h = {h}, rho = {rho} (< lambda_min ~ {float(lam_min):.6f}),"
          f" c0 = {best[1]} (offset from B's lowest line): N(357/100) = {best[0]} <= 16")
    print("   E1's data angles lie inside the brackets; 357/100 < U, as it must (negative control).")


ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), *[".."] * 5))
E1_PATH = os.path.join(ROOT, "archive", "legacy_workspace", "candidate_data.json")

if __name__ == "__main__":
    part_A(); part_B(); part_C(); part_D(); part_E(); part_G()
    print("ALL CERTIFICATES PASSED" if not FAILS else f"{len(FAILS)} FAILURES")
    sys.exit(1 if FAILS else 0)
