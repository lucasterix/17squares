"""p3cert.py -- exact certificate for the pointwise probe budget P3 on the pinned domain (C13_RESIDUAL2.txt,
Section 5, Theorem P3-CERT).  Own code; standard library; Fractions for every accepted refutation.

Claim certified for a rank-labelled tilt box B (every tilt <= 12 deg):
  there are no four closed unit squares T_1..T_4 with unsigned tilts t_j in B_j and signs sigma_j such that
  (P3)  for every (a,b) in I^2 outside finitely many lines, the number of points of (a,b)+sZ^2 lying in
        int T_1 u .. u int T_4 is at most 3 (each point counted in the square containing it).
By Lemma PIN (proved in the text) such squares satisfy, for a bijection j -> corner kappa_j of cl(I^2):
  kappa_j lies in the closed set Free_j = {(a,b) : int T_j contains no point of (a,b)+sZ^2},
  hence c_j = kappa_j + (s/2,s/2) + e_j (mod sZ^2) with |e_j|_inf <= R_j := r(t_j) w(t_j),
  r(t) = (s w(t) - 1)/2 (R_j < 0 impossible).  P3 depends on the centres only modulo sZ^2.
Symmetry (text): WLOG kappa_1 = (d,d), sigma_1 = +1.

Node = per square: tau-interval of the tilt, sign, corner, box of e.  Refutation tests (all exact):
  (a) CORNER: int K_j contains a point of kappa_j + sZ^2  (K_j = Lemma K2 inner rectangle), contradiction
      with kappa_j in Free_j;
  (b) P3: a phase (a,b) in I^2 (open square) at which the inner rectangles contain >= 4 lattice points of
      (a,b)+sZ^2 in total (open condition in (a,b): also at nearby generic phases).
  (b') the count lower bound of T_j at a phase zeta is also 1 when zeta - kappa_j (reduced mod sZ^2 to the
      translate nearest the e-box) lies at distance > sqrt2 * r_max from the e-box: Free_j = kappa_j + e_j + F_j
      (Lemma FREE) and F_j lies in the disc of radius sqrt2 r(t_j) <= sqrt2 r_max.  Exact: squared distances.
  (a') an e-box at distance > sqrt2 r_max from 0 contradicts e_j in F_j (Lemma PIN).
Candidate phases for (b) are found in floating point and then VERIFIED in Fractions; only the exact check
counts.  Nodes are bisected (widest e-coordinate relative to its tilt's r, else tilt) until refuted or
below the minimum width; unrefuted leaves are written out (they are NOT excluded).
usage: python3 p3cert.py A1:B1,A2:B2,A3:B3,A4:B4 MINEXP OUT.json [MAXNODES]
"""
from fractions import Fraction as Fr
import math, sys, json, time, itertools
from c13r2_kernel import V, s, d, h, gamma, Tilt, tan_half_bounds, inner_rect, rot

CORNERS = [(d, d), (d, s), (s, d), (s, s)]

def lattice_points_in(R, a, b):
    """exact list of points (a+ms, b+ns) in the open rectangle int R."""
    cx, cy, n1, n2, e1, e2 = R
    ex = e1 * abs(n1[0]) + e2 * abs(n2[0]); ey = e1 * abs(n1[1]) + e2 * abs(n2[1])
    m0 = math.ceil((cx - ex - a) / s); m1 = math.floor((cx + ex - a) / s)
    n0 = math.ceil((cy - ey - b) / s); n1_ = math.floor((cy + ey - b) / s)
    out = 0
    for m in range(m0, m1 + 1):
        px = a + m * s - cx
        for n in range(n0, n1_ + 1):
            py = b + n * s - cy
            u = n1[0] * px + n1[1] * py
            if not (-e1 < u < e1):
                continue
            v = n2[0] * px + n2[1] * py
            if -e2 < v < e2:
                out += 1
    return out

def rect_float(R):
    cx, cy, n1, n2, e1, e2 = R
    return (float(cx), float(cy), float(n1[0]), float(n1[1]), float(n2[0]), float(n2[1]), float(e1), float(e2))

def count_float(Rf, a, b):
    cx, cy, n1x, n1y, n2x, n2y, e1, e2 = Rf
    ex = e1 * abs(n1x) + e2 * abs(n2x); ey = e1 * abs(n1y) + e2 * abs(n2y)
    m0 = math.ceil((cx - ex - a) / sf); m1 = math.floor((cx + ex - a) / sf)
    k0 = math.ceil((cy - ey - b) / sf); k1 = math.floor((cy + ey - b) / sf)
    out = 0
    for m in range(m0, m1 + 1):
        px = a + m * sf - cx
        for n in range(k0, k1 + 1):
            py = b + n * sf - cy
            u = n1x * px + n1y * py; v = n2x * px + n2y * py
            if abs(u) < e1 - 1e-12 and abs(v) < e2 - 1e-12:
                out += 1
    return out

sf = float(s); df = float(d); hf = float(h)
# candidate phases: fractions of h; dense near the corners and edges
QS = sorted(set([Fr(1, 512), Fr(1, 128), Fr(1, 64), Fr(1, 32), Fr(3, 64)] +
                [Fr(2 * i + 1, 48) for i in range(24)] +
                [1 - Fr(1, 512), 1 - Fr(1, 128), 1 - Fr(1, 64), 1 - Fr(1, 32), 1 - Fr(3, 64)]))
PHASES = [(d + h * q1, d + h * q2) for q1 in QS for q2 in QS]
PHASES_F = [(float(a), float(b)) for a, b in PHASES]

class Cert:
    def __init__(self, tilts, minexp, tmin=None):
        self.tilts = tilts; self.tmin = tmin
        self.minw = Fr(1, 2 ** minexp)
        self.order = [0, 1, 2, 3]
        self.nodes = 0; self.leaves = []; self.refuted = {'corner': 0, 'p3': 0, 'empty': 0}
    def rects(self, node):
        out = []
        for (T, sg, ci, ex0, ex1, ey0, ey1) in node:
            kx, ky = CORNERS[ci]
            R = inner_rect(T, sg, kx + s / 2 + ex0, kx + s / 2 + ex1, ky + s / 2 + ey0, ky + s / 2 + ey1)
            out.append(R)
        return out
    def reach_lb(self, nd_j, a, b):
        (T, sg, ci, ex0, ex1, ey0, ey1) = nd_j
        kx, ky = CORNERS[ci]
        zx = a - kx; zy = b - ky                      # zeta - kappa (|.| < h, no reduction needed)
        dx = max(ex0 - zx, Fr(0), zx - ex1); dy = max(ey0 - zy, Fr(0), zy - ey1)
        rmax = (s * T.w1 - 1) / 2
        return 1 if dx * dx + dy * dy > 2 * rmax * rmax else 0
    def reach_lb_f(self, nd_j, a, b):
        (T, sg, ci, ex0, ex1, ey0, ey1) = nd_j
        kx, ky = CORNERS[ci]
        zx = a - float(kx); zy = b - float(ky)
        dx = max(float(ex0) - zx, 0.0, zx - float(ex1)); dy = max(float(ey0) - zy, 0.0, zy - float(ey1))
        rmax = (sf * float(T.w1) - 1) / 2
        return 1 if dx * dx + dy * dy > 2 * rmax * rmax * (1 + 1e-9) else 0
    def refute(self, node):
        # (a') pinning: e-box must meet the disc of radius sqrt2 r_max
        for (T, sg, ci, ex0, ex1, ey0, ey1) in node:
            dx = max(ex0, Fr(0), -ex1); dy = max(ey0, Fr(0), -ey1)
            rmax = (s * T.w1 - 1) / 2
            if rmax < 0 or dx * dx + dy * dy > 2 * rmax * rmax:
                self.refuted['empty'] += 1
                return True
        Rs = self.rects(node)
        # (a) corner test
        for (T, sg, ci, *_), R in zip(node, Rs):
            if R is None:
                continue
            kx, ky = CORNERS[ci]
            if lattice_points_in(R, kx, ky) > 0:
                self.refuted['corner'] += 1
                return True
        # (b) P3: float search, exact verification
        Rf = [rect_float(R) if R is not None else None for R in Rs]
        for (af, bf), (a, b) in zip(PHASES_F, PHASES):
            tot = 0
            for nd_j, X in zip(node, Rf):
                c = count_float(X, af, bf) if X is not None else 0
                if c == 0:
                    c = self.reach_lb_f(nd_j, af, bf)
                tot += c
            if tot >= 4:
                ex = 0
                for nd_j, R in zip(node, Rs):
                    c = lattice_points_in(R, a, b) if R is not None else 0
                    if c == 0:
                        c = self.reach_lb(nd_j, a, b)
                    ex += c
                if ex >= 4:
                    self.refuted['p3'] += 1
                    return True
        return False
    def split(self, node):
        # widest e-interval relative to minw; else widest tilt (tau)
        best = None
        for j in self.order:
            (T, sg, ci, ex0, ex1, ey0, ey1) = node[j]
            for axis, (lo, hi) in enumerate(((ex0, ex1), (ey0, ey1))):
                wdt = hi - lo
                if wdt > self.minw and (best is None or wdt > best[0]):
                    best = (wdt, j, axis)
            if best is not None:
                break
        if best is None and self.tmin is not None:
            jt = max(range(4), key=lambda i: node[i][0].tau1 - node[i][0].tau0)
            T = node[jt][0]
            if T.tau1 - T.tau0 > self.tmin:
                out = []
                for Th in T.split():
                    nn = list(node); nn[jt] = (Th,) + tuple(node[jt][1:]); out.append(nn)
                return out
        if best is not None:
            _, j, axis = best
            T, sg, ci, ex0, ex1, ey0, ey1 = node[j]
            out = []
            if axis == 0:
                m = (ex0 + ex1) / 2
                for lo, hi in ((ex0, m), (m, ex1)):
                    nn = list(node); nn[j] = (T, sg, ci, lo, hi, ey0, ey1); out.append(nn)
            else:
                m = (ey0 + ey1) / 2
                for lo, hi in ((ey0, m), (m, ey1)):
                    nn = list(node); nn[j] = (T, sg, ci, ex0, ex1, lo, hi); out.append(nn)
            return out
        return None
    def run(self, root, maxnodes):
        stack = [root]
        while stack:
            nd = stack.pop(); self.nodes += 1
            if self.nodes > maxnodes:
                self.leaves.append(nd); continue
            if self.refute(nd):
                continue
            ch = self.split(nd)
            if ch is None:
                self.leaves.append(nd)
            else:
                stack.extend(ch)

def R_of(T):
    """upper bound R >= r(t) w(t) for all t in T (r, w increasing in t on [0,45])."""
    w1 = T.w1
    return (s * w1 - 1) * w1 / 2

def roots(tilts):
    """all discrete cases with kappa_1=(d,d), sigma_1=+1 (symmetry), bijection of the others."""
    out = []
    for perm in itertools.permutations([1, 2, 3]):
        for sgs in itertools.product((1, -1), repeat=3):
            node = []
            ok = True
            for j, T in enumerate(tilts):
                R = R_of(T)
                if R < 0:
                    ok = False; break
                ci = 0 if j == 0 else perm[j - 1]
                sg = 1 if j == 0 else sgs[j - 1]
                node.append((T, sg, ci, -R, R, -R, R))
            if ok:
                out.append(node)
    return out

def node_json(nd):
    return [[str(T.tau0), str(T.tau1), sg, ci, str(a), str(b), str(c), str(e)] for (T, sg, ci, a, b, c, e) in nd]

if __name__ == '__main__':
    degs = [tuple(Fr(x) for x in p.split(':')) for p in sys.argv[1].split(',')]
    minexp = int(sys.argv[2]); out = sys.argv[3]
    maxnodes = int(sys.argv[4]) if len(sys.argv) > 4 else 10 ** 7
    tmin = Fr(sys.argv[5]) if len(sys.argv) > 5 else None
    tl = []
    for a, b in degs:
        assert b <= 12
        lo, _ = tan_half_bounds(a); _, hi = tan_half_bounds(b)
        tl.append(Tilt(lo, hi))
    t0 = time.time()
    C = Cert(tl, minexp, tmin)
    rs = roots(tl)
    if not rs:
        print('P3CERT', sys.argv[1], 'ALL ROOTS EMPTY (R < 0) PASS'); sys.exit(0)
    CYCLE = [0, 1, 3, 2]
    for r in rs:
        C.order = sorted(range(4), key=lambda j: CYCLE.index(r[j][2]))
        C.run(r, maxnodes)
    status = 'PASS' if not C.leaves else 'OPEN'
    json.dump({'box': sys.argv[1], 'minexp': minexp, 'nodes': C.nodes, 'refuted': C.refuted,
               'leaves': [node_json(l) for l in C.leaves[:2000]], 'n_leaves': len(C.leaves)}, open(out, 'w'))
    print('P3CERT', sys.argv[1], status, 'nodes', C.nodes, 'refuted', C.refuted, 'leaves', len(C.leaves),
          'time %.1f' % (time.time() - t0))
