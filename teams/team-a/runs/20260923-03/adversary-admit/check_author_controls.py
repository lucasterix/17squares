#!/usr/bin/env python3
"""check_author_controls.py -- adversary-admit: re-judge the author's 75 controls (read-only)
with the auditor's brute force, and run the verbatim object copy on each (subprocess).

Reads ../admission-audit/controls/*.json and EXPECTED.json without modifying them.  For the
P*/V* (geometric) controls the expected exit codes are recomputed from bf_indep (walls, pairs,
Descartes comparator) and compared with both the author's EXPECTED.json ("mine" columns) and the
object's observed exit codes.  For I* (invalid-input) controls the object must exit 2.
Replay (from this directory):  /opt/homebrew/bin/python3 check_author_controls.py
"""
import json
import os
import subprocess

import bf_indep as BF

HERE = os.path.dirname(os.path.abspath(__file__))
CTL = os.path.abspath(os.path.join(HERE, "..", "admission-audit", "controls"))
OBJ = os.path.join(HERE, "object_copy", "admit_indep.py")
PY = "/opt/homebrew/bin/python3"


def main():
    exp = json.load(open(os.path.join(CTL, "EXPECTED.json")))
    R = BF.RefBF()
    bad, n_geo, n_inv = 0, 0, 0
    for name in sorted(exp):
        path = os.path.join(CTL, name)
        codes = []
        for extra in ([], ["--require-improvement"]):
            r = subprocess.run([PY, OBJ, path] + extra, capture_output=True, timeout=900,
                               env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1"))
            codes.append(r.returncode)
        author = [exp[name]["mine"], exp[name]["mine_require_improvement"]]
        if name.startswith("I"):
            n_inv += 1
            ok = codes == [2, 2] and author == [2, 2]
            bfinfo = "invalid"
        else:
            n_geo += 1
            L, sq = BF.load(path)
            w, p = BF.geometry(L, sq)
            feas = not w and not p
            c = R.compare(L)
            bfc = [0 if feas else 1, 0 if (feas and c == "less") else 1]
            ok = codes == bfc == author
            bfinfo = "bf=%s feas=%s vsU=%s nviol=%d" % (bfc, feas, c, len(w) + len(p))
        bad += not ok
        print("%s %-46s obj=%s author=%s %s" % ("OK " if ok else "FINDING", name, codes, author, bfinfo))
    print("author controls: %d geometric + %d invalid, %d disagreements" % (n_geo, n_inv, bad))


if __name__ == "__main__":
    main()
