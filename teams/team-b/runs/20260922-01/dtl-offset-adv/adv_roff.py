#!/usr/bin/env python
"""adv_roff.py -- independent exact checker for R_off configurations (worker dtl-offset-adv).

Written from the definitions in OFFSET.tex (Def. of R_off, Section 5; R4' of Section 7);
imports nothing from dtl-offset. Python 3.12 stdlib, Fraction arithmetic only (floats
appear only in printed summaries). Never run with -O.

Usage:
  python adv_roff.py FILE [--anchor] [--signs] [--expect-packing] [--e1dist]

Checks (all exact):
  tilts   cos^2+sin^2 = 1; half-angle formulas when a tangent is stored.
  R1      every vertex of every square in [0,L]^2.
  R2      sum of interior chords <= section for EVERY real offset, normals
          (1,0),(0,1),(1,1),(1,-1): evaluated at the two one-sided limits of every
          open interval between consecutive vertex projections (argument in AUDIT.md).
  R3/R5   the 9 piece pairs (O,Z,D) x (O,Z,D) of every pair of different squares have
          intersection of area 0 (exact clipping); cross-checked by a separating axis.
  R4'     anchoring over every real offset: breakpoints = vertex projections of squares,
          pieces and B; anchor order fixed at the interval midpoint, greedy leftmost
          placement at both one-sided limits (convexity argument in AUDIT.md).
  overlap exact rational point strictly inside two squares (per sign pattern with --signs).
"""
from fractions import Fraction as F
import json
import sys
import itertools

H = F(1, 2)
NORMALS = [(1, 0), (0, 1), (1, 1), (1, -1)]


# ---------------------------------------------------------------- input
def load(path):
    with open(path, encoding='utf-8') as fh:
        d = json.load(fh)
    sq = []
    if 'squares_E1V' in d:                     # struct-extremal/e1v_certificate.json
        L = F(d['V'])
        for s in d['squares_E1V']:
            t = F(s['half_angle_tangent'])
            den = 1 + t * t
            sq.append(dict(cx=F(s['cx']), cy=F(s['cy']), c=(1 - t * t) / den,
                           s=2 * t / den, t=t))
        return L, sq, d
    L = F(d['L'])
    for s in d['squares']:
        e = dict(cx=F(s['x']), cy=F(s['y']), c=F(s['cos']), s=F(s['sin']))
        if 'half_angle_tangent' in s:
            e['t'] = F(s['half_angle_tangent'])
        sq.append(e)
    return L, sq, d


# ---------------------------------------------------------------- polygons
def square_poly(q):
    cx, cy, c, s = q['cx'], q['cy'], q['c'], q['s']
    return [(cx + c * u - s * v, cy + s * u + c * v)
            for (u, v) in [(-H, -H), (H, -H), (H, H), (-H, H)]]      # CCW


def clip(poly, a, b, rhs):
    """Keep {a x + b y <= rhs} of a convex polygon (Sutherland-Hodgman, exact)."""
    out = []
    n = len(poly)
    for k in range(n):
        P = poly[k]
        Q = poly[(k + 1) % n]
        fp = a * P[0] + b * P[1] - rhs
        fq = a * Q[0] + b * Q[1] - rhs
        if fp <= 0:
            out.append(P)
        if (fp < 0 < fq) or (fq < 0 < fp):
            lam = fp / (fp - fq)
            out.append((P[0] + lam * (Q[0] - P[0]), P[1] + lam * (Q[1] - P[1])))
    res = []
    for p in out:
        if not res or res[-1] != p:
            res.append(p)
    while len(res) > 1 and res[0] == res[-1]:
        res.pop()
    return res


def area2(poly):
    n = len(poly)
    if n < 3:
        return F(0)
    return sum(poly[k][0] * poly[(k + 1) % n][1] - poly[(k + 1) % n][0] * poly[k][1]
               for k in range(n))


def halfplanes(poly):
    """Edges of a CCW convex polygon as (a,b,rhs) with interior a x + b y <= rhs."""
    hp = []
    n = len(poly)
    for k in range(n):
        P = poly[k]
        Q = poly[(k + 1) % n]
        a = Q[1] - P[1]
        b = -(Q[0] - P[0])
        hp.append((a, b, a * P[0] + b * P[1]))
    return hp


def intersect(P, R):
    out = P
    for (a, b, r) in halfplanes(R):
        out = clip(out, a, b, r)
        if len(out) < 3:
            return out
    return out


def sat_separated(P, R):
    for poly in (P, R):
        for (a, b, _) in halfplanes(poly):
            vp = [a * x + b * y for (x, y) in P]
            vr = [a * x + b * y for (x, y) in R]
            if max(vp) <= min(vr) or max(vr) <= min(vp):
                return True
    return False


def rho_of(q):
    C, S = abs(q['c']), abs(q['s'])
    return (C + S) / 2 - abs(C - S) * C * S


def rd_of(q):
    C, S = abs(q['c']), abs(q['s'])
    Cm, Sm = max(C, S), min(C, S)
    return Cm - Sm * (Cm * Cm - Sm * Sm)


def pieces(q):
    """O = Q cap mirror(Q), Z = Q cap (c+[-rho,rho]^2), D = Q cap {|u+v|,|u-v| <= r_d}."""
    cx, cy, c, s = q['cx'], q['cy'], q['c'], q['s']
    Qp = square_poly(q)
    O = Qp
    for (a, b) in [(c, -s), (-c, s), (s, c), (-s, -c)]:        # normals of c + R_{-theta} Q
        O = clip(O, a, b, a * cx + b * cy + H)
    rho = rho_of(q)
    Z = Qp
    for (a, b) in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
        Z = clip(Z, a, b, a * cx + b * cy + rho)
    rd = rd_of(q)
    D = Qp
    for (a, b) in [(1, 1), (-1, -1), (1, -1), (-1, 1)]:
        D = clip(D, a, b, a * cx + b * cy + rd)
    for P in (O, Z, D):
        assert area2(P) > 0, 'degenerate piece'
    return {'O': O, 'Z': Z, 'D': D}


def strictly_inside(p, q):
    dx, dy = p[0] - q['cx'], p[1] - q['cy']
    f1 = q['c'] * dx + q['s'] * dy
    f2 = -q['s'] * dx + q['c'] * dy
    return abs(f1) < H and abs(f2) < H


# ---------------------------------------------------------------- chords
def proj(p, n):
    return n[0] * p[0] + n[1] * p[1]


def dproj(p, n):
    return -n[1] * p[0] + n[0] * p[1]


def lohi(poly, n, t):
    """Closed chord of poly on {<v,n> = t} in the parameter u = <v,(-n2,n1)>."""
    us = []
    m = len(poly)
    for k in range(m):
        P = poly[k]
        Q = poly[(k + 1) % m]
        pn = proj(P, n) - t
        qn = proj(Q, n) - t
        if pn == 0:
            us.append(dproj(P, n))
        if (pn < 0 < qn) or (qn < 0 < pn):
            lam = pn / (pn - qn)
            us.append(dproj(P, n) + lam * (dproj(Q, n) - dproj(P, n)))
    if not us:
        return None
    return min(us), max(us)


def support(poly, n):
    v = [proj(p, n) for p in poly]
    return min(v), max(v)


# ---------------------------------------------------------------- checks
def check_tilts(sq):
    for i, q in enumerate(sq):
        assert q['c'] ** 2 + q['s'] ** 2 == 1, ('not a rotation', i)
        if 't' in q:
            t = q['t']
            assert q['c'] == (1 - t * t) / (1 + t * t) and q['s'] == 2 * t / (1 + t * t), i
    return True


def check_R1(L, polys):
    m = min(min(x, y, L - x, L - y) for P in polys for (x, y) in P)
    return m >= 0, m


def check_R2(L, polys):
    B = [(F(0), F(0)), (L, F(0)), (L, L), (F(0), L)]
    worst = None
    for n in NORMALS:
        sup = [support(P, n) for P in polys]
        aB, bB = support(B, n)
        T = sorted(set([proj(p, n) for P in polys for p in P] + [proj(p, n) for p in B]))
        for t0, t1 in zip(T, T[1:]):
            if t0 < aB or t1 > bB:
                continue
            act = [i for i, (a, b) in enumerate(sup) if a <= t0 and t1 <= b]
            for t in (t0, t1):
                s = sum((lambda lh: lh[1] - lh[0])(lohi(polys[i], n, t)) for i in act)
                lb = lohi(B, n, t)
                G = s - (lb[1] - lb[0])
                nontriv = len(act) > 0
                if nontriv and (worst is None or G > worst[0]):
                    worst = (G, n, t, len(act))
                if nontriv and G > 0:
                    return False, (G, n, t, act)
    return True, worst


def check_R5(sq, pcs, sat=True):
    names = ['O', 'Z', 'D']
    bad = []
    npairs = 0
    for i, j in itertools.combinations(range(len(sq)), 2):
        for a in names:
            for b in names:
                P, R = pcs[i][a], pcs[j][b]
                I = intersect(P, R)
                ar = area2(I)
                npairs += 1
                disj = (ar == 0)
                if sat:
                    assert sat_separated(P, R) == disj, ('SAT/area disagree', i, j, a, b)
                if not disj:
                    bad.append((i, j, a, b, float(ar) / 2))
    return len(bad) == 0, bad, npairs


def find_overlaps(sq, first_only=False, prefer=()):
    pairs = list(prefer) + [p for p in itertools.combinations(range(len(sq)), 2)
                            if p not in prefer]
    polys = [square_poly(q) for q in sq]
    found = []
    for i, j in pairs:
        dx = float(sq[i]['cx'] - sq[j]['cx'])
        dy = float(sq[i]['cy'] - sq[j]['cy'])
        if dx * dx + dy * dy > 2.1:            # float prefilter only (circumradius 0.7072)
            continue
        I = intersect(polys[i], polys[j])
        if area2(I) > 0:
            p = (sum(v[0] for v in I) / len(I), sum(v[1] for v in I) / len(I))
            assert strictly_inside(p, sq[i]) and strictly_inside(p, sq[j])
            found.append((i, j, p))
            if first_only:
                return found
    return found


def check_R4(L, sq, polys, pcs):
    B = [(F(0), F(0)), (L, F(0)), (L, L), (F(0), L)]
    worst = None
    nint = 0
    for n in NORMALS:
        aB, bB = support(B, n)
        psup = [{k: support(P, n) for k, P in pcs[i].items()} for i in range(len(sq))]
        pts = [proj(p, n) for P in polys for p in P] + [proj(p, n) for p in B]
        for i in range(len(sq)):
            for P in pcs[i].values():
                pts += [proj(p, n) for p in P]
        T = sorted(set(pts))
        for t0, t1 in zip(T, T[1:]):
            if t0 < aB or t1 > bB:
                continue
            nint += 1
            items = []
            for i in range(len(sq)):
                act = [k for k, (a, b) in psup[i].items() if a <= t0 and t1 <= b]
                if act:
                    items.append((i, act))
            if not items:
                continue

            def anchor(i, act, t):
                ch = [lohi(pcs[i][k], n, t) for k in act]
                return min(c[0] for c in ch), max(c[1] for c in ch)
            mid = (t0 + t1) / 2
            order = sorted(items, key=lambda it: anchor(it[0], it[1], mid))
            for t in (t0, t1):
                s0, s1 = lohi(B, n, t)
                x = s0
                for (i, act) in order:
                    lo, hi = anchor(i, act, t)
                    qlo, qhi = lohi(polys[i], n, t)
                    ln = qhi - qlo
                    xi = max(x, hi - ln)
                    sl = lo - xi
                    if worst is None or sl < worst[0]:
                        worst = (sl, n, t, i)
                    x = xi + ln
                sl = s1 - x
                if worst is None or sl < worst[0]:
                    worst = (sl, n, t, 'end')
    return worst[0] >= 0, worst, nint


def e1_distance(sq, e1path):
    with open(e1path, encoding='utf-8') as fh:
        e1 = json.load(fh)['squares']
    best = F(0)
    for q, e in zip(sq, e1):
        tw = q['s'] / (1 + q['c'])                  # tan(theta_W / 2), exact
        te = F(e['sin']) / (1 + F(e['cos']))         # from 60-digit decimals
        lo = min(abs(tw), abs(te))
        if tw * te < 0:
            lo = F(0)
        # |theta_W - theta_E| <= 2 |tw - te| / (1 + lo^2)  (mean value theorem on 2 atan)
        b = 2 * abs(tw - te) / (1 + lo * lo)
        best = max(best, b)
    return best


# ---------------------------------------------------------------- main
def main():
    args = sys.argv[1:]
    path = args[0]
    L, sq, raw = load(path)
    print('file', path, ' L =', L, '=', float(L), ' squares:', len(sq))
    check_tilts(sq)
    print('tilts: rotations exact (cos^2+sin^2=1; half-angle formulas where stored)')
    polys = [square_poly(q) for q in sq]
    pcs = [pieces(q) for q in sq]
    r1, m1 = check_R1(L, polys)
    print('R1', r1, ' min wall clearance', float(m1))
    r2, w2 = check_R2(L, polys)
    print('R2', r2, ' max over one-sided limits with >=1 active square of (sum chi - S):', float(w2[0]), 'at n', w2[1],
          't', float(w2[2]), 'active', w2[3])
    r5, bad, npairs = check_R5(sq, pcs)
    print('R3/R5', r5, ' piece pairs checked', npairs, ' violations', len(bad))
    for b in bad[:6]:
        print('   positive-area piece pair: squares', b[0], b[1], 'pieces', b[2], b[3], 'area', b[4])
    ok = r1 and r2 and r5
    if '--anchor' in args:
        r4, w4, nint = check_R4(L, sq, polys, pcs)
        print("R4'", r4, ' min greedy slack', w4[0], '~', float(w4[0]), 'at n', w4[1], 't',
              float(w4[2]), 'item', w4[3], ' intervals', nint)
    ov = find_overlaps(sq)
    print('overlapping pairs at stored signs:', [(i, j) for (i, j, p) in ov])
    if '--expect-packing' in args:
        verdict = ok and not ov
        print('ADV CONTROL:', 'PACKING, SATISFIES R_off' if verdict else 'FAILED')
        return
    if '--signs' in args:
        tilted = [i for i, q in enumerate(sq) if q['s'] != 0]
        prefer = [(i, j) for (i, j, p) in ov]
        allover = True
        for signs in itertools.product([1, -1], repeat=len(tilted)):
            sq2 = [dict(q) for q in sq]
            for i, sg in zip(tilted, signs):
                sq2[i]['s'] = sg * sq[i]['s']
                sq2[i].pop('t', None)
            f = find_overlaps(sq2, first_only=True, prefer=prefer)
            if not f:
                allover = False
                print('   sign pattern WITHOUT overlap:', signs)
        print('sign patterns:', 2 ** len(tilted), ' all non-packings:', allover)
    if '--e1dist' in args:
        b = e1_distance(sq, '../../../../../archive/legacy_workspace/candidate_data.json')
        print('max |theta - theta_E1| <=', float(b), 'rad =', float(b) * 57.29577951308232, 'deg')
    if ok:
        print('ADV VERDICT: R_off (R1,R2,R3,R5) HOLDS;', 'NOT A PACKING' if ov else 'PACKING')
    else:
        print('ADV VERDICT: NOT AN R_off CONFIGURATION')


if __name__ == '__main__':
    main()
