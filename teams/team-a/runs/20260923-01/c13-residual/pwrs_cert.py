"""pwrs_cert.py -- exact branch-and-bound certificates for the PATTERN-FREE phase-wise row-sum
relaxation PW(B) of C13_RESIDUAL.md (Lemma PW).

PW(B): four unit squares with unsigned tilts t_i in B_i = [a_i,b_i] (degrees) and centre heights
y_i in [w(t_i)/2, V - w(t_i)/2] such that for every phase b in (d, s):
     sum_{l=0..3}  ceil( sum_i chord_{t_i}(b + l s - y_i) - gamma )^+   <=  3 .
Every R-C packing satisfies PW (Lemma PW), whatever its hole pattern; the same holds for the
x-coordinates (columns).  A certificate is a tree of dyadic y-cells; a leaf is REFUTED when some
phase b = d + h j/NP (1 <= j <= NP-1) has  sum_l need_l > 3,  need_l = ceil(E_l)^+ where
E_l = sum_i chord_lb(B_i, U_il) - gamma is a lower bound for the true excess (so need_l is a lower
bound for the true integer requirement).  Exact Fractions.
usage: python3 pwrs_cert.py a1:b1,a2:b2,a3:b3,a4:b4 [NP] [minwidth_exp] [maxleaves]
"""
from fractions import Fraction as Fr
import sys, time, math
from c13r_kernel import V, s, d, h, gamma, TiltSet
from rslp_cert import RSInstance

def ceil_pos(x):
    if x <= 0:
        return 0
    return -((-x.numerator) // x.denominator)

class PWInstance(RSInstance):
    def __init__(self, boxes, NP=48, min_w_exp=14, max_leaves=4_000_000, time_limit=1500, step=Fr(1, 4)):
        super().__init__((3, 0, 0, 0), boxes, 2, min_w_exp, max_leaves, time_limit, step)
        # replace the line set: phases b_j, four lines each
        self.phases = [d + h * Fr(j, NP) for j in range(1, NP)]
        self.lines = [(b + l * s, None) for b in self.phases for l in range(4)]
        self.NPh = len(self.phases)
    def refuted(self, cells):
        vecs = [self.lbvec(i, cells[i]) for i in range(self.n)]
        for j in range(self.NPh):
            need = 0
            for l in range(4):
                k = 4 * j + l
                tot = vecs[0][k]
                for v in vecs[1:]:
                    tot += v[k]
                need += ceil_pos(tot - gamma)
                if need > 3:
                    return True
        return False

def main():
    boxes = []
    for part in sys.argv[1].split(','):
        a, b = part.split(':'); boxes.append((Fr(a), Fr(b)))
    NP = int(sys.argv[2]) if len(sys.argv) > 2 else 48
    mw = int(sys.argv[3]) if len(sys.argv) > 3 else 14
    ml = int(sys.argv[4]) if len(sys.argv) > 4 else 4_000_000
    inst = PWInstance(boxes, NP, mw, ml)
    t = time.time(); ok, info = inst.run()
    print('PWRS', sys.argv[1], 'PASS' if ok else 'FAIL', 'leaves=%d' % inst.leaves, 'depth=%d' % inst.max_depth,
          'secs=%.1f' % (time.time() - t), '' if ok else str(info)[:200])

if __name__ == '__main__':
    main()
