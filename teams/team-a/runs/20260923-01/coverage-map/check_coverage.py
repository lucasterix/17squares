"""check_coverage.py -- validates coverage.json (internal consistency, unions,
complement partition, E1 in the complement, auxiliary lemmas).

Worker coverage-map, Team A run 20260923-01 wave 2. Own code; imports only
cm_kernel.py (this directory). Exact Fraction arithmetic for every assertion
labelled RIGOROUS; the random-profile tests (labelled COMPUTED) are
consistency checks of the table encoding, not proofs about packings.

Replay (from the worktree root):
  PYTHONDONTWRITEBYTECODE=1 /opt/homebrew/bin/python3 \
      teams/team-a/runs/20260923-01/coverage-map/check_coverage.py
Expected last line: COVERAGE CHECK: ALL PASS
"""
import hashlib
import json
import os
import random
import re
import sys
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from cm_kernel import (trig, deg_bounds_of_rad, sqrt_bounds, fold_tan, w_of_dir,  # noqa: E402
                       f_ta1, V, GAMMA, D_TA1)

ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..', '..'))
J = json.load(open(os.path.join(HERE, 'coverage.json')))
NPASS = 0


def ok(name, cond, detail=''):
    global NPASS
    if not cond:
        print('FAIL:', name, detail)
        print('COVERAGE CHECK: FAIL')
        sys.exit(1)
    NPASS += 1
    print('ok  ', name, detail)


def sha(path):
    return hashlib.sha256(open(path, 'rb').read()).hexdigest()


# ---------------------------------------------------------------- 0. inputs
RP_TEX = os.path.join(ROOT, 'research/master/reflected-probes-20260922/CHORD_CORE_THEOREM.tex')
MP_TEX = os.path.join(ROOT, 'research/master/adjacent-chord-budgets-20260922/ADJACENT_CHORD_THEOREM.tex')
ok('RP tex hash = audited blob (0bb38b66...266c02, RP4_AUDIT_VERDICT)',
   sha(RP_TEX) == '0bb38b66d42f28b9d2129b76dd46820f8cd141c38849f674a14bc0bca3266c02')
ok('MP tex hash = audited blob (764eca27...0b6, mp-audit-analytic)',
   sha(MP_TEX) == '764eca2705d364bd1bb87f8f491e53d93ac004339a80653a46d67b07e00d60b6')
INPUT_SHA = {
    'inputs/e1_rational_at_V.49d4f23.json': '80517f416215e07ae4202a28d53c9fdbb0f3e6d27ebf00de9d059d82ddbddc70',
    'inputs/e1v_certificate.49d4f23.json': 'e6198777246fc43de9e1fbb1d89cb5536de7e23279a77eb88545ec89e81ee6bb',
    'inputs/witness_E1class_L465.8a8f82d.json': '2d3b734a06dbc5d2e9239e03fa686f134bc01fe7bbf5f61777dce7157ce22415',
    'inputs/robust_witness_E1tilts_L465.8a8f82d.json': '15b95094f5d1b3f10a6461b4e3091f820a5c1dc706a52a72b60132b37e4a6dd6',
}
for p, h in INPUT_SHA.items():
    ok('input hash ' + p, sha(os.path.join(HERE, p)) == h)
E1_PATH = os.path.join(ROOT, 'archive/legacy_workspace/candidate_data.json')
ok('E1 data hash', sha(E1_PATH) == '3928c7e56f612e1aa44228ba4c20013e3cc2d9d84ba4b8ef60407cbff7496f53')

# ---------------------------------------------------------------- 1. transcription of rows
RULES = {r['id']: r for r in J['count_rules']}


def delta_str(unit, val):
    return (unit, str(Fr(val)))


tex = open(RP_TEX).read()
crow = re.findall(r'^\s*(C\d+)\s*&\s*([^&]+?)\s*&\s*([\d.]+)\s*&\s*([\d.]+)\s*&\s*[\d.]+\s*(?:\\\\)?\s*$', tex, re.M)
frow = re.findall(r'^\s*(F\d+)\s*&\s*([^&]+?)\s*&\s*([\d.]+)\s*&\s*([\d.]+)\s*&\s*[\d.]+\s*&\s*[\d.]+\s*\\\\', tex, re.M)
ok('parsed 12 C rows and 13 F rows from the RP tex', len(crow) == 12 and len(frow) == 13, f'{len(crow)} {len(frow)}')


def tex_delta(s):
    s = s.strip()
    if 'rad' in s:
        return ('rad', str(Fr(s.split('\\')[0])))
    return ('deg', str(Fr(s)))


for pref, rows, m in (('RP3-', crow, 3), ('RP4-', frow, 4), ('O1-', crow, 4)):
    for name, d, b, _h in rows:
        r = RULES[pref + name]
        ok(f'transcription {pref}{name}',
           (r['m'], delta_str(r['delta']['unit'], r['delta']['value']), Fr(r['beta_deg'])) == (m, tex_delta(d), Fr(b)))
mtex = open(MP_TEX).read()
mrow = re.findall(r'^(MP\d[ab])\s*&\s*\$([^$]+)\$\s*(rad)?\s*&\s*\$([\d.]+)\^\\circ\$\s*&\s*(six|seven)', mtex, re.M)
ok('parsed 4 MP rows', len(mrow) == 4)
for name, d, rad, b, cnt in mrow:
    r = RULES[name]
    dd = ('rad', str(Fr(d))) if rad else ('deg', str(Fr(d.replace('^\\circ', ''))))
    m = 5 if cnt == 'six' else 6
    ok('transcription ' + name, (r['m'], delta_str(r['delta']['unit'], r['delta']['value']), Fr(r['beta_deg']))
       == (m, dd, Fr(b)))

# ---------------------------------------------------------------- 2. band tables (exact logic)
RAD64_DEG = deg_bounds_of_rad(Fr(1, 64))


_DINT = {}


def dint(d):
    key = (d['unit'], d['value'])
    if key not in _DINT:
        if d['unit'] == 'deg':
            v = Fr(d['value'])
            _DINT[key] = (v, v)
        else:
            _DINT[key] = deg_bounds_of_rad(Fr(d['value']))
    return _DINT[key]


LEVEL_ORDER = ['L0', 'L1', 'L2']


def rules_of(level):
    idx = LEVEL_ORDER.index(level)
    return [r for r in J['count_rules'] if LEVEL_ORDER.index(r['level']) <= idx]


for lv in LEVEL_ORDER:
    ok(f'{lv}: rule list = accumulated levels', set(J['derived'][lv]['rules']) == {r['id'] for r in rules_of(lv)})
ok('levels nested L0 <= L1 <= L2', set(J['derived']['L0']['rules']) <= set(J['derived']['L1']['rules'])
   <= set(J['derived']['L2']['rules']))


def implies(b, a):
    """b = (delta_b, c_b) implies a = (delta_a, c_a) for requirements n(delta) >= c."""
    (db, cb), (da, ca) = b, a
    return cb >= ca and (db == da or dint(db)[0] >= dint(da)[1])


for lv in LEVEL_ORDER:
    rs = rules_of(lv)
    bands = J['derived'][lv]['bands']
    betas = sorted({Fr(r['beta_deg']) for r in rs} | {Fr(0), Fr(45)})
    ok(f'{lv}: band breakpoints = beta values', [(Fr(b['theta_max_open_lo']), Fr(b['theta_max_hi'])) for b in bands]
       == list(zip(betas, betas[1:])))
    for b in bands:
        hi = Fr(b['theta_max_hi'])
        full = [(r['delta'], r['m'] + 1) for r in rs if Fr(r['beta_deg']) >= hi]
        impossible = any(d['unit'] == 'deg' and Fr(d['value']) >= 45 for d, c in full)
        assert impossible == b['excluded_entirely'], (lv, b)
        if impossible:
            continue
        kept = [(q['n_of'], q['at_least']) for q in b['requirements']]
        assert all(k in full for k in kept), (lv, b)
        assert all(any(implies(k, f) for k in kept) for f in full), (lv, b)
    ok(f'{lv}: every band table is exactly equivalent to its applicable rules (RIGOROUS logic)', True,
       f'{len(bands)} bands')

# ---------------------------------------------------------------- 3. random profiles (COMPUTED)
VALUES = sorted({Fr(x) for x in ['0', '0.3', '0.5', '0.7', '0.95', '1.5', '2', '2.5', '3', '3.5', '3.9', '4', '4.05',
                                   '4.1', '4.2', '4.3', '4.4', '4.45', '4.5', '4.6', '4.7', '4.75', '4.8', '4.85', '4.9',
                                   '5', '5.1', '5.25', '5.3', '6', '7', '7.45', '7.451', '7.46', '7.5', '7.6', '7.73',
                                   '7.76', '7.8', '7.82', '7.85', '7.97', '7.99', '8.01', '8.03', '8.04', '8.08',
                                   '8.12', '8.14', '8.16', '8.17', '8.2', '8.21', '8.23', '8.24', '8.27', '8.28',
                                   '8.285', '8.3', '10', '18.2', '30', '45']})
for v in VALUES:
    assert not (RAD64_DEG[0] <= v <= RAD64_DEG[1])


_BETA = {r['id']: Fr(r['beta_deg']) for r in J['count_rules']}


def le_delta(t, d):
    lo, hi = dint(d)
    if t <= lo:
        return True
    if t > hi:
        return False
    raise ValueError('tie with irrational threshold')


def raw_excluded(tau, rs):
    for r in rs:
        if tau[0] <= _BETA[r['id']] and le_delta(tau[r['m']] if r['m'] < 17 else Fr(0), r['delta']):
            return r['id']
    return None


def band_excluded(tau, lv):
    for b in J['derived'][lv]['bands']:
        if Fr(b['theta_max_open_lo']) < tau[0] <= Fr(b['theta_max_hi']):
            if b['excluded_entirely']:
                return True
            for q in b['requirements']:
                n = sum(1 for t in tau if not le_delta(t, q['n_of']))
                if n < q['at_least']:
                    return True
            return False
    raise AssertionError('no band')


def k_of(tau):
    return sum(1 for t in tau if t > RAD64_DEG[1])


def count_regime(tau, lv):
    """regime of a count-rule survivor (FC1-5tuple / SC1 / FRAME etc. act on top)."""
    k = k_of(tau)
    if k <= 1:
        return None
    if k == 2:
        return 'R-A'
    if k == 3:
        return 'R-B'
    if k == 4:
        return 'R-C'
    return 'R-D' if tau[0] <= Fr('8.28') else 'R-E'


rng = random.Random(20260923)
counts = {lv: [0, 0] for lv in LEVEL_ORDER}
reg_seen = {}
for trial in range(24000):
    style = trial % 3
    if style == 0:
        tau = [rng.choice(VALUES) for _ in range(17)]
    elif style == 1:
        k = rng.randint(0, 17)
        hi_vals = [v for v in VALUES if v > Fr('0.9')]
        tau = [rng.choice(hi_vals) for _ in range(k)] + [rng.choice(VALUES[:4]) for _ in range(17 - k)]
    else:
        top = rng.choice([v for v in VALUES if v >= Fr('7.45')])
        tau = [top] + [rng.choice([v for v in VALUES if v <= top]) for _ in range(16)]
    tau.sort(reverse=True)
    prev = False
    for lv in LEVEL_ORDER:
        rx = raw_excluded(tau, rules_of(lv)) is not None
        bx = band_excluded(tau, lv)
        assert rx == bx, (lv, tau)
        assert not (prev and not rx), ('monotonicity', lv, tau)
        prev = rx
        counts[lv][rx] += 1
        if not rx:
            reg = count_regime(tau, lv)
            assert reg is not None, ('survivor with k <= 1', tau)
            # regime-specific consequences recorded in coverage.json
            if lv in ('L1', 'L2') and reg in ('R-A', 'R-B', 'R-C'):
                assert tau[0] > Fr('8.28'), (lv, tau)
            if lv == 'L0' and reg == 'R-B':
                assert tau[0] > Fr('8.03'), tau
            reg_seen.setdefault(lv, set()).add(reg)
ok('24000 random profiles: band tables agree with raw rules at L0/L1/L2 and exclusion is monotone (COMPUTED)', True,
   str({lv: tuple(c) for lv, c in counts.items()}))
ok('every count-rule survivor lies in exactly one of R-A..R-E; k <= 4 needs theta_max > 8.28 at L1/L2 (COMPUTED)',
   all(len(s) >= 4 for s in reg_seen.values()), str({k: sorted(v) for k, v in reg_seen.items()}))

# per-k thresholds, independent construction: k squares at theta, the rest at 0.7 deg (maximises every n(delta)
# for fixed k and theta_max, since the only deltas below 1/64 rad are 0 and 0.5 deg)
for lv in LEVEL_ORDER:
    rs = rules_of(lv)
    Tk = J['derived'][lv]['min_theta_max_open_by_k_count_rules_only']
    for k in range(2, 18):
        T = Fr(Tk[str(k)])
        for b in J['derived'][lv]['bands']:
            lo, hi = Fr(b['theta_max_open_lo']), Fr(b['theta_max_hi'])
            for th in (hi, (lo + hi) / 2):
                tau = sorted([th] * k + [Fr('0.7')] * (17 - k), reverse=True)
                surv = raw_excluded(tau, rs) is None
                assert surv == (lo >= T), (lv, k, th, T)
    ok(f'{lv}: per-k minimal theta_max thresholds reproduced by canonical profiles', True,
       ' '.join(f'k{k}>{float(Fr(Tk[str(k)])):.4g}' for k in (2, 3, 4, 5, 6, 7)))

# ---------------------------------------------------------------- 4. auxiliary RIGOROUS facts


def W(d):
    return trig(('deg', Fr(d)))['w']


aux = J['aux_numbers']
bl, bh = Fr(aux['beta_FC1_deg']['excluded_at']), Fr(aux['beta_FC1_deg']['not_excluded_at'])
ok('beta_FC1 bracket: 2+3/w > V at lo, < V at hi (RIGOROUS)', 2 + 3 / W(bl)[1] > V and 2 + 3 / W(bh)[0] < V,
   f'({float(bl):.6f}, {float(bh):.6f}) deg')
ok('FC1-uniform rule 7.45 lies below beta_FC1', Fr('7.45') <= bl)
for row in aux['FC1_companion']['rows']:
    T = row['theta_max_at_most_deg']
    bT = 1 / W(T)[1]
    t2, t3 = Fr(row['tau2_greater_than_deg']), Fr(row['tau3_greater_than_deg'])
    c2 = 1 / W(t2)[1] > (V - 2 - bT) / 2
    c3 = (t3 == 0) or (1 / W(t3)[1] > V - 2 - 2 * bT)
    assert c2 and c3, row
ok('FC1 companion table: tau_2, tau_3 lower bounds for survivors with tau_1 <= T (RIGOROUS)', True,
   f'{len(aux["FC1_companion"]["rows"])} rows')
wd = trig(('rad', Fr(1, 64)))['w']
sq2 = sqrt_bounds(2)
# FC1-5tuple implies M1: n(delta) <= 1 with delta = 0.9245 deg gives b-sum >= 1/sqrt2 + 2/w(delta) > V - 2
ok('FC1-5tuple contains M1 (at most one tilt > 0.9245 deg impossible) (RIGOROUS)',
   1 / sq2[1] + 2 / W('0.9245')[1] > V - 2 and Fr('0.9245') > RAD64_DEG[1])
# SC1 corollary thresholds
ok('F <= D forces tau_1 > 18.19 deg (RIGOROUS re-check of SC1 corollary)', 2 * f_ta1(W('18.19')[1]) > D_TA1)
ok('F <= D forces tau_2 > 2.41 deg (RIGOROUS; SC1 states 2.40)', f_ta1(W('2.41')[1]) + f_ta1(sq2[1]) > D_TA1)


# Lemma A: FC1-5tuple removes nothing from R-A = {k = 2, F <= D}.
def lemma_A(N=4000):
    """On F <= D (w1, w2 in [1, sqrt2]): 1/w1 + 1/w2 < V - 3. Then for k = 2,
    b(tau_3) + e(tau_16) + e(tau_17) <= b(t) + 2e(t) = w + 2/w <= 3 (t = tau_3, 1 <= w <= 2),
    so the minimum five-tuple cost is < V and FC1 excludes nothing."""
    a_top = sq2[1]
    grid = [Fr(1) + (a_top - 1) * i / N for i in range(N + 1)]
    worst = Fr(0)
    for a, a2 in zip(grid, grid[1:]):
        y = D_TA1 - f_ta1(a2)                   # f(w1) <= D - f(w2) <= y  (f decreasing, w2 <= a2)
        if y < f_ta1(a_top):                    # f(w1) >= f(sqrt2) >= f(a_top) > y: empty
            continue
        if y >= 1:
            w1lo = Fr(1)
        else:
            disc = 1 - 4 * GAMMA * (y - GAMMA)
            w1lo = (1 + sqrt_bounds(disc)[0]) / (2 * GAMMA)   # larger root, lower bound
            assert f_ta1(w1lo) >= y - Fr(1, 10 ** 30)
        bound = 1 / w1lo + 1 / a
        worst = max(worst, bound)
    return worst


wA = lemma_A()
ok('Lemma A: max(1/w1 + 1/w2) on F <= D < V - 3 = 1.6756, so FC1 cuts nothing of R-A (RIGOROUS)',
   wA < V - 3, f'bound {float(wA):.5f}')
# FRAME inside R-E; HALFVOID inside FRAME
h = Fr(49, 80)
ok('FRAME: (V - 2*49/80)^2 < 12, so >= 6 squares meet the frame, each with fold > 37.7 deg (RIGOROUS)',
   (V - 2 * h) ** 2 < 12 and trig(('deg', Fr('37.7')))['sin'][1] < h)
h0 = V * (V * V - 17) / 34
ok('HALFVOID inside FRAME: h0 = V(V^2-17)/34 > 49/80 (RIGOROUS)', h0 > h, f'h0 = {float(h0):.5f}')

# ---------------------------------------------------------------- 5. E1 and actual packings in the complement
TAN = {}


def tan_iv(d):
    key = (d['unit'], d['value'])
    if key not in TAN:
        if d['unit'] == 'deg' and Fr(d['value']) == 0:
            TAN[key] = (Fr(0), Fr(0))
        elif d['unit'] == 'deg' and Fr(d['value']) == 45:
            TAN[key] = (Fr(1), Fr(1))
        else:
            TAN[key] = trig((d['unit'], Fr(d['value'])))['tan']
    return TAN[key]


def tilt_le(tanf, d):
    lo, hi = tan_iv(d)
    if lo == hi:
        return tanf <= lo
    if tanf < lo:
        return True
    if tanf > hi:
        return False
    raise ValueError('undecided')


def load_packing(name):
    if name == 'E1':
        d = json.load(open(E1_PATH))
        L = Fr(d['L'])
        sq = [(Fr(s['x']), Fr(s['y']), Fr(s['cos']), Fr(s['sin'])) for s in d['squares']]
    elif name == 'E1R':
        d = json.load(open(os.path.join(HERE, 'inputs/e1_rational_at_V.49d4f23.json')))
        L = Fr(d['L'])
        sq = [(Fr(s['x']), Fr(s['y']), Fr(s['cos']), Fr(s['sin'])) for s in d['squares']]
    elif name == 'E1V':
        d = json.load(open(os.path.join(HERE, 'inputs/e1v_certificate.49d4f23.json')))
        L = Fr(d['V'])
        sq = []
        for s in d['squares_E1V']:
            t = Fr(s['half_angle_tangent'])
            sq.append((Fr(s['cx']), Fr(s['cy']), (1 - t * t) / (1 + t * t), 2 * t / (1 + t * t)))
    else:
        fn = {'W*': 'inputs/witness_E1class_L465.8a8f82d.json',
              "W'": 'inputs/robust_witness_E1tilts_L465.8a8f82d.json'}[name]
        d = json.load(open(os.path.join(HERE, fn)))
        L = Fr(d['L'])
        sq = [(Fr(s['x']), Fr(s['y']), Fr(s['cos']), Fr(s['sin'])) for s in d['squares']]
    assert len(sq) == 17
    return L, sq


def predicates(L, sq, actual):
    """Evaluate every exclusion predicate of coverage.json on a configuration. Returns dict id -> bool
    (True = the configuration lies in that excluded set)."""
    tans = sorted((fold_tan(c, s) for (_x, _y, c, s) in sq), reverse=True)
    res = {}
    for r in J['count_rules']:
        idx = r['m']
        second = tans[idx] if idx < 17 else Fr(0)
        res[r['id']] = tilt_le(tans[0], {'unit': 'deg', 'value': r['beta_deg']}) and tilt_le(second, r['delta'])
    # FC1-5tuple: exhibit the tuple (three largest tilts inside, two smallest at the ends); its cost upper bound
    ws = sorted((w_of_dir(c, s) for (_x, _y, c, s) in sq), key=lambda iv: iv[0], reverse=True)
    cost_hi = sum(1 / w[0] for w in ws[:3]) + sum((w[1] + 1 / w[0]) / 2 for w in ws[-2:])
    res['FC1-5tuple'] = not (cost_hi <= L)
    res['L1-bound'] = L < Fr(73, 16)
    k = sum(1 for t in tans if not tilt_le(t, {'unit': 'rad', 'value': '1/64'}))
    if k <= 2:
        raise ValueError('fifteen-core configuration: SC1 needs F; not expected here')
    res['SC1'] = False            # SC1 applies only inside the fifteen-core class (k <= 2)
    res['H15-closure'] = k <= 2
    # FRAME: a square not inside [h, L-h]^2 with sin(fold) < 49/80 violates its hypothesis
    viol = False
    for (x, y, c, s) in sq:
        wl, _ = w_of_dir(c, s)
        _, rh = sqrt_bounds(c * c + s * s)
        rl, _ = sqrt_bounds(c * c + s * s)
        sinf_hi = min(abs(c), abs(s)) / rl
        outside = (x - wl / 2 < h) or (x + wl / 2 > L - h) or (y - wl / 2 < h) or (y + wl / 2 > L - h)
        if outside and sinf_hi < h:
            viol = True
    res['FRAME'] = not viol
    if res['FRAME']:
        raise ValueError('FRAME hypothesis not refuted; HALFVOID would need its own evaluation')
    res['HALFVOID'] = False       # HALFVOID's domain lies inside FRAME's (checked above)
    # VOIDBUDGET: k_w = 0 if each wall strip (width 0.6686) meets a square with sin(fold) < 0.6686
    hs = Fr(3343, 5000)
    walls = 0
    for side in range(4):
        found = False
        for (x, y, c, s) in sq:
            wl, _ = w_of_dir(c, s)
            rl, _ = sqrt_bounds(c * c + s * s)
            sinf_hi = min(abs(c), abs(s)) / rl
            coord = (x, L - x, y, L - y)[side]
            if coord - wl / 2 < hs and sinf_hi < hs:
                found = True
        walls += 0 if found else 1
    res['VOIDBUDGET_kw'] = walls
    # DTLCOMMON: all folds within 2*eps <= 0.275 deg of each other is necessary
    # tan(tau_1 - tau_17) = (t1 - t17)/(1 + t1 t17), exact; compare with an upper bound of tan(0.275 deg)
    spread_tan = (tans[0] - tans[-1]) / (1 + tans[0] * tans[-1])
    if not spread_tan > trig(('deg', Fr('0.275')))['tan'][1]:
        raise ValueError('DTLCOMMON spread test undecided')
    res['DTLCOMMON'] = False      # fold spread tau_1 - tau_17 > 0.275 deg >= 2 eps
    return k, tans, res


for name in ('E1', 'E1R', 'E1V'):
    L, sq = load_packing(name)
    k, tans, res = predicates(L, sq, True)
    hits = [key for key, v in res.items() if v and key != 'VOIDBUDGET_kw']
    ok(f'{name}: lies in NO excluded set of any level (count rules, FC1-5tuple, L1, SC1, H15, FRAME, HALFVOID, '
       f'DTLCOMMON) (RIGOROUS)', not hits, f'k={k}, L~{float(L):.6f}, hits={hits}')
    ok(f'{name}: VOIDBUDGET k_w = 0; with at most 8 clean triangles (xaudit-b-struct, imported) the budget is '
       f'8*max(v0,v_e) < V^2-17', res['VOIDBUDGET_kw'] == 0 and 8 * max(Fr(87831, 819400), Fr(23782, 102425))
       < V * V - 17)
    tau1_gt = tilt_le(tans[0], {'unit': 'deg', 'value': '8.28'}) is False
    ok(f'{name}: regime R-E (k >= 5 and tau_1 > 8.28 deg)', k >= 5 and tau1_gt, f'k={k}')
    ok(f'{name}: tilt multiset = 10 x 0-ish, 1 x ~36.62, 6 x ~39.81 (tan fold)',
       sum(1 for t in tans if t > Fr(8, 10)) == 6 and sum(1 for t in tans if Fr(7, 10) < t < Fr(8, 10)) == 1
       and sum(1 for t in tans if t < Fr(1, 1000)) == 10)
    if name == 'E1':
        ok('E1: L = U < V and U > 73/16', Fr(73, 16) < L < V, f'V-U ~ {float(V - L):.3e}')

for name in ('W*', "W'"):
    L, sq = load_packing(name)
    k, tans, res = predicates(L, sq, False)
    ok(f'{name} (R_perp relaxation, not a packing): tilt vector in R-E (k={k}), L = 93/20',
       k >= 5 and tilt_le(tans[0], {'unit': 'deg', 'value': '8.28'}) is False and L == Fr(93, 20))

# ---------------------------------------------------------------- 6. relaxation witnesses in R-A / R-D
w_pair = Fr(41, 29)
ok('PAIR-WITNESS: F = 2 f(41/29) <= D and both tilts atan(20/21) > 18.19 deg (in R-A)',
   2 * f_ta1(w_pair) <= D_TA1 and Fr(20, 21) > trig(('deg', Fr('18.19')))['tan'][1])
wa, wb = Fr(8119, 5741), Fr(881, 841)
F_nc = f_ta1(wa) + f_ta1(wb)
ok('NCORE_r1: frames exact unit vectors, F = recorded 5013047454731318/2913916471095125 <= D (in R-A)',
   4059 ** 2 + 4060 ** 2 == 5741 ** 2 and 840 ** 2 + 41 ** 2 == 841 ** 2
   and F_nc == Fr(5013047454731318, 2913916471095125) and F_nc <= D_TA1)
tau_box = sorted([Fr('7.5')] * 12 + [Fr(0)] * 5, reverse=True)
ok('FC1 20-box witness tilt vector (12 x 7.5 deg): survives every L2 count rule and FC1 (in R-D)',
   raw_excluded(tau_box, rules_of('L2')) is None and 2 + 3 / W('7.5')[0] < V)

# ---------------------------------------------------------------- 7. JSON self-consistency of narrative
ids = [r['id'] for r in J['regimes']]
ok('regimes are R-A..R-E', ids == ['R-A', 'R-B', 'R-C', 'R-D', 'R-E'])
ok('E1 is placed in R-E in witnesses list', any(w['id'] == 'E1' and w['placement'] == 'R-E'
                                                for w in J['witnesses_and_no_gos']))
ok('frontier ranks 1..5 cover every regime', sorted((f['rank'], f['regime']) for f in J['frontier'])
   == list(enumerate(ids, 1)))
ok('closure scenario removes only R-A', J['fifteen_core_closure']['regime_removed'] == 'R-A only')
print(f'{NPASS} checks passed')
print('COVERAGE CHECK: ALL PASS')
