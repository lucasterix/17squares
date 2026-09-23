# DISCOVERY ONLY (floats): list tight constraints and actual-square overlaps of a configuration.
import sys, json, math
import dgeom as G, dopt


def analyze(tilts, X, L, keys=('O', 'Z', 'D'), tol=1e-4):
    M = dopt.Model(tilts, L, piece_keys=keys, margin=0, lmargin=0)
    F, g, w = M.pen(X, report=True)
    print('L', L, 'worst', w)
    n = len(X)
    # actual square overlaps (SAT depth over the 12 axes)
    polys = [[(X[i][0] + v[0], X[i][1] + v[1]) for v in G.sq_vertices(*tilts[i])] for i in range(n)]
    for i in range(n):
        for j in range(i + 1, n):
            best = 1e9
            for a in M.axes:
                p = [v[0] * a[0] + v[1] * a[1] for v in polys[i]]
                q = [v[0] * a[0] + v[1] * a[1] for v in polys[j]]
                best = min(best, min(max(p), max(q)) - max(min(p), min(q)))
            if best > -tol:
                print('  squares %2d %2d SAT overlap %.5f' % (i, j, best))
    # containment tight
    for i in range(n):
        h = M.w[i] / 2
        for k in range(2):
            z = X[i][k]
            if min(z - h, L - h - z) < tol:
                print('  wall: square %d coord %d slack %.2e' % (i, k, min(z - h, L - h - z)))


if __name__ == '__main__':
    d = json.load(open(sys.argv[1]))
    tilts = dopt.tilts_E1class()
    analyze(tilts, d['X'], d['L'], tuple(d.get('keys', 'OZD')))
