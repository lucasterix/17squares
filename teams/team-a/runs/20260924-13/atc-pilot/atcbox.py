"""atcbox.py -- T-only ATC model on TILT BOXES (worker atc-pilot, Team A run 20260924-13).

Own code.  Python standard library only.  Every refutation that enters a certificate is decided in exact
rational arithmetic (fractions.Fraction).  Floats are used ONLY as a search heuristic (to pick which line to
try exactly, and which boxes to split); a float decision never removes anything from the model.

Model (the T-only ATC model of TEAM-A-R08-ATC-TP, extended from tilt points to tilt boxes):
  si12 hole set H = {(0,1),(1,2)}; both T squares typed in cell 0102 (x component J_x = [0, EX] with
  sub-label 1, y component J_y = [7937/8000, EY] with sub-label 2; C14X rows B2/B3, C14-FOUND);
  sign sigma = -1 for both (orientation -t, frame u = (c, -a), v = (a, c));
  tilt t = 2 atan(m), m in a closed interval I = [m_lo, m_hi].
  Unknowns: the two centres.  Rows:
   (TY) typing box  x - f/2 >= s, x + f/2 <= EX, y - f/2 >= 2s, y + f/2 <= EY, f = w - gamma (w^2 - 1),
        w = cos t + sin t.  Over I we use f >= f_lb(I) := f(w_up), w_up >= max_I w (f is decreasing in w on
        [1, 3/2] because 2 gamma > 1), so every typed centre lies in the box Z(I) built with f_lb(I).
   (ATC) single-square ATC(a) on the 328 rational band lines of tp_point.py (41 per band and axis), with the
        Fix tokens of H and their anchors [ls+d, (l+1)s]; the other T square is omitted (weaker).
   (TT) the two T squares have disjoint interiors.

Enclosures over a tilt interval (Lemma OCT, proved in PROOF.txt):
  for theta in [th0, th1] (width Delta < pi/2) the unit square R_theta Q contains the octagon
  K = kappa R_th0 Q  cap  kappa R_th1 Q,  kappa = (1 + cos Delta)/2 = cos^2(Delta/2) <= cos(Delta/2).
  K is given by 8 exact rational half-planes n.p <= kappa/2 (n = endpoint edge normals).
  * chord test: the open chord of int(z + K) on a line is contained in the chord of the T square, so its
    lower end bounds the T chord's lower end from above and its upper end bounds the T chord's upper end from
    below; the lower envelope is convex and the upper concave in the offset, so over a centre box the
    extremes are at the two offset ends (box corners).
  * pair test: int(z0 + K0) and int(z1 + K1) intersect iff n.(z1 - z0) < h_K0(n) + h_K1(n) for every
    outward edge normal n of K0 and K1 (Minkowski difference; K symmetric).  If this holds for every
    corner of the difference box and all 16 normals, every pair of centres in the two boxes, with every pair of
    tilts in the two intervals, overlaps.  The condition for ALL kept box pairs is equivalent to the
    aggregate condition  max_B n.z - min_A n.z < h_K0(n) + h_K1(n)  for every n.

A tilt box I0 x I1 is REFUTED when single-square covers of Z(I0), Z(I1) (dyadic quadtrees, leaves either
refuted on a named line or kept) satisfy the aggregate pair condition exactly.
"""
import json
import math
import os
import sys
import time
from fractions import Fraction as Fr

V = Fr(11689, 2500)
S = Fr(3937, 4000)
D = V - 4 * S
GAM = V - 4
HALF = Fr(1, 2)
EX = Fr(172481, 64000)
EY = Fr(147339, 40000)
HOLES = {(0, 1), (1, 2)}
TOK = [(k, l) for k in range(4) for l in range(4) if (k, l) not in HOLES]
M0 = Fr(497689, 1280000)          # tilt point of the committed coupled witness wit_12_c_0102-0102_mm
MCAP = Fr(41422, 100000)          # C14 domain upper end M
R3 = Fr(110276394, 2 ** 32)       # H16W105 cut (C14 domain lower end)
STRIP_LO = M0 - Fr(1, 32)
STRIP_HI = min(M0 + Fr(1, 32), MCAP)
W_UP_SQRT2 = Fr(3363, 2378)       # > sqrt(2): 3363^2 = 11309769 > 2*2378^2 = 11309768
R_LINES = 40
EPS = 1e-9                        # float tolerance of the HEURISTIC prefilter only


# ------------------------------------------------------------------ lines and slots (as tp_point.py)
def make_lines():
    out = []
    for ax in ('v', 'h'):
        for k in range(4):
            lo, hi = k * S + D, (k + 1) * S
            ts = [lo + (hi - lo) * Fr(r, R_LINES) for r in range(1, R_LINES)]
            ts += [lo + (hi - lo) / 10 ** 6, hi - (hi - lo) / 10 ** 6]
            G = sorted((l * S + D, (l + 1) * S) for (a, b) in TOK
                       for l in [b if ax == 'v' else a] if (a if ax == 'v' else b) == k)
            E = [Fr(0)]
            for (g, h) in G:
                st = max(E[-1], h - 1)
                assert st <= g
                E.append(st + 1)
            Sx = [V]
            for (g, h) in reversed(G):
                en = min(Sx[-1], g + 1)
                assert en >= h
                Sx.append(en - 1)
            Sx = list(reversed(Sx))
            slots = [(E[i], Sx[i]) for i in range(len(G) + 1)]
            for t in ts:
                assert lo < t < hi
                out.append((ax, t, tuple(slots)))
    return out


LINES = make_lines()
LINES_F = [(ax, float(t), tuple((float(e), float(s_)) for (e, s_) in sl)) for (ax, t, sl) in LINES]


# ------------------------------------------------------------------ tilt intervals
def cs_of(m):
    m = Fr(m)
    return (1 - m * m) / (1 + m * m), 2 * m / (1 + m * m)


def w_max(mlo, mhi):
    """exact rational upper bound of max_{m in [mlo,mhi]} (cos t + sin t), t = 2 atan m, 0 <= m < 1."""
    below = (mhi + 1) ** 2 < 2          # interval entirely below sqrt2 - 1
    above = (mlo + 1) ** 2 > 2          # entirely above
    if below:
        c, a = cs_of(mhi)
        return c + a
    if above:
        c, a = cs_of(mlo)
        return c + a
    return W_UP_SQRT2


class TI:
    """Closed tilt interval [mlo, mhi] with sign; exact octagon K and typing box Z."""

    def __init__(self, mlo, mhi, sign):
        self.mlo, self.mhi, self.sign = Fr(mlo), Fr(mhi), sign
        assert 0 < self.mlo <= self.mhi < 1
        ends = [cs_of(self.mlo), cs_of(self.mhi)]
        if self.mlo == self.mhi:
            ends = ends[:1]
            self.kappa = Fr(1)
        else:
            (c0, a0), (c1, a1) = ends
            cosD = c0 * c1 + a0 * a1
            assert cosD > 0              # Delta < pi/2
            self.kappa = (1 + cosD) / 2
        N = []
        for (c, a) in ends:
            sn = sign * a
            N += [(c, sn), (-sn, c), (-c, -sn), (sn, -c)]
        self.N = N
        for (nx, ny) in N:
            assert nx != 0 and ny != 0
        k2 = self.kappa / 2
        self.rhs = k2
        # vertical-line pieces: lower v >= A + B u (ny < 0), upper v <= A + B u (ny > 0)
        self.vlo = [(k2 / ny, -nx / ny) for (nx, ny) in N if ny < 0]
        self.vhi = [(k2 / ny, -nx / ny) for (nx, ny) in N if ny > 0]
        # horizontal-line pieces (chord in x at y-offset u)
        self.hlo = [(k2 / nx, -ny / nx) for (nx, ny) in N if nx < 0]
        self.hhi = [(k2 / nx, -ny / nx) for (nx, ny) in N if nx > 0]
        f = lambda L: [(float(A), float(B)) for (A, B) in L]
        self.vlo_f, self.vhi_f, self.hlo_f, self.hhi_f = f(self.vlo), f(self.vhi), f(self.hlo), f(self.hhi)
        self.verts = self._vertices()
        wu = w_max(self.mlo, self.mhi)
        self.f_lb = wu - GAM * (wu * wu - 1)
        fl = self.f_lb
        self.Z = ((S + fl / 2, EX - fl / 2), (2 * S + fl / 2, EY - fl / 2))
        assert self.Z[0][0] < self.Z[0][1] and self.Z[1][0] < self.Z[1][1]
        self.Nf = [(float(a), float(b)) for (a, b) in N]

    def _vertices(self):
        N, r = self.N, self.rhs
        vs = set()
        for i in range(len(N)):
            for j in range(i + 1, len(N)):
                (a1, b1), (a2, b2) = N[i], N[j]
                det = a1 * b2 - a2 * b1
                if det == 0:
                    continue
                x = (r * b2 - r * b1) / det
                y = (a1 * r - a2 * r) / det
                if all(nx * x + ny * y <= r for (nx, ny) in N):
                    vs.add((x, y))
        assert len(vs) >= 4
        return sorted(vs)

    def support(self, n):
        return max(n[0] * x + n[1] * y for (x, y) in self.verts)

    def key(self):
        return "%s:%s:%+d" % (self.mlo, self.mhi, self.sign)


# ------------------------------------------------------------------ chord bounds over a centre box
def _env(pieces, u, lower):
    vals = [A + B * u for (A, B) in pieces]
    return max(vals) if lower else min(vals)


def bounds_exact(ti, ax, t, box):
    """(a_max, b_min) or None if the chord of z + K may be empty for some centre of the box."""
    (x0, x1), (y0, y1) = box
    if ax == 'v':
        u0, u1, b0, b1, lo, hi = t - x1, t - x0, y0, y1, ti.vlo, ti.vhi
    else:
        u0, u1, b0, b1, lo, hi = t - y1, t - y0, x0, x1, ti.hlo, ti.hhi
    l0, l1 = _env(lo, u0, True), _env(lo, u1, True)
    h0, h1 = _env(hi, u0, False), _env(hi, u1, False)
    if not (l0 < h0 and l1 < h1):
        return None
    return (b1 + max(l0, l1), b0 + min(h0, h1))


def refutes_exact(ti, li, box):
    ax, t, slots = LINES[li]
    bd = bounds_exact(ti, ax, t, box)
    if bd is None:
        return False
    a_max, b_min = bd
    return all(a_max < E or b_min > Sv for (E, Sv) in slots)


def refutes_float(ti, li, boxf):
    ax, t, slots = LINES_F[li]
    (x0, x1), (y0, y1) = boxf
    if ax == 'v':
        u0, u1, b0, b1, lo, hi = t - x1, t - x0, y0, y1, ti.vlo_f, ti.vhi_f
    else:
        u0, u1, b0, b1, lo, hi = t - y1, t - y0, x0, x1, ti.hlo_f, ti.hhi_f
    l0 = max(A + B * u0 for (A, B) in lo)
    l1 = max(A + B * u1 for (A, B) in lo)
    h0 = min(A + B * u0 for (A, B) in hi)
    h1 = min(A + B * u1 for (A, B) in hi)
    if not (l0 < h0 - EPS and l1 < h1 - EPS):
        return False
    a_max = b1 + max(l0, l1)
    b_min = b0 + min(h0, h1)
    return all(a_max < E - EPS or b_min > Sv + EPS for (E, Sv) in slots)


# ------------------------------------------------------------------ quadtree per tilt interval
class Tree:
    def __init__(self, ti, start_depth=5, stats=None):
        self.ti = ti
        (self.x0, self.x1), (self.y0, self.y1) = ti.Z
        self.kept = set()
        self.ref = {}
        self._bf = {}
        self.order = list(range(len(LINES)))
        self.stats = stats if stats is not None else {'exact_ok': 0, 'exact_fail': 0, 'tests': 0}
        stack = [(0, 0, 0)]
        while stack:
            node = stack.pop()
            li = self.try_refute(node)
            if li is not None:
                self.ref[node] = li
            elif node[0] >= start_depth:
                self.kept.add(node)
            else:
                stack.extend(self.children(node))

    def box(self, node):
        dep, i, j = node
        n = 2 ** dep
        dx, dy = (self.x1 - self.x0) / n, (self.y1 - self.y0) / n
        return ((self.x0 + dx * i, self.x0 + dx * (i + 1)), (self.y0 + dy * j, self.y0 + dy * (j + 1)))

    def boxf(self, node):
        r = self._bf.get(node)
        if r is None:
            (a, b), (c, d) = self.box(node)
            r = ((float(a), float(b)), (float(c), float(d)))
            self._bf[node] = r
        return r

    @staticmethod
    def children(node):
        dep, i, j = node
        return [(dep + 1, 2 * i + a, 2 * j + b) for a in (0, 1) for b in (0, 1)]

    def try_refute(self, node):
        self.stats['tests'] += 1
        bf = self.boxf(node)
        order = self.order
        for pos, li in enumerate(order):
            if refutes_float(self.ti, li, bf):
                if refutes_exact(self.ti, li, self.box(node)):
                    self.stats['exact_ok'] += 1
                    if pos > 0:
                        order.insert(0, order.pop(pos))
                    return li
                self.stats['exact_fail'] += 1
        return None

    def split(self, node):
        """split a kept leaf; returns the list of new kept leaves."""
        self.kept.discard(node)
        new = []
        for ch in self.children(node):
            li = self.try_refute(ch)
            if li is not None:
                self.ref[ch] = li
            else:
                self.kept.add(ch)
                new.append(ch)
        return new


# ------------------------------------------------------------------ pair test
def pair_normals(t0, t1):
    Ns = []
    seen = set()
    for n in t0.N + t1.N:
        if n not in seen:
            seen.add(n)
            Ns.append(n)
    return [(n, t0.support(n) + t1.support(n)) for n in Ns]


def ext_exact(tree, nodes, n, want_max):
    best = None
    for nd in nodes:
        (x0, x1), (y0, y1) = tree.box(nd)
        if want_max:
            v = max(n[0] * x0, n[0] * x1) + max(n[1] * y0, n[1] * y1)
            best = v if best is None or v > best else best
        else:
            v = min(n[0] * x0, n[0] * x1) + min(n[1] * y0, n[1] * y1)
            best = v if best is None or v < best else best
    return best


def _shortlist(tree, nodes, nf, want_max, tol=1e-7):
    """nodes whose float extreme value is within tol of the float optimum (the exact optimiser is among them
    because float errors here are < 1e-12; the independent checker recomputes the optimum fully exactly)."""
    vals = []
    for nd in nodes:
        b = tree.boxf(nd)
        if want_max:
            v = max(nf[0] * b[0][0], nf[0] * b[0][1]) + max(nf[1] * b[1][0], nf[1] * b[1][1])
        else:
            v = min(nf[0] * b[0][0], nf[0] * b[0][1]) + min(nf[1] * b[1][0], nf[1] * b[1][1])
        vals.append((v, nd))
    best = max(v for v, _ in vals) if want_max else min(v for v, _ in vals)
    return [nd for v, nd in vals if (v >= best - tol if want_max else v <= best + tol)]


def pair_certified_exact(TA, TB, NC):
    """exact aggregate condition (exact arithmetic on a float shortlist of candidate optimisers);
    returns list of violating normal indices (empty = certified)."""
    bad = []
    A, B = list(TA.kept), list(TB.kept)
    if not A or not B:
        return bad
    for idx, (n, c) in enumerate(NC):
        nf = (float(n[0]), float(n[1]))
        mx = ext_exact(TB, _shortlist(TB, B, nf, True), n, True)
        mn = ext_exact(TA, _shortlist(TA, A, nf, False), n, False)
        if mx - mn >= c:
            bad.append(idx)
    return bad


def refine_pair(TA, TB, max_depth, log=None, deadline=None):
    """conflict-driven refinement; returns ('REFUTED', rounds, info) or ('FAIL', rounds, info).
    deadline: process_time() value after which the attempt is abandoned (FAIL, 'cpu cap')."""
    NC = pair_normals(TA.ti, TB.ti)
    NCf = [((float(n[0]), float(n[1])), float(c)) for (n, c) in NC]
    rnd = 0
    while True:
        rnd += 1
        A, B = list(TA.kept), list(TB.kept)
        if not A or not B:
            return ('REFUTED', rnd, 'empty cover')
        bfA = {nd: TA.boxf(nd) for nd in A}
        bfB = bfA if TB is TA else {nd: TB.boxf(nd) for nd in B}
        viol = []
        for (n, c) in NCf:
            mxB = max(max(n[0] * b[0][0], n[0] * b[0][1]) + max(n[1] * b[1][0], n[1] * b[1][1]) for b in bfB.values())
            mnA = min(min(n[0] * b[0][0], n[0] * b[0][1]) + min(n[1] * b[1][0], n[1] * b[1][1]) for b in bfA.values())
            if mxB - mnA >= c - EPS:
                viol.append((n, c, mxB, mnA))
        if not viol:
            bad = pair_certified_exact(TA, TB, NC)
            if not bad:
                return ('REFUTED', rnd, None)
            # float/exact disagreement (should be rare): refine everything exactly involved
            viol = [(NCf[i][0], NCf[i][1], None, None) for i in bad]
            invA = set(A)
            invB = set(B)
        else:
            invA, invB = set(), set()
            for (n, c, mxB, mnA) in viol:
                for nd, b in bfB.items():
                    if max(n[0] * b[0][0], n[0] * b[0][1]) + max(n[1] * b[1][0], n[1] * b[1][1]) >= mnA + c - EPS:
                        invB.add(nd)
                for nd, b in bfA.items():
                    if min(n[0] * b[0][0], n[0] * b[0][1]) + min(n[1] * b[1][0], n[1] * b[1][1]) <= mxB - c + EPS:
                        invA.add(nd)
        if log:
            log("    round %d: kept %d/%d, violating normals %d, involved %d/%d" % (
                rnd, len(A), len(B), len(viol), len(invA), len(invB)))
        deepA = [nd for nd in invA if nd[0] >= max_depth]
        deepB = [nd for nd in invB if nd[0] >= max_depth]
        if deepA or deepB:
            return ('FAIL', rnd, {'reason': 'max centre depth', 'deepA': sorted(deepA)[:50],
                                  'deepB': sorted(deepB)[:50], 'nviol': len(viol)})
        if deadline is not None and time.process_time() > deadline:
            return ('FAIL', rnd, {'reason': 'cpu cap', 'kept': (len(A), len(B))})
        for nd in invA:
            if nd in TA.kept:
                TA.split(nd)
        if TB is not TA:
            for nd in invB:
                if nd in TB.kept:
                    TB.split(nd)
        else:
            for nd in invB:
                if nd in TA.kept:
                    TA.split(nd)
