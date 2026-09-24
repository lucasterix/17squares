"""rdz4_kernel3.py -- a third exact band-integral routine (run 04) and replay driver.

Method (different from rdz_kernel.band_integral, which clips polygons, and from rdz_kernel2, which
uses inclusion-exclusion of clipped quadrant areas): for a convex polygon P with upper and lower
boundary functions U(x) >= Lo(x) on [xmin, xmax], and an axis rectangle R = [x0,x1] x [y0,y1],
    area(P n R) = integral_{x0}^{x1} g(x) dx,   g(x) = max(0, min(U(x), y1) - max(Lo(x), y0)).
g is continuous and piecewise linear; its possible kinks are the vertex abscissae of P, x0, x1 and
the solutions of U = y0, U = y1, Lo = y0, Lo = y1 on each linear piece.  Between consecutive kinks g
is linear, so the trapezoid rule is EXACT.  All numbers are Fractions.
Replay:  rdz4_kernel3.py WEIGHT.json BINS.txt CERT.json   (from rd-zone-2/; re-runs rdz_cert.certify_bin
with this routine as the exact evaluator and compares status, leaf count and leaf hash)."""
import sys, os, json, math
from fractions import Fraction as Fr
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from rdz_kernel import S, D, H

def envelopes(poly):
    """lists of linear pieces (xa, ya, xb, yb) of the upper and lower boundary (xa < xb)."""
    n = len(poly); up = []; lo = []
    for i in range(n):
        (xa, ya), (xb, yb) = poly[i], poly[(i + 1) % n]
        if xa == xb: continue
        # orientation-free: an edge is on the upper boundary iff the polygon lies below its line
        # (test with the centroid, which is interior for a nondegenerate convex polygon)
        cx = sum(p[0] for p in poly) / n; cy = sum(p[1] for p in poly) / n
        yl = ya + (yb - ya) * (cx - xa) / (xb - xa)
        seg = (xa, ya, xb, yb) if xa < xb else (xb, yb, xa, ya)
        (up if cy < yl else lo).append(seg)
    return up, lo

def evalpw(pieces, x):
    for (xa, ya, xb, yb) in pieces:
        if xa <= x <= xb:
            return ya + (yb - ya) * (x - xa) / (xb - xa)
    raise ValueError('outside')

def rect_area(up, lo, xmin, xmax, x0, x1, y0, y1):
    a, b = max(x0, xmin), min(x1, xmax)
    if a >= b: return Fr(0)
    ks = {a, b}
    for pieces in (up, lo):
        for (xa, ya, xb, yb) in pieces:
            for xv in (xa, xb):
                if a < xv < b: ks.add(xv)
            if ya != yb:
                for yc in (y0, y1):
                    xc = xa + (yc - ya) * (xb - xa) / (yb - ya)
                    if a < xc < b and xa < xc < xb: ks.add(xc)
    ks = sorted(ks)
    def g(x):
        return max(Fr(0), min(evalpw(up, x), y1) - max(evalpw(lo, x), y0))
    gv = [g(x) for x in ks]
    return sum((ks[i + 1] - ks[i]) * (gv[i] + gv[i + 1]) / 2 for i in range(len(ks) - 1))

def band_integral3(poly, X):
    m = len(X)
    xs = [p[0] for p in poly]; ys = [p[1] for p in poly]
    xmin, xmax = min(xs), max(xs)
    up, lo = envelopes(poly)
    tot = Fr(0)
    for i in range(math.floor((xmin - D) / S) - 1, math.floor((xmax - D) / S) + 1):
        bx = D + i * S
        if bx + H <= xmin or bx >= xmax: continue
        for j in range(math.floor((min(ys) - D) / S) - 1, math.floor((max(ys) - D) / S) + 1):
            by = D + j * S
            if by + H <= min(ys) or by >= max(ys): continue
            for a in range(m):
                xa0 = bx + a * H / m; xa1 = xa0 + H / m
                if xa1 <= xmin or xa0 >= xmax: continue
                for b in range(m):
                    if X[a][b] == 0: continue
                    yb0 = by + b * H / m
                    tot += X[a][b] * rect_area(up, lo, xmin, xmax, xa0, xa1, yb0, yb0 + H / m)
    return tot / (H * H)

def main():
    import rdz_cert
    wfn, bfn, cfn = sys.argv[1:4]
    X, wsha = rdz_cert.load_weight(wfn)
    orig = rdz_cert.band_integral
    rdz_cert.band_integral = band_integral3
    stored = json.load(open(cfn)); assert stored['weight_sha256'] == wsha
    ok = True
    for line in open(bfn):
        line = line.split('#')[0].strip()
        if not line: continue
        a, b, th = [Fr(v) for v in line.split()]
        r = rdz_cert.certify_bin(X, a, b, th)
        st = [x for x in stored['bins'] if Fr(x['a']) == a and Fr(x['b']) == b and Fr(x['theta']) == th][0]
        same = (r['status'] == st['status'] and r['leaves'] == st['leaves'] and r['leaf_hash'] == st['leaf_hash'])
        ok &= same
        print(f"bin [{a},{b}] theta {th}: third kernel {r['status']} leaves {r['leaves']} hash {r['leaf_hash'][:16]}; stored {st['status']} {st['leaves']} {st['leaf_hash'][:16]}: {'AGREE' if same else 'DIFFER'}", flush=True)
    rdz_cert.band_integral = orig
    print('THIRD KERNEL AGREES' if ok else 'THIRD KERNEL DIFFERS')

if __name__ == '__main__':
    main()
