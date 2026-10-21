#!/usr/bin/env python3
"""adversary-sc1u: independent coverage check of the SC1 leaf tiling.

Method (different from the producer's area+pairwise test, the old auditor's
strips and sc1-audit's elementary-cell multiplicity count): recursive refinement
of QUERY boxes.  cover(B) succeeds if B is contained in one closed leaf, or if
B is split at a leaf edge coordinate lying strictly inside B and both halves
succeed.  It fails if no leaf meets int(B).  Success for B0 = [-U,U]^2 proves
B0 subset union(closed leaves) by induction; disjointness is NOT needed for the
claim (overlaps would be harmless), so it is only reported, not assumed.

Also checks: every leaf is a proper box inside B0; tan(pi/8) <= U (so every
orientation class mod pi/2 has a representative theta in [-theta(U),theta(U)]);
the file hash; and that the union of leaves labelled OK together with the leaves
certified F<=D (f(wmin1)+f(wmin2) <= D, recomputed here) is everything, i.e.
{F > D} is covered by leaves carrying an OK certificate.
Usage: python3 coverage_adv.py   (all 16 cells)
"""
import sys, os, json, hashlib
from fractions import Fraction as Fr
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import adv_verify as A

sys.setrecursionlimit(100000)
U = A.UMAX


def cover(B, leaves, stats):
    a1, b1, a2, b2 = B
    meet = [L for L in leaves if L[0] < b1 and L[1] > a1 and L[2] < b2 and L[3] > a2]
    stats["queries"] += 1
    if not meet:
        stats["uncovered"].append([str(x) for x in B])
        return False
    for L in meet:
        if L[0] <= a1 and L[1] >= b1 and L[2] <= a2 and L[3] >= b2:
            return True
    # split coordinates strictly inside
    xs = sorted({c for L in meet for c in (L[0], L[1]) if a1 < c < b1})
    ys = sorted({c for L in meet for c in (L[2], L[3]) if a2 < c < b2})
    assert xs or ys
    if len(xs) >= len(ys):
        c = xs[len(xs) // 2]
        return cover((a1, c, a2, b2), meet, stats) and cover((c, b1, a2, b2), meet, stats)
    c = ys[len(ys) // 2]
    return cover((a1, b1, a2, c), meet, stats) and cover((a1, b1, c, b2), meet, stats)


def main():
    assert (U + 1) ** 2 >= 2          # U >= tan(pi/8) = sqrt2 - 1
    res = {"U": str(U), "U_ge_tan_pi_over_8": True, "cells": {}}
    allpass = True
    icache = {}
    for k in range(4):
        for r in range(4):
            fn = os.path.join(A.SRC, "cert_k%dr%d.jsonl" % (k, r))
            raw = open(fn, "rb").read()
            recs = [json.loads(l) for l in raw.decode().splitlines() if l.strip()]
            leaves = []
            proper = True
            labels = {"OK": 0, "F<=D": 0}
            fled_ok = 0
            for o in recs:
                a1, b1 = Fr(o["u1"][0]), Fr(o["u1"][1])
                a2, b2 = Fr(o["u2"][0]), Fr(o["u2"][1])
                if not (-U <= a1 < b1 <= U and -U <= a2 < b2 <= U):
                    proper = False
                leaves.append((a1, b1, a2, b2))
                labels[o["status"]] += 1
                if o["status"] == "F<=D":
                    for key in (tuple(o["u1"]), tuple(o["u2"])):
                        if key not in icache:
                            icache[key] = A.interval_data(Fr(key[0]), Fr(key[1]))
                    if icache[tuple(o["u1"])].fmax + icache[tuple(o["u2"])].fmax <= A.DREG:
                        fled_ok += 1
            stats = {"queries": 0, "uncovered": []}
            ok = cover((-U, U, -U, U), leaves, stats)
            area = sum((L[1] - L[0]) * (L[3] - L[2]) for L in leaves)
            # interior overlaps (information only)
            overl = 0
            srt = sorted(leaves)
            for i in range(len(srt)):
                Li = srt[i]
                for j in range(i + 1, len(srt)):
                    Lj = srt[j]
                    if Lj[0] >= Li[1]:
                        break
                    if Lj[2] < Li[3] and Lj[3] > Li[2] and Lj[0] < Li[1] and Lj[1] > Li[0]:
                        overl += 1
            cell_ok = ok and proper and fled_ok == labels["F<=D"]
            allpass &= cell_ok
            res["cells"]["k%dr%d" % (k, r)] = {
                "sha256": hashlib.sha256(raw).hexdigest(), "leaves": len(leaves), "labels": labels,
                "all_leaves_proper_in_domain": proper, "covered": ok, "queries": stats["queries"],
                "uncovered_boxes": stats["uncovered"][:5],
                "area_equals_domain": area == (2 * U) ** 2, "interior_overlapping_pairs": overl,
                "F_le_D_labels_recertified": fled_ok}
            print("cell (%d,%d): leaves %d covered %s proper %s F<=D recertified %d/%d area_eq %s overlaps %d queries %d"
                  % (k, r, len(leaves), ok, proper, fled_ok, labels["F<=D"], area == (2 * U) ** 2, overl,
                     stats["queries"]))
    res["ALL_PASS"] = allpass
    od = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
    with open(os.path.join(od, "coverage_adv.json"), "w") as fh:
        json.dump(res, fh, indent=1)
    print("COVERAGE (adversary method):", "PASS" if allpass else "FAIL")


if __name__ == "__main__":
    main()
