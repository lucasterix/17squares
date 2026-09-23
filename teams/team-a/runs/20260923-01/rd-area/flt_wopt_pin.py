"""HEURISTIC float discovery only.  Joint weight optimisation for 'area + FC1 chain pins':
maximise (K-3) * min_unpinned + sum_{j=2,3,4} min_{pinned j} over D4 weights (m x m), for
chain squares of tilt T (worst case) with pinned x intervals from the FC1 chain (beta = b(T))."""
import math, sys, json
from flt_wopt import orbits, orbit_areas, val, best_response, s, d, h, V
from flt_pin import pin_min, w_of

def pins_for(T, t):
    beta = 1 / w_of(T); b = 1 / w_of(t)
    return [(1 + b/2, V - 1 - 2*beta - b/2), (1 + beta + b/2, V - 1 - beta - b/2), (1 + 2*beta + b/2, V - 1 - b/2)]

if __name__ == "__main__":
    m = int(sys.argv[1]); T = float(sys.argv[2]); K = int(sys.argv[3]); rounds = int(sys.argv[4])
    tilts = [5, 6, 7, T]
    keys, idx = orbits(m); no = len(keys)
    sizes = [0.0]*no
    for c, o in idx.items(): sizes[o] += 1.0/(m*m)
    x = [1.0]*no
    U, P = [], [[], [], []]
    for r in range(rounds):
        br = best_response(x, tilts, m, idx, no, ngrid=12, keep=3)
        vu = br[0][0]
        for v0, t, sg, c in br[:8]: U.append(orbit_areas(sg*t, c[0], c[1], m, idx, no))
        vp = []
        for j, (lo, hi) in enumerate(pins_for(T, T)):
            v, (sg, c) = pin_min(x, T, lo, hi, m, idx, no, nx=4, ny=24)
            vp.append(v); P[j].append(orbit_areas(sg*T, c[0], c[1], m, idx, no))
        obj = (K-3)*vu + sum(vp)
        print(f"round {r}: unpinned {vu:.4f} pinned {[round(v,4) for v in vp]} objective {obj:.4f} vs K-1={K-1}", flush=True)
        # MWU on the combined game: adversary picks one column per group
        logw = [0.0]*no; avg = [0.0]*no; eta = 0.02; iters = 3000
        pure = lambda col, o: col[o]/sizes[o]
        for it in range(iters):
            mx = max(logw); w = [math.exp(v-mx) for v in logw]; Z = sum(w); p = [v/Z for v in w]
            def bestcol(cols): return min(cols, key=lambda col: sum(p[o]*pure(col, o) for o in range(no)))
            cu = bestcol(U); cps = [bestcol(Pj) for Pj in P]
            for o in range(no):
                g = ((K-3)*pure(cu, o) + sum(pure(cp, o) for cp in cps)) / K
                logw[o] += eta*g; avg[o] += p[o]
        p = [v/iters for v in avg]; x = [p[o]/sizes[o] for o in range(no)]
    json.dump({"m": m, "keys": [list(k) for k in keys], "x": x, "T": T, "K": K}, open(f"/private/tmp/claude-501/-Users-lucas-Documents-famora-QPR/28ca2c11-db8f-41e0-b991-e817e3eb68f8/scratchpad/wpin_{T}_{K}.json", "w"))
