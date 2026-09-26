"""FLOAT cost probe (NOT a proof): FULL-RING B&B with Goebel localisation, protrusion pattern fixed.
Squares 0..na-1 are 'interior' (contained in I=[1,L-1]^2) and square k contains the moved Goebel point P_k in its
interior (strict Goebel lemma with eta=0.01 at side L-2 <= V-2, FLOAT-checked in goebel_check.py; points
(1+1-eta, ...) in container coordinates).  Squares na..4 protrude into the walls listed in 'walls'
(0 bottom, 1 top, 2 left, 3 right): lowest point below the strip boundary.
Usage: bb_ring_loc.py L ndives eta pattern      pattern e.g. 'P0123:B'  (points 0..3 assigned, one square into bottom)
                                                    'P012:BB' , 'P012:BT', 'P012:BL', 'P01:BTL' ...
"""
import sys, time, math
import numpy as np
from numba import njit
from bb_ring_proto import hmin_iv, hmax_iv, pair_certain_overlap, wall_tests, K

HP = math.pi / 2


@njit(cache=True)
def lb_abs_proj(ca, cb, sa, sb, dxl, dxu, dyl, dyu, kind):
    if kind == 0:
        a1 = min(ca * dxl, ca * dxu, cb * dxl, cb * dxu); b1 = max(ca * dxl, ca * dxu, cb * dxl, cb * dxu)
        a2 = min(sa * dyl, sa * dyu, sb * dyl, sb * dyu); b2 = max(sa * dyl, sa * dyu, sb * dyl, sb * dyu)
    else:
        a1 = min(-sb * dxl, -sb * dxu, -sa * dxl, -sa * dxu); b1 = max(-sb * dxl, -sb * dxu, -sa * dxl, -sa * dxu)
        a2 = min(ca * dyl, ca * dyu, cb * dyl, cb * dyu); b2 = max(ca * dyl, ca * dyu, cb * dyl, cb * dyu)
    lo = a1 + a2; hi = b1 + b2
    if lo <= 0.0 <= hi:
        return 0.0
    return min(abs(lo), abs(hi))


@njit(cache=True)
def infeasible_loc(B, L, tol, Px, Py, na, wallmask):
    # containment + interior/protrusion typing (contraction)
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
    # protruding squares: must reach below the strip boundary of their wall: e.g. bottom: y - h < 1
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
    # assigned points must be interior points
    for k in range(na):
        ca, cb = math.cos(B[k, 5]), math.cos(B[k, 4])
        sa, sb = math.sin(B[k, 4]), math.sin(B[k, 5])
        dxl = Px[k] - B[k, 1]; dxu = Px[k] - B[k, 0]
        dyl = Py[k] - B[k, 3]; dyu = Py[k] - B[k, 2]
        if lb_abs_proj(ca, cb, sa, sb, dxl, dxu, dyl, dyu, 0) >= 0.5 - tol:
            return True
        if lb_abs_proj(ca, cb, sa, sb, dxl, dxu, dyl, dyu, 1) >= 0.5 - tol:
            return True
        # centre within sqrt(2)/2 of the point
        mx = 0.0 if dxl <= 0.0 <= dxu else min(abs(dxl), abs(dxu))
        my = 0.0 if dyl <= 0.0 <= dyu else min(abs(dyl), abs(dyu))
        if mx * mx + my * my > 0.5 + tol:
            return True
    # inscribed disks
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
            if pair_certain_overlap(cx[c], cx[c], cy[c], cy[c], 0.0, 0.0,
                                    B[k, 0], B[k, 1], B[k, 2], B[k, 3], B[k, 4], B[k, 5], tol):
                return True
    if wall_tests(B, L, tol):
        return True
    for i in range(K):
        for j in range(i + 1, K):
            if pair_certain_overlap(B[i, 0], B[i, 1], B[i, 2], B[i, 3], B[i, 4], B[i, 5],
                                    B[j, 0], B[j, 1], B[j, 2], B[j, 3], B[j, 4], B[j, 5], tol):
                return True
    return False


@njit(cache=True)
def init_box(L, Px, Py, na):
    B = np.empty((K, 6))
    for k in range(K):
        B[k, 0] = 0.5; B[k, 1] = L - 0.5; B[k, 2] = 0.5; B[k, 3] = L - 0.5; B[k, 4] = 0.0; B[k, 5] = HP
        if k < na:
            r = math.sqrt(0.5)
            B[k, 0] = max(B[k, 0], Px[k] - r); B[k, 1] = min(B[k, 1], Px[k] + r)
            B[k, 2] = max(B[k, 2], Py[k] - r); B[k, 3] = min(B[k, 3], Py[k] + r)
    return B


@njit(cache=True)
def choose(B, eps):
    best = -1.0; bk = 0; bd = 0; small = True
    for k in range(K):
        for d in range(3):
            wdt = B[k, 2 * d + 1] - B[k, 2 * d]
            sc = wdt * 0.7071 if d == 2 else wdt
            if wdt > eps:
                small = False
            if sc > best:
                best = sc; bk = k; bd = d
    return bk, bd, small


@njit(cache=True)
def knuth(L, nd, eps, tol, Px, Py, na, wallmask, seed):
    np.random.seed(seed)
    est = np.zeros(nd)
    ures = 0
    maxd = 0
    for r in range(nd):
        B = init_box(L, Px, Py, na)
        mult = 1.0; total = 0.0; d = 0
        while True:
            total += mult
            if infeasible_loc(B, L, tol, Px, Py, na, wallmask):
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
def dfs(L, max_nodes, eps, tol, Px, Py, na, wallmask):
    stack = np.empty((1000, K, 6))
    stack[0] = init_box(L, Px, Py, na)
    sp = 1; nodes = 0; ures = 0
    while sp > 0 and nodes < max_nodes:
        sp -= 1
        B = stack[sp].copy()
        nodes += 1
        if infeasible_loc(B, L, tol, Px, Py, na, wallmask):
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


def setup(L, eta, pattern):
    pts_s, walls_s = pattern.split(':')
    a, b = 2 - eta, L - 2 + eta
    allp = [(a, a), (b, a), (a, b), (b, b)]
    idx = [int(c) for c in pts_s[1:]]
    na = len(idx)
    Px = np.zeros(K); Py = np.zeros(K)
    for k, i in enumerate(idx):
        Px[k], Py[k] = allp[i]
    wm = np.full(K, -1, np.int64)
    code = {'B': 0, 'T': 1, 'L': 2, 'R': 3}
    for k, c in enumerate(walls_s):
        wm[na + k] = code[c]
    assert na + len(walls_s) == K
    return Px, Py, na, wm


def main():
    mode = sys.argv[1]
    L = float(sys.argv[2]); n = int(float(sys.argv[3])); eta = float(sys.argv[4]); pattern = sys.argv[5]
    eps = float(sys.argv[6]) if len(sys.argv) > 6 else 1e-3
    Px, Py, na, wm = setup(L, eta, pattern)
    t0 = time.process_time()
    if mode == 'knuth':
        est, ures, maxd = knuth(L, n, eps, 1e-12, Px, Py, na, wm, 777)
        print(dict(mode=mode, L=L, pattern=pattern, dives=n, log10_mean=round(float(np.log10(est.mean())), 2),
                   median=float(np.median(est)), max_depth=int(maxd), unresolved=int(ures),
                   cpu_s=round(time.process_time() - t0, 1)))
    else:
        nodes, ures, sp = dfs(L, n, eps, 1e-12, Px, Py, na, wm)
        print(dict(mode=mode, L=L, pattern=pattern, nodes=int(nodes), unresolved=int(ures), open=int(sp),
                   complete=bool(sp == 0), cpu_s=round(time.process_time() - t0, 1)))


if __name__ == '__main__':
    main()
