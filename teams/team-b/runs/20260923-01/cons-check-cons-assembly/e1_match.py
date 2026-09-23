"""Independent FLOAT diagnostic (not a certificate): trimmed bottleneck distance of exported candidates to E1.

Distance for a matched pair = |centre difference| + folded angle difference (angles modulo pi/2, in radians).
Minimised over the 8 symmetries of the container (applied to the candidate with its own L) and over
bijections; trim-k allows k squares of each side to stay unmatched (max matching >= 17-k at threshold).
Own implementation (augmenting-path matching + threshold search); does not use the producer's e1_distance.py.
Usage: python e1_match.py  -> out/e1_match.json
"""
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[4]
PROD = HERE.parent / 'cons-assembly'
Q = math.pi / 2


def load_e1():
    d = json.loads((REPO / 'archive/legacy_workspace/candidate_data.json').read_text())
    return float(d['L']), [(float(s['x']), float(s['y']), math.atan2(float(s['sin']), float(s['cos']))) for s in d['squares']]


def load_exact(p):
    from fractions import Fraction as F
    d = json.loads(Path(p).read_text())
    return float(F(d['L'])), [(float(F(s['x'])), float(F(s['y'])), math.atan2(float(F(s['sin'])), float(F(s['cos']))))
                              for s in d['squares']]


def syms(L, sq):
    out = []
    for rot in range(4):
        for refl in (False, True):
            r = []
            for x, y, t in sq:
                if refl:
                    x, t = L - x, -t
                for _ in range(rot):
                    x, y, t = L - y, x, t + Q
                r.append((x, y, t))
            out.append(r)
    return out


def fold(a):
    a = a % Q
    return min(a, Q - a)


def maxmatch(adj, n):
    match = [-1] * n

    def aug(u, seen):
        for v in adj[u]:
            if not seen[v]:
                seen[v] = True
                if match[v] < 0 or aug(match[v], seen):
                    match[v] = u
                    return True
        return False
    return sum(aug(u, [False] * n) for u in range(n))


def bottleneck(A, B, k):
    n = len(A)
    C = [[math.hypot(a[0] - b[0], a[1] - b[1]) + fold(a[2] - b[2]) for b in B] for a in A]
    vals = sorted(set(c for row in C for c in row))
    lo, hi = 0, len(vals) - 1
    while lo < hi:
        mid = (lo + hi) // 2
        adj = [[j for j in range(n) if C[i][j] <= vals[mid]] for i in range(n)]
        if maxmatch(adj, n) >= n - k:
            hi = mid
        else:
            lo = mid + 1
    return vals[lo]


def main():
    LE, E = load_e1()
    res = {}
    for name in ['FP-CA-00', 'FP-CA-01', 'FP-CA-02', 'FP-CA-03', 'FP-CA-04', 'FP-CA-07']:
        Lc, S = load_exact(PROD / 'exact' / 'final' / f'{name}.exact.json')
        row = {}
        for k in range(5):
            row[f'trim{k}'] = min(bottleneck(T, E, k) for T in syms(Lc, S))
        res[name] = row
        print(name, {k: '%.3g' % v for k, v in row.items()})
    with open(HERE / 'out' / 'e1_match.json', 'w', encoding='utf-8', newline='\n') as fh:
        json.dump({'note': 'float diagnostic only; metric = centre distance + folded angle (rad); min over D4 and relabelling',
                   'E1_source': 'archive/legacy_workspace/candidate_data.json', 'results': res}, fh, indent=1)
        fh.write('\n')


if __name__ == '__main__':
    main()
