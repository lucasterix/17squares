"""q4-sw-audit: the auditor's OWN analytic oracle for the seven supplied controls
and the five targeted extra instances.  Run BEFORE any solver run (preregistration).

Imports only own_exact.py (auditor code).  Does not import solver.py or
rational_poly.py and does not read the master's expected-status list or results.
Each verdict is backed by an analytic argument written in AUDIT.md; this script
checks every exact inequality that argument uses, and exact witnesses.
Sanity samples (clearly labelled) are consistency checks only, not proofs.

Replay: python oracle.py   (writes extra/*.json and ORACLE.json, prints ORACLE DONE)
"""
from fractions import Fraction as F
import json, hashlib, pathlib
from own_exact import (Ext, E, need, AuditError, full_check, frame_from_q, parse_obstacle,
                       is_rational_square)

HERE = pathlib.Path(__file__).resolve().parent


def load(p):
    return json.loads((HERE / p).read_text(encoding='utf-8'))


def wjson(p, obj):
    with open(HERE / p, 'w', encoding='utf-8', newline='\n') as fh:
        fh.write(json.dumps(obj, indent=2) + '\n')


def sq(x, y, c='1', s='0', side='1'):
    return {'x': str(x), 'y': str(y), 'cos': str(c), 'sin': str(s), 'side': str(side)}


def admissible(inst, q, centre):
    rep = full_check(inst, (E(centre[0]), E(centre[1])), frame_from_q(q))
    return rep['admissible'], rep


# ---------------------------------------------------------------- extra instances
UB = (F(3, 5), F(4, 5))            # u_beta, q_beta = 1/2


def strip_instance(r, K, a, frame):
    c = (F(2), F(2))
    obs = []
    for sgn in (1, -1):
        obs.append(sq(c[0] + sgn * r * UB[0], c[1] + sgn * r * UB[1], frame[0], frame[1], K))
    inst = {'L': '4', 'obstacles': obs}
    if a != 1:
        inst['moving_side'] = str(a)
    return inst


EXTRA = {
    # X1: strip of width exactly a (=3/4) between two side-20 squares, frames given
    # in quadrant 2 (J of (3/5,4/5)); feasible only at q = 1/2, a sector endpoint.
    'X1_strip_endpoint': strip_instance(F(10) + F(3, 8), F(20), F(3, 4), (F(-4, 5), F(3, 5))),
    # X2: segment centre box x = 2, y in [3/2,5/2]; two corners; unique pose (2,2), q = 1/3,
    # reachable only through fixed-rotating (FR) line pairs; tangential double root.
    'X2_fr_tangent': {'L': '4', 'centre_box': ['2', '2', '3/2', '5/2'],
                      'obstacles': [sq('29/10', '14/5'), sq('11/10', '6/5')]},
    # X3: 3x3 grid of side-2/3 tiles minus the centre, L = 2, moving side 2/3:
    # unique pose centre (1,1), q = 0 (chart endpoint), zero-dimensional.
    'X3_grid_hole': {'L': '2', 'moving_side': '2/3',
                     'obstacles': [sq(F(2 * i + 1, 3), F(2 * j + 1, 3), side='2/3')
                                   for i in range(3) for j in range(3) if (i, j) != (1, 1)]},
    # X4 (THE one extra negative target): strip of width 999/1000 < a = 1, frames in quadrant 3.
    'X4_strip_negative': strip_instance(F(20999, 2000), F(20), F(1), (F(-3, 5), F(-4, 5))),
    # X5: isolated_quadratic with unequal sides a = 3/4, k1 = 1, k2 = 1/2; point box (2,2);
    # feasible exactly at cos+sin = 4/3, i.e. 7q^2-6q+1 = 0 (irrational).
    'X5_isolated_unequal': {'L': '4', 'moving_side': '3/4', 'centre_box': ['2', '2', '2', '2'],
                            'obstacles': [sq(3, 2), sq('47/32', '47/32', side='1/2')]},
}


# ---------------------------------------------------------------- certificates

def cert_width(inst):
    """too_small: a unit-frame square of side a has x-extent a(|c|+|s|) >= a."""
    a = F(inst.get('moving_side', '1')); L = F(inst['L'])
    need(inst['obstacles'] == [] and a > L, 'width certificate does not apply')
    return {'claim': 'INFEASIBLE', 'checks': {'a': str(a), 'L': str(L), 'a>L': True}}


def cert_block(inst):
    """four_square_block: inscribed open disk of radius a/2 must avoid the closed block."""
    a = F(inst.get('moving_side', '1')); L = F(inst['L'])
    need(len(inst['obstacles']) == 1, 'one obstacle expected')
    (bx, by), (c, s), k = parse_obstacle(inst['obstacles'][0])
    need((c, s) in ((1, 0), (0, 1), (-1, 0), (0, -1)), 'axis block expected')
    lo = (bx - k / 2, by - k / 2); hi = (bx + k / 2, by + k / 2)
    need(lo == (0, 0) and hi[0] == hi[1], 'block must be [0,h]^2')
    h = hi[0]
    delta = L - a / 2 - h                 # every centre coordinate is <= h + delta
    need(delta >= 0, 'unexpected sign')
    need(2 * delta * delta < (a / 2) ** 2, 'disk escapes')
    return {'claim': 'INFEASIBLE', 'checks': {'block_side': str(h), 'delta=L-a/2-h': str(delta),
            '2*delta^2': str(2 * delta * delta), '(a/2)^2': str((a / 2) ** 2), '2*delta^2<(a/2)^2': True}}


def cert_window_two(inst):
    """orientation_lens: angle-window lemma for unit squares, both obstacles."""
    a = F(inst.get('moving_side', '1'))
    need(a == 1, 'unit moving side expected')
    x0, x1, y0, y1 = map(F, inst['centre_box'])
    need(x1 - x0 == y1 - y0, 'square box expected')
    e = (x1 - x0) / 2; c = ((x0 + x1) / 2, (y0 + y1) / 2)
    obs = [parse_obstacle(o) for o in inst['obstacles']]
    need(len(obs) == 2 and all(o[2] == 1 for o in obs), 'two unit obstacles expected')
    r2 = [(b[0] - c[0]) ** 2 + (b[1] - c[1]) ** 2 for b, _, _ in obs]
    r0 = F(1001, 1000)
    need(r2[0] == r0 * r0 and r2[1] == r0 * r0, 'obstacle distances')
    Rp = F(1076, 1000)
    need((Rp - r0) ** 2 >= 2 * e * e, 'box radius bound')      # |b-x| <= r0 + sqrt2 e <= Rp
    T = 2 * Rp - 1                                              # compat => t <= T
    s0 = T * T - 1                                              # compat => |sin 2(th-beta)| <= s0
    need(0 <= s0 < 1, 's0 range')
    (ca, sa), (cb, sb) = obs[0][1], obs[1][1]
    # rotate everything so that obstacle A has beta_A = 0: relative double angle
    # cos(2(bB-bA)) and sin(2(bB-bA)) from exact frames
    c2a, s2a = ca * ca - sa * sa, 2 * ca * sa
    c2b, s2b = cb * cb - sb * sb, 2 * cb * sb
    C2 = c2b * c2a + s2b * s2a          # cos 2(bB - bA)
    S2 = s2b * c2a - c2b * s2a          # sin 2(bB - bA)
    need(C2 * C2 + S2 * S2 == 1, 'double angle')
    # with phi = th - bA: |sin 2phi| <= s0 gives |cos 2phi| >= sqrt(1-s0^2) and
    # |sin(2phi - 2(bB-bA))| >= |S2| sqrt(1-s0^2) - |C2| s0  > s0 required:
    lhs = S2 * S2 * (1 - s0 * s0)
    rhs = (1 + abs(C2)) ** 2 * s0 * s0
    need(lhs > rhs, 'window certificate fails')
    return {'claim': 'INFEASIBLE', 'checks': {'r0': str(r0), 'Rprime': str(Rp), 'e': str(e),
            '(Rp-r0)^2>=2e^2': True, 'T=2Rp-1': str(T), 's0=T^2-1': str(s0),
            'cos2dB': str(C2), 'sin2dB': str(S2), 'S2^2(1-s0^2)': str(lhs),
            '(1+|C2|)^2 s0^2': str(rhs), 'strict': True}}


def strip_checks(inst, expect_gap_vs_a):
    a = F(inst.get('moving_side', '1')); L = F(inst['L'])
    need(L == 4, 'L = 4 expected')
    c = (F(2), F(2))
    obs = [parse_obstacle(o) for o in inst['obstacles']]
    need(len(obs) == 2, 'two obstacles')
    K = obs[0][2]; need(obs[1][2] == K, 'equal sides')
    for (b, u, k) in obs:
        # u_beta must be an axis of the obstacle frame (up to sign / quarter turn)
        axes = [u, (-u[1], u[0]), (-u[0], -u[1]), (u[1], -u[0])]
        need(UB in axes, 'u_beta is not an axis of the obstacle frame')
    d = [(b[0] - c[0], b[1] - c[1]) for b, _, _ in obs]
    rr = [dd[0] * UB[0] + dd[1] * UB[1] for dd in d]
    lat = [dd[0] * (-UB[1]) + dd[1] * UB[0] for dd in d]
    need(rr[0] == -rr[1] and rr[0] > 0 and lat == [0, 0], 'symmetric strip layout')
    r = rr[0]
    rho2 = 2 * (L / 2) ** 2                      # container within distance rho of c
    need(rho2 < (K / 2) ** 2, 'lateral extent')
    need(rho2 < (r + K / 2) ** 2, 'far side')
    need(r - K / 2 > 0, 'strip open')
    gap = 2 * (r - K / 2)
    rel = (gap > a) - (gap < a)
    need(rel == expect_gap_vs_a, 'gap vs a')
    return {'a': str(a), 'K': str(K), 'r': str(r), 'gap=2(r-K/2)': str(gap), 'rho^2': str(rho2),
            'rho^2<(K/2)^2': True, 'gap_vs_a': rel}


def cert_strip_negative(inst):
    ch = strip_checks(inst, -1)
    return {'claim': 'INFEASIBLE', 'checks': ch}


# ---------------------------------------------------------------- oracles

def sanity(inst, poses):
    out = []
    for q, centre, expect in poses:
        ok, _ = admissible(inst, q, centre)
        need(ok == expect, 'sanity sample disagrees with analysis at q=%s centre=%s' % (q, centre))
        out.append({'q': repr(q), 'centre': [repr(centre[0]), repr(centre[1])], 'admissible': ok})
    return out


def oracle_positive(inst, q, centre, note):
    ok, rep = admissible(inst, q, centre)
    need(ok, 'own witness inadmissible: %s' % rep)
    return {'claim': 'FEASIBLE', 'own_witness': {'q': repr(q), 'centre': [repr(E(centre[0])), repr(E(centre[1]))],
            'check': rep}, 'note': note}


def main():
    res = {'purpose': 'auditor oracle (preregistered before solver runs)', 'instances': {}}
    ctrl = {n: load('inputs/controls/%s.json' % n) for n in
            ['empty_container', 'too_small_container', 'four_square_block', 'rotated_only',
             'isolated_quadratic', 'orientation_lens', 'E1V_missing15']}
    R = res['instances']
    # 1 empty_container
    R['empty_container'] = oracle_positive(ctrl['empty_container'], F(0), (F(1, 2), F(1, 2)),
        'L = a = 1: only the axis square [0,1]^2 (q in {0,1}).')
    # 2 too_small
    R['too_small_container'] = cert_width(ctrl['too_small_container'])
    # 3 four_square_block
    R['four_square_block'] = cert_block(ctrl['four_square_block'])
    # 4 rotated_only: own rational witness q = 2/5 at (2,2); axis pose impossible in the box.
    ro = ctrl['rotated_only']
    R['rotated_only'] = oracle_positive(ro, F(2, 5), (F(2), F(2)),
        'moving normal (21,20)/29 separates; axis orientation excluded (see AUDIT).')
    b = parse_obstacle(ro['obstacles'][0])
    x0 = F(ro['centre_box'][0]); y0 = F(ro['centre_box'][2])
    need(b[1] == (1, 0) and x0 + F(1, 2) > b[0][0] - b[2] / 2 and y0 + F(1, 2) > b[0][1] - b[2] / 2,
         'axis exclusion inequality')
    R['rotated_only']['axis_pose_excluded'] = {'x0+1/2': str(x0 + F(1, 2)), 'obstacle_left_face': str(b[0][0] - b[2] / 2)}
    # 5 isolated_quadratic: feasible exactly at cos+sin = 4/3 -> q = (3 -+ sqrt2)/7
    iq = ctrl['isolated_quadratic']
    qm = Ext(F(3, 7), F(-1, 7), 2); qp = Ext(F(3, 7), F(1, 7), 2)
    R['isolated_quadratic'] = oracle_positive(iq, qm, (F(2), F(2)),
        'feasible set exactly cos+sin = 4/3 at centre (2,2) (AUDIT oracle O5).')
    R['isolated_quadratic']['second_root'] = admissible(iq, qp, (F(2), F(2)))[0]
    need(R['isolated_quadratic']['second_root'], 'second root inadmissible')
    R['isolated_quadratic']['sanity_not_proof'] = sanity(iq, [(F(0), (F(2), F(2)), False),
        (F(1, 5), (F(2), F(2)), False), (F(1, 4), (F(2), F(2)), False), (F(1, 2), (F(2), F(2)), False),
        (F(2, 3), (F(2), F(2)), False), (F(1), (F(2), F(2)), False)])
    # 6 orientation_lens
    R['orientation_lens'] = cert_window_two(ctrl['orientation_lens'])
    # 7 E1V_missing15: the removed square 15 is an admissible placement.
    e1 = load('aux_inputs/e1v.json')
    ev = ctrl['E1V_missing15']
    need(F(ev['L']) == F(e1['L']), 'L mismatch')
    need(ev['obstacles'] == [o for i, o in enumerate(e1['squares']) if i != 15], 'obstacle list is not E1V minus 15')
    s15 = parse_obstacle(e1['squares'][15])
    need(s15[1] == (1, 0) and s15[2] == 1, 'square 15 axis unit expected')
    R['E1V_missing15'] = oracle_positive(ev, F(0), s15[0], 'E1V square 15 own pose (axis, q = 0).')

    # ------------- extra instances
    for name, inst in EXTRA.items():
        wjson('extra/%s.json' % name, inst)
    X = EXTRA
    R['X1_strip_endpoint'] = oracle_positive(X['X1_strip_endpoint'], F(1, 2), (F(2), F(2)),
        'strip width = a: t = 1 forces q = 1/2 exactly; centres on a segment.')
    R['X1_strip_endpoint']['strip'] = strip_checks(X['X1_strip_endpoint'], 0)
    tau = F(59, 32); dirv = (F(-4, 5), F(3, 5))
    R['X1_strip_endpoint']['sanity_not_proof'] = sanity(X['X1_strip_endpoint'], [
        (F(1, 2), (2 + tau * dirv[0], 2 + tau * dirv[1]), True),
        (F(1, 2), (2 - tau * dirv[0], 2 - tau * dirv[1]), True),
        (F(1, 2), (2 + (tau + F(1, 1000)) * dirv[0], 2 + (tau + F(1, 1000)) * dirv[1]), False),
        (F(1, 2) + F(1, 10 ** 6), (F(2), F(2)), False), (F(1, 2) - F(1, 10 ** 6), (F(2), F(2)), False),
        (F(1, 2), (F(2) + F(1, 10 ** 6) * UB[0], F(2) + F(1, 10 ** 6) * UB[1]), False)])
    R['X2_fr_tangent'] = oracle_positive(X['X2_fr_tangent'], F(1, 3), (F(2), F(2)),
        'unique pose; see AUDIT oracle for X2 (Y1(theta) <= 2 with equality only at cos = 4/5).')
    smp = []
    for dq in (0, F(1, 1000), -F(1, 1000), F(1, 10 ** 6), -F(1, 10 ** 6)):
        for dy in (0, F(1, 1000), -F(1, 1000), F(1, 10 ** 6), -F(1, 10 ** 6), F(1, 4), -F(1, 4)):
            smp.append((F(1, 3) + dq, (F(2), F(2) + dy), dq == 0 and dy == 0))
    R['X2_fr_tangent']['sanity_not_proof'] = sanity(X['X2_fr_tangent'], smp)
    # numeric landmarks of the analytic argument (exact):
    need(F(4, 5) * F(4, 10) + F(3, 5) * F(3, 10) == F(1, 2), 'contact of O1 corner')
    R['X3_grid_hole'] = oracle_positive(X['X3_grid_hole'], F(0), (F(1), F(1)),
        'interior of the moving square lies in the open hole (2/3,4/3)^2; equal sides force equality.')
    R['X3_grid_hole']['q=1_same_square'] = admissible(X['X3_grid_hole'], F(1), (F(1), F(1)))[0]
    R['X3_grid_hole']['sanity_not_proof'] = sanity(X['X3_grid_hole'], [
        (F(1, 1000), (F(1), F(1)), False), (F(0), (F(1) + F(1, 10 ** 6), F(1)), False)])
    R['X4_strip_negative'] = cert_strip_negative(X['X4_strip_negative'])
    R['X4_strip_negative']['role'] = 'THE one extra negative target allowed by GATE.md'
    X5 = X['X5_isolated_unequal']
    R['X5_isolated_unequal'] = oracle_positive(X5, qm, (F(2), F(2)),
        'feasible exactly at cos+sin = 4/3 (AUDIT oracle for X5).')
    R['X5_isolated_unequal']['second_root'] = admissible(X5, qp, (F(2), F(2)))[0]
    need(R['X5_isolated_unequal']['second_root'], 'second root')
    R['X5_isolated_unequal']['sanity_not_proof'] = sanity(X5, [(F(0), (F(2), F(2)), False),
        (F(1, 5), (F(2), F(2)), False), (F(1, 4), (F(2), F(2)), False), (F(1, 2), (F(2), F(2)), False),
        (F(1), (F(2), F(2)), False)])
    # X5 exact landmarks: (2*d1 - k1)/a = 4/3 and a/(2*d2 - k2) = 4/3
    need((2 * F(1) - 1) / F(3, 4) == F(4, 3) and F(3, 4) / (2 * F(17, 32) - F(1, 2)) == F(4, 3), 'X5 landmarks')
    need(9 * 1 - 25 * 0 < 12, 'X5 Ju branch bound 9s-25c<=9<12')
    wjson('ORACLE.json', res)
    h = hashlib.sha256((HERE / 'ORACLE.json').read_bytes()).hexdigest()
    for n, r in R.items():
        print(n, r['claim'])
    print('ORACLE DONE sha256', h)


if __name__ == '__main__':
    main()
