"""xa_c2d.py -- adversary's own exact certificate for the two-dimensional relaxation R2D(P; B) of a
constant hole pattern P (replay of Theorems C2D / C2D-B12 of c13-residual).  Own code (xk.py,
xa_rs.py); nothing is imported from the producer.

R2D(P; B): four unit squares, square i with signed tilt sigma_i t_i, t_i in B_i (degrees, labels =
tilt ranks, no symmetry used), centre (x_i, y_i), such that
  (i)   interiors pairwise disjoint;
  (ii)  no interior meets an occupied open band box C_k x C_l, (k,l) not in P;
  (iii) RS rows with caps gamma + m_l (row profile of P), RS columns with caps gamma + m'_k;
  (iv)  x_i, y_i in [w(t_i)/2, V - w(t_i)/2].
Certificate structure:
  Stage 1 (1-D): all 4-tuples of grid cells of width 2^-r0 (heights; own grid per square covering
    its container range) not refuted by RS rows are enumerated by a depth-first search with partial
    packed sums (a partial sum above a cap refutes every completion, since chords are >= 0); same for
    abscissae with RS columns.  Every height vector of R2D lies in an enumerated Y-tuple, every
    abscissa vector in an X-tuple.  They are stored as tries.
  Stage 2: joint depth-first search, square by square: a y-cell (child in the Y-trie), an x-cell
    (child in the X-trie) and a sign; refuted if the inner body meets an occupied box or an earlier
    inner body.  Every (Y-tuple, X-tuple, signs) combination is reached unless a prefix is refuted.
  Stage 3: complete unrefuted tuples are refined by exact bisection of positions and of tilt cells
    (container clipping per tilt cell; empty = vacuous) until every piece is refuted by RS rows,
    RS columns, a box, or a pair.
Inner bodies (Lemma INNER, own variant): rational rotation phi = 2 atan(k / 2^24), unit vector
  (C, S)/D with C = 2^48 - k^2, S = 2^25 k, D = 2^48 + k^2 (C^2 + S^2 = D^2); lam = 1/(1+TD) from
  xk.Tilt; half-lengths rounded DOWN to multiples of 1/(2 G D) (a smaller rectangle stays inside).
Exact tests: separating axes with integer arithmetic (pairs) and Fractions (boxes); a float
  bounding-box prefilter is used only to SKIP tests (never to refute).
PASS = every branch refuted or vacuous: R2D(P; B) is empty.

usage: python3 xa_c2d.py 'holes-json' a1:b1[,a2:b2,a3:b3,a4:b4] [r0=4] [minexp=12] [OUT.json]
"""
from fractions import Fraction as Fr
import sys, json, time
from xk import V, s, d, h, gamma, band, tilt
import xa_rs

G = xa_rs.G
G2 = 2 * G
K24 = 2 ** 24

class IBody:
    """inner rectangle in integer form: centre (X, Y)/(2G); axes (C, S)/D, (-S, C)/D;
    half lengths A1/(2 G D), A2/(2 G D)"""
    __slots__ = ('X', 'Y', 'C', 'S', 'D', 'A1', 'A2', 'fb', 'frac')
    def __init__(self, X, Y, C, S, D, A1, A2):
        self.X, self.Y, self.C, self.S, self.D, self.A1, self.A2 = X, Y, C, S, D, A1, A2
        # float bounding box, enlarged by 1e-9 (used only to skip tests)
        cx = X / G2; cy = Y / G2
        ex = (A1 * abs(C) + A2 * abs(S)) / (G2 * D * D) + 1e-9
        ey = (A1 * abs(S) + A2 * abs(C)) / (G2 * D * D) + 1e-9
        self.fb = (cx - ex, cx + ex, cy - ey, cy + ey)
        self.frac = None

def ipair_meet(P, Q):
    """exact: True iff the interiors of the two rectangles intersect"""
    a = P.fb; b = Q.fb
    if a[1] < b[0] or b[1] < a[0] or a[3] < b[2] or b[3] < a[2]:
        return False
    dX = P.X - Q.X; dY = P.Y - Q.Y
    Cp, Sp, Dp, Cq, Sq, Dq = P.C, P.S, P.D, Q.C, Q.S, Q.D
    cc = abs(Cp * Cq + Sp * Sq); ss = abs(Sp * Cq - Cp * Sq)
    Dq2 = Dq * Dq; Dp2 = Dp * Dp
    if abs(Cp * dX + Sp * dY) * Dq2 >= P.A1 * Dq2 + Q.A1 * cc + Q.A2 * ss: return False
    if abs(-Sp * dX + Cp * dY) * Dq2 >= P.A2 * Dq2 + Q.A1 * ss + Q.A2 * cc: return False
    if abs(Cq * dX + Sq * dY) * Dp2 >= Q.A1 * Dp2 + P.A1 * cc + P.A2 * ss: return False
    if abs(-Sq * dX + Cq * dY) * Dp2 >= Q.A2 * Dp2 + P.A1 * ss + P.A2 * cc: return False
    return True

def box_meet(B, x0, x1, y0, y1):
    """exact: interiors of rectangle B and the open box (x0,x1)x(y0,y1) intersect (Fractions)"""
    if B.fb[1] < float(x0) - 1e-9 or B.fb[0] > float(x1) + 1e-9 or B.fb[3] < float(y0) - 1e-9 or B.fb[2] > float(y1) + 1e-9:
        return False
    if B.frac is None:
        den = G2 * B.D
        B.frac = (Fr(B.X, G2), Fr(B.Y, G2), Fr(B.C, B.D), Fr(B.S, B.D), Fr(B.A1, den), Fr(B.A2, den))
    cx, cy, c, sn, a1, a2 = B.frac
    bx = (x0 + x1) / 2; by = (y0 + y1) / 2; hx = (x1 - x0) / 2; hy = (y1 - y0) / 2
    dx = cx - bx; dy = cy - by
    # axes e_x, e_y
    if abs(dx) >= hx + a1 * abs(c) + a2 * abs(sn): return False
    if abs(dy) >= hy + a1 * abs(sn) + a2 * abs(c): return False
    # axes n1 = (c, sn), n2 = (-sn, c)
    if abs(c * dx + sn * dy) >= a1 + hx * abs(c) + hy * abs(sn): return False
    if abs(-sn * dx + c * dy) >= a2 + hx * abs(sn) + hy * abs(c): return False
    return True

class C2D:
    def __init__(self, holes, boxes, r0=4, minexp=12):
        self.holes = set(holes)
        self.rowm = tuple(sum(1 for (k, l) in holes if l == r) for r in range(4))
        self.colm = tuple(sum(1 for (k, l) in holes if k == c) for c in range(4))
        self.boxes = [(Fr(a), Fr(b)) for (a, b) in boxes]
        self.RSr = xa_rs.RS(self.rowm, self.boxes, 64, 0)
        self.RSc = xa_rs.RS(self.colm, self.boxes, 64, 0)
        self.occ = []
        for k in range(4):
            for l in range(4):
                if (k, l) not in self.holes:
                    x0, x1 = band(k); y0, y1 = band(l)
                    self.occ.append((x0, x1, y0, y1))
        self.r0 = G >> r0
        self.minw = G >> minexp
        self.rot = {}
        self.bcache = {}; self.scache = {}
        self.stats = {'Ytuples': 0, 'Xtuples': 0, 'stage2': 0, 'complete': 0, 'refine': 0, 'vacuous': 0, 'maxlev': 0}

    def tb(self, i, lev, idx):
        a, b = self.boxes[i]
        w = (b - a) / 2 ** lev
        return (a + w * idx, a + w * (idx + 1))

    def rotation(self, i, lev, idx):
        key = (i, lev, idx)
        r = self.rot.get(key)
        if r is None:
            T = tilt(*self.tb(i, lev, idx))
            k = T.tm * K24
            assert k.denominator == 1
            k = int(k)
            C = K24 * K24 - k * k; S = 2 * K24 * k; D = K24 * K24 + k * k
            assert Fr(C, D) == T.cphi and Fr(S, D) == T.sphi
            L = xa_rs.fl(T.lam * G * D)          # floor(lam/2 * 2 G D)
            r = (C, S, D, L)
            self.rot[key] = r
        return r

    def body(self, i, st):
        key = (i,) + st
        B = self.bcache.get(key, 0)
        if B == 0:
            sg, lev, idx, xc, yc = st
            C, S, D, L = self.rotation(i, lev, idx)
            S = sg * S
            RX = xc[1] - xc[0]; RY = yc[1] - yc[0]
            A1 = L - (RX * abs(C) + RY * abs(S))
            A2 = L - (RX * abs(S) + RY * abs(C))
            B = IBody(xc[0] + xc[1], yc[0] + yc[1], C, S, D, A1, A2) if (A1 > 0 and A2 > 0) else None
            self.bcache[key] = B
        return B

    def single_bad(self, i, st):
        key = (i,) + st
        r = self.scache.get(key)
        if r is None:
            B = self.body(i, st)
            r = False
            if B is not None:
                for (x0, x1, y0, y1) in self.occ:
                    if box_meet(B, x0, x1, y0, y1):
                        r = True; break
            self.scache[key] = r
        return r

    def pair_bad(self, i, si, j, sj):
        A = self.body(i, si); B = self.body(j, sj)
        return A is not None and B is not None and ipair_meet(A, B)

    def grid(self, i):
        T = tilt(*self.boxes[i])
        lo = xa_rs.fl(G * T.w0 / 2); hi = xa_rs.ce(G * (V - T.w0 / 2))
        cells = []
        a = lo
        while a < hi:
            b = min(hi, a + self.r0); cells.append((a, b)); a = b
        return cells

    def tuples(self, R):
        """trie of all 4-tuples of grid cells not refuted by the RS instance R (partial-sum DFS)"""
        cells = [self.grid(i) for i in range(4)]
        vecs = [[(c, R.vec(i, (0, 0) + c)) for c in cells[i]] for i in range(4)]
        off, mask = R.offset, R.mask
        trie = {}; count = [0]
        def dfs(i, tot, node):
            for c, v in vecs[i]:
                t2 = tot + v
                if (t2 + off) & mask:
                    continue
                if i == 3:
                    node[c] = None; count[0] += 1
                else:
                    child = {}
                    dfs(i + 1, t2, child)
                    if child:
                        node[c] = child
        dfs(0, 0, trie)
        return trie, count[0]

    def node_bad(self, sts):
        tr = 0; tc = 0
        for i, st in enumerate(sts):
            sg, lev, idx, xc, yc = st
            tr += self.RSr.vec(i, (lev, idx) + yc)
            tc += self.RSc.vec(i, (lev, idx) + xc)
        if (tr + self.RSr.offset) & self.RSr.mask: return True
        if (tc + self.RSc.offset) & self.RSc.mask: return True
        for i, st in enumerate(sts):
            if self.single_bad(i, st): return True
        for i in range(4):
            for j in range(i + 1, 4):
                if self.pair_bad(i, sts[i], j, sts[j]): return True
        return False

    def refine(self, sts, rho=1.0 / 40):
        stack = [sts]
        while stack:
            sts = stack.pop(); self.stats['refine'] += 1
            if self.node_bad(sts): continue
            best = -1.0; bi = None
            for i, (sg, lev, idx, xc, yc) in enumerate(sts):
                for which, c in (('x', xc), ('y', yc)):
                    w = c[1] - c[0]
                    if w > self.minw and w / G > best:
                        best, bi = w / G, (i, which)
                if lev < 12:
                    f = float(self.boxes[i][1] - self.boxes[i][0]) / 2 ** lev * rho
                    if f > best:
                        best, bi = f, (i, 't')
            if bi is None:
                return False, sts
            i, which = bi
            sg, lev, idx, xc, yc = sts[i]
            kids = []
            if which == 'x':
                m = (xc[0] + xc[1]) // 2
                kids = [(sg, lev, idx, (xc[0], m), yc), (sg, lev, idx, (m, xc[1]), yc)]
            elif which == 'y':
                m = (yc[0] + yc[1]) // 2
                kids = [(sg, lev, idx, xc, (yc[0], m)), (sg, lev, idx, xc, (m, yc[1]))]
            else:
                for nidx in (2 * idx, 2 * idx + 1):
                    T = tilt(*self.tb(i, lev + 1, nidx))
                    clo = xa_rs.fl(G * T.w0 / 2); chi = xa_rs.ce(G * (V - T.w0 / 2))
                    nx = (max(xc[0], clo), min(xc[1], chi)); ny = (max(yc[0], clo), min(yc[1], chi))
                    if nx[0] > nx[1] or ny[0] > ny[1]:
                        self.stats['vacuous'] += 1; continue
                    kids.append((sg, lev + 1, nidx, nx, ny))
                    self.stats['maxlev'] = max(self.stats['maxlev'], lev + 1)
            for k in kids:
                nn = list(sts); nn[i] = k
                stack.append(tuple(nn))
        return True, None

    def run(self):
        t0 = time.time()
        Yt, ny = self.tuples(self.RSr)
        Xt, nx = self.tuples(self.RSc)
        self.stats['Ytuples'] = ny; self.stats['Xtuples'] = nx
        print('stage 1: Y-tuples %d, X-tuples %d, %.1fs' % (ny, nx, time.time() - t0), flush=True)
        unref = []
        placed = []
        def dfs(i, ynode, xnode):
            if i == 4:
                unref.append(tuple(placed)); return
            for yc, ych in ynode.items():
                for xc, xch in xnode.items():
                    for sg in (1, -1):
                        self.stats['stage2'] += 1
                        st = (sg, 0, 0, xc, yc)
                        if self.single_bad(i, st): continue
                        bad = False
                        for j in range(i):
                            if self.pair_bad(j, placed[j], i, st):
                                bad = True; break
                        if bad: continue
                        placed.append(st)
                        dfs(i + 1, ych, xch)
                        placed.pop()
                if i == 0:
                    print('  y1-cell done: stage2 %d, unrefuted %d, %.1fs' % (self.stats['stage2'], len(unref), time.time() - t0), flush=True)
        dfs(0, Yt, Xt)
        self.stats['complete'] = len(unref)
        print('stage 2: checks %d, complete unrefuted tuples %d, %.1fs' % (self.stats['stage2'], len(unref), time.time() - t0), flush=True)
        for n, sts in enumerate(unref):
            ok, bad = self.refine(sts)
            if not ok:
                return False, bad
            if n % 1000 == 999:
                print('  refined %d/%d, refine nodes %d, %.1fs' % (n + 1, len(unref), self.stats['refine'], time.time() - t0), flush=True)
        return True, None

def main():
    holes = [tuple(x) for x in json.loads(sys.argv[1])]
    boxes = [tuple(Fr(v) for v in p.split(':')) for p in sys.argv[2].split(',')]
    if len(boxes) == 1: boxes = boxes * 4
    r0 = int(sys.argv[3]) if len(sys.argv) > 3 else 4
    me = int(sys.argv[4]) if len(sys.argv) > 4 else 12
    out = sys.argv[5] if len(sys.argv) > 5 else None
    t = time.time()
    X = C2D(holes, boxes, r0, me)
    ok, bad = X.run()
    line = 'XA_C2D %s %s r0=2^-%d %s %s secs %.1f' % (sys.argv[1], sys.argv[2], r0, 'PASS' if ok else 'FAIL', X.stats, time.time() - t)
    print(line, flush=True)
    if not ok:
        print('  unrefuted:', [(sg, lev, idx, (xc[0] / G, xc[1] / G), (yc[0] / G, yc[1] / G)) for (sg, lev, idx, xc, yc) in bad])
    if out:
        json.dump({'holes': [list(x) for x in holes], 'boxes': [[str(a), str(b)] for a, b in boxes], 'r0': r0, 'minexp': me,
                   'result': 'PASS' if ok else 'FAIL', 'stats': X.stats, 'secs': round(time.time() - t, 1)}, open(out, 'w'))

if __name__ == '__main__':
    main()
