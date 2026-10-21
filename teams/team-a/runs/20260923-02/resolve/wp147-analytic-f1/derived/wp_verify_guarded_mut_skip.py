#!/usr/bin/env python3
"""wp_verify.py -- EXACT-INTEGER verifier for weighted unavoidable point sets.

Team B worker `wpoint`, round 20260922-01.  Python 3.12 standard library only.
No floating point is used in any decision: every test below is an exact
comparison between Python integers.  (Floats appear only in printed summaries.)

Certificate format (same as archive/legacy_workspace/myverify.c):
    first line  "K Lint W0 n"
    then n lines "X Y w"
meaning L = Lint / 2^K, points p_i = (X_i, Y_i) / 2^K, integer weights w_i > 0.

WHAT IS VERIFIED (printed as VERIFIED only if all hold):
 (A) exact integer checks: points distinct, inside [0,L]^2, w_i > 0,
     the weighted set is invariant under s1:(x,y)->(L-x,y) and s2:(x,y)->(y,x),
     and sum w_i < NSQ * W0   (NSQ = 17 unless overridden).
 (B) every CLOSED unit square S(c,theta) contained in [0,L]^2 contains points
     of total weight >= W0.
By the D4 lemma (proved in WP_THEOREM.tex) it suffices to treat centres
c in [0,L/2]^2 and theta in [0,pi/4].  We write theta = 2 atan(tau) with
tau in [0, TM], TM = 1697/4096 > tan(pi/8) (checked exactly).  Then
cos = (1-tau^2)/(1+tau^2), sin = 2 tau/(1+tau^2).

For p = (px,py) and d = p - c the closed square contains p iff
    |d.u| <= 1/2 and |d.v| <= 1/2 , u = (cos,sin), v = (-sin,cos),
and, multiplying by 1+tau^2 > 0, iff the four quantities
    F1 =  dx(1-t^2) + 2 dy t - (1+t^2)/2
    F2 = -dx(1-t^2) - 2 dy t - (1+t^2)/2
    F3 = -2 dx t + dy(1-t^2) - (1+t^2)/2
    F4 =  2 dx t - dy(1-t^2) - (1+t^2)/2
are all <= 0.  For t in [0,1) each Fi is affine in (cx,cy) with coefficients
of fixed sign, so its maximum over a centre box is attained at a fixed corner
(F1:(x0,y0), F2:(x1,y1), F3:(x1,y0), F4:(x0,y1)); at that corner Fi is a
quadratic A t^2 + B t + C whose maximum over [t0,t1] is decided EXACTLY
(endpoint values, and the vertex value when A<0 and the vertex is interior).
A point is counted for a box only if all four maxima are <= 0 ("surely in").
Boxes are bisected until the surely-in weight reaches W0.  Boxes containing
no admissible placement (c_x < r(t0) or c_y < r(t0), r = (cos+sin)/2 which is
increasing in t) are discarded; admissible placements of a box always satisfy
c >= r(t0), so replacing x0 by a dyadic lower bound of r(t0) is a valid clip.
Dropping a candidate point is always sound (it only lowers the counted weight);
so the "surely out" filters are optimisations only.

Usage:  python wp_verify.py CERT [--nsq 17] [--procs 10] [--grid 16] [--tgrid 8]
"""
import sys, time, argparse
from multiprocessing import Pool

TMN, TMD_LOG = 1697, 12          # TM = 1697 / 2^12
EXTRA = 34                       # extra binary digits for box coordinates

G = {}                           # per-process globals


def init_globals(pts, K, Lint, W0):
    S = K + EXTRA
    T = TMD_LOG + EXTRA
    G['S'], G['T'] = S, T
    G['H'] = 1 << (S - 1)                       # 1/2 at scale 2^S
    G['PTS'] = [(x << (S - K), y << (S - K), w) for (x, y, w) in pts]
    G['W0'] = W0
    G['E0'] = 1 << (2 * T)                      # constant term scale
    G['HALF2'] = (1 << (2 * S)) // 2           # (1/2) at scale 2^(2S): radius^2 bound


def rlow(t0):
    """Return an integer R at scale 2^S with R/2^S <= r(t0) = (1-t0^2+2 t0)/(2(1+t0^2)),
    t0 given as integer at scale 2^T.  Exact floor."""
    S, T = G['S'], G['T']
    one = 1 << (2 * T)
    num = (one - t0 * t0 + 2 * t0 * (1 << T)) << S
    den = 2 * (one + t0 * t0)
    return num // den            # floor: num,den > 0


def process_box(x0, x1, y0, y1, t0, t1, cand):
    """Returns (status, sure_weight, undecided_list).
    status: -1 no admissible placement; else weight of surely-in points."""
    S, T, H, E0 = G['S'], G['T'], G['H'], G['E0']
    r = rlow(t0)
    if x0 < r:
        x0 = r
    if y0 < r:
        y0 = r
    if x0 > x1 or y0 > y1:
        return -1, 0, None, x0, y0
    a0, b0 = t0 * t0, t0 << T
    a1, b1 = t1 * t1, t1 << T
    TT = 1 << T
    HALF2 = G['HALF2']
    Hq = H * H   # (1/2)^2 at scale 2^(2S)
    sure = 0
    und = []
    for pt in cand:
        px, py, w = pt
        # --- cheap exact filters -------------------------------------------
        # distance from p to the centre box
        ex = x0 - px if px < x0 else (px - x1 if px > x1 else 0)
        ey = y0 - py if py < y0 else (py - y1 if py > y1 else 0)
        if ex * ex + ey * ey > HALF2:        # |p-c| > sqrt(2)/2 for all c: surely out
            continue
        # farthest corner distance <= 1/2  => p in the inscribed disc: surely in
        fx = px - x0 if px - x0 > x1 - px else x1 - px
        fy = py - y0 if py - y0 > y1 - py else y1 - py
        if fx * fx + fy * fy <= Hq:
            sure += w
            continue
        # --- exact quadratic tests ------------------------------------------
        ok = True
        # F1 at (x0,y0)
        DX = px - x0; DY = py - y0
        A = -(DX + H); B = 2 * DY; C = DX - H
        if A * a0 + B * b0 + C * E0 > 0 or A * a1 + B * b1 + C * E0 > 0:
            ok = False
        elif A < 0 and B * B > 4 * A * C and 2 * (-A) * t0 < B * TT < 2 * (-A) * t1:
            ok = False
        if ok:
            # F2 at (x1,y1)
            DX = px - x1; DY = py - y1
            A = DX - H; B = -2 * DY; C = -DX - H
            if A * a0 + B * b0 + C * E0 > 0 or A * a1 + B * b1 + C * E0 > 0:
                ok = False
            elif A < 0 and B * B > 4 * A * C and 2 * (-A) * t0 < B * TT < 2 * (-A) * t1:
                ok = False
        if ok:
            # F3 at (x1,y0)
            DX = px - x1; DY = py - y0
            A = -(DY + H); B = -2 * DX; C = DY - H
            if A * a0 + B * b0 + C * E0 > 0 or A * a1 + B * b1 + C * E0 > 0:
                ok = False
            elif A < 0 and B * B > 4 * A * C and 2 * (-A) * t0 < B * TT < 2 * (-A) * t1:
                ok = False
        if ok:
            # F4 at (x0,y1)
            DX = px - x0; DY = py - y1
            A = DY - H; B = 2 * DX; C = -DY - H
            if A * a0 + B * b0 + C * E0 > 0 or A * a1 + B * b1 + C * E0 > 0:
                ok = False
            elif A < 0 and B * B > 4 * A * C and 2 * (-A) * t0 < B * TT < 2 * (-A) * t1:
                ok = False
        if ok:
            sure += w
        else:
            und.append(pt)
    return 0, sure, und, x0, y0


def solve_task(task):
    """Depth-first bisection of one top-level box.  Returns statistics."""
    x0, x1, y0, y1, t0, t1, minw_s, minw_t, maxfail = task
    W0 = G['W0']
    S, T = G['S'], G['T']
    stack = [(x0, x1, y0, y1, t0, t1, G['PTS'], 0)]
    nodes = 0
    closed = 0
    empty = 0
    maxdepth = 0
    fails = []
    while stack:
        x0, x1, y0, y1, t0, t1, cand, inh = stack.pop()
        nodes += 1
        st, sure, und, x0, y0 = process_box(x0, x1, y0, y1, t0, t1, cand)
        if st == -1:
            empty += 1
            continue
        tot = inh + sure
        if tot >= W0:
            closed += 1
            continue
        wx, wy = x1 - x0, y1 - y0
        # angle width weighted 1.5 (tau-width -> displacement), compared at common scale
        wt = (3 * (t1 - t0) << S) >> (T + 1)
        if max(wx, wy) < minw_s and (t1 - t0) < minw_t:
            fails.append((x0, x1, y0, y1, t0, t1, tot))
            if len(fails) >= maxfail:
                break
            continue
        if wx >= wy and wx >= wt:
            if wx < 2:
                fails.append((x0, x1, y0, y1, t0, t1, tot)); break
            m = (x0 + x1) >> 1
            stack.append((x0, m, y0, y1, t0, t1, und, tot))
            stack.append((m, x1, y0, y1, t0, t1, und, tot))
        elif wy >= wt:
            if wy < 2:
                fails.append((x0, x1, y0, y1, t0, t1, tot)); break
            m = (y0 + y1) >> 1
            stack.append((x0, x1, y0, m, t0, t1, und, tot))
            stack.append((x0, x1, m, y1, t0, t1, und, tot))
        else:
            if t1 - t0 < 2:
                fails.append((x0, x1, y0, y1, t0, t1, tot)); break
            m = (t0 + t1) >> 1
            stack.append((x0, x1, y0, y1, t0, m, und, tot))
            stack.append((x0, x1, y0, y1, m, t1, und, tot))
    return nodes, closed, empty, fails, len(stack)


def solve_task_indexed(item):
    i, task = item
    return i, solve_task(task)


def worker_init(pts, K, Lint, W0):
    init_globals(pts, K, Lint, W0)


def read_cert(path):
    with open(path) as f:
        toks = f.read().split()
    if len(toks) < 4:
        raise SystemExit("REJECTED CERTIFICATE: fewer than 4 tokens")
    K, Lint, W0, n = int(toks[0]), int(toks[1]), int(toks[2]), int(toks[3])
    if K < 0 or n < 0 or len(toks) != 4 + 3 * n:
        raise SystemExit("REJECTED CERTIFICATE: grammar (K>=0, n>=0, exactly 4+3n tokens)")
    pts = []
    for i in range(n):
        x, y, w = int(toks[4 + 3 * i]), int(toks[5 + 3 * i]), int(toks[6 + 3 * i])
        pts.append((x, y, w))
    return K, Lint, W0, pts


def exact_checks(K, Lint, W0, pts, nsq):
    ok = True
    d = {}
    for (x, y, w) in pts:
        if w <= 0:
            print("FAIL: nonpositive weight"); ok = False
        if not (0 <= x <= Lint and 0 <= y <= Lint):
            print("FAIL: point outside container"); ok = False
        if (x, y) in d:
            print("FAIL: duplicate point"); ok = False
        d[(x, y)] = w
    for (x, y, w) in pts:
        if d.get((Lint - x, y)) != w:
            print("FAIL: not invariant under x->L-x at", x, y); ok = False; break
        if d.get((y, x)) != w:
            print("FAIL: not invariant under (x,y)->(y,x) at", x, y); ok = False; break
    tot = sum(w for (_, _, w) in pts)
    if not tot < nsq * W0:
        print("FAIL: total weight", tot, ">=", nsq, "* W0"); ok = False
    # TM > tan(pi/8) = sqrt2 - 1  <=>  (TM+1)^2 > 2  <=> (1697+4096)^2 > 2*4096^2
    if not (TMN + (1 << TMD_LOG)) ** 2 > 2 * (1 << TMD_LOG) ** 2:
        print("FAIL: TM too small"); ok = False
    if not TMN < (1 << TMD_LOG):
        print("FAIL: TM >= 1"); ok = False
    # r <= sqrt2/2 < L/2 needed for the upper containment constraint to be implied
    # sufficient: L/2 >= 3/4 (> sqrt2/2), i.e. 2*Lint >= 3*2^K
    if not 2 * Lint >= 3 * (1 << K):
        print("FAIL: L too small for the implied upper containment bound"); ok = False
    return ok, tot


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('cert')
    ap.add_argument('--nsq', type=int, default=17)
    ap.add_argument('--procs', type=int, default=10)
    ap.add_argument('--grid', type=int, default=16)
    ap.add_argument('--tgrid', type=int, default=8)
    ap.add_argument('--minw', type=float, default=1e-7, help='give-up width (real units)')
    ap.add_argument('--maxfail', type=int, default=1)
    ap.add_argument('--failout', default=None, help='(discovery aid) write failing boxes as JSON')
    a = ap.parse_args()
    _bad = [nm for nm, bad in (('grid<1', a.grid < 1), ('tgrid<1', a.tgrid < 1),
                              ('maxfail<1', a.maxfail < 1), ('nsq<1', a.nsq < 1),
                              ('procs<1', a.procs < 1),
                              ('minw not finite >0', not (0 < a.minw < float('inf')))) if bad]
    if _bad:
        print("REJECTED OPTIONS:", ", ".join(_bad)); print("NOT VERIFIED"); return 2
    K, Lint, W0, pts = read_cert(a.cert)
    if W0 < 1:
        print("REJECTED CERTIFICATE: W0 < 1"); print("NOT VERIFIED"); return 2
    t_start = time.time()
    ok, tot = exact_checks(K, Lint, W0, pts, a.nsq)
    print(f"cert: L = {Lint}/2^{K} = {Lint / (1 << K):.10f}, n = {len(pts)}, W0 = {W0}, "
          f"total = {tot} (= {tot / W0:.6f} W0, need < {a.nsq})")
    print("exact checks (distinct, inside, w>0, D4-invariant, total<nsq*W0, TM>tan(pi/8)):",
          "PASS" if ok else "FAIL")
    if not ok:
        print("NOT VERIFIED"); return 1
    S = K + EXTRA
    T = TMD_LOG + EXTRA
    half = Lint << (S - K - 1)          # L/2 at scale 2^S
    TMs = TMN << (T - TMD_LOG)         # TM at scale 2^T
    g, tg = a.grid, a.tgrid
    minw_s = max(2, int(a.minw * (1 << S)))
    minw_t = max(2, int(a.minw * (1 << T)))
    tasks = []
    for ix in range(g):
        for iy in range(g):
            for it in range(tg):
                tasks.append((half * ix // g, half * (ix + 1) // g,
                              half * iy // g, half * (iy + 1) // g,
                              TMs * it // tg, TMs * (it + 1) // tg,
                              minw_s, minw_t, a.maxfail))
    tasks = tasks[:1]
    # coverage of the domain by the task boxes is by construction: consecutive
    # integer breakpoints half*i//g, i=0..g, run from 0 to half (resp. 0 to TMs).
    nodes = closed = empty = 0
    fails = []
    expected = a.grid * a.grid * a.tgrid
    seen = []
    incomplete = []
    with Pool(a.procs, initializer=worker_init, initargs=(pts, K, Lint, W0)) as pool:
        for idx, res in pool.imap_unordered(solve_task_indexed, list(enumerate(tasks)), chunksize=1):
            n_, c_, e_, f_, rem_ = res
            nodes += n_; closed += c_; empty += e_
            fails.extend(f_)
            seen.append(idx)
            if rem_ != 0 or n_ != 2 * (c_ + e_ + len(f_)) + rem_ - 1:
                incomplete.append(idx)
            if fails and len(fails) >= a.maxfail:
                pool.terminate()
                break
    el = time.time() - t_start
    print(f"top-level boxes {len(tasks)}, nodes {nodes}, closed {closed}, "
          f"empty(inadmissible) {empty}, failures {len(fails)}, time {el:.1f}s")
    if fails:
        for fb in fails[:5]:
            x0, x1, y0, y1, t0, t1, tw = fb
            print("  FAIL box x[%.9f,%.9f] y[%.9f,%.9f] tau[%.9f,%.9f] weight %d/%d" % (
                x0 / 2 ** S, x1 / 2 ** S, y0 / 2 ** S, y1 / 2 ** S, t0 / 2 ** T, t1 / 2 ** T, tw, W0))
        if a.failout:
            import json
            json.dump([[(x0 + x1) / 2 / 2 ** S, (y0 + y1) / 2 / 2 ** S, (t0 + t1) / 2 / 2 ** T, tw / W0]
                       for (x0, x1, y0, y1, t0, t1, tw) in fails], open(a.failout, 'w'))
        print("NOT VERIFIED")
        return 1
    if len(tasks) != expected or sorted(seen) != list(range(expected)) or incomplete:
        print(f"NOT VERIFIED: incomplete traversal (tasks {len(tasks)}/{expected}, "
              f"results {len(seen)}, incomplete {len(incomplete)})")
        return 1
    print(f"VERIFIED: every closed unit square inside [0,{Lint}/2^{K}]^2 carries weight >= W0 "
          f"and the total weight is < {a.nsq} W0.  Hence s_{a.nsq} >= {Lint}/2^{K}.")
    return 0


if __name__ == '__main__':
    sys.exit(main())
