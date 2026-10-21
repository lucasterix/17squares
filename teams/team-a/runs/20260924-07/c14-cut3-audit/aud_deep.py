"""aud_deep.py -- c14-cut3-audit (NON-AUTHOR), informative scope check.

The const12 shard keeps 13 unmerged 'certs_deep' files (outside the cff8876f merge baseline).  This script
scans every certified box in them and reports whether any L2 witness projection of the producer (all levels,
all slot assignments; producer witnesses read as DATA) lies in a CLOSED certified box.  Informative only:
the CUT3 claims are scoped to the merged certificate set.  Exact Fractions, stdlib only.
Usage (worktree root): /opt/homebrew/bin/python3 teams/team-a/runs/20260924-07/c14-cut3-audit/aud_deep.py
"""
import glob
import gzip
import itertools
import json
import os
from collections import Counter
from fractions import Fraction as Q

ROOT = os.getcwd()
HERE = os.path.dirname(os.path.abspath(__file__))
DEEP = os.path.join(ROOT, "teams/team-a/runs/20260923-03/c14r2-shards/const12/certs_deep")
PRODUCER = os.path.join(ROOT, "teams/team-a/runs/20260924-07/c14-cut3/cut3_result.json")


def main():
    P = json.load(open(PRODUCER))
    ov = P["orbits"]["L2:constant:12"]
    out = {}
    tot = Counter()
    for path in sorted(glob.glob(os.path.join(DEEP, "*.jsonl.gz"))):
        base = os.path.basename(path)
        job = base.split(".d")[0]
        parts = job.split("_")            # e.g. pairs 12 0101-0102 mp
        cells = parts[2].split("-")
        toks = [s + c for s, c in zip(parts[3], cells)]
        pts = set()
        for cname, crec in ov["classes"].items():
            ct = cname.split()
            if Counter(toks) - Counter(ct):
                continue
            for lev in ("V_singles_only", "C_with_certfile_jobs", "U_all_residual_jobs"):
                m = [Q(x) for x in crec[lev]["witness_m"]]
                for perm in itertools.permutations(range(3), len(toks)):
                    if all(ct[perm[q]] == toks[q] for q in range(len(toks))):
                        pts.add(tuple(m[perm[q]] for q in range(len(toks))))
        hits = 0
        nb = 0
        with gzip.open(path, "rt") as fh:
            for line in fh:
                k = line.index(',"tree"') if line.startswith('{"box":') else None
                braw = json.loads(line[7:k]) if k else json.loads(line)["box"]
                box = [(Q(a), Q(b)) for a, b in braw]
                nb += 1
                for p in pts:
                    if all(a <= x <= b for x, (a, b) in zip(p, box)):
                        hits += 1
        out[base] = {"job": job, "tokens": toks, "boxes": nb, "points": len(pts), "hits": hits}
        tot["files"] += 1
        tot["boxes"] += nb
        tot["points"] += len(pts)
        tot["hits"] += hits
        print(f"  {base}: boxes {nb} points {len(pts)} hits {hits}")
    json.dump({"totals": dict(tot), "files": out}, open(os.path.join(HERE, "aud_deep.json"), "w"), indent=1)
    print("totals:", dict(tot))


if __name__ == "__main__":
    main()
