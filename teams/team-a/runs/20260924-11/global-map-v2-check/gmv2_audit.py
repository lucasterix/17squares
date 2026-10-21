#!/usr/bin/env python3
"""Non-author exact audit of GM-v2 (TEAM-A-R11-GMV2).  Worker global-map-v2-check, run 20260924-11.

Own code. It does not import gm_check_v2.py, gm_check.py, global_map_build.py or check_rank.py.
Section D extracts ONLY the author's two consumer functions (fc1_rank_bound, fc1_rank_rejects) from
gm_check_v2.py by AST, to attack them with adversarial boxes; that is a test OF the author's code, not
evidence for any mathematical statement.

Replay (from the worktree root):
  /opt/homebrew/bin/python3 teams/team-a/runs/20260924-11/global-map-v2-check/gmv2_audit.py
Expected last line: GMV2-AUDIT DONE (with the finding lines printed before it).

Arithmetic: fractions.Fraction throughout. Lines tagged [float display] are display only.
Enclosures of w(d deg) = cos x + sin x, x = d*pi/180:
  pi from Euler's formula pi = 4(atan(1/2) + atan(1/3)) with alternating-series bounds;
  sin/cos from Taylor polynomials of degree 2N+1 / 2N with Lagrange remainder |x|^(m)/m! (0 <= x <= 1);
  w is increasing on [0, pi/4], so w(x_lo) lower-enclosure <= w(x) <= upper-enclosure of w(x_hi).
"""
import ast
import hashlib
import json
import subprocess
import sys
from fractions import Fraction as F
from math import factorial

if not __debug__:
    raise RuntimeError("do not run with python -O")

GIT = "/Library/Developer/CommandLineTools/usr/bin/git"
AUTH = "teams/team-a/runs/20260924-11/global-map-v2/"
V = F(11689, 2500)
L0 = F(461300, 99853)
A1, A2, A3 = F(2289, 2000), F(5479, 5000), F(21, 20)
EPS = F(1, 64)
NCHK = [0]
FINDINGS = []


def ok(cond, msg):
    if not cond:
        print("ASSERTION FAILED:", msg)
        sys.exit(1)
    NCHK[0] += 1


def gshow(ref):
    return subprocess.run([GIT, "show", ref], capture_output=True, check=True).stdout


def fd(x, n=6):
    return ("%%.%df" % n) % float(x)          # [float display]


# ------------------------------------------------------------------ pi and w(d deg) enclosures
def atan_recip(n, terms):
    s = F(0)
    for j in range(terms):
        s += F((-1) ** j, (2 * j + 1) * n ** (2 * j + 1))
    r = F(1, (2 * terms + 1) * n ** (2 * terms + 1))
    # alternating decreasing series: true value between s and s +/- r
    return (s, s + r) if terms % 2 == 0 else (s - r, s)


a2, a3 = atan_recip(2, 60), atan_recip(3, 40)
PIL, PIH = 4 * (a2[0] + a3[0]), 4 * (a2[1] + a3[1])
ok(PIL < PIH and PIH - PIL < F(1, 10 ** 17), "pi enclosure (Euler)")
ok(PIL < F(355, 113) and PIL > F(333, 106), "pi sanity")


def trig(x, N=18):
    """0 <= x <= 1 rational: enclosures of sin x and cos x via Taylor + Lagrange remainder."""
    assert 0 <= x <= 1
    s = sum(F((-1) ** j) * x ** (2 * j + 1) / factorial(2 * j + 1) for j in range(N + 1))
    c = sum(F((-1) ** j) * x ** (2 * j) / factorial(2 * j) for j in range(N + 1))
    rs = x ** (2 * N + 3) / factorial(2 * N + 3)
    rc = x ** (2 * N + 2) / factorial(2 * N + 2)
    return (s - rs, s + rs), (c - rc, c + rc)


_W = {}


def wenc(d):
    d = F(d)
    assert 0 <= d <= 45
    if d not in _W:
        (sl, _), (cl, _) = trig(d * PIL / 180)
        (_, sh), (_, ch) = trig(d * PIH / 180)
        lo, hi = sl + cl, sh + ch
        # coarsen outward to denominator 10^25 to keep fractions small (still a valid enclosure)
        lo = F((lo.numerator * 10 ** 25) // lo.denominator, 10 ** 25)
        hi = F(-((-hi.numerator * 10 ** 25) // hi.denominator), 10 ** 25)
        _W[d] = (lo, hi)
    return _W[d]


ok(wenc(0) == (F(1), F(1)) or wenc(0)[0] <= 1 <= wenc(0)[1], "w(0)=1 enclosed")
w45 = wenc(45)
ok(w45[0] ** 2 < 2 < w45[1] ** 2 and w45[1] - w45[0] < F(1, 10 ** 15), "w(45) encloses sqrt2")


def w_half(m):                     # width from half-angle m = tan(tau/2), 0 <= m < tan(pi/8)
    return (1 + 2 * m - m * m) / (1 + m * m)


def deg_of_width_bracket(W, step=F(1, 100), lo_guess=0):
    """Return d (multiple of step) with w((d-step) deg) < W < w(d deg), certified; W in (1, sqrt2)."""
    d = F(lo_guess)
    while not wenc(d)[0] > W:
        d += step
    ok(wenc(d - step)[1] < W, "bracket certified")
    return d - step, d


# Tilt values: ('d', degrees) or ('t', width threshold a) meaning t_a = w^{-1}(a).
def wbox(v):
    return wenc(v[1]) if v[0] == "d" else (v[1], v[1])


def cmp(u, v):
    """Sign of w(u) - w(v), decided exactly/rigorously; abort if undecided."""
    if u[0] == v[0]:
        return (u[1] > v[1]) - (u[1] < v[1])
    bu, bv = wbox(u), wbox(v)
    if bu[0] > bv[1]:
        return 1
    if bu[1] < bv[0]:
        return -1
    ok(False, "undecided comparison %s %s" % (u, v))


def vmax(*vs):
    best = vs[0]
    for v in vs[1:]:
        if cmp(v, best) > 0:
            best = v
    return best


def S_enc(a, b, c):
    """Enclosure of 1/w(a)+1/w(b)+1/w(c)."""
    lo = sum(1 / wbox(v)[1] for v in (a, b, c))
    hi = sum(1 / wbox(v)[0] for v in (a, b, c))
    return lo, hi


T1, T2, T3 = ("t", A1), ("t", A2), ("t", A3)
REPORT = {}

# ================================================================== A. item 1: FC1-RANK beyond RANK
print("== A. beyond RANK (accepted layer)")
LR = 2 + 1 / A1 + 1 / A2 + 1 / A3
ok(LR == F(59430082, 12541431), "L_RANK = 59430082/12541431 (author value)")
ok(LR > V, "L_RANK > V")
print("L_RANK =", LR, "=", fd(LR), "[float display]")
# master control
top = [F(7, 80), F(13, 250), F(27, 1000)]
tw = [w_half(m) for m in top]
ok(tw == [F(7471, 6449), F(68831, 62669), F(1053271, 1000729)], "control widths")
ok(tw[0] > A1 and tw[1] > A2 and tw[2] > A3, "control in RANK")
JB = 2 + sum(1 / w for w in tw)
ok(JB == F(2558551085245749, 541630288317671) and JB > V, "control joint bound > V")
for k in range(3, 18):
    ms = top + [F(1, 100)] * (k - 3) + [F(0)] * (17 - k)
    # class: tan(tau/2)=m, tau > eps  <=>  m > tan(eps/2); tan(eps/2) < eps/2*(1+eps^2) < 1/100 ... use sin bound:
    # tau >= sin(tau) = 2m/(1+m^2); for m = 1/100: 2m/(1+m^2) = 200/10001 > 1/64.  m = 0: tau = 0.
    ok(all(m == 0 or 2 * m / (1 + m * m) > EPS for m in ms) and sum(m > 0 for m in ms) == k, "control class k=%d" % k)
    ws = sorted((w_half(m) for m in ms), reverse=True)
    ok(ws[:3] == tw, "control top-3 widths are the three largest k=%d" % k)
    ok(2 + sum(1 / w for w in ws[:3]) > V, "control removed at every L <= V, k=%d" % k)
# own derivation of the reach of R_k(L): sup of w_(j) over {RANK, S > c}, c = L - 2.
#  j=1: 1/w1 > c - 1/w2 - 1/w3 > c - 1/A2 - 1/A3  (w2 > A2, w3 > A3 strict; w1 >= w2 automatically since
#       the optimiser has w2, w3 at their floors and W1 > A1 > A2).  sup w1 = 1/(c - 1/A2 - 1/A3).
#  j=2: w1 >= w2 gives 1/w1 <= 1/w2, so 2/w2 > c - 1/A3; sup w2 = 2/(c - 1/A3) PROVIDED 2/(c - 1/A3) > A1
#       (so that w1 = w2 is admissible for CM9).
#  j=3: 1/w1 + 1/w2 <= max over admissible w1 >= w2 >= w3 of 1/w1 + 1/w2.
#       If w3 <= A1: w1 -> A1 (inf, strict), w2 = w3: condition 1/A1 + 2/w3 > c  <=> w3 < 2/(c - 1/A1).
#       If w3 >  A1: w1 = w2 = w3 forced to be the best: 3/w3 > c <=> w3 < 3/c.
#       sup w3 = 2/(c - 1/A1) if that is <= A1, else max(A1, 3/c) restricted to region w3 > A1: = 3/c
#       (when 2/(c-1/A1) > A1 one checks 3/c > A1 as well).  Also need the value > A2 (w2 floor).
reach = {}
for nm, L in [("V", V), ("L0", L0)]:
    c = L - 2
    W1 = 1 / (c - 1 / A2 - 1 / A3)
    W2 = 2 / (c - 1 / A3)
    ok(W2 > A1 and W1 > W2, "j=1,2 formulas admissible at %s" % nm)
    W3a = 2 / (c - 1 / A1)
    if W3a <= A1:
        W3, rule = W3a, "2/(c-1/A1) (<= A1)"
    else:
        ok(3 / c > A1, "3/c > A1 at %s" % nm)
        W3, rule = 3 / c, "3/c (author formula 2/(c-1/A1) = %s exceeds A1)" % fd(W3a)
    ok(W3 > A2, "w3 sup above H16-R3 floor at %s" % nm)
    br = [deg_of_width_bracket(W, lo_guess=lg) for W, lg in [(W1, 5), (W2, 5), (W3, 5)]]
    reach[nm] = {"t1": [str(x) for x in br[0]], "t2": [str(x) for x in br[1]], "t3": [str(x) for x in br[2]],
                 "t3_rule": rule}
    if W3a > A1:
        bra = deg_of_width_bracket(W3a, lo_guess=5)
        reach[nm]["author_t3_formula_bracket"] = [str(x) for x in bra]
    print("reach at %s: sup tau_(1) in (%s,%s), tau_(2) in (%s,%s), tau_(3) in (%s,%s) deg; t3 rule: %s" % (
        nm, float(br[0][0]), float(br[0][1]), float(br[1][0]), float(br[1][1]), float(br[2][0]), float(br[2][1]), rule))
REPORT["reach"] = reach
ok(reach["V"]["t1"] == ["393/25", "1573/100"] and reach["V"]["t2"] == ["203/20", "254/25"]
   and reach["V"]["t3"] == ["67/10", "671/100"], "author's reach brackets at V reproduced")
ok(reach["L0"]["t1"] == ["2451/100", "613/25"] and reach["L0"]["t2"] == ["1301/100", "651/50"], "author L0 t1,t2 reproduced")
if reach["L0"]["t3"] != ["909/100", "91/10"]:
    FINDINGS.append("F1 reach-box tau_(3) at L0: author bracket (9.09, 9.10) uses 2/(c-1/A1), which exceeds A1 there; "
                    "the correct sup lies in (%s, %s) deg [%s, %s]" % (reach["L0"]["t3"][0], reach["L0"]["t3"][1],
                                                                        fd(F(reach["L0"]["t3"][0]), 2), fd(F(reach["L0"]["t3"][1]), 2)))
# the t3 sup at L0 is a sup as L decreases to L0; check also just above L0 (L0 + 10^-9) that the same bracket holds
c = L0 + F(1, 10 ** 9) - 2
ok(2 / (c - 1 / A1) > A1, "2/(c-1/A1) > A1 persists just above L0")
# threshold L where the author's t3 formula stops being valid: 2/(c - 1/A1) = A1  <=>  c = 3/A1
Lswitch = 2 + 3 / A1
print("t3 formula switches at L = 2 + 3/A1 = %s = %s [float display]; L0 = %s" % (Lswitch, fd(Lswitch), fd(L0)))
REPORT["t3_switch_L"] = str(Lswitch)
ok(L0 < Lswitch < V, "switch point inside (L0, V)")

# all accepted profile predicates: registry check
reg = {cc["id"]: cc for cc in json.loads(gshow("833d690:control/claims.json"))["claims"]}
acc = sorted(i for i, cc in reg.items() if cc["status"] == "accepted-master-audited")
print("master-accepted at 833d690:", " ".join(acc))
ok(set(acc) == {"CM9", "WP147", "RC1", "F15", "H16-R3", "C14-FOUND", "C14-O20-POINT", "EXT461", "H16W105",
                "C14-SI20-FULL", "S2", "FC1-RANK", "AREA-M1X-S"}, "accepted list as audited by hand")
inh = sorted(i for i, cc in reg.items() if cc["status"].startswith("inherited"))
print("inherited:", " ".join(inh))
# inherited-audited profile predicates vs the control point: FC1 uniform (implied by FC1-RANK), M1 (k >= 2),
# FF1 needs all tilts <= 8.03 deg (control tau_(1) ~ 10.0 deg > 8.03), SC1/TA1/TKPG fifteen-near-axis (k <= 2),
# L1 < EXT461.  Control tau_(1) > 8.03 deg:
ok(tw[0] > wenc(F(803, 100))[1], "control tau_(1) > 8.03 deg (outside FF1 domain)")
ok(2 + 3 / tw[0] < V, "inherited FC1 (all tilts <= tau_(1)): 2 + 3/w_(1) < V, does not remove the control")
ok(2 + 3 / tw[0] <= JB, "FC1 uniform bound <= FC1-RANK bound (FC1 implied)")

# ================================================================== B. item 2: RDZB and T12-RC
print("== B. candidate comparison")
zb_raw = gshow("d17ef22:research/master/status-review-20260924-r10/inputs/zb-spec.json")
zb_m = gshow("fc5bfa7:research/master/watchdog-review-20260924-03/inputs/teams/team-a/runs/20260923-03/rd-zone-2/r04/spec_ZB.json")
ok(zb_raw == zb_m, "zb-spec d17ef22 == master copy fc5bfa7")
orth = json.loads(zb_raw)["orthants"]
ok(len(orth) == 60, "60 orthants")
ok(all(F(x) >= 1 for o in orth for x in o["gen"]) and all(o["tail"] == "1/64rad" or F(o["tail"]) >= 1 for o in orth),
   "all generator entries and degree tails >= 1 deg > eps")


def class_orthants(k):
    """Closed orthant D(e) = {tau_(i) <= e_i, i = 1..17}; restrict to class k (tau_(1..k) > eps >= tau_(k+1..17)).
    Returns projected triples (e1, e2, min(e3..ek)) as tilt values, None if the orthant misses class k."""
    out = []
    for o in orth:
        g = [F(x) for x in o["gen"]]
        tail = o["tail"]
        full = g + ([None] * (17 - len(g)) if tail == "1/64rad" else [F(tail)] * (17 - len(g)))
        # entries at ranks > k are >= eps (all entries >= 1 deg, tail eps) so they are automatic;
        # entries at ranks <= k equal to None (eps) contradict tau > eps: orthant misses the class.
        if any(x is None for x in full[:k]):
            continue
        out.append((("d", full[0]), ("d", full[1]), ("d", min(full[2:k]))))
    return out


def maximal(gens):
    keep = []
    for g in gens:
        dominated = any(h != g and all(cmp(x, y) <= 0 for x, y in zip(g, h)) for h in gens)
        if not dominated and g not in keep:
            keep.append(g)
    return keep


def Lstar(gens):
    """2 + sup{S over sorted (a>=b>=c), a>t1, b>t2, c>t3 strict, escaping every generator strictly}.
    Exhaustive over escape assignments (3^n); minimal corner per assignment; returns enclosure + corner."""
    best = None
    n = len(gens)
    for code in range(3 ** n):
        lb = [[T1], [T2], [T3]]
        x = code
        for g in gens:
            j = x % 3
            x //= 3
            lb[j].append(g[j])
        cc = vmax(*lb[2])
        bb = vmax(cc, *lb[1])
        aa = vmax(bb, *lb[0])
        lo, hi = S_enc(aa, bb, cc)
        if best is None or lo > best[0]:
            best = (lo, hi, (aa, bb, cc))
    # the maximiser must also dominate every other corner's upper value (separation)
    return 2 + best[0], 2 + best[1], best[2]


def Lstar_check_separated(gens, best):
    n = len(gens)
    for code in range(3 ** n):
        lb = [[T1], [T2], [T3]]
        x = code
        for g in gens:
            j = x % 3
            x //= 3
            lb[j].append(g[j])
        cc = vmax(*lb[2]); bb = vmax(cc, *lb[1]); aa = vmax(bb, *lb[0])
        lo, hi = S_enc(aa, bb, cc)
        ok(2 + hi <= best[1], "corner value enclosure below the max's upper end")


e1raw = open("archive/legacy_workspace/candidate_data.json").read()
U_dec = F(json.loads(e1raw)["L"])            # 60-digit decimal of U (|error| < 10^-50 assumed from the data)
author_Lstar_e = {3: 21, 4: 19, 5: 17, 6: 16, 7: 14, 8: F(47, 4)}
rows = {}
for k in range(3, 18):
    gens = maximal(class_orthants(k))
    lo, hi, corner = Lstar(gens)
    Lstar_check_separated(gens, (lo, hi))
    e = author_Lstar_e.get(k, F(21, 2))
    ok(corner == (("d", F(e)), T2, T3), "k=%d maximiser corner = (%s deg, t2, t3)" % (k, e))
    ok(hi - lo < F(1, 10 ** 12), "tight enclosure k=%d" % k)
    ok(lo > L0, "L*_%d > L0" % k)
    if k <= 6:
        ok(hi < F(46755, 10000) and hi < U_dec - F(1, 10 ** 40), "L*_%d < 4.6755 < U" % k)
        where = "only L in (L0, L*_k); L*_k < U"
    else:
        ok(lo > V, "L*_%d > V" % k)
        where = "all of (L0, V]"
    rows[k] = (len(gens), fd(lo, 9), fd(hi, 9), where)
    print("k=%2d maximal gens=%d  L* in [%s, %s]  e=%s  gain: %s" % (k, len(gens), fd(lo, 9), fd(hi, 9), e, where))
REPORT["Lstar"] = {str(k): v for k, v in rows.items()}
# T12-RC (K_4, tau_(1) <= 12 deg)
t12 = (("d", F(12)), ("d", F(45)), ("d", F(45)))
lo, hi, corner = Lstar([t12])
ok(corner == (("d", F(12)), T2, T3) and lo > V, "T12-RC alone: L* = 2+1/w(12)+1/A2+1/A3 > V")
print("T12-RC alone: L* in [%s, %s] > V" % (fd(lo, 9), fd(hi, 9)))
g4 = maximal(class_orthants(4) + [t12])
lo4, hi4, c4 = Lstar(g4)
ok(c4 == (("d", F(19)), T2, T3), "RDZB_4 u T12: same corner as RDZB_4")
print("RDZB_4 u T12-RC: L* in [%s, %s]" % (fd(lo4, 9), fd(hi4, 9)))
# exact witnesses just above each L*_k corner: half-angle m1 with w_half(m1) > w(e) upper, ranks 2,3 at exact
# half-angles above the RANK floors; outside all class-k orthants by exact comparison with every raw generator.
m2, m3 = F(5226, 100000), F(2575, 100000)
ok(w_half(m2) > A2 and w_half(m3) > A3, "witness ranks 2,3 in RANK")
ok(w_half(F(1, 100)) < w_half(m3), "tails below rank 3")
for k in range(3, 18):
    e = F(author_Lstar_e.get(k, F(21, 2)))
    m1 = F(int(e * F(87266, 10 ** 7) * 10 ** 5), 10 ** 5)   # start below tan(e/2 deg) (e*pi/360 < tan), then raise
    while not w_half(m1) > wenc(e)[1]:
        m1 += F(1, 10 ** 5)
    ms = [m1, m2, m3] + [F(1, 100)] * (k - 3) + [F(0)] * (17 - k)
    ws = sorted((w_half(m) for m in ms), reverse=True)
    # outside every class-k orthant: tau_(1) > e_1 for every class-k generator (e is the max e_1)
    ok(all(cmp(("t", ws[0]), g[0]) > 0 for g in class_orthants(k)), "witness escapes all class-%d orthants" % k)
    val = 2 + sum(1 / w for w in ws[:3])
    ok(val > L0, "witness removed on a nonempty L-range, k=%d" % k)
    if k >= 7:
        ok(val > V, "witness k=%d removed on all of (L0, V]" % k)
print("per-class exact witnesses outside RDZB_k built and checked for k=3..17")

# ================================================================== C. item 3: U1, TP0, TP1
print("== C. hard profiles")
area = open("teams/team-a/runs/20260924-06/area-scope/RESULT.md").read()
ok("U1 = (45 ; 9^16)" in area and "TP0 = (45, 6, 6 ; (1/64 rad)^14)" in area and "TP1 = (45 ; 6^4 ; (1/64 rad)^12)" in area,
   "definitions found in area-scope RESULT.md (down-closed orthants per its conventions)")
hard = {}
for nm, e, kmax in [("U1", 9, 17), ("TP0", 6, 3), ("TP1", 6, 5)]:
    # min of 2+S over the closed orthant (any class k >= 3 it meets) is attained at the corner (45, e, e):
    # S is decreasing in each of the three largest tilts; the corner is in the orthant and in RANK.
    lo, hi = S_enc(("d", F(45)), ("d", F(e)), ("d", F(e)))
    Tl, Th = 2 + lo, 2 + hi
    ok(Th < L0, "%s whole-orthant threshold < L0" % nm)
    ok(cmp(("d", F(e)), T2) > 0 and cmp(("d", F(e)), T3) > 0, "%s corner in RANK" % nm)
    # nonempty removed part at every L in (L0,V]: master control lies in the orthant, in a class it meets
    kc = 3 if kmax == 3 else (5 if nm == "TP1" else 3)
    ms = top + [F(1, 100)] * (kc - 3) + [F(0)] * (17 - kc)
    ws = sorted((w_half(m) for m in ms), reverse=True)
    ok(ws[1] < wenc(e)[0] and ws[0] < w45[0], "%s: control ranks 1,2 inside the orthant" % nm)
    ok(all(w < wenc(e)[0] for w in ws[1:kc]), "%s: control ranks 2..k inside" % nm)
    hard[nm] = [fd(Tl, 9), fd(Th, 9)]
    print("%s: FC1-RANK min value over orthant = 2+1/sqrt2+2/w(%s deg) in [%s, %s] < L0 = %s; control k=%d inside" % (
        nm, e, fd(Tl, 9), fd(Th, 9), fd(L0, 9), kc))
REPORT["hard"] = hard

# ================================================================== D. item 4: consumer and adversarial boxes
print("== D. checker v2 consumer")
src = open(AUTH + "gm_check_v2.py").read()
tree = ast.parse(src)
ns = {"F": F}
for node in tree.body:
    if isinstance(node, ast.FunctionDef) and node.name in ("fc1_rank_bound", "fc1_rank_rejects"):
        exec(compile(ast.Module(body=[node], type_ignores=[]), "author_consumer", "exec"), ns)
ok("fc1_rank_bound" in ns and "fc1_rank_rejects" in ns, "author consumer extracted (AST, read-only)")
A_bound, A_rej = ns["fc1_rank_bound"], ns["fc1_rank_rejects"]


def my_bound(uppers):
    top3 = sorted(uppers, reverse=True)[:3]
    return 2 + sum(1 / w for w in top3)


def upper_of(box):          # box = (lo_deg, hi_deg): certified width upper bound via monotonicity
    return wenc(box[1])[1]


def lower_of(box):
    return wenc(box[0])[0]


def naive_labels(boxes, labels):   # WRONG consumer: three labelled squares only
    return 2 + sum(1 / upper_of(boxes[i]) for i in labels)


def naive_sort_by_lower(boxes):     # WRONG consumer: pick the three largest LOWER widths, use their uppers
    idx = sorted(range(len(boxes)), key=lambda i: lower_of(boxes[i]), reverse=True)[:3]
    return 2 + sum(1 / upper_of(boxes[i]) for i in idx)


def lower_consumer(boxes):          # WRONG consumer: sorts lower widths
    return 2 + sum(1 / w for w in sorted((lower_of(b) for b in boxes), reverse=True)[:3])


def true_min_S(boxes):
    """Exact-enclosure min over the box domain of 2+S: every square at its upper tilt (S decreasing)."""
    return my_bound([wenc(b[1])[0] for b in boxes])   # lower enclosure of the max width -> upper bound on min


adv = {}
# B1: label trap.  Labels {0,1,2} in [3,4] deg; square 3 unlabelled in [0,30] deg; others [0, 1/2] deg.
B1 = [(F(3), F(4))] * 3 + [(F(0), F(30))] + [(F(0), F(1, 2))] * 13
# B2: order trap.  Squares 0..2 in [59/10, 6] deg (largest LOWER widths); squares 3,4 in [0, 20] deg.
B2 = [(F(59, 10), F(6))] * 3 + [(F(0), F(20))] * 2 + [(F(0), F(1, 2))] * 12
# B3: many overlapping medium boxes, unknown order; the sort must use all 17 uppers.
B3 = [(F(2), F(7))] * 5 + [(F(0), F(16))] + [(F(6), F(13, 2))] * 3 + [(F(0), F(1, 2))] * 8
for nm, B, labels in [("B1-label-trap", B1, [0, 1, 2]), ("B2-order-trap", B2, [0, 1, 2]), ("B3-overlap", B3, [6, 7, 8])]:
    ups = [upper_of(b) for b in B]
    mine, auth = my_bound(ups), A_bound(ups)
    ok(mine == auth, "%s: author bound == my bound" % nm)
    ok(mine <= true_min_S(B), "%s: consumer bound <= (upper bound of) min of 2+S over the box (sanity)" % nm)
    nl, ns_, lc = naive_labels(B, labels), naive_sort_by_lower(B), lower_consumer(B)
    wrong = [n for n, v in [("labels", nl), ("sort-by-lower", ns_), ("lower-widths", lc)] if v > V]
    ok(not A_rej(V, ups) and not A_rej(L0 + F(1, 10 ** 9), ups), "%s: author consumer does not reject anywhere in (L0,V]" % nm)
    ok(not any(A_rej(L, ups) for L in [V, L0 + F(1, 10 ** 12)]), "%s: no rejection" % nm)
    adv[nm] = {"correct_bound": fd(mine), "naive_labels": fd(nl), "naive_sort_by_lower": fd(ns_),
               "lower_width_consumer": fd(lc), "naive_consumers_wrongly_rejecting_at_V": wrong}
    print("%s: correct %s (no reject) | naive labels %s | sort-by-lower %s | lower-widths %s | wrong at V: %s" % (
        nm, fd(mine), fd(nl), fd(ns_), fd(lc), wrong))
ok(adv["B1-label-trap"]["naive_consumers_wrongly_rejecting_at_V"] != [], "B1 defeats a label consumer")
ok("sort-by-lower" in adv["B2-order-trap"]["naive_consumers_wrongly_rejecting_at_V"], "B2 defeats sort-by-lower")
# B4 equality: rational uppers with 2+S = V exactly.  Must not reject at V; must reject just below V.
W1e = 1 / (V - 2 - 2 / A3)
eq = [W1e, A3, A3] + [F(1)] * 14
ok(my_bound(eq) == V and A_bound(eq) == V, "B4: bound == V exactly")
ok(not A_rej(V, eq) and A_rej(V - F(1, 10 ** 30), eq), "B4: equality passes, strict excess rejects")
# B5 multiplicity: all 17 equal to W with 3/W = V-2; and two copies only.
Wm = 3 / (V - 2)
ok(A_bound([Wm] * 17) == V and not A_rej(V, [Wm] * 17), "B5: 17 equal widths, bound V, no reject")
ok(A_bound([Wm] * 2 + [F(1)] * 15) == 2 + 2 / Wm + 1 and A_rej(V, [Wm] * 2 + [F(1)] * 15), "B5: multiplicity counted")
# B6: permutation invariance and >17 entries
import itertools
ups = [upper_of(b) for b in B3]
ok(all(A_bound(list(p)) == A_bound(ups) for p in itertools.islice(itertools.permutations(ups), 0, 5000, 97)), "B6 permutations")
# B7: a degree box around the master control, radius 1/1000 deg in each tilt: rejected whole at V
ctrl_deg_hi = []
for m in top + [F(1, 100)] * 4:
    # upper degree bound of tau = 2 atan(m): find d with w(d) lower > w_half(m), then add 1/1000
    d = F(0)
    while not wenc(d)[0] > w_half(m):
        d += F(1, 100)
    ctrl_deg_hi.append(d + F(1, 1000))
B7 = [(F(0), d) for d in ctrl_deg_hi] + [(F(0), F(0))] * 10
ok(A_rej(V, [upper_of(b) for b in B7]) and my_bound([upper_of(b) for b in B7]) > V, "B7 control box rejected whole at V")
print("B7 control degree box (<= 1/100 deg rounding + 1/1000 deg) bound %s > V" % fd(my_bound([upper_of(b) for b in B7])))
REPORT["adversarial"] = adv

# ================================================================== E. controls E1 / E1V
print("== E. E1 and E1V")
d1 = json.loads(e1raw)
wl, wh, ktilt = [], [], 0
for q in d1["squares"]:
    c, s = abs(F(q["cos"])), abs(F(q["sin"]))
    err = F(1, 10 ** 50)
    wl.append(c + s - 2 * err); wh.append(c + s + 2 * err)       # decimals of cos, sin; data error < 1e-50 assumed
    mn = min(c, s)
    ok(mn == 0 or mn > F(1, 50), "E1 tilt either 0 or clearly > eps")
    ktilt += mn > 0
ok(ktilt == 7, "E1 in class k=7")
b_hi = my_bound([max(x, F(1)) for x in wl])     # upper bound on 2+S(E1)
ok(b_hi < L0 and not A_rej(U_dec, wh) and not A_rej(L0, wh), "E1 passes FC1-RANK (value < L0 < U)")
dv = json.loads(gshow("49d4f23:teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json"))
fr = [(abs(F(q["cos"])), abs(F(q["sin"]))) for q in dv["squares"]]
ok(all(c * c + s * s == 1 for c, s in fr) and F(dv["L"]) == V, "E1V exact unit frames at V")
bv = my_bound([c + s for c, s in fr])
ok(bv < L0 and not A_rej(V, [c + s for c, s in fr]), "E1V passes at V")
ok(sum(min(c, s) > 0 for c, s in fr) == 7, "E1V class 7")
print("E1 2+S <= %s, E1V 2+S = %s [float display]; both classes k=7, both pass" % (fd(b_hi, 4), fd(bv, 4)))
REPORT["E1"] = fd(b_hi, 6); REPORT["E1V"] = fd(bv, 6)

# ================================================================== F. layer separation in the author's files
print("== F. layer separation / text checks")
md = open(AUTH + "GLOBAL_MAP_V2.md").read()
ok(len(md.splitlines()) < 80 and "%" not in md, "GM-v2 MD under 80 lines, no percentages")
i1 = md.index("## 1. Accepted layer"); i2 = md.index("## 2. Candidate layer")
sec1 = md[i1:i2]
ok(not any(w in sec1 for w in ["RDZB", "T12", "round-2"]), "accepted section 1 does not use candidates")
ok("nothing here is accepted" in md[i2:i2 + 80], "candidate section 2 labelled")
cj = json.load(open(AUTH + "claim.json"))
ok(cj["status"] == "candidate" and not any(("RDZB" in d or "T12" in d) for d in cj["dependencies"]), "claim deps accepted only")
for f in ["GLOBAL_MAP.md", "ERRATA.md", "global_map.json"]:
    h = hashlib.sha256(open("teams/team-a/runs/20260924-08/global-map/" + f, "rb").read()).hexdigest()
    hm = hashlib.sha256(gshow("fc5bfa7:research/master/watchdog-review-20260924-03/inputs/teams/team-a/runs/20260924-08/global-map/" + f)).hexdigest()
    ok(h == hm, "GM-v1 %s unchanged vs master pin" % f)

with open("teams/team-a/runs/20260924-11/global-map-v2-check/gmv2_audit.json", "w") as f:
    json.dump(REPORT, f, indent=1, sort_keys=True)
    f.write("\n")
print("FINDINGS:")
for x in FINDINGS:
    print("  " + x)
print("checks:", NCHK[0])
print("GMV2-AUDIT DONE")
