"""r4_unit.py -- [mov-a, run 20260923-04] NEW worker (producer files unchanged).

Runs the producer tiler c14x_tile.tile (through the rt_run.py RuntimeError guard) for ONE job
(level, si, regions, signs) on an explicit list of boxes, with a wall-clock deadline, and
writes a PARTIAL result:  <out>.certs.jsonl.gz  (one {"box","tree"} record per certified box,
the driver's certificate format) and <out>.done.json (open leaves with their flags, counts).
The boxes are either the job's F-domain initial boxes (fresh job) or open leaves of an earlier
partial run of the same job (resume).  Every box handed to tile() is a node of the job's
bisection tree, so the merged leaves still form a bisection refinement of the initial boxes.
Nothing here is evidence: c14x_verify.py re-checks every leaf exactly and the covering.

Usage: python3 r4_unit.py SPEC.json      (SPEC written by r4_driver.py)
"""
import gzip
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rt_run                               # noqa: E402,F401  (installs the solve_box guard)
import c14x_tile as TT                      # noqa: E402


def cnt(t):
    if "f" in t or "e" in t:
        return 1
    if "z" in t:
        return cnt(t["lo"]) + cnt(t["hi"])
    return sum(cnt(c) for c in t["c"].values())


def main():
    spec = json.load(open(sys.argv[1]))
    level, si = spec["level"], spec["si"]
    regions = [tuple(r) for r in spec["regions"]]
    signs = list(spec["signs"])
    st = TT.load_patterns()[si] if level.startswith("m") else TT.load_structures()[si]
    TT.ABORT_FEASIBLE = len(regions) >= 2
    TT.COUPLED = ("cpairs" in level) or ("ctriples" in level)
    TT.DEADLINE = time.time() + float(spec["secs"])
    t0 = time.time()
    certs, opens = TT.tile(st, regions, signs, init=spec["init"], depth=spec["depth"],
                           max_nodes=spec["max_nodes"], init_boxes=spec["boxes"])
    out = spec["out"]
    nleaf = 0
    with gzip.open(out + ".certs.jsonl.gz.tmp", "wt") as fh:
        for box, tree in certs:
            nleaf += cnt(tree)
            fh.write(json.dumps({"box": box, "tree": tree}, separators=(",", ":")) + "\n")
    os.replace(out + ".certs.jsonl.gz.tmp", out + ".certs.jsonl.gz")
    with open(out + ".done.json.tmp", "w") as fh:
        json.dump({"ncerts": len(certs), "nleaf": nleaf, "open": opens,
                   "secs": round(time.time() - t0, 1)}, fh)
    os.replace(out + ".done.json.tmp", out + ".done.json")


if __name__ == "__main__":
    main()
