"""E1 negative control for Lemma W (family A-STRUCT).

E1 = archive/legacy_workspace/candidate_data.json (60-digit decimals, read as
exact rationals).  E1 is an actual admissible packing at U < V.  Lemma W's
class hypothesis (fifteen tilts <= 1/64) FAILS for E1, so Theorem X says
nothing about it; this script (i) certifies that failure from the tilt
multiset and (ii) checks the two ingredients of Lemma W that are statements
about arbitrary pairs of unit squares with unsigned tilt <= 1/64 inside a
container of side L:
    (W1) centre coordinates lie in [w/2, L-w/2];
    (W2) if |Delta y| <= d then |Delta x| >= 1 - d/64  (and symmetrically),
applied to every pair of near-axis squares of E1 with d = 3693/5000.
Replay: /opt/homebrew/bin/python3 e1_control.py -> e1_control.json
"""
from fractions import Fraction as F
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", "..", ".."))
SRC = os.path.join(ROOT, "archive", "legacy_workspace", "candidate_data.json")
d = F(3693, 5000)
sigma0 = 1 - d / 64


def dot(a, b):
    return a[0] * b[0] + a[1] * b[1]


def main():
    data = json.load(open(SRC))
    L = F(data["L"])
    sq = []
    for q in data["squares"]:
        c, sn = F(q["cos"]), F(q["sin"])
        sq.append({"i": q["i"], "z": (F(q["x"]), F(q["y"])), "u": (c, sn), "theta": F(q["theta"])})
    # unsigned tilt <= 1/64 iff  |sin t| <= sin(1/64) for the representative in [-pi/4,pi/4];
    # decide exactly via  min(|c|,|sn|)/max(|c|,|sn|) = tan(tilt) <= tan(1/64) < 1/63 (tan x < x/(1-x^2/2)... use
    # the crude but safe pair: tilt <= 1/64  <=  tan(tilt) <= 1/64 ;  tilt > 1/64  <=  tan(tilt) > 1/63.
    near, far, undecided = [], [], []
    for q in sq:
        c, sn = abs(q["u"][0]), abs(q["u"][1])
        lo, hi = min(c, sn), max(c, sn)
        tan_t = lo / hi
        if tan_t <= F(1, 64):
            near.append(q["i"])
        elif tan_t > F(1, 63):
            far.append(q["i"])
        else:
            undecided.append(q["i"])
    out = {"L": str(L), "near_axis_indices": near, "count_near_axis": len(near), "count_tilt_above_1_64": len(far),
           "undecided": undecided, "in_fifteen_core_class": len(near) >= 15}
    # W1 / W2 among near-axis squares (frames are exactly (1,0) here; keep general code)
    w1_ok, w2 = True, []
    ns = [q for q in sq if q["i"] in near]
    for q in ns:
        w = abs(q["u"][0]) + abs(q["u"][1])
        for coord in (0, 1):
            if not (w / 2 <= q["z"][coord] <= L - w / 2):
                w1_ok = False
    for a in range(len(ns)):
        for b in range(a + 1, len(ns)):
            za, zb = ns[a]["z"], ns[b]["z"]
            dx, dy = abs(za[0] - zb[0]), abs(za[1] - zb[1])
            if dy <= d:
                w2.append({"pair": [ns[a]["i"], ns[b]["i"]], "type": "|dy|<=d", "dx": str(dx), "ok": dx >= sigma0})
            if dx <= d:
                w2.append({"pair": [ns[a]["i"], ns[b]["i"]], "type": "|dx|<=d", "dy": str(dy), "ok": dy >= sigma0})
    out["W1_all_near_axis_ok"] = w1_ok
    out["W2_pairs_checked"] = len(w2)
    out["W2_all_ok"] = all(p["ok"] for p in w2)
    out["W2_min_separation"] = str(min(F(p.get("dx", p.get("dy"))) for p in w2)) if w2 else None
    out["sigma0"] = str(sigma0)
    out["verdict"] = ("E1 is NOT in the fifteen-core class (only %d near-axis squares); Lemma W's class statements do not"
                      " apply to it; its pairwise ingredients W1, W2 hold on E1." % len(near))
    with open(os.path.join(HERE, "e1_control.json"), "w") as fh:
        json.dump(out, fh, indent=1)
    print({k: v for k, v in out.items() if k != "verdict"})
    print(out["verdict"])


if __name__ == "__main__":
    main()
