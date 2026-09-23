"""xa_rs.py -- independent exact certificate for the row-sum relaxation RS(m; B) (adversary replay of
Theorem RS-CERT of c13-residual; own code, imports only xk.py).

RS(m; B): unsigned tilts t_i in B_i = [a_i, b_i] (degrees), heights y_i in [w(t_i)/2, V - w(t_i)/2],
and for every l = 0..3 and every c in the open band C_l:  sum_i ch_{t_i}(c - y_i) <= gamma + m_l.

Method (own design): a joint branch-and-bound over the four per-square boxes
(tilt cell) x (height cell).
* Heights live on the integer grid Z/G, G = 2^32.  The root height cell of square i is
  [floor(G w0/2), ceil(G (V - w0/2))] (w0 = w(t0) <= w(t), t0 <= a_i): a superset of the admissible
  heights.  A split point is any grid point strictly inside; the two closed halves cover the cell.
  After a split the height cell is intersected with the (outward rounded) container range of its
  tilt cell; an empty intersection is a vacuous leaf.  So every point of RS(m; B) stays in a node.
* Tilt cells are dyadic subintervals of B_i.  The chord lower bound of a tilt cell [a,b] is the
  minimum over its pieces p (equal subintervals of width <= 1/4 degree) of
      max(0, min(1/cos t0(p), (w(t0(p))/2 - U)/(sin t1(p) cos t1(p))))       (Lemma CHORD)
  where t0(p) <= inf p, t1(p) >= sup p are rational rotations (xk.Tilt) and U >= the largest
  distance from the line to the height cell.  Every t in [a,b] lies in some piece, so the minimum
  is a lower bound for every t in the cell.
* Integer evaluation (all exact): for a line c (exact rational) and a height cell [lo,hi] (grid
  units) U_int = max(ceil(G c) - lo, hi - floor(G c)) >= G * (true max distance).  For a piece,
      floor(S w0/(2 P1)) - ceil(U_int * Rn / 2^20),   Rn = ceil(2^20 S / (G P1)),
  is <= S (w0/2 - U)/P1 (both roundings go down), S = 2^32; the plateau value floor(S / cos t0)
  and 0 are handled by min/max, which commute with the monotone scaling.
* Refutation of a node: on some line c = l s + d + h j/NL (1 <= j < NL, strictly inside C_l),
  sum_i lb_i > floor(S (gamma + m_l)); packed into one integer with 37-bit fields and tested with
  a single addition and mask (field sums < 2^35, offsets < 2^36, so no carry crosses a field).
PASS means every leaf is refuted or vacuous, hence RS(m; B) is empty.

usage: python3 xa_rs.py m0m1m2m3 a1:b1,a2:b2,a3:b3,a4:b4 [NL=64] [rho=1/40] [ymin_exp=16] [tlev=8] [maxnodes]
prints: XA_RS <m> <box> PASS|FAIL nodes=.. leaves=.. secs=..
"""
from fractions import Fraction as Fr
import sys, time
from xk import V, s, d, h, gamma, tilt

G = 2 ** 32                   # height grid
S = 2 ** 32                   # value scale
RB = 20                       # rounding bits for the slope
FB = 37
TOP = 1 << (FB - 1)
PIECE = Fr(1, 4)

def fl(x):
    return (x.numerator // x.denominator)

def ce(x):
    return -((-x.numerator) // x.denominator)

class Piece:
    __slots__ = ('A', 'Rn', 'P')
    def __init__(self, a, b):
        T = tilt(a, b)
        self.A = fl(S * T.w0 / (2 * T.P1))
        self.Rn = ce(Fr(2 ** RB) * S / (G * T.P1))
        self.P = fl(S * T.invcos)

class TiltCell:
    def __init__(self, a, b):
        n = max(1, ce((b - a) / PIECE))
        pts = [a + (b - a) * Fr(k, n) for k in range(n + 1)]
        self.pieces = [Piece(pts[k], pts[k + 1]) for k in range(n)]
        self.P = min(p.P for p in self.pieces)
        self.pairs = [(p.A, p.Rn) for p in self.pieces]
        T = tilt(a, b)
        self.ylo = fl(G * T.w0 / 2)
        self.yhi = ce(G * (V - T.w0 / 2))
        self.a, self.b = a, b

class RS:
    def __init__(self, m, boxes, NL=64, tlev=8):
        self.m = tuple(m)
        assert len(m) == 4 and sum(m) == 3 and min(m) >= 0
        self.boxes = [(Fr(a), Fr(b)) for (a, b) in boxes]
        self.cl = []; self.ch = []
        caps = []
        for l in range(4):
            cap = gamma + m[l]
            for j in range(1, NL):
                c = l * s + d + h * Fr(j, NL)
                self.cl.append(fl(G * c)); self.ch.append(ce(G * c))
                caps.append(cap)
        self.offset = 0; self.mask = 0
        for k, cap in enumerate(caps):
            capI = fl(S * cap)
            assert capI < 2 ** 35
            self.offset |= (TOP - 1 - capI) << (FB * k)
            self.mask |= TOP << (FB * k)
        self.tlev = tlev
        self.tcells = {}
        self.cache = {}

    def tcell(self, i, lev, idx):
        key = (i, lev, idx)
        T = self.tcells.get(key)
        if T is None:
            a, b = self.boxes[i]
            w = (b - a) / 2 ** lev
            T = TiltCell(a + w * idx, a + w * (idx + 1))
            self.tcells[key] = T
        return T

    def vec(self, i, st):
        key = (i,) + st
        v = self.cache.get(key)
        if v is None:
            lev, idx, lo, hi = st
            T = self.tcell(i, lev, idx)
            pairs = T.pairs; P = T.P
            acc = 0; sh = 0
            for cl, chh in zip(self.cl, self.ch):
                U = chh - lo
                u2 = hi - cl
                if u2 > U: U = u2
                if U < 0: U = 0
                best = P
                for (A, Rn) in pairs:
                    val = A - (-((-U * Rn) >> RB))
                    if val < best: best = val
                if best > 0:
                    acc |= best << sh
                sh += FB
            v = acc
            self.cache[key] = v
        return v

    def root(self, i):
        T = self.tcell(i, 0, 0)
        return (0, 0, T.ylo, T.yhi)

def run(m, boxes, NL=64, rho=1.0 / 40, ymin_exp=16, tlev=8, maxnodes=50_000_000, tlimit=3600):
    R = RS(m, boxes, NL, tlev)
    t0 = time.time()
    ymin = G >> ymin_exp
    widths = [float(b - a) for (a, b) in R.boxes]
    stack = [tuple(R.root(i) for i in range(4))]
    nodes = 0; leaves = 0; vac = 0
    off, mask = R.offset, R.mask
    while stack:
        node = stack.pop()
        nodes += 1
        if nodes > maxnodes or (nodes & 8191 == 0 and time.time() - t0 > tlimit):
            return False, 'LIMIT', nodes, leaves, vac, R
        tot = R.vec(0, node[0]) + R.vec(1, node[1]) + R.vec(2, node[2]) + R.vec(3, node[3])
        if (tot + off) & mask:
            leaves += 1
            continue
        best = -1.0; bi = -1; bw = None
        for i in range(4):
            lev, idx, lo, hi = node[i]
            wy = hi - lo
            if wy > ymin:
                f = wy / G
                if f > best: best, bi, bw = f, i, 'y'
            if lev < tlev:
                f = widths[i] / 2 ** lev * rho
                if f > best: best, bi, bw = f, i, 't'
        if bi < 0:
            un = []
            for i in range(4):
                lev, idx, lo, hi = node[i]
                T = R.tcell(i, lev, idx)
                un.append(((float(T.a), float(T.b)), (lo / G, hi / G)))
            return False, ('UNREFUTED', un), nodes, leaves, vac, R
        lev, idx, lo, hi = node[bi]
        if bw == 'y':
            mid = (lo + hi) // 2
            kids = [(lev, idx, lo, mid), (lev, idx, mid, hi)]
        else:
            kids = []
            for nidx in (2 * idx, 2 * idx + 1):
                T = R.tcell(bi, lev + 1, nidx)
                nlo = lo if lo > T.ylo else T.ylo
                nhi = hi if hi < T.yhi else T.yhi
                if nlo > nhi:
                    vac += 1; leaves += 1
                    continue
                kids.append((lev + 1, nidx, nlo, nhi))
        for k in kids:
            nn = list(node); nn[bi] = k
            stack.append(tuple(nn))
    return True, 'OK', nodes, leaves, vac, R

def main():
    m = tuple(int(c) for c in sys.argv[1])
    boxes = [tuple(Fr(v) for v in p.split(':')) for p in sys.argv[2].split(',')]
    NL = int(sys.argv[3]) if len(sys.argv) > 3 else 64
    rho = float(Fr(sys.argv[4])) if len(sys.argv) > 4 else 1.0 / 40
    ye = int(sys.argv[5]) if len(sys.argv) > 5 else 16
    tl = int(sys.argv[6]) if len(sys.argv) > 6 else 8
    mx = int(sys.argv[7]) if len(sys.argv) > 7 else 50_000_000
    t = time.time()
    ok, info, nodes, leaves, vac, R = run(m, boxes, NL, rho, ye, tl, mx)
    print('XA_RS', sys.argv[1], sys.argv[2], 'PASS' if ok else 'FAIL', 'nodes=%d' % nodes, 'leaves=%d' % leaves,
          'vacuous=%d' % vac, 'cells=%d' % len(R.cache), 'secs=%.1f' % (time.time() - t), '' if ok else str(info)[:400], flush=True)

if __name__ == '__main__':
    main()
