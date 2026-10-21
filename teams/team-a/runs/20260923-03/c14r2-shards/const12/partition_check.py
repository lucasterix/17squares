"""partition_check.py (run 04, NEW; STRUCTURE CHECK ONLY, no Farkas re-check): for a (possibly incomplete,
possibly deepened) pair/triple job, test with the verifier's own covers() that certified leaf boxes and
open boxes together form a bisection tiling of the job's initial boxes, and are disjoint as sets.
usage: python3 partition_check.py JOBNAME [...]"""
import gzip, json, sys
from fractions import Fraction as Q
import c14x_verify as VV
for name in sys.argv[1:]:
    lvl = name.split("_")[0]
    r = {x["job"]: x for x in json.load(open(f"certs/{lvl}_summary.json"))}[name]
    N = len(r["regions"])
    leaves = set()
    n = 0
    with gzip.open(f"certs/{name}.jsonl.gz", "rt") as fh:
        for line in fh:
            rec = json.loads(line); n += 1
            leaves.add(tuple((Q(b[0]), Q(b[1])) for b in rec["box"]))
    openl = set(tuple((Q(x[0]), Q(x[1])) for x in b[:N]) for b in r["open"])
    ib = sorted(set(tuple((Q(x[0]), Q(x[1])) for x in b) for b in r["init_boxes"]))
    ok = VV.covers(leaves | openl, N, r["init"], r["depth"], ib) and not (leaves & openl) and n == len(leaves) == r["boxes"]
    print(name, "records", n, "distinct", len(leaves), "summary boxes", r["boxes"], "open", len(openl), "PARTITION", "OK" if ok else "FAIL")
