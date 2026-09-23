"""Exact checker of the relaxations R_core^0, R_core, R_core+ (CORE_PLUS.md sec. 2), own kernel cpx_exact.py.

Usage:  /opt/homebrew/bin/python3 rcoreplus_check.py CAND.json [OUT.json]

CAND.json: {"r": R, "Q1": {"z": [x, y], "u": [c, g]}, "Q2": {...}, "p": [p1, p2, p3],
            "b": [b1, b2, b3] (optional: adds the R_core+ atoms), "jb": true|false (default true)}
All numbers are exact rationals given as strings.  Every atom reports an exact EXCESS (satisfied iff <= 0).
The squares' pairwise-interior test is done twice: separating axes (gap) and exact clipped area (cross-check).
Also reported (information, not atoms of R_core+): the elementary wall insets W1 (p_1 >= iota, p_3 + s <= V - iota),
and whether the corner lemma (Lemma 6) applies to Q1 or Q2 with the pinned lines present in this data.
Never run with python -O.
"""
import json
import sys
from fractions import Fraction as Fr

from cpx_exact import (V, GAMMA, S, DD, DBIG, IOTA, C, B, Sq, gap_sq_rect, gap_sq_sq, clip_area, rect_poly,
                       containment_excess, band_shadow, sup_chord_sum, corner_lemma_left)


def load_sq(d):
    return Sq([Fr(t) for t in d["z"]], [Fr(t) for t in d["u"]])


def check_pair_area(q, xi, yi, gap):
    """cross-check: gap >= 0  <=>  clipped area == 0 (for a nondegenerate rectangle)."""
    if xi[0] >= xi[1] or yi[0] >= yi[1]:
        return
    ar = clip_area(q.P, rect_poly(xi, yi))
    assert (gap >= 0) == (ar == 0), "SAT and clipping disagree"


def corner_info(q, cores, r):
    """Apply Lemma 6 in the four reflected orientations whose pinned lines exist in this data."""
    res = []
    for flipx in (False, True):
        X = 2 * S + (DD if flipx else 0)
        if flipx:
            cov = any(a <= X < b for a, b in cores)
        else:
            cov = any(a < X <= b for a, b in cores)
        if not cov:
            continue
        for flipy in (False, True):
            if (not flipy and r == 2) or (flipy and r == 1):
                continue       # the needed row line y = 2s+d (resp. 2s) lies in the exceptional band: not pinned
            qq = q
            if flipx:
                qq = qq.reflect_x()
            if flipy:
                qq = qq.reflect_y()
            ok, data = corner_lemma_left(qq)
            res.append({"flipx": flipx, "flipy": flipy, "applies": ok,
                        "width_bound": str(data["width_bound"]) if ok else None,
                        "why": data.get("why"), "violated_line": data.get("violates")})
    return res


def evaluate(cand):
    r = int(cand["r"])
    Q = [load_sq(cand["Q1"]), load_sq(cand["Q2"])]
    p = [Fr(t) for t in cand["p"]]
    b = [Fr(t) for t in cand["b"]] if "b" in cand else None
    jb = bool(cand.get("jb", True))
    cores = [(pi, pi + S) for pi in p]
    atoms = []

    def atom(name, ex):
        atoms.append({"atom": name, "excess": str(ex), "ok": ex <= 0})

    for j in range(2):
        atom("C0 Q%d inside [0,V]^2" % (j + 1), containment_excess(Q[j]))
    g = gap_sq_sq(Q[0], Q[1])
    ar = clip_area(Q[0].P, Q[1].P)
    assert (g >= 0) == (ar == 0)
    atom("C0 int Q1 cap int Q2 empty", -g)
    atom("F = f1 + f2 <= D (SC1)", Q[0].f + Q[1].f - DBIG)
    # C1
    atom("C1 p1 >= 0", -p[0])
    atom("C1 p2 >= p1 + s", p[0] + S - p[1])
    atom("C1 p3 >= p2 + s", p[1] + S - p[2])
    atom("C1 p3 + s <= V", p[2] + S - V)
    for j in range(2):
        q = Q[j]
        for i in range(3):
            gg = gap_sq_rect(q, cores[i], C[r])
            check_pair_area(q, cores[i], C[r], gg)
            atom("C2 Q%d vs core%d x C_r" % (j + 1, i + 1), -gg)
        for l in range(4):
            if l == r:
                continue
            for i in range(4):
                gg = gap_sq_rect(q, B[i], C[l])
                check_pair_area(q, B[i], C[l], gg)
                atom("C4 Q%d vs B%d x C%d" % (j + 1, i, l), -gg)
        for i in range(3):
            for k in range(4):
                lo, hi = max(cores[i][0], C[k][0]), min(cores[i][1], C[k][1])
                if lo >= hi:
                    continue
                for m in range(4):
                    gg = gap_sq_rect(q, (lo, hi), B[m])
                    check_pair_area(q, (lo, hi), B[m], gg)
                    atom("C5 Q%d vs (core%d cap C%d) x B%d" % (j + 1, i + 1, k, m), -gg)
        if b is not None:
            for i in range(3):
                gg = gap_sq_rect(q, cores[i], (b[i], b[i] + S))
                check_pair_area(q, cores[i], (b[i], b[i] + S), gg)
                atom("C2+ Q%d vs full core%d" % (j + 1, i + 1), -gg)
    if b is not None:
        for i in range(3):
            atom("C2+ b%d >= rs" % (i + 1), r * S - b[i])
            atom("C2+ b%d <= rs + d" % (i + 1), b[i] - r * S - DD)
    if jb:
        for l in range(4):
            val, at = sup_chord_sum(Q, 0, C[l][0], C[l][1])
            atom("JB row C%d sum <= %s" % (l, "gamma+1" if l == r else "gamma"), val - GAMMA - (1 if l == r else 0))
        for k in range(4):
            lo, hi = C[k]
            cuts = sorted(set([lo, hi] + [t for c in cores for t in c if lo < t < hi]))
            for a, bb in zip(cuts, cuts[1:]):
                mid = (a + bb) / 2
                full = any(c[0] < mid < c[1] for c in cores)
                val, at = sup_chord_sum(Q, 1, a, bb)
                atom("JB col C%d piece (%s,%s) %s" % (k, a, bb, "in core" if full else "missing"),
                     val - GAMMA - (0 if full else 1))
    info = {"r": r, "F": str(Q[0].f + Q[1].f), "D": str(DBIG),
            "G_x": [None if band_shadow(q, 0, C[r]) is None else [str(t) for t in band_shadow(q, 0, C[r])] for q in Q],
            "W1 walls (p1 >= iota, p3+s <= V-iota)": [str(IOTA - p[0]), str(p[2] + S - V + IOTA)],
            "corner lemma": [corner_info(q, cores, r) for q in Q]}
    nbad = sum(1 for a in atoms if not a["ok"])
    worst = max(Fr(a["excess"]) for a in atoms)
    return {"status": "PASS" if nbad == 0 else "FAIL", "violated": nbad, "atoms_total": len(atoms),
            "max_excess": str(worst), "info": info, "atoms": atoms}


def main():
    cand = json.load(open(sys.argv[1]))
    res = evaluate(cand)
    if len(sys.argv) > 2:
        json.dump(res, open(sys.argv[2], "w"), indent=1)
    print("%s: %s  violated %d/%d  max excess %s (~%.3e)" % (sys.argv[1], res["status"], res["violated"],
          res["atoms_total"], res["max_excess"], float(Fr(res["max_excess"]))))
    for a in res["atoms"]:
        if not a["ok"]:
            print("   VIOLATED %s  excess ~%.3e" % (a["atom"], float(Fr(a["excess"]))))
    for j, ci in enumerate(res["info"]["corner lemma"]):
        for c in ci:
            if c["applies"]:
                print("   corner lemma APPLIES to Q%d (flipx=%s, flipy=%s): width bound %s < 1" % (
                    j + 1, c["flipx"], c["flipy"], c["width_bound"]))


if __name__ == "__main__":
    main()
