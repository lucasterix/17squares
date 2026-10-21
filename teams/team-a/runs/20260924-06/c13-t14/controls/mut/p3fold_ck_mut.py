"""p3fold_ck.py -- p3fold.py with CHECKPOINTING (identical mathematics; the only change is that a
search that exceeds its time budget PF_BUDGET (seconds) stops and records the paths of the unexplored
subtrees left on its depth-first stack; every other node of the subtree was refuted).  Used for the
T17 ledger.  Original header of p3fold.py follows.

p3fold.py -- exact certificate for the pointwise probe budget P3 TOGETHER WITH the fold constraints
FOLD-col / FOLD-row and distinct gap-cross sites, on the pinned domain (C13_RESIDUAL2.txt Section 5,
Theorem PF-CERT).  Own code; standard library only.  Every accepted refutation is verified in exact
rational arithmetic (fractions.Fraction); floating point only proposes WHICH phases/cells to verify.
Never run with python -O (assertions are part of the checks).

Setting (proved in the text, Lemma PIN and its container corollary; every tilt <= 12 deg):
  T_j = closed unit square, rank-labelled unsigned tilt t_j, sign sigma_j, centre
        c_j = kappa_j + (s/2, s/2) + e_j + (i_j s, l_j s),
  kappa_j a bijection onto the corners of cl(I^2), e_j in F_{t_j}, site (i_j, l_j) in {0,1,2}^2, sites
  pairwise distinct.  The CANONICAL square T_j^0 := T_j - (i_j s, l_j s) has centre kappa_j+(s/2,s/2)+e_j.
  A point (a + M s, b + N s) in int T_j^0 means the probe (a + (M+i_j) s, b + (N+l_j) s) lies in int T_j:
  it occupies cell (M + i_j, N + l_j).
Constraints used (all proved in the text for every element of R2M, in particular every R-C packing):
  P3      : at generic (a,b) in I^2 the four squares contain at most 3 points of (a,b) + sZ^2;
  FOLD-col: at generic a, sum_k max_b #{probe cells in column k at (a,b)} <= 3 (b over generic phases);
  FOLD-row: at generic b, sum_l max_a #{probe cells in row l at (a,b)} <= 3;
  SITES   : the four sites are pairwise distinct.
An OPTION of slot j is (tilt tau-interval, sign, corner, e-box E).  Exact lower bounds valid for EVERY
configuration of an option (Lemma K2 inner rectangle K; the free-set reach test of p3cert2):
  - a lattice point in the open rectangle int K lies in int T_j^0 (attributed: its (M,N) is known);
  - LB-REACH (P3 only; unattributed): >= 1 point when the phase is outside every possible free square.
A NODE (four options + surviving x-site tuples XS + surviving y-site tuples YS) is REFUTED when
  (i) an option is invalid (p3cert2: e-box misses the square containing F_t, or kappa in int K + sZ^2), or
  (ii) the rank order is violated (non-symmetric boxes), or
  (iii) P3 fails at a sample phase (exact lower bounds sum >= 4), or
  (iv) XS or YS becomes empty, or no pair (xt in XS, yt in YS) has pairwise distinct sites.
An x-tuple xt is removed from XS when at some sample a and sample phases b_k (one per column k) the exact
attributed lower bounds give sum_k count_k(a, b_k) >= 4 (FOLD-col).  Soundness of removal inside a
subtree: the removal statement holds for every configuration of the parent's options, a superset of the
child's.  Soundness of samples that may be non-generic: all used memberships are in open sets and depend
continuously on the phases, so they persist at nearby generic phases (a' near a, b'_k near b_k).
usage: python3 p3fold.py A1:B1,..,A4:B4 MINEXP OUT.json [MAXNODES] [TMIN|-] [v] [ROOTLIST]
(ROOTLIST restricts to some root indices: then the run is PARTIAL and the status line says so.)
"""
from fractions import Fraction as Fr
import math, sys, json, time, itertools
from c13r2_kernel import V, s, d, h, Tilt, tan_half_bounds, inner_rect, in_open_rect
import pf_fast
from p3cert2 import (CORNERS, CYCLE, QS, PHASES, PHASES_F, tilt_data, box_meets_tilted,
                     box_meets_tilted_f, lattice_count, lattice_count_f)

NQ = len(QS)
sf = float(s)

def tan_half_bounds_fast(deg, den=2 ** 40):
    """rationals lo <= tan(deg*pi/360) <= hi (as c13r2_kernel.tan_half_bounds, but the half angle is first
    rounded outward to a multiple of 2^-64, which keeps the Taylor fractions small; tan is increasing, so
    evaluating the lower bound at a smaller angle and the upper bound at a larger one stays valid)."""
    from c13r2_kernel import PI_LO, PI_HI, _sin_cos_bounds
    deg = Fr(deg); assert 0 < deg <= 90
    q = 2 ** 64
    xlo = Fr(math.floor(deg * PI_LO / 360 * q), q); xhi = Fr(math.ceil(deg * PI_HI / 360 * q), q)
    s1, _, _, c1 = _sin_cos_bounds(xlo, 14)
    _, s2, c2, _ = _sin_cos_bounds(xhi, 14)
    lo = s1 / c1; hi = s2 / c2
    return Fr(math.floor(lo * den), den), Fr(math.ceil(hi * den), den)
ALLX = tuple(itertools.product(range(-1, 4), repeat=4))

def cells_f(Rf, a, b):
    """float proposal of the points (M,N) of the lattice (a,b)+sZ^2 inside the open rectangle (margin)."""
    cx, cy, n1x, n1y, n2x, n2y, e1, e2 = Rf
    ex = e1 * abs(n1x) + e2 * abs(n2x); ey = e1 * abs(n1y) + e2 * abs(n2y)
    out = []
    for m in range(math.ceil((cx - ex - a) / sf), math.floor((cx + ex - a) / sf) + 1):
        px = a + m * sf - cx
        for n in range(math.ceil((cy - ey - b) / sf), math.floor((cy + ey - b) / sf) + 1):
            py = b + n * sf - cy
            if abs(n1x * px + n1y * py) < e1 - 1e-11 and abs(n2x * px + n2y * py) < e2 - 1e-11:
                out.append((m, n))
    return out

class Opt:
    __slots__ = ('T', 'sg', 'ci', 'E', 'R', 'Rf', 'G', 'Gf', 'valid', 'vec', 'exact', 'cm', 'rm', 'cells',
                 'xa', 'ya', 'sides', 'sf', 'ex', 'td', 'p3m', 'hmc', 'hmr')
    def __init__(self, T, sg, ci, E):
        self.T = T; self.sg = sg; self.ci = ci; self.E = E
        ex0, ex1, ey0, ey1 = E
        kx, ky = CORNERS[ci]
        self.R = inner_rect(T, sg, kx + s / 2 + ex0, kx + s / 2 + ex1, ky + s / 2 + ey0, ky + s / 2 + ey1)
        cph, sph, TD, rmax, rho = tilt_data(T)
        self.td = (cph, sph, TD, rmax, rho); self.p3m = None
        n1 = (cph, sg * sph); n2 = (-sg * sph, cph)
        self.G = (n1, n2, rho)
        self.Gf = ((float(n1[0]), float(n1[1])), (float(n2[0]), float(n2[1])), float(rho))
        self.valid = box_meets_tilted(ex0, ex1, ey0, ey1, n1, n2, rho)
        if self.valid and self.R is not None and lattice_count(self.R, kx, ky) > 0:
            self.valid = False
        self.Rf = None
        if self.R is not None:
            cx, cy, m1, m2, e1, e2 = self.R
            self.Rf = (float(cx), float(cy), float(m1[0]), float(m1[1]), float(m2[0]), float(m2[1]),
                       float(e1), float(e2))
        self.vec = None; self.exact = {}; self.cm = None; self.rm = None; self.cells = None
        self.xa = self.sites(kx, ex0, ex1); self.ya = self.sites(ky, ey0, ey1)
        self.sides = None; self.ex = {}
        self.sf = (float(cph), float(sg * sph), float(-sg * sph), float(cph), float(TD), float(rmax),
                   float(kx + (ex0 + ex1) / 2), float(ky + (ey0 + ey1) / 2), float((ex1 - ex0) / 2),
                   float((ey1 - ey0) / 2))
    def sites(self, kap, e0, e1):
        """site indices i allowed along one axis (container; exact).  If g(w1) = w1 (2 - s w1) - s > 0
        then g > 0 on [1, w1] (concave, g(1) = 2 - 2s > 0) and the container corollary gives {0,1,2}.
        Otherwise the necessary conditions kap+s/2+e1+is >= w0/2 and kap+s/2+e0+is <= V - w0/2
        (every tilt t of the option has w(t) >= w0) are tested for i in -1..3 (other i are impossible:
        |e| <= R < s/2)."""
        w0 = self.T.w0; w1 = self.T.w1
        if w1 * (2 - s * w1) > s:
            return (0, 1, 2)
        return tuple(i for i in range(-1, 4)
                     if kap + s / 2 + e1 + i * s >= w0 / 2 and kap + s / 2 + e0 + i * s <= V - w0 / 2)
    # ---- P3 (as p3cert2) ----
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
    def build_fast(self):
        """float proposals (pf_fast.py): p3m[ia] = (count>=1 mask, count>=2 mask) over ib; cm, rm."""
        if self.p3m is None:
            pf_fast.build(self, *self.td)
    # ---- attributed cells (FOLD), old per-phase version (kept for cross-checks; not used) ----
    def build_masks(self):
        """cm[ia][M] = (mask1, mask2): bit ib set in mask1 (mask2) when >= 1 (>= 2) float-proposed points
        of column M lie in int K at phase (a_ia, b_ib); rm[ib][N] likewise over ia."""
        if self.cm is not None:
            return
        self.cm = [dict() for _ in range(NQ)]; self.rm = [dict() for _ in range(NQ)]
        self.cells = {}
        for ia in range(NQ):
            for ib in range(NQ):
                idx = ia * NQ + ib
                a, b = PHASES_F[idx]
                cl = cells_f(self.Rf, a, b) if self.Rf is not None else []
                sd = self.side_f(a, b) if self.sf[5] > 0 else []
                if not cl and not sd:
                    continue
                self.cells[idx] = cl
                colc = {}; rowc = {}
                for (m, n) in cl:
                    colc[m] = colc.get(m, 0) + 1; rowc[n] = rowc.get(n, 0) + 1
                for kind, m in sd:
                    if kind == 'c':
                        colc[m] = max(colc.get(m, 0), 1)
                    else:
                        rowc[m] = max(rowc.get(m, 0), 1)
                for m, c in colc.items():
                    m1, m2 = self.cm[ia].get(m, (0, 0))
                    self.cm[ia][m] = (m1 | (1 << ib), m2 | ((1 << ib) if c >= 2 else 0))
                for n, c in rowc.items():
                    m1, m2 = self.rm[ib].get(n, (0, 0))
                    self.rm[ib][n] = (m1 | (1 << ia), m2 | ((1 << ia) if c >= 2 else 0))
    # ---- side attribution (Lemma SIDE): the column / row of a probe known without knowing the point ----
    def side_f(self, a, b):
        n1x, n1y, n2x, n2y, TD, rmax, px, py, rx, ry = self.sf
        qx = px - a; qy = py - b
        A1 = qx * n1x + qy * n1y; r1 = rx * abs(n1x) + ry * abs(n1y)
        A2 = qx * n2x + qy * n2y; r2 = rx * abs(n2x) + ry * abs(n2y)
        thr = rmax * (1 + TD * TD / 2) + 1e-9
        out = []
        if A1 - r1 - TD * (abs(A2) + r2) > thr: out.append(('c', 1))
        if -A1 - r1 - TD * (abs(A2) + r2) > thr: out.append(('c', 0))
        if A2 - r2 - TD * (abs(A1) + r1) > thr: out.append(('r', 1))
        if -A2 - r2 - TD * (abs(A1) + r1) > thr: out.append(('r', 0))
        return out
    def side_exact(self, idx, kind, m):
        key = (idx, kind, m)
        r = self.ex.get(key)
        if r is None:
            a, b = PHASES[idx]
            cph, sph, TD, rmax, rho = tilt_data(self.T)
            n1 = (cph, self.sg * sph); n2 = (-self.sg * sph, cph)
            kx, ky = CORNERS[self.ci]; ex0, ex1, ey0, ey1 = self.E
            qx = kx + (ex0 + ex1) / 2 - a; qy = ky + (ey0 + ey1) / 2 - b
            rx = (ex1 - ex0) / 2; ry = (ey1 - ey0) / 2
            A1 = qx * n1[0] + qy * n1[1]; r1 = rx * abs(n1[0]) + ry * abs(n1[1])
            A2 = qx * n2[0] + qy * n2[1]; r2 = rx * abs(n2[0]) + ry * abs(n2[1])
            thr = rmax * (1 + TD * TD / 2)
            if kind == 'c':
                P, Q, rP, rQ = (A1 if m == 1 else -A1), A2, r1, r2
            else:
                P, Q, rP, rQ = (A2 if m == 1 else -A2), A1, r2, r1
            r = rmax > 0 and P - rP - TD * (abs(Q) + rQ) > thr
            self.ex[key] = r
        return r
    def exact_count(self, idx, axis, m):
        key = ('n', idx, axis, m)
        r = self.ex.get(key)
        if r is None:
            r = self.ex[key] = self._exact_count(idx, axis, m)
        return r
    def _exact_count(self, idx, axis, m):
        """exact lower bound for the number of points of T_j^0 in canonical column (axis 0) / row (axis 1)
        m at phase idx: max(#points in int K in that column, 1 if the side attribution holds)."""
        c = sum(1 for q in range(-1, 3)
                if self.verify_cell(idx, *((m, q) if axis == 0 else (q, m))))
        if c == 0 and self.side_exact(idx, 'c' if axis == 0 else 'r', m):
            c = 1
        return c
    def hm_exact(self, axis, iu, m, v1, v2):
        """Lemma HM witness, exact: on line iu (a-index if axis 0, b-index if axis 1) the canonical points
        with index 1 at sample v1 and index 0 at sample v2 > v1 in the same column (row) m lie in int K."""
        if not v1 < v2:
            return False
        if axis == 0:
            return self.verify_cell(iu * NQ + v1, m, 1) and self.verify_cell(iu * NQ + v2, m, 0)
        return self.verify_cell(v1 * NQ + iu, 1, m) and self.verify_cell(v2 * NQ + iu, 0, m)
    def verify_cell(self, idx, m, n):
        a, b = PHASES[idx]
        return self.R is not None and in_open_rect(self.R, a + m * s, b + n * s)
    def split_e(self, axis):
        ex0, ex1, ey0, ey1 = self.E
        if axis == 0:
            m = (ex0 + ex1) / 2
            return [Opt(self.T, self.sg, self.ci, (ex0, m, ey0, ey1)), Opt(self.T, self.sg, self.ci, (m, ex1, ey0, ey1))]
        m = (ey0 + ey1) / 2
        return [Opt(self.T, self.sg, self.ci, (ex0, ex1, ey0, m)), Opt(self.T, self.sg, self.ci, (ex0, ex1, m, ey1))]
    def split_t(self):
        return [Opt(Th, self.sg, self.ci, self.E) for Th in self.T.split()]

def _count_max(contrib):
    """contrib: list of (mask1, mask2); returns (max over bits of sum of counts, argmax bit)."""
    if not contrib:
        return 0, None
    allb = 0
    for m1, _ in contrib:
        allb |= m1
    best = 0; arg = None
    while allb:
        low = allb & -allb
        c = 0
        for m1, m2 in contrib:
            if m1 & low:
                c += 2 if m2 & low else 1
        if c > best:
            best = c; arg = low.bit_length() - 1
        allb ^= low
    return best, arg

def fold_refutes(node, t, axis):
    """True if the site tuple t (x-indices if axis 0, y-indices if axis 1) is refuted by FOLD along the
    given axis at some sample phase, with exact verification of every counted membership.  Also True
    if some option certainly contains a lattice point whose actual column (row) index M + t[j] lies
    outside 0..3: that point would lie outside (0,V)^2 although int T_j is inside it."""
    for j, o in enumerate(node):
        for ia in range(NQ):
            for m, (m1, _) in (o.cm if axis == 0 else o.rm)[ia].items():
                if 0 <= m + t[j] <= 3 or not m1:
                    continue
                ib = (m1 & -m1).bit_length() - 1
                idx = ia * NQ + ib if axis == 0 else ib * NQ + ia
                if o.exact_count(idx, axis, m) >= 1:
                    return True
    for ia in range(NQ):
        # cheap upper bound of the proposed total: skip lines that cannot reach 4
        ub = 0
        for j, o in enumerate(node):
            dct = (o.cm if axis == 0 else o.rm)[ia]; hmd = (o.hmc if axis == 0 else o.hmr)[ia]
            for m, (m1, m2) in dct.items():
                if 0 <= m + t[j] <= 3:
                    ub += 2 if (m2 or m in hmd) else 1
        if ub < 5:
            continue
        tot = 0; wit = []
        for k in range(4):
            contrib = []; who = []; hmw = None
            for j, o in enumerate(node):
                mm = (o.cm if axis == 0 else o.rm)[ia].get(k - t[j])
                if mm is not None:
                    contrib.append(mm); who.append(j)
                w = (o.hmc if axis == 0 else o.hmr)[ia].get(k - t[j])
                if w is not None and hmw is None:
                    hmw = (j, w)
            c, arg = _count_max(contrib)
            need = max(c, 2 if hmw is not None else 0)
            if need:
                tot += need; wit.append((k, arg, who, hmw))
        if tot >= 5:
            # exact verification: recount at the witness phases with exact memberships only; a hole-motion
            # witness (two exactly verified points of one square, index 1 then index 0) counts 2
            etot = 0
            for k, ib, who, hmw in wit:
                ec = 0
                if ib is not None:
                    idx = ia * NQ + ib if axis == 0 else ib * NQ + ia
                    for j in who:
                        ec += node[j].exact_count(idx, axis, k - t[j])
                if hmw is not None and ec < 2 and node[hmw[0]].hm_exact(axis, ia, k - t[hmw[0]], *hmw[1]):
                    ec = 2
                etot += ec
            if etot >= 5:
                return True
    return False

def sites_ok(XS, YS):
    for xt in XS:
        for yt in YS:
            if len(set(zip(xt, yt))) == 4:
                return True
    return False

class Cert:
    def __init__(self, minexp, tmin, adaptive=False, tw=Fr(1)):
        self.minw = Fr(1, 2 ** minexp); self.tmin = tmin; self.adaptive = adaptive; self.tw = tw
        self.ranked = True
        self.nodes = 0; self.leaves = []; self.stat = {'invalid': 0, 'p3': 0, 'fold': 0, 'order': 0}
        self.deadline = None; self.checkpoint = []
    def refute(self, node, XS, YS):
        if self.ranked:
            for i in range(3):
                if node[i].T.tau1 < node[i + 1].T.tau0:
                    self.stat['order'] += 1; return True, XS, YS
        for o in node:
            if not o.valid:
                self.stat['invalid'] += 1; return True, XS, YS
        for o in node:
            o.build_fast()
        for ia in range(NQ):
            b0 = b1 = b2 = 0                      # bit-sliced counter of the proposed P3 counts
            for o in node:
                for x in o.p3m[ia]:
                    c0 = b0 & x; b0 ^= x; c1 = b1 & c0; b1 ^= c0; b2 |= c1
            cand = b2 & (b0 | b1)
            while cand:
                low = cand & -cand; ib = low.bit_length() - 1; cand ^= low
                idx = ia * NQ + ib
                if sum(o.lb(idx) for o in node) >= 5:
                    self.stat['p3'] += 1; return True, XS, YS
        XS = tuple(xt for xt in XS if all(xt[j] in node[j].xa for j in range(4)))
        YS = tuple(yt for yt in YS if all(yt[j] in node[j].ya for j in range(4)))
        XS = tuple(xt for xt in XS if not fold_refutes(node, xt, 0))
        YS = tuple(yt for yt in YS if not fold_refutes(node, yt, 1)) if XS else YS
        if not XS or not YS or not sites_ok(XS, YS):
            self.stat['fold'] += 1; return True, XS, YS
        return False, XS, YS
    def split(self, node, order):
        if self.adaptive:
            return self.split_adaptive(node)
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
    def split_adaptive(self, node):
        """split the coordinate with the largest uncertainty: half e-width, or (weighted) the growth of
        the free-square bound caused by the tilt interval (rho - r_min).  Any split rule is sound."""
        best = None
        for j, o in enumerate(node):
            ex0, ex1, ey0, ey1 = o.E
            if max(ex1 - ex0, ey1 - ey0) > self.minw:
                es = max(ex1 - ex0, ey1 - ey0) / 2
                if best is None or es > best[0]:
                    best = (es, j, 'e', 0 if ex1 - ex0 >= ey1 - ey0 else 1)
            if self.tmin is not None and o.T.tau1 - o.T.tau0 > self.tmin:
                rmin = (s * o.T.w0 - 1) / 2
                ts = (tilt_data(o.T)[4] - max(rmin, Fr(0))) * self.tw
                if best is None or ts > best[0]:
                    best = (ts, j, 't', None)
        if best is None:
            return None
        _, j, kind, axis = best
        if kind == 'e':
            return [node[:j] + [o] + node[j + 1:] for o in node[j].split_e(axis)]
        return [node[:j] + [o] + node[j + 1:] for o in node[j].split_t()]
    def descend(self, root, order, path):
        """follow the deterministic split tree from the root along the child indices in path.  Returns
        (node, XS, YS), or 'REFUTED' if a node on the way is refuted (the whole subtree is then closed),
        or 'LEAF' if a node on the way cannot be split (failure)."""
        nd, XS, YS = root, ALLX, ALLX
        for c in path:
            self.nodes += 1
            ok, XS, YS = self.refute(nd, XS, YS)
            if ok:
                return 'REFUTED'
            ch = self.split(nd, order)
            if ch is None:
                return 'LEAF'
            nd = ch[c]
        return nd, XS, YS
    def frontier(self, root, order, depth, prefix=()):
        """paths (tuples of child indices, starting with prefix) of the unrefuted nodes at depth
        len(prefix) + depth below the node reached along prefix; nodes refuted above that depth need no
        shard; an unsplittable node above that depth is returned as a leaf."""
        out = []; leaves = []
        res = self.descend(root, order, list(prefix))
        if res == 'REFUTED':
            return [], []
        if res == 'LEAF':
            return [], [tuple(prefix)]
        stack = [(tuple(prefix), res[0], res[1], res[2])]
        depth += len(prefix)
        while stack:
            path, nd, XS, YS = stack.pop()
            if len(path) == depth:
                out.append(path); continue
            self.nodes += 1
            ok, XS, YS = self.refute(nd, XS, YS)
            if ok:
                continue
            ch = self.split(nd, order)
            if ch is None:
                leaves.append(path); continue
            for i, c in enumerate(ch):
                stack.append((path + (i,), c, XS, YS))
        return sorted(out), leaves
    def run(self, root, order, maxnodes, XS0=ALLX, YS0=ALLX, path0=()):
        stack = [(root, XS0, YS0, tuple(path0))]
        while stack:
            if self.deadline is not None and (self.nodes & 63) == 0 and time.time() > self.deadline:
                self.checkpoint.extend(list(p) for (_, _, _, p) in stack)
                return
            nd, XS, YS, P = stack.pop(); self.nodes += 1
            if self.nodes > maxnodes:
                self.leaves.append((nd, XS, YS)); continue
            ok, XS, YS = self.refute(nd, XS, YS)
            if ok:
                continue
            ch = self.split(nd, order)
            if ch is None:
                self.leaves.append((nd, XS, YS))
            else:
                stack.extend((c, XS, YS, P + (i,)) for i, c in enumerate(ch))

def roots(tl):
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
                node.append(Opt(T, sg, ci, (-R, R, -R, R)))
            out.append(node)
    return out

def node_json(nd, XS, YS):
    return {'opts': [[str(o.T.tau0), str(o.T.tau1), o.sg, o.ci] + [str(x) for x in o.E] for o in nd],
            'nx': len(XS), 'ny': len(YS)}

if __name__ == '__main__':
    degs = [tuple(Fr(x) for x in p.split(':')) for p in sys.argv[1].split(',')]
    minexp = int(sys.argv[2]); out = sys.argv[3]
    maxnodes = int(sys.argv[4]) if len(sys.argv) > 4 else 10 ** 8
    tmin = Fr(sys.argv[5]) if len(sys.argv) > 5 and sys.argv[5] != '-' else None
    verbose = len(sys.argv) > 6
    tl = []
    for a, b in degs:
        assert 0 < a <= b <= 17          # Lemma PIN' (C13_RESIDUAL2.txt; pin_check.py) needs tilts <= 17 deg
        lo, _ = tan_half_bounds_fast(a); _, hi = tan_half_bounds_fast(b)
        tl.append(Tilt(lo, hi))
    t0 = time.time()
    import os
    C = Cert(minexp, tmin, adaptive=os.environ.get('PF_ADAPTIVE') == '1', tw=Fr(os.environ.get('PF_TW', '1')))
    if os.environ.get('PF_BUDGET'):
        C.deadline = time.time() + float(os.environ['PF_BUDGET'])
    C.ranked = not all(T.tau0 == tl[0].tau0 and T.tau1 == tl[0].tau1 for T in tl)
    only = [int(x) for x in sys.argv[7].split(',')] if len(sys.argv) > 7 else None
    mode = sys.argv[8] if len(sys.argv) > 8 else '-'
    extra = {}
    for ri, r in enumerate(roots(tl)):
        if only is not None and ri not in only:
            continue
        order = sorted(range(4), key=lambda j: CYCLE.index(r[j].ci))
        n0 = C.nodes; l0 = len(C.leaves)
        if mode.startswith('F'):                       # frontier listing (bookkeeping for sharding)
            dd, _, pre = mode[1:].partition('@')
            prefix = tuple(int(x) for x in pre.split('.')) if pre else ()
            fr, lv = C.frontier(r, order, int(dd), prefix)
            extra = {'frontier_depth': int(dd), 'frontier_prefix': list(prefix),
                     'frontier': [list(p) for p in fr], 'leaf_paths': [list(p) for p in lv]}
            C.leaves.extend('frontier-leaf %s' % (list(p),) for p in lv)
        elif mode != '-':                               # subtree shard along a path
            path = [int(x) for x in mode.split('.')]
            res = C.descend(r, order, path)
            extra = {'path': path, 'descend': res if isinstance(res, str) else 'ok'}
            if res == 'LEAF':
                C.leaves.append('path-leaf')
            elif res != 'REFUTED':
                C.run(res[0], order, maxnodes, res[1], res[2], path)
        else:
            C.run(r, order, maxnodes)
        if verbose:
            print('root', ri, [(o.ci, o.sg) for o in r], 'nodes', C.nodes - n0, 'leaves', len(C.leaves) - l0,
                  '%.1f' % (time.time() - t0), flush=True)
    status = ('PASS' if not C.leaves else 'OPEN') + ('' if only is None else '-PARTIAL-ROOTS-%s' % sys.argv[7])
    if mode.startswith('F'):
        status = ('FRONTIER-OK' if not C.leaves else 'FRONTIER-LEAVES') + '-ROOTS-%s' % sys.argv[7]
    elif C.checkpoint and not C.leaves:
        status = 'CHECKPOINT-ROOTS-%s' % sys.argv[7]
    import hashlib, os
    here = os.path.dirname(os.path.abspath(__file__))
    sha = {f: hashlib.sha256(open(os.path.join(here, f), 'rb').read()).hexdigest()
           for f in ('p3fold_ck_mut.py', 'p3cert2.py', 'c13r2_kernel.py', 'pf_fast.py')}
    json.dump({'box': sys.argv[1], 'roots': 'all' if only is None else only, 'n_roots_total': len(roots(tl)),
               'sha256': sha, 'status': status,
               'minexp': minexp, 'tmin': str(tmin), 'adaptive': C.adaptive, 'tw': str(C.tw), 'nodes': C.nodes, 'stat': C.stat,
               'n_leaves': len(C.leaves), 'mode': mode, **extra, 'checkpoint': C.checkpoint,
               'leaves': [l if isinstance(l, str) else node_json(*l) for l in C.leaves[:300]]}, open(out, 'w'))
    print('P3FOLD', sys.argv[1], status, 'nodes', C.nodes, 'stat', C.stat, 'leaves', len(C.leaves),
          'time %.1f' % (time.time() - t0), flush=True)
