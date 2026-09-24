"""erp_check.py -- exact checker for ER6PLUS (Team B worker er6-plus).

Usage (from this directory; Python 3.12 stdlib; never with -O):
    python erp_check.py main        # Theorems A and B: hypotheses + all bounds of 10
    python erp_check.py controls    # E1V positive controls, E1 negative control, toys
    python erp_check.py mutations   # rho, dropped obstacle, strip/contact conventions
    python erp_check.py cross       # second check with er6-audit's library (attributed)
    python erp_check.py probe       # grid soundness probe (Y never too small)
    python erp_check.py explore     # discovery scan over subsets (observation only)
    python erp_check.py lemma       # exact random sanity test of the inner-obstacle lemma
    python erp_check.py all         # everything except explore; final line "ER6PLUS PASS ..."

The primary kernel erp_kernel.py was written independently of the master's
code; master JSON files are read only for equality comparison (ER6 regression).
Direction 'H' (horizontal strips) is handled by reflecting the configuration in
the diagonal x<->y: the reflected reference square has centre (y,x) and frame
(t,c); the container [0,V]^2 and the family of axis-parallel b-squares are
invariant under the reflection.
"""
import hashlib
import itertools
import json
import os
import sys
from fractions import Fraction as F

import erp_kernel as K
from erp_kernel import CheckError, req

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..', '..', '..'))
E1V_PATH = os.path.join(ROOT, 'research', 'master', 'new-routes-20260924', 'inputs', 'e1v.json')
E1V_SHA = '80517f416215e07ae4202a28d53c9fdbb0f3e6d27ebf00de9d059d82ddbddc70'
E1_PATH = os.path.join(ROOT, 'archive', 'legacy_workspace', 'candidate_data.json')
E1_SHA = '3928c7e56f612e1aa44228ba4c20013e3cc2d9d84ba4b8ef60407cbff7496f53'
MASTER_ER6 = os.path.join(ROOT, 'research', 'master', 'new-routes-20260924', 'robust_erosion_result.json')
AUDIT_LIB_DIR = os.path.join(ROOT, 'teams', 'team-b', 'runs', '20260924-01', 'er6-audit')
AUDIT_LIB_SHA = '5189b2b1bdca231f8056b073b43c9f94380a21608dc43bf4fe3a25e582978643'

S = (0, 3, 4, 5, 7, 8, 13)
# Theorem A: the seven five-obstacle sets of the er6-audit observation, vertical strips.
SEVEN = (
    ((3, 5, 7, 8, 13), F(1, 4)),
    ((3, 4, 5, 7, 13), F(1, 4)),
    ((3, 4, 5, 7, 8), F(1, 4)),
    ((0, 3, 5, 7, 13), F(1, 4)),
    ((0, 3, 4, 5, 7), F(1, 4)),
    ((0, 3, 4, 7, 8), F(1, 4)),
    ((0, 3, 4, 7, 13), F(0)),
)
# Theorem B: sets found by this worker's exact phase/direction scan
# (labels, direction, phase); 'V' = vertical strips, 'H' = horizontal strips.
MINIMAL = (
    ((0, 3, 4), 'V', F(144, 325)),
    ((0, 3, 5, 13), 'V', F(144, 325)),
    ((0, 4, 8, 13), 'V', F(144, 325)),
    ((0, 5, 8, 13), 'V', F(144, 325)),
    ((3, 4, 5, 7), 'V', F(16, 65)),
    ((5, 7, 8, 13), 'H', F(16, 65)),
)
ALL_CASES = (tuple(('A', lab, 'V', al) for lab, al in SEVEN)
             + tuple(('B', lab, d, al) for lab, d, al in MINIMAL))
ER6 = {0: F(1, 4), 4: F(1, 4), 5: F(0), 8: F(0), 13: F(1, 4)}
FRAME_A = (F(320868544865, 501219115393), F(385050618168, 501219115393))
FRAME_7 = (F(376373021103, 468959811665), F(279761780704, 468959811665))
CENTRES_TEX = {
    0: (F(323953503, 100000000), F(338809409, 100000000)),
    3: (F(20605337, 12500000), F(105527819, 50000000)),
    4: (F(155200601, 50000000), F(209517403, 100000000)),
    5: (F(99284683, 25000000), F(270424259, 100000000)),
    7: (F(143047777, 100000000), F(337254429, 100000000)),
    8: (F(29837341, 12500000), F(279681897, 100000000)),
    13: (F(58752181, 25000000), F(13904737, 10000000)),
}


def fs(x):
    if isinstance(x, F):
        return str(x)
    if isinstance(x, (list, tuple)):
        return [fs(v) for v in x]
    if isinstance(x, dict):
        return {k: fs(v) for k, v in x.items()}
    return x


def sha256_file(path):
    with open(path, 'rb') as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def write_json(name, obj):
    with open(os.path.join(HERE, name), 'w', encoding='utf-8', newline='\n') as fh:
        json.dump(fs(obj), fh, indent=1)
        fh.write('\n')


def load_e1v():
    req(sha256_file(E1V_PATH) == E1V_SHA, 'e1v.json sha256 mismatch')
    with open(E1V_PATH, encoding='utf-8') as fh:
        d = json.load(fh)
    req(F(d['L']) == K.V, 'e1v L != V')
    sq = []
    for e in d['squares']:
        x, y, c, t = F(e['x']), F(e['y']), F(e['cos']), F(e['sin'])
        req(c * c + t * t == 1, 'e1v: frame not unit')
        sq.append(((x, y), c, t))
    req(len(sq) == 17, 'e1v: not 17 squares')
    tilted = tuple(i for i, (_, c, t) in enumerate(sq) if t != 0)
    req(tilted == S, 'e1v: tilted index set != S')
    for i, (z, c, t) in enumerate(sq):
        if i in S:
            req(z == CENTRES_TEX[i], 'e1v: centre %d differs from tex table' % i)
            req((c, t) == (FRAME_7 if i == 7 else FRAME_A), 'e1v: frame %d differs from tex' % i)
        else:
            req((c, t) == (1, 0), 'e1v: near-axis square %d not axis-parallel' % i)
    return sq


def reflect(sq):
    """Diagonal reflection (x,y)->(y,x): centre (y,x), frame (t,c)."""
    return [((z[1], z[0]), t, c) for z, c, t in sq]


def frame_of(sq, direction):
    if direction == 'V':
        return sq
    if direction == 'H':
        return reflect(sq)
    raise CheckError('bad direction')


def e1v_admissible(sq, L):
    polys = [K.square_corners(z, c, t, F(1)) for z, c, t in sq]
    for P in polys:
        for v in P:
            req(0 <= v[0] <= L and 0 <= v[1] <= L, 'e1v: square outside container')
    npairs = 0
    for i in range(17):
        for j in range(i + 1, 17):
            req(K.interiors_disjoint(polys[i], polys[j]), 'e1v: overlap %d %d' % (i, j))
            npairs += 1
    return npairs


def octs_for(sq, labels, a, b):
    return [K.octagon(sq[i][0], sq[i][1], sq[i][2], a, b) for i in labels]


def inner_polys(sq, labels, a):
    return [K.square_corners(sq[i][0], sq[i][1], sq[i][2], a) for i in labels]


def lemma_checks(sq, rho):
    """Exact per-obstacle checks of the uniform hypotheses."""
    a = K.inner_side(rho)
    b = K.B_CORE
    out = {}
    # near-axis core: (b/2)(cos+sin) <= (b/2)(1+tau) <= (b/2)(65/64) <= 1/2
    req(b * (1 + F(1, 64)) <= 1, 'core lemma fails')
    for i in S:
        z0, c0, t0 = sq[i]
        corners = K.square_corners(z0, c0, t0, a)
        normals0 = [(c0, t0), (-c0, -t0), (-t0, c0), (t0, -c0)]
        worst = None
        for p in corners:
            d = (p[0] - z0[0], p[1] - z0[1])
            l1 = abs(d[0]) + abs(d[1])
            for n0 in normals0:
                val = n0[0] * d[0] + n0[1] * d[1] + rho * l1 + 2 * rho
                worst = val if worst is None else max(worst, val)
        req(worst < F(1, 2), 'inner-obstacle lemma bound fails for %d' % i)
        req(worst <= a / 2 + 3 * rho, 'inner-obstacle bound exceeds general a/2+3rho')
        mn = min(abs(c0), abs(t0))
        req(mn - rho > F(1, 64), 'tilt separation fails for %d' % i)
        req(c0 - rho > 0 and t0 - rho > 0, 'frame sign not fixed for %d' % i)
        out[i] = {'lemma_worst_corner_bound': worst, 'min_frame_component_minus_rho': mn - rho}
    sep = {}
    for i, j in itertools.combinations(S, 2):
        d = max(abs(sq[i][0][0] - sq[j][0][0]), abs(sq[i][0][1] - sq[j][0][1]))
        req(d > 2 * rho, 'neighbourhoods %d,%d not disjoint' % (i, j))
        sep['%d-%d' % (i, j)] = d
    return out, min(sep.values())


def run_case(sq, labels, direction, alpha, rho=K.RHO, b=K.B_CORE, L=K.V, both=True):
    """Capacity bound in the working frame of `direction` (vertical strips there)."""
    a = K.inner_side(rho)
    sqd = frame_of(sq, direction)
    octs = octs_for(sqd, labels, a, b)
    if direction == 'H':
        # consistency: reflecting the octagons of the original frame gives the same sets
        ref = K.transpose_octs(octs_for(sq, labels, a, b))
        for (r1, p1), (r2, p2) in zip(octs, ref):
            req(sorted(p1) == sorted(p2), 'reflection: octagon vertices differ')
    tw, rw = K.capacity(octs, alpha, b, L, method='W')
    if both:
        th, rh = K.capacity(octs, alpha, b, L, method='H')
        req(tw == th, 'W/H totals differ')
        for p, q in zip(rw, rh):
            req(p['Y'] == q['Y'] and p['greedy'] == q['greedy'], 'W/H projections differ')
    for r in rw:
        r['_octs'] = octs
    return tw, rw, octs, sqd


def realise_greedy(recs, polys, b, L):
    """Every greedy height is attained by an explicit admissible centre
    (vertex-projection SAT against the inner obstacle squares, container test)."""
    n = 0
    for r in recs:
        xl, xr = r['clip']
        for y in r['greedy']:
            x = K.slice_free_point(y, xl, xr, r['_octs'])
            req(x is not None, 'greedy height without free point')
            core = K.axis_square((x, y), b)
            for v in core:
                req(0 <= v[0] <= L and 0 <= v[1] <= L, 'realised core outside container')
            for P in polys:
                req(K.interiors_disjoint(core, P), 'realised core overlaps an inner obstacle')
            n += 1
    return n


def e1v_centres_in_Y(sqd, recs, octs, polys, b):
    """The ten axis-parallel E1V squares: centres admissible and heights in Y."""
    axis = [i for i in range(17) if i not in S]
    for i in axis:
        w = sqd[i][0]
        req(b / 2 <= w[0] <= K.V - b / 2 and b / 2 <= w[1] <= K.V - b / 2, 'E1V centre outside range')
        for rows, _ in octs:
            req(not K.in_open(rows, w), 'E1V axis centre %d forbidden' % i)
        core = K.axis_square(w, b)
        for P in polys:
            req(K.interiors_disjoint(core, P), 'E1V core %d overlaps obstacle' % i)
        r = [r for r in recs if r['strip'][0] <= w[0] < r['strip'][1]]
        req(len(r) == 1, 'E1V centre not in exactly one strip')
        req(any(lo <= w[1] <= hi for lo, hi in r[0]['Y']), 'E1V centre height not in Y')
    return len(axis)


def strip_record(r):
    return {'k': r['k'], 'strip': list(r['strip']), 'clip': list(r['clip']),
            'projection': [list(iv) for iv in r['Y']], 'capacity': len(r['greedy']),
            'greedy_points': r['greedy']}


def cmd_main():
    sq = load_e1v()
    npairs = e1v_admissible(sq, K.V)
    lem, minsep = lemma_checks(sq, K.RHO)
    a, b = K.inner_side(K.RHO), K.B_CORE
    req(a == F(15, 16), 'a != 15/16')
    lo, hi = b / 2, K.V - b / 2
    cases = []
    for thm, labels, direction, alpha in ALL_CASES:
        req(set(labels) <= set(S) and len(set(labels)) == len(labels), 'bad label set')
        if thm == 'A':
            req(len(labels) == 5 and 3 in labels and 7 in labels, 'Theorem A set malformed')
        total, recs, octs, sqd = run_case(sq, labels, direction, alpha)
        req(total == 10, 'bound for %s is %d, not 10' % (labels, total))
        ks = [r['k'] for r in recs]
        req(alpha + ks[0] * b <= lo and alpha + (ks[-1] + 1) * b > hi, 'strips do not cover centre range')
        polys = inner_polys(sqd, labels, a)
        nreal = realise_greedy(recs, polys, b, K.V)
        ne1v = e1v_centres_in_Y(sqd, recs, octs, polys, b)
        freed = tuple(i for i in S if i not in labels)
        caps = [len(r['greedy']) for r in recs]
        cases.append({'theorem': thm, 'obstacles': list(labels), 'freed_reference_labels': list(freed),
                      'direction': direction, 'phase': alpha, 'bound': total, 'capacities': caps,
                      'strips': [strip_record(r) for r in recs], 'realised_greedy_points': nreal,
                      'e1v_axis_centres_in_Y': ne1v})
        print('%s T=%s dir=%s alpha=%s caps=%s bound=%d  [W==H exact, greedy maximal, %d greedy pts realised, '
              '10 E1V centres in Y]' % (thm, labels, direction, alpha, caps, total, nreal))
    # every Theorem A set contains a Theorem B set (B implies A); report it
    implied = {}
    for labels, _ in SEVEN:
        implied[str(labels)] = [list(m) for m, _, _ in MINIMAL if set(m) <= set(labels)]
        req(implied[str(labels)], 'Theorem A set not implied by Theorem B')
    # ER6 regression: own kernel reproduces the master's six-obstacle intervals exactly
    with open(MASTER_ER6, encoding='utf-8') as fh:
        m = json.load(fh)
    reg = []
    for c in m['cases']:
        r = c['omitted_index']
        labels = tuple(c['obstacle_indices'])
        req(F(c['phase']) == ER6[r], 'master phase mismatch')
        total, recs, _, _ = run_case(sq, labels, 'V', ER6[r])
        req(total == c['capacity'] == 10, 'ER6 regression total')
        for mine, theirs in zip(recs, c['strips']):
            req([list(iv) for iv in mine['Y']] == [[F(u), F(v)] for u, v in theirs['projection']],
                'ER6 regression: projection differs')
            req(mine['greedy'] == [F(u) for u in theirs['greedy_points']], 'ER6 regression: greedy differs')
        reg.append({'omitted': r, 'bound': total, 'equal_to_master_intervals_and_greedy': True})
    cover_a = {r: [list(L_) for L_, _ in SEVEN if r not in L_] for r in ER6}
    cover_b = {r: [list(L_) for L_, _, _ in MINIMAL if r not in L_] for r in ER6}
    for r in ER6:
        req(cover_a[r] and cover_b[r], 'ER6 case %d not implied' % r)
    out = {'status': 'MAIN PASS', 'rho': K.RHO, 'inner_side': a, 'core_side': b, 'V': K.V,
           'centre_range': [lo, hi], 'e1v_sha256': E1V_SHA, 'e1v_pairs_interior_disjoint': npairs,
           'lemma_checks': {str(k): v for k, v in lem.items()},
           'min_centre_separation_between_references': minsep,
           'cases': cases, 'theorem_A_sets_implied_by_B': implied, 'er6_regression': reg,
           'er6_domain_r_contained_in_theorem_A_domains': {str(k): v for k, v in cover_a.items()},
           'er6_domain_r_contained_in_theorem_B_domains': {str(k): v for k, v in cover_b.items()}}
    write_json('out_main.json', out)
    print('ER6 regression: own W/H kernel == master intervals and greedy points in all 5 cases')
    print('every Theorem A set contains a Theorem B set; every ER6 omitted label r is covered by A and by B')
    print('MAIN PASS: 7 Theorem A sets and 6 Theorem B sets, all bounds = 10 '
          '(W == H exactly; E1V admissible; lemmas exact)')


# ------------------------------------------------------------------ controls
def poly_forbidden(poly, b):
    """Open forbidden set for an arbitrary convex obstacle polygon (toys only)."""
    hb = b / 2
    mk = K.convex_hull([(p[0] + sx * hb, p[1] + sy * hb) for p in poly for sx in (-1, 1) for sy in (-1, 1)])
    rows = []
    for k in range(len(mk)):
        p, q = mk[k], mk[(k + 1) % len(mk)]
        nx, ny = q[1] - p[1], p[0] - q[0]
        rows.append((nx, ny, nx * p[0] + ny * p[1]))
    return rows, mk


def cmd_controls():
    sq = load_e1v()
    a, b = K.inner_side(K.RHO), K.B_CORE
    res = {}
    phases = [F(j, 20) * b for j in range(20)]
    configs = [('all seven, inner 15/16, b=64/65', S, 'V', a, b),
               ('all seven, inner 15/16, b=64/65, horizontal', S, 'H', a, b),
               ('all seven, full unit obstacles, b=64/65', S, 'V', F(1), b),
               ('all seven, full unit obstacles, b=1', S, 'V', F(1), F(1))]
    configs += [('%s T=%s dir=%s' % (thm, lab, d), lab, d, a, b) for thm, lab, d, _ in ALL_CASES]
    for name, labels, d, aa, bb in configs:
        sqd = frame_of(sq, d)
        octs = octs_for(sqd, labels, aa, bb)
        polys = inner_polys(sqd, labels, aa)
        bounds = []
        for al in phases:
            tot, recs = K.capacity(octs, al, bb, K.V, 'W')
            e1v_centres_in_Y(sqd, recs, octs, polys, bb)
            req(tot >= 10, 'bound < 10 contradicts the E1V control')
            bounds.append(tot)
        res[name] = {'min_over_20_phases': min(bounds), 'max': max(bounds), 'bounds': bounds}
        print('%-52s ten E1V centres admissible and in Y; 20 phases min=%d max=%d'
              % (name, min(bounds), max(bounds)))
    tot, recs = K.capacity(octs_for(sq, S, F(1), F(1)), F(0), F(1), K.V, 'W')
    req(tot == 10, 'seven full obstacles, b=1, alpha=0 should give 10')
    res['seven_full_b1_alpha0'] = [len(r['greedy']) for r in recs]
    print('seven full obstacles, b=1, alpha=0: caps %s = %d (tight)' % (res['seven_full_b1_alpha0'], tot))
    # negative control: E1 and E1V have exactly ten squares of tilt <= 1/64
    req(sha256_file(E1_PATH) == E1_SHA, 'E1 candidate_data sha256 mismatch')
    with open(E1_PATH, encoding='utf-8') as fh:
        e1 = json.load(fh)
    mins = [min(abs(F(e['cos'])), abs(F(e['sin']))) for e in e1['squares']]
    cnt_e1 = sum(1 for m in mins if m <= F(1, 64))
    req(len(mins) == 17 and cnt_e1 == 10, 'E1 near-axis count != 10')
    big = min(m for m in mins if m > F(1, 64))
    req(big > F(1, 2), 'E1 tilted squares not far from axis')
    cnt_v = sum(1 for (_, c, t) in sq if min(abs(c), abs(t)) <= F(1, 64))
    req(cnt_v == 10, 'E1V near-axis count != 10')
    res['negative_control'] = {'E1_squares_with_min_frame_le_1_64': cnt_e1,
                               'E1V_squares_with_min_frame_le_1_64': cnt_v,
                               'E1_smallest_min_frame_among_tilted': str(big)[:30]}
    print('negative control: E1 and E1V have exactly 10 squares with min(|c|,|t|) <= 1/64 '
          '(tilted: min(|c|,|t|) > 1/2); no domain of Theorems A/B (needs 11) contains E1, E1V '
          'or any symmetry image')
    toys = {}
    o1 = poly_forbidden([(F(0), F(0)), (F(1), F(0)), (F(1), F(1)), (F(0), F(1))], F(1))
    o2 = poly_forbidden([(F(2), F(0)), (F(3), F(0)), (F(3), F(1)), (F(2), F(1))], F(1))
    Y = K.project_witness(F(1, 2), F(5, 2), F(1, 2), F(1, 2), [o1, o2])
    Yh = K.project_sweep(F(1, 2), F(5, 2), F(1, 2), F(1, 2), [o1, o2])
    req(Y == Yh == [(F(1, 2), F(1, 2))], 'toy point component')
    toys['point_component'] = Y
    o1 = poly_forbidden([(F(0), F(0)), (F(1), F(0)), (F(1), F(2)), (F(0), F(2))], F(1))
    o2 = poly_forbidden([(F(2), F(0)), (F(3), F(0)), (F(3), F(2)), (F(2), F(2))], F(1))
    Y = K.project_witness(F(1, 2), F(5, 2), F(1, 2), F(3, 2), [o1, o2])
    Yh = K.project_sweep(F(1, 2), F(5, 2), F(1, 2), F(3, 2), [o1, o2])
    req(Y == Yh == [(F(1, 2), F(3, 2))] and len(K.greedy(Y, F(1))) == 2, 'toy segment component')
    toys['segment_component'] = Y
    Ya = K.project_witness(F(1, 2), F(3, 2), F(1, 2), F(3, 2), [o1, o2])
    Yb = K.project_witness(F(3, 2), F(5, 2), F(1, 2), F(3, 2), [o1, o2])
    req(Ya == Yb == [(F(1, 2), F(3, 2))], 'toy strip boundary')
    Ys = K.project_witness(F(1, 2) + F(1, 10**9), F(3, 2) - F(1, 10**9), F(1, 2), F(3, 2), [o1, o2])
    req(Ys == [], 'toy: shrunken strip should lose the boundary segment')
    toys['strip_boundary_closed_both'] = [Ya, Yb]
    toys['strip_boundary_shrunk'] = Ys
    # slanted corridor 0<=x<=1, x<=y<=x+1 inside [0,1]x[0,2]: no unit-square centre
    lower = poly_forbidden([(F(0), F(0)), (F(1), F(0)), (F(1), F(1))], F(1))
    upper = poly_forbidden([(F(0), F(1)), (F(0), F(2)), (F(1), F(2))], F(1))
    Yc = K.project_witness(F(1, 2), F(1, 2), F(1, 2), F(3, 2), [lower, upper])
    Ycs = K.project_sweep(F(1, 2), F(1, 2), F(1, 2), F(3, 2), [lower, upper])
    req(Yc == Ycs == [], 'corridor control should be empty')
    toys['slanted_corridor'] = Yc
    print('toys: point {1/2} kept; segment [1/2,3/2] kept (capacity 2); boundary segment seen by both '
          'closed strips, lost by shrunken strips; slanted corridor has no unit-square centre')
    res['toys'] = toys
    write_json('out_controls.json', res)
    print('CONTROLS PASS')


# ------------------------------------------------------------------ mutations
def cmd_mutations():
    sq = load_e1v()
    b = K.B_CORE
    lo, hi = b / 2, K.V - b / 2
    out = {'rho': {}, 'drop': {}, 'conventions': {}}
    rhos = [F(1, 128), F(1, 120), F(1, 112), F(1, 104), F(1, 96), F(1, 88), F(1, 80),
            F(1, 72), F(1, 64), F(1, 56), F(1, 48)]
    for thm, labels, direction, alpha in ALL_CASES:
        key = '%s %s %s' % (thm, labels, direction)
        seq = []
        prev = None
        for rho in rhos:
            lemma_checks(sq, rho)          # the hypotheses remain valid at this rho
            tot = run_case(sq, labels, direction, alpha, rho=rho, both=False)[0]
            if prev is not None:
                req(tot >= prev, 'rho monotonicity violated')
            prev = tot
            seq.append(tot)
        first = next((str(r) for r, v in zip(rhos, seq) if v > 10), None)
        out['rho'][key] = {'rhos': rhos, 'bounds': seq, 'first_rho_with_bound_gt_10': first}
        base, brecs, octs, sqd = run_case(sq, labels, direction, alpha, both=False)
        drops = {}
        for i in labels:
            sub = tuple(j for j in labels if j != i)
            tot, recs, _, _ = run_case(sq, sub, direction, alpha, both=False)
            for p, q in zip(recs, brecs):
                req(len(p['greedy']) >= len(q['greedy']), 'drop monotonicity violated')
            drops[str(i)] = {'set': sub, 'bound': tot, 'caps': [len(r['greedy']) for r in recs]}
        out['drop'][key] = drops
        a = K.inner_side(K.RHO)
        # (a,b]-strips: index set k with (alpha+kb, alpha+(k+1)b] meeting [lo,hi];
        # projection over the same closed strips
        tot_right = 0
        k = -10
        while alpha + k * b < hi:
            if alpha + (k + 1) * b >= lo:
                x0, x1 = alpha + k * b, alpha + (k + 1) * b
                xl, xr = max(x0, lo), min(x1, hi)
                Y = K.project_witness(xl, xr, lo, hi, octs) if xl <= xr else []
                tot_right += len(K.greedy(Y, b))
            k += 1
        tot_shr = K.capacity(octs, alpha, b, K.V, 'W', xshrink=F(1, 10**9))[0]
        tot_grow = K.capacity(octs_for(sqd, labels, a + F(1, 10**9), b), alpha, b, K.V, 'W')[0]
        scan = [K.capacity(octs, F(j, 40) * b, b, K.V, 'W')[0] for j in range(40)]
        req(min(scan) >= 10, 'phase scan below 10')
        octs_t = K.transpose_octs(octs)
        scan_t = [K.capacity(octs_t, F(j, 40) * b, b, K.V, 'W')[0] for j in range(40)]
        req(min(scan_t) >= 10, 'transposed scan below 10')
        req(tot_right == base, '(a,b] convention changed the bound')
        req(tot_shr <= base and tot_grow <= base, 'unsafe mutation increased the bound')
        out['conventions'][key] = {
            'base': base, 'right_closed_strips': tot_right, 'shrunk_strips_1e-9': tot_shr,
            'grown_obstacles_1e-9': tot_grow, 'same_direction_phase_scan_40': scan,
            'other_direction_phase_scan_40': scan_t}
        print('%s rho-seq=%s first>10 at %s | drop->%s | (a,b]=%d shrunk=%d grown=%d | '
              'scan min %d max %d | other dir min %d max %d'
              % (key, seq, first, {i: v['bound'] for i, v in drops.items()}, tot_right, tot_shr,
                 tot_grow, min(scan), max(scan), min(scan_t), max(scan_t)))
        sys.stdout.flush()
    write_json('out_mutations.json', out)
    print('MUTATIONS PASS')


# ------------------------------------------------------------------ cross
def cmd_cross():
    """Second check with er6-audit's er6_lib.py (Team B worker er6-audit, run
    20260924-01; attribution: that file's author is the er6-audit worker).
    Imported read-only, sha256-pinned; not part of the primary kernel."""
    path = os.path.join(AUDIT_LIB_DIR, 'er6_lib.py')
    req(sha256_file(path) == AUDIT_LIB_SHA, 'er6_lib.py sha256 mismatch')
    sys.path.insert(0, AUDIT_LIB_DIR)
    import er6_lib as A
    sq = load_e1v()
    a, b = K.inner_side(K.RHO), K.B_CORE
    lo, hi = b / 2, K.V - b / 2
    res = []
    for thm, labels, direction, alpha in ALL_CASES:
        total, recs, _, sqd = run_case(sq, labels, direction, alpha, both=False)
        regions = [A.forbidden_centres(A.square_vertices(sqd[i][0][0], sqd[i][0][1], sqd[i][1], sqd[i][2], a), b)
                   for i in labels]
        tot_a = 0
        for r in recs:
            xl, xr = r['clip']
            ys = A.sweep_projection(xl, xr, lo, hi, regions)
            yc, _n = A.clip_projection(xl, xr, lo, hi, regions)
            req(list(ys) == r['Y'] == list(yc), 'cross: er6_lib projection differs for %s' % (labels,))
            g = A.greedy_points(ys, b)
            req(g == r['greedy'], 'cross: greedy differs')
            tot_a += len(g)
        req(tot_a == total == 10, 'cross totals')
        res.append({'theorem': thm, 'set': labels, 'direction': direction, 'phase': alpha,
                    'bound_own': total, 'bound_er6_lib_sweep_and_clip': tot_a})
        print('%s T=%s dir=%s: own W == er6_lib sweep == er6_lib clip on every strip; bound %d'
              % (thm, labels, direction, tot_a))
    write_json('out_cross.json', {'status': 'CROSS PASS', 'er6_lib_sha256': AUDIT_LIB_SHA, 'cases': res})
    print('CROSS PASS')


# ------------------------------------------------------------------ probe
def cmd_probe():
    sq = load_e1v()
    a, b = K.inner_side(K.RHO), K.B_CORE
    lo, hi = b / 2, K.V - b / 2
    step = F(1, 32)
    grid = []
    v = lo
    while v <= hi:
        grid.append(v)
        v += step
    grid.append(hi)
    res = {}
    for thm, labels, direction, alpha in ALL_CASES:
        total, recs, octs, sqd = run_case(sq, labels, direction, alpha, both=False)
        polys = inner_polys(sqd, labels, a)
        nfree = 0
        for x in grid:
            r = [r for r in recs if r['strip'][0] <= x < r['strip'][1]]
            req(len(r) == 1, 'probe: strip assignment')
            Y = r[0]['Y']
            for y in grid:
                core = K.axis_square((x, y), b)
                forb = any(K.in_open(rows, (x, y)) for rows, _ in octs)
                if all(K.interiors_disjoint(core, P) for P in polys):
                    nfree += 1
                    req(any(p <= y <= q for p, q in Y), 'probe: free centre height outside Y (Y too small)')
                    req(not forb, 'probe: row/SAT mismatch')
                else:
                    req(forb, 'probe: SAT/row mismatch')
        res['%s %s %s' % (thm, labels, direction)] = {'grid_points': len(grid) ** 2, 'free_points': nfree}
        print('%s T=%s dir=%s grid %d^2: %d free centres (vertex-SAT), all heights inside Y; row test == SAT'
              % (thm, labels, direction, len(grid), nfree))
        sys.stdout.flush()
    write_json('out_probe.json', res)
    print('PROBE PASS')


# ------------------------------------------------------------------ lemma sampling
def cmd_lemma():
    """Exact random test of the inner-obstacle lemma (a sanity test; the lemma is
    proved analytically in ER6PLUS.tex).  Deterministic seed.  Actual frames are
    exact rational unit frames c=(1-s^2)/(1+s^2), t=2s/(1+s^2) with each
    component within rho of the reference; centres within rho componentwise,
    including the corners of the centre box.  Every corner of the reference-
    oriented concentric square of side 15/16 must lie in the actual unit square.
    Mutation: side 99/100 (larger than the sharp side ~0.967) must fail somewhere."""
    import math
    import random
    rng = random.Random(20260924)
    sq = load_e1v()
    rho = K.RHO
    a = K.inner_side(rho)
    tested = 0
    fails_big = 0
    for i in S:
        z0, c0, t0 = sq[i]
        th0 = math.atan2(float(t0), float(c0))      # float only to propose samples
        frames = []
        while len(frames) < 40:
            d = rng.uniform(-1, 1) * float(rho) * 1.3
            s = F(math.tan((th0 + d) / 2)).limit_denominator(10**7)
            c = (1 - s * s) / (1 + s * s)
            t = 2 * s / (1 + s * s)
            req(c * c + t * t == 1, 'sample frame not unit')
            if abs(c - c0) <= rho and abs(t - t0) <= rho:
                frames.append((c, t))
        offs = [(dx * rho, dy * rho) for dx in (-1, 0, 1) for dy in (-1, 0, 1)]
        offs += [(F(rng.randint(-1000, 1000), 1000) * rho, F(rng.randint(-1000, 1000), 1000) * rho)
                 for _ in range(6)]
        corners = K.square_corners(z0, c0, t0, a)
        big = K.square_corners(z0, c0, t0, F(99, 100))
        for c, t in frames:
            for dx, dy in offs:
                z = (z0[0] + dx, z0[1] + dy)
                for p in corners:
                    w = (p[0] - z[0], p[1] - z[1])
                    req(abs(c * w[0] + t * w[1]) <= F(1, 2) and abs(-t * w[0] + c * w[1]) <= F(1, 2),
                        'inner-obstacle lemma violated by a sample (label %d)' % i)
                tested += 1
                if any(abs(c * (p[0] - z[0]) + t * (p[1] - z[1])) > F(1, 2) or
                       abs(-t * (p[0] - z[0]) + c * (p[1] - z[1])) > F(1, 2) for p in big):
                    fails_big += 1
    req(fails_big > 0, 'mutation side 99/100 never failed: the sampling test has no teeth')
    write_json('out_lemma.json', {'samples': tested, 'side_15_16_all_contained': True,
                                  'side_99_100_failures': fails_big})
    print('lemma sampling: %d exact samples (7 labels x 40 frames x 15 centres), side 15/16 always '
          'contained; mutation side 99/100 fails in %d samples' % (tested, fails_big))
    print('LEMMA PASS')


# ------------------------------------------------------------------ explore
def cmd_explore():
    """Discovery scan (observation only): minimal strip bound over 40 phases in
    both directions for every subset of S of size 2..5.  Exact arithmetic, but
    the phase grid is a search; only the stated (set, direction, phase) triples
    are claimed, and the scan proves nothing about sets it reports above 10."""
    sq = load_e1v()
    a, b = K.inner_side(K.RHO), K.B_CORE
    res = {}
    phases = [F(j, 40) * b for j in range(40)]
    for size in (5, 4, 3, 2):
        for labels in itertools.combinations(S, size):
            best = None
            for d in ('V', 'H'):
                octs = octs_for(frame_of(sq, d), labels, a, b)
                for al in phases:
                    t = K.capacity(octs, al, b, K.V, 'W')[0]
                    req(t >= 10, 'explore: bound below 10 contradicts E1V control')
                    if best is None or t < best[0]:
                        best = (t, d, al)
            res[str(labels)] = {'min_bound': best[0], 'direction': best[1], 'phase': best[2]}
            print('%s min %d (%s, %s)%s' % (labels, best[0], best[1], best[2], '  <= 10' if best[0] <= 10 else ''))
            sys.stdout.flush()
    ten = [k for k, v in res.items() if v['min_bound'] == 10]
    write_json('out_explore.json', {'note': 'discovery scan; observation only', 'sets': res,
                                    'sets_with_bound_10': ten})
    print('EXPLORE DONE (observation only): %d subsets reach 10' % len(ten))


def cmd_all():
    """main, cross, controls, lemma, mutations, probe (not the discovery scan)."""
    for f in (cmd_main, cmd_cross, cmd_controls, cmd_lemma, cmd_mutations, cmd_probe):
        f()
    print('ER6PLUS PASS: Theorem A (7 five-obstacle sets) and Theorem B (6 sets) certified; '
          'cross-check, controls, lemma sampling, mutations and probe passed')


if __name__ == '__main__':
    cmds = {'main': cmd_main, 'controls': cmd_controls, 'mutations': cmd_mutations,
            'cross': cmd_cross, 'probe': cmd_probe, 'explore': cmd_explore, 'lemma': cmd_lemma,
            'all': cmd_all}
    if len(sys.argv) != 2 or sys.argv[1] not in cmds:
        raise SystemExit('usage: python erp_check.py ' + '|'.join(cmds))
    try:
        cmds[sys.argv[1]]()
    except CheckError as exc:
        print('FAIL:', exc)
        raise SystemExit(1)
