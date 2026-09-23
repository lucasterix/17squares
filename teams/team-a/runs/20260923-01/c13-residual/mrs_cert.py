"""mrs_cert.py -- exact branch-and-bound certificates for the PATTERN-FREE monotone row-sum
relaxation MRS(B) of C13_RESIDUAL.md (Lemma MRS).

MRS(B): four unit squares with tilts t_i in B_i and heights y_i in [w_i/2, V - w_i/2], and a
function b -> Lambda(b) from (d,s) to 3-element multisets of {0,1,2,3} whose sorted entries are
nondecreasing in b (C13-TOK (a)), such that for every phase b and row l
     sum_i chord_{t_i}(b + l s - y_i) - gamma  <=  mult_l(Lambda(b)).
Every R-C packing satisfies MRS for its hole-row multisets (left limits at breakpoints).
Leaf refutation: at the phases b_1 < ... < b_{NP-1} the lower bounds need_l(b_j) =
ceil(E_jl)^+ (E_jl = sum_i chord_lb - gamma) are computed; the leaf is REFUTED if no sequence of
multisets Lambda_1 <= ... <= Lambda_{NP-1} (sorted, componentwise) has mult_l(Lambda_j) >=
need_l(b_j) for all j, l (exact dynamic programme over the 20 multisets).  Exact Fractions.
usage: python3 mrs_cert.py a1:b1,...,a4:b4 [NP] [minwidth_exp] [maxleaves]
"""
from fractions import Fraction as Fr
from itertools import combinations_with_replacement
import sys, time
from c13r_kernel import V, s, d, h, gamma
from pwrs_cert import PWInstance, ceil_pos

MS = list(combinations_with_replacement(range(4), 3))          # 20 sorted triples
MULT = [tuple(m.count(l) for l in range(4)) for m in MS]
UP = []
for i, a in enumerate(MS):
    mask = 0
    for j, b in enumerate(MS):
        if all(x <= y for x, y in zip(a, b)):
            mask |= 1 << j
    UP.append(mask)
FULL = (1 << len(MS)) - 1

def allowed_mask(need):
    mask = 0
    for j, mu in enumerate(MULT):
        if all(mu[l] >= need[l] for l in range(4)):
            mask |= 1 << j
    return mask

_AM = {}
def allowed_cached(need):
    if need not in _AM:
        _AM[need] = allowed_mask(need)
    return _AM[need]

def monotone_feasible(needs):
    reach = FULL
    first = True
    for need in needs:
        al = allowed_cached(need)
        if first:
            cur = al; first = False
        else:
            up = 0
            r = reach; j = 0
            while r:
                if r & 1:
                    up |= UP[j]
                r >>= 1; j += 1
            cur = al & up
        if cur == 0:
            return False
        reach = cur
    return True

class MRSInstance(PWInstance):
    def refuted(self, cells):
        vecs = [self.lbvec(i, cells[i]) for i in range(self.n)]
        needs = []
        for j in range(self.NPh):
            nd = []
            tot_need = 0
            for l in range(4):
                k = 4 * j + l
                tot = vecs[0][k]
                for v in vecs[1:]:
                    tot += v[k]
                x = ceil_pos(tot - gamma)
                nd.append(min(x, 4))
                tot_need += x
            if tot_need > 3:
                return True
            needs.append(tuple(nd))
        return not monotone_feasible(needs)

def main():
    boxes = []
    for part in sys.argv[1].split(','):
        a, b = part.split(':'); boxes.append((Fr(a), Fr(b)))
    NP = int(sys.argv[2]) if len(sys.argv) > 2 else 48
    mw = int(sys.argv[3]) if len(sys.argv) > 3 else 14
    ml = int(sys.argv[4]) if len(sys.argv) > 4 else 4_000_000
    inst = MRSInstance(boxes, NP, mw, ml)
    t = time.time(); ok, info = inst.run()
    print('MRS', sys.argv[1], 'PASS' if ok else 'FAIL', 'leaves=%d' % inst.leaves, 'depth=%d' % inst.max_depth,
          'secs=%.1f' % (time.time() - t), '' if ok else str(info)[:200])

if __name__ == '__main__':
    main()
