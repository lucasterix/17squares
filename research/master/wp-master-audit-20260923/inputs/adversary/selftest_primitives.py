#!/usr/bin/env python3
"""selftest_primitives.py -- randomized EXACT tests of wp_adv_check's primitives.

This is a sanity harness, not a proof (the proofs are in AUDIT.md).  It checks, with
exact Fractions and a fixed seed (deterministic):
  T1  soundness of box_test: every point declared sure lies in S(c, 2 atan t) for all
      sampled exact rational placements (c,t) of the box (corners, t endpoints, the
      rational vertex neighbourhood, random interior samples);
  T2  tightness of box_test: every point NOT declared sure (and not dropped) is excluded
      by some sampled placement of the box (the test is an exact characterisation);
  T3  every dropped point is excluded from all sampled placements;
  T4  r_floor(tau) <= 2^S r(t) < r_floor(tau)+1 exactly, and containment of S(c,theta)
      in the quarter strip implies c >= r(t) (vertex check with exact rationals);
  T5  the half-angle formulas agree with math.cos/sin (float, discovery-only sanity);
  T6  exact weight of random contained squares of the frozen certificate is >= W0.
Usage: python selftest_primitives.py [--cases N] [--seed S]
"""
import argparse
import math
import os
import random
import sys
from fractions import Fraction as F

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wp_adv_check as chk   # noqa: E402  (own code)

HALF = F(1, 2)


def member(px, py, cx, cy, t):
    """Exact: (px,py) in S((cx,cy), 2 atan t)."""
    den = 1 + t * t
    cs = (1 - t * t) / den
    sn = 2 * t / den
    dx, dy = px - cx, py - cy
    a = dx * cs + dy * sn
    b = -dx * sn + dy * cs
    return abs(a) <= HALF and abs(b) <= HALF


def samples_t(t0, t1, rng, extra):
    ts = {t0, t1, (t0 + t1) / 2}
    for _ in range(extra):
        ts.add(t0 + (t1 - t0) * F(rng.randrange(0, 1001), 1000))
    return sorted(ts)


def vertex_ts(DX, DY, h, t0, t1):
    """Rational points near the vertices of the 16 quadratics (real units)."""
    out = []
    for (A, B, C) in ((-DX - h, 2 * DY, DX - h), (DX - h, -2 * DY, -DX - h),
                      (-DY - h, -2 * DX, DY - h), (DY - h, 2 * DX, -DY - h)):
        if A != 0:
            v = F(-B, 2 * A)
            for eps in (0, F(1, 10 ** 12), -F(1, 10 ** 12)):
                w = v + eps
                if t0 <= w <= t1:
                    out.append(w)
    return out


def run(cases, seed):
    rng = random.Random(seed)
    K = 14
    chk.worker_init([], K, 1, None)
    S, T, h = chk.W['S'], chk.W['T'], chk.W['h']
    sc, tc = 1 << S, 1 << T
    n_sure = n_und = n_drop = 0
    bad = []
    for case in range(cases):
        # random box near a random point; widths from tiny to large
        scale = rng.choice([2 ** -3, 2 ** -6, 2 ** -10, 2 ** -16])
        X0 = rng.randrange(0, 3 * sc)
        X1 = X0 + rng.randrange(0, int(scale * sc) + 1)
        Y0 = rng.randrange(0, 3 * sc)
        Y1 = Y0 + rng.randrange(0, int(scale * sc) + 1)
        tmax = rng.choice([int(0.4143 * tc), int(0.9 * tc)])
        t0 = rng.randrange(0, tmax)
        t1 = min(tmax, t0 + rng.randrange(0, int(scale * tc) + 1))
        # candidate points: around the box at distance ~ 0.5..0.75 (boundary region) and random
        pts = []
        cxm, cym = (X0 + X1) // 2, (Y0 + Y1) // 2
        for _ in range(12):
            ang = rng.random() * 2 * math.pi            # discovery-only float to place points
            rad = rng.uniform(0.3, 0.75)
            PX = cxm + int(rad * math.cos(ang) * sc)
            PY = cym + int(rad * math.sin(ang) * sc)
            pts.append((PX, PY, 1))
        sure_w, und = chk.box_test(X0, X1, Y0, Y1, t0, t1, pts)
        und_set = set(und)
        # classify: sure = not in und and not dropped; need to recompute which were dropped
        for pt in pts:
            PX, PY, _ = pt
            one_sure, one_und = chk.box_test(X0, X1, Y0, Y1, t0, t1, [pt])
            kind = 'sure' if one_sure else ('und' if one_und else 'drop')
            assert (kind == 'und') == (pt in und_set)
            px, py = F(PX, sc), F(PY, sc)
            ft0, ft1 = F(t0, tc), F(t1, tc)
            cxs = sorted({F(X0, sc), F(X1, sc), F(X0 + X1, 2 * sc), F(X0, sc) + (F(X1 - X0, sc)) * F(rng.randrange(1001), 1000)})
            cys = sorted({F(Y0, sc), F(Y1, sc), F(Y0 + Y1, 2 * sc), F(Y0, sc) + (F(Y1 - Y0, sc)) * F(rng.randrange(1001), 1000)})
            ts = samples_t(ft0, ft1, rng, 3)
            for DXs in (X0 - PX, X1 - PX):
                for DYs in (Y0 - PY, Y1 - PY):
                    ts += vertex_ts(F(DXs, sc), F(DYs, sc), HALF, ft0, ft1)
            ts = sorted(set(ts))
            found_out = False
            for cx in cxs:
                for cy in cys:
                    for t in ts:
                        if not member(px, py, cx, cy, t):
                            found_out = True
                            if kind == 'sure':
                                bad.append(('T1 sure but excluded', case, pt, (cx, cy, t)))
                            break
                    if found_out:
                        break
                if found_out:
                    break
            if kind == 'sure':
                n_sure += 1
            elif kind == 'und':
                n_und += 1
                if not found_out:
                    bad.append(('T2 undecided but no excluding sample found', case, pt, (X0, X1, Y0, Y1, t0, t1)))
            else:
                n_drop += 1
                # dropped: must be excluded from every sampled placement
                for cx in cxs:
                    for cy in cys:
                        for t in ts:
                            if member(px, py, cx, cy, t):
                                bad.append(('T3 dropped but included', case, pt, (cx, cy, t)))
    print(f'T1-T3: {cases} random boxes, sure {n_sure}, undecided {n_und}, dropped {n_drop}, violations {len(bad)}')
    for b in bad[:10]:
        print('  ', b)

    # T4: r_floor exactness and the containment clip
    bad4 = 0
    for _ in range(2000):
        tau = rng.randrange(0, int(0.41421356 * tc))
        R = chk.r_floor(tau, S, T)
        t = F(tau, tc)
        r = (1 - t * t + 2 * t) / (2 * (1 + t * t))
        if not (F(R, sc) <= r < F(R + 1, sc)):
            bad4 += 1
        # a contained square with this t: min vertex x-coordinate is cx - r
        cs, sn = (1 - t * t) / (1 + t * t), 2 * t / (1 + t * t)
        cx = r + F(rng.randrange(0, 1000), 10 ** 6)
        xs = [cx + e1 * cs / 2 - e2 * sn / 2 for e1 in (-1, 1) for e2 in (-1, 1)]
        if min(xs) != cx - r:
            bad4 += 1
        # monotonicity on [0, sqrt2-1]: r(t') >= r(t) for random t' in [t, sqrt2-1]
        t2 = t + (F(41421356, 10 ** 8) - t) * F(rng.randrange(0, 1001), 1000)
        r2 = (1 - t2 * t2 + 2 * t2) / (2 * (1 + t2 * t2))
        if r2 < r:
            bad4 += 1
    print(f'T4: r_floor/clip/monotonicity violations {bad4}')

    # T5: half-angle formulas vs float trig (discovery-only sanity)
    worst = 0.0
    for _ in range(1000):
        t = rng.random() * 0.5
        th = 2 * math.atan(t)
        worst = max(worst, abs((1 - t * t) / (1 + t * t) - math.cos(th)), abs(2 * t / (1 + t * t) - math.sin(th)))
    print(f'T5: max |half-angle - trig| (float) = {worst:.2e}')
    return len(bad) + bad4


def t6(nsamp, seed):
    rng = random.Random(seed + 1)
    here = os.path.dirname(os.path.abspath(__file__))
    root = os.path.normpath(os.path.join(here, '..', '..', '..', '..', '..'))
    cert = os.path.join(root, 'research', 'master', 'wp-review-20260923', 'inputs', 'WP_L1176_256.txt')
    K, Lint, W0, pts = chk.parse_cert(open(cert, 'rb').read())
    L = F(Lint, 1 << K)
    P = [(F(X, 1 << K), F(Y, 1 << K), w) for (X, Y, w) in pts]
    mn = None
    for _ in range(nsamp):
        t = F(rng.randrange(0, 41421), 100000)
        r = (1 - t * t + 2 * t) / (2 * (1 + t * t))
        cx = r + (L - 2 * r) * F(rng.randrange(0, 10 ** 6), 10 ** 6)
        cy = r + (L - 2 * r) * F(rng.randrange(0, 10 ** 6), 10 ** 6)
        wsum = sum(w for (px, py, w) in P if abs(px - cx) <= 1 and abs(py - cy) <= 1 and member(px, py, cx, cy, t))
        mn = wsum if mn is None or wsum < mn else mn
    print(f'T6: {nsamp} random contained squares of the frozen certificate, min weight {mn} (W0 = {W0}), '
          f'{"OK" if mn >= W0 else "VIOLATION"}')
    return 0 if mn >= W0 else 1


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--cases', type=int, default=3000)
    ap.add_argument('--seed', type=int, default=20260923)
    ap.add_argument('--t6', type=int, default=300)
    a = ap.parse_args()
    nb = run(a.cases, a.seed) + t6(a.t6, a.seed)
    print('SELFTEST', 'PASS' if nb == 0 else 'FAIL')
    sys.exit(0 if nb == 0 else 1)
