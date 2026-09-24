"""xk_cover.py -- auditor's OWN coverage test and sign-wise pigeonhole (xaudit-c14-orbit20-2).

Input: summaries written by xk_verify.py (the auditor's own kernel).  Only jobs with ok=true whose EVERY record
was checked (records_checked == records, sample [1,0]) are used, and each certificate file must still have
the sha256 recorded by xk_verify.py.

Coverage (different algorithm from the producer's bisection): coordinate compression.  All box endpoints
(clipped to [MLO, MHI]) define a grid; every elementary grid cell must lie inside at least one box.  Since every
box is a union of elementary cells, this is an exact test of  union(boxes) >= [MLO,MHI]^N.

Orientation: a type is (cell, sign); a pair job with header (t0, t1) certifies boxes in coordinates
(m of t0, m of t1).  Boxes are re-ordered to the canonical order (sorted types).  For two squares of the SAME
type, the swapped box is added (relabelling the two squares of one packing maps tilts (t0,t1) to (t1,t0)
inside the same job).

Pigeonhole: every multiset of three types (18 types, 1140 multisets) must contain a closed single type or a
closed pair type.
Usage: python3 xk_cover.py OUT.json SUMMARY.json [...]"""
import bisect
import gzip
import hashlib
import itertools
import json
import os
import sys
from fractions import Fraction as F

HERE = os.path.dirname(os.path.abspath(__file__))
PROD = os.path.normpath(os.path.join(HERE, "..", "c14-orbit20-2"))
MLO, MHI = F(1, 128), F(41422, 100000)


def find_file(name):
    for sub in ("certs_tile", "certs_derived"):
        p = os.path.join(PROD, sub, name + ".jsonl.gz")
        if os.path.exists(p):
            return p
    raise FileNotFoundError(name)


def covers(boxes, N):
    """exact: does the union of closed boxes contain [MLO,MHI]^N ?  Returns (ok, n_cells)."""
    B = []
    for b in boxes:
        bb = [(max(F(x0), MLO), min(F(x1), MHI)) for x0, x1 in b]
        if all(x0 <= x1 for x0, x1 in bb):
            B.append(bb)
    grids = []
    for ax in range(N):
        pts = sorted(set([MLO, MHI] + [x for b in B for x in b[ax]]))
        grids.append(pts)
    if N == 1:
        g = grids[0]
        diff = [0] * (len(g))
        for b in B:
            i0, i1 = bisect.bisect_left(g, b[0][0]), bisect.bisect_left(g, b[0][1])
            diff[i0] += 1
            diff[i1] -= 1
        run, ok = 0, True
        for i in range(len(g) - 1):
            run += diff[i]
            if run <= 0:
                ok = False
        return ok, len(g) - 1
    gx, gy = grids
    nx, ny = len(gx) - 1, len(gy) - 1
    diff = [[0] * (ny + 1) for _ in range(nx + 1)]
    for b in B:
        i0, i1 = bisect.bisect_left(gx, b[0][0]), bisect.bisect_left(gx, b[0][1])
        j0, j1 = bisect.bisect_left(gy, b[1][0]), bisect.bisect_left(gy, b[1][1])
        if i0 == i1 or j0 == j1:
            continue          # degenerate box covers no elementary cell (harmless: cells are closed)
        diff[i0][j0] += 1
        diff[i1][j0] -= 1
        diff[i0][j1] -= 1
        diff[i1][j1] += 1
    # 2D prefix sums
    ok = True
    col = [0] * (ny + 1)
    for i in range(nx):
        run = 0
        for j in range(ny):
            col[j] += diff[i][j]
            run += col[j]
            if run <= 0:
                ok = False
    return ok, nx * ny


def main():
    out, summaries = sys.argv[1], sys.argv[2:]
    groups = {}
    for sp in summaries:
        summ = json.load(open(sp))
        for name, r in summ.items():
            assert r["ok"] and r["sample"] == [1, 0] and r["records_checked"] == r["records"], ("not fully verified", name)
            assert r["holes"] == [[1, 1], [2, 2]]
            path = find_file(name)
            assert hashlib.sha256(open(path, "rb").read()).hexdigest() == r["cert_sha256"], ("changed", name)
            hdr = json.load(open(path.replace(".jsonl.gz", ".header.json")))
            assert hdr["cells"] == r["cells"] and hdr["signs"] == r["signs"]
            types = [(c, g) for c, g in zip(r["cells"], r["signs"])]
            canon = sorted(types)
            perm = [types.index(t) for t in canon] if canon[0] != canon[-1] else list(range(len(types)))
            boxes = []
            with gzip.open(path, "rt") as fh:
                for line in fh:
                    b = json.loads(line)["box"]
                    boxes.append([b[k] for k in perm])
            if len(types) == 2 and types[0] == types[1]:
                boxes += [[b[1], b[0]] for b in boxes]
            key = tuple(canon)
            g = groups.setdefault(key, {"jobs": [], "boxes": []})
            g["jobs"].append(name)
            g["boxes"] += boxes
    res = {}
    for key, g in sorted(groups.items()):
        ok, ncell = covers(g["boxes"], len(key))
        k = "|".join(f"{c}{'+' if s > 0 else '-'}" for c, s in key)
        res[k] = {"types": [list(t) for t in key], "jobs": g["jobs"], "boxes": len(g["boxes"]), "grid_cells": ncell, "closed": ok}
        print(k, "jobs", len(g["jobs"]), "boxes", len(g["boxes"]), "grid cells", ncell, "CLOSED" if ok else "NOT covered")
    closed = {tuple(tuple(t) for t in v["types"]) for v in res.values() if v["closed"]}
    # cell code: x component 0 with label, y component 0 with label -> "0" + lx + "0" + ly
    cells = ["0%s0%s" % (lx, ly) for lx in "12B" for ly in "12B"]
    types = sorted((c, g) for c in cells for g in (1, -1))
    assert len(types) == 18
    allms = list(itertools.combinations_with_replacement(types, 3))
    openms = []
    for ms in allms:
        hit = any((t,) in closed for t in ms) or any(tuple(sorted(pr)) in closed for pr in itertools.combinations(ms, 2))
        if not hit:
            openms.append(ms)
    print("closed single types:", sum(1 for k in closed if len(k) == 1), "closed pair types:", sum(1 for k in closed if len(k) == 2))
    print("multisets of three types:", len(allms), "open:", len(openms))
    res["_closure"] = {"multisets": len(allms), "open": [[list(t) for t in ms] for ms in openms]}
    json.dump(res, open(out, "w"), indent=1)
    print("XK COVER/CLOSURE", "PASS (si 20 closed)" if not openms else "OPEN MULTISETS REMAIN")


if __name__ == "__main__":
    main()
