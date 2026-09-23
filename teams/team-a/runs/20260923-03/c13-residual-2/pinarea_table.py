"""pinarea_table.py -- builds the certified table of Lemma PINAREA: for each tilt cell [a,b] (degrees) a
rational mu such that pinarea_cert.certify passes (exact).  Targets are proposed from a floating point
scan (discovery only) and lowered in steps of 1/50 until the exact certificate passes.
Output: pinarea_table.json (cells, mu, node counts).  Replay: python3 pinarea_table.py --replay
re-runs every exact certificate with the recorded mu (expected: all PASS)."""
from fractions import Fraction as Fr
import json, math, sys, time
from c13r2_kernel import s, d, h, Tilt, tan_half_bounds
from pinarea_cert import certify

def float_min(adeg, bdeg, ng=13):
    import math
    sf = float(s); df = float(d); hf = float(h)
    def verts(x, y, th):
        c = math.cos(th) / 2; sn = math.sin(th) / 2
        return [(x - c + sn, y - sn - c), (x + c + sn, y + sn - c), (x + c - sn, y + sn + c), (x - c - sn, y - sn + c)]
    def clip(P, x0, x1, y0, y1):
        def cl(P, f, ins):
            out = []; n = len(P)
            for i in range(n):
                A = P[i]; B = P[(i + 1) % n]; ia = ins(A); ib = ins(B)
                if ia: out.append(A)
                if ia != ib: out.append(f(A, B))
            return out
        ix = lambda v: (lambda A, B: (v, A[1] + (B[1] - A[1]) * (v - A[0]) / (B[0] - A[0])))
        iy = lambda v: (lambda A, B: (A[0] + (B[0] - A[0]) * (v - A[1]) / (B[1] - A[1]), v))
        for f, ins in ((ix(x0), lambda p: p[0] >= x0), (ix(x1), lambda p: p[0] <= x1),
                       (iy(y0), lambda p: p[1] >= y0), (iy(y1), lambda p: p[1] <= y1)):
            P = cl(P, f, ins)
            if not P: return []
        return P
    def area(P):
        n = len(P); return abs(sum(P[i][0] * P[(i + 1) % n][1] - P[(i + 1) % n][0] * P[i][1] for i in range(n))) / 2
    best = 9.0
    for tdeg in (adeg, (adeg + bdeg) / 2, bdeg):
        t = math.radians(tdeg); w = math.cos(t) + math.sin(t); r = (sf * w - 1) / 2
        if r < 0:
            continue
        for sg in (1, -1):
            n1 = (math.cos(t), sg * math.sin(t)); n2 = (-sg * math.sin(t), math.cos(t))
            for i in range(ng):
                for j in range(ng):
                    u = -r + 2 * r * i / (ng - 1); v = -r + 2 * r * j / (ng - 1)
                    cx = df + sf / 2 + sf + u * n1[0] + v * n2[0]; cy = df + sf / 2 + sf + u * n1[1] + v * n2[1]
                    P = verts(cx, cy, sg * t); tot = 0.0
                    for k in range(-1, 4):
                        for l in range(-1, 4):
                            Q = clip(P, k * sf + df, (k + 1) * sf, l * sf + df, (l + 1) * sf)
                            if Q: tot += area(Q)
                    best = min(best, tot / (hf * hf))
    return best

CELLS = ([(Fr(9, 10), Fr(2))] + [(Fr(k), Fr(k + 1)) for k in range(2, 6)] +
         [(Fr(12 + k, 2), Fr(13 + k, 2)) for k in range(0, 8)] +
         [(Fr(40 + k, 4), Fr(41 + k, 4)) for k in range(0, 8)])

def run(minexp=9, replay=False):
    out = []
    table = json.load(open('pinarea_table.json')) if replay else None
    for idx, (a, b) in enumerate(CELLS):
        lo, _ = tan_half_bounds(a); _, hi = tan_half_bounds(b)
        T = Tilt(lo, hi)
        t0 = time.time()
        if replay:
            mu = Fr(table['cells'][idx]['mu'])
            ok, n, info = certify(T, mu, minexp)
            print('cell', a, b, 'mu', mu, 'PASS' if ok else 'FAIL', 'nodes', n, flush=True)
            assert ok
            continue
        fm = float_min(float(a), float(b))
        mu = Fr(math.floor((fm - 0.02) * 50), 50)
        while True:
            ok, n, info = certify(T, mu, minexp)
            if ok or mu <= Fr(1, 2):
                break
            mu -= Fr(1, 50)
        print('cell [%s,%s] float-min %.4f  certified mu %s = %.3f  %s nodes %d  %.1fs' %
              (a, b, fm, mu, float(mu), 'PASS' if ok else 'FAIL', n, time.time() - t0), flush=True)
        out.append({'a': str(a), 'b': str(b), 'mu': str(mu) if ok else '0', 'float_min': fm, 'nodes': n, 'ok': ok})
    if not replay:
        json.dump({'minexp': minexp, 'cells': out}, open('pinarea_table.json', 'w'), indent=1)
    print('PINAREA_TABLE', 'REPLAY PASS' if replay else 'DONE')

if __name__ == '__main__':
    run(replay='--replay' in sys.argv)
