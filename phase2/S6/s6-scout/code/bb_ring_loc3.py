"""FLOAT cost probe v3: as bb_ring_loc2 but with strong branching (try every coordinate split; prefer a split with a
pruned child, else the split whose children have the smallest total 'unpruned width'; ties -> widest)."""
import sys, time, math
import numpy as np
from numba import njit
from bb_ring_proto import K
from bb_ring_loc import init_box, choose, setup
from bb_ring_loc2 import infeasible2


@njit(cache=True)
def strong_choice(B, L, tol, Px, Py, na, wm, eps):
    best_score = -1.0; bk = -1; bd = -1; prune_side = -1
    small = True
    for k in range(K):
        for d in range(3):
            wdt = B[k, 2 * d + 1] - B[k, 2 * d]
            if wdt > eps:
                small = False
            else:
                continue
            mid = 0.5 * (B[k, 2 * d] + B[k, 2 * d + 1])
            C1 = B.copy(); C1[k, 2 * d + 1] = mid
            C2 = B.copy(); C2[k, 2 * d] = mid
            p1 = infeasible2(C1, L, tol, Px, Py, na, wm)
            p2 = infeasible2(C2, L, tol, Px, Py, na, wm)
            if p1 and p2:
                return k, d, 2, False
            sc = wdt * (0.7071 if d == 2 else 1.0)
            if p1 or p2:
                sc += 100.0
            if sc > best_score:
                best_score = sc; bk = k; bd = d
                prune_side = 0 if p1 else (1 if p2 else -1)
    return bk, bd, prune_side, small


@njit(cache=True)
def knuth3(L, nd, eps, tol, Px, Py, na, wm, seed):
    np.random.seed(seed)
    est = np.zeros(nd); ures = 0; maxd = 0
    for r in range(nd):
        B = init_box(L, Px, Py, na)
        mult = 1.0; total = 0.0; d = 0
        while True:
            total += mult
            if infeasible2(B, L, tol, Px, Py, na, wm):
                break
            k, dd, ps, small = strong_choice(B, L, tol, Px, Py, na, wm, eps)
            if small:
                ures += 1
                break
            if ps == 2:
                total += 2 * mult
                break
            mid = 0.5 * (B[k, 2 * dd] + B[k, 2 * dd + 1])
            if ps == 0:      # child 1 pruned: go to child 2 (count the pruned sibling)
                total += mult * 1.0
                B[k, 2 * dd] = mid
                d += 1
                continue
            if ps == 1:
                total += mult * 1.0
                B[k, 2 * dd + 1] = mid
                d += 1
                continue
            if np.random.random() < 0.5:
                B[k, 2 * dd + 1] = mid
            else:
                B[k, 2 * dd] = mid
            mult *= 2.0
            d += 1
        est[r] = total
        if d > maxd: maxd = d
    return est, ures, maxd


def main():
    L = float(sys.argv[1]); n = int(float(sys.argv[2])); eta = float(sys.argv[3]); pattern = sys.argv[4]
    eps = float(sys.argv[5]) if len(sys.argv) > 5 else 1e-3
    Px, Py, na, wm = setup(L, eta, pattern)
    t0 = time.process_time()
    est, ures, maxd = knuth3(L, n, eps, 1e-12, Px, Py, na, wm, 4242)
    print(dict(L=L, pattern=pattern, dives=n, log10_mean=round(float(np.log10(est.mean())), 2),
               median=float(np.median(est)), p90=float(np.percentile(est, 90)), max_depth=int(maxd), unresolved=int(ures),
               cpu_s=round(time.process_time() - t0, 1)))


if __name__ == '__main__':
    main()
