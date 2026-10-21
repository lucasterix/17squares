#!/usr/bin/env python3
"""adversary-sc1u: negative controls for the scope of TEAM-A-R02-SC1U (exact).

(a) E1 (actual packing at U < V; archive/legacy_workspace/candidate_data.json,
    decimals read as exact rationals) and Team B's exact rational packing at V
    (git show 49d4f23:...e1_rational_at_V.json): count unsigned tilts <= 1/64.
    Criterion: tilt t in [0,pi/4] has sin t = min(|cos|,|sin|) (normalised);
    t <= 1/64 if min <= 1/65 * norm (since sin(1/64) > 1/65), and t > 1/64 if
    min > norm/64 (since sin t <= t).  Anything in between is reported as
    undecided (none occurs).
(b) Relaxation witnesses (run-01 core-row-geometry/cands): exact F = f1 + f2 with
    w = |cos|+|sin| from the exact unit vectors, against D(s) = V - 3 s of the
    witness's own scale.  SC1U speaks only about F > D.
Paths were located by reading sc1-audit's control script (information only);
no code of sc1-audit is imported or run.
"""
import os, sys, json, subprocess
from fractions import Fraction as Fr
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import adv_verify as A

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "..", ".."))
GIT = "/Library/Developer/CommandLineTools/usr/bin/git"


def classify(c, s):
    c, s = abs(c), abs(s)
    m = min(c, s)
    nrm2 = c * c + s * s
    if m * m * 65 * 65 <= nrm2:
        return "near"          # sin t <= 1/65 < sin(1/64)
    if m * m * 64 * 64 > nrm2:
        return "tilted"        # sin t > 1/64 >= sin(1/64)... t > 1/64
    return "undecided"


def count(squares):
    out = {"near": 0, "tilted": 0, "undecided": 0}
    for q in squares:
        out[classify(Fr(q["cos"]), Fr(q["sin"]))] += 1
    return out


def main():
    res = {}
    e1 = json.load(open(os.path.join(ROOT, "archive/legacy_workspace/candidate_data.json")))
    res["E1_at_U"] = {"L": e1["L"][:20], "L_lt_V": Fr(e1["L"]) < A.V, "n": len(e1["squares"]),
                      "counts": count(e1["squares"])}
    raw = subprocess.run([GIT, "-C", ROOT, "show",
                          "49d4f23:teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json"],
                         capture_output=True, check=True).stdout
    tb = json.loads(raw)
    res["TeamB_rational_at_V"] = {"L": tb["L"], "n": len(tb["squares"]), "counts": count(tb["squares"])}
    for key in ("E1_at_U", "TeamB_rational_at_V"):
        c = res[key]["counts"]
        res[key]["in_fifteen_core_class"] = c["near"] >= 15
    cand = os.path.join(ROOT, "teams/team-a/runs/20260922-01/core-row-geometry/cands")
    wit = {}
    for fn, label in (("PAIRW_p.json", "PAIR-WITNESS"), ("N1_nop.json", "N1"),
                      ("ALT_nop.json", "s'-witness"), ("NCORE_r1.json", "NCORE_r1")):
        o = json.load(open(os.path.join(cand, fn)))
        s = Fr(o["scale_s"])
        Dsc = A.V - 3 * s
        F = Fr(0)
        for q in ("Q1", "Q2"):
            c, sn = Fr(o[q]["u"][0]), Fr(o[q]["u"][1])
            assert c * c + sn * sn == 1
            F += A.fw(abs(c) + abs(sn))
        wit[label] = {"scale_s": str(s), "F_float_eye": float(F), "D_float_eye": float(Dsc),
                      "F_le_D_exact": F <= Dsc}
    res["relaxation_witnesses"] = wit
    ok = (not res["E1_at_U"]["in_fifteen_core_class"] and not res["TeamB_rational_at_V"]["in_fifteen_core_class"]
          and res["E1_at_U"]["counts"]["undecided"] == 0 and res["TeamB_rational_at_V"]["counts"]["undecided"] == 0
          and all(v["F_le_D_exact"] for v in wit.values()))
    res["PASS"] = ok
    od = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
    with open(os.path.join(od, "controls_adv.json"), "w") as fh:
        json.dump(res, fh, indent=1, default=str)
    print(json.dumps(res, default=str))
    print("SCOPE CONTROLS:", "PASS" if ok else "FAIL")


if __name__ == "__main__":
    main()
