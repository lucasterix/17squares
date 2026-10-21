"""tile.py -- adaptive tiling of the tilt domain for one type class, with exact Farkas certificates.

Usage: /opt/homebrew/bin/python3 tile.py CLASS [N0] [MINW_DEN] [WORKERS]
  CLASS in const00, const01, const10, const11, switch0, switch1 (see JOINT_BUDGET.md sec. 4)
  N0: initial grid (m-interval [0, MMAX] cut into N0 equal parts; default 16)
  MINW_DEN: boxes narrower than MMAX/MINW_DEN are not split further (reported unresolved; default 1024)
Environment: TILE_NOREGIME=1 disables the F <= D pruning (every box goes to the LP); output then
in certs_full/ instead of certs/.  TILE_ROOTS_FROM=certs/CLASS.jsonl.gz (patch mode): the roots are
the 'regime' boxes of that weak run, no pruning, output in certs_patch/.
Output: certs/CLASS.jsonl.gz (one JSON record per box, including split records) and
        certs/CLASS.summary.json.
Box record: {"b": [s1, m0, m1, s2, n0, n1], "st": "inf"|"regime"|"split"|"unres"|"WITNESS", ...}
  "inf": "cert" = certificate tree of jlp.decide2 (sparse Farkas vectors keyed by row name);
  "regime": f1_lo + f2_lo > d + s (outside F <= D);
  "split": children listed by their boxes (the verifier checks they partition the parent);
  "unres": LP feasible at the minimum width; the LP point and its myR.py evaluation are stored.
A feasible LP point is always evaluated with myR.py at the rational frames of the box corners;
if every atom is <= 0 the record is "WITNESS" (an exact witness of R -- a major negative result).
Floats: none in any decision (the LP's float phase only proposes dual vectors that are verified
exactly in jlp.lp_feasible_fast).
"""
import sys
import os
import json
import gzip
import time
from fractions import Fraction as Fr
from multiprocessing import Pool

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import jlp as J        # noqa: E402
import myR             # noqa: E402

CLASSES = {
    "const00": ("const", 0, 0), "const01": ("const", 0, 1), "const10": ("const", 1, 0),
    "const11": ("const", 1, 1), "switch0": ("switch", None, 0), "switch1": ("switch", None, 1),
}


def frame(m, sigma):
    return (J.c_of(m), sigma * J.a_of(m))


NOREGIME = os.environ.get("TILE_NOREGIME") == "1"      # 1: run the LP on F > D boxes too
ROOTS_FROM = os.environ.get("TILE_ROOTS_FROM")          # patch mode: roots = the 'regime' boxes of a weak run
if ROOTS_FROM:
    NOREGIME = True
OUTDIR = "certs_patch" if ROOTS_FROM else ("certs_full" if NOREGIME else "certs")


def regime_out(T1, T2):
    if NOREGIME:
        return False
    return T1.f.lo + T2.f.lo > J.S + J.D


def test_point(tp, T1, T2, point):
    """Evaluate the LP point with myR at the four corner tilt pairs (rational frames)."""
    best = None
    for m1 in (T1.m0, T1.m1):
        for m2 in (T2.m0, T2.m1):
            sq1 = ((point[0], point[1]), frame(m1, T1.sigma))
            sq2 = ((point[2], point[3]), frame(m2, T2.sigma))
            atoms = myR.evaluate(sq1, sq2, tp["r"], J.breaks_for(tp, point))
            bad = myR.violated(atoms)
            tot = myR.total_excess(atoms)
            rec = {"m1": str(m1), "m2": str(m2), "nviol": len(bad), "total": str(tot),
                   "total_float": float(tot), "worst": [(b["name"], str(b["excess"])) for b in
                                                        sorted(bad, key=lambda t: -t["excess"])[:3]]}
            if best is None or tot < Fr(best["total"]):
                best = rec
            if not bad:
                return True, rec
    return False, best


def work(args):
    cls, box = args
    kind, k, r = CLASSES[cls]
    tp = J.make_type(kind, k=k, r=r)
    s1, a0, a1, s2, b0, b1 = box
    T1, T2 = J.Tilt(s1, Fr(a0), Fr(a1)), J.Tilt(s2, Fr(b0), Fr(b1))
    t0 = time.time()
    if regime_out(T1, T2):
        return {"b": box, "st": "regime"}
    st, data, stats = J.decide2(tp, T1, T2)
    if st == "infeasible":
        return {"b": box, "st": "inf", "lps": stats["lps"], "secs": round(time.time() - t0, 3), "cert": data}
    ok, rec = test_point(tp, T1, T2, data["point"])
    return {"b": box, "st": "WITNESS" if ok else "feas", "lps": stats["lps"],
            "point": [str(t) for t in data["point"]], "labels": data["labels"], "myR": rec}


def children(box):
    s1, a0, a1, s2, b0, b1 = box
    am, bm = (Fr(a0) + Fr(a1)) / 2, (Fr(b0) + Fr(b1)) / 2
    out = []
    for x0, x1 in ((Fr(a0), am), (am, Fr(a1))):
        for y0, y1 in ((Fr(b0), bm), (bm, Fr(b1))):
            out.append([s1, str(x0), str(x1), s2, str(y0), str(y1)])
    return out


def main():
    cls = sys.argv[1]
    N0 = int(sys.argv[2]) if len(sys.argv) > 2 else 16
    MINW = J.MMAX / (int(sys.argv[3]) if len(sys.argv) > 3 else 1024)
    workers = int(sys.argv[4]) if len(sys.argv) > 4 else 8
    kind = CLASSES[cls][0]
    grid = [J.MMAX * i / N0 for i in range(N0 + 1)]
    frontier = []
    for s1 in (1, -1):
        for i1 in range(N0):
            for s2 in (1, -1):
                for i2 in range(N0):
                    if kind == "const" and (-s1, i1) > (-s2, i2):
                        continue          # label-swap symmetry of the const types (JOINT_BUDGET.md 4.3)
                    frontier.append([s1, str(grid[i1]), str(grid[i1 + 1]), s2, str(grid[i2]), str(grid[i2 + 1])])
    if ROOTS_FROM:
        frontier = []
        with gzip.open(os.path.join(HERE, ROOTS_FROM), "rt") as fh:
            for line in fh:
                d = json.loads(line)
                if d.get("st") == "regime":
                    frontier.append(d["b"])
    os.makedirs(os.path.join(HERE, OUTDIR), exist_ok=True)
    path = os.path.join(HERE, OUTDIR, f"{cls}.jsonl.gz")
    counts = {"inf": 0, "regime": 0, "split": 0, "unres": 0, "WITNESS": 0}
    unresolved = []
    t0 = time.time()
    level = 0
    with gzip.open(path, "wt") as out, Pool(workers) as pool:
        out.write(json.dumps({"header": {"class": cls, "type": CLASSES[cls], "N0": N0, "MINW": str(MINW),
                                         "MMAX": str(J.MMAX), "s": str(J.S), "V": str(J.V),
                                         "roots": len(frontier), "noregime": NOREGIME,
                                         "roots_from": ROOTS_FROM}}) + "\n")
        while frontier:
            nxt = []
            for rec in pool.imap_unordered(work, [(cls, b) for b in frontier], chunksize=4):
                if rec["st"] == "feas":
                    box = rec["b"]
                    width = max(Fr(box[2]) - Fr(box[1]), Fr(box[5]) - Fr(box[4]))
                    if width > MINW:
                        ch = children(box)
                        out.write(json.dumps({"b": box, "st": "split", "ch": ch,
                                              "myR_best_total": rec["myR"]["total_float"]}) + "\n")
                        counts["split"] += 1
                        nxt += ch
                        continue
                    rec["st"] = "unres"
                    unresolved.append({k: rec[k] for k in ("b", "point", "labels", "myR")})
                if rec["st"] == "WITNESS":
                    print("WITNESS FOUND", rec["b"], flush=True)
                counts[rec["st"]] += 1
                out.write(json.dumps(rec) + "\n")
            level += 1
            print(f"{cls} level {level} done: {counts} next {len(nxt)} t={time.time() - t0:.0f}s", flush=True)
            frontier = nxt
    summ = {"class": cls, "N0": N0, "MINW": str(MINW), "counts": counts, "secs": round(time.time() - t0),
            "unresolved": unresolved}
    json.dump(summ, open(os.path.join(HERE, OUTDIR, f"{cls}.summary.json"), "w"), indent=1)
    print("DONE", cls, counts, flush=True)


if __name__ == "__main__":
    main()
