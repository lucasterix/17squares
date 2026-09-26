"""p2-s1-scout: scan of hybrid-node closure over the P0a plane (FLOAT).
For p0 on sup-norm rings |p0|_inf = r (8 or more angles) and fibre radius D: largest closable P-box half-width
h*(p0) (bisection on h in [0, r/2]) for the given classes.  alpha = h*/r predicts the B&B box size.
Usage: hybrid_scan.py <radii> <nang> <D> <classes> <out.jsonl>"""
import sys, json, time
import numpy as np
sys.dont_write_bytecode = True
from chartfloat import CLASS_LIST, load_hess_bounds
from fbootstrap import hess_at
from hybrid import node

radii = [float(r) for r in sys.argv[1].split(",")]
nang = int(sys.argv[2]); D = float(sys.argv[3])
cls = list(range(len(CLASS_LIST))) if sys.argv[4] == "all" else [int(c) for c in sys.argv[4].split(",")]
out = sys.argv[5]
HB100, _ = load_hess_bounds("../data/hess_bounds_1_100.json")
HB17, _ = load_hess_bounds("../data/hess_bounds_17_1000.json")
t0 = time.process_time()


def closes(tb, p7, h):
    HB = hess_at(max(D, abs(tb) + h, abs(p7) + h), HB100, HB17)
    res = node(tb, p7, D, cls, HB, h=h)
    return all(o["closed"] for o in res) and len(res) == len(cls)


with open(out, "a") as fh:
    for r in radii:
        for ia in range(nang):
            a = 2 * np.pi * ia / nang
            tb, p7 = np.cos(a), np.sin(a)
            sc = r / max(abs(tb), abs(p7)); tb *= sc; p7 *= sc
            c0 = closes(tb, p7, 0.0)
            hstar = 0.0
            if c0:
                lo, hi = 0.0, 0.5 * r
                if closes(tb, p7, hi):
                    lo = hi
                else:
                    for _ in range(6):
                        mid = 0.5 * (lo + hi)
                        if closes(tb, p7, mid):
                            lo = mid
                        else:
                            hi = mid
                hstar = lo
            rec = dict(r=r, angle_deg=float(np.degrees(a)), tb=tb, p7=p7, D=D, classes=cls, closed_h0=c0,
                       hstar=hstar, alpha=hstar / r, cpu=time.process_time() - t0, status="FLOAT")
            fh.write(json.dumps(rec) + "\n"); fh.flush()
            print("r %.3f ang %5.1f tb %+.4f p7 %+.4f D %.3f  closed(h=0) %s  h* %.2e  alpha %.3f  cpu %.0fs" % (
                r, np.degrees(a), tb, p7, D, c0, hstar, hstar / r, time.process_time() - t0), flush=True)
