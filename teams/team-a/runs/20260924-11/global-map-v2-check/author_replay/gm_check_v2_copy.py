#!/usr/bin/env python3
"""GM-v2 checker: FC1-RANK added to the GM-v1 global map (versioned addendum; GM-v1 files stay frozen).

Author: worker global-map-v2 (run 20260924-11). This is AUTHOR code, not an independent audit.
It does not import or execute GM-v1's global_map_build.py, gm_check.py or the master's check_rank.py.

Replay (from the worktree root):
  /opt/homebrew/bin/python3 teams/team-a/runs/20260924-11/global-map-v2/gm_check_v2.py
Expected last line: GM-CHECK-V2 PASS          (writes gm_v2.json in this directory, deterministic)

Exact arithmetic (fractions.Fraction) for every assertion. Lines tagged [float display] are display only.
Conventions: tau in [0, pi/4] unsigned tilt, eps = 1/64 rad, k = #{tau_i > eps}; w(tau) = cos tau + sin tau,
strictly increasing on [0, pi/4], so every tilt comparison is done as a width comparison. Degree values
d are converted to rigorous enclosures of w(d deg) (Machin pi, alternating Taylor series).
FC1-RANK (master accepted, fc5bfa7 FC1_RANK.tex): L >= 2 + 1/w_(1) + 1/w_(2) + 1/w_(3), widths sorted over
ALL squares. Interval consumer: sort certified width UPPER bounds of all squares; reject only if
L < 2 + sum of 1/(upper) over the three largest (strict).
"""
import hashlib
import json
import os
import random
import subprocess
import sys
from fractions import Fraction as F

if not __debug__:
    raise RuntimeError("do not run with python -O")

GIT = "/Library/Developer/CommandLineTools/usr/bin/git"
HERE = "teams/team-a/runs/20260924-11/global-map-v2-check/author_replay/"
GM1 = "teams/team-a/runs/20260924-08/"
MP = "research/master/watchdog-review-20260924-03/"
V = F(11689, 2500)
L0 = F(461300, 99853)                     # EXT461: every packing has L > L0
A1, A2, A3 = F(2289, 2000), F(5479, 5000), F(21, 20)   # CM9, H16-R3, H16W105 width thresholds
EPS = F(1, 64)
OK = []
OUT = {"version": "GM-v2 (addendum to GM-v1; FC1-RANK layer)", "no_percentages": True}


def check(cond, msg):
    if not cond:
        print("FAIL:", msg)
        sys.exit(1)
    OK.append(msg)


def sha(b):
    return hashlib.sha256(b).hexdigest()


def gshow(ref):
    return subprocess.run([GIT, "show", ref], capture_output=True, check=True).stdout


# ------------------------------------------------------------------ pins
PINS = {
    GM1 + "global-map/GLOBAL_MAP.md": "0ab902db4ecb2382bba4e58a89f6643b3db4e2317b9e330e7a16298129b496ac",
    GM1 + "global-map/ERRATA.md": "31d4ac0033752e5af8afdfd3742d4f4ea594cefea1196597e9fb43ecd8189fe0",
    GM1 + "global-map/global_map.json": "b16527ae80908eee13dd04e203c61afe4f7cf8aa0f9a5db6113f960930868840",
    GM1 + "global-map-check/gm_check.py": "4cb3ac3970b6132c4b26b953d993ceb6c0a61e81fa4034b6d6c0b7531d8ffa75",
}
for p, h in PINS.items():
    check(sha(open(p, "rb").read()) == h, "GM-v1 frozen file unchanged: " + p)
    check(sha(gshow("fc5bfa7:" + MP + "inputs/" + p)) == h, "GM-v1 file equals master-pinned copy: " + p)
zb_raw = gshow("d17ef22:research/master/status-review-20260924-r10/inputs/zb-spec.json")
check(sha(zb_raw) == "8030db1ba65e079927eca7f166ba8409374fa4770b083426043ffe434d7dee9b", "zb-spec pin (60 RDZB profiles)")
check(sha(gshow("fc5bfa7:" + MP + "inputs/teams/team-a/runs/20260923-03/rd-zone-2/r04/spec_ZB.json")) == sha(zb_raw),
      "master package spec_ZB.json == zb-spec at d17ef22")
e1_raw = open("archive/legacy_workspace/candidate_data.json", "rb").read()
e1v_raw = gshow("49d4f23:teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json")
check(sha(e1_raw) == "3928c7e56f612e1aa44228ba4c20013e3cc2d9d84ba4b8ef60407cbff7496f53", "E1 pin")
check(sha(e1v_raw) == "80517f416215e07ae4202a28d53c9fdbb0f3e6d27ebf00de9d059d82ddbddc70", "E1V pin")
check(sha(gshow("fc5bfa7:" + MP + "inputs/teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json")) == sha(e1v_raw),
      "master package E1V copy == 49d4f23 E1V")
reg = {c["id"]: c for c in json.loads(gshow("833d690:control/claims.json"))["claims"]}
for cid in ["FC1-RANK", "CM9", "H16-R3", "H16W105", "F15", "C14-SI20-FULL", "EXT461"]:
    check(reg[cid]["status"] == "accepted-master-audited", "accepted at 833d690: " + cid)
check(reg["RDZB"]["status"] == "candidate-master-integration-pending", "RDZB candidate at 833d690")
check(not any("T12" in k for k in reg), "T12-RC not in 833d690 registry (candidate TEAM-A-R04-C13R2-T12RC)")
tex = gshow("fc5bfa7:" + MP + "FC1_RANK.tex").decode()
check("2+\\frac1{w_{(1)}}+\\frac1{w_{(2)}}+\\frac1{w_{(3)}}" in tex.replace(" ", ""), "FC1-RANK statement text at fc5bfa7")
OUT["pins"] = {"GM-v1 (frozen)": PINS, "zb-spec d17ef22": sha(zb_raw), "E1": sha(e1_raw), "E1V 49d4f23": sha(e1v_raw),
               "FC1_RANK.tex fc5bfa7": sha(tex.encode()), "registry": "833d690:control/claims.json"}


# ------------------------------------------------------------------ rigorous pi, w(d deg)
def atan_inv(n, terms):
    s = F(0)
    for j in range(terms):
        s += F((-1) ** j, (2 * j + 1) * n ** (2 * j + 1))
    nxt = F(1, (2 * terms + 1) * n ** (2 * terms + 1))
    return (s, s + nxt) if terms % 2 == 0 else (s - nxt, s)


a5, a239 = atan_inv(5, 30), atan_inv(239, 12)
PI_LO, PI_HI = 16 * a5[0] - 4 * a239[1], 16 * a5[1] - 4 * a239[0]
check(PI_LO < PI_HI and PI_HI - PI_LO < F(1, 10 ** 30), "pi enclosure (Machin)")
# round outward to denominator 10^32 (keeps the enclosure valid, keeps Fractions small)
PI_LO = F((PI_LO.numerator * 10 ** 32) // PI_LO.denominator, 10 ** 32)
PI_HI = F(-((-PI_HI.numerator * 10 ** 32) // PI_HI.denominator), 10 ** 32)
check(PI_LO < PI_HI and PI_HI - PI_LO < F(3, 10 ** 32), "rounded pi enclosure")


def sincos(x, n=22):
    """0 <= x <= 1: (s_lo, s_hi), (c_lo, c_hi). Alternating series with decreasing terms."""
    assert 0 <= x <= 1
    s = c = F(0)
    fs, fc = 1, 1
    for j in range(n):
        s += F((-1) ** j) * x ** (2 * j + 1) / fs
        c += F((-1) ** j) * x ** (2 * j) / fc
        fs *= (2 * j + 2) * (2 * j + 3)
        fc *= (2 * j + 1) * (2 * j + 2)
    rs, rc = x ** (2 * n + 1) / fs, x ** (2 * n) / fc
    return (s - rs, s + rs), (c - rc, c + rc)


_WC = {}


def wdeg(d):
    """Rigorous (lo, hi) enclosure of w(d degrees), 0 <= d <= 45 (w increasing there)."""
    d = F(d)
    assert 0 <= d <= 45
    if d not in _WC:
        (s1, _), (c1, _) = sincos(d * PI_LO / 180)
        (_, s2), (_, c2) = sincos(d * PI_HI / 180)
        _WC[d] = (s1 + c1, s2 + c2)
    return _WC[d]


def w_half(m):
    return (1 + 2 * m - m * m) / (1 + m * m)


# ------------------------------------------------------------------ values in width space
class Val:
    """A tilt value given by its width: degree value ('d') or exact threshold t_a ('t')."""
    def __init__(self, kind, x):
        self.kind, self.x = kind, F(x)
        self.lo, self.hi = wdeg(x) if kind == "d" else (F(x), F(x))
        self.name = ("%s deg" % x) if kind == "d" else ("t_{%s}" % x)

    def key(self):
        return (self.kind, self.x)


def ge(u, v):
    """Decide w(u) >= w(v) rigorously; FAIL if the enclosures do not separate distinct values."""
    if u.key() == v.key():
        return True
    if u.lo > v.hi:
        return True
    if u.hi < v.lo:
        return False
    check(False, "undecided comparison %s vs %s" % (u.name, v.name))


T1, T2, T3 = Val("t", A1), Val("t", A2), Val("t", A3)
check(ge(T1, Val("d", 9)) and not ge(T1, Val("d", F(903, 100))), "t_{2289/2000} in (9, 9.03) deg")
check(ge(T2, Val("d", F(579, 100))) and not ge(T2, Val("d", F(58, 10))), "t_{5479/5000} in (5.79, 5.80) deg")
check(ge(T3, Val("d", F(294, 100))) and not ge(T3, Val("d", F(295, 100))), "t_{21/20} in (2.94, 2.95) deg")
check(1 + EPS < A3, "t_{21/20} > eps (w(eps) <= 1 + eps)")


def recip(v):
    return (1 / v.hi, 1 / v.lo)


# ------------------------------------------------------------------ FC1-RANK interval consumer
def fc1_rank_bound(upper_widths):
    """Valid lower bound on L over a domain where square i has true width <= upper_widths[i] (all squares)."""
    ws = list(upper_widths)
    assert len(ws) >= 17 and all(w >= 1 for w in ws)
    top = sorted(ws, reverse=True)[:3]
    return 2 + sum(1 / w for w in top)


def fc1_rank_rejects(L, upper_widths):
    return L < fc1_rank_bound(upper_widths)          # strict; equality never rejects


# order-statistic lemma (proved in FC1_RANK.tex); here only a labelled implementation sanity test
rng = random.Random(20260924)
for _ in range(2000):
    w = [F(rng.randint(1000, 1414), 1000) for _ in range(17)]
    W = [x + F(rng.randint(0, 50), 1000) for x in w]
    check(all(a <= b for a, b in zip(sorted(w, reverse=True), sorted(W, reverse=True))), "order-stat sanity")
    check(fc1_rank_bound(W) <= fc1_rank_bound(w), "consumer bound from upper widths <= true bound")
OK[-4000:] = ["order-statistic sanity x2000 (labelled sampling, not proof)"]

# label trap: the three 'exceptional' labels are not the three widest squares
trap = [F(106, 100)] * 3 + [F(1)] * 13 + [F(13, 10)]
wrong = 2 + 3 / F(106, 100)                          # using labels 0,1,2 only (INVALID)
right = fc1_rank_bound(trap)
check(right < V < wrong, "label trap: label-selected bound %s > V > global-sort bound %s" % (float(wrong), float(right)))
check(not fc1_rank_rejects(V, trap), "label trap: correct consumer does not reject at V")
check(fc1_rank_rejects(V, [F(106, 100)] * 3 + [F(1)] * 14), "without the wide square the profile is rejected at V")

# ------------------------------------------------------------------ exact controls
ctrl = {}
# master profile control (check_rank.py at fc5bfa7): half-angles 7/80, 13/250, 27/1000, (k-3) x 1/100, zeros
top = [F(7, 80), F(13, 250), F(27, 1000)]
tw = [w_half(m) for m in top]
check(tw == [F(7471, 6449), F(68831, 62669), F(1053271, 1000729)], "master control widths")
check(tw[0] > A1 and tw[1] > A2 and tw[2] > A3, "master control passes CM9, H16-R3, H16W105 separately")
JB = 2 + sum(1 / w for w in tw)
check(JB == F(2558551085245749, 541630288317671) and JB > V, "master control joint bound > V")
for k in range(3, 18):
    ms = top + [F(1, 100)] * (k - 3) + [F(0)] * (17 - k)
    check(sum(1 for m in ms if 2 * m / (1 + m * m) > EPS) == k, "control class k=%d (sin tau > 1/64 => tau > eps)" % k)
    check(all(m * m + 2 * m < 1 for m in ms), "control tilts < 45 deg k=%d" % k)
    check(fc1_rank_rejects(V, [w_half(m) for m in ms]), "control rejected at V (hence all L <= V) k=%d" % k)
ctrl["master_profile_control"] = {"joint_bound": str(JB), "rejected_at_V_all_k_3_to_17": True}
# box version of the control: half-angle boxes [m, m + 1/10^6], width upper bound w_half(m_hi) (monotone, m < sqrt2-1)
box_up = [w_half(m + F(1, 10 ** 6)) for m in top] + [w_half(F(1, 100) + F(1, 10 ** 6))] * 4 + [F(1)] * 10
check(all(m + F(1, 10 ** 6) < F(41, 100) for m in top), "box half-angles below tan(pi/8) (monotone width)")
check(fc1_rank_rejects(V, box_up), "control box (radius 1e-6 in half-angle) rejected whole at V")


def frame_widths(raw):
    d = json.loads(raw)
    lo, hi = [], []
    for q in d["squares"]:
        c, s = abs(F(q["cos"])), abs(F(q["sin"]))
        n2 = c * c + s * s
        # w = (c+s)/sqrt(n2); rational sqrt bounds via integer sqrt at scale 10^40
        S = 10 ** 40
        r = int((n2 * S * S).numerator // (n2 * S * S).denominator)
        from math import isqrt
        rl = isqrt(r)
        sq_lo, sq_hi = (F(1), F(1)) if n2 == 1 else (F(rl, S), F(rl + 1, S))
        check(sq_lo * sq_lo <= n2 <= sq_hi * sq_hi, "sqrt enclosure")
        lo.append((c + s) / sq_hi)
        hi.append((c + s) / sq_lo)
    return d, lo, hi


d1, wl1, wh1 = frame_widths(e1_raw)
check(len(wh1) == 17, "E1 17 squares")
b_cons = fc1_rank_bound(wh1)            # consumer bound (upper widths)
b_true_hi = fc1_rank_bound([max(x, F(1)) for x in wl1])  # true width >= 1 always; upper bound on the true value
check(b_true_hi < L0, "E1: 2 + S <= %s < 461300/99853, so E1 passes FC1-RANK at every L in range, incl. U" % float(b_true_hi))
check(not fc1_rank_rejects(F(d1["L"]), wh1) and not fc1_rank_rejects(L0, wh1), "E1 consumer does not reject at L_E1 or L0")
dv, wlv, whv = frame_widths(e1v_raw)
check(F(dv["L"]) == V and wlv == whv, "E1V: L = V, exact unit frames")
check(not fc1_rank_rejects(V, whv) and fc1_rank_bound(whv) < L0, "E1V passes at V (bound < L0)")
ctrl["E1"] = {"fc1_rank_value_upper": "%.6f [float display]" % float(b_true_hi), "passes": True}
ctrl["E1V"] = {"fc1_rank_value": "%.6f [float display]" % float(fc1_rank_bound(whv)), "passes_at_V": True}
OUT["controls"] = ctrl

# ------------------------------------------------------------------ per-class layer: beyond RANK
LRANK = 2 + 1 / A1 + 1 / A2 + 1 / A3
check(LRANK > V, "sup of FC1-RANK value over RANK = 2 + 2000/2289 + 5000/5479 + 20/21 > V")
OUT["beyond_RANK"] = {"L_RANK": str(LRANK), "L_RANK_float_display": "%.6f" % float(LRANK),
                      "statement": "for every k=3..17 and every L in (L0,V]: R_k(L) = K_k n RANK n {1/w_(1)+1/w_(2)+1/w_(3) > L-2} is a nonempty profile set"}
# reach box of R_k(L) (sups, not attained): widths W1*, W2*, W3*
reach = {}
for nm, L in [("V", V), ("L0", L0)]:
    c = L - 2
    W1 = 1 / (c - 1 / A2 - 1 / A3)
    W2 = 2 / (c - 1 / A3)
    W3 = 2 / (c - 1 / A1)
    check(W2 > A1 and W3 > A2, "reach-box formulas valid at %s (t2* > t_a1, t3* > t_a2)" % nm)
    box = {}
    for lab, W in [("t1", W1), ("t2", W2), ("t3", W3)]:
        import math                                               # float only to GUESS the grid point
        g = (math.asin(float(W) / math.sqrt(2)) * 180 / math.pi - 45)
        dd = F(math.ceil(g * 100), 100)
        while not wdeg(dd)[0] > W:
            dd += F(1, 100)
        while wdeg(dd - F(1, 100))[0] > W:
            dd -= F(1, 100)
        check(wdeg(dd - F(1, 100))[1] < W, "reach %s at %s bracketed" % (lab, nm))
        box[lab] = "sup in (%s, %s) deg" % (dd - F(1, 100), dd)
    reach[nm] = box
OUT["reach_box"] = reach


# ------------------------------------------------------------------ candidate comparison: RDZB, T12-RC
zb = json.loads(zb_raw)["orthants"]
check(len(zb) == 60, "60 RDZB orthants")


def class_gen(o, k):
    g = [F(x) for x in o["gen"]]
    n = len(g)
    if o["tail"] == "1/64rad":
        return None if k > n else tuple(g[:k])
    t = F(o["tail"])
    return tuple(g[:k]) if k <= n else tuple(g + [t] * (k - n))


def rdzb(k):
    gs = {class_gen(o, k) for o in zb}
    gs.discard(None)
    return sorted(g for g in gs if not any(h != g and all(x <= y for x, y in zip(g, h)) for h in gs))


def project(g):
    """3D projection (e1, e2, min(e3..ek)); exact for coverage since tau_(4..k) <= tau_(3) are free."""
    return (Val("d", g[0]), Val("d", g[1]), Val("d", min(g[2:])))


def beyond(gens):
    """L* = 2 + sup{S : sorted, RANK, uncovered by every generator}; removal beyond gens iff L < L*.
    Returns (lo, hi, argmax corner names). Corners use infima of the open uncovered set."""
    vals = {T1.key(): T1, T2.key(): T2, T3.key(): T3}
    for g in gens:
        for v in g:
            if not (v.kind == "d" and v.x >= 45):
                vals[v.key()] = v
    vs = list(vals.values())
    best = None
    for a in vs:
        if not ge(a, T1):
            continue
        for b in vs:
            if not (ge(b, T2) and ge(a, b)):
                continue
            for c in vs:
                if not (ge(c, T3) and ge(b, c)):
                    continue
                if not all(ge(a, g[0]) or ge(b, g[1]) or ge(c, g[2]) for g in gens):
                    continue
                ra, rb, rc = recip(a), recip(b), recip(c)
                lo, hi = 2 + ra[0] + rb[0] + rc[0], 2 + ra[1] + rb[1] + rc[1]
                if best is None or hi > best[1]:
                    best = [lo if best is None else max(lo, best[0]), hi, (a.name, b.name, c.name)]
                else:
                    best[0] = max(best[0], lo)
    return best


def place(lo, hi):
    check(hi < L0 or lo > L0, "separate L* from L0")
    check(hi < V or lo > V, "separate L* from V")
    if hi < L0:
        return "none: subsumed on all of (L0, V]"
    if lo > V:
        return "all of (L0, V]"
    return "exactly L in (L0, L*), L* < V"


cmp_rows = {}
for k in range(3, 18):
    gk = rdzb(k)
    lo, hi, arg = beyond([project(g) for g in gk])
    row = {"n_max_generators": len(gk), "L_star_enclosure": ["%.9f" % float(lo), "%.9f" % float(hi)],
           "L_star_formula": "2 + 1/w(%s) + 1/w(%s) + 1/w(%s)" % arg, "gain_beyond_RDZB_k": place(lo, hi)}
    if k == 4:
        t12 = (Val("d", 12), Val("d", 45), Val("d", 45))
        lo2, hi2, arg2 = beyond([t12])
        row["T12-RC_alone"] = {"L_star": ["%.9f" % float(lo2), "%.9f" % float(hi2)],
                               "formula": "2 + 1/w(%s) + 1/w(%s) + 1/w(%s)" % arg2, "gain": place(lo2, hi2)}
        lo3, hi3, arg3 = beyond([project(g) for g in gk] + [t12])
        row["RDZB_4_union_T12"] = {"L_star": ["%.9f" % float(lo3), "%.9f" % float(hi3)],
                                   "formula": "2 + 1/w(%s) + 1/w(%s) + 1/w(%s)" % arg3, "gain": place(lo3, hi3)}
    cmp_rows[str(k)] = row
OUT["beyond_candidates"] = cmp_rows
counts = [len(rdzb(k)) for k in range(3, 10)]
check(counts == [9, 8, 8, 7, 5, 5, 3], "RDZB maximal generator counts k=3..9 match GM-v1")
gm1 = json.load(open(GM1 + "global-map/global_map.json"))
for k in range(3, 18):
    check(sorted(tuple(F(x) for x in g) for g in gm1["rdzb_by_class"][str(k)]["maximal_generators_deg"]) == rdzb(k),
          "RDZB class-%d generators equal GM-v1's" % k)

# explicit witnesses beyond RDZB at L = V for k >= 7 (exact): half-angles (m1, 13/250, 27/1000, tails 1/100)
m1 = F(13, 100)                                  # tilt 2 atan(0.13) ~ 14.8 deg
check(w_half(m1) > wdeg(14)[1], "witness tau_(1) > 14 deg (above every class-7..17 RDZB e_1)")
wit = [m1, F(13, 250), F(27, 1000)]
wb = 2 + sum(1 / w_half(m) for m in wit)
check(wb > V, "witness FC1-RANK value > V")
check(all(max(F(x) for x in g[:1]) <= 14 for k in range(7, 18) for g in rdzb(k)), "classes 7..17: all RDZB e_1 <= 14")
OUT["witness_beyond_RDZB_k_ge_7"] = {"half_angles_top3": ["13/100", "13/250", "27/1000"], "tails": "(k-3) x 1/100, zeros",
                                     "fc1_rank_value": str(wb), "rejected_at_V": True}
for k in range(7, 18):
    ms = wit + [F(1, 100)] * (k - 3) + [F(0)] * (17 - k)
    check(fc1_rank_rejects(V, [w_half(m) for m in ms]), "witness rejected at V k=%d" % k)
    check(sum(1 for m in ms if 2 * m / (1 + m * m) > EPS) == k, "witness class k=%d" % k)
    check(w_half(F(27, 1000)) > A3 and w_half(F(13, 250)) > A2 and w_half(m1) > A1, "witness in RANK k=%d" % k)

# exact per-class witnesses beyond RDZB_k (and beyond T12-RC for k=4): tau_(1) just above max e_1 of class k,
# tau_(2), tau_(3) just above the RANK floors (dyadic floors r2, r3 of GM-v1 plus 2 ulp), tails half-angle 1/100
import math
r2w = F(54310919, 2 ** 30) + F(2, 2 ** 30)
r3w = F(110276394, 2 ** 32) + F(2, 2 ** 32)
check(w_half(r2w) > A2 and w_half(r3w) > A3 and w_half(F(1, 100)) < w_half(r3w), "witness ranks 2,3 in RANK; tails below")
wtab = {}
for k in range(3, 18):
    emax = max(g[0] for g in rdzb(k))
    m1 = F(math.ceil(math.tan(float(emax) * math.pi / 360) * 10 ** 7) + 1, 10 ** 7)   # float guess, verified next
    check(w_half(m1) > wdeg(emax)[1] and w_half(m1) > A1 and m1 < F(41, 100), "witness k=%d: tau_(1) > %s deg" % (k, emax))
    ms = [m1, r2w, r3w] + [F(1, 100)] * (k - 3) + [F(0)] * (17 - k)
    check(sum(1 for m in ms if 2 * m / (1 + m * m) > EPS) == k, "witness class k=%d" % k)
    Lw = fc1_rank_bound([w_half(m) for m in ms])
    check(L0 < Lw, "witness k=%d removed on a nonempty L-range above L0" % k)
    lo_k = F(OUT["beyond_candidates"][str(k)]["L_star_enclosure"][1])
    check(Lw < lo_k + F(1, 10 ** 6), "witness value k=%d below the computed L* (consistency)" % k)
    wtab[str(k)] = {"half_angle_1": str(m1), "above_deg": str(emax), "removed_for_L_below": "%.7f [float display]" % float(Lw),
                    "outside_RDZB_k": True, "exceeds_V": Lw > V}
    if k <= 6:
        check(lo_k < F(46755, 10000), "k=%d: L* < 4.6755 < U (registry: U in (4.6755, 4.6756))" % k)
    if k >= 7:
        check(Lw > V, "witness k=%d removed at every L in (L0, V]" % k)
    else:
        check(Lw < V, "witness k=%d value below V" % k)
OUT["per_class_witnesses"] = {"half_angles_2_3": [str(r2w), str(r3w)], "rows": wtab}

# ------------------------------------------------------------------ hard profiles U1, TP0, TP1 (area-scope)
area = open("teams/team-a/runs/20260924-06/area-scope/RESULT.md").read()
check("U1 = (45 ; 9^16)" in area and "TP0 = (45, 6, 6 ; (1/64 rad)^14)" in area
      and "TP1 = (45 ; 6^4 ; (1/64 rad)^12)" in area, "U1/TP0/TP1 definitions in area-scope RESULT.md")
S2 = wdeg(45)
check(S2[0] * S2[0] < 2 < S2[1] * S2[1], "w(45 deg) enclosure brackets sqrt 2")
hard = {}
for nm, e2 in [("U1", 9), ("TP0", 6), ("TP1", 6)]:
    r45, re = recip(Val("d", 45)), recip(Val("d", e2))
    lo, hi = 2 + r45[0] + 2 * re[0], 2 + r45[1] + 2 * re[1]
    check(hi < L0, "%s: whole-orthant FC1-RANK threshold < 461300/99853" % nm)
    check(ge(Val("d", e2), T2), "%s: corner (45, %s, %s) lies in RANK" % (nm, e2, e2))
    hard[nm] = {"whole_orthant_threshold": "2 + 1/sqrt2 + 2/w(%s deg)" % e2,
                "enclosure": ["%.9f" % float(lo), "%.9f" % float(hi)],
                "rejected_whole_at_some_L_in_(L0,V]": False}
# the removed part is nonempty for every L <= V: master control (k=3, or k=5 for TP1) lies in each orthant
tilts_c = [w_half(m) for m in top]
check(tilts_c[0] < wdeg(45)[0] and tilts_c[1] < wdeg(6)[0] and tilts_c[2] < wdeg(6)[0], "control top-3 <= (45,6,6)")
check(w_half(F(1, 100)) < wdeg(6)[0], "control tail 1/100 half-angle <= 6 deg (TP1, k=5)")
check(tilts_c[1] < wdeg(9)[0], "control inside U1 (k=3: zeros <= 9 deg)")
for nm in hard:
    hard[nm]["nonempty_part_removed_for_every_L_in_(L0,V]"] = "yes (master control point inside; sup value L_RANK > V)"
OUT["hard_profiles"] = hard

# ------------------------------------------------------------------ output
with open(HERE + "gm_v2.json", "w") as f:
    json.dump(OUT, f, indent=1, sort_keys=True)
    f.write("\n")
check("%" not in json.dumps(OUT), "no percentages in gm_v2.json")
print("[float display] L_RANK = %.6f, V = %.6f, L0 = %.6f" % (LRANK, V, L0))
print("[float display] reach box:", reach)
for k in range(3, 18):
    r = cmp_rows[str(k)]
    print("k=%2d RDZB gens=%d L*~%s via %s -> %s" % (k, r["n_max_generators"], r["L_star_enclosure"][1][:8],
                                                    r["L_star_formula"], r["gain_beyond_RDZB_k"]))
    if k == 4:
        print("     T12 alone:", r["T12-RC_alone"]["L_star"][1][:8], r["T12-RC_alone"]["gain"],
              "| RDZB_4 u T12:", r["RDZB_4_union_T12"]["L_star"][1][:8], r["RDZB_4_union_T12"]["gain"])
for nm, h in hard.items():
    print("%s whole-orthant threshold in [%s, %s]" % (nm, h["enclosure"][0][:8], h["enclosure"][1][:8]))
print("checks passed:", len(OK))
print("GM-CHECK-V2 PASS")
