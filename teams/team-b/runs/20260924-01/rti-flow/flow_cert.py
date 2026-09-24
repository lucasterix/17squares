"""flow_cert.py -- exact strip/cell flow certificates along the (B2) families (worker rti-flow).

Replay (from this directory; Python 3.12 stdlib; never -O; one process per call):
    python flow_cert.py FAMILY            -> last line  FLOW CERT: PASS (families FAMILY)
for FAMILY in H4 H3 H2 H1 A@E1 A@E1p (one process per family; several names may be given at once);
    python flow_cert.py H4 --modes=S0 --allrel   cross-check with the relevance filter disabled.
Writes logs/flow_cert_<families>[_<modes>][_allrel].json.  Checks per mode that the pieces are an
exact partition of (0, TAU0] and records per piece the strip sums, the coupling gain
min(sum_v, sum_h) - flow and the number of isolated-point components.

For each family C(tau) = BASE + tau*v, L(tau) = U - tau, tau in (0, TAU0] (families.py) and each
mode below, the whole computation is done ONCE with exact affine Jets p + q*tau (p, q in K); every
comparison is asserted to have the same sign at tau -> 0+ and at tau = TAU0 (flowgeo.Jet), so every
decision -- the order of all critical heights, the free/covered status of every open height cell
and of every critical height, every greedy step, every cell edge -- is the same for every tau in
(0, TAU0].  Hence the integer strip capacities, the edge set and the max-flow value are constant on
(0, TAU0], and the printed value is the flow bound for every such tau.

Modes (phases alpha = beta = 0, i.e. strips [k b, (k+1) b)):
  S0  b = 1                 axis-parallel unit squares (tilt exactly 0), obstacles = the seven
                            actual closed unit squares of C(tau);
  S1  b = 1 - 2 tau         squares of unsigned tilt <= 2 tau (each contains its concentric
                            axis-parallel square of side 1/(cos t + sin t) >= 1/(1 + 2 tau) >= b),
                            obstacles = the seven actual squares;
  S2  b = 1 - tau           squares of tilt <= tau; obstacles = the concentric C(tau)-oriented
                            squares of side a = 1 - 8 rho, rho = tau/4 (a = 1 - 2 tau), contained in
                            ANY unit square whose centre coordinates and frame components are within
                            rho of those of the C(tau) square (ER6 Lemma 'Guaranteed inner obstacle',
                            audited SOUND for every rho > 0 with 1 - 8 rho > 0).
If some comparison changes sign inside (0, TAU0], its exact root tau* (in K) is used to split the
interval into (0, tau*), {tau*}, (tau*, TAU0] and each piece is certified separately (open right
ends accept a zero at the end; the point is evaluated exactly in K), recursively.
Certified (asserted) on every piece: the seven squares of C(tau) are admissible in [0, L(tau)]^2
(own check), L(tau) < U, and the max flow is <= 9 in every mode, with a min cut of equal value.
"""
import json
import os
import sys
import time
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from families import config, check_cluster  # noqa: E402
import flowgeo  # noqa: E402
from flowgeo import Jet, Obstacle, Region, flow_bound, sgn, StructureBreak  # noqa: E402

MODES = {
    'S0': (Fr(0), Fr(0), 'b = 1 (tilt 0), actual obstacles'),
    'S1': (Fr(2), Fr(0), 'b = 1 - 2 tau (tilt <= 2 tau), actual obstacles'),
    'S2': (Fr(1), Fr(1, 4), 'b = 1 - tau (tilt <= tau), inner obstacles side 1 - 2 tau (rho = tau/4)'),
}
FAIL = []


def ok(c, m):
    if not c:
        FAIL.append(m)
        print('  FAILED:', m, flush=True)
    return c


def fl(x):
    if isinstance(x, Jet):
        return [float(x.p), float(x.q)]
    return [float(x), 0.0]


def cut_value(det):
    cutV, cutH = det['cut']
    nv, nh = len(det['cap_v']), len(det['cap_h'])
    val = sum(det['cap_v'][k] for k in range(nv) if k not in cutV)
    val += sum(det['cap_h'][m] for m in cutH)
    val += sum(1 for (k, m) in det['edges'] if k in cutV and m not in cutH)
    return val


def exact_str(x):
    """exact serialisation of a rational or K number."""
    if isinstance(x, (int, Fr)):
        return {'q': str(Fr(x))}
    return {'n': [str(a) for a in x.n], 'd': str(x.d)}


def build(name, mode, piece):
    """piece = ('I', ta, tb, ropen): Jets on (ta, tb] or (ta, tb);  ('P', t): exact values at t."""
    k, r, _ = MODES[mode]
    if piece[0] == 'I':
        _, ta, tb, ropen = piece
        L, obs, tau0 = config(name, 'jet', piece=(ta, tb), ropen=ropen)
        s0 = tb - ta
        b = Fr(1) if k == 0 else Jet(1 - k * ta, -k, s0, ropen)
        a = 1 if r == 0 else Jet(1 - 8 * r * ta, -8 * r, s0, ropen)
    else:
        t = piece[1]
        L, obs, tau0 = config(name, 'at', tau=t)
        b = Fr(1) if k == 0 else 1 - k * t
        a = 1 if r == 0 else 1 - 8 * r * t
    ob2 = [Obstacle(o.zx, o.zy, o.c, o.s, o.label, a) for o in obs]
    return L, obs, ob2, b


def compute(name, mode, piece):
    L, obs, ob2, b = build(name, mode, piece)
    t0 = time.time()
    ok(check_cluster(L, obs), f'{name}: seven squares admissible on the piece')
    L0 = bases_L()
    ok(sgn(L - L0) < 0, f'{name}: L(tau) < U on the piece')
    rv = Region(ob2, L, b)
    rh = Region([o.transposed() for o in ob2], L, b)
    val, det = flow_bound(rv, rh, Fr(0), Fr(0), detail=True)
    cv = cut_value(det)
    ok(cv == val, f'{name} {mode}: min cut value {cv} == max flow {val}')
    ok(val <= 9, f'{name} {mode}: max flow {val} <= 9 on the piece')
    sv, sh = sum(det['cap_v']), sum(det['cap_h'])
    ok(val <= min(sv, sh), f'{name} {mode}: flow <= both strip sums')
    # degenerate components (identically on the piece): isolated points of the projections
    npts_v = sum(1 for Y in det['Yv'] for (u, w) in Y if sgn(w - u) == 0)
    npts_h = sum(1 for X in det['Xh'] for (u, w) in X if sgn(w - u) == 0)
    if piece[0] == 'I':
        pc = {'kind': 'open-closed' if not piece[3] else 'open', 'ta': float(piece[1]), 'tb': float(piece[2]),
              'ta_exact': exact_str(piece[1]), 'tb_exact': exact_str(piece[2])}
    else:
        pc = {'kind': 'point', 't': float(piece[1]), 't_exact': exact_str(piece[1])}
    rec = {'piece': pc, 'flow': val, 'min_cut': {'V_source_side': det['cut'][0],
           'H_source_side': det['cut'][1], 'value': cv},
           'sum_cap_v': sv, 'sum_cap_h': sh,
           'coupling_gain_min(sum_v,sum_h)-flow': min(sv, sh) - val,
           'isolated_point_components_v_h': [npts_v, npts_h],
           'cap_v': det['cap_v'], 'cap_h': det['cap_h'], 'edges': det['edges'],
           'flow_edges': det['used'],
           'V_strips_[x0,x1]_p_q': [[fl(x0), fl(x1)] for (_, x0, x1) in det['VS']],
           'H_strips_[y0,y1]_p_q': [[fl(y0), fl(y1)] for (_, y0, y1) in det['HS']],
           'Y_vertical_projections_p_q': [[[fl(u), fl(w)] for (u, w) in Y] for Y in det['Yv']],
           'X_horizontal_projections_p_q': [[[fl(u), fl(w)] for (u, w) in X] for X in det['Xh']],
           'seconds': round(time.time() - t0, 1)}
    if piece[0] == 'I':
        lab = f'({float(piece[1]):.6g}, {float(piece[2]):.6g}{")" if piece[3] else "]"}'
    else:
        lab = f'{{{float(piece[1]):.6g}}}'
    print(f'  {mode} tau in {lab}: flow {val} (cut {cv}); cap_v {det["cap_v"]} (sum {sv}), '
          f'cap_h {det["cap_h"]} (sum {sh}); coupling gain {min(sv, sh) - val}; isolated points v/h '
          f'{npts_v}/{npts_h}; {len(det["edges"])} cell edges; {rec["seconds"]} s', flush=True)
    rec['_piece'] = piece
    return rec


_L0 = []


def bases_L():
    if not _L0:
        from families import bases
        _L0.append(bases()['E1'][0])
    return _L0[0]


def certify(name, mode, ta, tb, ropen, depth=0):
    """records covering (ta, tb] (or (ta, tb) if ropen) exactly; subdivides at exact roots."""
    assert depth < 40, 'too many subdivisions'
    try:
        return [compute(name, mode, ('I', ta, tb, ropen))]
    except StructureBreak as e:
        ss = e.sigma_star
        s0 = tb - ta
        assert sgn(ss) > 0, 'root must lie inside the piece'
        d = sgn(s0 - ss)
        assert d > 0 or (d == 0 and not ropen), 'root must lie inside the piece'
        ts = ta + ss
        print(f'  {mode}: exact structure change at tau = {float(ts):.9g}; subdividing', flush=True)
        if d == 0:
            return certify(name, mode, ta, tb, True, depth + 1) + [compute(name, mode, ('P', tb))]
        return (certify(name, mode, ta, ts, True, depth + 1) + [compute(name, mode, ('P', ts))]
                + certify(name, mode, ts, tb, ropen, depth + 1))


def exact_eq(a, b):
    return sgn(a - b) == 0


def check_coverage(pieces, tau0):
    """the list of pieces [('I', ta, tb, ropen) | ('P', t)] is, in order, an exact partition of
    (0, tau0]: it starts with an interval open at 0, each open right end is followed by the point
    piece at that end and then by an interval starting there, the last piece is closed at tau0."""
    assert pieces and pieces[0][0] == 'I' and exact_eq(pieces[0][1], 0), 'first piece must start at 0'
    for k, pc in enumerate(pieces):
        if pc[0] == 'I':
            assert sgn(pc[2] - pc[1]) > 0, 'empty interval piece'
            if k + 1 == len(pieces):
                assert not pc[3] and exact_eq(pc[2], tau0), 'last piece must be closed at TAU0'
            else:
                assert pc[3], 'interior interval piece must be right-open'
                nx = pieces[k + 1]
                assert nx[0] == 'P' and exact_eq(nx[1], pc[2]), 'open end must be followed by its point'
        else:
            assert k + 1 < len(pieces), 'a point piece cannot be last'
            nx = pieces[k + 1]
            assert nx[0] == 'I' and exact_eq(nx[1], pc[1]), 'point must be followed by an interval from it'
    return True


def run_family(name, modes):
    _, _, tau0 = config(name, 'jet')
    print(f'== family {name}: TAU0 = {tau0}; L(tau) = U - tau', flush=True)
    out = {'tau0': str(tau0), 'modes': {}}
    for mode in modes:
        t0 = time.time()
        recs = certify(name, mode, Fr(0), tau0, False)
        cov = check_coverage([r.pop('_piece') for r in recs], tau0)
        ok(cov, f'{name} {mode}: pieces partition (0, TAU0] exactly')
        flows = sorted({r['flow'] for r in recs})
        gains = sorted({r['coupling_gain_min(sum_v,sum_h)-flow'] for r in recs})
        out['modes'][mode] = {'desc': MODES[mode][2], 'pieces': recs, 'flows': flows,
                              'max_flow_over_(0,TAU0]': max(flows), 'coupling_gains': gains,
                              'coverage_exact_partition': cov,
                              'n_interval_pieces': sum(1 for r in recs if r['piece']['kind'] != 'point'),
                              'n_point_pieces': sum(1 for r in recs if r['piece']['kind'] == 'point'),
                              'seconds': round(time.time() - t0, 1)}
        print(f'  {mode}: {len(recs)} piece(s) = exact partition of (0, TAU0]; flow values {flows}; '
              f'coupling gains {gains}', flush=True)
    return out


def main(argv):
    fams = [a for a in argv if not a.startswith('--')]
    modes = ['S0', 'S1', 'S2']
    allrel = False
    for a in argv:
        if a.startswith('--modes='):
            modes = a.split('=', 1)[1].split(',')
        if a == '--allrel':
            allrel = True
            flowgeo.ALL_RELEVANT = True
            print('cross-check: relevance filter disabled (every octagon relevant)', flush=True)
    t0 = time.time()
    res = {}
    for name in fams:
        res[name] = run_family(name, modes)
    tag = '_'.join(f.replace('@', '') for f in fams) + ('' if modes == ['S0', 'S1', 'S2'] else '_' + '_'.join(modes))
    tag += '_allrel' if allrel else ''
    path = os.path.join(HERE, 'logs', f'flow_cert_{tag}.json')
    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        json.dump({'families': res, 'all_relevant_crosscheck': allrel, 'fail': FAIL,
                   'seconds': round(time.time() - t0, 1)}, f, indent=1)
    print(f'time {time.time() - t0:.1f} s; wrote {os.path.relpath(path, HERE)}')
    if FAIL:
        print('FLOW CERT: FAIL', FAIL)
        sys.exit(1)
    print(f'FLOW CERT: PASS (families {" ".join(fams)})')


if __name__ == '__main__':
    main(sys.argv[1:])
