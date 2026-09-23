"""check_wall.py -- exact checker for the relaxation R_wall (worker dtl-wall).  Stdlib only; never -O.

Usage:
    python check_wall.py CONFIG.json [--expect-packing] [--list N] [--quiet]

CONFIG.json: {"L": "p/q", "squares": [{"x","y","cos","sin"}, ...]} (rationals as strings; the
"half_angle_tangent" field, if present, must agree with cos/sin), or the E1V format
{"V", "squares_E1V": [{"cx","cy","half_angle_tangent"}]}.

R_wall (WALL.tex Definition 11):
  (R1) every square inside [0,L]^2;
  (R2) sum of interior chords <= section on every line with normal (1,0),(0,1),(1,1),(1,-1)
       (continuum: exact one-sided limits at all vertex projections);
  (R3) octagon cores O_i pairwise interior-disjoint;
  (RW) for i != j the sets  O_i  and  Cert_i  (points certified for square i by valid
       container-aware rules with at most two probe lines from {0,45,90,135} deg, WALL.tex
       Theorem 3) and the corresponding sets of j have disjoint interiors.  Cert_i contains the
       R_off pieces Z_i, D_i, so (RW) implies R_off's (R5).
Cert_i is represented EXACTLY (up to closure) as a finite union of convex polygons
(wall_core.wall_pieces); a positive-area intersection of a piece of i and a piece of j is a
violation, and the script then extracts an explicit pair of valid rules and a common certified point
and re-verifies them from first principles (clipping of the hypothesis sets, direct chords).
"""
import sys, json
from fractions import Fraction as F
import wall_core as W

V_BOUND = F(11689, 2500)


def load_any(path):
    D = json.load(open(path, encoding='utf-8'))
    sq = []
    if 'squares_E1V' in D:
        L = F(D['V'])
        for q in D['squares_E1V']:
            t = F(q['half_angle_tangent'])
            C, S = (1 - t * t) / (1 + t * t), 2 * t / (1 + t * t)
            sq.append(W.Sq(F(q['cx']), F(q['cy']), C, S))
    else:
        L = F(D['L'])
        for q in D['squares']:
            C, S = F(q['cos']), F(q['sin'])
            if 'half_angle_tangent' in q:
                t = F(q['half_angle_tangent'])
                assert (C, S) == ((1 - t * t) / (1 + t * t), 2 * t / (1 + t * t)), 'half-angle mismatch'
            sq.append(W.Sq(F(q['x']), F(q['y']), C, S))
    for s in sq:
        assert s.C * s.C + s.S * s.S == 1, 'cos^2 + sin^2 != 1'
    return L, sq


def all_pieces(L, sq):
    """per square: list of (label, absolute polygon); label ('O',) for the octagon core."""
    out = []
    for s in sq:
        pcs = [(('O', None), W.shift(W.piece_O(s), (s.cx, s.cy)))]
        pcs += W.wall_pieces(s, L)
        out.append(pcs)
    return out


def bbox(P):
    xs = [v[0] for v in P]
    ys = [v[1] for v in P]
    return min(xs), max(xs), min(ys), max(ys)


def check_RW(L, sq, pieces, stop_after=None):
    bad = []
    npairs = 0
    bbs = [[bbox(P) for (_, P) in pl] for pl in pieces]
    for i in range(len(sq)):
        for j in range(i + 1, len(sq)):
            dx, dy = sq[i].cx - sq[j].cx, sq[i].cy - sq[j].cy
            if dx * dx + dy * dy >= 2:          # disjoint circumdiscs (radius sqrt2/2): nothing to test
                continue
            for a, (la, Pa) in enumerate(pieces[i]):
                ba = bbs[i][a]
                for b, (lb, Pb) in enumerate(pieces[j]):
                    bb = bbs[j][b]
                    if ba[1] <= bb[0] or bb[1] <= ba[0] or ba[3] <= bb[2] or bb[3] <= ba[2]:
                        continue
                    npairs += 1
                    I = W.intersect(Pa, Pb)
                    if len(I) >= 3 and W.area2(I) > 0:
                        bad.append((i, j, la, lb, W.area2(I) / 2, W.centroid_vertices(I)))
                        if stop_after and len(bad) >= stop_after:
                            return bad, npairs
    return bad, npairs


# ---------------------------------------------------------------- explicit rule extraction / verification

def find_t(sq, L, label, m):
    """for a pair-type piece label (name, combo) and a relative point m strictly inside the piece,
    return t = (t_u, t_v) with m in Rect(K_t) (strict), or None."""
    name, combo = label
    T = [x for x in W.PAIR_TYPES if x[0] == name][0]
    _, u, ku, v, kv = T
    pu, pv = W.plateau(sq, ku), W.plateau(sq, kv)
    normals = [sq.n1, (-sq.n1[0], -sq.n1[1]), sq.n2, (-sq.n2[0], -sq.n2[1])]
    P = W.box(-pu, pu, -pv, pv)
    for n, (al, gu, gv) in zip(normals, combo):
        # gu tu + gv tv <= 1/2 - al + <m,n>   (need strict; take interior of the polygon)
        P = W.clip(P, gu, gv, W.HALF - al + n[0] * m[0] + n[1] * m[1])
        if len(P) < 3:
            return None
    if W.area2(P) <= 0:
        return None
    return W.centroid_vertices(P), (u, pu, v, pv)


def verify_pair_rule(sq, L, T_abs, dirs, p):
    """first-principles check of a container-aware two-line plateau rule for square sq's tilt:
    lines <z,u> = T_u, <z,v> = T_v; hypothesis: the chord on each line is >= the maximal chord.
    (a) the hypothesis set of contained centres is H = {c' in Cont : |<c',u> - T_u| <= pu, ...}
        (window lemma (W), re-checked at this tilt by direct chords below);
    (b) validity: every vertex h of H (a convex polygon) has p in int(h + Q_theta);
    (c) sq itself satisfies the hypothesis (direct exact chords)."""
    u, pu, v, pv = dirs
    lo, hi = sq.w / 2, L - sq.w / 2
    H = W.box(lo, hi, lo, hi)
    for (g, T, pl) in ((u, T_abs[0], pu), (v, T_abs[1], pv)):
        H = W.clip(H, g[0], g[1], T + pl)
        H = W.clip(H, -g[0], -g[1], -(T - pl))
    assert len(H) >= 1
    for h in H:
        d = (p[0] - h[0], p[1] - h[1])
        assert all(abs(d[0] * n[0] + d[1] * n[1]) < W.HALF for n in (sq.n1, sq.n2)), 'rule not valid'
    # (c) chords of the square on the two lines, compared with the maximal chord of its tilt
    P = sq.vertices()
    for (g, T, pl) in ((u, T_abs[0], pu), (v, T_abs[1], pv)):
        ch = W.chord_extent(P, g, T)
        ref = W.chord_extent(sq.rel_vertices(), g, 0)          # centre line: maximal chord (plateau)
        assert ch == ref, 'square does not reach the plateau chord'
        # window lemma sanity at this tilt: chord is maximal at offset pl, strictly smaller beyond
        R0 = sq.rel_vertices()
        assert W.chord_extent(R0, g, pl) == ref
        eps = F(1, 10 ** 6)
        assert W.chord_extent(R0, g, pl + eps) < ref
    return H


def verify_par_rule(sq, L, u, p):
    """two parallel lines <z,u> = <c,u> -+ (pl) ... whose windows meet exactly at <c,u>: the hypothesis
    set of contained centres is the segment {<c',u> = <c,u>} cap Cont; validity at its endpoints."""
    lo, hi = sq.w / 2, L - sq.w / 2
    H = W.box(lo, hi, lo, hi)
    k = u[0] * sq.cx + u[1] * sq.cy
    H = W.clip(H, u[0], u[1], k)
    H = W.clip(H, -u[0], -u[1], -k)
    for h in H:
        d = (p[0] - h[0], p[1] - h[1])
        assert all(abs(d[0] * n[0] + d[1] * n[1]) < W.HALF for n in (sq.n1, sq.n2)), 'rule not valid'
    return H


RULES = []


def certify_point(sq, L, label, p):
    """re-derive an explicit rule certifying square sq at point p (absolute) from a piece label."""
    m = (p[0] - sq.cx, p[1] - sq.cy)
    kind = label[0]
    if kind == 'O':
        return 'octagon core (container-free sign-blind rule; COUPLED octagon principle)'
    if kind == 'ALL':
        # axis square: container-free cross rule x = p_x, y = p_y, chords >= 1
        assert sq.contains_strict(p)
        return 'axis square: cross rule through p (chords >= 1), p interior'
    if kind in ('Px', 'Py', 'Ps', 'Pd'):
        u = dict(Px=(1, 0), Py=(0, 1), Ps=(1, 1), Pd=(1, -1))[kind]
        H = verify_par_rule(sq, L, u, p)
        return 'parallel pair on <z,%s> = %s; hypothesis segment %s' % (u, u[0] * sq.cx + u[1] * sq.cy, H)
    r = find_t(sq, L, label, m)
    assert r is not None, 'no rule position found'
    t, dirs = r
    u, pu, v, pv = dirs
    T_abs = (u[0] * sq.cx + u[1] * sq.cy + t[0], v[0] * sq.cx + v[1] * sq.cy + t[1])
    H = verify_pair_rule(sq, L, T_abs, dirs, p)
    RULES.append({'type': kind, 'line1': {'normal': list(u), 'offset': str(T_abs[0]), 'plateau_halfwidth': str(pu)},
                  'line2': {'normal': list(v), 'offset': str(T_abs[1]), 'plateau_halfwidth': str(pv)},
                  'threshold': 'maximal (plateau) chord of the tilt on each line',
                  'point': [str(p[0]), str(p[1])], 'square_centre': [str(sq.cx), str(sq.cy)],
                  'square_cos_sin': [str(sq.C), str(sq.S)],
                  'hypothesis_polygon_in_Cont': [[str(a), str(b)] for (a, b) in H]})
    return 'type %s: lines <z,%s> = %s, <z,%s> = %s, plateau thresholds; |H vertices| = %d' % (
        kind, u, T_abs[0], v, T_abs[1], len(H))


def main():
    path = sys.argv[1]
    expect_packing = '--expect-packing' in sys.argv
    nlist = 6
    if '--list' in sys.argv:
        nlist = int(sys.argv[sys.argv.index('--list') + 1])
    L, sq = load_any(path)
    print('config:', path)
    print('L =', L, '~ %.7f' % float(L), ' squares:', len(sq))
    ok1, w1 = W.check_R1(L, sq)
    print('R1 containment:', ok1, ' min wall clearance ~ %.3g' % float(w1))
    ok2, w2, wh = W.check_R2(L, sq)
    print('R2 line budgets (continuum, 4 directions):', ok2, ' max(sum chi - S) ~ %.4g' % float(w2),
          ' at n =', wh[0], ' t ~ %.6f' % float(wh[1]))
    O = [W.shift(W.piece_O(s), (s.cx, s.cy)) for s in sq]
    bad3 = [(i, j) for i in range(len(sq)) for j in range(i + 1, len(sq)) if W.inter_area2(O[i], O[j]) > 0]
    ok3 = not bad3
    print('R3 octagon cores disjoint:', ok3, bad3[:4])
    pieces = all_pieces(L, sq)
    print('pieces per square (O + container-aware certified polygons):', [len(p) for p in pieces])
    gaps = [s.gaps(L) for s in sq]
    for i, s in enumerate(sq):
        if s.sa != 0:
            g = gaps[i]
            print('  square %2d tilted: gaps L %.4f R %.4f B %.4f T %.4f' % (
                i, float(g['L']), float(g['R']), float(g['B']), float(g['T'])))
    bad, npairs = check_RW(L, sq, pieces)
    okW = not bad
    print('RW certified sets pairwise interior-disjoint:', okW, ' (piece pairs tested: %d)' % npairs)
    pairs = sorted(set((i, j) for (i, j, _, _, _, _) in bad))
    print('  violating square pairs:', pairs)
    shown = set()
    for (i, j, la, lb, ar, p) in bad:
        if (i, j) in shown or len(shown) >= nlist:
            continue
        shown.add((i, j))
        print('  (%d,%d): pieces %s x %s, overlap area ~ %.3g, point p ~ (%.6f, %.6f)' % (
            i, j, la[0], lb[0], float(ar), float(p[0]), float(p[1])))
        assert sq[i].contains_strict(p) and sq[j].contains_strict(p)
        print('     square %d certified at p by: %s' % (i, certify_point(sq[i], L, la, p)))
        print('     square %d certified at p by: %s' % (j, certify_point(sq[j], L, lb, p)))
    ov = W.overlapping_pairs(sq)
    print('overlapping pairs of squares (exact common interior point):', [(i, j) for (i, j, _) in ov])
    if '--dump' in sys.argv and RULES:
        out = sys.argv[sys.argv.index('--dump') + 1]
        with open(out, 'w', encoding='utf-8', newline='\n') as f:
            json.dump({'config': path, 'L': str(L), 'container_aware_rules': RULES,
                       'note': 'each rule: two probe lines <z,normal> = offset with the maximal-chord threshold; valid '
                               'for every square of this tilt inside [0,L]^2 (hypothesis polygon vertices all have the '
                               'point in the open square); the listed square satisfies it. Verified by check_wall.py.'},
                      f, indent=1)
        print('explicit rules written to', out)
    allok = ok1 and ok2 and ok3 and okW
    if expect_packing:
        print('CONTROL VERDICT:', 'PACKING SATISFIES R_wall (as it must)' if (allok and not ov)
              else 'FAILURE (a packing must satisfy R_wall)')
        return 0 if (allok and not ov) else 1
    if allok and ov and L < V_BOUND:
        print('VERDICT: R_wall WITNESS VALID (not a packing), L < V')
    elif allok and not ov:
        print('VERDICT: satisfies R_wall and is a packing')
    elif ok1 and ok2 and ok3 and not okW:
        print('VERDICT: VIOLATES R_wall (explicit container-aware certifications above)')
    else:
        print('VERDICT: NOT AN R_wall CONFIGURATION')
    return 0


if __name__ == '__main__':
    sys.exit(main())
