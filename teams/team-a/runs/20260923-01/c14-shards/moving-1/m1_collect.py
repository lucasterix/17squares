"""m1_collect.py -- shard moving-1 helper (NEW file, not producer code).

Collects orphaned per-job '<job>.summary.json' files (written by a 'c14x_run.py batch'
subprocess whose parent driver was stopped before collecting them) into
certs/<level>_summary.json, exactly as c14x_run.py's collect() does: the record is added
unchanged, the per-job file removed, and the summary rewritten sorted by job name.
It never touches .jsonl.gz certificates.  Refuses to write a hard-linked summary.

Usage: python3 m1_collect.py LEVEL      (e.g. mpairs)
"""
import glob
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CERT = os.path.join(HERE, "certs")


def main():
    level = sys.argv[1]
    sp = os.path.join(CERT, f"{level}_summary.json")
    done = {}
    if os.path.exists(sp):
        assert os.stat(sp).st_nlink == 1, "summary is hard-linked: refusing to write"
        for r in json.load(open(sp)):
            done[r["job"]] = r
    n = 0
    for p in sorted(glob.glob(os.path.join(CERT, f"{level}_*.summary.json"))):
        r = json.load(open(p))
        assert r["job"].split("_")[0] == level
        done[r["job"]] = r
        os.remove(p)
        n += 1
        print("collected", r["job"], "boxes", r["boxes"], "leaves", r["farkas_leaves"], "open", len(r["open"]))
    with open(sp, "w") as fh:
        json.dump(sorted(done.values(), key=lambda r: r["job"]), fh, indent=0)
    print(f"{n} collected; {len(done)} records in {level}_summary.json")


if __name__ == "__main__":
    main()
