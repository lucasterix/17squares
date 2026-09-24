"""cf_capacity_exact.py -- own EXACT (Fraction) wall-capacity greedy for a rational export and a given core.

usage: python cf_capacity_exact.py FILE.json CORE_INDICES(comma) [FILE CORE ...]
For each wall w, obstacles = open along-wall intervals of the core squares clipped to the open unit strip at w
(a square whose minimum inward distance is >= 1 does not intrude); all four corner cells are taken as occupied,
so unit intervals are packed into [1, L-1].  Leftmost greedy (optimal on a line) gives the exact capacity.
Own code (Sutherland-Hodgman clipping in Fractions); cross-checks the producer's exact_levels finding.
"""
import json
import sys
from fractions import Fraction as Fr


def clip(poly, keep):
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


def capacity(path, core):
    d = json.load(open(path, encoding='utf-8'))
    L = Fr(d['L'])
    half = Fr(1, 2)
    sq = [(Fr(s['x']), Fr(s['y']), Fr(s['cos']), Fr(s['sin'])) for s in d['squares']]
    polys = [[(x + a * c * half - b * s * half, y + a * s * half + b * c * half) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
             for x, y, c, s in sq]
    maps = {'B': (lambda p: p[0], lambda p: p[1]), 'T': (lambda p: p[0], lambda p: L - p[1]),
            'L': (lambda p: p[1], lambda p: p[0]), 'R': (lambda p: p[1], lambda p: L - p[0])}
    out = {}
    for w, (fu, fv) in maps.items():
        obst = []
        for i in core:
            P = [(fu(p), fv(p)) for p in polys[i]]
            if min(p[1] for p in P) >= 1:
                continue
            Q = clip(P, lambda p: 1 - p[1])
            obst.append((min(q[0] for q in Q), max(q[0] for q in Q), i))
        pos, n, places = Fr(1), 0, []
        while True:
            p = pos
            moved = True
            while moved:
                moved = False
                for a, b, i in obst:
                    if a < p + 1 and b > p:
                        p = b
                        moved = True
            if p + 1 > L - 1:
                break
            places.append(float(p))
            n += 1
            pos = p + 1
        nxt = min([a for a, b, i in obst if a >= pos] + [L - 1])
        out[w] = {'capacity': n, 'placed_left_ends': places, 'n_intrusions': len(obst),
                  'intrusions': [[float(a), float(b), i] for a, b, i in sorted(obst)],
                  'slack_after_last': float(nxt - pos) if n else None,
                  'shortfall_to_next_unit': float(pos + 1 - (L - 1)) if True else None}
    return {'file': path, 'L': float(L), 'core': core, 'walls': out}


if __name__ == '__main__':
    a = sys.argv[1:]
    res = [capacity(a[k], [int(x) for x in a[k + 1].split(',')]) for k in range(0, len(a), 2)]
    json.dump(res, sys.stdout, indent=1)
    sys.stdout.write('\n')
