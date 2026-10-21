"""c2d_dfs.py -- exact certificate for the two-dimensional relaxation R2D(P; B) of a constant hole
pattern P (Theorem C2D in C13_RESIDUAL.md), organised as a depth-first search over the four T
squares (sorted by height) with refinement.

Refutation tests are those of c2d_cert.py:
  RS rows / RS columns with exact chord lower bounds (integer-scaled: every lower bound is rounded
  DOWN to a multiple of 2^-40, and a sum is declared > cap only if the scaled integer sum exceeds
  floor(2^40 cap); both steps keep the implication 'scaled sum > scaled cap => true sum > cap');
  inner bodies K (Lemma INNER) meeting an occupied band box, or two inner bodies meeting, in
  positive area (exact Fraction polygon clipping).
Candidates for one square: dyadic cells (x-interval, y-interval) of width r0 with a sign; a
candidate is dropped when its inner body meets an occupied band box or its own RS lower bounds
already exceed a cap.  The DFS places T_1..T_4 with y-cells in nondecreasing order (a y-cell of
T_{j+1} lying entirely below that of T_j is vacuous), prunes on partial RS sums and pairwise
inner-body overlaps; a complete unrefuted 4-tuple is refined by splitting its widest interval
(exact halves) until refuted or below the minimal width (then FAIL is reported).
usage: python3 c2d_dfs.py 'holes-json' a:b [r0_exp] [min_exp]
"""
from fractions import Fraction as Fr
import sys, json, time
from itertools import product
from c13r_kernel import V, s, d, h, gamma
from rslp_cert import RSInstance
from c2d_cert import TiltRot, rect_poly, poly_meets_poly

SC = 2 ** 40

class Solver:
    def __init__(self, holes, a, b, r0_exp=4, min_exp=11, NL=48):
        self.holes = set(holes)
        rowm = tuple(sum(1 for (k, l) in holes if l == r) for r in range(4))
        colm = tuple(sum(1 for (k, l) in holes if k == c) for c in range(4))
        box = (Fr(a), Fr(b))
        self.RSr = RSInstance(rowm, [box] * 4, NL)
        self.RSc = RSInstance(colm, [box] * 4, NL)
        self.capr = [(c.numerator * SC) // c.denominator for c in self.RSr.caps]
        self.capc = [(c.numerator * SC) // c.denominator for c in self.RSc.caps]
        self.rot = TiltRot(*box)
        self.bboxes = []
        for k in range(4):
            for l in range(4):
                if (k, l) not in self.holes:
                    x0, x1, y0, y1 = k * s + d, (k + 1) * s, l * s + d, (l + 1) * s
                    self.bboxes.append((x0, x1, y0, y1, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]))
        self.r0 = Fr(1, 2 ** r0_exp); self.minw = Fr(1, 2 ** min_exp)
        self.lo, self.hi = self.RSr.yrange(0)
        self.vcache = {}; self.Kc = {}; self.pc = {}
        self.stats = {'cands': 0, 'dfs': 0, 'refine': 0}

    def vec(self, which, cell):
        key = (which, cell)
        if key not in self.vcache:
            inst = self.RSr if which == 'r' else self.RSc
            v = inst.lbvec(0, cell)
            self.vcache[key] = [(x.numerator * SC) // x.denominator for x in v]
        return self.vcache[key]

    def K(self, xc, yc, sg):
        key = (xc, yc, sg)
        if key not in self.Kc:
            c, sn, lam = self.rot.c, self.rot.sn * sg, self.rot.lam
            n1 = (c, sn); n2 = (-sn, c)
            rx = (xc[1] - xc[0]) / 2; ry = (yc[1] - yc[0]) / 2
            cx = (xc[0] + xc[1]) / 2; cy = (yc[0] + yc[1]) / 2
            a1 = lam / 2 - (rx * abs(n1[0]) + ry * abs(n1[1]))
            a2 = lam / 2 - (rx * abs(n2[0]) + ry * abs(n2[1]))
            K = rect_poly(cx, cy, n1, n2, a1, a2) if (a1 > 0 and a2 > 0) else None
            self.Kc[key] = K
        return self.Kc[key]

    def hits_box(self, K):
        if K is None: return False
        xs = [p[0] for p in K]; ys = [p[1] for p in K]
        for (x0, x1, y0, y1, B) in self.bboxes:
            if max(xs) <= x0 or min(xs) >= x1 or max(ys) <= y0 or min(ys) >= y1: continue
            if poly_meets_poly(K, B): return True
        return False

    def pair_overlap(self, A, B):
        key = (A, B)
        if key not in self.pc:
            KA = self.K(A[0], A[1], A[2]); KB = self.K(B[0], B[1], B[2])
            r = False
            if KA is not None and KB is not None:
                xa = [p[0] for p in KA]; ya = [p[1] for p in KA]
                xb = [p[0] for p in KB]; yb = [p[1] for p in KB]
                if not (max(xa) <= min(xb) or max(xb) <= min(xa) or max(ya) <= min(yb) or max(yb) <= min(ya)):
                    r = poly_meets_poly(KA, KB)
            self.pc[key] = r
        return self.pc[key]

    def single_ok(self, cand):
        xc, yc, sg = cand
        if self.hits_box(self.K(xc, yc, sg)): return False
        vr = self.vec('r', yc); vc = self.vec('c', xc)
        if any(a > c for a, c in zip(vr, self.capr)): return False
        if any(a > c for a, c in zip(vc, self.capc)): return False
        return True

    def candidates(self):
        cells = []
        a = self.lo
        while a < self.hi:
            b = min(self.hi, a + self.r0); cells.append((a, b)); a = b
        out = []
        for xc in cells:
            for yc in cells:
                for sg in (1, -1):
                    if self.single_ok((xc, yc, sg)): out.append((xc, yc, sg))
        self.stats['cands'] = len(out)
        return out

    def tuple_refuted(self, T):
        # full check of a 4-tuple (after refinement): RS, vacuous order, boxes, pairs
        for j in range(3):
            if T[j][1][0] > T[j + 1][1][1]: return True
        for t in T:
            if self.hits_box(self.K(*t)): return True
        sr = [sum(x) for x in zip(*[self.vec('r', t[1]) for t in T])]
        if any(a > c for a, c in zip(sr, self.capr)): return True
        sc = [sum(x) for x in zip(*[self.vec('c', t[0]) for t in T])]
        if any(a > c for a, c in zip(sc, self.capc)): return True
        for i in range(4):
            for j in range(i + 1, 4):
                if self.pair_overlap(T[i], T[j]): return True
        return False

    def refine(self, T):
        stack = [T]
        while stack:
            T = stack.pop(); self.stats['refine'] += 1
            if self.tuple_refuted(T): continue
            ivs = [(i, 0, T[i][0]) for i in range(4)] + [(i, 1, T[i][1]) for i in range(4)]
            i, which, (a, b) = max(ivs, key=lambda z: z[2][1] - z[2][0])
            if b - a < self.minw:
                return False, T
            mid = (a + b) / 2
            for half in ((a, mid), (mid, b)):
                nt = list(T); c = list(nt[i]); c[which] = half; nt[i] = tuple(c)
                stack.append(tuple(nt))
        return True, None

    def run(self, time_limit=6000):
        t0 = time.time()
        C = self.candidates()
        C.sort(key=lambda c: c[1][0])
        zero_r = [0] * len(self.capr); zero_c = [0] * len(self.capc)
        def dfs(placed, sr, sc):
            self.stats['dfs'] += 1
            if time.time() - t0 > time_limit: raise TimeoutError
            if len(placed) == 4:
                ok, bad = self.refine(tuple(placed))
                if not ok: raise RuntimeError(('UNREFUTED', [(tuple(map(float, x)), tuple(map(float, y)), g) for x, y, g in bad]))
                return
            for cand in C:
                if placed and cand[1][1] < placed[-1][1][0]: continue
                vr = self.vec('r', cand[1]); nr = [a + b for a, b in zip(sr, vr)]
                if any(a > c for a, c in zip(nr, self.capr)): continue
                vc = self.vec('c', cand[0]); nc = [a + b for a, b in zip(sc, vc)]
                if any(a > c for a, c in zip(nc, self.capc)): continue
                if any(self.pair_overlap(p, cand) for p in placed): continue
                placed.append(cand); dfs(placed, nr, nc); placed.pop()
        try:
            dfs([], zero_r, zero_c)
        except RuntimeError as e:
            return False, e.args[0]
        except TimeoutError:
            return False, 'TIMEOUT'
        return True, 'OK'

if __name__ == '__main__':
    holes = [tuple(x) for x in json.loads(sys.argv[1])]
    a, b = sys.argv[2].split(':')
    r0 = int(sys.argv[3]) if len(sys.argv) > 3 else 4
    me = int(sys.argv[4]) if len(sys.argv) > 4 else 11
    S = Solver(holes, Fr(a), Fr(b), r0, me)
    t = time.time(); ok, info = S.run()
    print('C2D_DFS', sys.argv[1], sys.argv[2], 'r0=2^-%d' % r0, 'PASS' if ok else 'FAIL', S.stats,
          'secs=%.1f' % (time.time() - t), '' if ok else str(info)[:300])
