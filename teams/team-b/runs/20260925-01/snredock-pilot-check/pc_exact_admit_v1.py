"""snredock-pilot-check: OWN exact re-admission of every claimed SN-REDOCK pilot success (non-author; stdlib; never -O).

Exact model (Fractions only; floats appear only in labelled diagnostics): a file {L, squares:[{x, y, cos, sin}]} describes
17 closed unit squares S_i = {c_i + a u_i + b v_i : |a|, |b| <= 1/2}, u_i = (cos, sin), v_i = (-sin, cos).  It is an
admissible packing at side L iff
  (U) cos^2 + sin^2 = 1 exactly for every square,
  (C) every corner c_i + (+-1/2) u_i + (+-1/2) v_i lies in [0, L]^2 (boundary contact allowed),
  (D) every pair has disjoint interiors.
(D) is decided exactly: if |c_i - c_j|^2 >= 2 the circumscribed disks (radius sqrt(2)/2) have disjoint interiors, hence
so do the squares; otherwise interiors are disjoint iff some axis n in {u_i, v_i, u_j, v_j} satisfies
|(c_i - c_j).n| >= h_i(n) + h_j(n), h_k(n) = (|u_k.n| + |v_k.n|)/2.  Proof: for convex polygons P, Q with nonempty
interiors, int P and int Q meet iff 0 is in int(P - Q); if not, some edge of the polygon P - Q has an outward normal n with
support h_{P-Q}(n) <= 0, i.e. a weak separation along n, and the edge normals of P - Q are edge normals of P or of Q;
conversely a weak separation along any n excludes a common interior point.
Also decided exactly: L <= V = 11689/2500; L > 461300/99853 (EXT461); L versus U, where U is the unique root in
(9351/2000, 11689/2500) of the master reference polynomial (inputs/master/reference_U.json); the root count in that
interval is re-proved here by Descartes' rule on the Moebius-transformed polynomial and the sign of p at L decides L vs U.
Classification (M4, own code): tilt t in [0, pi/4] with sin t = m = min(|cos|, |sin|); t > 1/64 iff m > sin(1/64), decided
by 1/64 - (1/64)^3/6 < sin(1/64) < 1/64 (never undecided for the files here, else reported); k = #{t > 1/64};
short-neighbour edge iff |c_i - c_j|^2 < 5/4; components by union-find; widths w = |cos| + |sin|.
Scope flags applied exactly: EXT461 (L > 461300/99853), F15 (>= 3 tilts > 1/64), H16W105 (>= 3 widths > 21/20),
CM9 (some width > 2289/2000 and some tilt > 9 deg: m > 0.15708 > pi/20 > sin(pi/20)), H16-R3 (>= 2 widths > 5479/5000 and
second tilt > 5.79 deg: m > 0.10106 > 5.79 pi/180 > sin), C13-T135 (hypothesis: exactly 4 tilts > 1/64), C14-SI20-FULL
(hypothesis: exactly 3 exceptional).
Writes pc_exact_admit_v1.json.  Replay: python pc_exact_admit_v1.py   (after pc_ledger_audit_v1.py)
"""
import hashlib, json, math, os, sys
from fractions import Fraction as F

if not __debug__:
    raise SystemExit('never run with -O')

HERE = os.path.dirname(os.path.abspath(__file__))
SN = os.path.normpath(os.path.join(HERE, '..', 'snredock'))
V = F(11689, 2500)
EXT461 = F(461300, 99853)
X64 = F(1, 64)
SIN64_LO, SIN64_HI = X64 - X64 ** 3 / 6, X64


def p(rel):
    return os.path.join(SN, *rel.split('/'))


def sha(b):
    return hashlib.sha256(b).hexdigest()


# ------------------------------------------------------------ U reference
ref = json.load(open(p('inputs/master/reference_U.json'), encoding='utf-8'))
COEF = [int(c) for c in ref['coefficients_descending']]
A_U, B_U = F(ref['isolating_interval'][0]), F(ref['isolating_interval'][1])


def peval(x):
    r = F(0)
    for c in COEF:
        r = r * x + c
    return r


def sgn(v):
    return (v > 0) - (v < 0)


def roots_in_open_interval_descartes(a, b):
    """Descartes bound for roots of COEF in (a, b): coefficients of (1+y)^n p((a + b y)/(1 + y)); exact integers."""
    n = len(COEF) - 1
    # q(y) = sum_k c_k (a + b y)^(n-k) (1 + y)^k , c_k coefficient of x^(n-k) -> use descending list
    def polymul(P, Q):
        R = [F(0)] * (len(P) + len(Q) - 1)
        for i, x in enumerate(P):
            for j, y in enumerate(Q):
                R[i + j] += x * y
        return R

    def polypow(P, e):
        R = [F(1)]
        for _ in range(e):
            R = polymul(R, P)
        return R
    lin = [a, b]          # ascending: a + b y
    one = [F(1), F(1)]    # 1 + y
    q = [F(0)] * (n + 1)
    for idx, c in enumerate(COEF):
        deg = n - idx     # c x^deg
        term = polymul(polypow(lin, deg), polypow(one, n - deg))
        for i, v in enumerate(term):
            q[i] += c * v
    nz = [v for v in q if v != 0]
    changes = sum(1 for x, y in zip(nz, nz[1:]) if sgn(x) != sgn(y))
    return changes


def cmp_U(L):
    """-1 if L < U, 0 if L = U, +1 if L > U; requires a < L < b or decides by the interval."""
    if L <= A_U:
        return -1
    if L >= B_U:
        return 1
    sL, sa, sb = sgn(peval(L)), sgn(peval(A_U)), sgn(peval(B_U))
    if sL == 0:
        return 0
    return 1 if sL == sb else -1     # unique simple root in (a, b), sa = -sb


# ------------------------------------------------------------ exact packing check
def load_exact(path):
    raw = open(path, 'rb').read()
    d = json.loads(raw)
    L = F(d['L'])
    rows = [(F(s['x']), F(s['y']), F(s['cos']), F(s['sin'])) for s in d['squares']]
    return raw, L, rows


def half_width(c, s, n):
    return (abs(c * n[0] + s * n[1]) + abs(-s * n[0] + c * n[1])) / 2


def check_packing(L, rows):
    res = {'n': len(rows), 'unit_frames': True, 'contained': True, 'overlaps': [], 'min_wall_float': None, 'min_pair_margin_float': None}
    if len(rows) != 17:
        res['n_ok'] = False
    minwall = None
    for i, (x, y, c, s) in enumerate(rows):
        if c * c + s * s != 1:
            res['unit_frames'] = False
        for a in (F(-1, 2), F(1, 2)):
            for b in (F(-1, 2), F(1, 2)):
                vx, vy = x + a * c - b * s, y + a * s + b * c
                w = min(vx, vy, L - vx, L - vy)
                minwall = w if minwall is None or w < minwall else minwall
    res['contained'] = minwall >= 0
    res['min_wall_float'] = float(minwall)
    minmargin = None
    for i in range(17):
        xi, yi, ci, si = rows[i]
        for j in range(i + 1, 17):
            xj, yj, cj, sj = rows[j]
            dx, dy = xi - xj, yi - yj
            if dx * dx + dy * dy >= 2:
                continue
            best = None
            for n in ((ci, si), (-si, ci), (cj, sj), (-sj, cj)):
                m = abs(dx * n[0] + dy * n[1]) - half_width(ci, si, n) - half_width(cj, sj, n)
                best = m if best is None or m > best else best
            if best < 0:
                res['overlaps'].append([i, j])
            minmargin = best if minmargin is None or best < minmargin else minmargin
    res['min_pair_margin_float'] = float(minmargin) if minmargin is not None else None
    res['feasible'] = res['unit_frames'] and res['contained'] and not res['overlaps'] and len(rows) == 17
    return res


def classify(rows):
    exc, und, widths, ms = [], [], [], []
    for i, (x, y, c, s) in enumerate(rows):
        m = min(abs(c), abs(s))
        ms.append(m)
        widths.append(abs(c) + abs(s))
        if m >= SIN64_HI:
            exc.append(i)
        elif m <= SIN64_LO:
            pass
        else:
            und.append(i)
    edges = []
    for i in range(17):
        for j in range(i + 1, 17):
            dx, dy = rows[i][0] - rows[j][0], rows[i][1] - rows[j][1]
            if dx * dx + dy * dy < F(5, 4):
                edges.append([i, j])
    par = list(range(17))

    def f(a):
        while par[a] != a:
            a = par[a]
        return a
    for i, j in edges:
        par[f(i)] = f(j)
    comps = {}
    for i in range(17):
        comps.setdefault(f(i), []).append(i)
    comps = sorted(sorted(v) for v in comps.values())
    ms_sorted = sorted(ms, reverse=True)
    w_sorted = sorted(widths, reverse=True)
    return {'k': len(exc), 'undecided': und, 'exceptional': exc, 'edges': edges, 'n_edges': len(edges), 'components': comps,
            'n_widths_gt_21_20': sum(1 for w in widths if w > F(21, 20)),
            'n_widths_gt_5479_5000': sum(1 for w in widths if w > F(5479, 5000)),
            'some_width_gt_2289_2000': w_sorted[0] > F(2289, 2000),
            'n_tilts_gt_9deg_by_m_gt_0.15708': sum(1 for m in ms if m > F(15708, 100000)),
            'second_tilt_gt_5.79deg_by_m_gt_0.10106': ms_sorted[1] > F(10106, 100000),
            'max_tilt_deg_float': math.degrees(math.asin(float(ms_sorted[0])))}


def flags(L, cl):
    fl = {}
    fl['EXT461_ok'] = L > EXT461
    fl['F15_ok'] = cl['k'] >= 3
    fl['H16W105_ok'] = cl['n_widths_gt_21_20'] >= 3
    fl['CM9_ok'] = cl['some_width_gt_2289_2000'] and cl['n_tilts_gt_9deg_by_m_gt_0.15708'] >= 1
    fl['H16R3_ok'] = cl['n_widths_gt_5479_5000'] >= 2 and cl['second_tilt_gt_5.79deg_by_m_gt_0.10106']
    fl['C13T135_hypothesis_holds'] = cl['k'] == 4
    fl['SI20_hypothesis_holds'] = cl['k'] == 3
    fl['any_flag'] = not (fl['EXT461_ok'] and fl['F15_ok'] and fl['H16W105_ok'] and fl['CM9_ok'] and fl['H16R3_ok']) \
        or fl['C13T135_hypothesis_holds'] or fl['SI20_hypothesis_holds']
    return fl


def fold(t):
    h = math.pi / 2
    return t - round(t / h) * h


def float_deviation(rows, rec_path):
    rec = json.load(open(rec_path, encoding='utf-8'))
    poses = rec['best']['expanded']
    dmax, amax = 0.0, 0.0
    for (x, y, c, s), (xf, yf, tf) in zip(rows, poses):
        dmax = max(dmax, abs(float(x) - float(xf)), abs(float(y) - float(yf)))
        amax = max(amax, abs(fold(math.atan2(float(s), float(c)) - float(tf))))
    return dmax, amax


# ------------------------------------------------------------ run
out = {'tool': 'pc_exact_admit_v1.py'}
nroots = roots_in_open_interval_descartes(A_U, B_U)
sa, sb = sgn(peval(A_U)), sgn(peval(B_U))
LRAW = F(4675599, 1000000)
out['U_reference'] = {'interval': [str(A_U), str(B_U)], 'descartes_sign_changes': nroots, 'sign_p_a': sa, 'sign_p_b': sb,
                      'cmp_4675599/1000000_vs_U': cmp_U(LRAW), 'cmp_V_vs_U': cmp_U(V)}
if not (nroots == 1 and sa == -sb):
    raise SystemExit('U reference: root in the interval not proved unique')

cases = []
succ = json.load(open(os.path.join(HERE, 'pc_success_list_v1.json'), encoding='utf-8'))
for stage, sid, efile, esha, Lclaim in succ:
    cases.append({'kind': 'claimed_success', 'stage': stage, 'id': sid, 'file': efile, 'sha256_claim': esha, 'L_claim': Lclaim,
                  'record': f'stages/{stage}/records/{sid}.json', 'expect': 'feasible'})
controls = [('C2-E1V-ENGINE', 'controls/c2/adm_e1v_engine/C2-E1V-ENGINE_config_raw_exact.json', 'feasible'),
            ('C2-E1V-AT-V', 'controls/c2/adm_e1v_at_V/C2-E1V-AT-V_config_raw_exact.json', 'feasible'),
            ('E1V input', 'inputs/e1_rational_at_V.json', 'feasible'),
            ('W input', 'inputs/WITNESS_SIMPLE.json', 'infeasible'),
            ('SAC17 minus', 'inputs/sac17_choice_minus.json', 'infeasible'),
            ('SAC17 plus', 'inputs/sac17_choice_plus.json', 'infeasible'),
            ('W forced raw', 'controls/c2/adm_W_forced/C2-W_config_raw_exact.json', 'not_admissible_at_V'),
            ('W forced dil', 'controls/c2/adm_W_forced/C2-W_config_dil_exact.json', 'not_admissible_at_V'),
            ('SAC17 minus forced raw', 'controls/c2/adm_sac17_minus_forced/C2-SAC17-minus_config_raw_exact.json', 'not_admissible_at_V'),
            ('SAC17 minus forced dil', 'controls/c2/adm_sac17_minus_forced/C2-SAC17-minus_config_dil_exact.json', 'not_admissible_at_V'),
            ('SAC17 plus forced raw', 'controls/c2/adm_sac17_plus_forced/C2-SAC17-plus_config_raw_exact.json', 'not_admissible_at_V'),
            ('SAC17 plus forced dil', 'controls/c2/adm_sac17_plus_forced/C2-SAC17-plus_config_dil_exact.json', 'not_admissible_at_V')]
for cid, f, exp in controls:
    cases.append({'kind': 'control', 'id': cid, 'file': f, 'expect': exp})

bad = []
results = []
Ls = []
for cs in cases:
    raw, L, rows = load_exact(p(cs['file']))
    r = {'id': cs['id'], 'kind': cs['kind'], 'file': cs['file'], 'sha256': sha(raw), 'L': str(L)}
    chk = check_packing(L, rows)
    r.update({k: chk[k] for k in ('feasible', 'unit_frames', 'contained', 'overlaps', 'min_wall_float', 'min_pair_margin_float')})
    r['L_le_V'] = L <= V
    r['cmp_U'] = cmp_U(L)
    r['admissible_at_side_le_V'] = chk['feasible'] and L <= V
    if chk['unit_frames']:
        cl = classify(rows)
        r['class'] = {k: cl[k] for k in ('k', 'undecided', 'exceptional', 'n_edges', 'components', 'n_widths_gt_21_20',
                                         'n_widths_gt_5479_5000', 'max_tilt_deg_float')}
        r['edges'] = cl['edges']
        r['flags'] = flags(L, cl)
    if cs['kind'] == 'claimed_success':
        if r['sha256'] != cs['sha256_claim']:
            bad.append(f"{cs['id']}: exact-file hash differs from decision")
        if F(cs['L_claim']) != L:
            bad.append(f"{cs['id']}: L differs from decision")
        if not r['admissible_at_side_le_V']:
            bad.append(f"{cs['id']}: NOT admissible at side <= V by own check")
        if r['cmp_U'] != 1:
            bad.append(f"{cs['id']}: L not > U (would be S3 territory)")
        if r['flags']['any_flag'] or r['class']['undecided']:
            bad.append(f"{cs['id']}: scope flag or undecided tilt")
        dev = float_deviation(rows, p(cs['record']))
        r['max_centre_dev_float'], r['max_angle_dev_float'] = dev
        if dev[0] > 1e-6 or dev[1] > 1e-6:
            bad.append(f"{cs['id']}: exact file far from its engine record")
        dec = json.load(open(p(f"stages/{cs['stage']}/admission/{cs['id']}_sn_decision.json"), encoding='utf-8'))
        ce = dec['classification_exact']
        if (ce['k'], ce['exceptional'], ce['short_neighbour_edges'], ce['components']) != (r['class']['k'], r['class']['exceptional'], r['edges'], r['class']['components']):
            bad.append(f"{cs['id']}: stored exact classification differs from own")
        Ls.append(L)
    else:
        ok = {'feasible': r['admissible_at_side_le_V'], 'infeasible': not r['feasible'],
              'not_admissible_at_V': not r['admissible_at_side_le_V']}[cs['expect']]
        r['control_as_expected'] = ok
        if not ok:
            bad.append(f"control {cs['id']} not as expected")
    results.append(r)

succ_res = [r for r in results if r['kind'] == 'claimed_success']
graphs = {json.dumps([r['class']['k'], r['edges']]) for r in succ_res}
e1v = next(r for r in results if r['id'] == 'E1V input')
summary = {'n_claimed_success_checked': len(succ_res), 'all_admissible_le_V': all(r['admissible_at_side_le_V'] for r in succ_res),
           'all_L_gt_U': all(r['cmp_U'] == 1 for r in succ_res), 'min_L': str(min(Ls)), 'max_L': str(max(Ls)),
           'distinct_L': sorted({str(x) for x in Ls}),
           'n_raw_side_4675599e-6': sum(1 for x in Ls if x == LRAW),
           'distinct_k_graph_among_successes': len(graphs), 'k_graph_equals_E1V': graphs == {json.dumps([e1v['class']['k'], e1v['edges']])},
           'k_values': sorted({r['class']['k'] for r in succ_res}), 'n_edges': sorted({r['class']['n_edges'] for r in succ_res}),
           'n_components': sorted({len(r['class']['components']) for r in succ_res}),
           'min_pair_margin_float_over_successes': min(r['min_pair_margin_float'] for r in succ_res),
           'min_wall_float_over_successes': min(r['min_wall_float'] for r in succ_res),
           'max_centre_dev_float': max(r['max_centre_dev_float'] for r in succ_res),
           'max_angle_dev_float': max(r['max_angle_dev_float'] for r in succ_res),
           'controls': {r['id']: {'feasible': r['feasible'], 'L': r['L'], 'overlaps': r['overlaps'], 'as_expected': r['control_as_expected']}
                        for r in results if r['kind'] == 'control'}}
out['summary'] = summary
out['problems'] = bad
out['PASS'] = not bad
out['results'] = results
with open(os.path.join(HERE, 'pc_exact_admit_v1.json'), 'w', encoding='utf-8', newline='\n') as f:
    json.dump(out, f, indent=1)
    f.write('\n')
print(json.dumps({'PASS': out['PASS'], 'problems': bad[:20], 'U_reference': out['U_reference'], 'summary': summary}, indent=1))
sys.exit(0 if not bad else 1)
