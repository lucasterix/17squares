"""FLOAT: does a basin variant (scaled to U about the origin, any D4 image, any labelling) lie inside a g10 reach box
B0 (anchored, all 17 squares, centres +-rx/ry, angle offsets [elo,ehi] rad around the reference angle 2*atan(t))?
Reports the slack: min over D4 of the bottleneck matching of max(|dx|/rx, |dy|/ry, |dphi|/w) (<1 = inside)."""
import sys, json, math, itertools
from fractions import Fraction as F
sys.path.insert(0, '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/B/b2-crossover/scripts')
import nodes_b2 as nb
G10 = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g10-local-tables/certs/reach/'
U = 4.675530093604550951634


def d4(sq, L):
    out = []
    for refl in (False, True):
        cur = [(L - x, y, -t) if refl else (x, y, t) for x, y, t in sq]
        for r in range(4):
            out.append(('%s%d' % ('m' if refl else 'r', r), list(cur)))
            cur = [(L - y, x, t) for x, y, t in cur]
    return out


def angdiff(a, b):
    d = (a - b) % (math.pi / 2)
    return min(d, math.pi / 2 - d)


def bottleneck(A, R, rx, ry, w):
    n = len(A)
    cost = [[max(abs(a[0] - r[0]) / rx, abs(a[1] - r[1]) / ry, angdiff(a[2], r[2]) / w) for r in R] for a in A]
    vals = sorted(set(v for row in cost for v in row))
    lo, hi = 0, len(vals) - 1

    def ok(th):
        mt = [-1] * n

        def aug(i, seen):
            for j in range(n):
                if cost[i][j] <= th and j not in seen:
                    seen.add(j)
                    if mt[j] < 0 or aug(mt[j], seen):
                        mt[j] = i
                        return True
            return False
        return all(aug(i, set()) for i in range(n))
    while lo < hi:
        mid = (lo + hi) // 2
        if ok(vals[mid]):
            hi = mid
        else:
            lo = mid + 1
    return vals[lo]


def main():
    B = nb.load_basins()
    pairs = [x.split('=') for x in sys.argv[1:]]
    for bn, cert in pairs:
        c = json.load(open(G10 + cert))['B0']
        R = [(float(F(x)), float(F(y)), 2 * math.atan(float(F(t)))) for x, y, t in zip(c['X'], c['Y'], c['t'])]
        rx = min(float(F(v)) for v in c['rx']); ry = min(float(F(v)) for v in c['ry'])
        w = min(min(-float(F(a)), float(F(b))) for a, b in zip(c['elo'], c['ehi']))
        b = B[bn]; s = U / b['L']
        sq = [(x * s, y * s, t) for x, y, t in b['P']]
        best = min((bottleneck(img, R, rx, ry, w), g) for g, img in d4(sq, U))
        print('%-12s %-32s rx=%.3f w=%.4f rad: bottleneck ratio %.3f (%s) -> %s' % (bn, cert, rx, w, best[0], best[1], 'INSIDE' if best[0] < 1 else 'outside'))


if __name__ == '__main__':
    main()
