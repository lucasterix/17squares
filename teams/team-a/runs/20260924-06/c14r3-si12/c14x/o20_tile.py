"""o20_tile.py -- NEW (worker c14-orbit20): tiling driver for pair/triple jobs of the strengthened
coupled relaxation (o20_bnb.bnb2), constant hole structure si.

A job (si, cells, signs, strong) tiles the tilt domain [MMIN, MMAX]^N in m = tan(t/2): an init^N
grid (default 4), each box refined by bisection of its widest side (ties: lowest index) down to
`depth`.  For every box: first a POINT test at the box centre (discovery: if the strengthened
relaxation is feasible at that tilt point the box is recorded open 'F' and not refined, because no
certificate can cover it); otherwise bnb2 over the box; a certified box is written as one JSON line
{"box", "tree"} to certs/<job>.jsonl.gz; an uncertified box at maximal depth is recorded open.
Symmetry option --sym01: for two T squares with the SAME cell and SAME sign the tilt domain is
symmetric under swapping them, so only boxes meeting {m0 <= m1} are processed (the swapped image of
a box is the box with coordinates exchanged; the verifier accepts a job as complete if the certified
boxes together with their swapped images tile the domain).  Resume: boxes already in the output are
skipped.  Usage:
  python3 o20_tile.py JOBNAME SI CELLS SIGNS [--init 4] [--depth 8] [--maxnodes 40000] [--sym01]
          [--secs 1100] [--zw 1/16]
env C14X_STRONG / C14X_AA_PAIRS select the strengthening (recorded in the job header)."""
import gzip
import itertools
import json
import os
import sys
import time
from fractions import Fraction as F

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import c14x_tile as TT          # noqa: E402
import o20_bnb                  # noqa: E402
import o20_strong               # noqa: E402
from c14x_geom import MMAX, MMIN   # noqa: E402

CERT = os.path.join(os.path.dirname(HERE), "certs_tile")


def main():
    a = sys.argv[1:]
    job, si, cells, signs = a[0], int(a[1]), a[2].split(","), [int(x) for x in a[3].split(",")]
    opt = {"--init": "4", "--depth": "8", "--maxnodes": "40000", "--secs": "1100", "--zw": "1/16", "--boxsecs": "150"}
    for k in list(opt):
        if k in a:
            opt[k] = a[a.index(k) + 1]
    sym = "--sym01" in a
    # [c14-orbit20-2 change] --half: process only boxes meeting {m0 <= m1} (the other half is obtained by a
    # checked renaming, e.g. D followed by the label swap for (+,-) jobs); --seed JOB[,JOB]: boxes certified
    # in those earlier jobs (same cells and signs, possibly another strengthening) count as done.
    half = "--half" in a
    boxfirst = "--box-first" in a
    # [c14-orbit20-2 change] --min-dep K: boxes at depth < K are split without a B&B attempt;
    # --no-point: with --box-first, the centre point test is made only at the maximal depth
    mindep = int(a[a.index("--min-dep") + 1]) if "--min-dep" in a else 0
    # [c14-orbit20-2 change] --region i0,i1,k0,k1: only boxes meeting the cell range [i0,i1) x [k0,k1) of the
    # 128 x 128 grid of the tilt domain are processed (others are left untouched, NOT marked done)
    region = [int(x) for x in a[a.index("--region") + 1].split(",")] if "--region" in a else None
    nopoint = "--no-point" in a
    seeds = a[a.index("--seed") + 1].split(",") if "--seed" in a else []
    init, depth, maxn, secs, zw = int(opt["--init"]), int(opt["--depth"]), int(opt["--maxnodes"]), float(opt["--secs"]), F(opt["--zw"])
    boxsecs = float(opt["--boxsecs"])
    os.makedirs(CERT, exist_ok=True)
    TT.COUPLED = True
    st = TT.load_structures()[si]
    regs = [(int(c[0]), c[1], int(c[2]), c[3]) for c in cells]
    N = len(regs)
    hdr = {"job": job, "si": si, "holes": st["holes"], "cells": cells, "signs": signs, "init": init, "depth": depth,
           "sym01": sym, "half": half, "seeds": seeds, "strong": sorted(o20_strong.STRONG),
           "aa_pairs": sorted(":".join(p) for p in o20_strong.AA_PAIRS), "ta_cores": sorted(o20_strong.TA_CORES)}
    hpath = os.path.join(CERT, job + ".header.json")
    if os.path.exists(hpath):
        old = json.load(open(hpath))
        assert {k: old[k] for k in hdr if k in old and k != "depth"} == {k: hdr[k] for k in hdr if k in old and k != "depth"}, "header mismatch on resume"
    json.dump(hdr, open(hpath, "w"))
    cpath = os.path.join(CERT, job + ".jsonl.gz")
    opath = os.path.join(CERT, job + ".open.jsonl")
    done = set()
    if os.path.exists(cpath):
        with gzip.open(cpath, "rt") as fh:
            for line in fh:
                done.add(tuple(tuple(x) for x in json.loads(line)["box"]))
    if os.path.exists(opath):
        for line in open(opath):
            done.add(tuple(tuple(x) for x in json.loads(line)["box"]))
    for sj in seeds:
        sh = json.load(open(os.path.join(CERT, sj + ".header.json")))
        assert sh["cells"] == cells and sh["signs"] == signs and sh.get("sym01", False) == sym, "seed job mismatch"
        with gzip.open(os.path.join(CERT, sj + ".jsonl.gz"), "rt") as fh:
            for line in fh:
                done.add(tuple(tuple(x) for x in json.loads(line)["box"]))
    t_end = time.time() + secs
    lpath = os.path.join(CERT, job + ".boxlog.jsonl")

    def blog(k, dep, status, nn, tb, pstat):
        # [c14-orbit20-2 change] per-box log (information only)
        with open(lpath, "a") as fh:
            fh.write(json.dumps({"box": [list(x) for x in k], "dep": dep, "status": status, "nodes": nn,
                                 "secs": round(time.time() - tb, 1), "point": pstat}) + "\n")
    stats = {"cert": 0, "open": 0, "F": 0, "skipped_done": 0}
    step = (MMAX - MMIN) / init

    def key(box):
        return tuple((str(x), str(y)) for x, y in box)

    def covered_done(box):
        return key(box) in done

    def rec(box, dep):
        if time.time() > t_end:
            return
        if (sym or half) and N == 2 and box[0][0] >= box[1][1] and box[0] != box[1]:
            return                                   # strictly below the diagonal: image of a processed box
        if region is not None:
            g = (MMAX - MMIN) / 128
            if not (box[0][0] < MMIN + region[1] * g and box[0][1] > MMIN + region[0] * g and
                    box[1][0] < MMIN + region[3] * g and box[1][1] > MMIN + region[2] * g):
                return
        k = key(box)
        if k in done:
            stats["skipped_done"] += 1
            return
        # [c14-orbit20-2 change] a box inside a done box (e.g. a seed job with a coarser grid) is done too
        if any(all(F(dd[i][0]) <= box[i][0] and box[i][1] <= F(dd[i][1]) for i in range(N)) for dd in done):
            stats["skipped_done"] += 1
            return
        # resume inside a box refined in an earlier run: go straight to the split
        inner = any(all(F(dd[i][0]) >= box[i][0] and F(dd[i][1]) <= box[i][1] for i in range(N)) for dd in done)
        if inner and dep < depth:
            wi = max(range(N), key=lambda i: box[i][1] - box[i][0])
            a_, b_ = box[wi]
            m_ = (a_ + b_) / 2
            for part in ((a_, m_), (m_, b_)):
                nb = list(box)
                nb[wi] = part
                rec(nb, dep + 1)
            return
        if dep < mindep:
            wi = max(range(N), key=lambda i: box[i][1] - box[i][0])
            a_, b_ = box[wi]
            m_ = (a_ + b_) / 2
            for part in ((a_, m_), (m_, b_)):
                nb = list(box)
                nb[wi] = part
                rec(nb, dep + 1)
            return
        mids = [(b[0] + b[1]) / 2 for b in box]
        tb = time.time()
        pstat = None
        if not boxfirst:
            pstat, tree, nn, feas = o20_bnb.bnb2(st, regs, [(m, m, g) for m, g in zip(mids, signs)],
                                                 max_nodes=maxn, zw=zw, want_point=True,
                                                 deadline=min(t_end, time.time() + boxsecs))
            if pstat == "feasible":
                with open(opath, "a") as fh:
                    fh.write(json.dumps({"box": [list(x) for x in k], "why": "F", "point": [str(m) for m in mids]}) + "\n")
                stats["F"] += 1
                blog(k, dep, "F", 0, tb, pstat)
                return
        status, tree, nn, feas = o20_bnb.bnb2(st, regs, [(b[0], b[1], g) for b, g in zip(box, signs)],
                                              max_nodes=maxn, zw=zw, deadline=min(t_end, time.time() + boxsecs))
        if status == "cert":
            with gzip.open(cpath, "at") as fh:
                fh.write(json.dumps({"box": [list(x) for x in k], "tree": tree}, separators=(",", ":")) + "\n")
            stats["cert"] += 1
            blog(k, dep, "cert", nn, tb, pstat)
            return
        if boxfirst and status == "feasible" and time.time() < t_end and (not nopoint or dep >= depth):
            # [c14-orbit20-2 change] --box-first: the centre point test (discovery) only after the box failed
            # with an LP-feasible leaf; a feasible centre stops the refinement (recorded 'F')
            pstat, _t, _n, _f = o20_bnb.bnb2(st, regs, [(m, m, g) for m, g in zip(mids, signs)],
                                              max_nodes=maxn, zw=zw, want_point=True,
                                              deadline=min(t_end, time.time() + boxsecs))
            if pstat == "feasible":
                with open(opath, "a") as fh:
                    fh.write(json.dumps({"box": [list(x) for x in k], "why": "F", "point": [str(m) for m in mids]}) + "\n")
                stats["F"] += 1
                blog(k, dep, "F", nn, tb, pstat)
                return
        blog(k, dep, status, nn, tb, pstat)
        if time.time() > t_end:
            return
        if dep >= depth:
            with open(opath, "a") as fh:
                fh.write(json.dumps({"box": [list(x) for x in k], "why": status}) + "\n")
            stats["open"] += 1
            return
        wi = max(range(N), key=lambda i: box[i][1] - box[i][0])
        a_, b_ = box[wi]
        m_ = (a_ + b_) / 2
        for part in ((a_, m_), (m_, b_)):
            nb = list(box)
            nb[wi] = part
            rec(nb, dep + 1)

    t0 = time.time()
    for cell in itertools.product(range(init), repeat=N):
        rec([(MMIN + c * step, MMIN + (c + 1) * step) for c in cell], 0)
    print(job, "cert", stats["cert"], "open", stats["open"], "F", stats["F"], "skipped", stats["skipped_done"],
          "secs %.0f" % (time.time() - t0), "TIMEOUT" if time.time() > t_end else "PASS-COMPLETE-RUN", flush=True)


if __name__ == "__main__":
    main()
