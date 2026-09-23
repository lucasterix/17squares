"""adv_controls.py -- adversary re-verification of WALL.tex Theorem 13 (task 4) with independent exact code.

Usage: python -B adv_controls.py

1. For each of the four dtl-offset witnesses: exact overlapping square pairs (common interior points);
   for each overlapping pair, search (exact, on a rational grid in the overlap) for a point certified for
   both squares (O-core or container-aware <= 2-line certification, adv_core.certified), and for each hit
   re-derive an explicit rule and verify it from the definition (hypothesis polygon in Cont, vertex test,
   direct chords).  Axis squares: cross rule through p (interior point).
2. The producer's dumped rules (dtl-wall/violations_tight_L467085.json) re-verified from the definition.
3. The pair (7,8): an EXACT proof that no point of int Q7 cap int Q8 is certified for both squares, by
   the bounding test below on a subdivision of the overlap (sufficient condition, exact):
   for a polygon Y and a pair type, if P0 is covered by the sets
   M_n^-(Y) = (Box cap {<z,n> >= 1/2 + max_Y <m,n>}) + P0, no m in Y is certified by that type.
4. The exact packings at L = V: exact packing check (containment, pairwise interior-disjoint), so every
   certified set lies in its square and R_wall holds; additionally the producer's pieces (dumped by
   dump_producer.py) are checked to lie in the closed squares.
"""
import sys, os, json, subprocess
from fractions import Fraction as F
from adv_core import (Tilt, certified, cert_pair, box, clip, minkowski, subtract, area2, centroid, hull,
                      in_poly_open, halfplanes, dot, DIR, HALF, PAIRS, lam_segment, rule_valid_and_certifies,
                      verify_window_lemma)

HERE = os.path.dirname(os.path.abspath(__file__))
RUN = os.path.join(HERE, '..')
WITNESSES = ['witness_roff_tight_L467085.json', 'witness_roff_L4671.json', 'witness_roffA_L46731.json',
             'witness_roffA_L4675163.json']


def load(path):
    D = json.load(open(path, encoding='utf-8'))
    sq = []
    if 'squares_E1V' in D:
        L = F(D['V'])
        for q in D['squares_E1V']:
            t = F(q['half_angle_tangent'])
            sq.append((F(q['cx']), F(q['cy']), (1 - t * t) / (1 + t * t), 2 * t / (1 + t * t)))
    else:
        L = F(D['L'])
        for q in D['squares']:
            sq.append((F(q['x']), F(q['y']), F(q['cos']), F(q['sin'])))
    return L, sq


def sq_poly(q):
    cx, cy, C, S = q
    return hull([(cx + C * u - S * v, cy + S * u + C * v) for u in (HALF, -HALF) for v in (HALF, -HALF)])


def octagon(q):
    """closed octagon core O = Q' cap (c + Q_{-theta})."""
    cx, cy, C, S = q
    P = sq_poly(q)
    for (a, b) in ((C, -S), (S, C)):
        for sg in (1, -1):
            P = clip(P, sg * a, sg * b, sg * (a * cx + b * cy) + HALF)
    return P


def inter(P, R):
    out = P
    for (a, b, c) in halfplanes(R):
        out = clip(out, a, b, c)
        if len(out) < 3:
            return []
    return out if area2(out) > 0 else []


def gaps_of(L, q):
    cx, cy, C, S = q
    T = Tilt(C, S)
    return T, (cx - T.w / 2, L - T.w / 2 - cx, cy - T.w / 2, L - T.w / 2 - cy)


def is_axis(q):
    return q[3] == 0 or q[2] == 0


def cert_types(L, q, p):
    """list of reasons p (absolute) is certified for square q (O-core or rule types); [] if none."""
    cx, cy, C, S = q
    P = sq_poly(q)
    if not in_poly_open(p, P):
        return []
    if is_axis(q):
        return ['axis-cross']
    out = []
    O = octagon(q)
    if in_poly_open(p, O):
        out.append('O')
    T, g = gaps_of(L, q)
    out += certified(T, g, (p[0] - cx, p[1] - cy))
    return out


def explicit_rule(L, q, p, ty):
    """re-derive an explicit rule of type ty certifying square q at p and verify it from the definition."""
    cx, cy, C, S = q
    T, g = gaps_of(L, q)
    m = (p[0] - cx, p[1] - cy)
    if ty in ('O', 'axis-cross'):
        return ty
    if ty[0] == 'P':
        u = ty[1]
        U = DIR[u]
        k = dot((cx, cy), U)
        lines = [(u, k - T.pl[u], T.pl[u]), (u, k + T.pl[u], T.pl[u])]
    else:
        u, v = ty[0], ty[1]
        ok, z0 = cert_pair(T, g, m, u, v, want_witness=True)
        assert ok
        # window centres relative: xi_u(z0), xi_v(z0); absolute line offsets:
        lines = [(u, dot((cx, cy), DIR[u]) + dot(z0, DIR[u]), T.pl[u]),
                 (v, dot((cx, cy), DIR[v]) + dot(z0, DIR[v]), T.pl[v])]
    ok, H = rule_valid_and_certifies(T, L, (cx, cy), lines, p)
    assert ok, H
    return {'type': ty, 'lines': [(u, str(t), str(X)) for (u, t, X) in lines], 'hyp_vertices': len(H)}


def grid_points(P, n):
    xs = [v[0] for v in P]
    ys = [v[1] for v in P]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    pts = [centroid(P)]
    for i in range(1, n):
        for j in range(1, n):
            q = (x0 + (x1 - x0) * F(i, n), y0 + (y1 - y0) * F(j, n))
            if in_poly_open(q, P):
                pts.append(q)
    return pts


# ------------------------------------------------------------------ exact bounding test (item 3)

def type_excluded_on(T, gaps, Y, ty):
    """exact sufficient condition: no point of the polygon Y (relative coordinates) is certified by rule
    type ty for this square."""
    maxY = {n: max(dot(y, n) for y in Y) for n in T.N4}
    if ty[0] == 'P':
        e1, e2 = lam_segment(gaps, ty[1])
        # m certified needs both endpoints e with |<e - m, n>| < 1/2 for all n; excluded if for some
        # endpoint and some n: <e,n> - max_Y <m,n> >= 1/2 (then <e - m, n> >= 1/2 on Y)
        return any(dot(e, n) - maxY[n] >= HALF for e in (e1, e2) for n in T.N4)
    u, v = ty[0], ty[1]
    P0 = T.P0(u, v)
    Bx = box(*gaps)
    regions = [P0]
    if (u, v) not in (('x', 'y'), ('s', 'd')):
        # oblique pair: P0 is (exactly) at least as wide as the square in some edge-normal direction, so an
        # UNCUT hypothesis set K = z0 + P0 never fits in an open translate of Q.  Hence only z0 outside
        # U0 = {z0 : z0 + P0 inside Box} can certify; remove U0 (closed) from the z0-domain.
        widths = [max(dot(z, n) for z in P0) - min(dot(z, n) for z in P0) for n in (T.n1, T.n2)]
        assert max(widths) >= 1, 'oblique plateau parallelogram fits in the open square?'
        gL, gR, gB, gT = gaps
        hx = max(z[0] for z in P0)
        hy = max(z[1] for z in P0)
        U0 = [(-gL + hx, -gB + hy), (gR - hx, -gB + hy), (gR - hx, gT - hy), (-gL + hx, gT - hy)]
        if U0[0][0] < U0[1][0] and U0[0][1] < U0[2][1]:
            regions = subtract(regions, U0)
            if not regions:
                return True
    for n in T.N4:
        E = clip(Bx, -n[0], -n[1], -(HALF + maxY[n]))
        if not E:
            continue
        regions = subtract(regions, minkowski(E, P0))
        if not regions:
            return True
    return False


def excluded_on(L, q, Yabs):
    """exact: no point of int Yabs is certified for square q (O-core and all rule types)."""
    cx, cy, C, S = q
    if is_axis(q):
        return False
    if inter(Yabs, octagon(q)):
        return False
    T, g = gaps_of(L, q)
    Y = [(y[0] - cx, y[1] - cy) for y in Yabs]
    types = [u + v for (u, v) in PAIRS] + ['Px', 'Py', 'Ps', 'Pd']
    return all(type_excluded_on(T, g, Y, ty) for ty in types)


def _round_cut(x, lo, hi):
    """a simple rational strictly between lo and hi, close to x (keeps denominators small)."""
    k = 1
    while True:
        a = F(round(x * 10 ** k), 10 ** k)
        if lo < a < hi:
            return a
        k += 1


def split(P):
    """split a convex polygon into 4 pieces by a vertical and a horizontal line with simple rational
    positions near its centroid (any cut lines give a cover; simple ones keep the arithmetic small)."""
    c0 = centroid(P)
    xs = [v[0] for v in P]
    ys = [v[1] for v in P]
    cen = (_round_cut(c0[0], min(xs), max(xs)), _round_cut(c0[1], min(ys), max(ys)))
    out = []
    for (a, b, c) in ((1, 0, cen[0]), (-1, 0, -cen[0])):
        A = clip(P, a, b, c)
        for (a2, b2, c2) in ((0, 1, cen[1]), (0, -1, -cen[1])):
            B = clip(A, a2, b2, c2)
            if len(B) >= 3 and area2(B) > 0:
                out.append(B)
    return out


def prove_not_double(L, qi, qj, X, depth=10):
    """exact: cover the overlap polygon X by sub-polygons on each of which square i or square j has no
    certified point.  Returns (ok, number of leaves, list of unresolved leaves)."""
    stack = [(X, 0)]
    leaves, bad = 0, []
    while stack:
        Y, d = stack.pop()
        if excluded_on(L, qi, Y) or excluded_on(L, qj, Y):
            leaves += 1
            continue
        if d >= depth:
            bad.append(Y)
            continue
        for Z in split(Y):
            stack.append((Z, d + 1))
    return (not bad), leaves, bad


def main():
    allok = True
    # ---- 1 + 3
    for wf in WITNESSES:
        L, sq = load(os.path.join(RUN, 'dtl-offset', wf))
        print('witness', wf, 'L =', L)
        for q in sq:
            if not is_axis(q):
                verify_window_lemma(Tilt(q[2], q[3]))
        polys = [sq_poly(q) for q in sq]
        ov = []
        for i in range(len(sq)):
            for j in range(i + 1, len(sq)):
                X = inter(polys[i], polys[j])
                if X:
                    ov.append((i, j, X))
        print('  overlapping pairs (exact, positive-area overlap):', [(i, j) for (i, j, _) in ov])
        viol = []
        for (i, j, X) in ov:
            hit = None
            for p in grid_points(X, 12):
                ti, tj = cert_types(L, sq[i], p), cert_types(L, sq[j], p)
                if ti and tj:
                    hit = (p, ti, tj)
                    break
            if hit:
                p, ti, tj = hit
                ri = explicit_rule(L, sq[i], p, ti[0])
                rj = explicit_rule(L, sq[j], p, tj[0])
                viol.append((i, j))
                print('  (%d,%d) DOUBLY CERTIFIED at p ~ (%.6f, %.6f): square %d by %s; square %d by %s' % (
                    i, j, float(p[0]), float(p[1]), i, ri if isinstance(ri, str) else ri['type'], j,
                    rj if isinstance(rj, str) else rj['type']))
                if not isinstance(ri, str):
                    print('     rule for %d verified from the definition: %s' % (i, ri))
            else:
                ok, leaves, bad = prove_not_double(L, sq[i], sq[j], X)
                print('  (%d,%d) no doubly certified grid point; exact exclusion proof: %s (%d leaves%s)' % (
                    i, j, 'PROVED' if ok else 'INCOMPLETE', leaves, '' if ok else ', %d unresolved' % len(bad)))
                if not ok:
                    allok = False
        print('  violating pairs:', viol)
        if sorted(viol) != [(3, 6), (5, 16)]:
            allok = False
    # ---- 2: producer's dumped explicit rules
    D = json.load(open(os.path.join(RUN, 'dtl-wall', 'violations_tight_L467085.json'), encoding='utf-8'))
    L = F(D['L'])
    nm = {(1, 0): 'x', (0, 1): 'y', (1, 1): 's', (1, -1): 'd'}
    for r in D['container_aware_rules']:
        C, S = (F(x) for x in r['square_cos_sin'])
        T = Tilt(C, S)
        c_abs = tuple(F(x) for x in r['square_centre'])
        p = tuple(F(x) for x in r['point'])
        lines = []
        for key in ('line1', 'line2'):
            ln = r[key]
            u = nm[tuple(ln['normal'])]
            assert F(ln['plateau_halfwidth']) == T.pl[u]
            lines.append((u, F(ln['offset']), T.pl[u]))
        ok, H = rule_valid_and_certifies(T, L, c_abs, lines, p)
        print('producer rule %s at p ~ (%.6f, %.6f) for centre ~ (%.4f, %.4f): %s' % (
            r['type'], float(p[0]), float(p[1]), float(c_abs[0]), float(c_abs[1]),
            'VERIFIED from the definition' if ok else 'INVALID: ' + str(H)))
        allok = allok and ok
    # ---- 2b: the dtl-offset-adv rule (AUDIT.md 'Finding') for square 5 of the tight witness
    L, sq = load(os.path.join(RUN, 'dtl-offset', WITNESSES[0]))
    q5 = sq[5]
    T5 = Tilt(q5[2], q5[3])
    t1 = F(509894383234117, 126513297781250)
    t2 = F(10599915790915403, 4048425529000000)
    p = (F(8158330373873517, 2024212764500000), F(8048694406205403, 4048425529000000))
    ok, H = rule_valid_and_certifies(T5, L, (q5[0], q5[1]), [('x', t1, T5.pl['x']), ('y', t2, T5.pl['y'])], p)
    in16 = in_poly_open(p, sq_poly(sq[16])) and is_axis(sq[16])
    print('dtl-offset-adv axis-pair wall rule for square 5: %s; p interior to axis square 16: %s' % (
        'VERIFIED from the definition' if ok else 'INVALID: ' + str(H), in16))
    allok = allok and ok and in16
    # ---- 4: packings
    for pf in ('lp-branch/e1_rational_at_V.json', 'struct-extremal/e1v_certificate.json'):
        L, sq = load(os.path.join(RUN, pf))
        polys = [sq_poly(q) for q in sq]
        cont = all(0 <= v[0] <= L and 0 <= v[1] <= L for P in polys for v in P)
        disj = all(not inter(polys[i], polys[j]) for i in range(len(sq)) for j in range(i + 1, len(sq)))
        # producer pieces inside the closed squares
        cases = [{'C': str(q[2]), 'S': str(q[3]), 'L': str(L), 'cx': str(q[0]), 'cy': str(q[1])}
                 for q in sq if not is_axis(q)]
        tin, tout = os.path.join(HERE, '_pk_in.json'), os.path.join(HERE, '_pk_out.json')
        with open(tin, 'w', encoding='utf-8', newline='\n') as f:
            json.dump(cases, f)
        subprocess.run([sys.executable, '-B', os.path.join(HERE, 'dump_producer.py'), tin, tout], check=True)
        dumped = json.load(open(tout, encoding='utf-8'))
        os.remove(tin)
        os.remove(tout)
        inside = True
        npc = 0
        for cs, rec in zip(cases, dumped):
            T = Tilt(F(cs['C']), F(cs['S']))
            for pc in rec['pieces']:
                npc += 1
                for (a, b) in pc['poly']:
                    if not T.inQc((F(a), F(b))):
                        inside = False
        print('packing %s: L = %s, contained %s, pairwise interior-disjoint %s, producer pieces (%d) inside '
              'their closed squares %s -> %s' % (pf, L, cont, disj, npc, inside,
                                                  'SATISFIES R_wall' if (cont and disj and inside) else 'FAIL'))
        allok = allok and cont and disj and inside
    print('ADV CONTROLS VERDICT:', 'ALL CONFIRMED' if allok else 'DISCREPANCY')


if __name__ == '__main__':
    main()
