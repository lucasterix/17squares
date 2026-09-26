"""FLOAT prototype (cost probe only, NOT a proof): interval branch-and-bound for FULL-RING at side L.
Free squares k=0..4, pose box (x, y, t), t in [0, pi/2].  Ring = 4 fixed corner squares + implicit edge squares:
in each wall strip the x-ranges [1+g,2] and [2+g,3] (g=L-4) are covered for every slot choice ("bars"), so a cap
(part of a free square in the strip) must lie in a window (1,1+g), (2,2+g) or (3,3+g).
Prune tests (sufficient conditions for 'no feasible pose in the box', float, tolerance tol):
  containment; certain overlap with a corner square or between two free squares (octagon/SAT bound);
  certain protrusion with depth > (g/2) max sin 2t; lowest vertex certainly inside a bar or corner zone;
  per wall: sum of certain minimal cap widths > g.
Symmetry breaking: x-centres ordered x_0 <= ... <= x_4 (S5).  No D4 breaking (factor <= 8 left).
Usage: bb_ring_proto.py L max_nodes [eps_leaf]
"""
import sys, time, math
import numpy as np
from numba import njit

K = 5
HP = math.pi / 2


@njit(cache=True)
def hmin_iv(a, b):
    # min over t in [a,b] (subset of [0,pi/2]) of h(t) = (cos t + sin t)/2 : concave -> endpoints
    return min(0.5 * (math.cos(a) + math.sin(a)), 0.5 * (math.cos(b) + math.sin(b)))


@njit(cache=True)
def hmax_iv(a, b):
    q = math.pi / 4
    if a <= q <= b:
        return math.sqrt(0.5)
    return max(0.5 * (math.cos(a) + math.sin(a)), 0.5 * (math.cos(b) + math.sin(b)))


@njit(cache=True)
def hdelta_min(lo, hi):
    # min of (|cos D|+|sin D|)/2 over D in [lo,hi]; minima 1/2 at multiples of pi/2
    k = math.ceil(lo / HP - 1e-15)
    if k * HP <= hi:
        return 0.5
    f1 = 0.5 * (abs(math.cos(lo)) + abs(math.sin(lo)))
    f2 = 0.5 * (abs(math.cos(hi)) + abs(math.sin(hi)))
    return min(f1, f2)


@njit(cache=True)
def imul(a, b, c, d):
    p1 = a * c; p2 = a * d; p3 = b * c; p4 = b * d
    return min(min(p1, p2), min(p3, p4)), max(max(p1, p2), max(p3, p4))


@njit(cache=True)
def proj_absmax(ca, cb, sa, sb, dxl, dxu, dyl, dyu, kind):
    # kind 0: u=(cos,sin); kind 1: w=(-sin,cos).  returns max |axis . d| over the boxes
    if kind == 0:
        l1, u1 = imul(ca, cb, dxl, dxu)
        l2, u2 = imul(sa, sb, dyl, dyu)
    else:
        l1, u1 = imul(-sb, -sa, dxl, dxu)
        l2, u2 = imul(ca, cb, dyl, dyu)
    lo = l1 + l2
    hi = u1 + u2
    return max(abs(lo), abs(hi))


@njit(cache=True)
def pair_certain_overlap(xi0, xi1, yi0, yi1, ti0, ti1, xj0, xj1, yj0, yj1, tj0, tj1, tol):
    dxl = xj0 - xi1; dxu = xj1 - xi0
    dyl = yj0 - yi1; dyu = yj1 - yi0
    # quick reject: centres surely farther than sqrt(2) apart -> no overlap possible
    mdx = 0.0 if dxl <= 0.0 <= dxu else min(abs(dxl), abs(dxu))
    mdy = 0.0 if dyl <= 0.0 <= dyu else min(abs(dyl), abs(dyu))
    if mdx * mdx + mdy * mdy >= 2.0:
        return False
    thr = 0.5 + hdelta_min(tj0 - ti1, tj1 - ti0) - tol
    cia, cib = math.cos(ti1), math.cos(ti0)
    sia, sib = math.sin(ti0), math.sin(ti1)
    cja, cjb = math.cos(tj1), math.cos(tj0)
    sja, sjb = math.sin(tj0), math.sin(tj1)
    if proj_absmax(cia, cib, sia, sib, dxl, dxu, dyl, dyu, 0) >= thr:
        return False
    if proj_absmax(cia, cib, sia, sib, dxl, dxu, dyl, dyu, 1) >= thr:
        return False
    if proj_absmax(cja, cjb, sja, sjb, dxl, dxu, dyl, dyu, 0) >= thr:
        return False
    if proj_absmax(cja, cjb, sja, sjb, dxl, dxu, dyl, dyu, 1) >= thr:
        return False
    return True


@njit(cache=True)
def wall_tests(B, L, tol):
    """returns True if the box is infeasible because of ring-strip conditions."""
    g = L - 4.0
    for w in range(4):
        capsum = 0.0
        for k in range(K):
            x0 = B[k, 0]; x1 = B[k, 1]; y0 = B[k, 2]; y1 = B[k, 3]; t0 = B[k, 4]; t1 = B[k, 5]
            hm = hmin_iv(t0, t1)
            # depth lower bound and wall-parallel coordinate of the extreme vertex
            if w == 0:      # bottom: dep = 1 - (y - h); lowest vertex x = x + (sin t - cos t)/2 (increasing in t)
                dep = 1.0 - (y1 - hm)
                vl = x0 + 0.5 * (math.sin(t0) - math.cos(t0))
                vu = x1 + 0.5 * (math.sin(t1) - math.cos(t1))
            elif w == 1:    # top: dep = y + h - (L-1); highest vertex x = x + (cos t - sin t)/2 (decreasing)
                dep = (y0 + hm) - (L - 1.0)
                vl = x0 + 0.5 * (math.cos(t1) - math.sin(t1))
                vu = x1 + 0.5 * (math.cos(t0) - math.sin(t0))
            elif w == 2:    # left: dep = 1 - (x - h); leftmost vertex y = y + (cos t - sin t)/2 (decreasing)
                dep = 1.0 - (x1 - hm)
                vl = y0 + 0.5 * (math.cos(t1) - math.sin(t1))
                vu = y1 + 0.5 * (math.cos(t0) - math.sin(t0))
            else:           # right: dep = x + h - (L-1); rightmost vertex y = y + (sin t - cos t)/2 (increasing)
                dep = (x0 + hm) - (L - 1.0)
                vl = y0 + 0.5 * (math.sin(t0) - math.cos(t0))
                vu = y1 + 0.5 * (math.sin(t1) - math.cos(t1))
            if dep <= tol:
                continue
            # certainly protruding: depth bound
            s2max = 1.0 if (t0 <= math.pi / 4 <= t1) else max(math.sin(2 * t0), math.sin(2 * t1))
            if dep > 0.5 * g * s2max + tol:
                return True
            # extreme vertex certainly inside a corner zone or a bar
            if vu < 1.0 - tol or vl > L - 1.0 + tol:
                return True
            if vl > 1.0 + g + tol and vu < 2.0 - tol:
                return True
            if vl > 2.0 + g + tol and vu < 3.0 - tol:
                return True
            capsum += 2.0 * dep / max(s2max, 1e-300)
        if capsum > g + tol:
            return True
    return False


@njit(cache=True)
def box_infeasible(B, L, tol):
    # containment (with contraction)
    for k in range(K):
        hm = hmin_iv(B[k, 4], B[k, 5])
        if B[k, 0] < hm:
            B[k, 0] = hm
        if B[k, 1] > L - hm:
            B[k, 1] = L - hm
        if B[k, 2] < hm:
            B[k, 2] = hm
        if B[k, 3] > L - hm:
            B[k, 3] = L - hm
        if B[k, 0] > B[k, 1] + tol or B[k, 2] > B[k, 3] + tol:
            return True
    # ordering x_0 <= x_1 <= ... (contraction)
    for k in range(K - 1):
        if B[k + 1, 0] < B[k, 0]:
            B[k + 1, 0] = B[k, 0]
    for k in range(K - 1, 0, -1):
        if B[k - 1, 1] > B[k, 1]:
            B[k - 1, 1] = B[k, 1]
    for k in range(K):
        if B[k, 0] > B[k, 1] + tol:
            return True
    # inscribed-disk tests (angle-free): centres of two squares are >= 1 apart; a centre is >= 1/2 from a corner square
    for i in range(K):
        for j in range(i + 1, K):
            mx = max(abs(B[j, 1] - B[i, 0]), abs(B[i, 1] - B[j, 0]))
            my = max(abs(B[j, 3] - B[i, 2]), abs(B[i, 3] - B[j, 2]))
            if mx * mx + my * my < (1.0 - tol) ** 2:
                return True
    for k in range(K):
        for c in range(4):
            a0 = 0.0 if c % 2 == 0 else L - 1.0
            b0 = 0.0 if c < 2 else L - 1.0
            far = 0.0
            for px in (B[k, 0], B[k, 1]):
                for py in (B[k, 2], B[k, 3]):
                    ddx = max(a0 - px, 0.0, px - (a0 + 1.0))
                    ddy = max(b0 - py, 0.0, py - (b0 + 1.0))
                    dd = ddx * ddx + ddy * ddy
                    if dd > far:
                        far = dd
            if far < (0.5 - tol) ** 2:
                return True
    # corner squares
    cx = (0.5, L - 0.5, 0.5, L - 0.5)
    cy = (0.5, 0.5, L - 0.5, L - 0.5)
    for k in range(K):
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
def run_bb(L, max_nodes, eps_pos, eps_ang, tol):
    maxdepth = 400
    stack = np.empty((maxdepth * 2 + 10, K, 6))
    B = np.empty((K, 6))
    for k in range(K):
        B[k, 0] = 0.5; B[k, 1] = L - 0.5
        B[k, 2] = 0.5; B[k, 3] = L - 0.5
        B[k, 4] = 0.0; B[k, 5] = HP
    sp = 0
    stack[sp] = B
    sp += 1
    nodes = 0
    pruned = 0
    unresolved = 0
    depth_hist = np.zeros(maxdepth + 1, np.int64)
    ures_example = np.zeros((K, 6))
    while sp > 0 and nodes < max_nodes:
        sp -= 1
        B = stack[sp].copy()
        nodes += 1
        if box_infeasible(B, L, tol):
            pruned += 1
            continue
        # choose split: largest scaled width
        best = -1.0
        bk = 0
        bd = 0
        small = True
        for k in range(K):
            for d in range(3):
                wdt = B[k, 2 * d + 1] - B[k, 2 * d]
                if d == 2:
                    sc = wdt * 0.7071
                    if wdt > eps_ang:
                        small = False
                else:
                    sc = wdt
                    if wdt > eps_pos:
                        small = False
                if sc > best:
                    best = sc
                    bk = k
                    bd = d
        if small:
            unresolved += 1
            ures_example[:, :] = B
            continue
        if sp + 2 >= stack.shape[0]:
            unresolved += 1
            continue
        mid = 0.5 * (B[bk, 2 * bd] + B[bk, 2 * bd + 1])
        C1 = B.copy()
        C2 = B.copy()
        C1[bk, 2 * bd + 1] = mid
        C2[bk, 2 * bd] = mid
        stack[sp] = C1
        sp += 1
        stack[sp] = C2
        sp += 1
    return nodes, pruned, unresolved, sp, ures_example


def main():
    L = float(sys.argv[1])
    max_nodes = int(float(sys.argv[2]))
    eps = float(sys.argv[3]) if len(sys.argv) > 3 else 1e-3
    t0 = time.process_time()
    nodes, pruned, unres, open_left, ex = run_bb(L, max_nodes, eps, eps, 1e-12)
    dt = time.process_time() - t0
    print(dict(L=L, nodes=int(nodes), pruned=int(pruned), unresolved=int(unres), open_stack=int(open_left),
               cpu_s=round(dt, 1), complete=bool(open_left == 0 and nodes < max_nodes)))
    if unres:
        print('example unresolved box:', np.round(ex, 5).tolist())




@njit(cache=True)
def knuth_dives(L, ndives, eps_pos, eps_ang, tol, seed):
    """Knuth's random-probe estimator of the size of the (binary) B&B tree.  returns array of per-dive estimates
    and the per-dive number of unresolved leaves reached (0/1)."""
    np.random.seed(seed)
    est = np.zeros(ndives)
    depths = np.zeros(ndives, np.int64)
    ures = 0
    for r in range(ndives):
        B = np.empty((K, 6))
        for k in range(K):
            B[k, 0] = 0.5; B[k, 1] = L - 0.5
            B[k, 2] = 0.5; B[k, 3] = L - 0.5
            B[k, 4] = 0.0; B[k, 5] = HP
        mult = 1.0
        total = 0.0
        d = 0
        while True:
            total += mult
            if box_infeasible(B, L, tol):
                break
            best = -1.0; bk = 0; bd = 0; small = True
            for k in range(K):
                for dd in range(3):
                    wdt = B[k, 2 * dd + 1] - B[k, 2 * dd]
                    if dd == 2:
                        sc = wdt * 0.7071
                        if wdt > eps_ang:
                            small = False
                    else:
                        sc = wdt
                        if wdt > eps_pos:
                            small = False
                    if sc > best:
                        best = sc; bk = k; bd = dd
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
        depths[r] = d
    return est, depths, ures


def knuth_main():
    L = float(sys.argv[2]); nd = int(sys.argv[3]); eps = float(sys.argv[4]) if len(sys.argv) > 4 else 1e-3
    t0 = time.process_time()
    est, depths, ures = knuth_dives(L, nd, eps, eps, 1e-12, 12345)
    dt = time.process_time() - t0
    print(dict(L=L, dives=nd, mean_est=float(est.mean()), median_est=float(np.median(est)),
               log10_mean=float(np.log10(est.mean())), max_depth=int(depths.max()), mean_depth=float(depths.mean()),
               unresolved_dives=int(ures), cpu_s=round(dt, 1)))


if __name__ == '__main__':
    if sys.argv[1] == 'knuth':
        knuth_main()
    else:
        main()
