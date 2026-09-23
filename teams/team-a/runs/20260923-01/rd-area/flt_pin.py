"""HEURISTIC float discovery only.  Minimum of the weighted band integral for a square whose
centre x-coordinate is pinned to [xlo, xhi] (y free, both orientations)."""
import math, sys, json
from flt_wopt import orbits, orbit_areas, val, s, d, h, V

def w_of(t): t = math.radians(t); return math.cos(t) + math.sin(t)

def load(fn):
    D = json.load(open(fn)); m = D["m"]; keys, idx = orbits(m)
    return m, idx, len(keys), D["x"]

def pin_min(x, t, xlo, xhi, m, idx, no, nx=6, ny=40):
    best = (9, None)
    for sg in (1, -1):
        cands = []
        for i in range(nx+1):
            cx = xlo + (xhi-xlo)*i/nx
            for j in range(ny):
                cy = s*j/ny
                cands.append((val(x, orbit_areas(sg*t, cx, cy, m, idx, no)), (cx, cy)))
        cands.sort()
        for v0, c in cands[:4]:
            step = s/ny
            while step > 1e-5:
                imp = False
                for dx, dy in ((step,0),(-step,0),(0,step),(0,-step),(step,step),(-step,-step),(step,-step),(-step,step)):
                    nc = (min(max(c[0]+dx, xlo), xhi), c[1]+dy)
                    v = val(x, orbit_areas(sg*t, nc[0], nc[1], m, idx, no))
                    if v < v0: v0, c, imp = v, nc, True
                if not imp: step /= 2
            if v0 < best[0]: best = (v0, (sg, c))
    return best

if __name__ == "__main__":
    fn = sys.argv[1]; T = float(sys.argv[2])
    m, idx, no, x = load(fn)
    beta = 1/w_of(T)
    for t in [T, T-0.1, T-0.3]:
        b = 1/w_of(t)
        pins = [(1+b/2, V-1-2*beta-b/2), (1+beta+b/2, V-1-beta-b/2), (1+2*beta+b/2, V-1-b/2)]
        res = []
        for (lo, hi) in pins:
            if lo > hi: res.append(None); continue
            v, arg = pin_min(x, t, lo, hi, m, idx, no)
            res.append(round(v, 4))
        print(f"T={T} chain tilt {t}: pinned minima {res}", flush=True)
