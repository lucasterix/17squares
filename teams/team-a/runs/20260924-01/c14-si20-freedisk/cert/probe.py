import sys, time
from fractions import Fraction as F
import fd_core as C, fd_run as R, fd_bnb as B
px, py, rho = F(sys.argv[1]), F(sys.argv[2]), F(sys.argv[3])
P = (px, py)
near = R.near_cells(P)
def job(name, cells, ts, tilts, budget):
    t0 = time.time()
    cert, st, n = R.run_job(P, rho, cells, ts, tilts, budget)
    print("  %-22s %s nodes %d %.1fs" % (name, st, n, time.time() - t0), flush=True)
print("P", float(px), float(py), "rho", float(rho), "near", len(near))
for spec in sys.argv[4:]:
    if spec == "A": job("A", near, (), {}, 3000)
    elif spec == "Z": job("Z", near, (1, 2), None, 3000)
    else:
        i, m, sg = spec.split(":")
        i = int(i); m = F(m); sg = int(sg)
        cells = sorted(set(near) | set(R.NB_T1 if i == 1 else R.NB_T2))
        job("T%d m=%s sg=%d" % (i, m, sg), cells, (i,), {i: C.Tilt(m, m, sg)}, 3000)
