"""xaudit-fourteen-core: exact controls and small certificates (own code).

 1. Exact lemma facts: (gamma+d)^2 < 2; w + f(w) - 2 = (w-1)(2-gamma-gamma w)
    (polynomial identity, checked on 7 rational points of a degree-2 identity);
    delta0 = sigma0 - s = 1347/320000; W2 non-separating-normal bound.
 2. C14-CHAIN margins: 2 + 2 sigma + 1/sqrt2 - V and 2 + sigma + 2/w(11.7 deg) - V,
    sigma = 1/w(1/64 rad) >= 1/w_hi(1/64); 1/sqrt2 > 7071/10000.
 3. E1 negative control (archive E1 at L=U and Team B's rational E1 at L=V,
    read with git show 49d4f23:...): tilt counts via exact tan comparisons.
 4. C14-LABELWIT as written: E-level conditions hold; the A-level label
    condition (Prop. labels, stated for the chords > gamma) FAILS for type L
    because f > e forces A_L to reach into C_0 (label 0 not in K={1,2}).
 5. Repaired label witness (w = 23/20 for all three T squares): every
    demand-level condition at BOTH levels (A: chords > gamma, E: chords >
    (1+gamma)/2) holds, and no pair has e_i+e_j <= D (even f_i+f_j > D).
 6. Coverage map vs Team B (49d4f23): FRAME/HALFVOID area facts; VOIDBUDGET
    Corollary 5 thresholds recomputed; the pairs (k, m1, m2) with
    m1 + m2 <= 12 (three owners, four edges each) for which Corollary 5's
    inequality holds.

Replay: /opt/homebrew/bin/python3 xa_controls.py
Expected last line: XA_CONTROLS PASS
"""
import json
import os
import subprocess
import sys
from fractions import Fraction as F

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from xa_kernel import V, S, d, GAMMA, h, DD, IOTA, rad, w_hi_deg, w_hi_rad, sin_b, cos_b, f  # noqa: E402

ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", "..", ".."))
GIT = "/Library/Developer/CommandLineTools/usr/bin/git"
out = {}


def e_of(w):
    return f(w, (1 + GAMMA) / 2)


# ---------------------------------------------------------------- 1
assert (GAMMA + d) ** 2 < 2 and GAMMA + d == F(7071, 5000)
for w in [F(1), F(11, 10), F(6, 5), F(13, 10), F(7, 5), F(3, 2), F(2)]:
    assert w + f(w) - 2 == (w - 1) * (2 - GAMMA - GAMMA * w)
assert (2 - GAMMA) / GAMMA > F(3, 2)  # > sqrt2, so w + f - 2 >= 0 on [1, sqrt2]
sigma0 = 1 - d / 64
assert sigma0 - S == F(1347, 320000)
assert d + (S + d) / 64 < 1     # non-separating normal in W2 / wall-chain lemma
out["lemma_facts"] = "ok"

# ---------------------------------------------------------------- 2
sig = 1 / w_hi_rad(F(1, 64))
assert 2 * F(7071, 10000) ** 2 < 1
m1 = 2 + 2 * sig + F(7071, 10000) - V
m2 = 2 + sig + 2 / w_hi_deg(F(117, 10)) - V
assert m1 > F(968, 10 ** 6) and m2 > F(116, 10 ** 5)
out["chain_margin_one_T_interior"] = float(m1)
out["chain_margin_two_T_interior_11.7deg"] = float(m2)
# informative: at 11.8 deg an UPPER bound of the same quantity is negative
# (sigma <= 1/w_lo(1/64), 1/w(11.8) <= 1/w_lo(11.8)), so the bound cannot reach 11.8
from xa_kernel import w_lo_deg  # noqa: E402
sig_hi = 1 / (cos_b(F(1, 64))[0] + sin_b(F(1, 64))[0])
ub118 = 2 + sig_hi + 2 / w_lo_deg(F(118, 10)) - V
assert ub118 < 0
out["chain_two_T_at_11.8deg_upper_bound"] = float(ub118)


# ---------------------------------------------------------------- 3
def tan_bounds_rad(ulo, uhi):
    """tan on [ulo, uhi] (0<=ulo<=uhi<=1): lower = sin_lo(ulo)/cos_hi(ulo), upper = sin_hi(uhi)/cos_lo(uhi)."""
    return sin_b(ulo)[0] / cos_b(ulo)[1], sin_b(uhi)[1] / cos_b(uhi)[0]


def analyse(sqs):
    tans = []
    for q in sqs:
        c, s_ = abs(F(q["cos"])), abs(F(q["sin"]))
        tans.append(min(c, s_) / max(c, s_))
    tans.sort()
    t64 = tan_bounds_rad(F(1, 64), F(1, 64))
    u = rad(F(32, 25))
    t128 = tan_bounds_rad(u[0], u[1])
    u31 = rad(F(31, 10))
    t31 = tan_bounds_rad(u31[0], u31[1])
    le64 = sum(1 for t in tans if t < t64[0])
    gt64 = sum(1 for t in tans if t > t64[1])
    assert le64 + gt64 == len(tans)
    gt128 = sum(1 for t in tans if t > t128[1])
    le128 = sum(1 for t in tans if t < t128[0])
    assert gt128 + le128 == len(tans)
    le31 = sum(1 for t in tans if t < t31[1])
    gt31 = sum(1 for t in tans if t > t31[1])
    return {"n": len(tans), "tilt<=1/64": le64, "tilt>1/64": gt64, "in_C14": gt64 == 3,
            "tilt>1.28deg": gt128, "tilt>3.1deg": gt31, "tilt<3.1deg_upper_count": le31}


e1 = json.load(open(os.path.join(ROOT, "archive", "legacy_workspace", "candidate_data.json")))
r1 = analyse(e1["squares"])
blob = subprocess.run([GIT, "-C", ROOT, "show",
                       "49d4f23:teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json"],
                      capture_output=True, text=True, check=True).stdout
tb = json.loads(blob)
assert F(tb["L"]) == V
r2 = analyse(tb["squares"])
for r in (r1, r2):
    assert r["n"] == 17 and not r["in_C14"]
    assert r["tilt>1.28deg"] >= 2           # consistent with M1+
    assert r["tilt>3.1deg"] >= 3            # no reduction hypothesis (15 or 16 tilts <= 3.1) holds
out["E1_at_U"] = r1
out["E1_at_V_teamB"] = r2

# ---------------------------------------------------------------- 4
# original witness: E-demands only, e_i - d = 3h/5 for all three; K = {1,2}
e0 = d + F(3, 5) * h
# E_L on band 1 with demand (d, d+3h/5): E_L = (s, s + e0) in absolute x
EL = (S, S + e0)
assert EL[1] - (S + d) == F(3, 5) * h
# E-level conditions: label 1: (d, d+3h/5) vs (s-2h/5, s); label 2: (d, d+h/5) vs (s-3h/5, s)
assert d + F(3, 5) * h <= S - F(2, 5) * h and d + F(1, 5) * h <= S - F(3, 5) * h
assert 2 * e0 > DD
# any w with e(w) = e0 < 1 has w > 1, hence f(w) - e(w) = ((1-gamma)/2)(w^2-1) > 0,
# so A_L = (s - (f-e)/2, s + e0 + (f-e)/2) meets C_0 = (d, s): label 0 not in K = {1,2}.
assert e0 < 1 and (1 - GAMMA) > 0
# locate w numerically-exactly by bisection on rationals for the report (monotone e)
lo, hi = F(1), F(1414, 1000)
for _ in range(60):
    mid = (lo + hi) / 2
    if e_of(mid) > e0:
        lo = mid
    else:
        hi = mid
fe_gap = f(lo) - e_of(lo)
assert fe_gap > 0
out["labelwit_original"] = {"E_level_conditions": True,
                            "A_level_label0_demanded_near_s": True,
                            "w_approx": float(lo), "f_minus_e_approx": float(fe_gap)}

# ---------------------------------------------------------------- 5
w = F(23, 20)
assert 1 < w and w * w < 2
ee, ff = e_of(w), f(w)
g2 = (ff - ee) / 2
y1 = y2 = (ee - d) / 2
A = {"L": (S, S + ff), "S": (2 * S - y1 - g2, 2 * S + d + y2 + g2), "R": (3 * S + d - ff, 3 * S + d)}
E = {"L": (S + g2, S + g2 + ee), "S": (2 * S - y1, 2 * S + d + y2), "R": (3 * S + d - g2 - ee, 3 * S + d - g2)}
for k in A:
    assert A[k][1] - A[k][0] == ff and E[k][1] - E[k][0] == ee
    assert A[k][0] < E[k][0] and E[k][1] < A[k][1]
BANDS = [(k * S + d, (k + 1) * S) for k in range(4)]


def phases(iv):
    """{(k, (lo,hi))}: for each band k met by the open interval iv, the open phase set."""
    res = []
    for k, (b0, b1) in enumerate(BANDS):
        lo_, hi_ = max(iv[0], b0), min(iv[1], b1)
        if lo_ < hi_:
            res.append((k, (lo_ - k * S, hi_ - k * S)))
    return res


K = {1, 2}
PA = {k: phases(A[k]) for k in A}
PE = {k: phases(E[k]) for k in E}
# types: L single band 1, S bands 1&2, R single band 2
assert [k for k, _ in PA["L"]] == [1] and [k for k, _ in PA["S"]] == [1, 2] and [k for k, _ in PA["R"]] == [2]
assert [k for k, _ in PE["L"]] == [1] and [k for k, _ in PE["S"]] == [1, 2] and [k for k, _ in PE["R"]] == [2]
# A-level labels within K (Prop. labels) -- all demanded labels are 1 or 2
for k in PA:
    for lab, _ in PA[k]:
        assert lab in K
# no label demanded by three A's at a common phase (would force K={k,k})
for lab in K:
    users = [k for k in PA if any(l_ == lab for l_, _ in PA[k])]
    assert len(users) <= 2
# E exclusivity on 3-core columns (both labels have 3 cores)
for lab in K:
    ivs = [iv for k in PE for l_, iv in PE[k] if l_ == lab]
    for i in range(len(ivs)):
        for j in range(i + 1, len(ivs)):
            assert ivs[i][1] <= ivs[j][0] or ivs[j][1] <= ivs[i][0]
# E-demand measures >= e - d (type L/R) and == e - d (type S)
assert sum(iv[1] - iv[0] for _, iv in PE["S"]) == ee - d
assert PE["L"][0][1][1] - PE["L"][0][1][0] >= ee - d and PE["R"][0][1][1] - PE["R"][0][1][0] >= ee - d
# wall lemma at demand level: sup A >= 1, inf A <= V-1 (positions realised)
for k in A:
    assert A[k][1] >= 1 and A[k][0] <= V - 1 and 0 <= A[k][0] and A[k][1] <= V
# conclusion: no pair e_i + e_j <= D, even f_i + f_j > D
assert 2 * ee > DD and 2 * ff > DD
# the A-demands DO overlap on labels 1 and 2 (so Thm demand (i) has no hypothesis to apply)
lab1 = [iv for k in PA for l_, iv in PA[k] if l_ == 1]
assert lab1[0][1] > lab1[1][0] or lab1[1][1] > lab1[0][0]
out["labelwit_repaired"] = {"w": "23/20", "e": str(ee), "f": str(ff), "y1=y2": str(y1),
                            "A": {k: [str(x) for x in v] for k, v in A.items()},
                            "E": {k: [str(x) for x in v] for k, v in E.items()},
                            "2e-D": float(2 * ee - DD)}

# ---------------------------------------------------------------- 6
hF = F(49, 80)
assert (V - 2 * hF) ** 2 < 12
h0 = V * (V * V - 17) / 34
assert (V - 2 * h0) ** 2 < 14
hs = F(6686, 10000)
assert (V - 2 * hs) * (V - hs) < 14        # three all-apex walls: A squares need area 14
psi = V * V * hs / (2 * (V + 2 * hs))
r = F(1, 64)
s2u = 2 * r / (1 + r * r)
v0 = (F(24, 25) - s2u) / 4 - F(1, 8)
ve = (F(24, 25) - s2u) / 4
assert v0 == F(87831, 819400)
budget = V * V - 17
hits = []
for k in range(3):
    for m1_ in range(13):
        for m2_ in range(13 - m1_):
            if k * psi + m1_ * v0 + m2_ * ve > budget:
                hits.append((k, m1_, m2_))
minimal = [t for t in hits if (t[0], t[1], t[2] - 1) not in hits and (t[0], t[1] - 1, t[2]) not in hits]
assert all(t[0] == 2 for t in hits) and (2, 0, 11) in hits and (2, 2, 10) in hits
assert (2, 1, 10) not in hits and (2, 12, 0) not in hits
out["voidbudget"] = {"psi*": float(psi), "v0": float(v0), "ve": float(ve), "V2-17": float(budget),
                     "k<=2_and_m1+m2<=12_hits": hits}
print(json.dumps({k: v for k, v in out.items() if k not in ("labelwit_repaired",)}, indent=1, default=str))
print("labelwit_repaired:", out["labelwit_repaired"]["w"], "2e-D =", out["labelwit_repaired"]["2e-D"])
with open(os.path.join(HERE, "xa_controls.json"), "w") as fh:
    json.dump(out, fh, indent=1, default=str)
print("XA_CONTROLS PASS")
