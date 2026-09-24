"""xa_replay.py -- auditor's exact replay of the c14-struct-decide certificates with
the auditor's own library xa_lib.py (no producer import).

Usage:
  python3 xa_replay.py LEVEL [PROCS]      LEVEL in singles | msingles | pairs | mpairs
Results are appended to xa_out/LEVEL.jsonl (one line per job; resumable: jobs already
present are skipped).  Pair levels need the corresponding single level done first
(F-domains are rebuilt from the auditor's own single results).

Checks per job:
  singles : every record's tree (all options of every disjunction, rows only from
            chosen options, exact interval Farkas / empty-box leaves); certified leaf
            boxes and the listed open boxes partition [MMIN, MMAX] exactly (1-D
            contiguity); F-domain = the open boxes.
  pairs   : only jobs listed complete are checked; every tree as above; the init boxes
            equal F(c1,s1) x F(c2,s2) built from the auditor's single results (or the
            full square if no init boxes); leaves lie in init boxes, have pairwise
            disjoint interiors (sweep) and their areas add up to each init box's area.
"""
import gzip
import json
import os
import sys
import time
from fractions import Fraction as Fr
import multiprocessing as mp

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import xa_lib as X   # noqa: E402

PROD = os.path.normpath(os.path.join(HERE, "..", "c14-struct-decide", "certs"))
OUT = os.path.join(HERE, "xa_out")

_ST = {}


def _init(moving):
    if moving:
        _ST["s"] = [X.pattern_struct(k) for k in X.moving_patterns()]
    else:
        _ST["s"] = [X.const_struct(list(r)) for r, _ in X.hole_orbits()]


def boxkey(b):
    return tuple((Fr(x[0]), Fr(x[1])) for x in b)


def partition_1d(ivs):
    ivs = sorted(ivs)
    if not ivs or ivs[0][0] != X.MMIN or ivs[-1][1] != X.MMAX:
        return False
    for (a, b), (c, d) in zip(ivs, ivs[1:]):
        if b != c:
            return False
    return all(a < b for a, b in ivs)


def disjoint_sweep(boxes):
    """2-D boxes ((x0,x1),(y0,y1)); True iff interiors pairwise disjoint."""
    ev = sorted(boxes, key=lambda b: b[0][0])
    active = []
    for b in ev:
        x0 = b[0][0]
        active = [a for a in active if a[0][1] > x0]
        for a in active:
            if a[1][0] < b[1][1] and b[1][0] < a[1][1] and a[0][0] < b[0][1] and b[0][0] < a[0][1]:
                return False
        active.append(b)
    return True


def area(b):
    r = Fr(1)
    for lo, hi in b:
        r *= hi - lo
    return r


def inside(a, B):
    return all(B[i][0] <= a[i][0] and a[i][1] <= B[i][1] for i in range(len(B)))


def run_job(args):
    level, js, fdom = args
    t0 = time.time()
    name = js["job"]
    si = js["si"]
    regions = [tuple(r) for r in js["regions"]]
    signs = js["signs"]
    st = _ST["s"][si]
    stats = {"leaves": 0, "splits": 0, "minmarg": None}
    try:
        single = level.endswith("singles")
        # open boxes: singles list [[m0, m1], tag]; pair jobs used only when complete
        if single:
            opens = [(Fr(o[0][0]), Fr(o[0][1])) for o in js["open"]]
        else:
            if js["open"]:
                return {"job": name, "checked": False, "complete": False, "why": "incomplete (not used)"}
        leaves = []
        path = os.path.join(PROD, name + ".jsonl.gz")
        if os.path.exists(path):
            with gzip.open(path, "rt") as fh:
                for line in fh:
                    rec = json.loads(line)
                    box = boxkey(rec["box"])
                    assert len(box) == len(regions)
                    inst = X.Inst(st, regions, rec["box"], signs)
                    X.check_tree(inst, rec["tree"], frozenset(), stats)
                    leaves.append(box)
        else:
            assert js.get("boxes", 0) == 0, "certificate file missing"
        assert len(set(leaves)) == len(leaves), "duplicate leaf boxes"
        if single:
            ivs = [b[0] for b in leaves] + opens
            assert partition_1d(ivs), "single: leaves + open boxes do not partition the domain"
            return {"job": name, "checked": True, "complete": len(opens) == 0,
                    "si": si, "region": list(regions[0]), "sign": signs[0],
                    "open": [[str(a), str(b)] for a, b in sorted(opens)],
                    "leaves": stats["leaves"], "boxes": len(leaves), "splits": stats["splits"],
                    "minmarg": None if stats["minmarg"] is None else float(stats["minmarg"]),
                    "secs": round(time.time() - t0, 1)}
        # pair: build the target region
        if "init_boxes" in js:
            got = set(boxkey(b) for b in js["init_boxes"])
            assert fdom is not None, "F-domain unavailable"
            prod = set()
            F1, F2 = fdom
            for a in F1:
                for b in F2:
                    prod.add((a, b))
            assert got == prod, "init boxes differ from the auditor's F-domain product"
            targets = sorted(got)
        else:
            targets = [tuple((X.MMIN, X.MMAX) for _ in regions)]
        assert disjoint_sweep(leaves), "leaf boxes overlap"
        acc = {t: Fr(0) for t in targets}
        for b in leaves:
            hit = [t for t in targets if inside(b, t)]
            assert len(hit) == 1, "leaf not inside exactly one target box"
            acc[hit[0]] += area(b)
        for t in targets:
            assert acc[t] == area(t), "leaves do not fill a target box"
        return {"job": name, "checked": True, "complete": True, "si": si,
                "regions": [list(r) for r in regions], "signs": signs,
                "leaves": stats["leaves"], "boxes": len(leaves), "splits": stats["splits"],
                "targets": len(targets),
                "minmarg": None if stats["minmarg"] is None else float(stats["minmarg"]),
                "secs": round(time.time() - t0, 1)}
    except AssertionError as e:
        return {"job": name, "checked": True, "complete": False, "FAIL": str(e)[:300]}


def load_done(path):
    done = {}
    if os.path.exists(path):
        with open(path) as fh:
            for line in fh:
                r = json.loads(line)
                done[r["job"]] = r
    return done


def main():
    level = sys.argv[1]
    procs = int(sys.argv[2]) if len(sys.argv) > 2 else 4
    moving = level.startswith("m")
    os.makedirs(OUT, exist_ok=True)
    outp = os.path.join(OUT, level + ".jsonl")
    done = load_done(outp)
    with open(os.path.join(PROD, level + "_summary.json")) as fh:
        summ = json.load(fh)
    fd = {}
    if not level.endswith("singles"):
        sl = ("m" if moving else "") + "singles"
        for r in load_done(os.path.join(OUT, sl + ".jsonl")).values():
            if r.get("checked") and "FAIL" not in r:
                fd[(r["si"], tuple(r["region"]), r["sign"])] = [(Fr(a), Fr(b)) for a, b in r["open"]]
    args = []
    for js in summ:
        if js["job"] in done:
            continue
        fdom = None
        if "init_boxes" in js:
            ks = [(js["si"], tuple(r), g) for r, g in zip(js["regions"], js["signs"])]
            if all(k in fd for k in ks):
                fdom = [[a for a in fd[k]] for k in ks]
        args.append((level, js, fdom))
    # largest jobs first
    args.sort(key=lambda a: -a[1].get("farkas_leaves", a[1].get("boxes", 0)))
    print(f"{level}: {len(summ)} jobs, {len(done)} already done, {len(args)} to run", flush=True)
    ctx = mp.get_context("fork")
    t0 = time.time()
    nfail = 0
    with ctx.Pool(procs, initializer=_init, initargs=(moving,)) as pool, open(outp, "a") as out:
        for k, r in enumerate(pool.imap_unordered(run_job, args, chunksize=1)):
            out.write(json.dumps(r) + "\n")
            out.flush()
            if "FAIL" in r:
                nfail += 1
                print("FAIL", r["job"], r["FAIL"], flush=True)
            if k % 50 == 0:
                print(f"  {k + 1}/{len(args)}  {time.time() - t0:.0f}s", flush=True)
    print(f"{level}: finished, failures {nfail}, {time.time() - t0:.0f}s", flush=True)


if __name__ == "__main__":
    main()
