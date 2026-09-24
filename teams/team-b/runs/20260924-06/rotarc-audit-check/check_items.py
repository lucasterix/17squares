"""rotarc-audit-check: non-author check of the rotarc-audit (B-20260924-010 rev 1).

Exact Fractions only, explicit raises (never run with -O; there are no asserts
that carry load). Writes check_items_out.json (LF). Replay:

    python check_items.py        expected last line: CHECK_ITEMS PASS

Parts
  P1  Lemma 6 / Lemma 6' polynomial identities and exact random containment
      tests (with a negative control showing the test has teeth).
  P2  A priori answers of the FSX-P1 controls C1+, C1-, C2, C3, C3-, C4-:
      exact geometry facts, C2 endpoints in Q(sqrt 79), and fixed-angle
      decisions at chosen rational angles.
  P3  Fixed-angle extreme-point completeness (Theorem 8, 'pairs suffice'):
      line-pair enumeration versus an independent selection/clipping decision,
      with a third vertex-SAT check of every witness, on seeded random and
      contact-tight instances (m <= 3), including zero-area feasible sets.
  P4  FSX-P1 prefilter wording: strict versus non-strict corner test on C3.
  P5  FSX-P1 cap calibration: exact (box, sector, pair) triple counts under the
      proposal's own definitions (boxes L/20, prefilter, L-CELL near set).
  P6  L-CELL: fixed-angle box-local decision versus the global line-pair decision
      (seeded, 120 instances with far obstacles), C3 and C5 positives at L/20.
"""
from fractions import Fraction as F
from itertools import combinations, product
from pathlib import Path
import json
import random

HERE = Path(__file__).resolve().parent
OUT = {}


def need(cond, msg):
    if not cond:
        raise RuntimeError('CHECK FAILED: ' + msg)


# ---------------------------------------------------------------- geometry
def dot(x, y):
    return x[0]*y[0] + x[1]*y[1]


def J(x):
    return (-x[1], x[0])


def frame_q(q):
    q = F(q)
    return ((1 - q*q)/(1 + q*q), 2*q/(1 + q*q))


def hsup(n, e, side):
    """centred support of a square with frame e and side `side` at normal n"""
    return side*(abs(dot(n, e)) + abs(dot(n, J(e))))/2


def verts(p, e, side):
    f = J(e)
    return [(p[0] + side*(sx*e[0] + sy*f[0])/2, p[1] + side*(sx*e[1] + sy*f[1])/2)
            for sx in (-1, 1) for sy in (-1, 1)]


class Inst:
    def __init__(self, L, a, obstacles):
        self.L, self.a = F(L), F(a)
        self.obs = [((F(b[0]), F(b[1])), (F(u[0]), F(u[1])), F(k)) for b, u, k in obstacles]
        for _, u, k in self.obs:
            need(dot(u, u) == 1 and k > 0, 'obstacle frame must be a rational unit vector')

    def halfplanes(self, e):
        """per obstacle: the 8 directed separating half-planes n.x <= c at moving frame e"""
        res = []
        for b, u, k in self.obs:
            hp = []
            for base in (u, J(u), e, J(e)):
                for sg in (1, -1):
                    n = (sg*base[0], sg*base[1])
                    hp.append((n, dot(n, b) - hsup(n, u, k) - hsup(n, e, self.a)))
            res.append(hp)
        return res

    def wallbox(self, e):
        h = hsup((F(1), F(0)), e, self.a)
        return h, self.L - h


def pred(x, walls, hps):
    lo, hi = walls
    if not (lo <= x[0] <= hi and lo <= x[1] <= hi):
        return False
    return all(any(dot(n, x) <= c for n, c in hp) for hp in hps)


def sat_vertices(inst, x, e):
    """independent third path: vertex-projection SAT plus vertex containment"""
    A = verts(x, e, inst.a)
    if not all(F(0) <= t <= inst.L for z in A for t in z):
        return False
    for b, u, k in inst.obs:
        B = verts(b, u, k)
        ok = False
        for n in (e, J(e), u, J(u)):
            pa = [dot(n, z) for z in A]
            pb = [dot(n, z) for z in B]
            if min(pb) >= max(pa) or min(pa) >= max(pb):
                ok = True
                break
        if not ok:
            return False
    return True


def line_pair_decide(inst, e, extra_lines=()):
    """Theorem 8 at one fixed rational angle: enumerate pairs of boundary lines."""
    walls = inst.wallbox(e)
    hps = inst.halfplanes(e)
    lo, hi = walls
    lines = [((F(1), F(0)), lo), ((F(1), F(0)), hi), ((F(0), F(1)), lo), ((F(0), F(1)), hi)]
    lines += [l for hp in hps for l in hp] + list(extra_lines)
    for (n1, c1), (n2, c2) in combinations(lines, 2):
        det = n1[0]*n2[1] - n1[1]*n2[0]
        if det == 0:
            continue
        x = ((c1*n2[1] - c2*n1[1])/det, (n1[0]*c2 - n2[0]*c1)/det)
        if pred(x, walls, hps):
            return x
    return None


def clip(poly, n, c):
    out = []
    N = len(poly)
    for i in range(N):
        P, Q = poly[i], poly[(i + 1) % N]
        fp, fq = dot(n, P) - c, dot(n, Q) - c
        if fp <= 0:
            out.append(P)
        if (fp < 0 < fq) or (fq < 0 < fp):
            t = fp/(fp - fq)
            out.append((P[0] + t*(Q[0] - P[0]), P[1] + t*(Q[1] - P[1])))
    return out


def area2(poly):
    return sum(poly[i][0]*poly[(i+1) % len(poly)][1] - poly[(i+1) % len(poly)][0]*poly[i][1]
               for i in range(len(poly)))


def selection_decide(inst, e):
    """independent decision: some branch selection leaves a nonempty polygon"""
    lo, hi = inst.wallbox(e)
    if lo > hi:
        return False, False
    rect = [(lo, lo), (hi, lo), (hi, hi), (lo, hi)]
    hps = inst.halfplanes(e)
    feas, posarea = False, False
    for sel in product(*hps):
        poly = rect
        for n, c in sel:
            poly = clip(poly, n, c)
            if not poly:
                break
        if poly:
            feas = True
            if area2(poly) > 0:
                posarea = True
                break
    return feas, posarea


# ---------------------------------------------------------------- P1
def poly_mul(p, q):
    r = [F(0)]*(len(p) + len(q) - 1)
    for i, x in enumerate(p):
        for j, y in enumerate(q):
            r[i + j] += x*y
    return r


def poly_add(p, q):
    n = max(len(p), len(q))
    return [(p[i] if i < len(p) else 0) + (q[i] if i < len(q) else 0) for i in range(n)]


def trim(p):
    p = list(p)
    while p and p[-1] == 0:
        p.pop()
    return p


def part1():
    half = F(1, 2)
    lhs6 = poly_add([0, F(3)], [x*half for x in poly_mul([1, -9], [1, 3])])
    need(trim(lhs6) == [half, 0, F(-27, 2)], 'Lemma 6 identity')
    lhs6p = poly_add([0, F(3, 2)], [x*half for x in poly_mul([1, -6], [1, 3])])
    need(trim(lhs6p) == [half, 0, F(-9)], "Lemma 6' identity")
    # sqrt2*rho < 3rho/2 <=> 2 < 9/4 ; 2sqrt2 rho < 3 rho <=> 8 < 9
    need(F(2) < F(9, 4) and F(8) < F(9), 'axis-error constants')

    rng = random.Random(610001)
    qs = [F(1, 3), F(1, 2), F(2, 7), F(0)]
    nearby = {}
    for q0 in qs:
        e0 = frame_q(q0)
        lst = []
        for num in range(-400, 401):
            e = frame_q(q0 + F(num, 40000))
            lst.append(e)
        nearby[q0] = (e0, lst)

    def inner_inside(actual_c, actual_u, ref_c, ref_u, side):
        # every vertex of Q(ref_c, ref_u, side) strictly inside Q(actual_c, actual_u, 1)
        for z in verts(ref_c, ref_u, side):
            d = (z[0] - actual_c[0], z[1] - actual_c[1])
            if not (abs(dot(d, actual_u)) < half and abs(dot(d, J(actual_u))) < half):
                return False
        return True

    rho = F(1, 100)
    tested = {"lemma6": 0, "lemma6prime": 0}
    for trial in range(1500):
        q0 = qs[trial % len(qs)]
        e0, lst = nearby[q0]
        cand = [e for e in lst if abs(e[0] - e0[0]) <= rho and abs(e[1] - e0[1]) <= rho]
        need(cand, 'nearby frames exist')
        eu = rng.choice(cand + [e0])
        p = (F(rng.randint(0, 400), 100), F(rng.randint(0, 400), 100))
        # Lemma 6' (no translation): actual centre within rho coordinatewise, corners included
        dx = rng.choice([-rho, rho, F(rng.randint(-100, 100), 100)*rho])
        dy = rng.choice([-rho, rho, F(rng.randint(-100, 100), 100)*rho])
        need(inner_inside((p[0] + dx, p[1] + dy), eu, p, e0, 1 - 6*rho), "Lemma 6' containment")
        tested["lemma6prime"] += 1
        # Lemma 6 (after translation the centre error is within 2 rho)
        need(inner_inside((p[0] + 2*dx, p[1] + 2*dy), eu, p, e0, 1 - 9*rho), 'Lemma 6 containment')
        tested["lemma6"] += 1
    # negative control: side 1 - rho with a diagonal (rho, rho) offset must fail on a
    # tilted frame (the offset projects to rho*(c+s) > rho on one axis)
    e45 = frame_q(F(2, 5))
    bad = inner_inside((rho, rho), e45, (F(0), F(0)), e45, 1 - rho)
    need(bad is False, 'negative control: side 1-rho with offset (rho,rho) must fail on a tilted frame')
    OUT['P1'] = {'lemma6_identity': '3r+(1-9r)(1+3r)/2 = 1/2-27r^2/2',
                 'lemma6prime_identity': '3r/2+(1-6r)(1+3r)/2 = 1/2-9r^2',
                 'random_containment_tests': tested, 'rho_used_for_random_tests': '1/100',
                 'negative_control_side_1_minus_rho_fails': True}


# ---------------------------------------------------------------- Q(sqrt d)
class QS:
    d = 79

    def __init__(self, r, s=0):
        self.r, self.s = F(r), F(s)

    def __add__(self, o):
        o = o if isinstance(o, QS) else QS(o)
        return QS(self.r + o.r, self.s + o.s)
    __radd__ = __add__

    def __neg__(self):
        return QS(-self.r, -self.s)

    def __sub__(self, o):
        return self + (-(o if isinstance(o, QS) else QS(o)))

    def __rsub__(self, o):
        return QS(o) - self

    def __mul__(self, o):
        o = o if isinstance(o, QS) else QS(o)
        return QS(self.r*o.r + self.d*self.s*o.s, self.r*o.s + self.s*o.r)
    __rmul__ = __mul__

    def __truediv__(self, o):
        o = o if isinstance(o, QS) else QS(o)
        nrm = o.r*o.r - self.d*o.s*o.s
        need(nrm != 0, 'division by zero in Q(sqrt d)')
        return self*QS(o.r/nrm, -o.s/nrm)

    def sign(self):
        r, s = self.r, self.s
        sr, ss = (r > 0) - (r < 0), (s > 0) - (s < 0)
        if ss == 0:
            return sr
        if sr == 0 or sr == ss:
            return ss if sr == 0 else sr
        c = r*r - self.d*s*s
        return sr if c > 0 else (ss if c < 0 else 0)

    def iszero(self):
        return self.r == 0 and self.s == 0


def part2():
    res = {}
    u = (F(3, 5), F(4, 5))
    Ju = J(u)
    ctr = (F(2), F(2))
    qb = u[1]/(1 + u[0])
    need(qb == F(1, 2), 'q_beta = 1/2')

    def strip(off):
        return Inst(4, 1, [((ctr[0] + off*u[0], ctr[1] + off*u[1]), u, 20),
                          ((ctr[0] - off*u[0], ctr[1] - off*u[1]), u, 20)])
    # geometry: the two side-20 obstacles cover every container point outside the strip
    for off, width in ((F(21, 2), F(1)), (F(20999, 2000), F(999, 1000)), (F(211, 20), F(11, 10))):
        need(2*(off - 10) == width, 'strip width')
        corners = [(F(0), F(0)), (F(4), F(0)), (F(0), F(4)), (F(4), F(4))]
        tu = [dot(z, Ju) - dot(ctr, Ju) for z in corners]
        # container Ju-extent plus moving circumradius (< 1) stays inside obstacle Ju-extent (+-10)
        need(max(abs(t) for t in tu) + 1 < 10, 'obstacles span the container in the Ju direction')
        su = [dot(z, u) - dot(ctr, u) for z in corners]
        need(min(su) - 1 > -(off + 10) and max(su) + 1 < off + 10, 'obstacles reach past the container')
    # C1+: q = 1/2 feasible, witness on segment 3x+4y=14; neighbours infeasible
    c1p = strip(F(21, 2))
    w = line_pair_decide(c1p, frame_q(F(1, 2)))
    need(w is not None and 3*w[0] + 4*w[1] == 14 and sat_vertices(c1p, w, frame_q(F(1, 2))),
         'C1+ feasible at q=1/2 with centre on the midline')
    ends = []
    for x0 in (F(7, 10), F(33, 10)):
        y0 = (14 - 3*x0)/4
        need(F(7, 10) <= y0 <= F(33, 10) and sat_vertices(c1p, (x0, y0), frame_q(F(1, 2))),
             'C1+ segment endpoints feasible')
        ends.append([str(x0), str(y0)])
    for q in (F(49, 100), F(51, 100), F(0), F(1, 4), F(3, 4)):
        e = frame_q(q)
        need(line_pair_decide(c1p, e) is None and selection_decide(c1p, e) == (False, False),
             f'C1+ infeasible at q={q}')
    need(selection_decide(c1p, frame_q(F(1, 2))) == (True, False), 'C1+ zero-area feasible set at q=1/2')
    res['C1+'] = {'witness_line_pair': [str(w[0]), str(w[1])], 'segment_ends': ends,
                  'infeasible_at': ['49/100', '51/100', '0', '1/4', '3/4'], 'zero_area_at_1/2': True}
    # C1-
    c1m = strip(F(20999, 2000))
    for q in (F(1, 2), F(0), F(49, 100)):
        e = frame_q(q)
        need(line_pair_decide(c1m, e) is None and selection_decide(c1m, e)[0] is False, 'C1- infeasible')
    res['C1-'] = 'infeasible at q in {1/2,0,49/100}; analytic: every unit square has width >= 1 > 999/1000 in direction u'
    # C2 endpoints in Q(sqrt79)
    s = QS(F(10, 21), F(-1, 21))
    need((21*s*s - 20*s + 1).iszero(), 's is a root of 21s^2-20s+1')
    need(s.sign() > 0 and (s - F(1, 10)).sign() < 0, '0 < s < 1/10')
    ct, st = (1 - s*s)/(1 + s*s), (2*s)/(1 + s*s)
    need((ct + st - F(11, 10)).iszero(), 'cos t* + sin t* = 11/10')
    need((ct*ct + st*st - 1).iszero(), 'unit')
    cb, sb = u
    for sg in (1, -1):
        qpm = (F(1, 2) + sg*s)/(1 - sg*s*F(1, 2))
        cq, sq = (1 - qpm*qpm)/(1 + qpm*qpm), (2*qpm)/(1 + qpm*qpm)
        need((cq - (cb*ct - sg*sb*st)).iszero() and (sq - (sb*ct + sg*cb*st)).iszero(),
             'q+- is tan((beta +- t*)/2)')
        need(qpm.sign() > 0 and (qpm - 1).sign() < 0, 'q+- inside (0,1)')
        # width across the strip at theta_+-: |<e,u>|+|<Je,u>| = cos t* + |sin t*| = 11/10 (contact)
        eu = cq*cb + sq*sb
        jeu = -sq*cb + cq*sb
        tot = (eu if eu.sign() >= 0 else -eu) + (jeu if jeu.sign() >= 0 else -jeu)
        need((tot - F(11, 10)).iszero(), 'exact contact width at q+-')
    qm = (F(1, 2) - s)/(1 + s*F(1, 2))
    qp = (F(1, 2) + s)/(1 - s*F(1, 2))
    c2 = strip(F(211, 20))
    probes = {}
    for q in (F(43, 100), F(44, 100), F(1, 2), F(56, 100), F(57, 100)):
        inside = (QS(q) - qm).sign() >= 0 and (qp - QS(q)).sign() >= 0
        e = frame_q(q)
        lp = line_pair_decide(c2, e)
        sel = selection_decide(c2, e)
        need((lp is not None) == inside == sel[0], f'C2 decision at q={q} matches [q-,q+]')
        if lp is not None:
            need(sat_vertices(c2, lp, e), 'C2 witness SAT')
        probes[str(q)] = inside
    res['C2'] = {'s': '(10-sqrt79)/21', 'q_minus': [str(qm.r), str(qm.s)], 'q_plus': [str(qp.r), str(qp.s)],
                 'probe_inside': probes}
    # C3 / C3-
    tiles = [((F(i) + F(1, 2), F(j) + F(1, 2)), (1, 0), 1) for i in range(5) for j in range(5) if (i, j) != (2, 2)]
    need(len(tiles) == 24, '24 tiles')
    c3 = Inst(5, 1, tiles)
    w = line_pair_decide(c3, frame_q(0))
    need(w == (F(5, 2), F(5, 2)) and sat_vertices(c3, w, frame_q(0)), 'C3 unique witness (5/2,5/2) at q=0')
    for q in (F(1, 100), F(1, 2), F(99, 100)):
        need(line_pair_decide(c3, frame_q(q)) is None, f'C3 infeasible at q={q}')
    c3m = Inst(5, F(1001, 1000), tiles)
    need(line_pair_decide(c3m, frame_q(0)) is None, 'C3- infeasible at q=0')
    res['C3'] = 'witness (5/2,5/2) at q=0; infeasible at q in {1/100,1/2,99/100}; C3- infeasible at q=0'
    # C4-: analytic inscribed-disk argument, exact: (4175/1000-4)^2 < 1/8
    need((F(4175, 1000) - 4)**2 < F(1, 8), 'C4-: diagonal inscribed-disk point stays below 4')
    grid = [((F(i) + F(1, 2), F(j) + F(1, 2)), (1, 0), 1) for i in range(4) for j in range(4)]
    c4 = Inst(F(4675, 1000), 1, grid)
    for q in (F(0), F(1, 2), F(1, 5)):
        need(line_pair_decide(c4, frame_q(q)) is None, f'C4- infeasible at q={q}')
    res['C4-'] = 'analytic proof checked; line-pair infeasible at q in {0,1/2,1/5}'
    OUT['P2'] = res


# ---------------------------------------------------------------- P3
FRAMES = [(F(1), F(0)), (F(3, 5), F(4, 5)), (F(4, 5), F(3, 5)), (F(5, 13), F(12, 13)),
          (F(12, 13), F(5, 13)), (F(8, 17), F(15, 17))]
QLIST = [F(0), F(1, 2), F(1, 3), F(2, 3), F(1, 5), F(3, 5), F(1, 4), F(2, 7)]


def part3():
    rng = random.Random(20260924)
    stats = {'instances': 0, 'feasible': 0, 'infeasible': 0, 'zero_area_feasible': 0, 'tight': 0}
    for it in range(600):
        m = rng.randint(1, 3)
        a = rng.choice([F(1), F(3, 4), F(1, 2), F(6, 5)])
        q = rng.choice(QLIST)
        e = frame_q(q)
        tight = it % 2 == 1
        obs = []
        if tight:
            L = rng.choice([F(2), F(5, 2), F(3)])
            h = hsup((F(1), F(0)), e, a)
            x0 = (rng.choice([h, L - h, L/2, h + F(1, 4)]), rng.choice([h, L - h, L/2]))
            dirs = rng.sample([e, (-e[0], -e[1]), J(e), (e[1], -e[0])], m)
            for d in dirs:
                u = rng.choice([e] + FRAMES)
                k = rng.choice([F(1), F(1, 2), F(3, 2)])
                gap = rng.choice([F(0), F(0), F(-1, 20), F(1, 20)])
                off = a/2 + hsup(d, u, k) + gap
                obs.append(((x0[0] + off*d[0], x0[1] + off*d[1]), u, k))
            if rng.random() < 0.5:
                L = 2*h + rng.choice([F(0), F(1, 10), F(1, 2), F(1)])
                obs = [((b[0] - x0[0] + h, b[1] - x0[1] + h), u, k) for b, u, k in obs]
            stats['tight'] += 1
        else:
            L = rng.choice([F(2), F(5, 2), F(3)])
            for _ in range(m):
                b = (F(rng.randint(0, 12*int(L)), 12), F(rng.randint(0, 12*int(L)), 12))
                obs.append((b, rng.choice(FRAMES), rng.choice([F(1), F(1, 2), F(3, 2), F(2)])))
        inst = Inst(L, a, obs)
        lp = line_pair_decide(inst, e)
        feas, pos = selection_decide(inst, e)
        need((lp is not None) == feas, f'P3 disagreement at instance {it}')
        if lp is not None:
            need(sat_vertices(inst, lp, e), f'P3 witness fails vertex SAT at instance {it}')
        stats['instances'] += 1
        stats['feasible' if feas else 'infeasible'] += 1
        if feas and not pos:
            stats['zero_area_feasible'] += 1
    need(stats['zero_area_feasible'] >= 5, 'enough zero-area (point/segment) feasible cases exercised')
    OUT['P3'] = stats


# ---------------------------------------------------------------- P4, P5
def dist2_point_square(P, b, u, k):
    d = (P[0] - b[0], P[1] - b[1])
    s, t = abs(dot(d, u)), abs(dot(d, J(u)))
    ex, ey = max(s - k/2, F(0)), max(t - k/2, F(0))
    return ex*ex + ey*ey


def dist2_point_box(P, K):
    (x0, x1), (y0, y1) = K
    dx = max(x0 - P[0], F(0), P[0] - x1)
    dy = max(y0 - P[1], F(0), P[1] - y1)
    return dx*dx + dy*dy


def boxes(L, a, obs, strict=True, n=20):
    out = []
    for i in range(n):
        for j in range(n):
            K = ((L*i/n, L*(i + 1)/n), (L*j/n, L*(j + 1)/n))
            if K[0][1] < a/2 or K[0][0] > L - a/2 or K[1][1] < a/2 or K[1][0] > L - a/2:
                continue
            corners = [(x, y) for x in K[0] for y in K[1]]
            skip = False
            for b, u, k in obs:
                ds = [dist2_point_square(c, b, u, k) for c in corners]
                if all((dd < a*a/4) if strict else (dd <= a*a/4) for dd in ds):
                    skip = True
                    break
            if not skip:
                out.append(K)
    return out


def part4():
    tiles = [((F(i) + F(1, 2), F(j) + F(1, 2)), (F(1), F(0)), F(1)) for i in range(5) for j in range(5) if (i, j) != (2, 2)]
    P = (F(5, 2), F(5, 2))
    res = {}
    for strict in (True, False):
        kept = boxes(F(5), F(1), tiles, strict)
        cont = [K for K in kept if K[0][0] <= P[0] <= K[0][1] and K[1][0] <= P[1] <= K[1][1]]
        res['strict' if strict else 'nonstrict'] = {'boxes_kept': len(kept), 'kept_boxes_containing_(5/2,5/2)': len(cont)}
    need(res['strict']['kept_boxes_containing_(5/2,5/2)'] == 4, 'strict test keeps the 4 boxes at the feasible point')
    need(res['nonstrict']['kept_boxes_containing_(5/2,5/2)'] == 0, 'non-strict test drops every box containing the only feasible centre')
    OUT['P4'] = res


def split_q(u):
    c, s = u
    for _ in range(4):
        if c > 0 and s >= 0:
            break
        c, s = -s, c  # quarter turn of the frame representative
    need(c > 0 and s >= 0, 'frame reduction')
    return None if s == 0 else s/(1 + c)


def count_triples(L, a, obs):
    L, a = F(L), F(a)
    kept = boxes(L, a, obs, True)
    total_all, total_np, near_hist = 0, 0, {}
    for K in kept:
        near = [(b, u, k) for b, u, k in obs if dist2_point_box(b, K) < (a + k)**2/2]
        near_hist[len(near)] = near_hist.get(len(near), 0) + 1
        splits = {split_q(u) for _, u, _ in near} - {None}
        nsec = 1 + len(splits)
        # normal classes: fixed direction (mod pi) or rotating class 'u'/'v'
        classes = ['fx'] * 4 + ['fy'] * 4  # walls and K sides
        for _, u, _ in near:
            key = split_q(u)  # reduced representative: labels are consistent across obstacles
            if key is None:
                classes += ['fx', 'fx', 'fy', 'fy']
            else:
                classes += [('f', key), ('f', key), ('fJ', key), ('fJ', key)]
            classes += ['ru', 'ru', 'rv', 'rv']
        nl = len(classes)
        cnt = {}
        for c in classes:
            cnt[c] = cnt.get(c, 0) + 1
        par = sum(v*(v - 1)//2 for v in cnt.values())
        total_all += nsec*nl*(nl - 1)//2
        total_np += nsec*(nl*(nl - 1)//2 - par)
    return {'boxes_kept': len(kept), 'near_count_histogram': {str(k): v for k, v in sorted(near_hist.items())},
            'triples_all_pairs': total_all, 'triples_nonparallel_pairs': total_np,
            'exceeds_3e5_cap': total_np > 300000}


def part5():
    root = HERE.parent / 'rotarc-audit' / 'inputs' / 'e1v.json'
    d = json.loads(root.read_text(encoding='utf-8'))
    L = F(d['L'])
    sq = [((F(s['x']), F(s['y'])), (F(s['cos']), F(s['sin'])), F(1)) for s in d['squares']]
    res = {}
    tiles = [((F(i) + F(1, 2), F(j) + F(1, 2)), (F(1), F(0)), F(1)) for i in range(5) for j in range(5) if (i, j) != (2, 2)]
    res['C3'] = count_triples(5, 1, tiles)
    for r in (0, 3, 15):
        res[f'C5_E1V_minus_{r}'] = count_triples(L, 1, [s for i, s in enumerate(sq) if i != r])
    res['I1_E1V_minus_15_a=1+1e-3'] = count_triples(L, 1 + F(1, 1000), [s for i, s in enumerate(sq) if i != 15])
    res['I1_full_E1V_a=1/8'] = count_triples(L, F(1, 8), sq)
    res['I1_full_E1V_a=3/4'] = count_triples(L, F(3, 4), sq)
    OUT['P5'] = res


def lcell_decide(inst, e, n):
    """FSX-P1 L-CELL at one fixed rational angle: per kept box, pairs of lines from
    walls, box sides and the 8 lines of each NEAR obstacle; candidate must lie in K."""
    walls = inst.wallbox(e)
    lo, hi = walls
    obs = inst.obs
    for K in boxes(inst.L, inst.a, obs, True, n):
        near = [o for o in obs if dist2_point_box(o[0], K) < (inst.a + o[2])**2/2]
        sub = Inst(inst.L, inst.a, near)
        hps = sub.halfplanes(e)
        lines = [((F(1), F(0)), lo), ((F(1), F(0)), hi), ((F(0), F(1)), lo), ((F(0), F(1)), hi),
                 ((F(1), F(0)), K[0][0]), ((F(1), F(0)), K[0][1]), ((F(0), F(1)), K[1][0]), ((F(0), F(1)), K[1][1])]
        lines += [l for hp in hps for l in hp]
        for (n1, c1), (n2, c2) in combinations(lines, 2):
            det = n1[0]*n2[1] - n1[1]*n2[0]
            if det == 0:
                continue
            x = ((c1*n2[1] - c2*n1[1])/det, (n1[0]*c2 - n2[0]*c1)/det)
            if not (K[0][0] <= x[0] <= K[0][1] and K[1][0] <= x[1] <= K[1][1]):
                continue
            if pred(x, walls, hps):
                need(sat_vertices(inst, x, e), 'L-CELL candidate must be feasible against ALL obstacles')
                return x, K
    return None, None


def part6():
    res = {}
    # C3 and C5 (E1V minus r at the removed pose's own angle) with the proposal's L/20 boxes
    tiles = [((F(i) + F(1, 2), F(j) + F(1, 2)), (F(1), F(0)), F(1)) for i in range(5) for j in range(5) if (i, j) != (2, 2)]
    x, K = lcell_decide(Inst(5, 1, tiles), frame_q(0), 20)
    need(x == (F(5, 2), F(5, 2)), 'L-CELL finds the C3 witness')
    root = HERE.parent / 'rotarc-audit' / 'inputs' / 'e1v.json'
    d = json.loads(root.read_text(encoding='utf-8'))
    L = F(d['L'])
    sq = [((F(s['x']), F(s['y'])), (F(s['cos']), F(s['sin'])), F(1)) for s in d['squares']]
    for r in (0, 3, 15):
        others = [s for i, s in enumerate(sq) if i != r]
        kept = boxes(L, F(1), others, True, 20)
        c = sq[r][0]
        need(any(K[0][0] <= c[0] <= K[0][1] and K[1][0] <= c[1] <= K[1][1] for K in kept),
             f'C5 r={r}: removed centre lies in a kept box')
        qr = split_q(sq[r][1])
        qr = F(0) if qr is None else qr
        e = frame_q(qr)
        x, K = lcell_decide(Inst(L, 1, others), e, 20)
        need(x is not None, f'C5 r={r}: L-CELL finds a feasible centre at the removed angle')
        res[f'C5_r{r}'] = {'q': str(qr), 'witness': [str(x[0]), str(x[1])]}
    # random differential: global line pairs (complete, cross-checked in P3) vs L-CELL boxes
    rng = random.Random(610006)
    st = {'instances': 0, 'feasible': 0, 'infeasible': 0, 'with_far_obstacles': 0}
    for it in range(120):
        L = F(3)
        a = rng.choice([F(1), F(1), F(5, 4), F(3, 4)])
        q = rng.choice(QLIST)
        e = frame_q(q)
        m = rng.randint(4, 9)
        obs = []
        if it % 2:
            h = hsup((F(1), F(0)), e, a)
            x0 = (rng.choice([h, L/2, L - h]), rng.choice([h, L/2, L - h]))
            for dd in rng.sample([e, (-e[0], -e[1]), J(e), (e[1], -e[0])], min(m, 4)):
                u = rng.choice([e] + FRAMES)
                k = rng.choice([F(1), F(1, 2)])
                off = a/2 + hsup(dd, u, k) + rng.choice([F(0), F(0), F(1, 20)])
                obs.append(((x0[0] + off*dd[0], x0[1] + off*dd[1]), u, k))
        while len(obs) < m:
            obs.append(((F(rng.randint(0, 36), 12), F(rng.randint(0, 36), 12)), rng.choice(FRAMES),
                        rng.choice([F(1), F(1, 2), F(3, 2)])))
        inst = Inst(L, a, obs)
        g = line_pair_decide(inst, e)
        x, K = lcell_decide(inst, e, 6)
        need((g is None) == (x is None), f'L-CELL differential disagreement at instance {it}')
        if K is not None and any(dist2_point_box(o[0], K) >= (a + o[2])**2/2 for o in obs):
            st['with_far_obstacles'] += 1
        st['instances'] += 1
        st['feasible' if g is not None else 'infeasible'] += 1
    need(st['feasible'] > 10 and st['infeasible'] > 10 and st['with_far_obstacles'] > 5, 'differential coverage')
    res['random_differential_boxes_6x6'] = st
    OUT['P6'] = res


if __name__ == '__main__':
    part1()
    print('P1 PASS')
    part2()
    print('P2 PASS')
    part3()
    print('P3 PASS', OUT['P3'])
    part4()
    print('P4 PASS', OUT['P4'])
    part5()
    print('P5 DONE', json.dumps({k: (v['boxes_kept'], v['triples_nonparallel_pairs']) for k, v in OUT['P5'].items()}))
    part6()
    print('P6 PASS', OUT['P6']['random_differential_boxes_6x6'])
    with (HERE / 'check_items_out.json').open('w', encoding='utf-8', newline='\n') as fh:
        fh.write(json.dumps(OUT, indent=1) + '\n')
    print('CHECK_ITEMS PASS')
