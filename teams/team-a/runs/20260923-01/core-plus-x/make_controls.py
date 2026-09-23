"""Rationalise float R_core^0 optima with negative max-violation (search_plus.py output) into exact candidate files
and certify them with rcoreplus_check (JB off) plus the anisotropic atoms.  Output: controls/ctl_*.json (only the
exactly verified ones).  Usage: python3 make_controls.py RUNS.jsonl R [MAX]"""
import json, math, sys
from fractions import Fraction as Fr
from rcoreplus_check import evaluate
from cpx_exact import Sq, gap_sq_rect, B, C, V, S

def pyth(theta):
    # rational unit vector close to (cos theta, sin theta): tan half-angle rational
    t = Fr(math.tan(theta / 2)).limit_denominator(10 ** 5)
    q = 1 + t * t
    return ((1 - t * t) / q, 2 * t / q)

def anis_ok(q, r):
    a = any(gap_sq_rect(q, B[i], C[r]) < 0 for i in range(4))
    b = any(gap_sq_rect(q, C[k], B[m]) < 0 for k in range(4) for m in range(4))
    return a and b

rows = [json.loads(l) for l in open(sys.argv[1])]
r = int(sys.argv[2]); mx = int(sys.argv[3]) if len(sys.argv) > 3 else 10
rows = sorted([x for x in rows if x["maxviol"] < 0], key=lambda x: x["maxviol"])
n = 0
for k, row in enumerate(rows):
    th1, x1, y1, th2, x2, y2 = row["z"][:6]
    F = lambda v: str(Fr(v).limit_denominator(10 ** 6))
    cand = {"r": r, "jb": False,
            "Q1": {"z": [F(x1), F(y1)], "u": [str(v) for v in pyth(th1)]},
            "Q2": {"z": [F(x2), F(y2)], "u": [str(v) for v in pyth(th2)]},
            "p": [F(v) for v in row["p"]]}
    res = evaluate(cand)
    qs = [Sq(cand[k2]["z"], cand[k2]["u"]) for k2 in ("Q1", "Q2")]
    if res["status"] == "PASS" and all(anis_ok(q, r) for q in qs):
        n += 1
        json.dump(cand, open("controls/ctl_r%d_%02d.json" % (r, n), "w"))
        print("exact control", n, "from maxviol %.2e" % row["maxviol"])
    if n >= mx:
        break
print("controls written:", n)
