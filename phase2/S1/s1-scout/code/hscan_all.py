"""p2-s1-scout (S1.3 cost input): ALL-CLASS closure of hybrid nodes for a coordinate pose set (FLOAT).
For pose points p0 = r*d (|d|_inf = 1) and fibre radius D: the largest P-box half-width h = a*r on the descending grid
a in AGRID for which hybrid2.node closes in ALL 32 first-order classes (LINBOX=1), with the arb row-Hessian bounds of
radius max(D, r + h) (hessbox_scout) times HINF (default 1.05 = 5 % Hessian reserve).  Classes are tried hardest-first
(adaptive order), so failing grid values are cheap.  alpha = h*/r feeds the node-count model.
Usage: hscan_all.py <Pname> <radii comma> <ndir_extra_random> <D> <out.jsonl> [HINF] [seed] [dirs: 'coord'|'soft']"""
import sys, os, json, time
import numpy as np
sys.dont_write_bytecode = True
os.environ["LINBOX"] = "1"
from chartfloat import CLASS_LIST
import fbootstrap as FB
import hybrid2 as H2
from fibre import CANDIDATES

AGRID = [0.45, 0.4, 0.35, 0.3, 0.25, 0.2, 0.15, 0.1, 0.05, 0.0]
Pname = sys.argv[1]
radii = [float(r) for r in sys.argv[2].split(",")]
nextra, D, outfn = int(sys.argv[3]), float(sys.argv[4]), sys.argv[5]
HINF = float(sys.argv[6]) if len(sys.argv) > 6 else 1.05
seed = int(sys.argv[7]) if len(sys.argv) > 7 else 0
P = CANDIDATES[Pname]
k = len(P)
rng = np.random.default_rng(seed)
dirs = []
for i in range(k):
    for s in (1, -1):
        d = np.zeros(k); d[i] = s; dirs.append(d)
for _ in range(nextra):
    d = rng.uniform(-1, 1, k); dirs.append(d / np.abs(d).max())
order = list(range(len(CLASS_LIST)))
t0 = time.process_time()
HCACHE = {}


def hb(r):
    key = round(r, 6)
    if key not in HCACHE:
        HCACHE[key] = {rid: HINF * M for rid, M in FB.actual_hess(r).items()}
    return HCACHE[key]


def closes(p0, h):
    global order
    out = H2.node(P, p0, D, order, hb(max(D, np.abs(p0).max() + h)), h=h)
    if all(o["closed"] for o in out) and len(out) == len(order):
        return True, None
    bad = out[-1]["cls"]
    order = [bad] + [c for c in order if c != bad]
    return False, bad


with open(outfn, "a") as fh:
    for r in radii:
        for d in dirs:
            p0 = r * d
            tp = time.process_time()
            astar, fails = None, []
            for a in AGRID:
                ok, bad = closes(p0, a * r)
                if ok:
                    astar = a
                    break
                fails.append((a, bad))
            rec = dict(P=Pname, r=r, dir=d.tolist(), D=D, HINF=HINF, hess="actual x HINF", classes="all32",
                       alpha=astar, hstar=None if astar is None else astar * r, fails=fails,
                       cpu=time.process_time() - tp, status="FLOAT")
            fh.write(json.dumps(rec) + "\n"); fh.flush()
            print("%s r %.3f dir %s D %.3f alpha %s (fails: %s) cpu %.0fs total %.0fs" % (
                Pname, r, np.round(d, 2), D, astar, ",".join("%.2f:c%d" % f for f in fails[:4]),
                rec["cpu"], time.process_time() - t0), flush=True)
