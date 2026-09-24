"""DISCOVERY: margin map over a grid of the fundamental domain F' = {Lam <= x <= y <= V - x}.
For each grid point and cluster, the smallest rho in RHOS certified at point tilts (floats propose, exact
leaves).  Output: one JSON line per (point, cluster, tilt) appended to the given file (checkpointing)."""
import sys, json, time, os
from fractions import Fraction as F
import scan_rho as S
import fd_core as C

RHOS = [F(x, 100) for x in (50, 49, 48, 47, 46, 45, 44, 42, 40)]

def smallest(P, cl, m, sg, budget):
    # scan downward from 1/2; stop at the first failure
    best = (None, None)
    for rho in RHOS:
        r, n = S.try_rho(P, rho, cl, m, sg, budget)
        if r != "C":
            break
        best = (float(rho), n)
    return best

if __name__ == "__main__":
    out = sys.argv[1]; xs = [F(v) for v in sys.argv[2].split(",")]; step = F(sys.argv[3])
    done = set()
    if os.path.exists(out):
        for line in open(out):
            d = json.loads(line); done.add((d["P"][0], d["P"][1], d["cl"], d["m"]))
    Lam = C.EL + F(1843, 5000)
    for x in xs:
        y = x
        while x + y <= C.V:
            P = (x, y)
            for cl, ms in (("A", ["0"]), ("Z", ["0"]), ("T1", ["1/128", "1/8", "41421/100000"]),
                           ("T2", ["1/8"])):
                for m in ms:
                    k = (float(x), float(y), cl, m)
                    if k in done:
                        continue
                    t0 = time.time()
                    rho, n = smallest(P, cl, F(m) if m != "0" else None, 1, 1500)
                    with open(out, "a") as fh:
                        fh.write(json.dumps({"P": [float(x), float(y)], "cl": cl, "m": m, "rho": rho, "nodes": n,
                                             "t": round(time.time() - t0, 1)}) + "\n")
            y += step
