"""xc_cert.py -- INDEPENDENT certifier written by the non-author auditor (xaudit-c13-residual-2) for the
statements T12-RC (P3 + FOLD-SUM/HM/SIDE + distinct sites + container on the pinned domain) and BOX-A
(P3 only).  It does NOT import the producer's code; it implements the auditor's own formulation:

  * tilt interval t = 2 atan(tau), tau in [tau0, tau1] (exact rational rotations); reference angle phi at
    the tau midpoint; SD = max |sin(t - phi)| and CM = min cos(t - phi) over the interval, both exact
    (sin/cos of differences of rational rotations);
  * CERTAIN-INSIDE test for a point p (auditor's Lemma X1, NOT the producer's inner rectangle K2):
      with q = p - m (m the midpoint of the centre box of the canonical square), A = q.n1(phi),
      B = q.n2(phi), rA/rB the supports of the centre box along n1/n2:
      p in int T for every configuration of the option if
      |A| + SD|B| < 1/2 - rA - SD rB   and   |B| + SD|A| < 1/2 - rB - SD rA;
  * FREE-SET exclusion (auditor's Lemma X2): F_t is contained in the octagon
      Oct = {|q.n1(phi)| <= rmax (1 + SD), |q.n2(phi)| <= rmax (1 + SD), |q_x| <= rmax w1, |q_y| <= rmax w1};
      a box missing one of these slabs misses F_t;
  * SIDE attribution (auditor's Lemma X3): u = p.n1(t) >= CM min(p.n1(phi)) - SD max|p.n2(phi)| etc.;
  * P3, FOLD-SUM + HM (same square), distinct sites, container (necessary centre bounds), exactly as
    stated in C13_RESIDUAL2.txt; all counted memberships are re-verified in Fractions; floats only propose.

A node is (four options, surviving x-site tuples XS, surviving y-site tuples YS); refuted nodes are closed;
unrefuted nodes are split (adaptive rule) until a resolution limit; unsplittable unrefuted nodes are
LEAVES and are reported (never excluded).  Checkpointing: the DFS stack is written to a JSON file when the
time budget is exhausted and the run can be resumed.

usage: python3 xc_cert.py BOXSPEC ROOT OUT.json [budget_s] [mode] [grid]
  BOXSPEC  e.g. 9/10:12,9/10:12,9/10:12,9/10:12 (degrees; identical intervals = symmetric box)
  ROOT     root index (symmetric box: 0..7; ranked box: 0..47)
  mode     'fold' (default, T12 mathematics) or 'p3' (P3 only, BOX-A)
  grid     'A' (auditor grid, default) or 'P' (the producer's sample values, typed in by hand)
If OUT.json exists with status CHECKPOINT, the run resumes from it.  Never run with python -O.
"""
from fractions import Fraction as Fr
import math, sys, json, time, itertools, os, hashlib
from bisect import bisect_left, bisect_right
from xc_trig import V, s, d, h, rot, tau_lower, tau_upper

HALF = Fr(1, 2)
CORNERS = [(d, d), (d, s), (s, d), (s, s)]
SF = float(s)

def make_grid(name):
    if name == 'A':
        edge = [Fr(1, 300), Fr(1, 100), Fr(1, 40)]
        qs = set(edge + [1 - q for q in edge] + [Fr(2 * i + 1, 44) for i in range(22)])
    elif name == 'P':
        edge = [Fr(1, 512), Fr(1, 128), Fr(1, 64), Fr(1, 32)]
        qs = set(edge + [1 - q for q in edge] + [Fr(2 * i + 1, 40) for i in range(20)])
    else:
        raise ValueError(name)
    qs = sorted(qs); assert all(0 < q < 1 for q in qs)
    return qs

GRID = None; PH = None; PHF = None; NQ = 0; FULL = 0
def set_grid(name):
    global GRID, PH, PHF, NQ, FULL
    GRID = make_grid(name); PH = [d + h * q for q in GRID]; PHF = [float(x) for x in PH]
    NQ = len(PH); FULL = (1 << NQ) - 1
set_grid('A')

MARG = 1e-9

def mask_open(lo, hi):
    lo += MARG; hi -= MARG
    if not lo < hi:
        return 0
    i0 = bisect_right(PHF, lo); i1 = bisect_left(PHF, hi)
    if i1 <= i0:
        return 0
    return ((1 << i1) - 1) ^ ((1 << i0) - 1)

def interval(cons):
    """cons: list of (alpha, beta, K) meaning alpha + beta*y < K; returns open interval (lo, hi) or None."""
    lo = -1e18; hi = 1e18
    for al, be, K in cons:
        if abs(be) < 1e-15:
            if not al < K:
                return None
            continue
        x = (K - al) / be
        if be > 0:
            hi = min(hi, x)
        else:
            lo = max(lo, x)
    return (lo, hi) if lo < hi else None

def halfline_mask(al, be, K):
    """mask of grid values y with alpha + beta y < K (float proposal)."""
    itv = interval([(al, be, K)])
    return mask_open(itv[0], itv[1]) if itv else 0

class TiltD:
    __slots__ = ('t0', 't1', 'cp', 'sp', 'SD', 'CM', 'w0', 'w1', 'rmax', 'rmin', 'Rp', 'rho', 'f')
    def __init__(self, t0, t1):
        self.t0 = Fr(t0); self.t1 = Fr(t1)
        assert 0 <= self.t0 < self.t1 <= Fr(2, 5)          # tilts < 43.6 deg
        c0, s0 = rot(self.t0); c1, s1 = rot(self.t1); cp, sp = rot((self.t0 + self.t1) / 2)
        self.cp, self.sp = cp, sp
        sa = s1 * cp - c1 * sp; sb = sp * c0 - cp * s0          # sin(t1 - phi), sin(phi - t0)
        assert sa >= 0 and sb >= 0
        self.SD = max(sa, sb)
        self.CM = min(c1 * cp + s1 * sp, cp * c0 + sp * s0)     # cos(t1 - phi), cos(phi - t0)
        assert self.CM > 0
        self.w0 = c0 + s0; self.w1 = c1 + s1
        self.rmax = (s * self.w1 - 1) / 2; self.rmin = (s * self.w0 - 1) / 2
        self.Rp = self.rmax * self.w1 if self.rmax > 0 else Fr(0)
        self.rho = self.rmax * (1 + self.SD)
        self.f = tuple(float(x) for x in (cp, sp, self.SD, self.CM, self.rmax, self.Rp, self.rho))
    def split(self):
        m = (self.t0 + self.t1) / 2
        return tcache(self.t0, m), tcache(m, self.t1)

_TC = {}
def tcache(t0, t1):
    k = (t0, t1)
    T = _TC.get(k)
    if T is None:
        if len(_TC) > 200000:
            _TC.clear()
        T = _TC[k] = TiltD(t0, t1)
    return T

class Opt:
    __slots__ = ('T', 'sg', 'ci', 'E', 'n1', 'n2', 'mx', 'my', 'rx', 'ry', 'rA', 'rB', 'K1', 'K2', 'KS1',
                 'KS2', 'valid', 'xs', 'ys', 'fl', 'built', 'cache',
                 'IN0', 'IN1', 'SV', 'SH', 'RV', 'lv', 'pc', 'pr')
    def __init__(self, T, sg, ci, E):
        self.T = T; self.sg = sg; self.ci = ci; self.E = E
        ex0, ex1, ey0, ey1 = E
        kx, ky = CORNERS[ci]
        self.n1 = (T.cp, sg * T.sp); self.n2 = (-sg * T.sp, T.cp)
        self.mx = kx + s / 2 + (ex0 + ex1) / 2; self.my = ky + s / 2 + (ey0 + ey1) / 2
        self.rx = (ex1 - ex0) / 2; self.ry = (ey1 - ey0) / 2
        n1, n2 = self.n1, self.n2
        self.rA = self.rx * abs(n1[0]) + self.ry * abs(n1[1])
        self.rB = self.rx * abs(n2[0]) + self.ry * abs(n2[1])
        SD, CM = T.SD, T.CM
        self.K1 = HALF - self.rA - SD * self.rB
        self.K2 = HALF - self.rB - SD * self.rA
        self.KS1 = T.rmax + CM * self.rA + SD * self.rB
        self.KS2 = T.rmax + CM * self.rB + SD * self.rA
        self.cache = {}; self.built = False
        self.valid = self._valid()
        self.xs = self._sites(kx, ex0, ex1) if self.valid else ()
        self.ys = self._sites(ky, ey0, ey1) if self.valid else ()
        if not self.xs or not self.ys:
            self.valid = False
    # ---------------- exact predicates ----------------
    def inside(self, px, py):
        """px, py exact: True only if (px,py) lies in int T for EVERY configuration of the option (X1)."""
        qx = px - self.mx; qy = py - self.my
        A = self.n1[0] * qx + self.n1[1] * qy; B = self.n2[0] * qx + self.n2[1] * qy
        SD = self.T.SD
        return abs(A) + SD * abs(B) < self.K1 and abs(B) + SD * abs(A) < self.K2
    def side(self, a, b, kind):
        """X3: kind 'c1' u>r (canonical column 1), 'c0' u<-r (column 0), 'r1' v>r (row 1), 'r0' (row 0)."""
        if self.T.rmax < 0:
            return False
        pcx = self.mx - s / 2 - a; pcy = self.my - s / 2 - b
        L1 = pcx * self.n1[0] + pcy * self.n1[1]; L2 = pcx * self.n2[0] + pcy * self.n2[1]
        SD, CM = self.T.SD, self.T.CM
        if kind == 'c1':
            return CM * L1 - SD * abs(L2) > self.KS1
        if kind == 'c0':
            return -CM * L1 - SD * abs(L2) > self.KS1
        if kind == 'r1':
            return CM * L2 - SD * abs(L1) > self.KS2
        if kind == 'r0':
            return -CM * L2 - SD * abs(L1) > self.KS2
        raise ValueError(kind)
    def sep(self, cx, cy):
        """X2: the box [cx +- rx] x [cy +- ry] (values of p) misses the octagon containing F_t."""
        T = self.T; Rp = T.Rp; rho = T.rho
        if cx - self.rx > Rp or cx + self.rx < -Rp or cy - self.ry > Rp or cy + self.ry < -Rp:
            return True
        L1 = cx * self.n1[0] + cy * self.n1[1]; L2 = cx * self.n2[0] + cy * self.n2[1]
        return L1 - self.rA > rho or L1 + self.rA < -rho or L2 - self.rB > rho or L2 + self.rB < -rho
    def reach(self, a, b):
        """zeta = (a,b) lies outside Free_T for every configuration (then N_T(zeta) >= 1)."""
        return self.sep(self.mx - s / 2 - a, self.my - s / 2 - b)
    def _valid(self):
        T = self.T
        if T.rmax < 0:
            return False
        kx, ky = CORNERS[self.ci]
        if self.sep(self.mx - s / 2 - kx, self.my - s / 2 - ky):     # e must lie in F_t
            return False
        for M in (0, 1):                                              # kappa must be free
            for N in (0, 1):
                if self.inside(kx + M * s, ky + N * s):
                    return False
        for kind in ('c1', 'c0', 'r1', 'r0'):
            if self.side(kx, ky, kind):
                return False
        return True
    def _sites(self, kap, e0, e1):
        w0 = self.T.w0
        return tuple(i for i in range(-3, 6)
                     if kap + s / 2 + e1 + i * s >= w0 / 2 and kap + s / 2 + e0 + i * s <= V - w0 / 2)
    # exact counts at grid phase (ia, ib), cached
    def ex_in(self, ia, ib, M, N):
        key = ('i', ia, ib, M, N)
        r = self.cache.get(key)
        if r is None:
            r = self.cache[key] = self.inside(PH[ia] + M * s, PH[ib] + N * s)
        return r
    def ex_side(self, ia, ib, kind):
        key = ('s', ia, ib, kind)
        r = self.cache.get(key)
        if r is None:
            r = self.cache[key] = self.side(PH[ia], PH[ib], kind)
        return r
    def ex_lb(self, ia, ib):
        c = sum(1 for M in (0, 1) for N in (0, 1) if self.ex_in(ia, ib, M, N))
        if c == 0:
            if (self.reach(PH[ia], PH[ib]) or any(self.ex_side(ia, ib, k) for k in ('c1', 'c0', 'r1', 'r0'))):
                c = 1
        return c
    def ex_col(self, ia, ib, M):
        """exact lower bound of #points of T^0 in canonical column M at phase (a_ia, b_ib)."""
        c = sum(1 for N in (0, 1) if self.ex_in(ia, ib, M, N))
        if c == 0 and self.ex_side(ia, ib, 'c%d' % M):
            c = 1
        return c
    def ex_row(self, ia, ib, N):
        c = sum(1 for M in (0, 1) if self.ex_in(ia, ib, M, N))
        if c == 0 and self.ex_side(ia, ib, 'r%d' % N):
            c = 1
        return c
    # ---------------- float proposals ----------------
    def build(self):
        if self.built:
            return
        self.built = True
        cp, sp, SD, CM, rmax, Rp, rho = self.T.f
        sg = self.sg
        n1x, n1y = cp, sg * sp; n2x, n2y = -sg * sp, cp
        mx, my = float(self.mx), float(self.my)
        rx, ry, rA, rB = float(self.rx), float(self.ry), float(self.rA), float(self.rB)
        K1, K2, KS1, KS2 = float(self.K1), float(self.K2), float(self.KS1), float(self.KS2)
        kx, ky = (float(x) for x in CORNERS[self.ci])
        ox = mx - SF / 2; oy = my - SF / 2        # kappa + e_mid
        def inside_cons(A0, A1, B0, B1):
            cons = []
            for sa in (1, -1):
                for sb in (1, -1):
                    cons.append((sa * A0 + SD * sb * B0, sa * A1 + SD * sb * B1, K1))
                    cons.append((sb * B0 + SD * sa * A0, sb * B1 + SD * sa * A1, K2))
            return cons
        # vertical lines x = a + M s (masks over b), horizontal lines y = b + N s (masks over a)
        IN0 = {(M, N): [0] * NQ for M in (0, 1) for N in (0, 1)}
        IN1 = {(M, N): [0] * NQ for M in (0, 1) for N in (0, 1)}
        for i, u in enumerate(PHF):
            for M in (0, 1):
                qx = u + M * SF - mx
                itv = interval(inside_cons(n1x * qx - n1y * my, n1y, n2x * qx - n2y * my, n2y))
                if itv:
                    for N in (0, 1):
                        IN0[(M, N)][i] = mask_open(itv[0] - N * SF, itv[1] - N * SF)
            for N in (0, 1):
                qy = u + N * SF - my
                itv = interval(inside_cons(n1y * qy - n1x * mx, n1x, n2y * qy - n2x * mx, n2x))
                if itv:
                    for M in (0, 1):
                        IN1[(M, N)][i] = mask_open(itv[0] - M * SF, itv[1] - M * SF)
        SV = {k: [0] * NQ for k in ('c1', 'c0', 'r1', 'r0')}
        SH = {k: [0] * NQ for k in ('r1', 'r0', 'c1', 'c0')}
        RV = [0] * NQ
        for i, u in enumerate(PHF):
            # vertical line a = u, variable b: L1 = P1 - n1y b, L2 = P2 - n2y b
            P1 = (ox - u) * n1x + oy * n1y; P2 = (ox - u) * n2x + oy * n2y
            if rmax >= 0:
                for kind, sgn, Pm, bm, Po, bo, KK in (('c1', 1, P1, n1y, P2, n2y, KS1), ('c0', -1, P1, n1y, P2, n2y, KS1),
                                                      ('r1', 1, P2, n2y, P1, n1y, KS2), ('r0', -1, P2, n2y, P1, n1y, KS2)):
                    # sgn*CM*(Pm - bm b) - SD*|Po - bo b| > KK  <=>  two linear constraints alpha + beta b < K
                    cons = []
                    for so in (1, -1):
                        # -(sgn CM (Pm - bm b) - SD so (Po - bo b)) < -KK
                        cons.append((-(sgn * CM * Pm - SD * so * Po), (sgn * CM * bm - SD * so * bo), -KK))
                    itv = interval(cons)
                    SV[kind][i] = mask_open(*itv) if itv else 0
            # reach: union of half-lines
            m = 0
            if (ox - u) - rx > Rp or (ox - u) + rx < -Rp:
                m = FULL
            else:
                # pcy = oy - b
                m |= halfline_mask(-(oy - ry), 1.0, -Rp)       # oy - b - ry > Rp
                m |= halfline_mask(oy + ry, -1.0, -Rp)         # oy - b + ry < -Rp
                m |= halfline_mask(-(P1 - rA), n1y, -rho)      # P1 - n1y b - rA > rho
                m |= halfline_mask(P1 + rA, -n1y, -rho)        # P1 - n1y b + rA < -rho
                m |= halfline_mask(-(P2 - rB), n2y, -rho)
                m |= halfline_mask(P2 + rB, -n2y, -rho)
            RV[i] = m
            # horizontal line b = u, variable a: L1 = Q1 - n1x a, L2 = Q2 - n2x a
            Q1 = ox * n1x + (oy - u) * n1y; Q2 = ox * n2x + (oy - u) * n2y
            if rmax >= 0:
                for kind, sgn, Pm, bm, Po, bo, KK in (('r1', 1, Q2, n2x, Q1, n1x, KS2), ('r0', -1, Q2, n2x, Q1, n1x, KS2),
                                                      ('c1', 1, Q1, n1x, Q2, n2x, KS1), ('c0', -1, Q1, n1x, Q2, n2x, KS1)):
                    cons = []
                    for so in (1, -1):
                        cons.append((-(sgn * CM * Pm - SD * so * Po), (sgn * CM * bm - SD * so * bo), -KK))
                    itv = interval(cons)
                    SH[kind][i] = mask_open(*itv) if itv else 0
        self.IN0 = IN0; self.IN1 = IN1; self.SV = SV; self.SH = SH; self.RV = RV
        # P3 levels along vertical lines
        lv = []
        for i in range(NQ):
            ms = [IN0[(M, N)][i] for M in (0, 1) for N in (0, 1)]
            one = ms[0] | ms[1] | ms[2] | ms[3] | SV['c1'][i] | SV['c0'][i] | SV['r1'][i] | SV['r0'][i] | RV[i]
            two = 0; three = 0
            for x, y in itertools.combinations(ms, 2):
                two |= x & y
            for x, y, z in itertools.combinations(ms, 3):
                three |= x & y & z
            four = ms[0] & ms[1] & ms[2] & ms[3]
            lv.append((one, two, three, four))
        self.lv = lv
        # FOLD profiles: pc[i][M] = (m1, m2, hm) on vertical line i (columns); pr[i][N] on horizontal line i
        pc = []; pr = []
        for i in range(NQ):
            dc = {}
            for M in (0, 1):
                a0 = IN0[(M, 0)][i]; a1 = IN0[(M, 1)][i]
                m1 = a0 | a1 | SV['c%d' % M][i]; m2 = a0 & a1
                hm = None
                if a1 and a0:
                    lo1 = (a1 & -a1).bit_length() - 1; hi0 = a0.bit_length() - 1
                    if lo1 < hi0:
                        hm = (lo1, hi0)
                if m1:
                    dc[M] = (m1, m2, hm)
            pc.append(dc)
            dr = {}
            for N in (0, 1):
                a0 = IN1[(0, N)][i]; a1 = IN1[(1, N)][i]
                m1 = a0 | a1 | SH['r%d' % N][i]; m2 = a0 & a1
                hm = None
                if a1 and a0:
                    lo1 = (a1 & -a1).bit_length() - 1; hi0 = a0.bit_length() - 1
                    if lo1 < hi0:
                        hm = (lo1, hi0)
                if m1:
                    dr[N] = (m1, m2, hm)
            pr.append(dr)
        self.pc = pc; self.pr = pr
    def split_e(self, axis):
        ex0, ex1, ey0, ey1 = self.E
        if axis == 0:
            m = (ex0 + ex1) / 2
            return [Opt(self.T, self.sg, self.ci, (ex0, m, ey0, ey1)), Opt(self.T, self.sg, self.ci, (m, ex1, ey0, ey1))]
        m = (ey0 + ey1) / 2
        return [Opt(self.T, self.sg, self.ci, (ex0, ex1, ey0, m)), Opt(self.T, self.sg, self.ci, (ex0, ex1, m, ey1))]
    def split_t(self):
        return [Opt(T2, self.sg, self.ci, self.E) for T2 in self.T.split()]
    def ser(self):
        return [str(self.T.t0), str(self.T.t1), self.sg, self.ci] + [str(x) for x in self.E]

def deser(o):
    return Opt(tcache(Fr(o[0]), Fr(o[1])), o[2], o[3], tuple(Fr(x) for x in o[4:8]))

# ---------------- node tests ----------------
def p3_refutes(node):
    for i in range(NQ):
        b0 = b1 = b2 = 0
        for o in node:
            for x in o.lv[i]:
                c0 = b0 & x; b0 ^= x; c1 = b1 & c0; b1 ^= c0; b2 |= c1
        cand = b2
        while cand:
            low = cand & -cand; ib = low.bit_length() - 1; cand ^= low
            if sum(o.ex_lb(i, ib) for o in node) >= 5:
                return True
    return False

def _best(contribs):
    """contribs: list of (m1, m2); max over bits of sum (1 + [bit in m2]) and the argmax bit."""
    allb = 0
    for m1, _ in contribs:
        allb |= m1
    best = 0; arg = None
    while allb:
        low = allb & -allb; allb ^= low
        c = 0
        for m1, m2 in contribs:
            if m1 & low:
                c += 2 if m2 & low else 1
        if c > best:
            best = c; arg = low.bit_length() - 1
    return best, arg

def fold_tuple_refuted(node, t, axis):
    """FOLD-SUM + HM along axis (0: vertical lines a, columns; 1: horizontal lines b, rows) for site tuple t."""
    # (i) a certain point whose actual index lies outside 0..3
    for j, o in enumerate(node):
        prof = o.pc if axis == 0 else o.pr
        for i in range(NQ):
            for m, (m1, m2, hm) in prof[i].items():
                if 0 <= m + t[j] <= 3:
                    continue
                ib = (m1 & -m1).bit_length() - 1
                c = o.ex_col(i, ib, m) if axis == 0 else o.ex_row(ib, i, m)
                if c >= 1:
                    return True
    # (ii) FOLD-HM
    for i in range(NQ):
        ub = 0
        for j, o in enumerate(node):
            prof = (o.pc if axis == 0 else o.pr)[i]
            for m, (m1, m2, hm) in prof.items():
                if 0 <= m + t[j] <= 3:
                    ub += 2 if (m2 or hm) else 1
        if ub < 4:
            continue
        wit = []; tot = 0
        for k in range(4):
            contribs = []; who = []; hmw = None
            for j, o in enumerate(node):
                m = k - t[j]
                e = (o.pc if axis == 0 else o.pr)[i].get(m)
                if e is None:
                    continue
                contribs.append((e[0], e[1])); who.append(j)
                if e[2] is not None and hmw is None:
                    hmw = (j, m, e[2])
            c, arg = _best(contribs)
            need = max(c, 2 if hmw else 0)
            if need:
                tot += need; wit.append((k, arg, who, hmw))
        if tot < 4:
            continue
        etot = 0
        for k, ib, who, hmw in wit:
            ec = 0
            if ib is not None:
                for j in who:
                    m = k - t[j]
                    ec += node[j].ex_col(i, ib, m) if axis == 0 else node[j].ex_row(ib, i, m)
            if ec < 2 and hmw is not None:
                j, m, (v1, v2) = hmw
                o = node[j]
                if v1 < v2:
                    if axis == 0:
                        ok = o.ex_in(i, v1, m, 1) and o.ex_in(i, v2, m, 0)
                    else:
                        ok = o.ex_in(v1, i, 1, m) and o.ex_in(v2, i, 0, m)
                    if ok:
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

class Search:
    def __init__(self, mode, ranked, minw, tmin):
        self.mode = mode; self.ranked = ranked; self.minw = minw; self.tmin = tmin
        self.nodes = 0; self.leaves = []; self.stat = {'invalid': 0, 'order': 0, 'p3': 0, 'fold': 0}
    def refute(self, node, XS, YS):
        for o in node:
            if not o.valid:
                self.stat['invalid'] += 1; return True, XS, YS
        if self.ranked:
            for i in range(3):
                if node[i].T.t1 < node[i + 1].T.t0:
                    self.stat['order'] += 1; return True, XS, YS
        for o in node:
            o.build()
        if p3_refutes(node):
            self.stat['p3'] += 1; return True, XS, YS
        if self.mode == 'p3':
            return False, XS, YS
        XS = tuple(t for t in XS if all(t[j] in node[j].xs for j in range(4)))
        YS = tuple(t for t in YS if all(t[j] in node[j].ys for j in range(4)))
        XS = tuple(t for t in XS if not fold_tuple_refuted(node, t, 0))
        if XS:
            YS = tuple(t for t in YS if not fold_tuple_refuted(node, t, 1))
        if not XS or not YS or not sites_ok(XS, YS):
            self.stat['fold'] += 1; return True, XS, YS
        return False, XS, YS
    def split(self, node):
        best = None
        for j, o in enumerate(node):
            ex0, ex1, ey0, ey1 = o.E
            wd = max(ex1 - ex0, ey1 - ey0)
            if wd > self.minw:
                c = (wd / 2, j, 'e', 0 if ex1 - ex0 >= ey1 - ey0 else 1)
                if best is None or c[0] > best[0]:
                    best = c
            T = o.T
            if T.t1 - T.t0 > self.tmin:
                c = (T.rho - max(T.rmin, Fr(0)), j, 't', None)
                if best is None or c[0] > best[0]:
                    best = c
        if best is None:
            return None
        _, j, kind, axis = best
        ch = node[j].split_e(axis) if kind == 'e' else node[j].split_t()
        return [node[:j] + [c] + node[j + 1:] for c in ch]

def all_sites(node, axis):
    return tuple(itertools.product(*[(o.xs if axis == 0 else o.ys) for o in node]))

def roots(tls):
    same = all(t == tls[0] for t in tls)
    perms = [(1, 2, 3)] if same else list(itertools.permutations([1, 2, 3]))
    out = []
    for perm in perms:
        for sgs in itertools.product((1, -1), repeat=3):
            node = []
            for j, (t0, t1) in enumerate(tls):
                T = tcache(t0, t1)
                R = Fr(math.ceil(T.Rp * 2 ** 20) + 1, 2 ** 20)    # dyadic R >= rmax w1 >= |e|_inf
                assert R >= T.Rp
                node.append(Opt(T, 1 if j == 0 else sgs[j - 1], 0 if j == 0 else perm[j - 1], (-R, R, -R, R)))
            out.append(node)
    return out, same

def code_hash():
    here = os.path.dirname(os.path.abspath(__file__))
    return {f: hashlib.sha256(open(os.path.join(here, f), 'rb').read()).hexdigest() for f in ('xc_cert_mut.py', 'xc_trig.py')}

def parse_box(spec):
    tls = []
    for p in spec.split(','):
        a, b = (Fr(x) for x in p.split(':'))
        assert 0 < a < b <= 17
        tls.append((tau_lower(a), tau_upper(b)))
    return tls

if __name__ == '__main__':
    spec = sys.argv[1]; ri = int(sys.argv[2]); out = sys.argv[3]
    budget = float(sys.argv[4]) if len(sys.argv) > 4 else 900
    mode = sys.argv[5] if len(sys.argv) > 5 else 'fold'
    gname = sys.argv[6] if len(sys.argv) > 6 else 'A'
    minexp = int(os.environ.get('XC_MINEXP', '7')); tmin = Fr(os.environ.get('XC_TMIN', '1/4000'))
    set_grid(gname)
    tls = parse_box(spec)
    rts, same = roots(tls)
    S = Search(mode, not same, Fr(1, 2 ** minexp), tmin)
    t0 = time.time()
    prev = None
    if os.path.exists(out):
        prev = json.load(open(out))
        assert prev['box'] == spec and prev['root'] == ri and prev['mode'] == mode and prev['grid'] == gname
        assert prev['minexp'] == minexp and prev['tmin'] == str(tmin)
        if prev['status'] != 'CHECKPOINT':
            print('ALREADY', prev['status'], prev['nodes']); sys.exit(0)
        assert prev['code'] == code_hash(), 'code changed since checkpoint'
        S.nodes = prev['nodes']; S.stat = prev['stat']; S.leaves = prev['leaves']
        stack = [([deser(o) for o in e[0]], tuple(tuple(x) for x in e[1]), tuple(tuple(x) for x in e[2]))
                 for e in prev['stack']]
        elapsed0 = prev['elapsed']
    else:
        node = rts[ri]
        stack = [(node, all_sites(node, 0), all_sites(node, 1))]
        elapsed0 = 0.0
    status = None
    while stack:
        if time.time() - t0 > budget:
            status = 'CHECKPOINT'; break
        nd, XS, YS = stack.pop(); S.nodes += 1
        ok, XS, YS = S.refute(nd, XS, YS)
        if ok:
            continue
        ch = S.split(nd)
        if ch is None:
            S.leaves.append([o.ser() for o in nd])
            continue
        for c in ch:
            stack.append((c, XS, YS))
    if status is None:
        status = 'CLOSED' if not S.leaves else 'OPEN'
    J = {'box': spec, 'root': ri, 'n_roots': len(rts), 'mode': mode, 'grid': gname, 'minexp': minexp,
         'tmin': str(tmin), 'status': status, 'nodes': S.nodes, 'stat': S.stat, 'n_leaves': len(S.leaves),
         'leaves': S.leaves[:200], 'elapsed': elapsed0 + time.time() - t0, 'code': code_hash(),
         'root_node': [o.ser() for o in rts[ri]]}
    if status == 'CHECKPOINT':
        J['stack'] = [[[o.ser() for o in e[0]], [list(x) for x in e[1]], [list(x) for x in e[2]]] for e in stack]
    tmp = out + '.tmp'
    json.dump(J, open(tmp, 'w')); os.replace(tmp, out)
    print('XC_CERT', spec, 'root', ri, mode, gname, status, 'nodes', S.nodes, 'stat', S.stat, 'leaves',
          len(S.leaves), 'elapsed %.1f' % J['elapsed'], flush=True)
