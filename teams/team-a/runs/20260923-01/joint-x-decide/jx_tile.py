"""jx_tile.py -- adaptive tiling of the tilt domain for the R AND X linear relaxation.

For each class (column type, r) the tilt domain of the two remaining squares is
{(sigma_1, m_1, sigma_2, m_2)} with sigma in {+1,-1}, m = tan(|t|/2) in [0, MMAX]
(MMAX = 0.41422 > sqrt2 - 1 covers every unsigned tilt in [0, pi/4]).  Initial grid:
N cells per square and sign.  Symmetric classes (both squares in the same
component, all but 'SW') process only cell pairs with key(cell_1) <= key(cell_2),
key = (sigma, index); the mirror pairs are covered by relabelling the squares.
Every processed pair is split into four quadrants (bisecting both m-ranges) until
it is (a) outside the regime F <= D (f1_lo + f2_lo > D), or (b) infeasible for the
LP relaxation with a certificate tree, or (c) the depth limit is reached
(unresolved; a feasible LP point is reported).

Output (directory certs/): <class>.jsonl.gz, one record per leaf box pair:
  {"s1","a1","b1","s2","a2","b2","st": "inf"|"outF"|"open", "cert": tree, ...}
and tiling_summary.json (per class: counts, covered fractions, open boxes).

Usage: /opt/homebrew/bin/python3 jx_tile.py [--classes C1c:3,SW:0,...|all] [--N 8]
       [--depth 6] [--procs 4] [--scale official|alt] [--nodes 20000]
"""
import sys, os, json, gzip, time, argparse
from fractions import Fraction as Fr
from multiprocessing import Pool
import jx_lp as J

HERE = os.path.dirname(os.path.abspath(__file__))


def job(args):
    ct, r, s, (s1, a1, b1), (s2, a2, b2), depth, nodes, mode, ffilter = args
    sc = J.Sc(Fr(s))
    cl = J.make_class(ct, r, sc, mode)
    T = [J.Tilt(s1, Fr(a1), Fr(b1)), J.Tilt(s2, Fr(a2), Fr(b2))]
    rec = {"s1": s1, "a1": a1, "b1": b1, "s2": s2, "a2": a2, "b2": b2, "depth": depth}
    Dreg = sc.s + sc.d
    if ffilter and T[0].f.lo + T[1].f.lo > Dreg:
        rec["st"] = "outF"
        return rec
    t0 = time.time()
    st, data, stats = J.decide(cl, T, max_nodes=nodes)
    rec["secs"] = round(time.time() - t0, 3)
    rec["nodes"] = stats["nodes"]
    if st == "infeasible":
        rec["st"] = "inf"
        rec["cert"] = data
    else:
        rec["st"] = "open"
        rec["why"] = st
        if st == "feasible":
            rec["point"] = [str(t) for t in data[0]]
            rec["opts"] = data[1]
    return rec


def run_jobs(todo, procs):
    """Run all jobs; robust to a worker process dying (BrokenProcessPool): the executor is
    recreated and every job without a result is resubmitted (jobs are deterministic)."""
    from concurrent.futures import ProcessPoolExecutor, as_completed
    from concurrent.futures.process import BrokenProcessPool
    pending = list(range(len(todo)))
    results = {}
    while pending:
        try:
            with ProcessPoolExecutor(max_workers=procs) as ex:
                futs = {ex.submit(job, todo[i]): i for i in pending}
                for fu in as_completed(futs):
                    results[futs[fu]] = fu.result()
        except BrokenProcessPool:
            print("  worker lost; resubmitting", len(todo) - len(results), "jobs", flush=True)
        pending = [i for i in range(len(todo)) if i not in results]
    return [results[i] for i in range(len(todo))]


def quads(rec, symmetric):
    s1, a1, b1, s2, a2, b2 = (rec[k] for k in ("s1", "a1", "b1", "s2", "a2", "b2"))
    m1 = str((Fr(a1) + Fr(b1)) / 2)
    m2 = str((Fr(a2) + Fr(b2)) / 2)
    out = []
    for x in ((a1, m1), (m1, b1)):
        for y in ((a2, m2), (m2, b2)):
            out.append(((s1,) + x, (s2,) + y))
    return out


def initial(ct, N, symmetric):
    cells = [(sg, str(J.MMAX * i / N), str(J.MMAX * (i + 1) / N), i) for sg in (-1, 1) for i in range(N)]
    pairs = []
    for c1 in cells:
        for c2 in cells:
            if symmetric and (c1[0], c1[3]) > (c2[0], c2[3]):
                continue
            pairs.append((c1[:3], c2[:3]))
    return pairs


def run_class(ct, r, N, depth, procs, scale, nodes, outdir, mode="X", ffilter=True):
    symmetric = J.make_class(ct, r, J.Sc(Fr(scale)), mode)["same"]
    todo = [(ct, r, scale, p1, p2, 0, nodes, mode, ffilter) for p1, p2 in initial(ct, N, symmetric)]
    leaves = []
    t0 = time.time()
    while todo:
        nxt = []
        for rec in run_jobs(todo, procs):
            if rec["st"] == "open" and rec["depth"] < depth:
                for p1, p2 in quads(rec, symmetric):
                    nxt.append((ct, r, scale, p1, p2, rec["depth"] + 1, nodes, mode, ffilter))
            else:
                leaves.append(rec)
        todo = nxt
    fn = os.path.join(outdir, f"{ct}_r{r}{'' if mode == 'X' else '_' + mode}.jsonl.gz")
    with gzip.open(fn, "wt") as fh:
        for rec in sorted(leaves, key=lambda t: (t["s1"], Fr(t["a1"]), t["s2"], Fr(t["a2"]), Fr(t["b1"]))):
            fh.write(json.dumps(rec, separators=(",", ":")) + "\n")
    tot = (2 * J.MMAX) ** 2 if not symmetric else None
    area = {"inf": Fr(0), "outF": Fr(0), "open": Fr(0)}
    for rec in leaves:
        area[rec["st"]] += (Fr(rec["b1"]) - Fr(rec["a1"])) * (Fr(rec["b2"]) - Fr(rec["a2"]))
    alla = sum(area.values())
    opens = [{k: rec[k] for k in ("s1", "a1", "b1", "s2", "a2", "b2", "depth", "why")} for rec in leaves if rec["st"] == "open"]
    summ = {"class": f"{ct}:r{r}" + ("" if mode == "X" else ":" + mode), "scale_s": scale, "mode": mode,
            "F_filter": ffilter, "symmetric": symmetric, "leaves": len(leaves),
            "inf": sum(1 for t in leaves if t["st"] == "inf"),
            "outF": sum(1 for t in leaves if t["st"] == "outF"),
            "open": len(opens),
            "frac_inf": float(area["inf"] / alla), "frac_outF": float(area["outF"] / alla),
            "frac_open": float(area["open"] / alla),
            "max_nodes": max([t.get("nodes", 0) for t in leaves], default=0),
            "secs": round(time.time() - t0, 1), "open_boxes": opens[:40],
            "file": os.path.relpath(fn, HERE)}
    return summ


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--classes", default="all")
    ap.add_argument("--N", type=int, default=8)
    ap.add_argument("--depth", type=int, default=6)
    ap.add_argument("--procs", type=int, default=4)
    ap.add_argument("--scale", default="official")
    ap.add_argument("--nodes", type=int, default=20000)
    ap.add_argument("--out", default="certs")
    ap.add_argument("--mode", default="X")
    ap.add_argument("--noF", action="store_true", help="do not use the F <= D regime filter")
    a = ap.parse_args()
    scale = "3937/4000" if a.scale == "official" else "12303/12500"
    outdir = os.path.join(HERE, a.out)
    os.makedirs(outdir, exist_ok=True)
    if a.classes == "all":
        classes = [(ct, r) for ct in J.COLTYPES for r in range(4)]
    else:
        classes = [(t.split(":")[0], int(t.split(":")[1])) for t in a.classes.split(",")]
    sfile = os.path.join(outdir, "tiling_summary.json")
    summary = json.load(open(sfile)) if os.path.exists(sfile) else {}
    for ct, r in classes:
        s = run_class(ct, r, a.N, a.depth, a.procs, scale, a.nodes, outdir, a.mode, not a.noF)
        s.update({"N": a.N, "depth_limit": a.depth, "node_budget": a.nodes})
        summary[s["class"]] = s
        json.dump(summary, open(sfile, "w"), indent=1)
        print(f"{s['class']:8s} leaves={s['leaves']:5d} inf={s['inf']:5d} outF={s['outF']:4d} open={s['open']:4d}"
              f" frac_open={s['frac_open']:.4f} secs={s['secs']}", flush=True)


if __name__ == "__main__":
    main()
