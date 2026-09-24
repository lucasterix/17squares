"""global_map_build.py -- GM-v1: global k-partition coverage map (own code; exact Fractions only).

Addendum to the frozen ledger teams/team-a/runs/20260924-06/c14-residual-ledger/ (not edited).
Bookkeeping + exact controls. No new enumeration, no kernel code, no claim promotion.

Usage (from the worktree root):  /opt/homebrew/bin/python3 teams/team-a/runs/20260924-08/global-map/global_map_build.py
Expected last line: GLOBAL MAP BUILD PASS
Writes: teams/team-a/runs/20260924-08/global-map/global_map.json (deterministic).

Conventions. tau = unsigned tilt in [0, pi/4]; eps = 1/64 rad; k = #{i : tau_i > eps} (equality is near-axis).
Sorted tau_(1) >= ... >= tau_(17). For a unit frame (c, s): tan(tau) = min(|c|,|s|)/max(|c|,|s|) =: r.
Width w(tau) = cos tau + sin tau = (1 + r)/sqrt(1 + r^2), strictly increasing on [0, pi/4].
Hence w(tau) > a  <=>  (1 + r)^2 > a^2 (1 + r^2)   (exact test, a > 0).
Degree comparisons use rigorous enclosures: pi in [P_LO, P_HI], sin/cos by alternating Taylor series (x <= 1,
decreasing terms, so consecutive partial sums bracket the value); tan increasing on [0, pi/4].
"""
import hashlib
import json
import os
import subprocess
from fractions import Fraction as F

GIT = "/Library/Developer/CommandLineTools/usr/bin/git"
HERE = "teams/team-a/runs/20260924-08/global-map"
MASTER = "d17ef22"
P_LO = F(314159265358979, 10 ** 14)
P_HI = F(314159265358980, 10 ** 14)
EPS = F(1, 64)
V = F(11689, 2500)
LB = F(461300, 99853)
A1, A2, A3 = F(2289, 2000), F(5479, 5000), F(21, 20)   # CM9, H16-R3, H16W105 width thresholds
problems = []


def need(cond, msg):
    if not cond:
        problems.append(msg)


def sha(b):
    return hashlib.sha256(b).hexdigest()


def gshow(commit, path):
    return subprocess.run([GIT, "show", f"{commit}:{path}"], capture_output=True, check=True).stdout


def sin_cos(x, n=14):
    """Rigorous (lo, hi) for sin x and cos x, 0 <= x <= 1 rational."""
    assert 0 <= x <= 1
    s_terms, c_terms = [], []
    t = x
    for j in range(n):
        s_terms.append(t if j % 2 == 0 else -t)
        t = t * x * x / ((2 * j + 2) * (2 * j + 3))
    t = F(1)
    for j in range(n):
        c_terms.append(t if j % 2 == 0 else -t)
        t = t * x * x / ((2 * j + 1) * (2 * j + 2))
    s1, s2 = sum(s_terms[:-1]), sum(s_terms)
    c1, c2 = sum(c_terms[:-1]), sum(c_terms)
    return (min(s1, s2), max(s1, s2)), (min(c1, c2), max(c1, c2))


def tan_rad(x_lo, x_hi):
    (slo, _), (_, chi) = sin_cos(x_lo)
    (_, shi), (clo, _) = sin_cos(x_hi)
    return slo / chi, shi / clo


def tan_deg(g):
    """Rigorous (lo, hi) for tan(g degrees), 0 <= g <= 45."""
    g = F(g)
    return tan_rad(g * P_LO / 180, g * P_HI / 180)


def width_deg(g):
    """Rigorous (lo, hi) for w(g degrees) = cos + sin, 0 <= g <= 45."""
    g = F(g)
    (slo, _), (clo, _) = sin_cos(g * P_LO / 180)
    (_, shi), (_, chi) = sin_cos(g * P_HI / 180)
    # w increasing on [0,45]: w(x_lo) <= w(g) <= w(x_hi)
    return slo + clo, shi + chi


TAN_EPS = tan_rad(EPS, EPS)


def wider(r, a):
    return (1 + r) ** 2 > a * a * (1 + r * r)


def cmp_deg(r, g):
    """+1 if atan(r) > g deg, -1 if atan(r) < g deg, 0 undecided."""
    lo, hi = tan_deg(g)
    return 1 if r > hi else (-1 if r < lo else 0)


def exceptional(r):
    return 1 if r > TAN_EPS[1] else (-1 if r < TAN_EPS[0] else 0)


# ---------------------------------------------------------------- 1. accepted thresholds (exact)
thr = {}
for name, a, glo, ghi in (("t1_CM9", A1, F(902, 100), F(903, 100)), ("t2_H16R3", A2, F(579, 100), F(580, 100)),
                          ("t3_H16W105", A3, F(294, 100), F(295, 100))):
    wlo_hi = width_deg(glo)[1]
    whi_lo = width_deg(ghi)[0]
    ok = wlo_hi < a < whi_lo
    need(ok, f"threshold enclosure {name}")
    thr[name] = {"width": str(a), "deg_open_enclosure": [str(glo), str(ghi)], "certified": ok}
# t3 > eps rad: w(eps) = cos eps + sin eps <= 1 + eps < 21/20
need(1 + EPS < A3, "t3 > 1/64")
need(A3 < A2 < A1, "threshold order")
thr["t3_gt_eps_proof"] = "w(1/64) <= 1 + 1/64 < 21/20, w increasing => w^{-1}(21/20) > 1/64 rad"
thr["t1_gt_9deg"] = width_deg(9)[1] < A1
need(thr["t1_gt_9deg"], "t1 > 9 deg")


# 1b. half-angle form m = tan(tau/2): w = (1 - m^2 + 2m)/(1 + m^2), increasing on [0, sqrt2 - 1].
# r_a = largest dyadic n/2^d with w(r_a) < a; then every square of width > a has m > r_a (safe lower rounding).
def wm(m):
    return (1 - m * m + 2 * m) / (1 + m * m)


def dyadic_floor(a, d):
    lo, hi = 0, 2 ** d // 2
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if wm(F(mid, 2 ** d)) < a:
            lo = mid
        else:
            hi = mid
    return F(lo, 2 ** d)


R1, R2, R3 = dyadic_floor(A1, 32), dyadic_floor(A2, 30), dyadic_floor(A3, 32)
need(R2 == F(54310919, 2 ** 30) and R3 == F(110276394, 2 ** 32), "master r2/r3 reproduced")
need(wm(R1) < A1 and wm(R1 + F(1, 2 ** 32)) >= A1, "r1 tight")
thr["half_angle_cuts"] = {"r1_CM9": f"{R1 * 2 ** 32}/2^32 = {R1}", "r2_H16R3": "54310919/2^30", "r3_H16W105": "110276394/2^32",
                          "C14_triple_domain": "all three m >= r3, at least two m >= r2, at least one m >= r1 (closed)"}

# ---------------------------------------------------------------- 2. pinned inputs
claims_b = gshow(MASTER, "control/claims.json")
claims = {c["id"]: c for c in json.loads(claims_b)["claims"]}
zb_b = gshow(MASTER, "research/master/status-review-20260924-r10/inputs/zb-spec.json")
zb = json.loads(zb_b)
e1v_b = gshow("49d4f23", "teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json")
e1_path = "archive/legacy_workspace/candidate_data.json"
e1_b = open(e1_path, "rb").read()
led_path = "teams/team-a/runs/20260924-06/c14-residual-ledger/ledger.json"
led_b = open(led_path, "rb").read()
t12_path = "teams/team-a/runs/20260923-03/c13-residual-2/claim_c13r2_t12rc.json"
t12_b = open(t12_path, "rb").read()
pins = {
    f"{MASTER}:control/claims.json": sha(claims_b),
    f"{MASTER}:research/master/status-review-20260924-r10/inputs/zb-spec.json": sha(zb_b),
    "49d4f23:teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json": sha(e1v_b),
    e1_path: sha(e1_b), led_path: sha(led_b), t12_path: sha(t12_b),
}
need(pins[led_path].startswith("627ee0d1"), "frozen ledger hash")

ACC = ["CM9", "H16-R3", "F15", "H16W105", "C14-FOUND", "C14-O20-POINT", "C14-SI20-FULL", "EXT461", "WP147",
       "RC1", "S2"]
CAND = ["RDZB", "MOM", "ER6", "GRID-DEFICIT", "RP3", "RP4", "MP6", "MP7"]
status = {i: claims[i]["status"] for i in ACC + CAND}
for i in ACC:
    need(status[i] == "accepted-master-audited", f"accepted status {i}")
for i in CAND:
    need(status[i] != "accepted-master-audited", f"candidate status {i}")
need(json.loads(claims_b)["global_lower_bound"] == "461300/99853", "global lower bound")
need(json.loads(t12_b)["status"] == "candidate", "T12 candidate")

# ---------------------------------------------------------------- 3. RDZB orthants per class k
orth = zb["orthants"]
need(len(orth) == 60, "60 orthants")


def eff_gen(o, k):
    """Effective generator (degrees, length k) of orthant o restricted to class k, or None if disjoint."""
    g = [F(x) for x in o["gen"]]
    n = len(g)
    if o["tail"] == "1/64rad":
        if k > n:
            return None
        return g[:k]
    tail = F(o["tail"])
    return (g + [tail] * max(0, k - n))[:k]


def maximal(gens):
    gens = sorted(set(tuple(x) for x in gens), reverse=True)
    out = []
    for g in gens:
        if not any(all(a <= b for a, b in zip(g, h)) and g != h for h in gens):
            out.append(g)
    return out


rdzb = {}
for k in range(18):
    gens = [eff_gen(o, k) for o in orth]
    app = [g for g in gens if g is not None]
    for g in app:
        need(all(g[i] >= g[i + 1] for i in range(len(g) - 1)), "generator sorted")
    mx = maximal(app) if k > 0 else [()]
    beyond = None
    if k >= 3:
        # orthant \ accepted-rank-excluded set is nonempty iff e1 > t1, e2 > t2, e3 > t3 (take tau = e)
        beyond = all(g[0] > F(903, 100) and g[1] > F(580, 100) and g[2] > F(295, 100) for g in mx)
        need(beyond, f"RDZB beyond accepted k={k}")
    rdzb[k] = {"n_orthants_meeting_class": len(app),
               "maximal_generators_deg": [[str(x) for x in g] for g in mx],
               "each_maximal_meets_accepted_complement": beyond}

T12 = tuple([F(12)] * 4)
rdzb4_in_t12 = [g for g in maximal([eff_gen(o, 4) for o in orth if eff_gen(o, 4)])
                if all(a <= b for a, b in zip(g, T12))]
rdzb4_not_in_t12 = [g for g in maximal([eff_gen(o, 4) for o in orth if eff_gen(o, 4)])
                    if not all(a <= b for a, b in zip(g, T12))]


# ---------------------------------------------------------------- 4. controls E1 (at U) and E1V (at V)
def control(squares, label):
    rs = []
    for s in squares:
        c, n = abs(F(s["cos"])), abs(F(s["sin"]))
        rs.append(min(c, n) / max(c, n))
    exc = [exceptional(r) for r in rs]
    need(0 not in exc, f"{label} eps undecided")
    k = sum(1 for e in exc if e == 1)
    tilted = sorted([i for i, e in enumerate(exc) if e == 1])
    srt = sorted(rs, reverse=True)
    w1 = sum(1 for r in rs if wider(r, A1))
    w2 = sum(1 for r in rs if wider(r, A2))
    w3 = sum(1 for r in rs if wider(r, A3))
    need(k == 7 and w1 >= 1 and w2 >= 2 and w3 >= 3, f"{label} rank/k consistency")
    # RDZB: profile inside orthant o (class k) iff tau_(i) <= e_i for all i <= k.
    inside = []
    for idx, o in enumerate(orth):
        g = eff_gen(o, k)
        if g is None:
            continue
        cmps = [cmp_deg(srt[i], g[i]) for i in range(k)]
        if any(c == 1 for c in cmps):
            continue            # some tau_(i) > e_i: outside
        if all(c == -1 for c in cmps):
            inside.append(idx)  # certified inside -> would contradict RDZB
        else:
            inside.append(("undecided", idx))
    need(not inside, f"{label} RDZB containment {inside}")
    # ER6 obstacles: min(|c|,|s|) - 1/128 > tan(eps) => every frame within 1/128 is exceptional
    mins = {}
    for i, s in enumerate(squares):
        c, n = abs(F(s["cos"])), abs(F(s["sin"]))
        mins[i] = min(c, n)
    er6_ok = all(mins[i] - F(1, 128) > TAN_EPS[1] for i in tilted)
    deg_display = [round(float(__import__("math").degrees(__import__("math").atan(float(r)))), 3) for r in srt[:8]]
    return {"k": k, "tilted_labels": tilted, "n_width_gt_2289/2000": w1, "n_width_gt_5479/5000": w2,
            "n_width_gt_21/20": w3, "rdzb_orthants_containing": inside,
            "tilted_frames_stay_exceptional_under_1/128": er6_ok,
            "sorted_tilts_deg_FLOAT_DISPLAY_ONLY": deg_display}


e1 = json.loads(e1_b)
e1v = json.loads(e1v_b)
ctl = {"E1_at_U": control(e1["squares"], "E1"), "E1V_at_V": control(e1v["squares"], "E1V")}
need(ctl["E1V_at_V"]["tilted_labels"] == [0, 3, 4, 5, 7, 8, 13], "E1V tilted labels = ER6 S")
need(ctl["E1V_at_V"]["tilted_frames_stay_exceptional_under_1/128"], "ER6 obstacles exceptional")
need(F(e1v["L"]) == V, "E1V at V")
need(LB < F(e1["L"]) < V, "E1 L in (LB, V)")

# ---------------------------------------------------------------- 5. k = 3 residual from the frozen ledger
led = json.loads(led_b)
res = {}
for ob in led["orbits"]:
    L2 = ob["levels"]["L2"]
    if not L2["closed"]:
        res[f"{ob['family']} si {ob['si']}"] = {"open_multisets": L2["open_multisets"],
                                               "open_sign_classes": L2["open_sign_classes"]}
need(res == {"constant si 12": {"open_multisets": 28, "open_sign_classes": 137},
             "constant si 20": {"open_multisets": 72, "open_sign_classes": 540},
             "moving si 4": {"open_multisets": 2, "open_sign_classes": 7},
             "moving si 138": {"open_multisets": 11, "open_sign_classes": 67}}, f"ledger L2 residual {res}")
tot = led["totals"]["L2"]
cut3_dir = "teams/team-a/runs/20260924-07/c14-cut3"
cut3_done = any(os.path.exists(os.path.join(cut3_dir, f)) for f in ("RESULT.md", "RESULT.json"))
cut3_rep = open(os.path.join(cut3_dir, "REPORT.md"), "rb").read() if os.path.exists(
    os.path.join(cut3_dir, "REPORT.md")) else b""

out = {
    "version": "GM-v1",
    "addendum_to": led_path,
    "note": "Bookkeeping map at L <= V. Accepted and proposed items are listed separately and never added. "
            "Bounds 461300/99853 < s_17 <= U unchanged. No percentage.",
    "pins_sha256": pins,
    "claim_status_at_d17ef22": status,
    "thresholds": thr,
    "rdzb_by_class": {str(k): v for k, v in rdzb.items()},
    "t12rc_class4": {"generator_deg": ["12"] * 4, "status": "candidate TEAM-A-R04-C13R2-T12RC (non-author audit SOUND)",
                     "rdzb_class4_maximal_inside_T12": [[str(x) for x in g] for g in rdzb4_in_t12],
                     "rdzb_class4_maximal_not_inside_T12": [[str(x) for x in g] for g in rdzb4_not_in_t12]},
    "c14_L2_residual_producer_counts": res,
    "c14_L2_totals": {k: tot[k] for k in ("closed_constant", "closed_moving")},
    "c14_cut3": {"result_delivered": cut3_done, "report_sha256": sha(cut3_rep) if cut3_rep else None},
    "controls": ctl,
    "problems": problems,
}
with open(os.path.join(HERE, "global_map.json"), "w") as fh:
    json.dump(out, fh, indent=1, sort_keys=True)
    fh.write("\n")
print("thresholds:", {k: v["deg_open_enclosure"] for k, v in thr.items() if isinstance(v, dict) and "width" in v}, thr["half_angle_cuts"]["r1_CM9"])
for k in range(18):
    print(f"k={k:2d} RDZB orthants meeting class: {rdzb[k]['n_orthants_meeting_class']:2d}  maximal: "
          + " ".join("[" + ",".join(g) + "]" for g in rdzb[k]["maximal_generators_deg"]))
print("T12 class4: RDZB maximal inside T12:", len(rdzb4_in_t12), " not inside:",
      [[str(x) for x in g] for g in rdzb4_not_in_t12])
for n, c in ctl.items():
    print(n, {x: c[x] for x in c if x != "sorted_tilts_deg_FLOAT_DISPLAY_ONLY"}, "display deg:",
          c["sorted_tilts_deg_FLOAT_DISPLAY_ONLY"])
print("C14 L2 residual:", res, "| cut3 delivered:", cut3_done)
print("problems:", problems)
print("GLOBAL MAP BUILD PASS" if not problems else "GLOBAL MAP BUILD FAIL")
