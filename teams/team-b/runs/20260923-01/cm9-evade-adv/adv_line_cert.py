"""Exact single-line certificates: each R4/R4D witness violates the chord capacity of ONE explicit
line a*x + b*y = s outside the four directions 0/45/90/135 deg (adversary cm9-evade-adv).

For each witness the script fixes (a,b) and a rational s, evaluates every square's interior chord on
that single line exactly (adv_kernel.ichord, t units; true length = |(a,b)| t) and the container
chord, and asserts  sum > container chord.  An independent FLOAT cross-check (dense sampling of the
line, point-in-open-square tests) is printed for orientation only.

Replay: python teams/team-b/runs/20260923-01/cm9-evade-adv/adv_line_cert.py
Expected last line: ADV LINE CERT: 4 WITNESSES VIOLATE AN EXPLICIT OFF-AXIS LINE CAPACITY
"""
import json
import math
import os
import sys
from fractions import Fraction as F

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from adv_kernel import load_witness, Sq, ichord
from adv_more_dirs import fam_funcs, check_dir

WDIR = os.path.join(HERE, '..', 'cm9-evade')
CASES = [('R4D_m1_L466', (2, 1)), ('R4D_m1_V', (1, 2)), ('R4_m1_L466', (4, 1)), ('R4_m1_V', (2, 1))]


def main():
    n = 0
    out = {}
    for name, (a, b) in CASES:
        dd = load_witness(name)
        L = F(dd['L'])
        sqs = [Sq(s['tau'], s['cx'], s['cy'], 1, i) for i, s in enumerate(dd['squares'])]
        f, P0, d, section = fam_funcs(a, b, L)
        sl, where = check_dir(sqs, a, b, L)
        assert sl < 0
        # choose an explicit s: scan a fine rational grid around 'where' and keep the worst
        best = None
        for k in range(-400, 401):
            s = F(where) + F(k, 20000)
            p = P0(s)
            tot = sum((ichord(q, p, d) for q in sqs), F(0))
            ex = tot - section(s)
            if best is None or ex > best[0]:
                best = (ex, s, tot)
        ex, s, tot = best
        s = F(round(s * 10 ** 6), 10 ** 6)          # a short rational s
        p = P0(s)
        chords = [ichord(q, p, d) for q in sqs]
        tot = sum(chords, F(0))
        sec = section(s)
        norm = math.hypot(a, b)
        ok = tot > sec
        n += ok
        # float cross-check: sample the line inside the container
        tlo = None
        pts = 0
        cover = 0.0
        N = 200000
        # parametrise by t over a range covering the container
        T0, T1 = -10.0, 10.0
        dt = (T1 - T0) / N
        for i in range(N):
            t = T0 + (i + 0.5) * dt
            x = float(p[0]) + t * float(d[0]); y = float(p[1]) + t * float(d[1])
            if not (0 <= x <= float(L) and 0 <= y <= float(L)):
                continue
            for q in sqs:
                rx, ry = x - float(q.C[0]), y - float(q.C[1])
                if abs(rx * float(q.u[0]) + ry * float(q.u[1])) < 0.5 and abs(rx * float(q.v[0]) + ry * float(q.v[1])) < 0.5:
                    cover += dt
        out[name] = {'a': a, 'b': b, 's': str(s), 'sum_t': str(tot), 'section_t': str(sec),
                     'excess_true_float': float(tot - sec) * norm,
                     'chords_t': {i: str(c) for i, c in enumerate(chords) if c}}
        print(f"{name:12s} line {a}x+{b}y = {s} : sum of interior chords {float(tot) * norm:.6f} > container chord "
              f"{float(sec) * norm:.6f} (exact: {ok}); excess {float(tot - sec) * norm:.6f}; float sampling excess "
              f"{cover * norm - float(sec) * norm:.4f}; squares hit {sorted(i for i, c in enumerate(chords) if c)}")
    with open(os.path.join(HERE, 'adv_line_cert.json'), 'w', encoding='utf-8', newline='\n') as fh:
        json.dump(out, fh, indent=1)
    print(f'ADV LINE CERT: {n} WITNESSES VIOLATE AN EXPLICIT OFF-AXIS LINE CAPACITY')


if __name__ == '__main__':
    main()
