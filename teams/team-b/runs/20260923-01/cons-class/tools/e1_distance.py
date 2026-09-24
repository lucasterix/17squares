"""Distance of class-search records from E1 (floats; descriptive only).

Metric d_k(A, E1): minimum over the 8 container symmetries (B rescaled to A's side) of the bottleneck
value of a matching between the squares of A and E1 with cost |centre difference| + |fold(angle difference)|
(fold to [-pi/4, pi/4) modulo the square symmetry), where up to k squares of each side may stay unmatched
(k = 0, 1, 2; robust to rattlers). E1 = archive/legacy_workspace/candidate_data.json.
Usage: python tools/e1_distance.py RECORD.json [RECORD.json ...]
"""
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]


def fold(t):
    q = math.pi / 2
    return t - q * math.floor((t + math.pi / 4) / q)


def e1():
    d = json.loads((ROOT / 'archive/legacy_workspace/candidate_data.json').read_text(encoding='utf-8'))
    return float(d['L']), [(float(q['x']), float(q['y']), math.atan2(float(q['sin']), float(q['cos']))) for q in d['squares']]


def cfg(path):
    d = json.loads(Path(path).read_text(encoding='utf-8'))
    c = d.get('config_slp') or d.get('config') or d
    return float(c['L']), [(float(s['x']), float(s['y']), float(s['theta'])) for s in c['squares']]


def images(L, sq):
    out = []
    for sw in (0, 1):
        for fx in (0, 1):
            for fy in (0, 1):
                refl = (sw + fx + fy) % 2 == 1
                img = []
                for x, y, t in sq:
                    if sw:
                        x, y = y, x
                    if fx:
                        x = L - x
                    if fy:
                        y = L - y
                    img.append((x, y, -t if refl else t))
                out.append(img)
    return out


def matching_size(cost, th):
    n = len(cost)
    match = [-1] * n

    def aug(u, seen):
        for v in range(n):
            if cost[u][v] <= th and not seen[v]:
                seen[v] = True
                if match[v] < 0 or aug(match[v], seen):
                    match[v] = u
                    return True
        return False
    return sum(aug(u, [False] * n) for u in range(n))


def dist(A, B, k):
    LA, a = A
    LB, b = B
    b = [(x * LA / LB, y * LA / LB, t) for x, y, t in b]
    best = None
    for img in images(LA, b):
        cost = [[math.hypot(p[0] - q[0], p[1] - q[1]) + abs(fold(p[2] - q[2])) for q in img] for p in a]
        vals = sorted(set(v for r in cost for v in r))
        lo, hi = 0, len(vals) - 1
        while lo < hi:
            mid = (lo + hi) // 2
            if matching_size(cost, vals[mid]) >= len(a) - k:
                hi = mid
            else:
                lo = mid + 1
        best = vals[lo] if best is None else min(best, vals[lo])
    return best


if __name__ == '__main__':
    E = e1()
    for p in sys.argv[1:]:
        A = cfg(p)
        print(json.dumps({'record': p, 'L': A[0], 'd0': dist(A, E, 0), 'd1': dist(A, E, 1), 'd2': dist(A, E, 2)}))
