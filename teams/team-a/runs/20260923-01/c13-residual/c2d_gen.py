"""c2d_gen.py -- exact certificate for R2D(P; B_1 x B_2 x B_3 x B_4) of a constant hole pattern P
with a separate tilt interval for every square (squares labelled by tilt rank; no symmetry used).
Theorem C2D of C13_RESIDUAL.md.

Step 1: RS rows (row profile of P) and RS columns (column profile) branch-and-bound, collecting all
unrefuted leaves at resolution 2^-res (exact; every feasible height vector / abscissa vector lies in
a collected leaf; labels are the tilt ranks, no reordering).
Step 2: a joint depth-first search through the tries of the Y-leaves and of the X-leaves chooses,
for squares 1..4 in turn, the height cell, the abscissa cell and the sign; a partial choice is refuted if the inner body
of the new square (Lemma INNER, its own tilt interval) meets an occupied band box, or meets the inner
body of an earlier square, in positive area (exact clipping).
Step 3: complete unrefuted choices are refined by exact bisection of the widest interval; a refined
node is refuted by RS rows / RS columns (exact chord lower bounds), band boxes, or pairs.
usage: python3 c2d_gen.py 'holes-json' a1:b1,a2:b2,a3:b3,a4:b4 res_exp [min_exp] [OUT.json]
"""
from fractions import Fraction as Fr
import sys, json, time
from c13r_kernel import V, s, d, h, gamma
from rslp_cert import RSInstance
from rs_collect import collect
from c2d_cert import TiltRot, rect_poly, poly_meets_poly

SC = 2 ** 40

class Gen:
    def __init__(self, holes, boxes, min_exp=11, NL=48):
        self.holes = set(holes)
        self.rowm = tuple(sum(1 for (k, l) in holes if l == r) for r in range(4))
        self.colm = tuple(sum(1 for (k, l) in holes if k == c) for c in range(4))
        self.boxes = [(Fr(a), Fr(b)) for a, b in boxes]
        self.RSr = RSInstance(self.rowm, self.boxes, NL)
        self.RSc = RSInstance(self.colm, self.boxes, NL)
        for R in (self.RSr, self.RSc):
            R.cls = list(range(4))                 # no symmetry: labels = tilt ranks
        self.rots = [TiltRot(a, b) for a, b in self.boxes]
        self.bboxes = []
        for k in range(4):
            for l in range(4):
                if (k, l) not in self.holes:
                    x0, x1, y0, y1 = k * s + d, (k + 1) * s, l * s + d, (l + 1) * s
                    self.bboxes.append((x0, x1, y0, y1, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]))
        self.minw = Fr(1, 2 ** min_exp)
        self.Kc = {}; self.pc = {}; self.sc = {}
        self.stats = {'stage2': 0, 'unref': 0, 'refine': 0}

    def K(self, i, xc, yc, sg):
        key = (i, xc, yc, sg)
        if key not in self.Kc:
            R = self.rots[i]
            c, sn, lam = R.c, R.sn * sg, R.lam
            n1 = (c, sn); n2 = (-sn, c)
            rx = (xc[1] - xc[0]) / 2; ry = (yc[1] - yc[0]) / 2
            cx = (xc[0] + xc[1]) / 2; cy = (yc[0] + yc[1]) / 2
            a1 = lam / 2 - (rx * abs(n1[0]) + ry * abs(n1[1]))
            a2 = lam / 2 - (rx * abs(n2[0]) + ry * abs(n2[1]))
            self.Kc[key] = rect_poly(cx, cy, n1, n2, a1, a2) if (a1 > 0 and a2 > 0) else None
        return self.Kc[key]

    def single_bad(self, i, xc, yc, sg):
        key = (i, xc, yc, sg)
        if key not in self.sc:
            K = self.K(i, xc, yc, sg); bad = False
            if K is not None:
                xs = [p[0] for p in K]; ys = [p[1] for p in K]
                for (x0, x1, y0, y1, B) in self.bboxes:
                    if max(xs) <= x0 or min(xs) >= x1 or max(ys) <= y0 or min(ys) >= y1: continue
                    if poly_meets_poly(K, B): bad = True; break
            self.sc[key] = bad
        return self.sc[key]

    def pair_bad(self, A, B):
        key = (A, B)
        if key not in self.pc:
            KA = self.K(*A); KB = self.K(*B); r = False
            if KA is not None and KB is not None:
                xa = [p[0] for p in KA]; ya = [p[1] for p in KA]
                xb = [p[0] for p in KB]; yb = [p[1] for p in KB]
                if not (max(xa) <= min(xb) or max(xb) <= min(xa) or max(ya) <= min(yb) or max(yb) <= min(ya)):
                    r = poly_meets_poly(KA, KB)
            self.pc[key] = r
        return self.pc[key]

    def node_refuted(self, xs, ys, sg):
        if self.RSr.refuted(ys): return True
        if self.RSc.refuted(xs): return True
        T = [(i, xs[i], ys[i], sg[i]) for i in range(4)]
        for t in T:
            if self.single_bad(*t): return True
        for i in range(4):
            for j in range(i + 1, 4):
                if self.pair_bad(T[i], T[j]): return True
        return False

    def refine(self, xs, ys, sg):
        stack = [(xs, ys)]
        while stack:
            xs, ys = stack.pop(); self.stats['refine'] += 1
            if self.node_refuted(xs, ys, sg): continue
            ivs = [(0, i, xs[i]) for i in range(4)] + [(1, i, ys[i]) for i in range(4)]
            w, i, (a, b) = max(ivs, key=lambda z: z[2][1] - z[2][0])
            if b - a < self.minw:
                return False, (xs, ys, sg)
            mid = (a + b) / 2
            for half in ((a, mid), (mid, b)):
                nx = list(xs); ny = list(ys)
                (nx if w == 0 else ny)[i] = half
                stack.append((tuple(nx), tuple(ny)))
        return True, None

    def run(self, res):
        t0 = time.time()
        Yl, ny = collect(self.RSr, Fr(1, 2 ** res))
        Xl, nx = collect(self.RSc, Fr(1, 2 ** res))
        print('leaves Y %d X %d (1D nodes %d %d) %.1fs' % (len(Yl), len(Xl), ny, nx, time.time() - t0), flush=True)
        ytrie = {}; xtrie = {}
        for Yv in Yl:
            node = ytrie
            for c in Yv: node = node.setdefault(c, {})
        for Xv in Xl:
            node = xtrie
            for c in Xv: node = node.setdefault(c, {})
        unref = []
        # joint depth-first search: square i takes a y-cell (child in the Y-trie), an x-cell (child
        # in the X-trie) and a sign; every complete path is a (Y-leaf, X-leaf, signs) combination,
        # and every such combination is reached (tries contain exactly the collected leaves).
        def dfs(i, ynode, xnode, placed):
            if i == 4:
                unref.append((tuple(p[1] for p in placed), tuple(p[2] for p in placed), tuple(p[3] for p in placed))); return
            for yc, ych in ynode.items():
                for xc, xch in xnode.items():
                    for sg in (1, -1):
                        self.stats['stage2'] += 1
                        t = (i, xc, yc, sg)
                        if self.single_bad(*t): continue
                        if any(self.pair_bad(p, t) for p in placed): continue
                        placed.append(t); dfs(i + 1, ych, xch, placed); placed.pop()
                if i == 0:
                    print('  y1-cell done, stage2 %d unref %d %.1fs' % (self.stats['stage2'], len(unref), time.time() - t0), flush=True)
        dfs(0, ytrie, xtrie, [])
        self.stats['unref'] = len(unref)
        print('stage2 done: checks %d unrefuted %d %.1fs' % (self.stats['stage2'], len(unref), time.time() - t0), flush=True)
        for k, (xs, ys, sg) in enumerate(unref):
            ok, bad = self.refine(xs, ys, sg)
            if not ok:
                return False, bad, len(Yl), len(Xl)
            if k % 500 == 499:
                print('  refined %d/%d nodes %d %.1fs' % (k + 1, len(unref), self.stats['refine'], time.time() - t0), flush=True)
        return True, None, len(Yl), len(Xl)

if __name__ == '__main__':
    holes = [tuple(x) for x in json.loads(sys.argv[1])]
    boxes = [tuple(Fr(v) for v in p.split(':')) for p in sys.argv[2].split(',')]
    res = int(sys.argv[3]); me = int(sys.argv[4]) if len(sys.argv) > 4 else 11
    out = sys.argv[5] if len(sys.argv) > 5 else None
    G = Gen(holes, boxes, me)
    t = time.time(); ok, bad, ny, nx = G.run(res)
    line = 'C2D_GEN %s %s res 2^-%d %s stats %s secs %.1f' % (sys.argv[1], sys.argv[2], res, 'PASS' if ok else 'FAIL', G.stats, time.time() - t)
    print(line)
    if not ok:
        xs, ys, sg = bad
        print('  unrefuted:', [tuple(map(float, c)) for c in xs], [tuple(map(float, c)) for c in ys], sg)
    if out:
        json.dump({'holes': [list(x) for x in holes], 'boxes': [[str(a), str(b)] for a, b in boxes], 'res': res,
                   'min_exp': me, 'result': 'PASS' if ok else 'FAIL', 'Yleaves': ny, 'Xleaves': nx, 'stats': G.stats}, open(out, 'w'))
