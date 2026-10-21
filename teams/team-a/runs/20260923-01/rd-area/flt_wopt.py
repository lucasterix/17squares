"""HEURISTIC float discovery only (never evidence).
Optimise a D4-symmetric piecewise-constant phase density nu on the band cell I^2 = [d,s]^2
(m x m sub-cells) to maximise min over tilts in a list and all centres of E_nu[N],
by column generation (continuous local best responses) + multiplicative-weights game solve.
Output: orbit densities (relative to uniform = 1)."""
import math, sys, json, random
from flt_area import square, clip, parea
V = 11689/2500; s = 3937/4000; d = V - 4*s; h = s - d

def orbits(m):
    orb = {}
    for i in range(m):
        for j in range(m):
            imgs = []
            for (a, b) in ((i, j), (j, i)):
                for (x, y) in ((a, b), (m-1-a, b), (a, m-1-b), (m-1-a, m-1-b)):
                    imgs.append((x, y))
            key = min(imgs)
            orb.setdefault(key, set()).update(imgs)
    keys = sorted(orb)
    idx = {}
    for o, k in enumerate(keys):
        for c in orb[k]: idx[c] = o
    return keys, idx

def orbit_areas(t_deg, cx, cy, m, idx, no):
    """vector over orbits: area(Q cap union of sub-cells of the orbit, periodised) / (h^2)
    so that sum_o x_o * vec_o = E_nu[N] when nu has relative density x_o (uniform x=1)."""
    poly = square(t_deg, cx, cy)
    xs = [p[0] for p in poly]; ys = [p[1] for p in poly]
    out = [0.0]*no
    for k in range(math.floor(min(xs)/s)-1, math.floor(max(xs)/s)+1):
        bx = k*s + d
        if bx + h <= min(xs) or bx >= max(xs): continue
        pk = clip(clip(poly, 0, bx, True), 0, bx + h, False)
        if len(pk) < 3: continue
        for l in range(math.floor(min(ys)/s)-1, math.floor(max(ys)/s)+1):
            by = l*s + d
            if by + h <= min(ys) or by >= max(ys): continue
            pkl = clip(clip(pk, 1, by, True), 1, by + h, False)
            if len(pkl) < 3: continue
            px = [p[0] for p in pkl]; py = [p[1] for p in pkl]
            i0 = max(0, int((min(px)-bx)/h*m)); i1 = min(m-1, int((max(px)-bx)/h*m))
            j0 = max(0, int((min(py)-by)/h*m)); j1 = min(m-1, int((max(py)-by)/h*m))
            for i in range(i0, i1+1):
                pi_ = clip(clip(pkl, 0, bx + h*i/m, True), 0, bx + h*(i+1)/m, False)
                if len(pi_) < 3: continue
                for j in range(j0, j1+1):
                    pij = clip(clip(pi_, 1, by + h*j/m, True), 1, by + h*(j+1)/m, False)
                    if len(pij) >= 3: out[idx[(i, j)]] += parea(pij)
    return [v/(h*h) for v in out]

def val(x, vec): return sum(a*b for a, b in zip(x, vec))

def best_response(x, tilts, m, idx, no, ngrid=14, keep=4, rng=None):
    res = []
    for t in tilts:
        for sg in (1, -1):
            cands = []
            for i in range(ngrid):
                for j in range(ngrid):
                    c = (s*(i+0.5)/ngrid, s*(j+0.5)/ngrid)
                    cands.append((val(x, orbit_areas(sg*t, c[0], c[1], m, idx, no)), c))
            cands.sort()
            for v0, c in cands[:keep]:
                step = s/ngrid/2
                while step > 2e-5:
                    imp = False
                    for dx, dy in ((step,0),(-step,0),(0,step),(0,-step),(step,step),(-step,-step),(step,-step),(-step,step)):
                        nc = (c[0]+dx, c[1]+dy); v = val(x, orbit_areas(sg*t, nc[0], nc[1], m, idx, no))
                        if v < v0: v0, c, imp = v, nc, True
                    if not imp: step /= 2
                res.append((v0, t, sg, c))
    res.sort()
    return res

def solve_game(cols, sizes, iters=20000, eta=0.02):
    """max over x >= 0 with sum_o x_o sizes_o = 1 (sizes = fraction of cells) of min_c x.vec_c.
    Pure strategies o: x = e_o / sizes_o. MWU for the max player vs best-responding columns."""
    no = len(sizes)
    P = [[c[o]/sizes[o] for o in range(no)] for c in cols]  # payoff of pure o vs column
    logw = [0.0]*no; avg = [0.0]*no
    for it in range(iters):
        mx = max(logw); w = [math.exp(v-mx) for v in logw]; Z = sum(w); p = [v/Z for v in w]
        vals = [sum(p[o]*row[o] for o in range(no)) for row in P]
        ci = min(range(len(P)), key=lambda i: vals[i])
        for o in range(no): logw[o] += eta*P[ci][o]; avg[o] += p[o]
    p = [v/iters for v in avg]
    x = [p[o]/sizes[o] for o in range(no)]
    return x, min(val(x, c) for c in cols)

if __name__ == "__main__":
    m = int(sys.argv[1]) if len(sys.argv) > 1 else 6
    tilts = [float(v) for v in sys.argv[2].split(",")] if len(sys.argv) > 2 else [8.28]
    rounds = int(sys.argv[3]) if len(sys.argv) > 3 else 6
    keys, idx = orbits(m); no = len(keys)
    sizes = [0.0]*no
    for c, o in idx.items(): sizes[o] += 1.0/(m*m)
    x = [1.0]*no
    cols = []
    for r in range(rounds):
        br = best_response(x, tilts, m, idx, no)
        print(f"round {r}: current x value (true-ish min over tilts) = {br[0][0]:.4f} at t={br[0][1]} sg={br[0][2]}", flush=True)
        for v0, t, sg, c in br[:12]:
            cols.append(orbit_areas(sg*t, c[0], c[1], m, idx, no))
        x, lpv = solve_game(cols, sizes, iters=4000)
        print(f"   restricted game value {lpv:.4f}; x = " + ",".join(f"{v:.3f}" for v in x), flush=True)
    br = best_response(x, tilts, m, idx, no)
    print("final true-ish min", round(br[0][0], 4), [(round(v,4), t) for v, t, sg, c in br[:6]])
    out = sys.argv[4] if len(sys.argv) > 4 else f"flt_wopt_m{m}.json"
    json.dump({"m": m, "keys": [list(k) for k in keys], "x": x, "tilts": tilts}, open(out, "w"))
