"""cons-frame stop-the-run controls, version controls_v1 (own code; Python stdlib only; never run with -O).

TYPED controls (rev14 notes, P6):
  C1  E1 at the ALGEBRAIC U: E1's 7-square core in the exact field K = Q[t]/(P_t) of
      teams/team-b/runs/20260923-01/rti/kfield.py (imported read-only, bytecode writing disabled), frame placed by the
      exact greedy of Lemma FE (lib/frame_geom_v1.place_frame_exact) with E1's count vector; the full 17-square
      configuration is checked exactly IN K (68 vertices vs walls, 136 pairs on the 4 edge normals); U-identity:
      the reference polynomial of inputs/reference_U.json vanishes exactly at L (zero polynomial in K) and L lies in
      the isolating interval, so L = U and the configuration is NOT an improvement.  The rational master verifier is
      NOT used for C1 (a rational-format rejection of algebraic data would not be a geometry failure).
  C2  E1V at V = 11689/2500 (rational): core of inputs/control_packing_at_V.json + exact greedy frame; own exact check,
      own Sturm comparison with U (tools/exact_admit_v1.cmpU), master verifier (geometry exit 0,
      --require-improvement exit 1 expected).
  C3  a 4.6776483 export (teams/team-b/runs/20260923-01/cons-sym/exact/S001_rational.json @34de7f8d, rational):
      core = the squares with folded tilt > 1 degree (6 squares), frame 11:B4R4T4L3/c1111 placed by the exact greedy;
      same checks as C2.
  C4  NUMERICAL rigidity check (instance-specific, NOT an exact rigidity proof): a rational instance of E1's core
      (t0, W rationalised, centres rounded) scaled to L' = U_r - 1e-9 (two scalings: about the origin and about the
      container centre) must FAIL the frame condition for E1's vector; the exact violated condition (per-wall greedy
      capacity vs required count) is exhibited for THAT instance only.  Positive twin at U_r + 1e-9 must PASS.
usage: python tools/controls_v1.py OUTDIR
"""
import sys, os, json, hashlib, subprocess, math, time
from fractions import Fraction as F

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = os.path.normpath(os.path.join(HERE, '..', '..', '..', '..', '..'))
sys.path.insert(0, os.path.join(HERE, 'lib'))
sys.path.insert(0, os.path.join(HERE, 'tools'))
import frame_geom_v1 as G  # noqa: E402
import exact_admit_v1 as XA  # noqa: E402

CORN_ALL = {cn: 'sq' for cn in G.CORNERS}
E1_COUNTS = {'B': 2, 'R': 1, 'T': 1, 'L': 2}   # E1 (archive orientation): non-corner frame squares per wall
E1_CORE = [0, 3, 4, 5, 7, 8, 13]


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def strip4(sq):
    return (sq[0], sq[1], sq[2], sq[3])


def wall_report(core, L, counts, corners_state):
    """exact per-wall capacity of the greedy (Lemma FE) with all corners occupied: returns per wall the greedy
    count, the required count, and the slack of the last placed square (e - 1 - a_last) as float."""
    intr = {w: [] for w in G.WALLS}
    for sq in core:
        for w in G.WALLS:
            I = G.intrusion_exact(sq, w, L)
            if I is not None:
                intr[w].append(I)
    out = {}
    for w in G.WALLS:
        s, e = F(1), L - 1
        # maximal greedy count
        segs = G.free_positions(intr[w], s, e)
        cnt, cur, last = 0, None, None
        while True:
            placed = False
            for (p, q) in segs:
                a = p if cur is None else max(p, cur)
                if a <= q:
                    cnt += 1
                    cur = a + 1
                    last = a
                    placed = True
                    break
            if not placed:
                break
            if cnt > 8:
                break
        req = counts[w]
        pos = G.greedy_place(intr[w], s, e, req)
        slack = None
        if pos is not None and req > 0:
            # slack of the greedy: largest shift of the last square still feasible = max a in its segment - a_last
            a_last = pos[-1]
            seg = [(p, q) for (p, q) in segs if p <= a_last <= q][0]
            slack = float(seg[1] - a_last)
        corner_ok = {}
        out[w] = {'greedy_max_count': cnt, 'required': req, 'fits': pos is not None, 'last_square_slack_float': slack,
                  'n_intrusions': len(intr[w])}
    # corner cells (occupied corners): free iff no intrusion into u in (0,1) of the starting wall
    cc = {}
    for cn in G.CORNERS:
        w = cn[1]
        cc['%s%s' % cn] = not any((lo < 1 and hi > 0) for (lo, hi) in intr[w])
    return out, cc


def ref_poly():
    ref = json.load(open(os.path.join(HERE, 'inputs', 'reference_U.json')))
    return [int(c) for c in ref['coefficients_descending']], [F(x) for x in ref['isolating_interval']]


def verifier(path, require):
    args = [sys.executable, os.path.join(HERE, 'inputs', 'verify_rational_packing.py'), path] + (['--require-improvement'] if require else [])
    pr = subprocess.run(args, capture_output=True, text=True)
    try:
        o = json.loads(pr.stdout)
        o.pop('pair_witnesses', None)
    except Exception:
        o = {'raw': pr.stdout[:300], 'stderr': pr.stderr[:300]}
    return {'exit': pr.returncode, 'geometry': o.get('geometry'), 'comparison': o.get('comparison_to_reference_U'), 'L': o.get('L')}


def write_cand(path, L, sqs, note):
    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        json.dump({'note': note, 'L': str(L), 'squares': [{'x': str(s[0]), 'y': str(s[1]), 'cos': str(s[2]), 'sin': str(s[3])} for s in sqs]}, f, indent=1)
    return sha(path)


def load_rational(path):
    d = json.load(open(path))
    L = F(d['L'])
    sq = [(F(s['x']), F(s['y']), F(s['cos']), F(s['sin'])) for s in d['squares']]
    return L, sq


def rational_control(name, L, core, counts_list, outdir, note):
    res = {'name': name, 'L': str(L), 'L_float': float(L), 'core_size': len(core)}
    frame, info, used = None, None, None
    for counts in counts_list:
        frame, info = G.place_frame_exact(core, L, counts, CORN_ALL)
        if frame is not None:
            used = counts
            break
    res['counts_tried'] = counts_list
    res['counts_used'] = used
    if frame is None:
        res['frame_placed'] = False
        return res
    res['frame_placed'] = True
    res['frame_info'] = info
    sqs = [strip4(s) for s in core] + [strip4(s) for s in frame]
    res['n_squares'] = len(sqs)
    w, g, wp = G.exact_check(L, sqs)
    res['own_min_wall'] = float(w)
    res['own_min_pair'] = float(g)
    res['own_worst_pair'] = wp
    res['own_feasible'] = (w >= 0 and g >= 0)
    res['own_cmp_U'] = XA.cmpU(L)
    p = os.path.join(outdir, name + '_core_greedy_frame.json')
    res['file'] = os.path.relpath(p, HERE).replace(os.sep, '/')
    res['sha256'] = write_cand(p, L, sqs, note)
    res['verifier_geometry'] = verifier(p, False)
    res['verifier_require_improvement'] = verifier(p, True)
    res['classified_not_improvement'] = (res['verifier_require_improvement']['exit'] == 1 and res['own_cmp_U'] != 'less')
    res['pass'] = (res['own_feasible'] and res['verifier_geometry']['exit'] == 0 and res['classified_not_improvement'])
    return res


def main():
    outdir = sys.argv[1]
    os.makedirs(outdir, exist_ok=True)
    t0 = time.time()
    report = {'tool': 'tools/controls_v1.py', 'tool_sha256': sha(os.path.abspath(__file__)),
              'lib_sha256': sha(os.path.join(HERE, 'lib', 'frame_geom_v1.py')),
              'exact_admit_sha256': sha(os.path.join(HERE, 'tools', 'exact_admit_v1.py'))}
    # ------------------------------------------------------------------ C1: E1 in K
    sys.path.insert(0, os.path.join(REPO, 'teams', 'team-b', 'runs', '20260923-01', 'rti'))
    import kfield as KF  # noqa: E402
    report['kfield_sha256'] = sha(os.path.join(REPO, 'teams', 'team-b', 'runs', '20260923-01', 'rti', 'kfield.py'))
    E = KF.e1_exact()
    L = E['L']
    SQ = E['sq']
    core = [SQ[i] for i in E1_CORE]
    c1 = {'name': 'C1_E1_algebraic', 'field': 'K = Q[t]/(P_t), kfield.py', 'core_indices_archive': E1_CORE, 'counts': E1_COUNTS,
          'corners': 'all four occupied'}
    frame, info = G.place_frame_exact(core, L, E1_COUNTS, CORN_ALL)
    c1['frame_placed'] = frame is not None
    if frame is not None:
        sqs = list(core) + [(s[0], s[1], KF.K.const(s[2]), KF.K.const(s[3])) for s in frame]
        w, g, wp = G.exact_check(L, [strip4(s) for s in sqs])
        c1['own_min_wall_sign'] = w.sign() if hasattr(w, 'sign') else (w > 0) - (w < 0)
        c1['own_min_pair_sign'] = g.sign() if hasattr(g, 'sign') else (g > 0) - (g < 0)
        c1['own_min_wall_float'] = float(w)
        c1['own_min_pair_float'] = float(g)
        c1['own_feasible_exact_in_K'] = (w >= 0 and g >= 0)
        # compare greedy frame with E1's own frame squares (archive indices of the axis squares)
        axis_idx = [i for i in range(17) if i not in E1_CORE]
        dev = []
        for s in frame:
            best = min(axis_idx, key=lambda i: abs(float(SQ[i][0] - s[0])) + abs(float(SQ[i][1] - s[1])))
            dev.append({'wall_or_corner': s[4] + ':' + ('%s%s' % s[5] if isinstance(s[5], tuple) else s[5]),
                        'greedy_centre': [float(s[0]), float(s[1])], 'E1_square': best,
                        'E1_centre': [float(SQ[best][0]), float(SQ[best][1])],
                        'shift_is_zero_exactly': (SQ[best][0] - s[0]).is_zero() and (SQ[best][1] - s[1]).is_zero(),
                        'shift_float': [float(s[0] - SQ[best][0]), float(s[1] - SQ[best][1])]})
        c1['frame_vs_E1'] = dev
    wr, cc = wall_report(core, L, E1_COUNTS, CORN_ALL)
    c1['wall_capacity_at_U'] = wr
    c1['corner_cells_free'] = cc
    coeffs, (ia, ib) = ref_poly()
    pv = KF.K.const(0)
    for c in coeffs:
        pv = pv * L + c
    c1['reference_poly_at_L_is_zero_in_K'] = pv.is_zero()
    c1['L_in_isolating_interval'] = ((L - ia).sign() > 0 and (ib - L).sign() > 0)
    c1['L_float'] = float(L)
    c1['typed_comparison'] = 'L = U exactly (reference polynomial vanishes at L in K and L is in the isolating interval, which contains exactly one root per the master Sturm check); hence NOT an improvement'
    c1['classified_not_improvement'] = bool(c1['reference_poly_at_L_is_zero_in_K'] and c1['L_in_isolating_interval'])
    c1['pass'] = bool(c1['frame_placed'] and c1.get('own_feasible_exact_in_K') and c1['classified_not_improvement'])
    report['C1'] = c1
    print('C1', c1['pass'], round(time.time() - t0, 1), 's', flush=True)
    # ------------------------------------------------------------------ C2: E1V at V
    Lv, sqv = load_rational(os.path.join(HERE, 'inputs', 'control_packing_at_V.json'))
    corev = [s for s in sqv if s[2] != 0 and s[3] != 0]
    c2 = rational_control('C2_E1V', Lv, corev, [E1_COUNTS], outdir,
                          'cons-frame control C2: core (7 tilted squares) of inputs/control_packing_at_V.json (master ba22bc4) + exact greedy frame (Lemma FE), E1 vector; expected: admissible at V, not an improvement')
    report['C2'] = c2
    print('C2', c2.get('pass'), round(time.time() - t0, 1), 's', flush=True)
    # ------------------------------------------------------------------ C3: 4.6776483 export
    src3 = 'teams/team-b/runs/20260923-01/cons-sym/exact/S001_rational.json'
    txt = subprocess.run(['git', '-C', REPO, 'show', '34de7f8d:' + src3], capture_output=True).stdout
    d3 = json.loads(txt)
    L3 = F(d3['L'])
    sq3 = [(F(s['x']), F(s['y']), F(s['cos']), F(s['sin'])) for s in d3['squares']]

    def fold_deg(s):
        th = math.atan2(float(s[3]), float(s[2]))
        q = math.pi / 2
        return abs(th - q * round(th / q)) * 180 / math.pi
    core3 = [s for s in sq3 if fold_deg(s) > 1.0]
    opts = []
    for w1 in G.WALLS:
        opts.append({w: (1 if w == w1 else 2) for w in G.WALLS})
    c3 = rational_control('C3_L2_S001', L3, core3, opts, outdir,
                          'cons-frame control C3: core (6 squares with fold > 1 deg) of cons-sym S001_rational.json @34de7f8d + exact greedy frame 11:B4R4T4L3/c1111; expected: admissible at 4.6776483, not an improvement')
    c3['source'] = src3 + ' @34de7f8d'
    c3['source_sha256_committed'] = hashlib.sha256(txt).hexdigest()
    c3['core_fold_deg'] = sorted(round(fold_deg(s), 4) for s in core3)
    report['C3'] = c3
    print('C3', c3.get('pass'), round(time.time() - t0, 1), 's', flush=True)
    # ------------------------------------------------------------------ C4: numerical rigidity check
    KF.ROOT_T0.refine(140)
    tr = F(E['t'].approx(140)).limit_denominator(10 ** 30)
    Wr = F(E['W'].approx(140)).limit_denominator(10 ** 30)
    Ur = F(L.approx(140)).limit_denominator(10 ** 30)

    def cs(t):
        return (1 - t * t) / (1 + t * t), 2 * t / (1 + t * t)
    cmain, smain = cs(tr)
    c7, s7 = cs(Wr)
    core_r = []
    for i in E1_CORE:
        x = F(SQ[i][0].approx(140)).limit_denominator(10 ** 30)
        y = F(SQ[i][1].approx(140)).limit_denominator(10 ** 30)
        c, s = (c7, s7) if i == 7 else (cmain, smain)
        core_r.append((x, y, c, s))
    c4 = {'name': 'C4_numerical_rigidity', 'label': 'NUMERICAL instance check (rational instance of E1 core, denominators <= 1e30); not an exact rigidity proof',
          'U_r_float': float(Ur), 'cases': []}
    for (lab, dL, about) in (('minus_origin', -F(1, 10 ** 9), 'origin'), ('minus_centre', -F(1, 10 ** 9), 'centre'),
                             ('plus_origin', F(1, 10 ** 9), 'origin'), ('plus_centre', F(1, 10 ** 9), 'centre'),
                             ('at_Ur', F(0), 'origin')):
        Lt = Ur + dL
        k = Lt / Ur
        if about == 'origin':
            cr = [(s[0] * k, s[1] * k, s[2], s[3]) for s in core_r]
        else:
            cr = [(Lt / 2 + (s[0] - Ur / 2) * k, Lt / 2 + (s[1] - Ur / 2) * k, s[2], s[3]) for s in core_r]
        fr, _ = G.place_frame_exact(cr, Lt, E1_COUNTS, CORN_ALL)
        wr2, cc2 = wall_report(cr, Lt, E1_COUNTS, CORN_ALL)
        case = {'case': lab, 'L_minus_Ur': float(dL), 'scaling_about': about, 'frame_condition_holds': fr is not None,
                'per_wall': wr2, 'corner_cells_free': cc2}
        # core-internal feasibility of the scaled instance (float summary only)
        ww, gg, wpp = G.exact_check(Lt, cr)
        case['core_min_pair_float'] = float(gg)
        case['core_min_wall_float'] = float(ww)
        c4['cases'].append(case)
    exp = {'minus_origin': False, 'minus_centre': False, 'plus_origin': True, 'plus_centre': True}
    c4['expected'] = exp
    c4['pass'] = all(cse['frame_condition_holds'] == exp[cse['case']] for cse in c4['cases'] if cse['case'] in exp)
    report['C4'] = c4
    print('C4', c4['pass'], round(time.time() - t0, 1), 's', flush=True)
    report['all_pass'] = bool(c1['pass'] and c2.get('pass') and c3.get('pass') and c4['pass'])
    report['seconds'] = round(time.time() - t0, 1)
    with open(os.path.join(outdir, 'controls_v1.json'), 'w', encoding='utf-8', newline='\n') as f:
        json.dump(report, f, indent=1, default=str)
    print('all_pass', report['all_pass'])


if __name__ == '__main__':
    main()
