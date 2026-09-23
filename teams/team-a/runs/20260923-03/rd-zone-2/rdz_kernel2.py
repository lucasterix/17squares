"""rdz_kernel2.py -- an independent exact band-integral routine and a second-kernel replay driver.

Method (different code path from rdz_kernel.band_integral): for a convex polygon P, the cumulative area
F(x, y) = area(P n {X <= x, Y <= y}) is computed by exact half-plane clipping against the quadrant, and
area(P n [x0,x1] x [y0,y1]) = F(x1,y1) - F(x0,y1) - F(x1,y0) + F(x0,y0) (inclusion-exclusion).  The
band integral is sum_ab X[a][b] * (sum over band cells of the sub-cell areas) / H^2.
Replay:  rdz_kernel2.py WEIGHT.json BINS.txt CERT.json  re-runs rdz_cert.certify_bin with this routine
as the exact evaluator and compares status, leaf count and leaf hash with the stored certificate.
"""
import sys, json, math
from fractions import Fraction as Fr
from rdz_kernel import S, D, H

def _clip_le(poly, axis, val):
    out = []
    n = len(poly)
    for i in range(n):
        P = poly[i]; Q = poly[(i + 1) % n]
        pin = P[axis] <= val; qin = Q[axis] <= val
        if pin: out.append(P)
        if pin != qin:
            t = (val - P[axis]) / (Q[axis] - P[axis])
            out.append((P[0] + t * (Q[0] - P[0]), P[1] + t * (Q[1] - P[1])))
    return out

def _area(poly):
    if len(poly) < 3: return Fr(0)
    a = 0
    for i in range(len(poly)):
        x1, y1 = poly[i]; x2, y2 = poly[(i + 1) % len(poly)]
        a += x1 * y2 - x2 * y1
    return abs(a) / 2

def band_integral2(poly, X):
    m = len(X)
    xs = [p[0] for p in poly]; ys = [p[1] for p in poly]
    def lines(lo, hi):
        L = []
        for i in range(math.floor((lo - D) / S) - 1, math.floor((hi - D) / S) + 1):
            b = D + i * S
            if b + H <= lo or b >= hi: continue
            L.append([b + H * a / m for a in range(m + 1)])
        return L
    XL = lines(min(xs), max(xs)); YL = lines(min(ys), max(ys))
    tot = Fr(0)
    for xl in XL:
        Px = [_clip_le(poly, 0, x) for x in xl]
        F = [[_area(_clip_le(px, 1, y)) for yl in YL for y in yl] for px in Px]
        for a in range(m):
            for bi, yl in enumerate(YL):
                base = bi * (m + 1)
                for b in range(m):
                    if X[a][b] == 0: continue
                    A = F[a + 1][base + b + 1] - F[a][base + b + 1] - F[a + 1][base + b] + F[a][base + b]
                    tot += X[a][b] * A
    return tot / (H * H)

def main():
    import rdz_cert
    wfn, bfn, cfn = sys.argv[1:4]
    X, wsha = rdz_cert.load_weight(wfn)
    orig = rdz_cert.band_integral
    rdz_cert.band_integral = band_integral2          # swap the exact evaluator
    stored = json.load(open(cfn))
    assert stored['weight_sha256'] == wsha
    ok = True
    for line in open(bfn):
        line = line.split('#')[0].strip()
        if not line: continue
        a, b, th = [Fr(v) for v in line.split()]
        r = rdz_cert.certify_bin(X, a, b, th)
        st = [x for x in stored['bins'] if Fr(x['a']) == a and Fr(x['b']) == b][0]
        same = (r['status'] == st['status'] and r['leaves'] == st['leaves'] and r['leaf_hash'] == st['leaf_hash'])
        ok &= same
        print(f"bin [{a},{b}]: second kernel {r['status']} leaves {r['leaves']} hash {r['leaf_hash'][:16]}; stored {st['status']} {st['leaves']} {st['leaf_hash'][:16]}: {'AGREE' if same else 'DIFFER'}")
    rdz_cert.band_integral = orig
    print('SECOND KERNEL AGREES' if ok else 'SECOND KERNEL DIFFERS')

if __name__ == '__main__':
    main()
