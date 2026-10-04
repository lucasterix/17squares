"""Exact kernel for TI.tex (transversal integrality of a same-orientation family), worker void-couple.

Everything here is exact (fractions.Fraction).  No float enters a decision; floats are produced only
by fl() for printing.  Self-contained: it reads the committed input packings directly and does not
import code of other workers.

Objects
-------
square   dict(i, cx, cy, c, s): closed unit square with centre (cx, cy) and edge directions
         (c, s), (-s, c); c^2 + s^2 = 1 exactly (asserted).
family   the squares whose orientation equals (c0, s0) modulo a quarter turn (exact equality).
lines    for a unit vector d (an edge direction of the family) and n = (-d_y, d_x): the lines
         l_w = {z : n.z = w}, parametrised by t = d.z (unit speed, so dA = dt dw).
"""
from fractions import Fraction as F
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..', '..'))
RUN1 = os.path.join(REPO, 'teams', 'team-b', 'runs', '20260922-01')
V = F(11689, 2500)


def fl(x, d=5):
    return f'{float(x):.{d}f}'


# ----------------------------------------------------------------------------- inputs
def load_e1v():
    """struct-extremal/e1v_certificate.json (committed at 8788a6b): centre + half-angle tangent r,
    (c, s) = ((1-r^2)/(1+r^2), 2r/(1+r^2))."""
    D = json.load(open(os.path.join(RUN1, 'struct-extremal', 'e1v_certificate.json'), encoding='utf-8'))
    assert F(D['V']) == V
    out = []
    for q in D['squares_E1V']:
        r = F(q['half_angle_tangent'])
        out.append(dict(i=q['i'], cx=F(q['cx']), cy=F(q['cy']), c=(1 - r * r) / (1 + r * r), s=2 * r / (1 + r * r)))
    return out


def load_e1r():
    """lp-branch/e1_rational_at_V.json (committed at 532630f): centre and exact (cos, sin)."""
    D = json.load(open(os.path.join(RUN1, 'lp-branch', 'e1_rational_at_V.json'), encoding='utf-8'))
    assert F(D['L']) == V
    return [dict(i=k, cx=F(q['x']), cy=F(q['y']), c=F(q['cos']), s=F(q['sin'])) for k, q in enumerate(D['squares'])]


# ----------------------------------------------------------------------------- geometry
def verts(q):
    """counter-clockwise vertices centre +- u/2 +- v/2, u = (c, s), v = (-s, c)."""
    cx, cy, c, s = q['cx'], q['cy'], q['c'], q['s']
    ux, uy, vx, vy = c / 2, s / 2, -s / 2, c / 2
    return [(cx - ux - vx, cy - uy - vy), (cx + ux - vx, cy + uy - vy),
            (cx + ux + vx, cy + uy + vy), (cx - ux + vx, cy - uy + vy)]


def is_unit(q):
    return q['c'] * q['c'] + q['s'] * q['s'] == 1


def same_orientation(q, c0, s0):
    """orientation equal to (c0, s0) modulo a quarter turn (exact)."""
    c, s = q['c'], q['s']
    return (c, s) in ((c0, s0), (-s0, c0), (-c0, -s0), (s0, -c0))


def classes(sq):
    """partition into exact orientation classes; returns list of (rep (c, s), [indices])."""
    out = []
    for k, q in enumerate(sq):
        for rep, idx in out:
            if same_orientation(q, *rep):
                idx.append(k)
                break
        else:
            out.append(((q['c'], q['s']), [k]))
    return out


def dot(a, b):
    return a[0] * b[0] + a[1] * b[1]


def sarea(P):
    s = F(0)
    for k in range(len(P)):
        x1, y1 = P[k]
        x2, y2 = P[(k + 1) % len(P)]
        s += x1 * y2 - x2 * y1
    return s / 2


def proj(P, n):
    vals = [dot(n, p) for p in P]
    return min(vals), max(vals)


def interiors_disjoint(P, Q):
    """convex polygons: interiors disjoint iff some edge normal separates them weakly."""
    for R in (P, Q):
        for k in range(len(R)):
            a, b = R[k], R[(k + 1) % len(R)]
            n = (b[1] - a[1], a[0] - b[0])
            p0, p1 = proj(P, n)
            q0, q1 = proj(Q, n)
            if p1 <= q0 or q1 <= p0:
                return True
    return False


def admissible(sq, L):
    Ps = [verts(q) for q in sq]
    if not all(is_unit(q) for q in sq):
        return False
    if any(not (0 <= x <= L and 0 <= y <= L) for P in Ps for (x, y) in P):
        return False
    return all(interiors_disjoint(Ps[i], Ps[j]) for i in range(len(Ps)) for j in range(i + 1, len(Ps)))


def chord(P, n, d, w):
    """closed chord of the convex polygon P on the line {n.z = w}, as a t-interval (t = d.z), for w
    strictly inside the n-range of P and different from every vertex value (asserted)."""
    ts = []
    m = len(P)
    for k in range(m):
        A, B = P[k], P[(k + 1) % m]
        fa, fb = dot(n, A) - w, dot(n, B) - w
        assert fa != 0 and fb != 0, 'line through a vertex'
        if (fa < 0) != (fb < 0):
            lam = fa / (fa - fb)
            ts.append(dot(d, A) + lam * (dot(d, B) - dot(d, A)))
    assert len(ts) == 2
    return (min(ts), max(ts))


# ----------------------------------------------------------------------------- the TI integral
def floor_int(x):
    """floor of a Fraction (exact)."""
    return x.numerator // x.denominator


def integrate_frac(l0, l1, wa, wb):
    """for the linear function l(w) on (wa, wb) with limits l(wa) = l0, l(wb) = l1:
    returns (int l, int floor(l)) over (wa, wb), exactly."""
    width = wb - wa
    tot = width * (l0 + l1) / 2
    lo, hi = min(l0, l1), max(l0, l1)
    ks = [k for k in range(floor_int(lo) + 1, floor_int(hi) + 1) if lo < k < hi] if hi > lo else []
    cuts = [wa] + sorted(wa + (k - l0) / (l1 - l0) * width for k in ks) + [wb]
    fl_int = F(0)
    for a, b in zip(cuts, cuts[1:]):
        if b <= a:
            continue
        mid = (a + b) / 2
        lm = l0 + (mid - wa) / width * (l1 - l0)
        fl_int += (b - a) * floor_int(lm)
    return tot, fl_int


def ti(sq, L, fam, d, cut=None, keep='above', record=False, wrange=None):
    """Transversal-integrality certificate (Theorem 1 of TI.tex).

    sq    : squares; fam: indices of the family (one exact orientation class);
    d     : unit edge direction of the family (lines are parallel to d);
    cut   : optional value h: the lines are restricted to {t > h} (keep='above') or {t < h}
            (keep='below'), t = d.z; the lemma then needs the cut points {t = h} to be interior to no
            family square (asserted exactly);
    wrange: optional (lo, hi): only the lines with lo < w < hi are used (w = n.z, n = (-d_y, d_x)).
    Returns dict(cert, actual, area, pieces) with exact Fractions:
      cert   = sum over pieces of int (|sigma| - floor |sigma|) dw
      actual = sum over pieces of int (|sigma| - n_F(sigma)) dw  (exact void of the swept region)
      area   = int sum |sigma| dw.
    Asserted on every piece: every family square meeting a component has a chord of length exactly 1
    inside that component, and n_F(sigma) <= floor |sigma| on the whole w-interval (the lemma)."""
    n = (-d[1], d[0])
    assert dot(d, d) == 1
    famset = set(fam)
    for k in fam:
        q = sq[k]
        assert (q['c'], q['s']) in ((d[0], d[1]), (-d[1], d[0]), (-d[0], -d[1]), (d[1], -d[0])), 'direction not a family edge direction'
    Ps = [verts(q) for q in sq]
    box = [(F(0), F(0)), (L, F(0)), (L, L), (F(0), L)]
    if cut is not None:
        for k in fam:
            t0, t1 = proj(Ps[k], d)
            assert not (t0 < cut < t1), f'cut line meets the interior of family square {k}'
    box_n = proj(box, n)
    bps = {dot(n, p) for P in Ps + [box] for p in P}
    if cut is not None:
        # the cut line {t = cut} meets polygon edges at points whose n-values are extra breakpoints
        for k, P in enumerate(Ps + [box]):
            if k < len(Ps) and k in famset:
                continue
            for j in range(len(P)):
                A, B = P[j], P[(j + 1) % len(P)]
                ta, tb = dot(d, A) - cut, dot(d, B) - cut
                if ta * tb < 0:
                    lam = ta / (ta - tb)
                    bps.add(dot(n, A) + lam * (dot(n, B) - dot(n, A)))
    if wrange is not None:
        bps |= {wrange[0], wrange[1]}
    bps = sorted(bps)
    res = dict(cert=F(0), actual=F(0), area=F(0), pieces=[])
    for wa, wb in zip(bps, bps[1:]):
        if wrange is not None and not (wrange[0] <= wa and wb <= wrange[1]):
            continue
        if wb <= box_n[0] or wa >= box_n[1]:
            continue
        w1, w2 = wa + (wb - wa) / 3, wa + 2 * (wb - wa) / 3
        comps_at = []
        for w in (w1, w2):
            cb = chord(box, n, d, w)
            obst = []
            for k, P in enumerate(Ps):
                if k in famset:
                    continue
                m0, m1 = proj(P, n)
                if m0 < w < m1:
                    a, b = chord(P, n, d, w)
                    obst.append((a, b, k))
            lo_lim, hi_lim = cb
            if cut is not None:
                assert cut != lo_lim and cut != hi_lim
                if keep == 'above':
                    obst.append((min(cb[0], cut) - 1, cut, 'cut'))
                else:
                    obst.append((cut, max(cb[1], cut) + 1, 'cut'))
            obst.sort(key=lambda o: (o[0], o[1]))
            comps, cur, cur_id = [], lo_lim, 'wall'
            for a, b, k in obst:
                if a > cur and cur < hi_lim:
                    comps.append((cur, min(a, hi_lim), cur_id, k if a < hi_lim else 'wall'))
                if b > cur:
                    cur, cur_id = b, k
            if cur < hi_lim:
                comps.append((cur, hi_lim, cur_id, 'wall'))
            comps_at.append([c for c in comps if c[1] > c[0]])
        C1, C2 = comps_at
        assert [c[2:] for c in C1] == [c[2:] for c in C2], 'component structure changed inside a breakpoint interval'
        C1 = [c[:2] for c in C1]
        C2 = [c[:2] for c in C2]
        # family chords at w1
        fch = []
        for k in fam:
            m0, m1 = proj(Ps[k], n)
            if m0 < w1 < m1:
                assert m0 <= wa and wb <= m1
                a, b = chord(Ps[k], n, d, w1)
                assert b - a == 1, 'family chord is not of length 1'
                fch.append((k, a, b))
        for (a1, b1), (a2, b2) in zip(C1, C2):
            # linear extrapolation of the end points to wa, wb
            def ext(v1, v2, w):
                return v1 + (w - w1) * (v2 - v1) / (w2 - w1)
            la = ext(b1, b2, wa) - ext(a1, a2, wa)
            lb = ext(b1, b2, wb) - ext(a1, a2, wb)
            inside = [k for k, a, b in fch if a1 <= a and b <= b1]
            partial = [k for k, a, b in fch if (a < b1 and b > a1) and not (a1 <= a and b <= b1)]
            assert not partial, f'family chord crosses a component end {partial}'
            nf = len(inside)
            assert min(la, lb) >= nf, 'LEMMA VIOLATED: more unit chords than floor(|sigma|)'
            A, FL = integrate_frac(la, lb, wa, wb)
            cert = A - FL
            act = A - nf * (wb - wa)
            assert cert <= act
            res['cert'] += cert
            res['actual'] += act
            res['area'] += A
            if record:
                res['pieces'].append(dict(wa=wa, wb=wb, ends=(a1, b1), la=la, lb=lb, nf=nf, fam=inside,
                                          cert=cert, actual=act))
    return res


# ----------------------------------------------------------------------------- helpers for reports
def orient_dirs(rep):
    c, s = rep
    return (c, s), (-s, c)


def slide(q, dist, direction):
    """translate square q by dist * direction (exact)."""
    return dict(q, cx=q['cx'] + dist * direction[0], cy=q['cy'] + dist * direction[1])


def overlap_interval(P, Q, u):
    """open interval (a, b) of t for which int(P + t u) meets int(Q) (convex polygons, exact);
    None if empty.  Separating-axis theorem over the edge normals of P and Q."""
    lo, hi = None, None
    for R in (P, Q):
        for k in range(len(R)):
            A, B = R[k], R[(k + 1) % len(R)]
            n = (B[1] - A[1], A[0] - B[0])
            p0, p1 = proj(P, n)
            q0, q1 = proj(Q, n)
            kk = dot(n, u)
            if kk == 0:
                if p1 <= q0 or q1 <= p0:
                    return None
                continue
            a, b = (q0 - p1) / kk, (q1 - p0) / kk
            if kk < 0:
                a, b = b, a
            lo = a if lo is None else max(lo, a)
            hi = b if hi is None else min(hi, b)
    if lo is None:
        return (None, None)
    return (lo, hi) if lo < hi else None


def free_slide_range(sq, k, u, L):
    """exact closed interval [tmin, tmax] of t with 0 in it such that moving square k by t u keeps
    the packing admissible (other squares fixed; container [0, L]^2)."""
    P = verts(sq[k])
    tmin, tmax = None, None
    for j, q in enumerate(sq):
        if j == k:
            continue
        iv = overlap_interval(P, verts(q), u)
        if iv is None:
            continue
        a, b = iv
        assert not (a < 0 < b), 'already overlapping'
        if b <= 0:
            tmin = b if tmin is None else max(tmin, b)
        else:
            tmax = a if tmax is None else min(tmax, a)
    for axis in (0, 1):
        vals = [p[axis] for p in P]
        if u[axis] != 0:
            t1, t2 = (0 - min(vals)) / u[axis], (L - max(vals)) / u[axis]
            if u[axis] < 0:
                t1, t2 = t2, t1
            tmin = t1 if tmin is None else max(tmin, t1)
            tmax = t2 if tmax is None else min(tmax, t2)
    return tmin, tmax
