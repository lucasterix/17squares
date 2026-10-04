"""Exact controls for AVAILABILITY.tex and INTERFACE_v2.tex (B-20260924-011, stage 2).

Team B worker `iface`, run 20260924-07.  Replay from the repository root
(Python 3 standard library only):

    python teams/team-b/runs/20260924-07/iface/check_availability.py

Exact arithmetic throughout: fractions.Fraction, plus exact numbers a + b*sqrt(2)
with a, b rational (sign decided by comparing squares).  Every check is an
explicit raise; nothing depends on assert, but never run with -O anyway.
Writes CHECKS_STAGE2.json next to this file (deterministic) and prints PASS.

The stage-1 module check_interface.py (same author) is imported for the ISC
certificate functions only; its main() is not executed.

Sections (numbers refer to AVAILABILITY.tex unless stated):
  1  inputs and legality of E1V
  2  Lemma 1 (chord formula and lower bounds) on exact instances
  3  Lemma 4 (lattice counting) on E1V at 38 generic phases
  4  Proposition 7 (E1V: a three-core line with two non-owner centres)
  5  Proposition 8 (E1V: the band bound of Corollary 5 is attained)
  6  Example 9 (E1V: a fourth owner of arbitrary tilt)
  7  frame-free centre budget on E1V and on two admitted model witnesses
  8  NOTCH values (admitted NOTCH V2, Theorem 1) and the candidate
     MULTI-NOTCH value, for comparison only
  9  ISC (stage 1) on the 4.6743 centre-star ceiling witness
 10  INTERFACE_v2 repairs R1 and R2
 11  the adversary's exact drop point '4-16': ISC excludes, notch at 7 holds
"""
import hashlib
import json
import sys
from fractions import Fraction as F
from itertools import combinations
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.dont_write_bytecode = True   # no __pycache__ next to the evidence
import check_interface as ci  # noqa: E402  (stage-1 functions, same author)

S = F(3937, 4000)          # core side for unsigned tilt <= 1/64
V = F(11689, 2500)         # container side of the negative control E1V
LW = F(2337, 500)          # joint witness container
LC = F(46743, 10000)       # centre-star ceiling witness container
D0 = V - 4 * S             # = 3693/5000, left end of the generic phase interval
PINS = {
    'inputs/e1v.json': '80517f416215e07ae4202a28d53c9fdbb0f3e6d27ebf00de9d059d82ddbddc70',
    'inputs/WITNESS_SIMPLE.json': '1436aff5aa0165546fa591204e3eb72493163b4f9a5721b28a2d8dadb5811628',
    'inputs_stage2/RELAXATION_WITNESS_SIMPLE.json':
        'fb26342aa2a3e9a155df291d613773f61879f465613e3bb291e09c492577effc',
    'COUNTEREXAMPLE_S1.json': '772b1c7dcd753c42384947075b1ca366569f2166560d29c5fa8d1f154abc9b14',
    '../iface-adv/AUDIT_CHECKS.json': 'c3de57e6b985ed24ecaeeb71b0a0a2fab270af07d83207f6d479c7bc62dfa2b7',
}


def need(cond, msg):
    if not cond:
        raise RuntimeError('CHECK FAILED: ' + msg)


def raw(rel):
    b = (HERE / rel).read_bytes()
    need(hashlib.sha256(b).hexdigest() == PINS[rel], 'pinned sha256 of ' + rel)
    return b


def load_config(rel):
    d = json.loads(raw(rel))
    C = [(F(q['x']), F(q['y'])) for q in d['squares']]
    U = [(F(q['cos']), F(q['sin'])) for q in d['squares']]
    for u in U:
        need(u[0] * u[0] + u[1] * u[1] == 1, 'unit frame in ' + rel)
    return F(d['L']), C, U


# ------------------------------------------------ exact numbers a + b*sqrt(2)
def sgn2(a, b):
    """Sign of a + b*sqrt(2) for rationals a, b."""
    if a >= 0 and b >= 0:
        return 0 if (a == 0 and b == 0) else 1
    if a <= 0 and b <= 0:
        return -1
    if a > 0:                      # b < 0
        return 1 if a * a > 2 * b * b else -1
    return 1 if 2 * b * b > a * a else -1   # a < 0 < b


def ge_min1_sqrt2(length, delta):
    """length >= min(1, sqrt2 - 2|delta|) (exact)."""
    return length >= 1 or sgn2(length + 2 * abs(delta), F(-1)) >= 0


def lb_term(delta):
    """min(1, sqrt2 - 2|delta|) as (a, b) meaning a + b sqrt2, for |delta| < 1/2."""
    dl = abs(delta)
    # sqrt2 - 2 dl >= 1  iff  dl <= (sqrt2 - 1)/2  iff  (1 + 2dl) <= sqrt2
    if sgn2(-(1 + 2 * dl), F(1)) >= 0:
        return (F(1), F(0))
    return (-2 * dl, F(1))


def within_sqrt2m1_half(delta):
    """|delta| <= (sqrt2 - 1)/2 exactly."""
    return sgn2(-(1 + 2 * abs(delta)), F(1)) >= 0


# ------------------------------------------------------------- geometry
def folded(u):
    """(cos t, sin t) of the unsigned tilt t in [0, pi/4] of frame u."""
    a, b = abs(u[0]), abs(u[1])
    return (max(a, b), min(a, b))


def near_axis(u):
    """Exact classification of unsigned tilt <= 1/64: tan t <= 1/64 suffices
    (tan x >= x), tan t >= 64/4095 >= tan(1/64) (tan x <= x/(1-x^2)) refutes."""
    c, s = folded(u)
    r = s / c
    if r <= F(1, 64):
        return True
    if r >= F(64, 4095):
        return False
    raise RuntimeError('tilt classification undecided')


def chord(c, u, X, axis=0):
    """Exact length of the intersection of the closed unit square Q(c,u) with the
    line {z_axis = X}; None if the line misses the interior of the square."""
    vs = ci.vertices(c, u)
    o = 1 - axis
    lo = min(p[axis] for p in vs)
    hi = max(p[axis] for p in vs)
    if not (lo < X < hi):
        return None
    ys = []
    # ci.vertices lists (s,t) = (-1,-1),(-1,1),(1,-1),(1,1); reorder cyclically
    cyc = [vs[0], vs[1], vs[3], vs[2]]
    for k in range(4):
        p, q = cyc[k], cyc[(k + 1) % 4]
        if (p[axis] - X) * (q[axis] - X) <= 0 and p[axis] != q[axis]:
            ys.append(p[o] + (X - p[axis]) * (q[o] - p[o]) / (q[axis] - p[axis]))
    need(len(ys) >= 2, 'chord endpoints')
    return max(ys) - min(ys)


def formula_len(u, delta):
    """Lemma 1: min(1/c, (w/2 - |delta|)/(c s)) (s > 0), or 1 (s = 0, |delta| < 1/2)."""
    c, s = folded(u)
    if s == 0:
        return F(1)
    return min(1 / c, ((c + s) / 2 - abs(delta)) / (c * s))


def core_meets(c, X, axis=0):
    return c[axis] - S / 2 < X < c[axis] + S / 2


def generic_phase(a, C, idx, axis):
    """No core endpoint of the listed squares lies in a + S*Z (checked for the
    lattice points in (-S, 5S), which contain all endpoints in [0, V])."""
    for i in idx:
        for e in (C[i][axis] - S / 2, C[i][axis] + S / 2):
            q = (e - a) / S
            if q.denominator == 1:
                return False
    return True


def lattice_counts(a, C, near, axis):
    lines = [a + k * S for k in range(4)]
    n = [sum(1 for i in near if core_meets(C[i], X, axis)) for X in lines]
    # each open core projection contains exactly one of the four lines
    for i in near:
        need(sum(1 for X in lines if core_meets(C[i], X, axis)) == 1, 'one lattice point per core')
    return n


def band(C, X, axis, owners, n=17):
    return [j for j in range(n) if j not in owners and abs(C[j][axis] - X) < F(1, 2)]


# ------------------------------------------------------------- NOTCH values
def notch_M2(a, d, b):
    """M^2 = squared distance from 0 to segment [(a,d),(d,b)] (NOTCH V2, (3))."""
    v, w = (a, d), (d, b)
    if v == w:
        return v[0] ** 2 + v[1] ** 2
    dv = (v[0] - w[0], v[1] - w[1])
    t = -(w[0] * dv[0] + w[1] * dv[1]) / (dv[0] ** 2 + dv[1] ** 2)
    t = max(F(0), min(F(1), t))
    z = (w[0] + t * dv[0], w[1] + t * dv[1])
    return z[0] ** 2 + z[1] ** 2


def seg_dist2(v, w):
    if v == w:
        return v[0] ** 2 + v[1] ** 2
    dv = (v[0] - w[0], v[1] - w[1])
    t = max(F(0), min(F(1), -(w[0] * dv[0] + w[1] * dv[1]) / (dv[0] ** 2 + dv[1] ** 2)))
    z = (w[0] + t * dv[0], w[1] + t * dv[1])
    return z[0] ** 2 + z[1] ** 2


def axis_parallel(u):
    return folded(u)[1] == 0


def notch_left_column(C, U, low, up, mid):
    """Rectangles = the axis-parallel squares low, up; intruder centre mid to
    the right of their common (truncated) right edge.  Returns the NOTCH data."""
    need(axis_parallel(U[low]) and axis_parallel(U[up]), 'notch owners axis-parallel')
    X = min(C[low][0], C[up][0]) + F(1, 2)
    need(abs(C[low][0] - C[up][0]) < 1, 'positive horizontal overlap (truncation)')
    d = C[mid][0] - X
    a = (C[up][1] - F(1, 2)) - C[mid][1]
    b = C[mid][1] - (C[low][1] + F(1, 2))
    return X, a, d, b


def notch_row_above(C, U, left, right, mid):
    """Rectangles left, right with common (truncated) top edge; intruder above.
    Rotating by -pi/2 puts the rectangles on the left; the left square becomes upper."""
    need(axis_parallel(U[left]) and axis_parallel(U[right]), 'notch owners axis-parallel')
    Y = min(C[left][1], C[right][1]) + F(1, 2)
    d = C[mid][1] - Y
    a = C[mid][0] - (C[left][0] + F(1, 2))
    b = (C[right][0] - F(1, 2)) - C[mid][0]
    return Y, a, d, b


def notch_row_below(C, U, left, right, mid):
    """Rectangles left, right with common (truncated) bottom edge; intruder below.
    Rotating by +pi/2 puts the rectangles on the left; the right square becomes upper."""
    need(axis_parallel(U[left]) and axis_parallel(U[right]), 'notch owners axis-parallel')
    Y = max(C[left][1], C[right][1]) - F(1, 2)
    d = Y - C[mid][1]
    a = (C[right][0] - F(1, 2)) - C[mid][0]
    b = C[mid][0] - (C[left][0] + F(1, 2))
    return Y, a, d, b


def notch_record(a, d, b):
    hyp = (0 < d < F(1, 2)) and a >= 0 and b >= 0 and a + b < 1
    m2 = notch_M2(a, d, b)
    return {'a': float(a), 'd': float(d), 'b': float(b), 'hypotheses_hold': hyp,
            'M2': str(m2), 'M2_float': float(m2),
            'verdict': ('no orientation avoids both rectangles (M<1/2)' if hyp and m2 < F(1, 4)
                        else ('criterion satisfied (M>=1/2)' if hyp else 'NOTCH hypotheses fail'))}


# ------------------------------------------------------------------ main
def main():
    out = {'arithmetic': 'exact Fractions and exact a+b*sqrt2 sign tests; author controls, not an audit',
           'inputs_sha256': {k: v for k, v in PINS.items()}}

    # ---------------------------------------------------------------- 1
    Le, Ce, Ue = load_config('inputs/e1v.json')
    Lw, Cw, Uw = load_config('inputs/WITNESS_SIMPLE.json')
    Lc, Cc, Uc = load_config('inputs_stage2/RELAXATION_WITNESS_SIMPLE.json')
    need(Le == V and Lw == LW and Lc == LC, 'container sides')
    need(Ue == Uw == Uc, 'E1V, joint witness and ceiling witness share the frames u* exactly')
    for a, b in combinations(range(17), 2):
        need(ci.sat_disjoint(Ce[a], Ue[a], Ce[b], Ue[b]), 'E1V pair %d-%d' % (a, b))
    need(all(ci.contained(c, u, Le) for c, u in zip(Ce, Ue)), 'E1V contained')
    near = [i for i in range(17) if near_axis(Ue[i])]
    exc = [i for i in range(17) if i not in near]
    need(near == [1, 2, 6, 9, 10, 11, 12, 14, 15, 16] and len(exc) == 7, 'E1V: A = 10 near-axis, k = 7')
    rws = json.loads(raw('inputs_stage2/RELAXATION_WITNESS_SIMPLE.json'))
    need(rws['near_indices'] == near and F(rws['sigma']) == S, 'ceiling witness uses the same near set and s')
    out['E1V'] = {'legal_136_pairs_contained': True, 'near_axis': near, 'exceptional': exc,
                  'A': len(near), 'k': len(exc)}

    # ---------------------------------------------------------------- 2
    frames = sorted({folded(u) for u in Ue}) + [
        (F(4, 5), F(3, 5)), (F(120, 169), F(119, 169)), (F(21, 29), F(20, 29)),
        (F(16640, 16642), F(258, 16642))]
    deltas = [F(k, 200) for k in range(0, 100)]
    n_checked = 0
    for (c, s) in frames:
        u = (c, s)
        need(c * c + s * s == 1 and c >= s >= 0, 'folded frame')
        for dl in deltas:
            for sg in (1, -1):
                X = sg * dl
                L1 = chord((F(0), F(0)), u, X)
                need(L1 is not None and L1 == formula_len(u, X), 'Lemma 1 formula, frame %s delta %s' % (u, X))
                need(ge_min1_sqrt2(L1, X), 'Lemma 1(a) lower bound')
                if 2 * dl <= c - s:
                    need(L1 == 1 / c, 'Lemma 1(c) flat part')
                if within_sqrt2m1_half(X):
                    need(L1 >= 1, 'Lemma 1(b) unit chord zone')
                # the same for the horizontal chord (quarter-turn symmetry)
                L2 = chord((F(0), F(0)), u, X, axis=1)
                need(L2 == L1, 'horizontal chord equals vertical chord (quarter turn)')
                n_checked += 1
    # Lemma 1(d): near-axis frame (tilt 2 atan(1/129) < 1/64) and |delta| < s/2
    un = (F(16640, 16642), F(258, 16642))
    need(near_axis(un), 'test frame is near-axis')
    need(F(8063, 8192) > S, 'cos(1/64) - sin(1/64) >= 8063/8192 > s')
    for k in range(0, 50):
        X = S / 2 * F(k, 50)
        need(chord((F(0), F(0)), un, X) >= 1, 'Lemma 1(d)')
    out['lemma1_instances'] = {'frames': [[str(c), str(s)] for c, s in frames], 'delta_grid': '0..99/200, both signs',
                               'instances_checked': n_checked}

    # ---------------------------------------------------------------- 3
    phases = []
    for axis in (0, 1):
        for j in range(1, 20):
            a = D0 + (S - D0) * F(j, 20)
            need(generic_phase(a, Ce, near, axis), 'generic phase')
            n = lattice_counts(a, Ce, near, axis)
            need(sum(n) == 10 and max(n) <= 4, 'counting identity')
            three = sum(1 for x in n if x >= 3)
            full = sum(1 for x in n if x == 4)
            need(three + full >= 10 - 8, 'Lemma 4: #(>=3) + #(=4) >= A - 8')
            phases.append({'axis': 'x' if axis == 0 else 'y', 'phase': str(a), 'counts': n})
    # full column / full row at EVERY generic phase: the common intervals contain [D0, S]
    col = [2, 6, 15, 1]
    row = [2, 9, 12, 11]
    need(max(Ce[i][0] for i in col) - S / 2 < D0 and min(Ce[i][0] for i in col) + S / 2 > S, 'E1V left column full at all phases')
    need(max(Ce[i][1] for i in row) - S / 2 < D0 and min(Ce[i][1] for i in row) + S / 2 > S, 'E1V bottom row full at all phases')
    out['lemma4_E1V_phases'] = phases
    out['E1V_full_left_column_and_bottom_row_at_every_generic_phase'] = True

    # ---------------------------------------------------------------- 4
    Y = F(37, 10)
    b = Y - 3 * S
    need(D0 < b < S and generic_phase(b, Ce, near, 1), 'Y = 37/10 is the top lattice row of a generic phase')
    owners = [i for i in near if core_meets(Ce[i], Y, 1)]
    need(owners == [1, 10, 14], 'exactly three near-axis cores meet Y = 37/10')
    P = band(Ce, Y, 1, owners)
    need(P == [0, 7], 'non-owner centres in the open band |y - 37/10| < 1/2 are exactly 0 and 7')
    need(all(not within_sqrt2m1_half(Ce[j][1] - Y) for j in P), 'no fourth owner: both deltas > (sqrt2-1)/2')
    need(all(Ce[j][1] < Y for j in P), 'both on the lower side (one-sided strip)')
    ch = {i: chord(Ce[i], Ue[i], Y, axis=1) for i in range(17)}
    tot = sum(x for x in ch.values() if x is not None)
    need(tot <= Le, 'Lemma 2 on the legal packing E1V at Y = 37/10')
    need(all(ch[i] >= 1 for i in owners), 'owner chords >= 1')
    # budget of Corollary 6 evaluated: sum of lower terms <= L - (owner chords)
    lt = [lb_term(Ce[j][1] - Y) for j in P]
    sa, sb = sum(t[0] for t in lt), sum(t[1] for t in lt)
    H = sum(ch[i] for i in owners)
    need(sgn2(Le - H - sa, -sb) >= 0, 'band budget holds at E1V (necessary condition)')
    out['prop7_E1V_three_core_row'] = {
        'line': 'y = 37/10', 'phase_b': str(b), 'owners': owners, 'non_owner_centres_in_band': P,
        'deltas_float': [float(Ce[j][1] - Y) for j in P], 'owner_chords': [str(ch[i]) for i in owners],
        'all_chords_sum_float': float(tot), 'L_float': float(Le),
        'meaning': 'at-most-one fails for three-core lines in an actual legal packing with A=10, L=V'}

    # ---------------------------------------------------------------- 5
    res5 = {}
    for axis, X, expect_own, expect_P in ((0, F(19, 20), [1, 2, 6, 15], [7]), (1, F(19, 20), [2, 9, 11, 12], [13])):
        need(D0 < X < S and generic_phase(X, Ce, near, axis), 'lattice line of a generic phase')
        own = [i for i in near if core_meets(Ce[i], X, axis)]
        need(own == expect_own, 'four near-axis owners')
        P = band(Ce, X, axis, own)
        need(P == expect_P, 'exactly one non-owner centre in the band')
        dl = abs(Ce[P[0]][axis] - X)
        # Corollary 5: 2 delta >= sqrt2 - (L - 4)  iff  (2 delta + L - 4)^2 >= 2
        need((2 * dl + Le - 4) >= 0 and (2 * dl + Le - 4) ** 2 >= 2, 'depth bound of Corollary 5')
        res5['xy'[axis] + '=19/20'] = {'owners': own, 'non_owner': P, 'delta_float': float(dl)}
    out['prop8_E1V_band_bound_attained'] = res5
    # the same four-owner bands in the two admitted model witnesses (comparison, Section 6)
    res5w = {}
    for name, C in (('joint_witness', Cw), ('ceiling_witness', Cc)):
        for axis, X, expect_own, expect_P in ((0, F(19, 20), [1, 2, 6, 15], [7]), (1, F(19, 20), [2, 9, 11, 12], [13])):
            own = [i for i in near if core_meets(C[i], X, axis)]
            need(own == expect_own, name + ': four near-axis owners')
            P = band(C, X, axis, own)
            need(P == expect_P, name + ': exactly one further centre in the four-owner band')
            res5w[name + ' ' + 'xy'[axis] + '=19/20'] = {'owners': own, 'non_owner': P}
    out['four_owner_bands_witnesses'] = res5w

    # ---------------------------------------------------------------- 6
    X = F(39, 10)
    a6 = X - 3 * S
    need(D0 < a6 < S and generic_phase(a6, Ce, near, 0), 'X = 39/10 is the right lattice column of a generic phase')
    own = [i for i in near if core_meets(Ce[i], X, 0)]
    need(own == [11, 14, 16], 'three near-axis cores meet X = 39/10')
    need(within_sqrt2m1_half(Ce[5][0] - X), 'square 5 (exceptional) is centred within (sqrt2-1)/2 of X')
    c5 = chord(Ce[5], Ue[5], X)
    need(c5 >= 1 and c5 == formula_len(Ue[5], Ce[5][0] - X), 'fourth owner chord >= 1 (Lemma 1)')
    H = sum(chord(Ce[i], Ue[i], X) for i in own) + c5
    need(sgn2(Le - H + 1, F(-1)) < 0, 'L - H < sqrt2 - 1: no further centre allowed in the band')
    P = band(Ce, X, 0, own + [5])
    need(P == [], 'band contains no other centre')
    out['example9_E1V_mixed_fourth_owner'] = {'line': 'x = 39/10', 'near_owners': own, 'fourth_owner': 5,
                                              'fourth_owner_chord': str(c5), 'fourth_owner_chord_float': float(c5),
                                              'L_minus_H_float': float(Le - H), 'others_in_band': P}

    # ---------------------------------------------------------------- 7
    def sup_budget(C, axis):
        """sup over lines of T = sum_{|x_i - X| < 1/2} min(1, sqrt2 - 2|x_i - X|), as a+b sqrt2.
        T is piecewise linear; its supremum is the maximum of its closed-band
        (upper semicontinuous) version over the breakpoints x_i, x_i +- 1/2 and
        x_i +- (sqrt2 - 1)/2; points are represented as p + q sqrt2."""
        best = None
        cands = []
        for i in range(17):
            x = C[i][axis]
            cands += [(x, F(0)), (x + F(1, 2), F(0)), (x - F(1, 2), F(0)),
                      (x - F(1, 2), F(1, 2)), (x + F(1, 2), F(-1, 2))]
        for (p, q) in cands:
            ta, tb = F(0), F(0)
            for j in range(17):
                # delta = |x_j - (p + q sqrt2)| as exact sign split
                ea, eb = C[j][axis] - p, -q
                sg = sgn2(ea, eb)
                da, db = (ea, eb) if sg >= 0 else (-ea, -eb)
                if sgn2(da - F(1, 2), db) > 0:       # outside the closed band
                    continue
                # min(1, sqrt2 - 2 delta)
                ma, mb = -2 * da, 1 - 2 * db
                if sgn2(ma - 1, mb) >= 0:
                    ta, tb = ta + 1, tb
                else:
                    ta, tb = ta + ma, tb + mb
            if best is None or sgn2(ta - best[0], tb - best[1]) > 0:
                best = (ta, tb)
        return best
    res7 = {}
    for name, C, L in (('E1V', Ce, Le), ('joint_witness', Cw, Lw), ('ceiling_witness', Cc, Lc)):
        r = {}
        for axis in (0, 1):
            ta, tb = sup_budget(C, axis)
            need(sgn2(L - ta, -tb) > 0, 'frame-free budget does not exclude ' + name)
            r['xy'[axis]] = {'upper_bound_sup_T_a_b_sqrt2': [str(ta), str(tb)],
                             'upper_bound_sup_T_float': float(ta) + float(tb) * 2 ** 0.5}
        r['L_float'] = float(L)
        res7[name] = r
    out['frame_free_centre_budget'] = res7

    # ---------------------------------------------------------------- 8
    cx = json.loads(raw('COUNTEREXAMPLE_S1.json'))
    Cx = [None] * 17
    Ux = [None] * 17
    for q in cx['squares']:
        Cx[q['index']] = (F(q['x']), F(q['y']))
        Ux[q['index']] = (F(q['cos']), F(q['sin']))
    adv = json.loads(raw('../iface-adv/AUDIT_CHECKS.json'))
    dp = adv['drop_lp_rho_1_200_frames_exact']['4-16']
    need(dp['verified_exactly'] is True, 'adversary drop point verified flag')
    Cd = [None] * 17
    for k, v in dp['centres'].items():
        Cd[int(k)] = (F(v[0]), F(v[1]))
    configs = {'E1V': (Ce, Ue), 'joint_witness': (Cw, Uw), 'ceiling_witness': (Cc, Uc),
               'S1_counterexample': (Cx, Ux), 'adversary_drop_4_16': (Cd, Ue)}
    res8 = {}
    for name, (C, U) in configs.items():
        r = {}
        X, a, d, bb = notch_left_column(C, U, 15, 1, 7)
        r['left_column_15_1_host_7'] = notch_record(a, d, bb)
        vecL = [(a, d), (d, bb)]
        if C[10] is not None:
            Yt, a2, d2, b2 = notch_row_below(C, U, 1, 10, 7)
            r['top_row_1_10_host_7'] = notch_record(a2, d2, b2)
            vec = vecL + [(a2, d2), (d2, b2)]
            md = min(seg_dist2(v, w) for v in vec for w in vec)
            r['MULTI_NOTCH_candidate_7_two_notches'] = {
                'min_segment_dist2': str(md), 'min_segment_dist2_float': float(md),
                'common_angle_feasible_iff_ge_1_4': md >= F(1, 4),
                'status': 'master CANDIDATE (not admitted); comparison only, not a dependency'}
            Yt, a3, d3, b3 = notch_row_below(C, U, 10, 14, 0)
            r['top_row_10_14_host_0'] = notch_record(a3, d3, b3)
        if C[9] is not None:
            Yb, a4, d4, b4 = notch_row_above(C, U, 9, 12, 13)
            r['bottom_row_9_12_host_13'] = notch_record(a4, d4, b4)
        res8[name] = r
    # legal configurations must satisfy every applicable criterion (necessary direction)
    for name in ('E1V', 'S1_counterexample'):
        for key, rec in res8[name].items():
            if key.startswith('MULTI'):
                need(rec['common_angle_feasible_iff_ge_1_4'], 'legal configuration passes MULTI-NOTCH value')
            else:
                need(rec['hypotheses_hold'] and F(rec['M2']) >= F(1, 4), 'legal configuration passes NOTCH at ' + key)
    for a, b2 in combinations([i for i in range(17) if Cx[i] is not None], 2):
        need(ci.sat_disjoint(Cx[a], Ux[a], Cx[b2], Ux[b2]), 'S1 counterexample legal')
    need(res8['ceiling_witness']['left_column_15_1_host_7']['hypotheses_hold']
         and F(res8['ceiling_witness']['left_column_15_1_host_7']['M2']) < F(1, 4),
         'NOTCH excludes the ceiling witness at the left notch for every orientation of 7')
    out['notch_values'] = res8

    # ---------------------------------------------------------------- 9
    cert, pairs, walls = ci.load_cert(Ue)
    ci.force_balance(pairs, walls, 17)
    Phi = ci.phi(pairs, walls, Ue)
    marg = ci.branch_forced_fixed(pairs, Cc, Ue)          # ceiling witness lies in D(u*)
    need(Lc < Phi, 'ceiling witness below Phi*')
    sig = [ci.gap(k['n'], Cc[k['i']], Ue[k['i']], Cc[k['j']], Ue[k['j']]) for k in pairs]
    neg = [[k['i'], k['j']] for k, sv in zip(pairs, sig) if sv < 0]
    boxc = []
    for eta, rho in ((F(1, 1000), F(1, 200)), (F(1, 2000), F(1, 100))):
        bl = ci.box_loss(pairs, walls, Cc, Ue, eta, rho, 17)
        ci.branch_forced_box(pairs, Cc, Ue, eta, rho)
        bound = Phi - bl['Delta']
        need(bound > Lc, 'ISC box around the ceiling witness excludes L <= 46743/10000')
        boxc.append({'eta': str(eta), 'rho': str(rho), 'bound_float': float(bound)})
    out['ISC_on_ceiling_witness'] = {'in_D_u_star': True, 'worst_non_designated_gap_float': float(marg),
                                     'L_minus_Phi_float': float(Lc - Phi), 'negative_designated_gaps': neg,
                                     'theorem_B_boxes': boxc,
                                     'scope': 'frames within eta of u* only; NOTCH excludes the three centres for all orientations'}

    # ---------------------------------------------------------------- 10
    blr = ci.box_loss(pairs, walls, Cw, Ue, F(1, 1000), F(1, 100), 17)
    ci.branch_forced_box(pairs, Cw, Ue, F(1, 1000), F(1, 100))
    bnd = Phi - blr['Delta']
    need(bnd > LW, 'R1: Theorem B at (1/1000, 1/100) around the witness exceeds 2337/500')
    need(all(Cx[i] is None or (abs(Cx[i][0] - Cw[i][0]) <= F(1, 100) and abs(Cx[i][1] - Cw[i][1]) <= F(1, 100))
             for i in range(17)), 'S1 counterexample inside the rho = 1/100 centre box')
    idx = [i for i in range(17) if Cx[i] is not None]
    short = [[a, b2] for a, b2 in combinations(idx, 2)
             if (Cx[a][0] - Cx[b2][0]) ** 2 + (Cx[a][1] - Cx[b2][1]) ** 2 < F(5, 4)]
    short_w = [[a, b2] for a, b2 in combinations(idx, 2)
               if (Cw[a][0] - Cw[b2][0]) ** 2 + (Cw[a][1] - Cw[b2][1]) ** 2 < F(5, 4)]
    need(short == short_w, 'R2: S1 counterexample keeps the witness short-neighbour edges among the ten squares')
    adv_edges = [e[0] for e in adv['S1_counterexample_short_edges_and_caps']]
    need(sorted(adv_edges) == sorted(short), 'R2: agrees with the adversary edge list')
    out['R1_R2'] = {'R1_theoremB_eta_1_1000_rho_1_100': {'Delta_float': float(blr['Delta']),
                                                          'bound_float': float(bnd), 'exceeds_2337_500': True},
                    'R2_short_edges_among_ten': short}

    # ---------------------------------------------------------------- 11
    I = sorted({k['i'] for k in pairs} | {k['j'] for k in pairs})
    need(all(abs(Cd[i][0] - Cw[i][0]) <= F(1, 200) and abs(Cd[i][1] - Cw[i][1]) <= F(1, 200) for i in I),
         'drop point in the rho = 1/200 witness box')
    need(all(ci.contained(Cd[i], Ue[i], LW) for i in I), 'drop point contained in [0,2337/500]^2')
    ov = [[a, b2] for a, b2 in combinations(I, 2) if not ci.sat_disjoint(Cd[a], Ue[a], Cd[b2], Ue[b2])]
    need(ov == [[4, 16]], 'drop point: (4,16) is the only overlapping pair among the ten squares')
    rec = res8['adversary_drop_4_16']['left_column_15_1_host_7']
    need(rec['hypotheses_hold'] and F(rec['M2']) >= F(1, 4), 'notch criterion at 7 holds at the drop point')
    out['drop_point_4_16'] = {'overlapping_pairs': ov, 'notch_at_7_M2_float': rec['M2_float'],
                              'meaning': 'inside the ISC box excluded at L <= 4.67456; the notch at 7 is satisfied'}

    (HERE / 'CHECKS_STAGE2.json').write_text(json.dumps(out, indent=1, sort_keys=True) + '\n',
                                            encoding='utf-8', newline='\n')
    print('PASS: stage-2 exact controls (Lemma 1 on %d instances; E1V A=10 obstruction at y=37/10; '
          'band bound attained; mixed fourth owner; NOTCH/ISC comparisons; R1/R2)' % n_checked)


if __name__ == '__main__':
    main()
