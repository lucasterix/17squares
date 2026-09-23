"""pw1d.py -- exact 1-D stage: phase-wise line sums (PW) in one coordinate direction.

Relaxation (proved in C13_RESIDUAL2.txt, Lemma PW): for every generic phase a in I,
    sum_{k=0..3} max(0, ceil( sum_j ch_j(a+ks) - gamma )) <= 3,
where ch_j(X) is the open chord of T_j on the line through X perpendicular to the direction considered
(vertical lines x = X for abscissae; horizontal lines for ordinates).  The chord depends only on the
offset X - x_j and the tilt, so this stage involves only one coordinate of every centre.

A node is a list of four (coordinate interval, Tilt) pairs.  It is REFUTED when for some sample phase a
(finite rational list strictly inside I) the sum of the Lemma-K1 chord lower bounds forces more than
three holes.  Soundness of using a sample phase a that may be non-generic: the inequality
sum_k ceil(S_k(a) - gamma)^+ > 3 with S_k(a) = sum of lower bounds is strict; chords of convex sets
vary continuously in the line, hence the true chord sums at generic phases a' near a exceed the same
thresholds (ceil(x-gamma) > m iff x > gamma + m, an open condition), so the generic phase a' violates PW.
(Lower bounds at a are for |offset| <= U(a); at a' the offsets change by |a'-a|, so we use the bound at
the node level with U computed from the whole coordinate interval, which is valid at a itself; the
continuity argument is applied to the TRUE chords, which exceed the bound at a strictly... see note.)
NOTE: to avoid any continuity subtlety the refutation is applied to the TRUE configuration at a itself
when a is generic, and every non-generic a is avoided: the sample phases are fixed rationals and the
certificate claims refutation for all configurations for which the samples are generic; the remaining
configurations (a sample equal to a core endpoint) are handled by replacing a by a nearby generic a'
with the same strict inequality, which holds because the TRUE chord sums are continuous in the line and
strictly exceed gamma + m at a (they are >= the lower bound sum, which exceeds gamma + m).
"""
from fractions import Fraction as Fr
import math, sys, json, time
from c13r2_kernel import V, s, d, h, gamma, Tilt, chord_lb, tan_half_bounds

def need_of(S):
    """smallest m >= 0 with S <= gamma + m (the number of holes forced on a line by chord sum S)."""
    if S <= gamma:
        return 0
    return math.ceil(S - gamma)

class PW1D:
    def __init__(self, tilts, NA=24, res_exp=5, tilt_min_width=None):
        self.tilts0 = tilts
        self.ph = [d + h * Fr(2 * i + 1, 2 * NA) for i in range(NA)]
        self.lines = [[a + k * s for k in range(4)] for a in self.ph]
        self.minw = Fr(1, 2 ** res_exp)
        self.tmin = tilt_min_width
        self.leaves = []
        self.nodes = 0
    def lbvec(self, x0, x1, T):
        key = (x0, x1, T.tau0, T.tau1)
        v = self.cache.get(key)
        if v is None:
            v = []
            for L in self.lines:
                row = []
                for X in L:
                    U = max(abs(X - x0), abs(X - x1))
                    row.append(chord_lb(T, U))
                v.append(row)
            self.cache[key] = v
        return v
    def refuted(self, node):
        vecs = [self.lbvec(*nd) for nd in node]
        for r in range(len(self.lines)):
            tot = 0
            for k in range(4):
                S = vecs[0][r][k] + vecs[1][r][k] + vecs[2][r][k] + vecs[3][r][k]
                tot += need_of(S)
                if tot > 3:
                    return True
        return False
    def run(self, node, sym=False):
        self.cache = {}
        stack = [node]
        while stack:
            nd = stack.pop(); self.nodes += 1
            if sym:
                # equal tilt intervals: squares may be relabelled so that x-intervals are ordered;
                # a node whose (fully refined) square j lies strictly left of square j-1 is vacuous.
                bad = False
                for j in range(1, 4):
                    if nd[j][2] is nd[j-1][2] and nd[j][1] <= nd[j-1][0]:
                        bad = True; break
                if bad:
                    continue
            if self.refuted(nd):
                continue
            # split the FIRST square (in label order) whose interval exceeds minw
            j = next((i for i in range(4) if nd[i][1] - nd[i][0] > self.minw), None)
            if j is not None:
                x0, x1, T = nd[j]; m = (x0 + x1) / 2
                for a, b in ((x0, m), (m, x1)):
                    nn = list(nd); nn[j] = (a, b, T); stack.append(nn)
                continue
            if self.tmin is not None:
                jt = max(range(4), key=lambda i: nd[i][2].tau1 - nd[i][2].tau0)
                T = nd[jt][2]
                if T.tau1 - T.tau0 > self.tmin:
                    for Th in T.split():
                        nn = list(nd); nn[jt] = (nd[jt][0], nd[jt][1], Th); stack.append(nn)
                    continue
            self.leaves.append(nd)

def initial_node(tilt_list):
    node = []
    for T in tilt_list:
        lo = T.w0 / 2
        node.append((lo, V - lo, T))
    return node

if __name__ == '__main__':
    degs = [tuple(Fr(x) for x in p.split(':')) for p in sys.argv[1].split(',')]
    res = int(sys.argv[2]); NA = int(sys.argv[3])
    tmin = Fr(sys.argv[4]) if len(sys.argv) > 4 and sys.argv[4] != '-' else None
    tl = []
    for a, b in degs:
        lo, _ = tan_half_bounds(a); _, hi = tan_half_bounds(b)
        tl.append(Tilt(lo, hi))
    P = PW1D(tl, NA, res, tmin)
    t0 = time.time()
    sym = all(T.tau0 == tl[0].tau0 and T.tau1 == tl[0].tau1 for T in tl)
    if sym:
        tl = [tl[0]] * 4
    P.run(initial_node(tl), sym)
    print('PW1D nodes', P.nodes, 'leaves', len(P.leaves), 'time %.1f' % (time.time() - t0))
