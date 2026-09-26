# explore_windows.py -- g8: FLOAT search for minimal infeasible tile sets inside W x H windows.
# Cells (a,b): a = column (x), b = row (y).  Normalised: translate to min a = min b = 0; canonical under D4
# of the grid (we use the 8 maps of Z^2 followed by re-normalisation).
import sys, json, math, itertools, time
import numpy as np
from feas_float import maxmin

def norm(S):
    ma = min(a for a, b in S); mb = min(b for a, b in S)
    return tuple(sorted((a - ma, b - mb) for a, b in S))

MAPS = [lambda a, b: (a, b), lambda a, b: (-a, b), lambda a, b: (a, -b), lambda a, b: (-a, -b),
        lambda a, b: (b, a), lambda a, b: (-b, a), lambda a, b: (b, -a), lambda a, b: (-b, -a)]

def canon(S):
    return min(norm([f(a, b) for a, b in S]) for f in MAPS)

def disc_witness(S, rho, steps=4):
    """backtracking over a grid of candidate positions (step 1/steps) in each tile; returns points or None"""
    cand = []
    g = [i / steps for i in range(steps + 1)]
    for (a, b) in S:
        cand.append([(a + u, b + v) for u in g for v in g])
    r2 = rho * rho * (1 + 1e-12)
    pts = []
    order = list(range(len(S)))
    def bt(k):
        if k == len(order):
            return True
        for p in cand[order[k]]:
            ok = True
            for q in pts:
                dx = p[0] - q[0]; dy = p[1] - q[1]
                if dx * dx + dy * dy < r2:
                    ok = False; break
            if ok:
                pts.append(p)
                if bt(k + 1):
                    return True
                pts.pop()
        return False
    return list(pts) if bt(0) else None

def main():
    W, H = int(sys.argv[1]), int(sys.argv[2])
    Lside = float(sys.argv[3])
    out = sys.argv[4]
    h = (Lside - 1) / 6.0 if len(sys.argv) < 6 else (Lside - 1) / float(sys.argv[5])
    rho = 1.0 / h
    cells = [(a, b) for a in range(W) for b in range(H)]
    feasible = {(): 1}
    infeasible_min = {}
    maxmins = {}
    t0 = time.time()
    level = {canon([c]) for c in cells}
    for S in level:
        feasible[S] = 1
    for k in range(2, W * H + 1):
        nxt = set()
        for S in level:
            if S not in feasible:
                continue
            # extend inside some W x H window placement: cells relative to S within bounding box W x H (either orientation)
            for a in range(-W, W + 1):
                for b in range(-H, H + 1):
                    if (a, b) in S:
                        continue
                    T = list(S) + [(a, b)]
                    wa = max(x for x, y in T) - min(x for x, y in T) + 1
                    hb = max(y for x, y in T) - min(y for x, y in T) + 1
                    if not ((wa <= W and hb <= H) or (wa <= H and hb <= W)):
                        continue
                    nxt.add(canon(T))
        level = set()
        for T in nxt:
            # minimality: all k-1 subsets feasible
            if all(canon([c for c in T if c != x]) in feasible for x in T):
                level.add(T)
        nf = 0; ni = 0
        for T in sorted(level):
            w = disc_witness(T, rho, 4)
            if w is not None:
                feasible[T] = 1; nf += 1; continue
            t, P = maxmin(T, starts=12)
            maxmins[T] = t
            if t >= rho * (1 + 1e-9):
                feasible[T] = 1; nf += 1
            else:
                infeasible_min[T] = t; ni += 1
        print('k', k, 'candidates', len(level), 'feasible', nf, 'min-infeasible', ni, 'time', round(time.time() - t0, 1), flush=True)
        if nf == 0:
            break
    json.dump(dict(W=W, H=H, L=Lside, h=h, rho=rho,
                   min_infeasible=[[list(map(list, T)), t] for T, t in sorted(infeasible_min.items())],
                   n_feasible=len(feasible)), open(out, 'w'))

if __name__ == '__main__':
    main()
