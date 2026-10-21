"""HEURISTIC float discovery only: float minimum of the W-integral for a rational weight file,
over a list of tilts, by multi-start local search (used to choose certificate thresholds)."""
import sys, json, math
from fractions import Fraction as Fr
from rd_kernel import weight_from_orbits, to_float_weight, rect, weighted_integral, S, D, H
from flt_wopt import orbits, orbit_areas, val

def load(fn):
    J = json.load(open(fn)); m = J["m"]
    X = weight_from_orbits(m, {tuple(k): Fr(v) for k, v in zip(J["keys"], J["orbit_values"])})
    return m, X

def fmin(Xf, t, ngrid=20, keep=6):
    s, d, h = float(S), float(D), float(H)
    best = (9, None)
    for sg in (1, -1):
        cands = []
        tt = math.radians(sg * t); c, q = math.cos(tt), math.sin(tt)
        def F(cx, cy):
            return weighted_integral(rect((cx, cy), c, q, 0.5), Xf, s, d, h)
        for i in range(ngrid):
            for j in range(ngrid):
                cx, cy = s * (i + 0.5) / ngrid, s * (j + 0.5) / ngrid
                cands.append((F(cx, cy), (cx, cy)))
        cands.sort()
        for v0, cc in cands[:keep]:
            step = s / ngrid / 2
            while step > 1e-6:
                imp = False
                for dx, dy in ((step,0),(-step,0),(0,step),(0,-step),(step,step),(-step,-step),(step,-step),(-step,step)):
                    nc = (cc[0]+dx, cc[1]+dy); v = F(*nc)
                    if v < v0: v0, cc, imp = v, nc, True
                if not imp: step /= 2
            if v0 < best[0]: best = (v0, (sg, cc))
    return best

if __name__ == "__main__":
    fn = sys.argv[1]; tilts = [float(v) for v in sys.argv[2].split(",")]
    m, X = load(fn); Xf = to_float_weight(X)
    for t in tilts:
        v, arg = fmin(Xf, t)
        print(f"t={t}: float min {v:.5f} at {arg}", flush=True)
