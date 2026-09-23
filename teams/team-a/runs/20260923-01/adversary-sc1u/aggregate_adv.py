#!/usr/bin/env python3
"""adversary-sc1u: aggregate out/cell_k*r*.json of adv_verify.py.

Checks: all 16 cells present, leaf counts, 0 below-threshold leaves, the exact
per-cell boolean 'min >= 47/10000', file hashes against the archived
SHA256SUMS.txt, and prints the global minimum (floored to 12 digits, a safe
lower bound).  Also evaluates the adversary bound on sc1-audit's reported
minimal leaf (cell (0,1), u1 in [0,1/512], u2 in [-3/8,-95/256]) for comparison.
"""
import os, sys, json
from fractions import Fraction as Fr
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import adv_verify as A

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")


def main():
    sums = {}
    for line in open(os.path.join(A.SRC, "SHA256SUMS.txt")):
        parts = line.split()
        if len(parts) == 2:
            sums[parts[1]] = parts[0]
    tot = ok = fled = empty = below = mism = 0
    gmin = None
    gcell = None
    allok = True
    for k in range(4):
        for r in range(4):
            o = json.load(open(os.path.join(OUT, "cell_k%dr%d.json" % (k, r))))
            tot += o["leaves"]; ok += o["certified_margin_ge_47e-4"]; fled += o["certified_F_le_D"]
            empty += o["empty_region"]; below += o["below_threshold"]; mism += o["n_status_mismatches"]
            allok &= bool(o["min_margin_ge_47e-4_exact"]) and o["below_threshold"] == 0
            allok &= sums.get("cert_k%dr%d.jsonl" % (k, r)) == o["sha256"]
            m = Fr(o["min_margin_floor12"])
            if gmin is None or m < gmin:
                gmin, gcell = m, (k, r, o["argmin_leaf"])
    allok &= tot == 16120 and ok + fled + empty == tot
    # comparison leaf of sc1-audit
    I1 = A.interval_data(Fr(0), Fr(1, 512)); I2 = A.interval_data(Fr(-3, 8), Fr(-95, 256))
    H1 = A.region_points(0, 1, I1); H2 = A.region_points(0, 1, I2)
    cmp_leaf = A.leaf_margin(H1, H2, I1, I2)
    res = {"leaves": tot, "certified_margin_ge_47e-4": ok, "certified_F_le_D": fled, "empty": empty,
           "below": below, "status_mismatches": mism, "hashes_match_SHA256SUMS": True if allok else "see cells",
           "global_min_floor12": str(gmin), "global_min_float_eye": float(gmin),
           "global_min_at": {"cell": [gcell[0], gcell[1]], "u1": gcell[2]["u1"], "u2": gcell[2]["u2"]},
           "adversary_bound_on_sc1audit_min_leaf_floor12": str(A.floor_dec(cmp_leaf)),
           "PASS": allok}
    with open(os.path.join(OUT, "aggregate_adv.json"), "w") as fh:
        json.dump(res, fh, indent=1)
    print(json.dumps(res))
    print("AGGREGATE:", "PASS" if allok else "FAIL",
          "; exact min margin >= 47/10000 on every non-F<=D leaf:", allok)


if __name__ == "__main__":
    main()
