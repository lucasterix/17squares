"""Exact certificate for Theorem R3 of H16_v2.tex (H16 for all tilts <= t0, t0 ~ 5.79 deg). VERSION 2.

Version 2 (2026-09-23) of r3_certificate.py at producer commit 370fcae (Team A note N1):
identical logic, except that every `assert` is replaced by an explicit check
`if not (...): raise CertificateError(...)`, so that `python -O` cannot skip a check.  The
PASS line carries "(v2)"; a failed check prints "R3 CERTIFICATE FAIL (v2): ..." and the
exit status is 1.  Mechanical equivalence with v1: tests/check_v2_equivalence.py.
(v1 docstring said "t0 ~ 5.78 deg"; t0 = 5.7912 deg.)

Exact rational arithmetic only (fractions.Fraction).  Floats are used only to CHOOSE
which octagon vertex / which candidate to try (any choice is valid; every decision that
matters is an exact inequality between Fractions).

Setting (H16_v2.tex, Sections 3-4; lemma letters A-F as in the compiled PDF).  Container [0,L]^2, L = V = 11689/2500, width bound
w0 (every square has width in [1, w0]).  With A = w0 - (w0^2-1)/2 and l = 1 + w0 - w0^2:
    T_k  = (L - A - (4-k) l, A + (k-1) l)   (tight sets)
    A0_k = (L - 5 + k, k)                   (loose sets),   k = 1..4.
Lemma C (grid covering) + Lemma D (structure): for every k, j the open octagon
    O_kj = conv( T_k x A0_j  u  A0_k x T_j )
lies in the interior of one square Q_kj.  Lemma E (combined point): if Q_kj has tilt theta
(|theta| <= t0), then for ANY two vertices P, P' of O_kj the point
    q = (P.u) u + (P'.u') u',   u = (cos theta, sin theta), u' = (-sin theta, cos theta),
lies in Q_kj.  Lemma F (junctions): a free disk centre p lies in some G_i x G_j
(closed gaps of the A0 sets), clipped to [1/2, L-1/2]^2.
This script proves: for every junction and every p in it, there is a square index kj and a
vertex choice such that for EVERY theta in [-t0, t0] the point q_kj(theta) is at distance
< 1/2 from p.  Tilt range: theta = 2 atan(h), |h| <= h0 with width(h0) >= w0 (exact), split
into 2N subintervals; on each, s^2 and s*c are enclosed exactly by monotonicity and
q - Z = (a1 + (b1-a1) s^2 + (a2-b2) sc,  b2 + (a2-b2) s^2 + (a1-b1) sc)
(a = P - Z, b = P' - Z, Z the octagon's bounding-box corner) is enclosed in a rational box.
A cell C of a junction is accepted for candidate (kj, corner) iff for every theta-interval
the maximal distance between C and the enclosing box is < 1/2 (checked on squared
coordinates, exactly).

usage (repository root):
  python teams/team-b/runs/20260923-01/h16/r3_certificate_v2.py            # theorem + controls
  python teams/team-b/runs/20260923-01/h16/r3_certificate_v2.py control <exact.json>
Expected last line of the default run: R3 CERTIFICATE PASS (v2)
"""
import json
import math
import os
import sys
from fractions import Fraction as F


class CertificateError(Exception):
    """raised by every explicit check (v2: replaces assert; python -O cannot skip it)"""

V = F(11689, 2500)
W = F(2289, 2000)
HALF = F(1, 2)
QUARTER = F(1, 4)

CORNERS = ('NE', 'NW', 'SW', 'SE')


# ---------------------------------------------------------------- basic sets
def sets(w, L):
    A = w - (w * w - 1) / 2
    l = 1 + w - w * w
    T = [(L - A - (4 - k) * l, A + (k - 1) * l) for k in range(1, 5)]
    A0 = [(L - 5 + k, F(k)) for k in range(1, 5)]
    return A, l, T, A0


def check_sets(w, L):
    """exact hypotheses of Lemmas C, D, F: T_k nonempty, T_k inside A0_k, T-gaps < 1"""
    A, l, T, A0 = sets(w, L)
    if not (w >= 1 and l > 0):
        raise CertificateError('check failed: w >= 1 and l > 0')
    if not (all(a < b for a, b in T)):
        raise CertificateError('some T_k is empty')
    if not (all(c <= a and b <= d for (a, b), (c, d) in zip(T, A0))):
        raise CertificateError('check failed: all(c <= a and b <= d for (a, b), (c, d) in zip(T, A0))')
    Tg = [(F(0), T[0][0])] + [(T[i][1], T[i + 1][0]) for i in range(3)] + [(T[3][1], L)]
    if not (all(a <= b for a, b in Tg)):
        raise CertificateError('check failed: all(a <= b for a, b in Tg)')
    if not (all(b - a < 1 for a, b in Tg)):
        raise CertificateError('a gap of T has length >= 1')
    return A, l, T, A0


def octagon(T, A0, k, j):
    """closed octagon vertices of O_kj (0-based k, j)"""
    a, b = T[k]
    al, be = A0[k]
    c, d = T[j]
    ga, de = A0[j]
    return [(b, de), (be, d), (a, de), (al, d), (al, c), (a, ga), (b, ga), (be, c)]


def corner_point(A0, k, j, ct):
    al, be = A0[k]
    ga, de = A0[j]
    return {'NE': (be, de), 'NW': (al, de), 'SW': (al, ga), 'SE': (be, ga)}[ct]


# ---------------------------------------------------------------- tilt intervals
def cs_of_h(h):
    d = 1 + h * h
    return (1 - h * h) / d, 2 * h / d


def width_of_h(h):
    c, s = cs_of_h(h)
    return abs(c) + abs(s)


def find_h0(w0):
    """rational h0 with width(h0) >= w0 (exact), h0 close to tan(t0/2), h0 < 2/5 < tan(pi/8)"""
    t0 = math.asin(float(w0) / math.sqrt(2)) - math.pi / 4
    h0 = F(math.tan(t0 / 2)).limit_denominator(10 ** 6)
    while width_of_h(h0) < w0:
        h0 += F(1, 10 ** 6)
    if not (0 <= h0 < F(2, 5)):
        raise CertificateError('check failed: 0 <= h0 < F(2, 5)')
    return h0


def tilt_intervals(h0, N):
    hs = [h0 * i / N for i in range(-N, N + 1)]
    out = []
    for h1, h2 in zip(hs, hs[1:]):
        c1, s1 = cs_of_h(h1)
        c2, s2 = cs_of_h(h2)
        # |theta| < pi/4 on the whole range: s^2 monotone on each side of 0, s*c increasing
        S2 = (min(s1 * s1, s2 * s2), max(s1 * s1, s2 * s2))
        if not (h1 >= 0 or h2 <= 0):
            raise CertificateError('check failed: h1 >= 0 or h2 <= 0')
        SC = (s1 * c1, s2 * c2)
        if not (SC[0] <= SC[1]):
            raise CertificateError('check failed: SC[0] <= SC[1]')
        thm = 2 * math.atan(float((h1 + h2) / 2))
        out.append((h1, h2, S2, SC, thm))
    return out


def imul(k, I):
    a, b = k * I[0], k * I[1]
    return (a, b) if a <= b else (b, a)


def iadd(*Is):
    return (sum(I[0] for I in Is), sum(I[1] for I in Is))


def choose(verts, ct, thm):
    """float choice of the two vertices (any choice is valid)"""
    c, s = math.cos(thm), math.sin(thm)
    pu = [float(x) * c + float(y) * s for x, y in verts]
    pv = [-float(x) * s + float(y) * c for x, y in verts]
    fu = max if ct in ('NE', 'SE') else min
    fv = max if ct in ('NE', 'NW') else min
    ia = pu.index(fu(pu))
    ib = pv.index(fv(pv))
    return verts[ia], verts[ib]


def enclosures(T, A0, ints):
    """rational boxes S[(k,j,ct)][m] containing q_kj^ct(theta) for theta in interval m"""
    S = {}
    for k in range(4):
        for j in range(4):
            verts = octagon(T, A0, k, j)
            for ct in CORNERS:
                Z = corner_point(A0, k, j, ct)
                boxes = []
                for (h1, h2, S2, SC, thm) in ints:
                    Pa, Pb = choose(verts, ct, thm)
                    a1, a2 = Pa[0] - Z[0], Pa[1] - Z[1]
                    b1, b2 = Pb[0] - Z[0], Pb[1] - Z[1]
                    X = iadd((Z[0] + a1, Z[0] + a1), imul(b1 - a1, S2), imul(a2 - b2, SC))
                    Y = iadd((Z[1] + b2, Z[1] + b2), imul(a2 - b2, S2), imul(a1 - b1, SC))
                    boxes.append((X, Y))
                S[(k, j, ct)] = boxes
    return S


def cell_ok(cell, boxes):
    x0, x1, y0, y1 = cell
    for (X, Y) in boxes:
        dx = max(abs(x1 - X[0]), abs(X[1] - x0))
        dy = max(abs(y1 - Y[0]), abs(Y[1] - y0))
        if dx * dx + dy * dy >= QUARTER:
            return False
    return True


def cover(cell, cands, S, depth, maxdepth, stats):
    for key in cands:
        if cell_ok(cell, S[key]):
            stats['cells'] += 1
            stats['used'].add(key)
            return True
    if depth >= maxdepth:
        stats['fail'] = cell
        return False
    x0, x1, y0, y1 = cell
    xm, ym = (x0 + x1) / 2, (y0 + y1) / 2
    return all(cover(c, cands, S, depth + 1, maxdepth, stats)
               for c in ((x0, xm, y0, ym), (xm, x1, y0, ym), (x0, xm, ym, y1), (xm, x1, ym, y1)))


def junction_gaps(A0, L):
    return [(F(0), A0[0][0])] + [(A0[i][1], A0[i + 1][0]) for i in range(3)] + [(A0[3][1], L)]


def certify(w0, L=V, N=16, maxdepth=10, verbose=True):
    A, l, T, A0 = check_sets(w0, L)
    h0 = find_h0(w0)
    ints = tilt_intervals(h0, N)
    S = enclosures(T, A0, ints)
    G = junction_gaps(A0, L)
    total = 0
    for i in range(5):
        for j in range(5):
            x0, x1 = max(G[i][0], HALF), min(G[i][1], L - HALF)
            y0, y1 = max(G[j][0], HALF), min(G[j][1], L - HALF)
            if x0 > x1 or y0 > y1:
                continue
            cx, cy = float(x0 + x1) / 2, float(y0 + y1) / 2
            cands = sorted(S.keys(), key=lambda key: math.hypot(
                float(corner_point(A0, key[0], key[1], key[2])[0]) - cx,
                float(corner_point(A0, key[0], key[1], key[2])[1]) - cy))[:8]
            stats = {'cells': 0, 'used': set()}
            if not cover((x0, x1, y0, y1), cands, S, 0, maxdepth, stats):
                if verbose:
                    print('  junction', (i, j), 'NOT covered near', [float(v) for v in stats['fail']])
                return False, {'h0': h0}
            total += stats['cells']
    return True, {'h0': h0, 'cells': total, 'N': N}


# ---------------------------------------------------------------- consistency control on actual configurations
def point_in_square(z, sq):
    x, y, c, s = sq
    rx, ry = z[0] - x, z[1] - y
    return abs(rx * c + ry * s) <= HALF and abs(-rx * s + ry * c) <= HALF


def control_config(L, squares, disk, verbose=True):
    """squares: list of (x, y, c, s) exact; checks the NECESSARY conditions of Lemmas D-F at the
    configuration's own L and w0 = its maximal width: each closed octagon O_kj inside one square,
    the 16 assigned squares distinct, and the disk centre at distance >= 1/2 from every
    q_kj^ct(theta_kj) (theta_kj the assigned square's own tilt).  Returns True iff consistent."""
    w0 = max(abs(c) + abs(s) for _, _, c, s in squares)
    A, l, T, A0 = sets(w0, L)
    if not all(a < b for a, b in T):
        if verbose:
            print('  control: T empty at this (L, w0) -> lemma not applicable')
        return None
    assign = {}
    for k in range(4):
        for j in range(4):
            verts = octagon(T, A0, k, j)
            hits = [n for n, sq in enumerate(squares) if all(point_in_square(v, sq) for v in verts)]
            if len(hits) != 1:
                print('  control FAILURE: octagon', (k + 1, j + 1), 'in squares', hits)
                return False
            assign[(k, j)] = hits[0]
    if len(set(assign.values())) != 16:
        print('  control FAILURE: labels not distinct')
        return False
    px, py = disk
    mind = None
    for (k, j), n in assign.items():
        x, y, c, s = squares[n]
        # bring the square's frame to |theta| < pi/4: rotate (c, s) by multiples of 90 deg
        for _ in range(4):
            if c > 0 and abs(s) < c:
                break
            c, s = -s, c
        verts = octagon(T, A0, k, j)
        for ct in CORNERS:
            thm = math.atan2(float(s), float(c))
            Pa, Pb = choose(verts, ct, thm)
            qu = Pa[0] * c + Pa[1] * s
            qv = -Pb[0] * s + Pb[1] * c
            q = (qu * c - qv * s, qu * s + qv * c)
            if not (point_in_square(q, squares[n])):
                raise CertificateError('Lemma E point outside its square')
            d2 = (q[0] - px) ** 2 + (q[1] - py) ** 2
            mind = d2 if mind is None or d2 < mind else mind
            if d2 < QUARTER:
                print('  control FAILURE: disk centre within 1/2 of q', (k + 1, j + 1, ct))
                return False
    if verbose:
        print('  control: L = %.7f, w0 = %.5f: 16 octagons in 16 distinct squares, all Lemma-E points in '
              'their squares, disk centre >= 1/2 from all of them (min dist^2 %.5f)' % (float(L), float(w0), float(mind)))
    return True


def load_exact(path):
    d = json.load(open(path, encoding='utf-8'))
    L = F(d['L'])
    sq = []
    for e in d['squares']:
        if 'tau' in e:
            c, s = cs_of_h(F(e['tau']))
        else:
            c, s = F(e['cos']), F(e['sin'])
        sq.append((F(e['x']), F(e['y']), c, s))
    disk = (F(d['disk']['x']), F(d['disk']['y']))
    return L, sq, disk


def cross_config(g):
    L = 4 + g
    sq = []
    for ox in (F(0), 2 + g):
        for oy in (F(0), 2 + g):
            for i in (0, 1):
                for j in (0, 1):
                    sq.append((ox + i + HALF, oy + j + HALF, F(1), F(0)))
    return L, sq, (L / 2, L / 2)


def main(argv):
    if len(argv) >= 3 and argv[1] == 'control':
        L, sq, disk = load_exact(argv[2])
        r = control_config(L, sq, disk)
        print('CONTROL CONSISTENT' if r else ('CONTROL NOT APPLICABLE' if r is None else 'CONTROL FAILED'))
        return 0 if r is not False else 1
    # ---------------- Theorem R3
    w0 = F(5479, 5000)
    ok, info = certify(w0)
    t0 = math.degrees(math.asin(float(w0) / math.sqrt(2)) - math.pi / 4)
    print('R3  w0 = 5479/5000 (tilt bound %.3f deg), h0 = %s, 2N = %d tilt intervals: all 25 junctions covered: %s; cells: %s'
          % (t0, info['h0'], 2 * info.get('N', 0), ok, info.get('cells')))
    if not (ok):
        raise CertificateError('not all 25 junctions covered')
    # T-nonemptiness is the method's limit: 4 w^2 - 5 w + (V - 4) < 0
    if not (4 * w0 * w0 - 5 * w0 + (V - 4) < 0):
        raise CertificateError('check failed: 4 * w0 * w0 - 5 * w0 + (V - 4) < 0')
    w_bad = F(10959, 10000)
    if not (not (4 * w_bad * w_bad - 5 * w_bad + (V - 4) < 0)):
        raise CertificateError('check failed: not (4 * w_bad * w_bad - 5 * w_bad + (V - 4) < 0)')
    print('    method limit: T_k empty for w0 = 10959/10000 (Lemma D unavailable beyond ~1.09588)')
    # ---------------- controls (necessary conditions must hold on actual configurations with L > V)
    g = F(985, 1393)
    Lc, sqc, dc = cross_config(g)
    if not (Lc > V and 2 * g * g > 1):
        raise CertificateError('check failed: Lc > V and 2 * g * g > 1')
    if not (control_config(Lc, sqc, dc) is True):
        raise CertificateError('check failed: control_config(Lc, sqc, dc) is True')
    here = os.path.dirname(os.path.abspath(__file__))
    for name in ('exact_disk_cross_s11.json', 'exact_disk_stagger_s12.json',
                 'exact_disk_diskcorner_s13.json', 'exact_disk_e1derived_s13.json'):
        p = os.path.join(here, 'controls', name)
        if os.path.exists(p):
            L, sq, disk = load_exact(p)
            if not (L > V):
                raise CertificateError('check failed: L > V')
            print(' ', name, end=': ')
            r = control_config(L, sq, disk)
            if not (r is not False):
                raise CertificateError('check failed: r is not False')
        else:
            print('  (control file %s not present; skipped)' % name)
    # E1V (m = 7 at L = V): at least two squares of width > w0 (the corollary's conclusion holds)
    e1v = os.path.join(here, '..', '..', '20260922-01', 'lp-branch', 'e1_rational_at_V.json')
    if os.path.exists(e1v):
        d = json.load(open(e1v, encoding='utf-8'))
        ws = []
        for e in d['squares']:
            if 'tau' in e:
                c, s = cs_of_h(F(e['tau']))
            else:
                c, s = F(e['cos']), F(e['sin'])
            ws.append(abs(c) + abs(s))
        n_wide = sum(1 for x in ws if x > w0)
        print('  E1V control: L = V, %d squares, %d of width > w0 (corollary requires >= 2)' % (len(ws), n_wide))
        if not (n_wide >= 2):
            raise CertificateError('E1V control: fewer than two squares of width > w0')
    print('R3 CERTIFICATE PASS (v2)')
    return 0


if __name__ == '__main__':
    try:
        rc = main(sys.argv)
    except CertificateError as exc:
        print('R3 CERTIFICATE FAIL (v2): %s' % (exc,))
        sys.exit(1)
    sys.exit(rc)
