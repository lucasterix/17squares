#!/usr/bin/env python3
"""Randomised EXACT self-test of thr_verify.py's lower bounds (points + threshold features).

For random top-level boxes of a THR1 certificate, run the verifier's own traversal primitives
(process_box, add_features) depth-first, and for every closed or failing leaf draw random
RATIONAL tracked poses (c, tau) inside the (clipped) leaf box: tau rational in
[t0, t1] cap [0, sqrt2 - 1], theta = 2 arctan tau (cos, sin rational), c rational with
r(tau) <= c <= L/2.  At each pose the exact charge C(Q_h(c, theta)) is computed from scratch
with Fractions (point weights + W_f * [#members in Q >= k_f]) and compared with the leaf's
lower bound 'tot'.  Any pose with C < tot is a soundness bug.  Also checks, for closed leaves,
C >= W0.

usage: python test_leaf_charges.py CERT [--boxes 40] [--poses 3] [--seed 1] [--maxnodes 4000] [--mutant]
"""
import sys, os, random, argparse
from fractions import Fraction as F

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import thr_verify as tv  # noqa: E402


def exact_charge(sites, feats, h, c, tau):
    cx, cy = c
    den = 1 + tau * tau
    co, si = (1 - tau * tau) / den, 2 * tau / den
    inside = []
    for (x, y, w) in sites:
        dx, dy = x - cx, y - cy
        if dx > 1 or dx < -1 or dy > 1 or dy < -1:   # |p-c| > h sqrt2 (h <= 1/2): outside
            inside.append(False)
            continue
        a = dx * co + dy * si
        b = -dx * si + dy * co
        inside.append(-h <= a <= h and -h <= b <= h)
    tot = sum(w for (x, y, w), ins in zip(sites, inside) if ins)
    for (k, W, mem) in feats:
        if sum(1 for i in mem if inside[i]) >= k:
            tot += W
    return tot


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('cert')
    ap.add_argument('--boxes', type=int, default=40)
    ap.add_argument('--poses', type=int, default=3)
    ap.add_argument('--seed', type=int, default=1)
    ap.add_argument('--maxnodes', type=int, default=4000)
    ap.add_argument('--mutant', action='store_true',
                    help='self-test: plant a bug (feature weight added one member early); must report a bug')
    a = ap.parse_args()
    rng = random.Random(a.seed)
    K, Lint, Hint, W0, sites_i, feats = tv.parse_cert_bytes(open(a.cert, 'rb').read())
    bad, _, _ = tv.exact_checks(K, Lint, Hint, W0, sites_i, feats, 17)
    if bad:
        print('exact checks failed:', bad[:3])
    tv.init_globals(sites_i, feats, K, Lint, Hint, W0)
    if a.mutant:
        tv.G['FK'] = [max(1, k - 1) for k in tv.G['FK']]
    S, T = tv.G['S'], tv.G['T']
    sites = [(F(x, 1 << K), F(y, 1 << K), w) for (x, y, w) in sites_i]
    h = F(Hint, 1 << K)
    boxes, half, TMs = tv.build_tasks(K, Lint, 16, 8)
    sq2m1_hi = F(1697, 4096)
    nleaf = npose = nclosed = 0
    worst = None
    for bi in rng.sample(range(len(boxes)), min(a.boxes, len(boxes))):
        stack = [boxes[bi] + (tv.G['PTS'], 0, {})]
        nodes = 0
        while stack and nodes < a.maxnodes:
            x0, x1, y0, y1, t0, t1, cand, inh, cnt = stack.pop()
            nodes += 1
            st, sure, suref, und, x0, y0 = tv.process_box(x0, x1, y0, y1, t0, t1, cand)
            if st == -1:
                continue
            cnt2, fadd = tv.add_features(cnt, suref)
            tot = inh + sure + fadd
            leaf = tot >= W0 or nodes + len(stack) > a.maxnodes
            if not leaf:
                wx, wy = x1 - x0, y1 - y0
                wt = (3 * (t1 - t0) << S) >> (T + 1)
                if wx >= wy and wx >= wt and wx >= 2:
                    m = (x0 + x1) >> 1
                    stack.append((x0, m, y0, y1, t0, t1, und, tot, cnt2)); stack.append((m, x1, y0, y1, t0, t1, und, tot, cnt2))
                    continue
                if wy >= wt and wy >= 2:
                    m = (y0 + y1) >> 1
                    stack.append((x0, x1, y0, m, t0, t1, und, tot, cnt2)); stack.append((x0, x1, m, y1, t0, t1, und, tot, cnt2))
                    continue
                if t1 - t0 >= 2:
                    m = (t0 + t1) >> 1
                    stack.append((x0, x1, y0, y1, t0, m, und, tot, cnt2)); stack.append((x0, x1, y0, y1, m, t1, und, tot, cnt2))
                    continue
            # leaf (closed, or node limit reached): test random tracked rational poses
            nleaf += 1
            if tot >= W0:
                nclosed += 1
            ta, tb = F(t0, 1 << T), F(t1, 1 << T)
            tb = min(tb, sq2m1_hi)
            for _ in range(a.poses):
                if ta > tb:
                    break
                tau = ta + (tb - ta) * F(rng.randrange(0, 1025), 1024)
                if (tau + 1) ** 2 > 2:   # tau > sqrt2 - 1: untracked
                    continue
                r = (1 - tau * tau + 2 * tau) / (2 * (1 + tau * tau))
                xa, xb = max(F(x0, 1 << S), r), min(F(x1, 1 << S), F(Lint, 1 << (K + 1)))
                ya, yb = max(F(y0, 1 << S), r), min(F(y1, 1 << S), F(Lint, 1 << (K + 1)))
                if xa > xb or ya > yb:
                    continue
                cx = xa + (xb - xa) * F(rng.randrange(0, 1025), 1024)
                cy = ya + (yb - ya) * F(rng.randrange(0, 1025), 1024)
                C = exact_charge(sites, feats, h, (cx, cy), tau)
                npose += 1
                if C < tot:
                    print('SOUNDNESS BUG: exact charge', C, '< box lower bound', tot, 'at', float(cx), float(cy), float(tau))
                    sys.exit(1)
                if worst is None or C - tot < worst:
                    worst = C - tot
    print(f'leaves tested {nleaf} (closed {nclosed}), rational poses {npose}, all exact charges >= leaf '
          f'lower bounds (min slack {worst}); ALL OK')


if __name__ == '__main__':
    main()
