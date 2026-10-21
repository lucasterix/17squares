"""disc_coupled.py -- FLOAT DISCOVERY ONLY (not evidence): for si 20, test the COUPLED
relaxation at the point tilts where the decoupled relaxation was LP-feasible
(disc_cross_20.jsonl), one representative per orbit of the symmetry group {id,D,H,DH}
acting on (cell pair, signs).  Output JSON lines.
Usage: python3 disc_coupled.py OUTFILE [maxpts]"""
import json, os, sys, time
from fractions import Fraction as F
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import c14x_tile as TT
TT.COUPLED = True
si = 20
st = TT.load_structures()[si]
out = sys.argv[1]; maxpts = int(sys.argv[2]) if len(sys.argv) > 2 else 4
def img(cell, sg, D, H):
    ix, lx, iy, ly = cell
    f = lambda l: {"1": "2", "2": "1", "B": "B"}[l] if H else l
    lx, ly = f(lx), f(ly)
    if D:
        lx, ly = ly, lx; sg = -sg
    return (ix, lx, iy, ly), sg
seen = set()
recs = [json.loads(l) for l in open(os.path.join(HERE, "disc_cross_20.jsonl"))]
done = set()
if os.path.exists(out):
    for l in open(out):
        r = json.loads(l); done.add(json.dumps([r["pair"], r["signs"]]))
with open(out, "a") as fh:
    for r in recs:
        if not r["feasible_points"]:
            continue
        a, b = tuple(r["pair"][0]), tuple(r["pair"][1])
        key = None
        orbit = set()
        for D in (0, 1):
            for H in (0, 1):
                ca, sa = img(a, r["signs"][0], D, H)
                cb, sb = img(b, r["signs"][1], D, H)
                orbit.add(tuple(sorted([(ca, sa), (cb, sb)])))
        rep = min(orbit)
        if rep in seen:
            continue
        seen.add(rep)
        if json.dumps([r["pair"], r["signs"]]) in done:
            continue
        pts = r["feasible_points"]
        step = max(1, len(pts) // maxpts)
        test = pts[::step][:maxpts]
        t0 = time.time(); feas = []
        for ma, mb in test:
            s_, tr, nn = TT.solve_box(st, [a, b], [(F(ma), F(ma), r["signs"][0]), (F(mb), F(mb), r["signs"][1])], 3000, 0, stop_at_feasible=True)
            if s_ == "feasible":
                feas.append([ma, mb])
            elif s_ == "open":
                feas.append([ma, mb, "open(node limit)"])
        fh.write(json.dumps({"pair": r["pair"], "signs": r["signs"], "coupled_feasible": feas,
                             "tested": len(test), "orbit_size": len(orbit), "secs": round(time.time() - t0, 1)}) + "\n")
        fh.flush()
