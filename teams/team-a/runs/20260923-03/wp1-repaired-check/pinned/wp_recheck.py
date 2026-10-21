#!/usr/bin/env python3
"""wp_recheck.py -- second, independently written EXACT checker for weighted point certificates.
Team B worker `wpoint`, round 20260922-01.  Python 3.12 stdlib only; integers only.

It re-decides hypothesis (a) of the weight theorem ("every closed unit square inside [0,L]^2
carries weight >= W0") by a different argument from wp_verify.py:

 * Membership symmetry: p in S(c,theta) <=> c in S(p,theta) (Q = -Q).  S(p,theta) is convex, so
   p lies in S(c,theta) for ALL centres c of a rectangle R iff it does for the 4 corners of R.
   No corner-selection argument is used: all 4 corners x all 4 inequalities are tested
   (16 exact quadratic tests per point and box).
 * For a corner k and d = k - p, with tau = tan(theta/2), cos = (1-tau^2)/(1+tau^2),
   sin = 2tau/(1+tau^2), the four inequalities |<d,u>| <= 1/2, |<d,v>| <= 1/2 become, after
   multiplication by 2(1+tau^2) > 0,
      +-2( d_x(1-tau^2) + 2 d_y tau ) - (1+tau^2) <= 0,
      +-2( -2 d_x tau + d_y(1-tau^2) ) - (1+tau^2) <= 0,
   i.e. quadratics a tau^2 + b tau + c <= 0 whose maximum on [t0,t1] is decided exactly
   (endpoints; interior vertex only if a < 0; vertex value > 0 iff b^2 > 4ac for a < 0).
 * Domain: by the D4 reduction (WP_THEOREM.tex, Lemma lem:d4, which needs the D4 invariance
   checked below) it suffices to treat centres in [0,L/2]^2 and tau in [0,TM], TM = 1697/4096 >
   tan(pi/8).  Containment forces c_x, c_y >= r(tau) = (1 - tau^2 + 2 tau)/(2(1+tau^2)), and r is
   nondecreasing on [0, sqrt2-1]; so a box may be clipped to c >= floor(r(t0)) (dyadic floor),
   see WP_THEOREM.tex Lemma lem:clip / Remark rem:tm.  Boxes are split at exact midpoints until
   the surely-in weight reaches W0; there is no cut-off that closes a box.
Only 'surely in' decisions matter for soundness; points are only ever discarded by the exact
test 'distance from p to the centre rectangle > sqrt(2)/2' (then p is in no square centred in R).
Usage: python wp_recheck.py CERT [--procs 10]
"""
import sys, time, argparse
from multiprocessing import Pool

TM_NUM, TM_LOG = 1697, 12
EXTRA_S, EXTRA_T = 30, 40
W = {}


def qmax_le0(a, b, c, t0, t1, TT):
    """exact: max over t in [t0/TT, t1/TT] of a t^2 + b t + c <= 0 ?  (a,b,c integers)"""
    # values at endpoints, scaled by TT^2 > 0
    if a * t0 * t0 + b * t0 * TT + c * TT * TT > 0:
        return False
    if a * t1 * t1 + b * t1 * TT + c * TT * TT > 0:
        return False
    if a < 0:
        # vertex t* = -b/(2a) = b/(2|a|); interior iff t0/TT < t* < t1/TT
        if 2 * (-a) * t0 < b * TT < 2 * (-a) * t1:
            if b * b > 4 * a * c:        # vertex value c - b^2/(4a) > 0  (a < 0)
                return False
    return True


def surely_in(px, py, xs, ys, t0, t1):
    """p in S(c, 2 atan t) for all c in [xs[0],xs[1]] x [ys[0],ys[1]], t in [t0,t1]?
    coordinates at scale 2^S (integers), t at scale 2^T.  All 16 tests."""
    S2 = W['ONE']            # 1 at scale 2^S  (so 1/2 = S2 >> 1)
    TT = W['TT']
    for kx in xs:
        for ky in ys:
            dx, dy = kx - px, ky - py
            # g1 = dx(1-t^2) + 2 dy t  = -dx t^2 + 2dy t + dx
            # g2 = -2dx t + dy(1-t^2)  = -dy t^2 - 2dx t + dy
            # constraint: +-2 g - (1+t^2) S2 <= 0  (S2 carries the scale of dx, dy)
            for (a, b, c) in ((-dx, 2 * dy, dx), (-dy, -2 * dx, dy)):
                for sg in (1, -1):
                    if not qmax_le0(2 * sg * a - S2, 2 * sg * b, 2 * sg * c - S2, t0, t1, TT):
                        return False
    return True


def rfloor(t0):
    """floor of r(t0) * 2^S, r(t) = (1 - t^2 + 2t) / (2(1+t^2)), t0 at scale 2^T."""
    TT, ONE = W['TT'], W['ONE']
    num = (TT * TT - t0 * t0 + 2 * t0 * TT) * ONE
    den = 2 * (TT * TT + t0 * t0)
    return num // den


def check_top(task):
    x0, x1, y0, y1, t0, t1 = task
    pts = W['P']; W0 = W['W0']; ONE = W['ONE']
    half2 = ONE * ONE            # (sqrt2/2)^2 = 1/2 at scale 2^(2S) is ONE^2 / 2 -> compare 2*dist^2 > ONE^2
    stack = [(x0, x1, y0, y1, t0, t1, None, 0)]
    nodes = closed = empty = 0
    while stack:
        x0, x1, y0, y1, t0, t1, cand, got = stack.pop()
        nodes += 1
        r = rfloor(t0)
        if x0 < r:
            x0 = r
        if y0 < r:
            y0 = r
        if x0 > x1 or y0 > y1:
            empty += 1
            continue
        if cand is None:
            cand = pts
        keep = []
        add = 0
        for p in cand:
            px, py, w = p
            ex = x0 - px if px < x0 else (px - x1 if px > x1 else 0)
            ey = y0 - py if py < y0 else (py - y1 if py > y1 else 0)
            if 2 * (ex * ex + ey * ey) > half2:
                continue
            if surely_in(px, py, (x0, x1), (y0, y1), t0, t1):
                add += w
            else:
                keep.append(p)
        got += add
        if got >= W0:
            closed += 1
            continue
        wx, wy, wt = x1 - x0, y1 - y0, ((t1 - t0) << W['S']) >> W['T']
        if max(wx, wy) < 4 and t1 - t0 < 4:
            return (nodes, closed, empty, (x0, x1, y0, y1, t0, t1, got))
        if wx >= wy and wx >= wt and wx >= 2:
            m = (x0 + x1) // 2
            stack.append((x0, m, y0, y1, t0, t1, keep, got)); stack.append((m, x1, y0, y1, t0, t1, keep, got))
        elif wy >= wt and wy >= 2:
            m = (y0 + y1) // 2
            stack.append((x0, x1, y0, m, t0, t1, keep, got)); stack.append((x0, x1, m, y1, t0, t1, keep, got))
        else:
            m = (t0 + t1) // 2
            stack.append((x0, x1, y0, y1, t0, m, keep, got)); stack.append((x0, x1, y0, y1, m, t1, keep, got))
    return (nodes, closed, empty, None)


def init(payload):
    W.update(payload)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('cert')
    ap.add_argument('--procs', type=int, default=10)
    ap.add_argument('--grid', type=int, default=8)
    a = ap.parse_args()
    t_start = time.time()
    toks = open(a.cert).read().split()
    K, Lint, W0, n = (int(v) for v in toks[:4])
    assert len(toks) == 4 + 3 * n
    P = [(int(toks[4 + 3 * i]), int(toks[5 + 3 * i]), int(toks[6 + 3 * i])) for i in range(n)]
    ok = True
    wt = {}
    for (x, y, w) in P:
        ok &= w > 0 and 0 <= x <= Lint and 0 <= y <= Lint and (x, y) not in wt
        wt[(x, y)] = w
    for (x, y, w) in P:           # full dihedral group of the square, all 8 images
        for (u, v) in ((Lint - x, y), (x, Lint - y), (Lint - x, Lint - y), (y, x), (Lint - y, x),
                       (y, Lint - x), (Lint - y, Lint - x)):
            ok &= wt.get((u, v)) == w
    total = sum(w for (_, _, w) in P)
    ok &= total < 17 * W0
    ok &= (TM_NUM + (1 << TM_LOG)) ** 2 > 2 * (1 << TM_LOG) ** 2 and TM_NUM < (1 << TM_LOG)
    ok &= 2 * Lint >= 3 * (1 << K)          # L/2 >= 3/4 > sqrt2/2: upper containment implied
    print(f"L = {Lint}/2^{K}; {n} points; W0 = {W0}; total = {total} (17 W0 - total = {17 * W0 - total})")
    print("exact checks (8 D4 images, positivity, inside, distinct, total < 17 W0, TM):", "PASS" if ok else "FAIL")
    if not ok:
        print("NOT VERIFIED"); return 1
    S = K + EXTRA_S; T = TM_LOG + EXTRA_T
    ONE, TT = 1 << S, 1 << T
    pts = [(x << (S - K), y << (S - K), w) for (x, y, w) in P]
    half = Lint << (S - K - 1)
    TMs = TM_NUM << (T - TM_LOG)
    g = a.grid
    tasks = [(half * i // g, half * (i + 1) // g, half * j // g, half * (j + 1) // g, TMs * k // g, TMs * (k + 1) // g)
             for i in range(g) for j in range(g) for k in range(g)]
    nodes = closed = empty = 0
    fail = None
    with Pool(a.procs, initializer=init, initargs=({'P': pts, 'W0': W0, 'ONE': ONE, 'TT': TT, 'S': S, 'T': T},)) as pool:
        for (nd, cl, em, fb) in pool.imap_unordered(check_top, tasks):
            nodes += nd; closed += cl; empty += em
            if fb is not None:
                fail = fb; pool.terminate(); break
    print(f"top boxes {len(tasks)}, nodes {nodes}, closed {closed}, empty {empty}, time {time.time() - t_start:.1f}s")
    if fail:
        x0, x1, y0, y1, t0, t1, got = fail
        print(f"FAIL near x={x0 / ONE:.9f} y={y0 / ONE:.9f} tau={t0 / TT:.9f} weight {got}/{W0}")
        print("NOT VERIFIED"); return 1
    print(f"VERIFIED (independent recheck): every closed unit square in [0,{Lint}/2^{K}]^2 has weight >= W0; "
          f"total < 17 W0; hence s_17 >= {Lint}/2^{K}.")
    return 0


if __name__ == '__main__':
    sys.exit(main())
