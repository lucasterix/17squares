#!/usr/bin/env python3
"""frozen_diff_test.py -- FOR INFORMATION ONLY (disclosed producer execution).

Runs the FROZEN producer routine process_box (copy of
04b96a7:research/master/wp-review-20260923/inputs/wp_verify.py, sha256 checked,
written to ./frozen/wp_verify.py) as the OBJECT UNDER ATTACK and compares its
per-point decisions with the auditor's own exact classification:

  p is surely in over a box  <=>  for i=1..4:  max over ALL FOUR centre corners
  and over t in [t0,t1] of F_i(corner,t) <= 0,

where F_i is computed from the definition (p-c).u, (p-c).v with the rational
half-angle cosine/sine, and the maximum over t of each quadratic is evaluated
exactly (endpoints and interior vertex value).  Taking the maximum over all four
corners does not use the producer's fixed-corner claim (an affine function of
c attains its maximum over a rectangle at a corner).

Soundness violation  = producer counts p (sure) but auditor's max > 0.
Exactness deviation  = producer leaves p undecided though auditor says sure
                       (harmless for soundness; recorded).
Drop deviation       = producer drops p though auditor says p is in some square
                       of the box at a sampled placement (harmless; recorded).
SANITY/COMPUTED: finite random + targeted sample; not a proof.  The proof is
the analytic derivation in REPORT.md section 4.

Replay (from the worktree root):
  /opt/homebrew/bin/python3 teams/team-a/runs/20260923-02/wp147-analytic/frozen_diff_test.py
"""
import hashlib
import importlib.util
import json
import os
import random
import subprocess
import sys
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..', '..'))
GIT = '/Library/Developer/CommandLineTools/usr/bin/git'
SHA = '30cd14c96c2ead20792467c635f6ed8ef86f6ecc28cc791c9f848c432b3f6836'


def frozen_copy():
    d = os.path.join(HERE, 'frozen')
    p = os.path.join(d, 'wp_verify.py')
    if not os.path.exists(p):
        os.makedirs(d, exist_ok=True)
        raw = subprocess.run([GIT, '-C', ROOT, 'show',
                              '04b96a7:research/master/wp-review-20260923/inputs/wp_verify.py'],
                             check=True, capture_output=True).stdout
        with open(p, 'wb') as f:
            f.write(raw)
    with open(p, 'rb') as f:
        assert hashlib.sha256(f.read()).hexdigest() == SHA, 'frozen copy hash mismatch'
    return p


def load(p):
    spec = importlib.util.spec_from_file_location('wp_frozen', p)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def cs(t):
    den = 1 + t * t
    return (1 - t * t) / den, 2 * t / den


def F(i, p, c, t):
    co, si = cs(t)
    dx, dy = p[0] - c[0], p[1] - c[1]
    du = dx * co + dy * si
    dv = -dx * si + dy * co
    return (1 + t * t) * ({1: du, 2: -du, 3: dv, 4: -dv}[i] - Fr(1, 2))


def qmax(i, p, c, t0, t1):
    # the function t -> F_i(p,c,t) is a quadratic; recover coefficients exactly
    f0, f1, fm = F(i, p, c, Fr(0)), F(i, p, c, Fr(1)), F(i, p, c, Fr(-1))
    A = (f1 + fm) / 2 - f0
    B = (f1 - fm) / 2
    C = f0
    q = lambda t: A * t * t + B * t + C
    cand = [q(t0), q(t1)]
    if A < 0:
        v = -B / (2 * A)
        if t0 <= v <= t1:
            cand.append(q(v))
    return max(cand)


def own_sure(p, x0, x1, y0, y1, t0, t1):
    for i in range(1, 5):
        for c in ((x0, y0), (x0, y1), (x1, y0), (x1, y1)):
            if qmax(i, p, c, t0, t1) > 0:
                return False
    return True


def inside(p, c, t):
    return all(F(i, p, c, t) <= 0 for i in range(1, 5))


def main():
    m = load(frozen_copy())
    K = 14
    Lint = 75264
    m.init_globals([], K, Lint, 10 ** 9)
    S, T = m.G['S'], m.G['T']
    sx, st = 1 << S, 1 << T
    TMs = 1697 << (T - 12)
    rnd = random.Random(20260923)
    stats = {'cases': 0, 'sure': 0, 'undecided': 0, 'dropped': 0,
             'soundness_violations': 0, 'exactness_deviations': 0, 'drop_deviations': 0,
             'targeted_boundary_cases': 0}
    viol = []

    def run_case(pint, x0, x1, y0, y1, t0, t1):
        st_, sure, und, cx0, cy0 = m.process_box(x0, x1, y0, y1, t0, t1, [(pint[0], pint[1], 1)])
        if st_ == -1:
            return
        stats['cases'] += 1
        p = (Fr(pint[0], sx), Fr(pint[1], sx))
        box = (Fr(cx0, sx), Fr(x1, sx), Fr(cy0, sx), Fr(y1, sx), Fr(t0, st), Fr(t1, st))
        mine = own_sure(p, *box)
        if sure == 1:
            stats['sure'] += 1
            if not mine:
                stats['soundness_violations'] += 1
                viol.append([pint, x0, x1, y0, y1, t0, t1])
        elif und:
            stats['undecided'] += 1
            if mine:
                stats['exactness_deviations'] += 1
        else:
            stats['dropped'] += 1
            # sampled placements: a dropped point must lie in none of them
            for _ in range(4):
                c = (box[0] + (box[1] - box[0]) * Fr(rnd.randrange(0, 9), 8),
                     box[2] + (box[3] - box[2]) * Fr(rnd.randrange(0, 9), 8))
                t = box[4] + (box[5] - box[4]) * Fr(rnd.randrange(0, 9), 8)
                if inside(p, c, t):
                    stats['drop_deviations'] += 1
                    break

    shift = S - K
    # random cases near the relevant scale
    for _ in range(6000):
        px = rnd.randrange(0, Lint // 2 + 2000) << shift
        py = rnd.randrange(0, Lint // 2 + 2000) << shift
        w = rnd.choice([sx >> 3, sx >> 5, sx >> 8, sx >> 14, 4])
        x0 = px + rnd.randrange(-int(0.9 * sx), int(0.9 * sx))
        y0 = py + rnd.randrange(-int(0.9 * sx), int(0.9 * sx))
        x0, y0 = max(x0, 0), max(y0, 0)
        tw = rnd.choice([TMs, TMs >> 3, TMs >> 9, TMs >> 20, 1, 0])
        t0 = rnd.randrange(0, TMs - tw + 1)
        run_case((px, py), x0, x0 + rnd.randrange(0, w + 1), y0, y0 + rnd.randrange(0, w + 1), t0, t0 + tw)
    # targeted equality cases at t=0: p on a support line / corner of an
    # axis-parallel unit square whose centre is a box corner (closed-square equality)
    H = sx >> 1
    for _ in range(3000):
        cx = (rnd.randrange(8192, Lint // 2) << shift)
        cy = (rnd.randrange(8192, Lint // 2) << shift)
        a = rnd.choice([-H, H])
        b = rnd.randrange(-H, H + 1) if rnd.random() < 0.5 else rnd.choice([-H, H])
        px, py = (cx + a, cy + b) if rnd.random() < 0.5 else (cx + b, cy + a)
        # degenerate box at the centre, t in [0, tw]
        tw = rnd.choice([0, 0, 1, 1 << 10])
        stats['targeted_boundary_cases'] += 1
        run_case((px, py), cx, cx, cy, cy, 0, tw)
        # box with the centre as the relevant corner of a small box
        e = rnd.choice([0, 1, 1 << 8])
        run_case((px, py), cx - e, cx + e, cy - e, cy + e, 0, 0)
    out = {'label': 'COMPUTED sample (information only); producer routine executed as object under attack',
           'frozen_sha256': SHA, 'stats': stats, 'violations_first5': viol[:5]}
    with open(os.path.join(HERE, 'frozen_diff_out.json'), 'w') as f:
        json.dump(out, f, indent=1)
        f.write('\n')
    print(json.dumps(stats))
    return 1 if stats['soundness_violations'] else 0


if __name__ == '__main__':
    sys.exit(main())
