#!/usr/bin/env python3
"""Independent non-author check of GM-v1 (global-map, run 20260924-08).

Written from scratch by worker global-map-check; does NOT import or execute the
producer's global_map_build.py.  Exact arithmetic (fractions.Fraction) for every
assertion; floats appear only in labelled display lines.

Replay (from the worktree root):
  /opt/homebrew/bin/python3 teams/team-a/runs/20260924-08/global-map-check/gm_check.py
Expected last line: GM-CHECK PASS
"""
import hashlib, json, subprocess, sys
from fractions import Fraction as F

GIT = "/Library/Developer/CommandLineTools/usr/bin/git"
GM = "teams/team-a/runs/20260924-08/global-map/"
OK = []


def check(cond, msg):
    if not cond:
        print("FAIL:", msg)
        sys.exit(1)
    OK.append(msg)


def gshow(ref):
    return subprocess.run([GIT, "show", ref], capture_output=True, check=True).stdout


def sha(b):
    return hashlib.sha256(b).hexdigest()


# ---------------------------------------------------------------- pins
claims_raw = gshow("d17ef22:control/claims.json")
zb_raw = gshow("d17ef22:research/master/status-review-20260924-r10/inputs/zb-spec.json")
e1v_raw = gshow("49d4f23:teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json")
e1_raw = open("archive/legacy_workspace/candidate_data.json", "rb").read()
ledger_raw = open("teams/team-a/runs/20260924-06/c14-residual-ledger/ledger.json", "rb").read()
gmj = json.load(open(GM + "global_map.json"))
pins = gmj["pins_sha256"]
for key, raw in [("d17ef22:control/claims.json", claims_raw),
                 ("archive/legacy_workspace/candidate_data.json", e1_raw)]:
    check(pins.get(key) == sha(raw), "pin " + key)
check(sha(ledger_raw).startswith("627ee0d1"), "frozen ledger sha256 627ee0d1")
check(any(v == sha(zb_raw) for v in pins.values()), "zb-spec pin")
check(any(v == sha(e1v_raw) for v in pins.values()), "E1V pin")

# ---------------------------------------------------------------- registry status
reg = {c["id"]: c["status"] for c in json.loads(claims_raw)["claims"]}
ACC = "accepted-master-audited"
for cid in ["CM9", "H16-R3", "F15", "H16W105", "C14-FOUND", "C14-O20-POINT",
            "C14-SI20-FULL", "EXT461", "WP147", "RC1", "S2"]:
    check(reg.get(cid) == ACC, "accepted at d17ef22: " + cid)
for cid in ["RDZB", "MOM", "ER6"]:
    check(reg.get(cid) == "candidate-master-integration-pending", "candidate at d17ef22: " + cid)
for cid in ["T12-RC", "TEAM-A-R04-C13R2-T12RC", "C14-TOK", "C14X"]:
    check(cid not in reg, "not in d17ef22 registry: " + cid)
check(reg.get("GRID-DEFICIT") == "master-proof-audit-pending", "GRID-DEFICIT pending")
for cid, st in gmj["claim_status_at_d17ef22"].items():
    check(reg.get(cid) == st, "GM json status matches registry: " + cid)

# ---------------------------------------------------------------- rigorous pi, cos, sin
def atan_inv(n, terms):
    # atan(1/n) = sum (-1)^j / ((2j+1) n^(2j+1)); alternating, decreasing
    s = F(0)
    for j in range(terms):
        s += F((-1) ** j, (2 * j + 1) * n ** (2 * j + 1))
    nxt = F(1, (2 * terms + 1) * n ** (2 * terms + 1))
    return (s, s + nxt) if terms % 2 == 0 else (s - nxt, s)


a5 = atan_inv(5, 30)
a239 = atan_inv(239, 12)
PI_LO = 16 * a5[0] - 4 * a239[1]
PI_HI = 16 * a5[1] - 4 * a239[0]
check(PI_LO < PI_HI and PI_HI - PI_LO < F(1, 10 ** 30), "pi enclosure")


def sin_cos_bounds(x):
    """0 <= x <= 1: rigorous lower/upper bounds on sin x and cos x (alternating Taylor)."""
    N = 20
    s = F(0); c = F(0)
    for j in range(N):
        s += F((-1) ** j) * x ** (2 * j + 1) / fact(2 * j + 1)
        c += F((-1) ** j) * x ** (2 * j) / fact(2 * j)
    rs = x ** (2 * N + 1) / fact(2 * N + 1)
    rc = x ** (2 * N) / fact(2 * N)
    return (s - rs, s + rs), (c - rc, c + rc)


def fact(n):
    r = 1
    for i in range(2, n + 1):
        r *= i
    return r


def w_bounds_deg(d):
    """Rigorous bounds of w(d deg) = cos + sin, 0 <= d <= 45."""
    lo_x = F(d) * PI_LO / 180
    hi_x = F(d) * PI_HI / 180
    # w increasing on [0, pi/4]
    (slo, _), (clo, _) = sin_cos_bounds(lo_x)
    (_, shi), (_, chi) = sin_cos_bounds(hi_x)
    return slo + clo, shi + chi


def w_half(m):
    return (1 + 2 * m - m * m) / (1 + m * m)


# t_a enclosures claimed by GM: t_{2289/2000} in (9.02, 9.03), t_{5479/5000} in (5.79, 5.80),
# t_{21/20} in (2.94, 2.95) degrees.  t_a in (lo, hi) iff w(lo) < a < w(hi).
for a, lo, hi in [(F(2289, 2000), F(902, 100), F(903, 100)),
                  (F(5479, 5000), F(579, 100), F(580, 100)),
                  (F(21, 20), F(294, 100), F(295, 100))]:
    wl = w_bounds_deg(lo); wh = w_bounds_deg(hi)
    check(wl[1] < a < wh[0], "t_%s in (%s, %s) deg" % (a, lo, hi))
check(w_bounds_deg(9)[1] < F(2289, 2000), "t_{2289/2000} > 9 deg (CM9 wording)")
check(w_bounds_deg(F(29415, 10000))[1] < F(21, 20), "t_{21/20} > 2.9415 deg (H16W105 wording)")
# eps = 1/64 rad: w(eps) <= cos eps + sin eps <= 1 + eps < 21/20 -> t_{21/20} > eps
check(1 + F(1, 64) < F(21, 20), "w(eps) <= 1+eps < 21/20")
# eps in degrees < 0.9 deg: 1/64 * 180 / pi < 0.9 iff 180 < 0.9*64*pi
check(180 < F(9, 10) * 64 * PI_LO, "eps < 0.9 deg < every RDZB entry and t-thresholds")

# half-angle floors: r = floor of w^{-1}(a) on the dyadic grid
for a, num, den, name in [(F(2289, 2000), 339002070, 2 ** 32, "r1"),
                          (F(5479, 5000), 54310919, 2 ** 30, "r2"),
                          (F(21, 20), 110276394, 2 ** 32, "r3")]:
    r = F(num, den)
    check(w_half(r) < a <= w_half(r + F(1, den)), name + " dyadic floor: w(r) < a <= w(r+ulp)")
# w_half increasing on [0, tan(pi/8)]: derivative numerator 2(1 - 2m - m^2) > 0 for m < sqrt2-1
check(F(339002071, 2 ** 32) < F(4142, 10000), "r1 below tan(pi/8)")

# ---------------------------------------------------------------- RDZB class reduction
zb = json.loads(zb_raw)
orth = zb["orthants"]
check(len(orth) == 60, "60 orthants")


def class_gen(o, k):
    g = [F(x) for x in o["gen"]]
    n = len(g)
    if o["tail"] == "1/64rad":
        if k > n:
            return None  # needs tau_(k) > eps but tau_(n+1) <= eps
        return tuple(g[:k])
    t = F(o["tail"])
    return tuple(g[:k]) if k <= n else tuple(g + [t] * (k - n))


def dominated(a, b):
    return a != b and all(x <= y for x, y in zip(a, b))


mine = {}
for k in range(3, 18):
    gens = {class_gen(o, k) for o in orth}
    gens.discard(None)
    for g in gens:
        check(all(g[i] >= g[i + 1] for i in range(len(g) - 1)), "sorted generator k=%d" % k)
    maxi = sorted(g for g in gens if not any(dominated(g, h) for h in gens))
    mine[k] = maxi
counts = {k: len(v) for k, v in mine.items()}
check([counts[k] for k in range(3, 10)] == [9, 8, 8, 7, 5, 5, 3], "maximal generator counts k=3..9")
for k in range(10, 18):
    exp = sorted([tuple([F(21, 2)] + [F(9)] * (k - 1)),
                  tuple([F(99, 10)] + [F(19, 2)] * (k - 1)),
                  tuple([F(39, 4)] * 2 + [F(9)] * (k - 2))])
    check(mine[k] == exp, "k=%d generators = the three stated" % k)
# compare with GM json
for k in range(3, 18):
    theirs = sorted(tuple(F(x) for x in g) for g in gmj["rdzb_by_class"][str(k)]["maximal_generators_deg"])
    check(theirs == mine[k], "GM json generators match independent reduction k=%d" % k)
# every generator: e1 > 9.03, e2 > 5.80, e3 > 2.95, all entries > eps (<0.9 deg)
for k in range(3, 18):
    for g in mine[k]:
        check(g[0] > F(903, 100) and g[1] > F(58, 10) and g[2] > F(295, 100) and min(g) >= 9,
              "generator meets RANK as a profile k=%d" % k)
# T12-RC split in k = 4
in12 = [g for g in mine[4] if g[0] <= 12]
out12 = [g for g in mine[4] if g[0] > 12]
check(len(in12) == 3 and len(out12) == 5, "T12 split 3 inside / 5 outside")
check(sorted(out12) == sorted([tuple(F(x) for x in s) for s in
      [("19", "9", "9", "9"), ("18", "19/2", "19/2", "19/2"), ("16", "10", "10", "10"),
       ("13", "13", "19/2", "19/2"), ("25/2", "21/2", "21/2", "21/2")]]), "T12 outside list")
check(max(g[0] for g in mine[7]) == 14, "class-7 generators max e1 = 14")

# ---------------------------------------------------------------- E1 and E1V controls
def frames(raw):
    d = json.loads(raw)
    return [(abs(F(s["cos"])), abs(F(s["sin"]))) for s in d["squares"]], d


# sin(1/64) < 1/64; for unit frame, tilt > eps iff min(|c|,|s|) > sin(eps).
# near-axis squares in both files have sin = 0 exactly (tilt 0 <= eps);
# tilted ones: min component / norm >= 1/2 > 1/64 > sin eps  => tilt > eps.
T30 = None
for name, raw in [("E1", e1_raw), ("E1V", e1v_raw)]:
    fr, d = frames(raw)
    check(len(fr) == 17, name + " 17 squares")
    tilted = []
    for i, (c, s) in enumerate(fr):
        mn, mx = min(c, s), max(c, s)
        nrm2 = c * c + s * s
        if mn == 0:
            continue
        check(4 * mn * mn >= nrm2, name + " tilted square %d has min component >= norm/2 (tilt >= 30 deg)" % i)
        # width vs 2289/2000 (scale-invariant): (c+s)^2 > a^2 (c^2+s^2)
        check((c + s) ** 2 > F(2289, 2000) ** 2 * nrm2, name + " width > 2289/2000 sq %d" % i)
        tilted.append(i)
    check(tilted == [0, 3, 4, 5, 7, 8, 13], name + " k = 7, labels 0,3,4,5,7,8,13")
    # tilt >= 30 deg > 21 deg >= every class-7 RDZB e_1 (max 14): outside all 60 orthants
    check(all(g[0] < 30 for g in mine[7]), name + " outside every class-7 RDZB generator")
    # ER6: frames within 1/128 componentwise stay > eps: min component >= 1/2 - 1/128 > 1/64
    for i in tilted:
        c, s = fr[i]
        nrm = None
        check(4 * min(c, s) ** 2 >= c * c + s * s, "ER6 margin sq %d" % i)
    if name == "E1V":
        check(F(d["L"]) == F(11689, 2500), "E1V at L = V")
        # unit frames exactly
        check(all(c * c + s * s == 1 for c, s in fr), "E1V frames exactly unit")
        check(all(min(fr[i]) - F(1, 128) > F(1, 64) for i in tilted), "ER6 obstacle frames stay tilted > eps")
    if name == "E1":
        L = F(d["L"])
        check(F(461300, 99853) < L < F(11689, 2500), "E1 L in (EXT461 bound, V)")

# ---------------------------------------------------------------- C14 ledger counts
led = json.loads(ledger_raw)
check(led["totals"]["L2"]["closed_constant"] == 19 and led["totals"]["L2"]["closed_moving"] == 188,
      "L2 closed 19 constant / 188 moving")
fam = {}
for o in led["orbits"]:
    fam[o["family"]] = fam.get(o["family"], 0) + 1
check(fam == {"constant": 21, "moving": 190}, "21 constant + 190 moving orbits")
openL2 = sorted((o["family"], o["si"], o["levels"]["L2"]["open_multisets"], o["levels"]["L2"]["open_sign_classes"])
                for o in led["orbits"] if not o["levels"]["L2"]["closed"])
check(openL2 == [("constant", 12, 28, 137), ("constant", 20, 72, 540),
                 ("moving", 4, 2, 7), ("moving", 138, 11, 67)], "L2 open orbits and counts")

# ---------------------------------------------------------------- no percentages
md = open(GM + "GLOBAL_MAP.md").read().replace("No percentages anywhere.", "")  # the disclaimer itself
check("%" not in md and "percent" not in md.lower(), "no percentage in GLOBAL_MAP.md")
check("%" not in json.dumps(gmj), "no percentage in global_map.json")

print("checks passed:", len(OK))
print("GM-CHECK PASS")
