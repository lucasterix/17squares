"""shard_screen.py (shard const-1, NEW helper; FLOAT DISCOVERY ONLY, not evidence):
for each pair/triple job of a --select list, test the LP relaxation at the centre tilt of
every F-domain initial box with the producer's c14x_tile.center_feasible (the same test
the driver uses to abort a job).  A job with a feasible centre can never be complete.
Usage: python3 shard_screen.py SEL.json LEVEL(pairs|cpairs|triples|ctriples) OUT.json [PROCS]
"""
import itertools
import json
import os
import sys
import time
from fractions import Fraction as F
import multiprocessing as mp

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import c14x_tile as TT          # noqa: E402
import c14x_run as R            # noqa: E402


def work(a):
    level, si, rs, sg, ib = a
    TT.COUPLED = level.startswith("c")
    st = TT.load_structures()[si]
    t0 = time.time()
    feas = []
    cap = float(os.environ.get("SCREEN_CAP", "1e9"))        # per-job wall cap (seconds)
    nodes = int(os.environ.get("SCREEN_NODES", "3000"))
    for b in ib:
        if time.time() - t0 > cap:
            return (R.job_name(level, si, rs, sg), len(ib), None, [], round(time.time() - t0, 1))
        box = [(F(x[0]), F(x[1])) for x in b]
        if TT.center_feasible(st, rs, sg, box, nodes):
            feas.append([[str(x[0]), str(x[1])] for x in box])
            break                     # one feasible centre suffices
    return (R.job_name(level, si, rs, sg), len(ib), len(feas) > 0, feas[:1], round(time.time() - t0, 1))


def main():
    sel = json.load(open(sys.argv[1]))
    level = sys.argv[2]
    procs = int(sys.argv[4]) if len(sys.argv) > 4 else 2
    ss = {r["job"]: r for r in json.load(open(os.path.join(HERE, "certs", "singles_summary.json")))}
    jobs = []
    skip = set()
    if len(sys.argv) > 5:                     # optional: log of an earlier partial screen
        for line in open(sys.argv[5]):
            skip.add(line.split()[0])
    for ent in sel:
        si, rs = ent[0], ent[1]
        want = set(ent[2]) if len(ent) > 2 else None      # optional sign filter, e.g. ["mp","pp"]
        rs = [tuple(r) for r in rs]
        N = len(rs)
        for sg in itertools.product((1, -1), repeat=N):
            if want is not None and "".join("p" if g > 0 else "m" for g in sg) not in want:
                continue
            if R.job_name(level, si, rs, sg) in skip:
                continue
            fl = [[b[0] for b in ss[R.job_name("singles", si, (rs[q],), (sg[q],))]["open"]] for q in range(N)]
            if any(not f for f in fl):
                continue
            ib = [list(p) for p in itertools.product(*fl)]
            # centre boxes first
            jobs.append((level, si, rs, sg, ib))
    with mp.get_context("fork").Pool(procs) as pool:
        res = []
        for r in pool.imap_unordered(work, jobs):
            res.append(r)
            print(r[0], "ib", r[1], {True: "FEAS", False: "nofeas", None: "capped"}[r[2]], r[4], "s", flush=True)
    json.dump(sorted(res), open(sys.argv[3], "w"), indent=0)


if __name__ == "__main__":
    main()
