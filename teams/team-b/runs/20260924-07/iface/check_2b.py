"""Exact controls for stage 2b of B-20260924-011 (queue revisions 25/26).

Team B worker `iface`, run 20260924-07.  Replay from the repository root
(Python 3 standard library only):

    python teams/team-b/runs/20260924-07/iface/check_2b.py

Exact arithmetic throughout: fractions.Fraction and exact numbers a + b*sqrt(2)
(a, b rational; sign decided by comparing squares).  Every check is an explicit
raise; nothing depends on assert, but never run with -O anyway.  Writes
CHECKS_2b.json next to this file (deterministic) and prints one PASS line.
Section 9 converts the 60-digit decimal E1 record exactly to Fractions and
reports floats of exact differences; that section is a measurement of the
record, not a certificate.

The stage-1/2 modules check_interface.py and check_availability.py (same author)
are imported for helper functions only; their main() functions are not executed.

Sections (numbers refer to AVAILABILITY_v2.tex unless stated):
  1  inputs, E1V legality, near-axis set (A = 10)
  2  Proposition 7.1 (capacity projection) on E1V: both axes, 42 phases each
     (Example 7.4(ii)); the two model witnesses at 40 sampled phases per axis
     (Example 7.4(iii), no exclusion)
  3  Example 7.4(i): Proposition 7.1 is not vacuous at A = 10 (a centre-only
     x-configuration violating it; not a packing)
  4  Proposition 7.3: the projection implies the UNIT-CHORD-FENCE condition (1)
     at A >= 13 (rational inequalities) and is strictly stronger: an exact
     four-centre x-configuration passing (1) at every phase and violating the
     projection
  5  repair C1: transverse overlap and ordering of every evaluated notch
     instance; the M^2 values of CHECKS_STAGE2.json are unchanged
  6  repairs C3 and C2: centre distances of squares 3 and 4 from the fence edges
     of 15 and 16 (E1V and both witnesses); the ten overlapping pairs of the
     ceiling witness at u*
  7  repair R2 (iface-adv): unique caps of the seven short edges, witness and
     S1 counterexample, own code, compared with the adversary's list
     (INTERFACE_v3.tex, Section 6)
  8  the iface-adv boundary counterexample: Theorem A is false on the closure
     of D(u*) (INTERFACE_v3.tex, Remark rem:closure; exact re-verification)
  9  repair R3a: distance of the E1 record's frames from the rational frames u*
     (INTERFACE_v3.tex, Remark rem:slice; measurement of the 60-digit record)
"""
import hashlib
import json
import sys
from fractions import Fraction as F
from itertools import combinations
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
sys.path.insert(0, str(HERE))
sys.dont_write_bytecode = True   # no __pycache__ next to the evidence
import check_interface as ci      # noqa: E402  (stage-1 helpers, same author)
import check_availability as ca   # noqa: E402  (stage-2 helpers, same author)

S = ca.S                    # 3937/4000
V = ca.V                    # 11689/2500
D0 = ca.D0                  # 3693/5000
A0 = (D0 + S) / 2           # 34457/40000, the midpoint phase
HALF = F(1, 2)

PINS2 = {
    'CHECKS_STAGE2.json': 'e41235f9575a59e42e6d6b5300e78fb56303c471ec64f20449f8066517467345',
    'archive/legacy_workspace/candidate_data.json':
        '3928c7e56f612e1aa44228ba4c20013e3cc2d9d84ba4b8ef60407cbff7496f53',
}


def need(cond, msg):
    if not cond:
        raise RuntimeError('CHECK FAILED: ' + msg)


def raw2(rel, base):
    b = (base / rel).read_bytes()
    need(hashlib.sha256(b).hexdigest() == PINS2[rel], 'pinned sha256 of ' + rel)
    return b


# ------------------------------------------------ exact numbers p + q*sqrt(2)
def add2(x, y):
    return (x[0] + y[0], x[1] + y[1])


def le2(x, y):
    """x <= y for x, y of the form p + q sqrt2."""
    return ca.sgn2(y[0] - x[0], y[1] - x[1]) >= 0


def fl2(x):
    return float(x[0]) + float(x[1]) * 1.4142135623730951


# ------------------------------------------------ capacity projection
def loads(xs, a):
    """E_k(a) = sum over the listed coordinates with |x - X_k| < 1/2 of
    min(1, sqrt2 - 2|x - X_k|), X_k = a + kS, k = 0..3 (exact p + q sqrt2)."""
    out = []
    for k in range(4):
        X = a + k * S
        tot = (F(0), F(0))
        for x in xs:
            if abs(x - X) < HALF:
                tot = add2(tot, ca.lb_term(x - X))
        out.append(tot)
    return out


def cap(Lc, E):
    """min(4, floor(Lc - E)) exactly (the largest integer m <= 4 with E <= Lc - m)."""
    for m in range(4, -40, -1):
        if le2(E, (Lc - m, F(0))):
            return m
    raise RuntimeError('capacity below range')


def capacity(xs, a, A, Lc=V):
    E = loads(xs, a)
    caps = [cap(Lc, e) for e in E]
    ok = min(caps) >= 0 and sum(caps) >= A
    return E, caps, ok


def ucf_condition_1(xs, a):
    """UNIT-CHORD-FENCE (1) for some k: no listed centre with |x - X_k| <= 3693/10000
    and at most one with |x - X_k| < 1/2."""
    good = []
    for k in range(4):
        X = a + k * S
        central = sum(1 for x in xs if abs(x - X) <= D0 / 2)
        wide = sum(1 for x in xs if abs(x - X) < HALF)
        if central == 0 and wide <= 1:
            good.append(k)
    return good


# ------------------------------------------------ notch data with repair C1
def notch_column_checked(C, U, low, up, mid):
    X, a, d, b = ca.notch_left_column(C, U, low, up, mid)
    trans = abs(C[low][0] - C[up][0]) < 1                 # positive truncated widths
    order = C[low][1] < C[up][1]                          # low below up
    return (a, d, b), trans, order


def notch_row_checked(C, U, left, right, mid, above):
    if above:
        Y, a, d, b = ca.notch_row_above(C, U, left, right, mid)
    else:
        Y, a, d, b = ca.notch_row_below(C, U, left, right, mid)
    trans = abs(C[left][1] - C[right][1]) < 1             # positive truncated heights
    order = C[left][0] < C[right][0]                      # left to the left of right
    return (a, d, b), trans, order


# ------------------------------------------------------------------ main
def main():
    out = {'arithmetic': 'exact Fractions and exact a+b*sqrt2 sign tests; author controls, not an audit',
           'inputs_sha256': dict(sorted(list(ca.PINS.items()) + list(PINS2.items())))}

    # ---------------------------------------------------------------- 1
    Le, Ce, Ue = ca.load_config('inputs/e1v.json')
    Lw, Cw, Uw = ca.load_config('inputs/WITNESS_SIMPLE.json')
    Lc, Cc, Uc = ca.load_config('inputs_stage2/RELAXATION_WITNESS_SIMPLE.json')
    need(Le == V and Ue == Uw == Uc, 'E1V at V; common frames u*')
    for i, j in combinations(range(17), 2):
        need(ci.sat_disjoint(Ce[i], Ue[i], Ce[j], Ue[j]), 'E1V pair %d-%d' % (i, j))
    need(all(ci.contained(c, u, Le) for c, u in zip(Ce, Ue)), 'E1V contained')
    near = [i for i in range(17) if ca.near_axis(Ue[i])]
    exc = [i for i in range(17) if i not in near]
    need(len(near) == 10 and exc == [0, 3, 4, 5, 7, 8, 13], 'E1V: A = 10, exceptional 0,3,4,5,7,8,13')
    out['E1V'] = {'legal_136_pairs_contained': True, 'designated_near_axis': near, 'exceptional': exc}

    # ---------------------------------------------------------------- 2
    res2 = {}
    for axis in (0, 1):
        phases = [D0 + (S - D0) * F(j, 41) for j in range(1, 41)] + [F(19, 20)]
        phases.append(F(3789, 4000) if axis == 0 else F(2989, 4000))
        recs = []
        min_slack = None
        min_line = None
        clean_all = True
        for a in phases:
            need(D0 < a < S, 'phase in (d, s)')
            need(ca.generic_phase(a, Ce, near, axis), 'generic phase for the E1V cores')
            n = ca.lattice_counts(a, Ce, near, axis)
            need(sum(n) == 10 and max(n) <= 4, 'lattice counting on E1V')
            xs = [Ce[j][axis] for j in exc]
            E, caps, ok = capacity(xs, a, 10)
            need(ok, 'Proposition 6.1 holds on the legal packing E1V')
            for k in range(4):
                need(le2(add2((F(n[k]), F(0)), E[k]), (V, F(0))), 'per-line budget n_k + E_k <= V on E1V')
                need(n[k] <= caps[k], 'n_k <= cap_k on E1V')
                sl = fl2(((V - n[k]), F(0))) - fl2(E[k])
                min_line = sl if min_line is None else min(min_line, sl)
            slack = sum(caps) - 10
            min_slack = slack if min_slack is None else min(min_slack, slack)
            if 4 not in caps:
                clean_all = False
            recs.append({'phase': str(a), 'counts_n': n, 'caps': caps,
                         'loads_float': [round(fl2(e), 6) for e in E]})
        res2['x' if axis == 0 else 'y'] = {
            'phases': recs, 'min_sum_caps_minus_A': min_slack,
            'min_line_slack_V_minus_n_minus_E_float': round(min_line, 6),
            'some_cap_4_at_every_listed_phase': clean_all}
    out['prop61_E1V'] = res2

    # 2b: the two admitted model witnesses (not packings) at their own L, sampled phases only
    resw = {}
    for name, (Lm, C) in (('joint_witness', (Lw, Cw)), ('ceiling_witness', (Lc, Cc))):
        nearm = [i for i in range(17) if ca.near_axis(Uw[i])]
        need(nearm == near, 'witnesses share the designated set')
        rr = {}
        for axis in (0, 1):
            mins = None
            for j in range(1, 41):
                a = D0 + (S - D0) * F(j, 41)
                E, caps, ok = capacity([C[k][axis] for k in exc], a, 10, Lc=Lm)
                need(ok, 'witness satisfies the projection at the sampled phase (no exclusion by it)')
                sl = sum(caps) - 10
                mins = sl if mins is None else min(mins, sl)
            rr['x' if axis == 0 else 'y'] = {'min_sum_caps_minus_A_over_40_sampled_phases': mins}
        resw[name] = rr
    out['prop61_model_witnesses_sampled'] = {
        'result': resw,
        'meaning': 'the projection excludes neither witness at the sampled phases; not claimed for all phases'}

    # ---------------------------------------------------------------- 3
    xs10 = [A0, A0, A0 + S, A0 + S, A0 + 2 * S, A0 + 2 * S, A0 + 3 * S]
    need(all(HALF <= x <= V - HALF for x in xs10), 'synthetic centres inside [1/2, V-1/2]')
    E, caps, ok = capacity(xs10, A0, 10)
    need(caps == [2, 2, 2, 3] and not ok, 'A = 10: the projection is violated at a0 (caps 2,2,2,3; sum 9 < 10)')
    persist = []
    for t in (F(-1, 100000), F(1, 100000)):
        E2, c2, ok2 = capacity(xs10, A0 + t, 10)
        need(not ok2, 'violation persists near a0')
        persist.append({'phase': str(A0 + t), 'caps': c2})
    out['prop61_nonvacuous_A10'] = {
        'x_coordinates': [str(x) for x in xs10], 'phase': str(A0), 'caps': caps,
        'loads_float': [round(fl2(e), 6) for e in E], 'sum_caps': sum(caps), 'A': 10,
        'nearby_phases_violated': persist,
        'meaning': 'centre-only point (seven exceptional x-coordinates); not a packing and not a claimed gain'}

    # ---------------------------------------------------------------- 4
    need(2 * 5000 ** 2 > 7071 ** 2, 'sqrt2 > 7071/5000 = 1689/2500 + 3693/5000')
    need(F(1689, 2500) + F(3693, 5000) == F(7071, 5000) and V - 4 == F(1689, 2500), 'constants')
    need(2 * 5000 ** 2 > 6689 ** 2, '2(sqrt2 - 1) > 1689/2500: two band centres exceed V - 4')
    xs13 = [A0 + S, A0 + S, A0 + 2 * S, A0 + 2 * S]
    need(all(HALF <= x <= V - HALF for x in xs13), 'four centres inside [1/2, V-1/2]')
    # (1) holds with k = 0 at every phase a in (d, s): every x - a > x - s > 1/2
    need(min(xs13) - S > HALF, 'column 0 band empty for every a in (d, s)')
    for j in range(1, 41):
        a = D0 + (S - D0) * F(j, 41)
        need(0 in ucf_condition_1(xs13, a), 'UCF (1) holds at sampled phase (implied by the line above)')
    E, caps, ok = capacity(xs13, A0, 13)
    need(caps == [4, 2, 2, 4] and not ok, 'A = 13: projection violated at a0 (caps 4,2,2,4; sum 12 < 13)')
    out['prop63_strictly_stronger_than_UCF_1_at_A13'] = {
        'x_coordinates': [str(x) for x in xs13], 'phase': str(A0), 'caps': caps, 'sum_caps': sum(caps),
        'A': 13, 'UCF_condition_1_holds_at_every_phase_in_(d,s)': True,
        'meaning': 'logical comparison of two centre-only necessary conditions; not a packing'}

    # ---------------------------------------------------------------- 5
    st2 = json.loads(raw2('CHECKS_STAGE2.json', HERE))['notch_values']
    sx = json.loads(ca.raw('COUNTEREXAMPLE_S1.json'))
    Cx, Ux = [None] * 17, [None] * 17
    for q in sx['squares']:
        Cx[q['index']] = (F(q['x']), F(q['y']))
        Ux[q['index']] = (F(q['cos']), F(q['sin']))
    adv = json.loads(ca.raw('../iface-adv/AUDIT_CHECKS.json'))
    dp = adv['drop_lp_rho_1_200_frames_exact']['4-16']
    Cd = [None] * 17
    for k, v in dp['centres'].items():
        Cd[int(k)] = (F(v[0]), F(v[1]))
    configs = {'E1V': (Ce, Ue), 'joint_witness': (Cw, Uw), 'ceiling_witness': (Cc, Uc),
               'S1_counterexample': (Cx, Ux), 'adversary_drop_4_16': (Cd, Ue)}
    res5 = {}
    n_inst = 0
    for name, (C, U) in configs.items():
        r = {}
        v, tr, od = notch_column_checked(C, U, 15, 1, 7)
        r['left_column_15_1_host_7'] = (v, tr, od)
        if C[10] is not None:
            r['top_row_1_10_host_7'] = notch_row_checked(C, U, 1, 10, 7, above=False)
            r['top_row_10_14_host_0'] = notch_row_checked(C, U, 10, 14, 0, above=False)
        if C[9] is not None:
            r['bottom_row_9_12_host_13'] = notch_row_checked(C, U, 9, 12, 13, above=True)
        rr = {}
        for key, ((a, d, b), tr, od) in r.items():
            need(tr and od, 'C1: transverse overlap and ordering, %s %s' % (name, key))
            hyp = (0 < d < HALF) and a >= 0 and b >= 0 and a + b < 1
            m2 = ca.notch_M2(a, d, b)
            need(st2[name][key]['M2'] == str(m2), 'C1: M^2 unchanged, %s %s' % (name, key))
            need(st2[name][key]['hypotheses_hold'] == hyp, 'C1: hypothesis flag unchanged')
            rr[key] = {'transverse_overlap': tr, 'ordered': od, 'hypotheses_hold': hyp,
                       'M2_float': float(m2)}
            n_inst += 1
        res5[name] = rr
    out['C1_notch_instances'] = {'instances': res5, 'count': n_inst,
                                 'M2_values_identical_to_CHECKS_STAGE2': True}

    # ---------------------------------------------------------------- 6
    res6 = {}
    for name, (C, U) in (('E1V', (Ce, Ue)), ('joint_witness', (Cw, Uw)), ('ceiling_witness', (Cc, Uc))):
        rr = {}
        for own, t in ((15, 3), (16, 4)):
            need(ca.axis_parallel(U[own]), 'fence owner axis-parallel')
            dx, dy = C[t][0] - C[own][0], C[t][1] - C[own][1]
            need(abs(dx) > abs(dy), 'intruder faces a vertical edge')
            dist = abs(dx) - HALF
            need(dist > HALF, 'C3: centre outside the half-unit strip of the fence edge')
            rr['owner_%d_square_%d' % (own, t)] = round(float(dist), 6)
        res6[name] = rr
    out['C3_fence_edge_distances'] = res6
    ovc = [[i, j] for i, j in combinations(range(17), 2) if not ci.sat_disjoint(Cc[i], Uc[i], Cc[j], Uc[j])]
    need(ovc == [[0, 10], [0, 14], [1, 7], [3, 6], [3, 15], [4, 16], [7, 10], [7, 15], [9, 13], [12, 13]],
         'C2: the ceiling witness overlaps in exactly these ten pairs at u*')
    out['C2_ceiling_witness_overlapping_pairs'] = ovc

    # ---------------------------------------------------------------- 7
    I = [1, 3, 4, 7, 8, 11, 12, 13, 15, 16]

    def caps_of(C, U, i, j):
        dvec = ci.sub(C[j], C[i])
        return [q for q in range(4)
                if ci.dot(ci.rot(U[i], q), dvec) >= 1 and abs(ci.dot(ci.J(ci.rot(U[i], q)), dvec)) < HALF]

    def short_edges(C, U):
        res = []
        for i, j in combinations(I, 2):
            dvec = ci.sub(C[i], C[j])
            if ci.dot(dvec, dvec) < F(5, 4):
                res.append([[i, j], caps_of(C, U, i, j), caps_of(C, U, j, i)])
        return res
    se_w = short_edges(Cw, Uw)
    se_x = short_edges(Cx, Ux)
    need(se_w == se_x, 'R2: S1 counterexample keeps the witness short edges and their caps')
    need(all(len(e[1]) == 1 and len(e[2]) == 1 for e in se_w), 'R2: every cap is unique')
    need(se_x == adv['S1_counterexample_short_edges_and_caps'], 'R2: equal to the adversary list')
    out['R2_short_edges_and_unique_caps'] = se_x

    # ---------------------------------------------------------------- 8
    ex = (F(1), F(0))
    cA, uA = (HALF, HALF), (F(1), F(0))
    cB, uB = (F(19, 14), F(19, 14)), (F(3, 5), F(4, 5))
    Lb = F(72, 35)
    need(ci.sat_disjoint(cA, uA, cB, uB), 'boundary example: interiors disjoint')
    need(ci.contained(cA, uA, Lb) and ci.contained(cB, uB, Lb), 'boundary example: contained')
    normals = [ci.rot(uA, q) for q in range(4)] + [ci.rot(uB, q) for q in range(4)]
    sig = {n: ci.gap(n, cA, uA, cB, uB) for n in normals}
    others = [n for n in normals if n != ex]
    zero = [n for n in others if sig[n] == 0]
    need(zero == [uB] and all(sig[n] < 0 for n in others if n != uB), 'boundary example: exactly one non-designated gap = 0')
    need(sig[ex] == F(-12, 35), 'designated gap -12/35')
    # certificate: lambda = 1 on (A,B) with n = e_x; left wall on A, right wall on B
    Phi = (HALF + ci.h(ex, uB)) + ci.h(ex, uA) + ci.h(ex, uB)
    need(Phi == F(12, 5) and Lb < Phi, 'Phi = 12/5 > L = 72/35')
    slack_left = cA[0] - ci.h(ex, uA)
    slack_right = Lb - cB[0] - ci.h(ex, uB)
    need(Lb - Phi == sig[ex] + slack_left + slack_right, 'stress identity L - Phi = sigma + wall slacks')
    # the configuration is in the closure of D: moving B by -t*uB enters D for small t > 0
    t = F(1, 10 ** 6)
    cBt = (cB[0] - t * uB[0], cB[1] - t * uB[1])
    need(all(ci.gap(n, cA, uA, cBt, uB) < 0 for n in others), 'nearby point lies in the open D')
    out['iface_adv_boundary_counterexample'] = {
        'A': 'Q((1/2,1/2), e_x)', 'B': 'Q((19/14,19/14), (3/5,4/5))', 'L': '72/35', 'Phi': '12/5',
        'legal': True, 'only_zero_nondesignated_gap_normal': '(3/5,4/5)', 'designated_gap': '-12/35',
        'meaning': 'Theorem A is false on the closure of D(u*); it is stated for the open D(u*)'}

    # ---------------------------------------------------------------- 9
    rec = json.loads(raw2('archive/legacy_workspace/candidate_data.json', ROOT))
    UE1 = {q['i']: (F(q['cos']), F(q['sin'])) for q in rec['squares']}
    dev = {}
    for i in range(17):
        best = None
        for q in range(4):
            w = ci.rot(UE1[i], q)
            dt = ci.dot(Ue[i], w)
            cr = Ue[i][0] * w[1] - Ue[i][1] * w[0]
            if best is None or dt > best[0]:
                best = (dt, cr)
        dev[i] = abs(float(best[1]))
    cert, pairs, walls = ci.load_cert(Ue)
    Phi_star = ci.phi(pairs, walls, Ue)
    U_E1 = F(rec['L'])
    out['R3a_E1_record_frames_vs_u_star'] = {
        'sin_angle_float_by_square': {str(i): float('%.3e' % dev[i]) for i in range(17)},
        'max_near_axis_float': float('%.3e' % max(dev[i] for i in near)),
        'max_exceptional_except_7_float': float('%.3e' % max(dev[i] for i in exc if i != 7)),
        'square_7_float': float('%.3e' % dev[7]),
        'Phi_star_minus_U_record_float': float('%.4e' % float(Phi_star - U_E1)),
        'meaning': 'measurement of the 60-digit E1 record; the open polyhedron D(u*) is a slice at frames exactly u*'}
    need(dev[7] > 0 and float(Phi_star - U_E1) > 0, 'E1 frames differ from u*, and Phi* > U(record)')

    (HERE / 'CHECKS_2b.json').write_text(json.dumps(out, indent=1, sort_keys=True) + '\n',
                                         encoding='utf-8', newline='\n')
    print('PASS: stage-2b exact controls (capacity projection on E1V at %d phases; violated at A=10 and '
          'at A=13 where UCF (1) holds; C1 on %d notch instances; C3; R2 caps; closure counterexample; '
          'R3a measurement)' % (len(res2['x']['phases']) + len(res2['y']['phases']), n_inst))


if __name__ == '__main__':
    main()
