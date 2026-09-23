"""disc_pairs.py (mov-d shard, DISCOVERY ONLY, floats; not evidence).
For each open (not closed) pair of open cells of the given si that occurs in an open 3-multiset,
and each sign pair whose singles are both incomplete, test the decoupled LP relaxation at the
centre tilt of every F-domain initial box (c14x_tile.center_feasible, float simplex).
Output: one JSON line per (si, pair, signs): number of initial boxes and of centre-feasible ones.
usage: disc_pairs.py SI OUT.jsonl [--coupled]"""
import itertools, json, os, sys, time
from fractions import Fraction as F
import multiprocessing as mp
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import plan as P, c14x_run as R, c14x_tile as TT
si = int(sys.argv[1]); out = sys.argv[2]
TT.COUPLED = "--coupled" in sys.argv
st = TT.load_patterns()[si]
def work(a):
    rs, sg, boxes = a
    t0 = time.time(); nf = 0
    for b in boxes:
        if TT.center_feasible(st, [tuple(r) for r in rs], list(sg), [(F(x[0]), F(x[1])) for x in b], 3000):
            nf += 1
    return {"si": si, "pair": [R.reg_code(r) for r in rs], "regions": [list(r) for r in rs], "signs": list(sg),
            "boxes": len(boxes), "feasible_centres": nf, "secs": round(time.time() - t0, 1)}
if __name__ == "__main__":
    cells, openc, tr = P.analyse(si)
    tasks = []
    for a, b in itertools.combinations_with_replacement(openc, 2):
        if P.fam_closed(si, (a, b)): continue
        if not any(a in t and b in t and (a != b or t.count(a) >= 2) for t in tr): continue
        for sg in itertools.product((1, -1), repeat=2):
            if P.scomplete(si, a, sg[0]) or P.scomplete(si, b, sg[1]): continue
            if P.jdone("mpairs", si, (a, b), sg): continue
            fa = R.fleaves("m", si, a, sg[0]); fb = R.fleaves("m", si, b, sg[1])
            tasks.append(((a, b), sg, [list(p) for p in itertools.product(fa, fb)]))
    print(len(tasks), "tasks", flush=True)
    with mp.get_context("fork").Pool(2) as pool, open(out, "w") as fh:
        for r in pool.imap_unordered(work, tasks):
            fh.write(json.dumps(r) + "\n"); fh.flush()
