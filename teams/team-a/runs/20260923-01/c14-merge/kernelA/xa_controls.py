"""xa_controls.py -- auditor's positive controls: ACTUAL exact configurations (14
axis-parallel unit squares on a 6/5-grid with two holes, plus tilted squares placed
in the free space), checked exactly:
  (a) interiors pairwise disjoint (exact polygon clipping, not SAT) and containment;
  (b) the cores satisfy the auditor's W14 bounds (Lemma W14 on a real configuration);
  (c) every tilted square's fat interval lies in a live component (typing) and its
      cell/sub-label is determined;
  (d) the relaxation accepts the configuration: for the certificate tilt boxes that
      contain the true tilts, z lies in Z and every disjunction (tc for all cores, tt,
      pk at every valid end) has an option whose TRUE inequality meets the relaxed rhs;
  (e) NO certified leaf of the producer's certificates (singles / pairs, any job,
      complete or not) contains the configuration's (cells, signs, tilts).
A hit in (e) would refute a certificate.  Prints XA_CONTROLS PASS/FAIL.
"""
import gzip
import json
import os
import sys
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import xa_lib as X   # noqa: E402
from xa_math import square_poly, axis_square, clip, parea, FakeInst   # noqa: E402,F401

V, S, D, GAM = X.V, X.S, X.D, X.GAM
PROD = os.path.normpath(os.path.join(HERE, "..", "c14-struct-decide", "certs"))
G = Fr(6, 5)


def build(holes, tsq, sp=G):
    """holes: two cells; tsq: list of (centre, m, sign); sp: grid spacing."""
    A = []
    for k in range(4):
        for l in range(4):
            if (k, l) not in holes:
                A.append(((k, l), (sp * k + Fr(1, 2), sp * l + Fr(1, 2))))
    return A, tsq


def check_config(name, holes, tsq, fails, report, sp=G):
    orbs = [r for r, _ in X.hole_orbits()]
    si = orbs.index(tuple(sorted(holes)))
    st = X.const_struct(list(holes))
    A, T = build(holes, tsq, sp)
    polys = [axis_square(c[0], c[1], Fr(1)) for _, c in A] + [square_poly(z, m, g) for z, m, g in T]
    # (a) containment + disjointness
    for P in polys:
        for x, y in P:
            if not (0 <= x <= V and 0 <= y <= V):
                fails.append((name, "containment"))
    for i in range(len(polys)):
        for j in range(i + 1, len(polys)):
            if parea(clip(polys[i], polys[j])) != 0:
                fails.append((name, "overlap", i, j))
    # (b) W14 on the actual cores
    for (cell, c) in A:
        cx0, cx1, cy0, cy1 = st.cores[f"{cell[0]}{cell[1]}"]
        if not (cx0 <= c[0] <= cx1 and cy0 <= c[1] <= cy1):
            fails.append((name, "W14 violated by an actual core", cell))
    # (c) typing -> cells
    cells = []
    for z, m, g in T:
        c_ = (1 - m * m) / (1 + m * m)
        a_ = 2 * m / (1 + m * m)
        w = c_ + a_
        f = w - GAM * (w * w - 1)
        reg = []
        for comps, zc in ((st.cx, z[0]), (st.cy, z[1])):
            lo, hi = zc - f / 2, zc + f / 2
            hit = [i for i, (a, b, bands) in enumerate(comps) if a <= lo and hi <= b]
            if len(hit) != 1:
                fails.append((name, "typing: fat interval not in exactly one live component"))
                reg += [None, None]
                continue
            a, b, bands = comps[hit[0]]
            met = [k for k in bands if max(lo, k * S + D) < min(hi, (k + 1) * S)]
            if len(bands) == 2:
                lab = "B" if len(met) == 2 else str(met[0])
            else:
                lab = "*"
            reg += [hit[0], lab]
        cells.append((reg[0], reg[1], reg[2], reg[3]))
    report[name] = {"si": si, "cells": [list(c) for c in cells]}
    # (d)+(e): scan producer summaries for jobs on these cells with the true signs
    hits = []
    accepted = 0
    for level in ("singles", "pairs"):
        summ = json.load(open(os.path.join(PROD, level + "_summary.json")))
        for js in summ:
            if js["si"] != si:
                continue
            regs = [tuple(r) if len(r) == 4 else (r[0], "*", r[1], "*") for r in js["regions"]]
            # which subsets of our T squares match this job (ordered assignment)
            idxs = range(len(T))
            cands = []
            if len(regs) == 1:
                cands = [(i,) for i in idxs]
            else:
                cands = [(i, j) for i in idxs for j in idxs if i != j]
            for asg in cands:
                if all(cells[i] == regs[q] and T[i][2] == js["signs"][q] for q, i in enumerate(asg)):
                    path = os.path.join(PROD, js["job"] + ".jsonl.gz")
                    if not os.path.exists(path):
                        continue
                    with gzip.open(path, "rt") as fh:
                        for line in fh:
                            rec = json.loads(line)
                            box = [(Fr(b[0]), Fr(b[1])) for b in rec["box"]]
                            if all(box[q][0] <= T[i][1] <= box[q][1] for q, i in enumerate(asg)):
                                hits.append((js["job"], [str(b) for b in rec["box"]]))
                    # (d) relaxation accepts the true point for a box containing the tilts
                    boxes = [[T[i][1], T[i][1]] for i in asg]
                    inst = X.Inst(st, list(regs), boxes, [T[i][2] for i in asg])
                    z = []
                    for i in asg:
                        z += [T[i][0][0], T[i][0][1]]
                    if inst.empty or any(not (inst.lo[j] <= z[j] <= inst.hi[j]) for j in range(len(z))):
                        fails.append((name, "true centre outside Z", js["job"]))
                        continue
                    dn = []
                    for q in range(len(asg)):
                        dn += [f"tc:{q}:{k}" for k in st.cores]
                        for sd in "LRBT":
                            if inst.end(q, sd) is not None:
                                dn.append(f"pk:{q}:{sd}")
                    if len(asg) == 2:
                        dn.append("tt:0:1")
                    for d in dn:
                        opts = inst.options(d)
                        ok = False
                        for on, rows in opts.items():
                            if all(row_true(inst, r, z) for r in rows):
                                ok = True
                                break
                        if not ok:
                            fails.append((name, "no option of a disjunction holds", d, js["job"]))
                    accepted += 1
    # full relaxation with ALL tilted squares together (point tilt boxes), every disjunction
    inst = X.Inst(st, list(cells), [[m, m] for _, m, _ in T], [g for _, _, g in T])
    z = [c for zc, _, _ in T for c in zc]
    ndis = 0
    if inst.empty or any(not (inst.lo[j] <= z[j] <= inst.hi[j]) for j in range(len(z))):
        fails.append((name, "full relaxation: true centres outside Z"))
    else:
        dn = []
        for q in range(len(T)):
            dn += [f"tc:{q}:{k}" for k in st.cores]
            dn += [f"pk:{q}:{sd}" for sd in "LRBT" if inst.end(q, sd) is not None]
        dn += [f"tt:{i}:{j}" for i in range(len(T)) for j in range(i + 1, len(T))]
        for d in dn:
            if not any(all(row_true(inst, r, z) for r in rows) for rows in inst.options(d).values()):
                fails.append((name, "full relaxation: no option holds", d))
            ndis += 1
    report[name]["full_relaxation_disjunctions_ok"] = ndis
    report[name]["jobs_matched"] = accepted
    report[name]["certified_leaf_hits"] = hits
    if hits:
        fails.append((name, "certified leaf contains an actual configuration", hits[:3]))


def row_true(inst, name, z):
    coef, rhi = inst.row(name)
    tot = Fr(0)
    for j, c in coef.items():
        assert c[0] == c[1]
        tot += c[0] * (z[j] - inst.zeta[j])
    return tot <= rhi


def main():
    fails, report = [], {}
    m10, m20, m30 = Fr(1, 10), Fr(1, 20), Fr(1, 30)
    Vg = V - 3 * G            # width of the last strip
    # PC0: the PRODUCER's positive-control witness (c14x_controls.py), replayed with own code:
    # spacing 1 + gamma/3, holes (0,0),(3,3), m = 1/20 (+) and m = 1/10 (-)
    g3 = GAM / 3
    check_config("PC0_producer_witness", [(0, 0), (3, 3)],
                 [((Fr(1, 2) + g3 / 2, Fr(1, 2) + g3 / 2), m20, 1),
                  ((V - Fr(1, 2) - g3 / 2, V - Fr(1, 2) - g3 / 2), m10, -1)], fails, report, sp=1 + g3)
    # PC1: corner-diagonal holes (0,0),(3,3) (central-G2 orbit): one T per hole
    check_config("PC1_s8_two_holes", [(0, 0), (3, 3)],
                 [((Fr(3, 5), Fr(3, 5)), m10, 1), ((3 * G + Vg / 2, 3 * G + Vg / 2), m30, -1)], fails, report)
    # PC2: vertical domino hole (0,0),(0,1): two T squares stacked (labels 0 and 1)
    check_config("PC2_s0_stacked", [(0, 0), (0, 1)],
                 [((Fr(3, 5), Fr(3, 5)), m10, 1), ((Fr(3, 5), Fr(9, 5)), m20, -1)], fails, report)
    # PC3: domino hole, one T straddling G_1 (label B)
    check_config("PC3_s0_label_B", [(0, 0), (0, 1)],
                 [((Fr(3, 5), S + D / 2), m10, 1)], fails, report)
    # PC4: holes (0,1),(2,3) (structure 16): one T per hole
    check_config("PC4_s16", [(0, 1), (2, 3)],
                 [((Fr(3, 5), G + Fr(3, 5)), m10, -1), ((2 * G + Fr(3, 5), 3 * G + Vg / 2), m30, 1)], fails, report)
    # PC5: holes (0,0),(1,1) (open structure 3): one T per hole
    check_config("PC5_s3", [(0, 0), (1, 1)],
                 [((Fr(3, 5), Fr(3, 5)), m10, 1), ((G + Fr(3, 5), G + Fr(3, 5)), m20, 1)], fails, report)
    json.dump({"report": report, "fails": fails}, open(os.path.join(HERE, "xa_controls.json"), "w"),
              indent=1, default=str)
    for k, v in report.items():
        print(k, v["si"], v["cells"], "jobs matched", v["jobs_matched"], "leaf hits", len(v["certified_leaf_hits"]),
              "disjunctions", v["full_relaxation_disjunctions_ok"])
    print("XA_CONTROLS PASS" if not fails else f"XA_CONTROLS FAIL {fails[:5]}")


if __name__ == "__main__":
    main()
