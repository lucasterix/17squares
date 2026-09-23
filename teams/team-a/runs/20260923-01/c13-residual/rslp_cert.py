"""rslp_cert.py -- exact branch-and-bound certificates for the one-dimensional row-sum relaxation
RS(m; B) of C13_RESIDUAL.md (Lemma RS + Theorem RS-CONST).

RS(m; B): four unit squares T_1..T_4 with unsigned tilts t_i in the closed degree intervals
B_i = [a_i, b_i] and centre heights y_i in [w(t_i)/2, V - w(t_i)/2], such that for every row
l = 0..3 and every horizontal line y = c with c in the open band C_l = (ls+d, (l+1)s):

        sum_i chord_{t_i}(c - y_i)  <=  gamma + m_l ,

where m = (m_0..m_3) is a row profile (nonnegative integers, sum 3).

A certificate is a finite tree of dyadic y-cells.  A leaf (Y_1..Y_4) is REFUTED when some line
c = ls + d + h*j/NL (1 <= j <= NL-1, strictly inside C_l) has
        sum_i chord_lb(B_i, U_i)  >  gamma + m_l,   U_i = max_{y in Y_i} |c - y|,
with TiltSet.chord_lb from c13r_kernel (Lemma CHORD; the tilt interval is split into
sub-intervals of width <= 1/4 degree and the minimum of the sub-interval bounds is used).  Every leaf of the tree must be refuted; the
leaves cover the whole product of y-ranges (cells are split into exact halves), so every point
of RS(m;B) would violate some line: RS(m; B) is empty.  If some T's share the same tilt interval
we may assume their heights are ordered (the constraints are symmetric), and leaf tuples whose
order is impossible (lower end of Y_i above upper end of Y_j for i < j in the same class) are
discarded as vacuous.
All comparisons are exact: chord bounds are Fractions, sums are compared with Fraction caps.

usage: python3 rslp_cert.py m0,m1,m2,m3 a1:b1,a2:b2,a3:b3,a4:b4 [NL] [minwidth_exp] [maxleaves]
prints one line: RSLP <m> <boxes> PASS/FAIL leaves=<n>
"""
from fractions import Fraction as Fr
import sys, time
from c13r_kernel import V, s, d, h, gamma, TiltSet

class RSInstance:
    def __init__(self, m, boxes, NL=48, min_w_exp=14, max_leaves=4_000_000, time_limit=1500, step=Fr(1, 4)):
        assert len(m) == 4 and sum(m) == 3 and all(x >= 0 for x in m)
        self.m = tuple(m)
        self.boxes = [TiltSet(a, b, step) for (a, b) in boxes]
        self.n = len(self.boxes)
        self.lines = []          # (c, cap)
        for l in range(4):
            cap = gamma + m[l]
            for j in range(1, NL):
                self.lines.append((l * s + d + h * Fr(j, NL), cap))
        self.caps = [cap for (_, cap) in self.lines]
        self.min_w = Fr(1, 2 ** min_w_exp)
        self.max_leaves = max_leaves
        self.time_limit = time_limit
        # symmetry classes: identical tilt intervals
        self.cls = []
        for i, (a, b) in enumerate(boxes):
            self.cls.append(next(j for j in range(i + 1) if tuple(map(Fr, boxes[j])) == (Fr(a), Fr(b))))
        self.cache = [dict() for _ in range(self.n)]
        self.leaves = 0
        self.max_depth = 0

    def yrange(self, i):
        tb = self.boxes[i]
        return (tb.w_lo / 2, V - tb.w_lo / 2)

    def lbvec(self, i, cell):
        key = cell
        C = self.cache[i]
        if key in C:
            return C[key]
        ya, yb = cell
        tb = self.boxes[i]
        vec = []
        for (c, cap) in self.lines:
            U = max(abs(c - ya), abs(c - yb))
            vec.append(tb.chord_lb(U))
        C[key] = vec
        return vec

    def refuted(self, cells):
        vecs = [self.lbvec(i, cells[i]) for i in range(self.n)]
        for k, cap in enumerate(self.caps):
            tot = vecs[0][k]
            for v in vecs[1:]:
                tot += v[k]
            if tot > cap:
                return True
        return False

    def vacuous(self, cells):
        for i in range(self.n):
            for j in range(i + 1, self.n):
                if self.cls[i] == self.cls[j] and cells[i][0] > cells[j][1]:
                    return True
        return False

    def run(self):
        t0 = time.time()
        root = tuple(self.yrange(i) for i in range(self.n))
        stack = [(root, 0)]
        while stack:
            if self.leaves > self.max_leaves or time.time() - t0 > self.time_limit:
                return False, 'LIMIT'
            cells, depth = stack.pop()
            self.max_depth = max(self.max_depth, depth)
            if self.vacuous(cells):
                self.leaves += 1
                continue
            if self.refuted(cells):
                self.leaves += 1
                continue
            # split the widest cell
            widths = [c[1] - c[0] for c in cells]
            i = max(range(self.n), key=lambda k: widths[k])
            if widths[i] < self.min_w:
                return False, ('UNREFUTED', [tuple(map(float, c)) for c in cells])
            a, b = cells[i]
            mid = (a + b) / 2
            for half in ((a, mid), (mid, b)):
                nc = list(cells); nc[i] = half
                stack.append((tuple(nc), depth + 1))
        return True, 'OK'

def main():
    m = tuple(int(x) for x in sys.argv[1].split(','))
    boxes = []
    for part in sys.argv[2].split(','):
        a, b = part.split(':')
        boxes.append((Fr(a), Fr(b)))
    NL = int(sys.argv[3]) if len(sys.argv) > 3 else 48
    mw = int(sys.argv[4]) if len(sys.argv) > 4 else 14
    ml = int(sys.argv[5]) if len(sys.argv) > 5 else 4_000_000
    inst = RSInstance(m, boxes, NL, mw, ml)
    t = time.time()
    ok, info = inst.run()
    print('RSLP', ''.join(map(str, m)), sys.argv[2], 'PASS' if ok else 'FAIL', 'leaves=%d' % inst.leaves,
          'depth=%d' % inst.max_depth, 'secs=%.1f' % (time.time() - t), '' if ok else str(info)[:200])

if __name__ == '__main__':
    main()
