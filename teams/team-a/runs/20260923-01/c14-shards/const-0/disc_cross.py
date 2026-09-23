"""disc_cross.py -- FLOAT DISCOVERY ONLY (not evidence): for each cross pair of labelled
cells of one structure and each sign pair, test LP-feasibility of the decoupled (or coupled)
relaxation at point tilts (c14x_tile.center_feasible, the same test the tiler uses to flag
'F' boxes).  Output: JSON lines {pair, signs, feasible_points, tested}.
Usage: python3 disc_cross.py SI OUTFILE [coupled]"""
import itertools, json, os, sys, time
from fractions import Fraction as F
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import c14x_run as R
import c14x_tile as TT
si = int(sys.argv[1]); out = sys.argv[2]
TT.COUPLED = len(sys.argv) > 3 and sys.argv[3] == "coupled"
st = TT.load_structures()[si]
regs = R.labeled_regions(st)
def pts(reg, sg):
    fl = R.fleaves("", si, reg, sg)
    if len(fl) >= 8:            # whole domain (hole cell): a spread of tilts
        return [F(1, 64), F(1, 8), F(1, 4), F(35, 100), F(41, 100)]
    ms = set()
    for a, b in fl:
        a, b = F(a), F(b)
        ms.add((a + b) / 2)
        ms.add(b)
    return sorted(ms)
done = set()
if os.path.exists(out):
    for line in open(out):
        r = json.loads(line); done.add((tuple(map(tuple, r["pair"])), tuple(r["signs"])))
with open(out, "a") as fh:
    for a, b in itertools.combinations(regs, 2):
        for sg in itertools.product((1, -1), repeat=2):
            key = ((tuple(a), tuple(b)), sg)
            if key in done:
                continue
            t0 = time.time(); feas = []; n = 0
            for ma in pts(a, sg[0]):
                for mb in pts(b, sg[1]):
                    n += 1
                    st_, tr, nn = TT.solve_box(st, [a, b], [(ma, ma, sg[0]), (mb, mb, sg[1])], 3000, 0, stop_at_feasible=True)
                    if st_ == "feasible":
                        feas.append([str(ma), str(mb)])
            fh.write(json.dumps({"pair": [list(a), list(b)], "signs": list(sg), "feasible_points": feas,
                                 "tested": n, "secs": round(time.time() - t0, 1)}) + "\n")
            fh.flush()
