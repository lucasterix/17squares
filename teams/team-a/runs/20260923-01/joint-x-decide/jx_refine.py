"""jx_refine.py -- refine the LP-open leaves of a tiling file further (quadrisection),
keeping all other leaves.  Used for the R-mode tiling (optional: removes the reliance on
SC1 for boxes that lie in F > D and were left open at depth 6).

Usage: /opt/homebrew/bin/python3 jx_refine.py certs_R C1c:1 --mode R --extra 3 --procs 3
Writes the refined file in place (the previous file is kept as <name>.depth6.jsonl.gz).
"""
import sys, os, json, gzip, shutil, argparse
from fractions import Fraction as Fr
import jx_tile as T


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("dir")
    ap.add_argument("cls")
    ap.add_argument("--mode", default="R")
    ap.add_argument("--extra", type=int, default=3)
    ap.add_argument("--procs", type=int, default=3)
    ap.add_argument("--scale", default="3937/4000")
    a = ap.parse_args()
    ct, r = a.cls.split(":")
    r = int(r)
    fn = os.path.join(a.dir, f"{ct}_r{r}{'' if a.mode == 'X' else '_' + a.mode}.jsonl.gz")
    recs = [json.loads(l) for l in gzip.open(fn, "rt")]
    keep = [x for x in recs if x["st"] != "open"]
    todo = [(ct, r, a.scale, (x["s1"], x["a1"], x["b1"]), (x["s2"], x["a2"], x["b2"]), x["depth"], 20000, a.mode, False)
            for x in recs if x["st"] == "open"]
    limit = max([x["depth"] for x in recs] + [0]) + a.extra
    print("open leaves to refine:", len(todo), "depth limit", limit, flush=True)
    new = []
    while todo:
        nxt = []
        for rec in T.run_jobs(todo, a.procs):
            if rec["st"] == "open" and rec["depth"] < limit:
                for p1, p2 in T.quads(rec, True):
                    nxt.append((ct, r, a.scale, p1, p2, rec["depth"] + 1, 20000, a.mode, False))
            else:
                new.append(rec)
        todo = nxt
    shutil.copy(fn, fn.replace(".jsonl.gz", ".depth6.jsonl.gz"))
    allrecs = keep + new
    with gzip.open(fn, "wt") as fh:
        for rec in sorted(allrecs, key=lambda t: (t["s1"], Fr(t["a1"]), t["s2"], Fr(t["a2"]), Fr(t["b1"]))):
            fh.write(json.dumps(rec, separators=(",", ":")) + "\n")
    print("refined leaves:", len(new), "still open:", sum(1 for x in new if x["st"] == "open"), flush=True)


if __name__ == "__main__":
    main()
