"""e1_rows12.py (c14r3-si12, NEW, exact): soundness sanity check of the two separation lemmas used here, on an
ACTUAL 17-square packing: Team B's exact rational E1 at L = V (git show 49d4f23:teams/team-b/runs/20260922-01/
lp-branch/e1_rational_at_V.json; copied to out/, sha256 80517f41...).  E1 is outside C14 (7 tilts > 1/64); it is used
only because every pair of its squares has disjoint interiors, so every pair must satisfy the lemmas.

For every pair (P, Q) of E1 squares:
  * both unsigned tilts <= 1/64: Lemma S1 must hold: max over the 8 options of the aa rows is >= 0;
  * P with unsigned tilt in (1/64, pi/4] (a 'T square') and Q with tilt <= 1/64 (an 'A square'): Lemma S2 must hold
    with the verifier's own constant W = o20_verify.tilt(m, m, sigma)["W"] at the exact point tilt m = tan(t/2) and
    frame u, v of o20_verify.tilt; 12 options with K = (1+W)/2.
Tilt and sign of a square with rotation (cos th, sin th): th mod pi/2 is reduced to (-pi/4, pi/4] exactly by
quarter-turns of the rational pair; t = |th|, sigma = sign(th), m = tan(t/2) = |sin| / (1 + cos) (exact rational).
Unsigned tilt <= 1/64 is certified by tan t <= 1/64 (tan x >= x); > 1/64 by tan t > (1/64)/(1 - 1/4096).
Usage: python3 e1_rows12.py   -> E1 ROWS PASS"""
import json
import os
import sys
from fractions import Fraction as Q

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import o20_verify as OV    # noqa: E402

EPS = Q(1, 64)


def reduce(c, s):
    # rotate by quarter turns until c > 0 and |s| <= c  (angle in [-pi/4, pi/4])
    for _ in range(4):
        if c > 0 and abs(s) <= c:
            return c, s
        c, s = s, -c
    raise AssertionError("no reduction")


def main():
    d = json.load(open(os.path.join(HERE, "out/e1_rational_at_V.json")))
    sq = []
    for r in d["squares"]:
        c, s = reduce(Q(r["cos"]), Q(r["sin"]))
        assert c * c + s * s == 1
        tanr = abs(s) / c
        if tanr <= EPS:
            kind = "A"
        else:
            assert tanr > EPS / (1 - Q(1, 4096))
            kind = "T"
        m = abs(s) / (1 + c)
        sig = 1 if s >= 0 else -1
        sq.append({"z": (Q(r["x"]), Q(r["y"])), "kind": kind, "m": m, "sig": sig})
    nA = sum(1 for x in sq if x["kind"] == "A")
    worst_s1 = worst_s2 = None
    nS1 = nS2 = 0
    for i, P in enumerate(sq):
        for j, R in enumerate(sq):
            if i == j:
                continue
            D = (R["z"][0] - P["z"][0], R["z"][1] - P["z"][1])
            if P["kind"] == "A" and R["kind"] == "A" and i < j:
                best = max(max(s1 * D[0] + s2 * EPS * D[1], s1 * D[1] + s2 * EPS * D[0]) - 1
                           for s1 in (1, -1) for s2 in (1, -1))
                nS1 += 1
                worst_s1 = best if worst_s1 is None else min(worst_s1, best)
                assert best >= 0, ("S1 fails on E1", i, j)
            if P["kind"] == "T" and R["kind"] == "A":
                T = OV.tilt(P["m"], P["m"], P["sig"])
                K = (1 + T["W"]) / 2
                u = (T["u"][0][0], T["u"][1][0])
                v = (T["v"][0][0], T["v"][1][0])
                assert T["u"][0][0] == T["u"][0][1] and T["v"][1][0] == T["v"][1][1]
                opts = [g * (n[0] * D[0] + n[1] * D[1]) for n in (u, v) for g in (1, -1)]
                opts += [s1 * D[0] + s2 * EPS * D[1] for s1 in (1, -1) for s2 in (1, -1)]
                opts += [s1 * D[1] + s2 * EPS * D[0] for s1 in (1, -1) for s2 in (1, -1)]
                best = max(opts) - K
                nS2 += 1
                worst_s2 = best if worst_s2 is None else min(worst_s2, best)
                assert best >= 0, ("S2 fails on E1", i, j)
    print("E1 at V: %d A squares, %d T squares; S1 checked on %d A-A pairs (min best slack %.6f); S2 checked on %d"
          " (T, A) pairs (min best slack %.6f)" % (nA, 17 - nA, nS1, float(worst_s1), nS2, float(worst_s2)))
    print("E1 ROWS PASS")


if __name__ == "__main__":
    main()
