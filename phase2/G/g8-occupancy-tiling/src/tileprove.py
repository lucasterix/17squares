# tileprove.py -- g8: EXACT decision of tile-set feasibility by branch and bound (own code).
#
# Tile set S = [(a_1,b_1),...,(a_k,b_k)] (grid cells; tile = [a,a+1]x[b,b+1] in units of the tile side h).
# Question: are there points p_i in the closed tiles with |p_i - p_j| >= rho = 1/h (i != j)?
# All arithmetic is exact: box coordinates are integers in units of 2^-D, and rho^2 = hd^2/hn^2 with
# h = hn/hd rational.  Test "maxdist(B_i,B_j) < rho"  <=>  maxd2 * hn^2 < hd^2 * 4^D.
#
# B&B: node = one axis box per point (dyadic sub-box of its tile).  A node is CLOSED if some pair has
# maxdist < rho (then no choice of points in the boxes is admissible).  If all pairwise distances of the
# box centres are >= rho, the centres are an exact WITNESS (set feasible).  Otherwise branch: take the
# most violated pair at the centres and bisect the larger box of that pair along its longer side.
# Output: 'infeasible' + certificate (pre-order token list), 'feasible' + witness, or 'undecided'.
from fractions import Fraction as Fr
import sys, json

D = 24
ONE = 1 << D


class Prover:
    def __init__(self, cells, h, max_nodes=200000):
        h = Fr(h)
        self.hn, self.hd = h.numerator, h.denominator
        self.hn2 = self.hn * self.hn
        self.R = self.hd * self.hd * (ONE * ONE)      # compare  d2 * hn2  <  R   (d2 in units 2^-2D)
        self.cells = [tuple(c) for c in cells]
        self.k = len(cells)
        self.max_nodes = max_nodes
        self.nodes = 0

    def far(self, bi, bj):
        """True iff maxdist(bi,bj) >= rho  (pair NOT closed)."""
        dx = max(bi[1] - bj[0], bj[1] - bi[0])
        dy = max(bi[3] - bj[2], bj[3] - bi[2])
        return (dx * dx + dy * dy) * self.hn2 >= self.R

    def cdist_ok(self, bi, bj):
        """centres of bi, bj at distance >= rho (centres in units 2^-(D+1))."""
        dx = (bi[0] + bi[1]) - (bj[0] + bj[1])
        dy = (bi[2] + bi[3]) - (bj[2] + bj[3])
        return (dx * dx + dy * dy) * self.hn2 >= 4 * self.R

    def run(self):
        boxes = [(a * ONE, (a + 1) * ONE, b * ONE, (b + 1) * ONE) for a, b in self.cells]
        cert = []
        pairs = [(i, j) for i in range(self.k) for j in range(i + 1, self.k)]
        # iterative DFS; stack of (boxes)
        stack = [boxes]
        witness = None
        self.unresolved = 0
        while stack:
            bx = stack.pop()
            self.nodes += 1
            if self.nodes > self.max_nodes:
                return 'undecided', None, self.nodes
            closed = None
            for (i, j) in pairs:
                if not self.far(bx[i], bx[j]):
                    closed = (i, j); break
            if closed is not None:
                cert.append(('L', closed[0], closed[1]))
                continue
            # witness test at centres; find most violated pair
            worst, wp = None, None
            for (i, j) in pairs:
                bi, bj = bx[i], bx[j]
                dx = (bi[0] + bi[1]) - (bj[0] + bj[1])
                dy = (bi[2] + bi[3]) - (bj[2] + bj[3])
                v = (dx * dx + dy * dy) * self.hn2 - 4 * self.R
                if v < 0 and (worst is None or v < worst):
                    worst, wp = v, (i, j)
            if wp is None:
                witness = [((b[0] + b[1]), (b[2] + b[3])) for b in bx]   # units 2^-(D+1)
                return 'feasible', [(Fr(x, 2 * ONE), Fr(y, 2 * ONE)) for x, y in witness], self.nodes
            i, j = wp
            wi = max(bx[i][1] - bx[i][0], bx[i][3] - bx[i][2])
            wj = max(bx[j][1] - bx[j][0], bx[j][3] - bx[j][2])
            p = i if wi >= wj else j
            b = bx[p]
            if b[1] - b[0] >= b[3] - b[2]:
                ax = 0
                if b[1] - b[0] < 2:
                    self.unresolved += 1; cert.append(('U',)); continue
                m = (b[0] + b[1]) // 2
                c1 = (b[0], m, b[2], b[3]); c2 = (m, b[1], b[2], b[3])
            else:
                ax = 1
                if b[3] - b[2] < 2:
                    self.unresolved += 1; cert.append(('U',)); continue
                m = (b[2] + b[3]) // 2
                c1 = (b[0], b[1], b[2], m); c2 = (b[0], b[1], m, b[3])
            cert.append(('S', p, ax))
            b1 = list(bx); b1[p] = c1
            b2 = list(bx); b2[p] = c2
            stack.append(b2)   # pre-order: first child c1 processed first
            stack.append(b1)
        if self.unresolved:
            return 'undecided', None, self.nodes
        return 'infeasible', cert, self.nodes


def encode(cert):
    out = []
    for t in cert:
        if t[0] == 'L':
            out.append('L%d,%d' % (t[1], t[2]))
        else:
            out.append('S%d%s' % (t[1], 'x' if t[2] == 0 else 'y'))
    return ' '.join(out)


if __name__ == '__main__':
    cells = json.loads(sys.argv[1]); h = Fr(sys.argv[2])
    P = Prover(cells, h, max_nodes=int(sys.argv[3]) if len(sys.argv) > 3 else 200000)
    st, c, n = P.run()
    print(st, n, (len(c) if isinstance(c, list) and st == 'infeasible' else c))
