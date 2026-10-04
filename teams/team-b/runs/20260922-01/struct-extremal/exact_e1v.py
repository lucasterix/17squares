"""EXACT construction and verification of rational admissible packings at L = V = 11689/2500.

Replay (from the repository root):
    python teams/team-b/runs/20260922-01/struct-extremal/exact_e1v.py

Every accept/reject decision below uses fractions.Fraction only.  The E1 data
(archive/legacy_workspace/candidate_data.json, 60-digit decimals) is used ONLY as a
starting point: the output configurations are new rational objects whose admissibility
is certified here from scratch, independently of E1's algebraic certificate.

Objects built (all at container side exactly V):
  E1V   : E1 centres scaled by lam = V/L_E1 (L_E1 = the 60-digit decimal of U),
          every rotation replaced by an exact Pythagorean rotation
          (cos, sin) = ((1-r^2)/(1+r^2), 2r/(1+r^2)) with rational r close to tan(theta/2);
          the ten E1 axis squares get r = 1/10^7 (tilt about 2e-7 rad, NOT zero).
          Certified: containment with strictly positive margin and strict separation of
          all 136 pairs.  Hence: no contacts at all, no exactly axis-parallel square.
  E1V-5 : E1V with square 5 (tilt ~39.8 deg) translated right until it touches x = V.
  E1V-78: E1V with square 7 (tilt ~36.6 deg) translated along the (7,8) separating normal
          until it touches square 8 (tilt ~39.8 deg, non-parallel, relative angle ~13.6 deg).

Separation certificate for a pair: a unit edge normal n of one of the two squares with
min(n.Q_j) - max(n.Q_i) >= g > 0 (or the symmetric inequality).  Unit normals are exact
because cos^2 + sin^2 = 1 exactly for Pythagorean rotations.  g > 0 means the two closed
squares are disjoint; g = 0 (only in the touching variants, for the touching pair / wall)
means weak separation, i.e. disjoint interiors.
"""
from fractions import Fraction as F
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, *['..'] * 5))
V = F(11689, 2500)


def pyth(r):
    r = F(r)
    d = 1 + r * r
    return (1 - r * r) / d, 2 * r / d


def verts(cx, cy, c, s):
    # vertices of centre + R_theta [-1/2,1/2]^2, counter-clockwise
    return [(cx + (a * c - b * s) / 2, cy + (a * s + b * c) / 2)
            for a, b in [(-1, -1), (1, -1), (1, 1), (-1, 1)]]


def normals(c, s):
    return [(c, s), (-s, c)]


def best_gap(P, A, Q, B):
    best = None
    for n in A + B:
        p = [x * n[0] + y * n[1] for x, y in P]
        q = [x * n[0] + y * n[1] for x, y in Q]
        g = max(min(q) - max(p), min(p) - max(q))
        if best is None or g > best[0]:
            best = (g, n)
    return best


def rational_half_tangent(theta_cos, theta_sin, den):
    """rational r ~ tan(theta/2) = sin/(1+cos), rounded to denominator den (exact arithmetic
    on the decimal inputs; the rounding only chooses the certified object)."""
    t = F(theta_sin) / (1 + F(theta_cos))
    return F(round(t * den), den)


def build_e1v(data):
    LE1 = F(data['L'])
    lam = V / LE1
    sq = []
    for s in data['squares']:
        cx, cy = lam * F(s['x']), lam * F(s['y'])
        # round centres to 1e-15 to keep numbers small (certified afterwards anyway)
        cx, cy = F(round(cx * 10**15), 10**15), F(round(cy * 10**15), 10**15)
        if F(s['sin']) == 0:
            r = F(1, 10**7)
        else:
            r = rational_half_tangent(s['cos'], s['sin'], 10**15)
        c, si = pyth(r)
        sq.append({'i': s['i'], 'cx': cx, 'cy': cy, 'r': r, 'c': c, 's': si})
    return sq


def certify(sq, L, tag, allow_touch=()):
    """Return (ok, summary). allow_touch: set of pair tuples / ('wall', i) allowed to have gap 0."""
    ok = True
    wall_min = None
    walls_touching = []
    for q in sq:
        P = verts(q['cx'], q['cy'], q['c'], q['s'])
        xs = [p[0] for p in P]; ys = [p[1] for p in P]
        m = min(min(xs), min(ys), L - max(xs), L - max(ys))
        if m < 0:
            ok = False
        if m == 0:
            walls_touching.append(q['i'])
            if ('wall', q['i']) not in allow_touch:
                ok = False
        wall_min = m if wall_min is None or m < wall_min else wall_min
    pair_min = None; touching = []; npairs = 0
    for a in range(len(sq)):
        for b in range(a + 1, len(sq)):
            qa, qb = sq[a], sq[b]
            P = verts(qa['cx'], qa['cy'], qa['c'], qa['s'])
            Q = verts(qb['cx'], qb['cy'], qb['c'], qb['s'])
            g, n = best_gap(P, normals(qa['c'], qa['s']), Q, normals(qb['c'], qb['s']))
            npairs += 1
            if g < 0:
                ok = False
            if g == 0:
                touching.append((qa['i'], qb['i']))
                if (qa['i'], qb['i']) not in allow_touch:
                    ok = False
            pair_min = g if pair_min is None or g < pair_min else pair_min
    # positive wall margin / pair gap among the NON-touching objects
    return ok, {'tag': tag, 'L': str(L), 'pairs_checked': npairs,
                'min_wall_margin': str(wall_min), 'min_wall_margin_float': float(wall_min),
                'min_pair_gap': str(pair_min), 'min_pair_gap_float': float(pair_min),
                'squares_touching_boundary': walls_touching, 'touching_pairs': touching}


def second_min_pair_gap(sq, exclude):
    m = None
    for a in range(len(sq)):
        for b in range(a + 1, len(sq)):
            if (sq[a]['i'], sq[b]['i']) in exclude:
                continue
            P = verts(sq[a]['cx'], sq[a]['cy'], sq[a]['c'], sq[a]['s'])
            Q = verts(sq[b]['cx'], sq[b]['cy'], sq[b]['c'], sq[b]['s'])
            g, _ = best_gap(P, normals(sq[a]['c'], sq[a]['s']), Q, normals(sq[b]['c'], sq[b]['s']))
            m = g if m is None or g < m else m
    return m


def tilt_deg_float(c, s):
    import math
    th = math.atan2(float(s), float(c)) % (math.pi / 2)
    return math.degrees(min(th, math.pi / 2 - th))


def main():
    data = json.load(open(os.path.join(ROOT, 'archive', 'legacy_workspace', 'candidate_data.json')))
    sq = build_e1v(data)
    results = {}
    allok = True
    # Identity check: exact unit rotations
    for q in sq:
        assert q['c'] ** 2 + q['s'] ** 2 == 1 and q['s'] != 0
    ok, summ = certify(sq, V, 'E1V')
    print('[E1V] admissible at L=V with no contacts:', ok, '| min wall margin %.3e, min pair gap %.3e'
          % (summ['min_wall_margin_float'], summ['min_pair_gap_float']))
    tilts = sorted(round(tilt_deg_float(q['c'], q['s']), 6) for q in sq)
    print('       tilt multiset (deg, float display):', tilts)
    assert ok and not summ['touching_pairs'] and not summ['squares_touching_boundary']
    assert all(q['s'] != 0 and q['c'] != 0 for q in sq)  # no exactly axis-parallel square
    results['E1V'] = summ
    allok &= ok

    # Variant E1V-5: square 5 touches x = V
    sq5 = [dict(q) for q in sq]
    q5 = next(q for q in sq5 if q['i'] == 5)
    P5 = verts(q5['cx'], q5['cy'], q5['c'], q5['s'])
    shift = V - max(p[0] for p in P5)
    assert shift > 0
    q5['cx'] += shift
    ok5, summ5 = certify(sq5, V, 'E1V-5', allow_touch={('wall', 5)})
    print('[E1V-5] square 5 (tilt %.4f deg) shifted right by %.3e, touches x=V: admissible %s,'
          ' boundary-touching squares %s, min pair gap %.3e'
          % (tilt_deg_float(q5['c'], q5['s']), float(shift), ok5, summ5['squares_touching_boundary'],
             summ5['min_pair_gap_float']))
    assert ok5 and summ5['squares_touching_boundary'] == [5]
    summ5['shift_square5'] = str(shift)
    results['E1V-5'] = summ5
    allok &= ok5

    # Variant E1V-78: square 7 moved along the certified (7,8) separating normal until contact
    sq78 = [dict(q) for q in sq]
    q7 = next(q for q in sq78 if q['i'] == 7); q8 = next(q for q in sq78 if q['i'] == 8)
    P7 = verts(q7['cx'], q7['cy'], q7['c'], q7['s']); P8 = verts(q8['cx'], q8['cy'], q8['c'], q8['s'])
    g78, n = best_gap(P7, normals(q7['c'], q7['s']), P8, normals(q8['c'], q8['s']))
    # orient n from 7 towards 8
    p7 = [x * n[0] + y * n[1] for x, y in P7]; p8 = [x * n[0] + y * n[1] for x, y in P8]
    if not (min(p8) - max(p7) == g78):
        n = (-n[0], -n[1])
    # translating 7 by g78*n closes the gap along n exactly; other normals may still separate,
    # so re-certify and record the resulting exact gap for the pair (7,8)
    q7['cx'] += g78 * n[0]; q7['cy'] += g78 * n[1]
    P7 = verts(q7['cx'], q7['cy'], q7['c'], q7['s'])
    g78new, _ = best_gap(P7, normals(q7['c'], q7['s']), P8, normals(q8['c'], q8['s']))
    ok78, summ78 = certify(sq78, V, 'E1V-78', allow_touch={(7, 8)})
    rel = abs(tilt_deg_float(q7['c'], q7['s']))
    print('[E1V-78] square 7 moved by %.3e along the (7,8) normal: new (7,8) gap = %s, admissible %s,'
          ' touching pairs %s' % (float(g78), g78new, ok78, summ78['touching_pairs']))
    import math
    th7 = math.degrees(math.atan2(float(q7['s']), float(q7['c'])))
    th8 = math.degrees(math.atan2(float(q8['s']), float(q8['c'])))
    relang = (th8 - th7) % 90.0
    relang = min(relang, 90.0 - relang)
    print('         angles 7: %.4f deg, 8: %.4f deg, relative angle mod 90: %.4f deg (float display)'
          % (th7, th8, relang))
    assert g78new == 0 and ok78 and summ78['touching_pairs'] == [(7, 8)]
    summ78['move_square7'] = str(g78)
    summ78['relative_angle_deg_float'] = relang
    results['E1V-78'] = summ78
    allok &= ok78

    out = {'status': 'PASS' if allok else 'FAIL', 'V': str(V),
           'squares_E1V': [{'i': q['i'], 'cx': str(q['cx']), 'cy': str(q['cy']),
                            'half_angle_tangent': str(q['r'])} for q in sq],
           'variants': {'E1V-5': {'square': 5, 'dx': results['E1V-5']['shift_square5']},
                        'E1V-78': {'square': 7, 'displacement_along_normal': results['E1V-78']['move_square7']}},
           'results': {k: {kk: vv for kk, vv in v.items()} for k, v in results.items()}}
    with open(os.path.join(HERE, 'e1v_certificate.json'), 'w') as f:
        json.dump(out, f, indent=1, default=str)
    print('VERDICT:', out['status'])
    return 0 if allok else 1


if __name__ == '__main__':
    sys.exit(main())
