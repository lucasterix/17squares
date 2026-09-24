"""cf_c1_numeric.py -- independent NUMERICAL cross-check of the producer's typed control C1 (not an exact proof).

usage: python cf_c1_numeric.py > logs/c1_numeric.json
Data: archive/legacy_workspace/candidate_data.json (E1, 60-digit decimals), read-only.  Decimal, 90 digits.
Own reimplementation of the frame greedy (no producer code): for each wall, obstacles = open intrusion intervals
(along-wall projection of each NON-frame square clipped to the open unit strip at that wall) plus the two corner
cells when occupied; non-corner frame squares are placed leftmost (along-wall coordinate increasing) as unit
intervals avoiding the obstacles.  Reported: count vector, whether the greedy positions coincide with E1's frame
squares up to 1e-45, and each wall's final slack (distance from the last placed square to the next obstacle).
Numerical agreement at 1e-45 is consistent with, not a proof of, the producer's exact-in-K statements.
"""
import json
import os
import sys
from decimal import Decimal as D, getcontext

getcontext().prec = 90
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..', '..', '..'))
TOL = D('1e-45')


def clip(poly, keep):  # Sutherland-Hodgman against a half-plane given by keep(p) -> signed value >= 0
    out = []
    n = len(poly)
    for k in range(n):
        p, q = poly[k], poly[(k + 1) % n]
        fp, fq = keep(p), keep(q)
        if fp >= 0:
            out.append(p)
        if (fp >= 0) != (fq >= 0):
            t = fp / (fp - fq)
            out.append((p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1])))
    return out


def main():
    d = json.load(open(os.path.join(ROOT, 'archive', 'legacy_workspace', 'candidate_data.json'), encoding='utf-8'))
    L = D(d['L'])
    sq = [(D(s['x']), D(s['y']), D(s['cos']), D(s['sin'])) for s in d['squares']]
    half = D(1) / 2
    polys = []
    for x, y, c, s in sq:
        polys.append([(x + a * c * half - b * s * half, y + a * s * half + b * c * half) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    axis = [i for i, (x, y, c, s) in enumerate(sq) if s == 0 or c == 0]
    core = [i for i in range(17) if i not in axis]

    def near(a, b):
        return abs(a - b) < TOL
    walls = {w: [] for w in 'BRTL'}
    for i in axis:
        x, y = sq[i][0], sq[i][1]
        if near(y, half): walls['B'].append(i)
        if near(x, L - half): walls['R'].append(i)
        if near(y, L - half): walls['T'].append(i)
        if near(x, half): walls['L'].append(i)
    corners = {'LB': [i for i in walls['L'] if i in walls['B']], 'BR': [i for i in walls['B'] if i in walls['R']],
               'RT': [i for i in walls['R'] if i in walls['T']], 'TL': [i for i in walls['T'] if i in walls['L']]}
    cornerset = set(sum(corners.values(), []))
    loose = [i for i in axis if not any(i in v for v in walls.values())]
    # along-wall coordinate u and inward distance v for each wall
    maps = {'B': (lambda p: p[0], lambda p: p[1]), 'T': (lambda p: p[0], lambda p: L - p[1]),
            'L': (lambda p: p[1], lambda p: p[0]), 'R': (lambda p: p[1], lambda p: L - p[0])}
    cadj = {'B': ('LB', 'BR'), 'T': ('TL', 'RT'), 'L': ('LB', 'TL'), 'R': ('BR', 'RT')}
    res = {'axis': axis, 'core': core, 'loose_axis': loose, 'corners': corners, 'walls': {}}
    for w in 'BRTL':
        fu, fv = maps[w]
        nonc = sorted([i for i in walls[w] if i not in cornerset], key=lambda i: fu((sq[i][0], sq[i][1])))
        obst = []
        for i in range(17):
            if i in walls[w]:
                continue
            P = [(fu(p), fv(p)) for p in polys[i]]
            Q = clip(P, lambda p: 1 - p[1])
            if len(Q) >= 3:
                a, b = min(q[0] for q in Q), max(q[0] for q in Q)
                if b - a > TOL:
                    obst.append((a, b, i))
        lo = D(1) if corners[cadj[w][0]] else D(0)
        hi = L - 1 if corners[cadj[w][1]] else L
        pos, placed = lo, []
        for _ in nonc:
            p = pos
            moved = True
            while moved:
                moved = False
                for a, b, i in obst:
                    if a < p + 1 - TOL and b > p + TOL:
                        p = b
                        moved = True
            placed.append(p)
            pos = p + 1
        fits = pos <= hi + TOL
        nxt = min([a for a, b, i in obst if a >= pos - TOL] + [hi])
        actual = [fu((sq[i][0], sq[i][1])) - half for i in nonc]
        res['walls'][w] = {'noncorner_frame': nonc, 'count': len(nonc), 'n_obstacles': len(obst), 'fits': fits,
                           'greedy_equals_E1': all(abs(g - a) < TOL for g, a in zip(placed, actual)),
                           'max_shift': float(max([abs(g - a) for g, a in zip(placed, actual)] + [D(0)])),
                           'final_slack': float(nxt - pos)}
    res['counts'] = {w: res['walls'][w]['count'] for w in 'BRTL'}
    json.dump(res, sys.stdout, indent=1)
    sys.stdout.write('\n')


if __name__ == '__main__':
    main()
