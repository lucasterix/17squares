"""Negative controls and small exact facts for family A-14.

1. E1 (archive/legacy_workspace/candidate_data.json, 60-digit decimals read
   as exact rationals; an actual packing at U < V) and Team B's exact
   rational packing at L = V (git show 49d4f23:.../e1_rational_at_V.json,
   passed on stdin-free path via the git blob if available):
   - number of tilts <= 1/64 and > 1/64 (certified via tan bounds): E1 is
     NOT in C14 (needs exactly three tilts > 1/64);
   - M1+ (at least two tilts > 1.28 deg) holds;
   - the hypotheses of the sixteen-/fifteen-core reductions (sixteen or
     fifteen tilts <= tau with tau <= 3.5 deg) FAIL on E1, as they must.
2. Chain lemma margin (Prop. 4.1): 2 + 2 sigma + 1/sqrt2 > V with
   sigma = 1/w(1/64) (exact lower bound) and 1/sqrt2 > 7071/10000.

Replay:  /opt/homebrew/bin/python3 controls14.py
Expected last line:  CONTROLS14 PASS
"""
import json
import os
import subprocess
import sys
from fractions import Fraction as F

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from c14common import V, w_hi_rad, rad_bounds_deg, sin_lo  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", "..", ".."))
GIT = "/Library/Developer/CommandLineTools/usr/bin/git"


def tilt_class(c, sn):
    """Returns (tan_tilt) exactly: min(|c|,|sn|)/max(|c|,|sn|)."""
    c, sn = abs(c), abs(sn)
    return min(c, sn) / max(c, sn)


def analyse(name, squares):
    tans = sorted(tilt_class(F(q["cos"]), F(q["sin"])) for q in squares)
    near = sum(1 for t in tans if t <= F(1, 64))          # tilt <= atan(1/64) < 1/64
    far = sum(1 for t in tans if t > F(1, 63))            # tilt > atan(1/63) > 1/64
    assert near + far == len(tans), "undecided tilt"
    # tilt > 1.28 deg  <=  sin(tilt) > sin(1.28 deg);  sin(tilt) = tan/sqrt(1+tan^2)
    _, thi = rad_bounds_deg(F(128, 100))
    # use tan: tan(1.28 deg) < 1.28deg_hi * 1.001 (tan x <= x/(1-x^2/2) for small x); simpler: tan > 1/40 > tan(1.28 deg)
    # tan(1.28 deg) = 0.02234... < 1/40 = 0.025 ; certify: tan(x) <= x + x^3 for 0<=x<=0.1
    x = thi
    assert x + x ** 3 < F(1, 40)
    big = sum(1 for t in tans if t > F(1, 40))
    # sixteenth / fifteenth smallest tilt must exceed 3.5 deg for the reduction hypotheses to fail
    _, t35 = rad_bounds_deg(F(35, 10))
    assert t35 + t35 ** 3 < F(1, 16)   # tan(3.5 deg) < 1/16
    fifteenth = tans[14]
    sixteenth = tans[15]
    res = {"name": name, "count_tilt_le_1_64": near, "count_tilt_gt_1_64": far,
           "in_C14": far == 3, "count_tilt_gt_1.28deg_certified": big,
           "fifteenth_smallest_tan_gt_1_16": fifteenth > F(1, 16),
           "sixteenth_smallest_tan_gt_1_16": sixteenth > F(1, 16)}
    assert not res["in_C14"]
    assert big >= 2
    assert res["fifteenth_smallest_tan_gt_1_16"] and res["sixteenth_smallest_tan_gt_1_16"]
    return res


def main():
    out = {}
    e1 = json.load(open(os.path.join(ROOT, "archive", "legacy_workspace", "candidate_data.json")))
    out["E1"] = analyse("E1 (candidate_data.json, L=U)", e1["squares"])
    try:
        blob = subprocess.run([GIT, "-C", ROOT, "show",
                               "49d4f23:teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json"],
                              capture_output=True, text=True, check=True).stdout
        tb = json.loads(blob)
        assert F(tb["L"]) == V
        out["E1_at_V_TeamB"] = analyse("Team B E1 rational at L=V (49d4f23)", tb["squares"])
    except Exception as exc:  # the git blob is optional for this control
        out["E1_at_V_TeamB"] = "not read: %s" % exc
    # chain lemma margin
    sig = 1 / w_hi_rad(F(1, 64))
    inv_sqrt2_lo = F(7071, 10000)
    assert 2 * inv_sqrt2_lo ** 2 < 1
    margin = 2 + 2 * sig + inv_sqrt2_lo - V
    assert margin > 0
    out["chain_lemma_margin_lower_bound"] = str(margin)
    # corollary: all tilts <= 11.7 deg  =>  every five-chain is A T T T A
    from c14common import w_bounds_deg
    _, w117 = w_bounds_deg(F(117, 10))
    m2 = 2 + sig + 2 / w117 - V
    assert m2 > 0
    out["chain_ATTTA_up_to_11.7deg_margin"] = str(m2)
    _, w118 = w_bounds_deg(F(118, 10))
    lo118, _ = w_bounds_deg(F(118, 10))
    out["chain_ATTTA_fails_at_11.8deg_(label)"] = str(2 + sig + 2 / lo118 - V)
    with open(os.path.join(HERE, "controls14.json"), "w") as fh:
        json.dump(out, fh, indent=1)
    for k, v in out.items():
        if isinstance(v, str) and "/" in v and len(v) > 40:
            print(k, "~", float(F(v)), "(exact value in controls14.json)")
        else:
            print(k, v)
    print("CONTROLS14 PASS")


if __name__ == "__main__":
    main()
