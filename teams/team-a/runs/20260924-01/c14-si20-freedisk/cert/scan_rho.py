"""DISCOVERY: for a point P and a cluster, find (by bisection over a few rho values) the smallest rho at which
the generator certifies, at point tilts.  Prints the margin map used to design the p-box tiling."""
import sys, time
from fractions import Fraction as F
import fd_bnb as B, fd_core as C

CL = {
    "A": ([c for c in C.CELLS], ()),
    "T1": ([(0, 0), (0, 1), (0, 2), (1, 0), (2, 0), (1, 2), (2, 1)], (1,)),
    "T2": ([(3, 3), (3, 2), (3, 1), (2, 3), (1, 3), (1, 2), (2, 1)], (2,)),
    "Z": ([c for c in C.CELLS], (1, 2)),
}

def try_rho(P, rho, cl, m, sg, budget=4000):
    cells, ts = CL[cl]
    if cl == "Z":
        tilts = None
    elif ts:
        tilts = {ts[0]: C.Tilt(m, m, sg)}
    else:
        tilts = {}
    g = B.Gen(P, rho, tilts, {"aa"}, max_nodes=budget, cells=cells, ts=ts)
    try:
        g.run(); return "C", g.nodes
    except ValueError:
        return "O", g.nodes
    except TimeoutError:
        return "B", g.nodes

if __name__ == "__main__":
    px, py = F(sys.argv[1]), F(sys.argv[2])
    cl = sys.argv[3]
    ms = [F(x) for x in sys.argv[4].split(",")]
    sg = int(sys.argv[5]) if len(sys.argv) > 5 else 1
    rhos = [F(x, 100) for x in (50, 49, 48, 47, 46, 45, 44, 42, 40)]
    for m in ms:
        t0 = time.time(); last = None
        for rho in rhos:
            r, n = try_rho((px, py), rho, cl, m, sg)
            if r != "C":
                break
            last = (rho, n)
        print("P=(%s,%s) %s m=%s sg=%d: smallest certified rho %s (fail at %s: %s) %.1fs" % (
            float(px), float(py), cl, m, sg, None if last is None else float(last[0]), float(rho), r, time.time() - t0), flush=True)
