"""p3cert2.py -- exact certificate for the pointwise probe budget P3 on the pinned domain
(C13_RESIDUAL2.txt Section 5, Theorem P3-CERT).  Own code; standard library.  Every accepted refutation is
verified in exact rational arithmetic (fractions.Fraction); floating point only chooses WHICH phase to
verify.  Never run with python -O.

Setting (proved in the text): four squares, slot j has rank-labelled tilt interval, sign sigma_j, corner
kappa_j (a bijection onto the corners of cl(I^2); WLOG kappa_1 = (d,d), sigma_1 = +1), and offset e_j with
c_j = kappa_j + (s/2,s/2) + e_j mod sZ^2 and e_j in F_{t_j} (Lemma PIN).  For a phase zeta in I^2 let
N_j(zeta) = #((zeta + sZ^2) cap int T_j).  P3: sum_j N_j <= 3 at generic phases.

An OPTION of slot j is (tilt tau-interval, sign, corner, e-box E).  Valid lower bounds for all
configurations in an option, at a phase zeta (exact):
  LB-INNER: number of lattice points of zeta+sZ^2 in the open inner rectangle int K (Lemma K2);
  LB-REACH: 1 if (zeta - kappa - E) is disjoint from the tilted square G = R_{sigma phi}[-rho,rho]^2,
            rho = r_max (1+TD); because Free_j = kappa + e + F_t (Lemma FREE), F_t subset G (Lemma K2's
            rotation bound with the roles of t and phi exchanged), so zeta in Free_j would need
            (zeta - kappa - e) in G for some e in E.
An option is INVALID (no configuration) if E cap G is empty (then e notin F_t), or if int K contains a
point of kappa + sZ^2 (then kappa notin Free_j).  A node (four options) is REFUTED at a phase zeta if the
sum of the exact lower bounds is >= 4 (the counts are >= these bounds on a neighbourhood of zeta, which
contains generic phases; P3 fails there).
usage: python3 p3cert2.py A1:B1,..,A4:B4 MINEXP OUT.json [MAXNODES] [TMIN]
"""
from fractions import Fraction as Fr
import math, sys, json, time, itertools
from c13r2_kernel import V, s, d, h, gamma, Tilt, tan_half_bounds, inner_rect, rot

CORNERS = [(d, d), (d, s), (s, d), (s, s)]
CYCLE = [0, 1, 3, 2]
sf = float(s); df = float(d); hf = float(h)
QS = sorted(set([Fr(1, 512), Fr(1, 128), Fr(1, 64), Fr(1, 32)] + [Fr(2 * i + 1, 40) for i in range(20)] +
                [1 - Fr(1, 512), 1 - Fr(1, 128), 1 - Fr(1, 64), 1 - Fr(1, 32)]))
PHASES = [(d + h * q1, d + h * q2) for q1 in QS for q2 in QS]
PHASES_F = [(float(a), float(b)) for a, b in PHASES]

def tilt_data(T):
    """reference rotation (exact), TD, r_max, rho = r_max (1+TD)."""
    taum = (T.tau0 + T.tau1) / 2
    cph, sph = rot(taum)
    tph = 2 * taum / (1 - taum * taum)
    ta = 2 * T.tau0 / (1 - T.tau0 * T.tau0)
    tb = 2 * T.tau1 / (1 - T.tau1 * T.tau1)
    TD = max((tb - tph) / (1 + tb * tph), (tph - ta) / (1 + ta * tph))
    rmax = (s * T.w1 - 1) / 2
    return cph, sph, TD, rmax, rmax * (1 + TD)

def box_meets_tilted(bx0, bx1, by0, by1, n1, n2, rho):
    """closed axis box vs closed tilted square {|p.n1|<=rho, |p.n2|<=rho} (exact SAT; True = intersect)."""
    if rho < 0:
        return False
    ext = rho * (abs(n1[0]) + abs(n2[0]))
    if bx0 > ext or bx1 < -ext:
        return False
    ext = rho * (abs(n1[1]) + abs(n2[1]))
    if by0 > ext or by1 < -ext:
        return False
    cx = (bx0 + bx1) / 2; cy = (by0 + by1) / 2; hx = (bx1 - bx0) / 2; hy = (by1 - by0) / 2
    for n in (n1, n2):
        c = cx * n[0] + cy * n[1]
        e = hx * abs(n[0]) + hy * abs(n[1])
        if abs(c) > rho + e:
            return False
    return True

def box_meets_tilted_f(bx0, bx1, by0, by1, n1, n2, rho):
    if rho < 0:
        return False
    ext = rho * (abs(n1[0]) + abs(n2[0]))
    if bx0 > ext or bx1 < -ext:
        return False
    ext = rho * (abs(n1[1]) + abs(n2[1]))
    if by0 > ext or by1 < -ext:
        return False
    cx = (bx0 + bx1) / 2; cy = (by0 + by1) / 2; hx = (bx1 - bx0) / 2; hy = (by1 - by0) / 2
    for n in (n1, n2):
        c = cx * n[0] + cy * n[1]
        e = hx * abs(n[0]) + hy * abs(n[1])
        if abs(c) > rho + e:
            return False
    return True

def lattice_count(R, a, b):
    cx, cy, n1, n2, e1, e2 = R
    ex = e1 * abs(n1[0]) + e2 * abs(n2[0]); ey = e1 * abs(n1[1]) + e2 * abs(n2[1])
    out = 0
    for m in range(math.ceil((cx - ex - a) / s), math.floor((cx + ex - a) / s) + 1):
        px = a + m * s - cx
        for n in range(math.ceil((cy - ey - b) / s), math.floor((cy + ey - b) / s) + 1):
            py = b + n * s - cy
            u = n1[0] * px + n1[1] * py
            if -e1 < u < e1:
                v = n2[0] * px + n2[1] * py
                if -e2 < v < e2:
                    out += 1
    return out

def lattice_count_f(Rf, a, b):
    cx, cy, n1x, n1y, n2x, n2y, e1, e2 = Rf
    ex = e1 * abs(n1x) + e2 * abs(n2x); ey = e1 * abs(n1y) + e2 * abs(n2y)
    out = 0
    for m in range(math.ceil((cx - ex - a) / sf), math.floor((cx + ex - a) / sf) + 1):
        px = a + m * sf - cx
        for n in range(math.ceil((cy - ey - b) / sf), math.floor((cy + ey - b) / sf) + 1):
            py = b + n * sf - cy
            if abs(n1x * px + n1y * py) < e1 and abs(n2x * px + n2y * py) < e2:
                out += 1
    return out

class Option:
    __slots__ = ('T', 'sg', 'ci', 'E', 'R', 'Rf', 'G', 'Gf', 'valid', 'vec', 'exact')
    def __init__(self, T, sg, ci, E):
        self.T = T; self.sg = sg; self.ci = ci; self.E = E
        ex0, ex1, ey0, ey1 = E
        kx, ky = CORNERS[ci]
        self.R = inner_rect(T, sg, kx + s / 2 + ex0, kx + s / 2 + ex1, ky + s / 2 + ey0, ky + s / 2 + ey1)
        cph, sph, TD, rmax, rho = tilt_data(T)
        n1 = (cph, sg * sph); n2 = (-sg * sph, cph)
        self.G = (n1, n2, rho)
        self.Gf = ((float(n1[0]), float(n1[1])), (float(n2[0]), float(n2[1])), float(rho))
        self.valid = box_meets_tilted(ex0, ex1, ey0, ey1, n1, n2, rho)
        if self.valid and self.R is not None and lattice_count(self.R, kx, ky) > 0:
            self.valid = False
        self.Rf = None
        if self.R is not None:
            cx, cy, m1, m2, e1, e2 = self.R
            self.Rf = (float(cx), float(cy), float(m1[0]), float(m1[1]), float(m2[0]), float(m2[1]), float(e1), float(e2))
        self.vec = None; self.exact = {}
    def fvec(self):
        if self.vec is None:
            kx, ky = CORNERS[self.ci]; kxf, kyf = float(kx), float(ky)
            ex0, ex1, ey0, ey1 = (float(x) for x in self.E)
            n1, n2, rho = self.Gf
            v = []
            for (a, b) in PHASES_F:
                c = lattice_count_f(self.Rf, a, b) if self.Rf is not None else 0
                if c == 0:
                    zx = a - kxf; zy = b - kyf
                    if not box_meets_tilted_f(zx - ex1, zx - ex0, zy - ey1, zy - ey0, n1, n2, rho * (1 + 1e-9)):
                        c = 1
                v.append(c)
            self.vec = v
        return self.vec
    def lb(self, idx):
        r = self.exact.get(idx)
        if r is None:
            a, b = PHASES[idx]
            c = lattice_count(self.R, a, b) if self.R is not None else 0
            if c == 0:
                kx, ky = CORNERS[self.ci]
                ex0, ex1, ey0, ey1 = self.E
                zx = a - kx; zy = b - ky
                n1, n2, rho = self.G
                if not box_meets_tilted(zx - ex1, zx - ex0, zy - ey1, zy - ey0, n1, n2, rho):
                    c = 1
            self.exact[idx] = r = c
        return r
    def split_e(self, axis):
        ex0, ex1, ey0, ey1 = self.E
        if axis == 0:
            m = (ex0 + ex1) / 2
            return [Option(self.T, self.sg, self.ci, (ex0, m, ey0, ey1)), Option(self.T, self.sg, self.ci, (m, ex1, ey0, ey1))]
        m = (ey0 + ey1) / 2
        return [Option(self.T, self.sg, self.ci, (ex0, ex1, ey0, m)), Option(self.T, self.sg, self.ci, (ex0, ex1, m, ey1))]
    def split_t(self):
        return [Option(Th, self.sg, self.ci, self.E) for Th in self.T.split()]

class Cert:
    def __init__(self, minexp, tmin, adaptive=False, tw=Fr(1)):
        self.minw = Fr(1, 2 ** minexp); self.tmin = tmin; self.adaptive = adaptive; self.tw = tw
        self.ranked = True
        self.nodes = 0; self.leaves = []; self.stat = {'invalid': 0, 'p3': 0}
    def refute(self, node):
        for i in range(3 if self.ranked else 0):
            if node[i].T.tau1 < node[i + 1].T.tau0:      # rank order t_i >= t_(i+1) impossible: vacuous
                self.stat['order'] = self.stat.get('order', 0) + 1; return True
        for o in node:
            if not o.valid:
                self.stat['invalid'] += 1; return True
        vs = [o.fvec() for o in node]
        S = [a + b + c + e for a, b, c, e in zip(*vs)]
        for idx, v in enumerate(S):
            if v >= 4:
                if sum(o.lb(idx) for o in node) >= 4:
                    self.stat['p3'] += 1; return True
        return False
    def slacks(self, o):
        T = o.T
        rmin = (s * T.w0 - 1) / 2
        rho = tilt_data(T)[4]
        ex0, ex1, ey0, ey1 = o.E
        return rho - max(rmin, Fr(0)), max(ex1 - ex0, ey1 - ey0) / 2
    def split(self, node, order):
        if self.adaptive:
            best = None
            for j in order:
                ts, es = self.slacks(node[j])
                cand = []
                if es * 2 > self.minw:
                    ex0, ex1, ey0, ey1 = node[j].E
                    cand.append((es, 'e', 0 if ex1 - ex0 >= ey1 - ey0 else 1))
                if self.tmin is not None and node[j].T.tau1 - node[j].T.tau0 > self.tmin:
                    cand.append((ts * self.tw, 't', None))
                for c in cand:
                    if best is None or c[0] > best[0]:
                        best = (c[0], j, c[1], c[2])
                if best is not None and best[1] == j:
                    break
            if best is None:
                return None
            _, j, kind, axis = best
            if kind == 'e':
                return [node[:j] + [o] + node[j + 1:] for o in node[j].split_e(axis)]
            return [node[:j] + [o] + node[j + 1:] for o in node[j].split_t()]
        best = None
        for j in order:
            ex0, ex1, ey0, ey1 = node[j].E
            for axis, wdt in ((0, ex1 - ex0), (1, ey1 - ey0)):
                if wdt > self.minw and (best is None or wdt > best[0]):
                    best = (wdt, j, axis)
            if best is not None:
                break
        if best is not None:
            _, j, axis = best
            return [node[:j] + [o] + node[j + 1:] for o in node[j].split_e(axis)]
        if self.tmin is not None:
            jt = max(range(4), key=lambda i: node[i].T.tau1 - node[i].T.tau0)
            if node[jt].T.tau1 - node[jt].T.tau0 > self.tmin:
                return [node[:jt] + [o] + node[jt + 1:] for o in node[jt].split_t()]
        return None
    def run(self, root, order, maxnodes):
        stack = [root]
        while stack:
            nd = stack.pop(); self.nodes += 1
            if self.nodes > maxnodes:
                self.leaves.append(nd); continue
            if self.refute(nd):
                continue
            ch = self.split(nd, order)
            if ch is None:
                self.leaves.append(nd)
            else:
                stack.extend(ch)

def roots(tl):
    """all discrete cases.  If all four tilt intervals are identical the labels are exchangeable, so the
    bijection may be fixed to j -> corner j (8 sign patterns remain after sigma_1 = +1)."""
    out = []
    same = all(T.tau0 == tl[0].tau0 and T.tau1 == tl[0].tau1 for T in tl)
    perms = [(1, 2, 3)] if same else list(itertools.permutations([1, 2, 3]))
    for perm in perms:
        for sgs in itertools.product((1, -1), repeat=3):
            node = []
            for j, T in enumerate(tl):
                rmax = (s * T.w1 - 1) / 2
                R = rmax * T.w1 if rmax > 0 else Fr(0)
                ci = 0 if j == 0 else perm[j - 1]
                sg = 1 if j == 0 else sgs[j - 1]
                node.append(Option(T, sg, ci, (-R, R, -R, R)))
            out.append(node)
    return out

def node_json(nd):
    return [[str(o.T.tau0), str(o.T.tau1), o.sg, o.ci] + [str(x) for x in o.E] for o in nd]

if __name__ == '__main__':
    degs = [tuple(Fr(x) for x in p.split(':')) for p in sys.argv[1].split(',')]
    minexp = int(sys.argv[2]); out = sys.argv[3]
    maxnodes = int(sys.argv[4]) if len(sys.argv) > 4 else 10 ** 8
    tmin = Fr(sys.argv[5]) if len(sys.argv) > 5 and sys.argv[5] != '-' else None
    tl = []
    for a, b in degs:
        assert 0 < a <= b <= 12
        lo, _ = tan_half_bounds(a); _, hi = tan_half_bounds(b)
        tl.append(Tilt(lo, hi))
    t0 = time.time()
    adaptive = len(sys.argv) > 7 and sys.argv[7] == 'adaptive'
    C = Cert(minexp, tmin, adaptive)
    verbose = len(sys.argv) > 6
    # symmetric box: labels exchangeable, bijection fixed, NO rank-order pruning (sound for all orders)
    C.ranked = not all(T.tau0 == tl[0].tau0 and T.tau1 == tl[0].tau1 for T in tl)
    for ri, r in enumerate(roots(tl)):
        order = sorted(range(4), key=lambda j: CYCLE.index(r[j].ci))
        n0 = C.nodes; l0 = len(C.leaves)
        C.run(r, order, maxnodes)
        if verbose:
            print('root', ri, [(o.ci, o.sg) for o in r], 'nodes', C.nodes - n0, 'leaves', len(C.leaves) - l0,
                  '%.1f' % (time.time() - t0), flush=True)
    status = 'PASS' if not C.leaves else 'OPEN'
    json.dump({'box': sys.argv[1], 'minexp': minexp, 'tmin': str(tmin), 'nodes': C.nodes, 'stat': C.stat,
               'n_leaves': len(C.leaves), 'leaves': [node_json(l) for l in C.leaves[:500]]}, open(out, 'w'))
    print('P3CERT2', sys.argv[1], status, 'nodes', C.nodes, 'stat', C.stat, 'leaves', len(C.leaves),
          'time %.1f' % (time.time() - t0), flush=True)
