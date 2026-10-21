"""Soundness smoke test: boxes containing the exact R_core^0 witness PAIR-WITNESS (r=3) must never be killed
when JB is off (they must end unresolved)."""
import math, json
from fractions import Fraction as Fr
from bb_pair import certify, node_kill
from cpx_exact import V
c = json.load(open("run01_copy/cands/PAIRW_p.json"))
def tpar(u):
    c_, g_ = Fr(u[0]), Fr(u[1])
    # first-quadrant normal of the frame
    for n in [(c_, g_), (-g_, c_), (-c_, -g_), (g_, -c_)]:
        if n[0] > 0 and n[1] >= 0:
            # t = tan(a/2) = g/(1+c)
            return n[1] / (1 + n[0])
for d in (Fr(1, 1000), Fr(1, 200)):
    boxes = []
    for k in ("Q1", "Q2"):
        t = tpar(c[k]["u"]); x, y = Fr(c[k]["z"][0]), Fr(c[k]["z"][1])
        boxes.append((t - d, t + d, x - d, x + d, y - d, y + d))
    out = certify(boxes[0], boxes[1], 3, jb=False, max_nodes=4000, min_size=Fr(1, 2 ** 9))
    print("d=%s: nodes %d stats %s unresolved %d (expected > 0)" % (d, out["nodes"], out["stats"], len(out["unresolved"])))
    out = certify(boxes[0], boxes[1], 3, jb=True, max_nodes=4000, min_size=Fr(1, 2 ** 9))
    print("   with JB: nodes %d stats %s unresolved %d (JB kills PAIR-WITNESS: expected 0)" % (out["nodes"], out["stats"], len(out["unresolved"])))
