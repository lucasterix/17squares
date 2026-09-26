"""FLOAT cost probe v2 (NOT a proof): FULL-RING B&B with Goebel localisation and core-octagon pair tests.
Pair test: for angle boxes [m-D, m+D] each square contains its core Q(c, m, 1/omega(D)); two cores overlap for every
centre pair in the boxes iff the 4 corners of the centre-difference box lie strictly inside the core Minkowski
octagon.  Point test: P in int Q(c,t) for some t in the box => c in the outer square Q(P, m, omega(D)); prune if the
centre box is separated from it.  Other tests as in bb_ring_loc.py.  Usage as bb_ring_loc.py.
"""
import sys, time, math
import numpy as np
from numba import njit
from bb_ring_proto import hmin_iv, hmax_iv, wall_tests, K
from bb_ring_loc import init_box, choose, setup

HP = math.pi / 2


@njit(cache=True)
def om(a):
    return abs(math.cos(a)) + abs(math.sin(a))


@njit(cache=True)
def cores_certainly_overlap(xi0, xi1, yi0, yi1, ti0, ti1, xj0, xj1, yj0, yj1, tj0, tj1, tol):
    mi = 0.5 * (ti0 + ti1); Di = min(0.5 * (ti1 - ti0), math.pi / 4)
    mj = 0.5 * (tj0 + tj1); Dj = min(0.5 * (tj1 - tj0), math.pi / 4)
    bi = 1.0 / om(Di); bj = 1.0 / om(Dj)
    w = om(mj - mi)
    si = 0.5 * (bi + bj * w) - tol
    sj = 0.5 * (bj + bi * w) - tol
    if si <= 0.0 or sj <= 0.0:
        return False
    ci, sn_i = math.cos(mi), math.sin(mi)
    cj, sn_j = math.cos(mj), math.sin(mj)
    dxs = (xj0 - xi1, xj1 - xi0)
    dys = (yj0 - yi1, yj1 - yi0)
    for dx in dxs:
        for dy in dys:
            if abs(ci * dx + sn_i * dy) >= si: return False
            if abs(-sn_i * dx + ci * dy) >= si: return False
            if abs(cj * dx + sn_j * dy) >= sj: return False
            if abs(-sn_j * dx + cj * dy) >= sj: return False
    return True


@njit(cache=True)
def box_sep_from_square(x0, x1, y0, y1, px, py, m, a, tol):
    """True if the axis box [x0,x1]x[y0,y1] and the square centre (px,py), angle m, side a are disjoint (separated)."""
    hw = 0.5 * a * om(m)
    if x1 < px - hw - tol or x0 > px + hw + tol or y1 < py - hw - tol or y0 > py + hw + tol:
        return True
    c, s = math.cos(m), math.sin(m)
    for k in range(2):
        nx, ny = (c, s) if k == 0 else (-s, c)
        pc = nx * px + ny * py
        lo = 1e300; hi = -1e300
        for xx in (x0, x1):
            for yy in (y0, y1):
                v = nx * xx + ny * yy
                lo = min(lo, v); hi = max(hi, v)
        if hi < pc - 0.5 * a - tol or lo > pc + 0.5 * a + tol:
            return True
    return False


@njit(cache=True)
def infeasible2(B, L, tol, Px, Py, na, wallmask):
    for k in range(K):
        hm = hmin_iv(B[k, 4], B[k, 5])
        lo_c = hm + (1.0 if k < na else 0.0)
        hi_c = L - hm - (1.0 if k < na else 0.0)
        if B[k, 0] < lo_c: B[k, 0] = lo_c
        if B[k, 1] > hi_c: B[k, 1] = hi_c
        if B[k, 2] < lo_c: B[k, 2] = lo_c
        if B[k, 3] > hi_c: B[k, 3] = hi_c
        if B[k, 0] > B[k, 1] + tol or B[k, 2] > B[k, 3] + tol:
            return True
    for k in range(na, K):
        w = wallmask[k]
        hM = hmax_iv(B[k, 4], B[k, 5])
        if w == 0:
            if B[k, 3] > 1.0 + hM: B[k, 3] = 1.0 + hM
            if B[k, 2] > B[k, 3] + tol: return True
        elif w == 1:
            if B[k, 2] < L - 1.0 - hM: B[k, 2] = L - 1.0 - hM
            if B[k, 2] > B[k, 3] + tol: return True
        elif w == 2:
            if B[k, 1] > 1.0 + hM: B[k, 1] = 1.0 + hM
            if B[k, 0] > B[k, 1] + tol: return True
        else:
            if B[k, 0] < L - 1.0 - hM: B[k, 0] = L - 1.0 - hM
            if B[k, 0] > B[k, 1] + tol: return True
    for k in range(na):
        m = 0.5 * (B[k, 4] + B[k, 5]); D = min(0.5 * (B[k, 5] - B[k, 4]), math.pi / 4)
        if box_sep_from_square(B[k, 0], B[k, 1], B[k, 2], B[k, 3], Px[k], Py[k], m, om(D), tol):
            return True
    for i in range(K):
        for j in range(i + 1, K):
            mx = max(abs(B[j, 1] - B[i, 0]), abs(B[i, 1] - B[j, 0]))
            my = max(abs(B[j, 3] - B[i, 2]), abs(B[i, 3] - B[j, 2]))
            if mx * mx + my * my < (1.0 - tol) ** 2:
                return True
    cx = (0.5, L - 0.5, 0.5, L - 0.5)
    cy = (0.5, 0.5, L - 0.5, L - 0.5)
    for k in range(na, K):
        for c in range(4):
            if cores_certainly_overlap(cx[c], cx[c], cy[c], cy[c], 0.0, 0.0,
                                       B[k, 0], B[k, 1], B[k, 2], B[k, 3], B[k, 4], B[k, 5], tol):
                return True
    if wall_tests(B, L, tol):
        return True
    for i in range(K):
        for j in range(i + 1, K):
            if cores_certainly_overlap(B[i, 0], B[i, 1], B[i, 2], B[i, 3], B[i, 4], B[i, 5],
                                       B[j, 0], B[j, 1], B[j, 2], B[j, 3], B[j, 4], B[j, 5], tol):
                return True
    return False


@njit(cache=True)
def knuth2(L, nd, eps, tol, Px, Py, na, wallmask, seed):
    np.random.seed(seed)
    est = np.zeros(nd)
    ures = 0
    maxd = 0
    for r in range(nd):
        B = init_box(L, Px, Py, na)
        mult = 1.0; total = 0.0; d = 0
        while True:
            total += mult
            if infeasible2(B, L, tol, Px, Py, na, wallmask):
                break
            bk, bd, small = choose(B, eps)
            if small:
                ures += 1
                break
            mid = 0.5 * (B[bk, 2 * bd] + B[bk, 2 * bd + 1])
            if np.random.random() < 0.5:
                B[bk, 2 * bd + 1] = mid
            else:
                B[bk, 2 * bd] = mid
            mult *= 2.0
            d += 1
        est[r] = total
        if d > maxd:
            maxd = d
    return est, ures, maxd


@njit(cache=True)
def dfs2(L, max_nodes, eps, tol, Px, Py, na, wallmask):
    stack = np.empty((1000, K, 6))
    stack[0] = init_box(L, Px, Py, na)
    sp = 1; nodes = 0; ures = 0
    while sp > 0 and nodes < max_nodes:
        sp -= 1
        B = stack[sp].copy()
        nodes += 1
        if infeasible2(B, L, tol, Px, Py, na, wallmask):
            continue
        bk, bd, small = choose(B, eps)
        if small or sp + 2 >= 1000:
            ures += 1
            continue
        mid = 0.5 * (B[bk, 2 * bd] + B[bk, 2 * bd + 1])
        C1 = B.copy(); C2 = B.copy()
        C1[bk, 2 * bd + 1] = mid; C2[bk, 2 * bd] = mid
        stack[sp] = C1; sp += 1
        stack[sp] = C2; sp += 1
    return nodes, ures, sp


def main():
    mode = sys.argv[1]
    L = float(sys.argv[2]); n = int(float(sys.argv[3])); eta = float(sys.argv[4]); pattern = sys.argv[5]
    eps = float(sys.argv[6]) if len(sys.argv) > 6 else 1e-3
    Px, Py, na, wm = setup(L, eta, pattern)
    t0 = time.process_time()
    if mode == 'knuth':
        est, ures, maxd = knuth2(L, n, eps, 1e-12, Px, Py, na, wm, 777)
        print(dict(mode=mode, L=L, pattern=pattern, dives=n, log10_mean=round(float(np.log10(est.mean())), 2),
                   median=float(np.median(est)), max_depth=int(maxd), unresolved=int(ures),
                   cpu_s=round(time.process_time() - t0, 1)))
    else:
        nodes, ures, sp = dfs2(L, n, eps, 1e-12, Px, Py, na, wm)
        print(dict(mode=mode, L=L, pattern=pattern, nodes=int(nodes), unresolved=int(ures), open=int(sp),
                   complete=bool(sp == 0 and nodes < n), cpu_s=round(time.process_time() - t0, 1)))


if __name__ == '__main__':
    main()
