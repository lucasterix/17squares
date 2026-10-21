#!/usr/bin/env python3
"""adversary-sc1u: negative controls (mutation tests) for adv_verify.py.

M1 rectangles off (outer region = box, plus quadrants in interior cells)
M2 Lemma-2 quadrants off (interior cells only)
M3 rectangles and quadrants off
For every leaf NOT certified F<=D, count leaves whose bound drops below 47/10000
and below 0.  A verifier that passed these mutations would be vacuous.
Usage: python3 mutations.py <k> <r>
"""
import sys, os, json
from fractions import Fraction as Fr
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import adv_verify as A


def main():
    k, r = int(sys.argv[1]), int(sys.argv[2])
    fn = os.path.join(A.SRC, "cert_k%dr%d.jsonl" % (k, r))
    leaves = [json.loads(l) for l in open(fn) if l.strip()]
    modes = {"M1_no_rects": (False, True), "M2_no_quads": (True, False), "M3_none": (False, False)}
    if not (k in (1, 2) and r in (1, 2)):
        modes = {"M1_no_rects": (False, True)}
    icache = {}
    hc = {m: {} for m in modes}

    def I_of(a, b):
        if (a, b) not in icache:
            icache[(a, b)] = A.interval_data(Fr(a), Fr(b))
        return icache[(a, b)]

    res = {}
    for m, (ur, uq) in modes.items():
        below = neg = tot = 0
        mn = None
        for L in leaves:
            I1, I2 = I_of(*L["u1"]), I_of(*L["u2"])
            if I1.fmax + I2.fmax <= A.DREG:
                continue
            tot += 1
            for key, I in ((tuple(L["u1"]), I1), (tuple(L["u2"]), I2)):
                if key not in hc[m]:
                    hc[m][key] = A.region_points(k, r, I, use_rects=ur, use_quads=uq)
            M = A.leaf_margin(hc[m][tuple(L["u1"])], hc[m][tuple(L["u2"])], I1, I2)
            if M is None:
                continue
            if M < A.THRESH:
                below += 1
            if M < 0:
                neg += 1
            if mn is None or M < mn:
                mn = M
        res[m] = {"regime_leaves": tot, "below_47e-4": below, "negative": neg,
                  "min_float_eye": float(mn) if mn is not None else None}
    out = {"cell": [k, r], "mutations": res}
    od = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
    with open(os.path.join(od, "mutations_k%dr%d.json" % (k, r)), "w") as fh:
        json.dump(out, fh, indent=1)
    print(json.dumps(out))


if __name__ == "__main__":
    main()
