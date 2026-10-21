"""cmap2.py -- rule model of the exact coverage map v2 (worker coverage-map-v2).

Own code.  Reads the input data files listed in INPUTS (hash-pinned; the build and
check scripts verify that each equals its blob at the immutable commit), and builds
every exclusion result that acts on the sorted tilt profile as a DOWN-CLOSED set:

  profile  tau = (tau_1 >= ... >= tau_17), unsigned folded tilts in [0,45] deg.

  * ORTHANT rule with generator c (nonincreasing, 17 angles):
        excluded  <=>  tau_i <= c_i for every i            (closed, as in all sources)
    A count rule (m, delta, beta) is the generator (beta x m, delta x (17-m)).
  * FC1 rule:  excluded <=> b(tau_1)+b(tau_2)+b(tau_3) > V-2,  b = 1/(cos+sin)
    (the weaker form of FC1 thm:main used in coverage map v1; b decreasing).
  * BUDGET rule (area / weighted area):  excluded <=> sum_i lb(tau_i) > 16, where
    lb(t) = 1 for t <= 1/64 rad (a core of side >= s meets the band grid in exactly
    h^2, resp. weighted h^2) and otherwise the best certified lower bound of
    min_centre |Q_t n J^2| / h^2 (resp. weighted) over the certified closed pieces
    containing t (0 if none).  This set is NOT down-closed in general; its monotone
    weakening ENV (lb replaced by Mbar(t) = inf_{0<u<=t} lb(u)) is down-closed and
    contained in it.  Exclusion proofs below use ENV; survival witnesses are checked
    against the true rule.

A union of down-closed sets is down-closed, so: every profile with exactly k tilts
> 1/64 rad and tau_1 <= T is excluded as soon as the single maximal profile
Pmax(k,T) = (T x k, 1/64 rad x (17-k)) is excluded by the down-closed rules.
"""
import json
import hashlib
import os
from decimal import Decimal
from fractions import Fraction as Fr

from cm2_kernel import (V, GAMMA, S_CORE, H_BAND, R64, ZERO, D45, D, cmp, le, lt,
                        key, b_bounds, w_bounds, ell_lo, f_ta1, rad, Undecided)

HERE = os.path.dirname(os.path.abspath(__file__))
RUN = os.path.dirname(HERE)                      # teams/team-a/runs/20260923-01
ROOT = os.path.abspath(os.path.join(RUN, '..', '..', '..', '..'))
IMMUTABLE = '7bac6d4'

INPUTS = {
    # path relative to the repository root : role
    'teams/team-a/runs/20260923-01/coverage-map/coverage.json': 'v1 count rules (RP3/RP4/MP/O1/FF1 rows transcribed and checked by v1 from the tex files)',
    'teams/team-a/runs/20260923-01/coverage-map/inputs/e1_rational_at_V.49d4f23.json': 'Team B exact E1 packing at L = V (blob of 49d4f23)',
    'archive/legacy_workspace/candidate_data.json': 'legacy E1 at U (60-digit decimals)',
    'teams/team-a/runs/20260923-01/thirteen-core/c13_tables.json': 'C13 rows: T16, T15NU, NUFF1, NUFF1_RB, NURP (adversary re-certified all rows)',
    'teams/team-a/runs/20260923-01/thirteen-core/c13_map.json': 'C13 uniform-weight intervals (mu_cert) and by-products',
    'teams/team-a/runs/20260923-01/thirteen-core/area_cert_w.json': 'C13 edge-weight certificate (99 intervals, 7501/10000)',
    'teams/team-a/runs/20260923-01/xaudit-thirteen-core/xa_area_uniform.json': 'adversary re-certification of the 177 uniform intervals',
    'teams/team-a/runs/20260923-01/xaudit-thirteen-core/xa_area_edge.json': 'adversary re-certification of the 99 edge intervals',
    'teams/team-a/runs/20260923-01/xaudit-thirteen-core/xa_tables.json': 'adversary row-verification counts',
    'teams/team-a/runs/20260923-01/c14-hole-placement/bga_curve.json': 'BGA-CURVE 94 bins',
    'teams/team-a/runs/20260923-01/xaudit-c14-hole-placement/xa_curve.json': 'adversary re-certification of the 94 BGA bins',
    'teams/team-a/runs/20260923-01/c14-hole-placement/bga_consequences.json': 'BGA-COUNT tau_n list, BGA-C14 table',
    'teams/team-a/runs/20260923-01/fourteen-core/c14_map.json': 'C14-MAP rows (T16, T15) with their s-prime',
    'teams/team-a/runs/20260923-01/fourteen-core/sixteen_inset_cert.json': 'M1+ certificate parameters',
}


def sha256_file(rel):
    with open(os.path.join(ROOT, rel), 'rb') as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def load(rel):
    with open(os.path.join(ROOT, rel)) as fh:
        return json.load(fh)


def ang(x):
    """angle from the various string forms used by the sources (degrees unless 1/64 rad)."""
    if isinstance(x, tuple):
        return x
    if x in ('delta', '1/64 rad', 'R64'):
        return R64
    if isinstance(x, (int, Fr)):
        return D(Fr(x))
    x = str(x).strip()
    if '/' in x:
        return D(Fr(x))
    return D(Fr(Decimal(x)))


def angstr(a):
    if a == R64:
        return '1/64 rad'
    v = Fr(a[1])
    if v.denominator == 1:
        return str(v.numerator)
    d = Decimal(v.numerator) / Decimal(v.denominator)
    if Fr(d) == v:
        return str(d)
    return str(v)


# ------------------------------------------------------------------ rules
class Orthant:
    kind = 'orthant'

    def __init__(self, rid, level, gen, source, status, deps, group=None):
        assert len(gen) == 17
        gen = [ang(g) for g in gen]
        # On sorted profiles {tau_i <= c_i for all i} = {tau_i <= min_{j<=i} c_j for all i}:
        # normalise to prefix minima (records whether a row needed it).
        self.normalised = False
        for i in range(1, 17):
            if lt(gen[i - 1], gen[i]):
                gen[i] = gen[i - 1]
                self.normalised = True
        self.id, self.level, self.gen = rid, level, gen
        self.source, self.status, self.deps = source, status, deps
        self.group = group or rid

    def excl(self, p):
        return all(le(p[i], self.gen[i]) for i in range(17))

    excl_env = excl

    def as_json(self):
        # compress runs
        runs, cur, n = [], None, 0
        for g in self.gen:
            s = angstr(g)
            if s == cur:
                n += 1
            else:
                if cur is not None:
                    runs.append([cur, n])
                cur, n = s, 1
        runs.append([cur, n])
        return {'id': self.id, 'kind': 'orthant', 'level': self.level, 'group': self.group,
                'generator_runs': runs}


def count_rule(rid, level, m, delta, beta, source, status, deps, group=None):
    gen = [ang(beta)] * m + [ang(delta)] * (17 - m)
    r = Orthant(rid, level, gen, source, status, deps, group)
    r.m, r.delta, r.beta = m, ang(delta), ang(beta)
    return r


class FC1Rule:
    kind = 'fc1'

    def __init__(self):
        self.id, self.level, self.group = 'FC1-bsum', 'A0', 'FC1-bsum'
        self.source = 'FIVE_CHAIN.tex thm:main (weaker 3-term form, as in coverage map v1)'
        self.status, self.deps = 'inherited-audited', []

    def excl(self, p):
        lo = sum(b_bounds(p[i])[0] for i in range(3))
        hi = sum(b_bounds(p[i])[1] for i in range(3))
        if lo > V - 2:
            return True
        if hi <= V - 2:
            return False
        raise Undecided(('FC1', [angstr(x) for x in p[:3]]))

    excl_env = excl

    def as_json(self):
        return {'id': self.id, 'kind': 'fc1', 'level': self.level,
                'excluded': 'b(tau_1)+b(tau_2)+b(tau_3) > V-2, b = 1/(cos t + sin t)'}


class Budget:
    kind = 'budget'

    def __init__(self, rid, level, pieces, source, status, deps, group=None):
        """pieces: list of (lo_angle, hi_angle, value Fraction), closed pieces."""
        self.id, self.level, self.source, self.status, self.deps = rid, level, source, status, deps
        self.group = group or rid
        self.pieces = [(ang(a), ang(b), Fr(v)) for a, b, v in pieces]
        for a, b, v in self.pieces:
            assert le(a, b) and 0 <= v <= 1
        pts = [R64, D45]
        for a, b, v in self.pieces:
            for x in (a, b):
                if lt(R64, x) and le(x, D45):
                    pts.append(x)
        pts.sort(key=key)
        uniq = []
        for x in pts:
            if uniq and cmp(uniq[-1], x) == 0:
                continue
            if uniq:
                assert cmp(uniq[-1], x) < 0
            uniq.append(x)
        self.bp = uniq
        segs = []
        for l, r in zip(uniq, uniq[1:]):
            v = Fr(0)
            for a, b, val in self.pieces:
                if le(a, l) and le(r, b):
                    v = max(v, val)
            segs.append((l, r, v))
        self.segs = segs
        self._lbc, self._mbc = {}, {}

    def lb(self, t):
        c = self._lbc.get(t)
        if c is None:
            c = self._lbc[t] = self._lb(t)
        return c

    def mbar(self, t):
        c = self._mbc.get(t)
        if c is None:
            c = self._mbc[t] = self._mbar(t)
        return c

    def _lb(self, t):
        if le(t, R64):
            return Fr(1)
        v = Fr(0)
        for a, b, val in self.pieces:
            if le(a, t) and le(t, b):
                v = max(v, val)
        return v

    def _mbar(self, t):
        if le(t, R64):
            return Fr(1)
        v = Fr(1)
        for l, r, val in self.segs:
            if lt(l, t):
                v = min(v, val)
        return v

    def total(self, p):
        return sum(self.lb(x) for x in p)

    def excl(self, p):
        return self.total(p) > 16

    def excl_env(self, p):
        return sum(self.mbar(x) for x in p) > 16

    def as_json(self):
        return {'id': self.id, 'kind': 'budget', 'level': self.level, 'group': self.group,
                'n_pieces': len(self.pieces),
                'excluded': 'sum_i lb(tau_i) > 16 (lb = 1 for tau <= 1/64 rad)',
                'mbar_steps': [[angstr(l), angstr(r), str(v)] for l, r, v in self.segs]}


# ------------------------------------------------------------------ loading
ST_INH = 'inherited-audited'
ST_A = 'Team-A candidate; non-author adversary SOUND; not master-accepted'
ST_M = 'master theorem; Team-A-audited SOUND; not master-accepted'
ST_MP = 'master theorem; two Team-A wave-1 audits SOUND (mp-audit-analytic, mp-audit-replay); WORKER_RULES still lists MP6/MP7 as unaudited; not master-accepted'
ST_C = 'candidate; adversary SOUND; CONDITIONAL'


def thm52_T16_ok(tau, s_p, T):
    """Re-certify a T16 row from FOURTEEN Thm 5.2 (audited SOUND):
    V/5 < s' <= ell(tau), d'=V-4s', iota'=(1-s')/2, sigma'=1-d'*tau_hi (tau_hi >= sin tau: we
    use the upper radian bound), (H1) (1-d')/tau_hi > s'+d', (H2) sigma'>0, (H3) V-2s'-2iota'<3sigma';
    conclusion f(w_17) <= g; the row excludes t_17 <= T when f(w_hi(T)) > g (f decreasing).
    T = None encodes 'all tilts' (then need sqrt2 - gamma > g with an upper bound of sqrt2 replaced
    by a lower one: f(sqrt2) = sqrt2 - gamma)."""
    s_p = Fr(s_p)
    if not (V / 5 < s_p <= ell_lo(tau)):
        return False
    d_p = V - 4 * s_p
    iota = (1 - s_p) / 2
    tau_hi = rad(tau)[1]
    sigma = 1 - d_p * tau_hi
    if not ((1 - d_p) / tau_hi > s_p + d_p and sigma > 0 and V - 2 * s_p - 2 * iota < 3 * sigma):
        return False
    g = max(V - s_p - iota - 3 * sigma, V - 2 * s_p - 2 * iota - 2 * sigma)
    if T is None:
        sqrt2_lo = Fr(14142135623730950488, 10 ** 19)
        return sqrt2_lo - GAMMA > g
    wh = w_bounds(T)[1]
    return f_ta1(wh) > g


def thm54_T15_ok(tau, s_p, T):
    """Re-certify a T15 row from FOURTEEN Thm 5.4 (audited SOUND): fifteen squares with
    ell >= s' (tilt <= tau, s' <= ell(tau)), the other two of width <= W = w(T):
    f(W) > V-4s', 2f(W) > V-3s', f(W)+1/W > V-3s'  (f decreasing, so use W = w_hi(T))."""
    s_p = Fr(s_p)
    if not (V / 5 < s_p <= ell_lo(tau) and s_p <= S_CORE):
        return False
    W = w_bounds(T)[1]
    fW = f_ta1(W)
    return fW > V - 4 * s_p and 2 * fW > V - 3 * s_p and fW + 1 / W > V - 3 * s_p


def build_rules():
    rules = []
    notes = {}
    # ---------------- A0 inherited
    rules.append(count_rule('FC1-uniform', 'A0', 17, ZERO, D('7.45'), 'FIVE_CHAIN.tex (FC1): all tilts <= 7.45 deg (generator 7.45 x 17)', ST_INH, []))
    rules.append(FC1Rule())
    rules.append(count_rule('M1', 'A0', 1, R64, D45, 'claims.json M1', ST_INH, []))
    rules.append(count_rule('FF1', 'A0', 3, R64, D('8.03'), 'claims.json FF1', ST_INH, ['FC1']))
    rules.append(count_rule('FF1-i05', 'A0', 3, D('0.5'), D('8.14'), 'F1_THEOREM evidence (8.1416 rounded down); fresh audit ff1-manuscript-audit T1 SOUND', ST_INH + ' + fresh Team-A SOUND', ['FC1']))
    rules.append(count_rule('FF1-i0', 'A0', 3, ZERO, D('8.28'), 'F1_THEOREM evidence (8.2892 rounded down); fresh audit ff1-manuscript-audit T1 SOUND', ST_INH + ' + fresh Team-A SOUND', ['FC1']))

    # ---------------- A1: Team-A candidates, adversary SOUND, independent of RP/MP
    deps15 = ['TKPG', 'TA1 steps', 'SC1 (routes I-R, II, III)', 'family C R (I-R, II)', 'T1 (I-R)', 'AH1/CF1 (III)']
    rules.append(count_rule('FIFTEEN', 'A1', 2, R64, D45,
                            'closure-writeup/claim.json TEAM-A-R02-FIFTEEN; adversary xaudit-closure-writeup SOUND',
                            ST_A, deps15))
    rules.append(count_rule('M1+', 'A1', 1, D(Fr(32, 25)), D45,
                            'fourteen-core M1+ (sixteen_inset_cert.json); xaudit-fourteen-core SOUND', ST_A, ['TKPG core lemma', 'C14-M1PLUS Thm 5.2']))
    c13 = load('teams/team-a/runs/20260923-01/thirteen-core/c13_tables.json')
    c14 = load('teams/team-a/runs/20260923-01/fourteen-core/c14_map.json')
    # T16 rows: c13_tables (re-certified by xaudit-thirteen-core) and c14_map (re-certified HERE via Thm 5.2)
    t16, t15 = [], []
    for row in c14:
        tau, sp = ang(row['tau_deg']), row['s_prime']
        if row['T16_deg'] is not None:
            T = None if Fr(row['T16_deg']) == 45 else ang(row['T16_deg'])
            if thm52_T16_ok(tau, sp, T):
                t16.append((tau, D45 if T is None else T))
        if row['T15_deg'] is not None:
            T = ang(row['T15_deg'])
            if thm54_T15_ok(tau, sp, T):
                t15.append((tau, T))
    notes['c14_map_rows'] = len(c14)
    notes['T16_rows_recertified_here'] = len(t16)
    notes['T15_rows_recertified_here'] = len(t15)
    c13t16 = [(ang(r['tau']), ang(r['T16'])) for r in c13['T16'] if r['T16'] not in (None, '45 (all)')]
    notes['T16_rows_c13_adversary_recertified'] = len(c13t16)
    seen = set()
    for tau, T in sorted(t16 + c13t16, key=lambda x: key(x[0])):
        k_ = (angstr(tau), angstr(T))
        if k_ in seen:
            continue
        seen.add(k_)
        rules.append(count_rule('T16[%s]' % k_[0], 'A1', 1, tau, T,
                                'C14-M1PLUS Thm 5.2 instance (c14_map.json / c13_tables T16)', ST_A,
                                ['TKPG core lemma', 'C14-M1PLUS Thm 5.2'], group='T16'))
    for tau, T in t15:
        rules.append(count_rule('T15[%s]' % angstr(tau), 'A1', 2, tau, T,
                                'C14-RED15 Thm 5.4 instance (c14_map.json), re-certified here', ST_A,
                                ['TKPG thm:tokens', 'C14-RED15 Thm 5.4'], group='T15'))
    n = 0
    for r in c13['T15NU']:
        if r['t1_excluded_up_to'] is None:
            continue
        tau = ang(r['tau(t3<=)'])
        gen = [ang(r['t1_excluded_up_to']), ang(r['t2_max'])] + [tau] * 15
        n += 1
        rules.append(Orthant('T15NU#%d' % n, 'A1', gen, 'thirteen-core c13_tables T15NU (Thm 2.2)', ST_A,
                             ['TKPG thm:tokens', 'C13-T15NU Thm 2.2'], group='T15NU'))
    n = 0
    for r in c13['NUFF1']:
        gen = [ang(r['t1_excluded_up_to']), ang(r['t2_max']), ang(r['t3_max'])] + [ang(r['delta'])] * 14
        n += 1
        rules.append(Orthant('NUFF1#%d' % n, 'A1', gen, 'thirteen-core c13_tables NUFF1 (Thm 2.3)', ST_A,
                             ['FC1 five-chain lemma', 'C13-NUFF1 Thm 2.3'], group='NUFF1'))
    n = 0
    for r in c13['NUFF1_RB']:
        gen = [ang(r['t1_excluded_up_to']), ang(r['t2_max']), ang(r['t3_max'])] + [ang(r['delta'])] * 14
        n += 1
        rules.append(Orthant('NUFF1RB#%d' % n, 'A1', gen, 'thirteen-core c13_tables NUFF1_RB (Thm 2.3, delta = 1/64 rad)', ST_A,
                             ['FC1 five-chain lemma', 'C13-NUFF1 Thm 2.3'], group='NUFF1_RB'))
    # budgets
    cu, cw, bg = curve_pieces()
    rules.append(Budget('AREA-U', 'A1', cu + bg,
                        'uniform band-area budget: C13-AREA Thm 3.2 (= BGA), certified pieces of C13-AREA certificates (177) and BGA-CURVE (94); both adversary re-certified',
                        ST_A, ['TKPG core lemma', 'C13-AREA certificates', 'BGA-CURVE']))
    rules.append(Budget('AREA-W', 'A1', cw,
                        'edge-weight band-area budget: C13-AREA Thm 3.6, 99 pieces at 7501/10000 up to 11.18 deg; adversary re-certified',
                        ST_A, ['TKPG core lemma', 'C13-AREA edge certificate']))

    # ---------------- A2: master theorems (Team-A-audited) and dependents
    v1 = load('teams/team-a/runs/20260923-01/coverage-map/coverage.json')
    for r in v1['count_rules']:
        if r['level'] == 'L1':
            st = ST_MP if r['id'].startswith('MP') else ST_M
            deps = ['FC1'] + (['RP3'] if r['id'].startswith('RP4') else [])
            grp = r['id'].split('-')[0]
            rules.append(count_rule(r['id'], 'A2', r['m'], (r['delta']['unit'], Fr(r['delta']['value'])),
                                    D(Fr(Decimal(r['beta_deg']))), 'coverage-map v1 transcription (' + r['source'][:60] + ')', st, deps, group=grp))
    n = 0
    for r in c13['NURP']:
        gen = [ang(r['t1_excluded_up_to']), ang(r['t2_max']), ang(r['t3_max']), ang(r['t4_max'])] + [R64] * 13
        n += 1
        rules.append(Orthant('NURP#%d' % n, 'A2', gen, 'thirteen-core c13_tables NURP (Thm 2.4)',
                             'candidate; adversary SOUND; CONDITIONAL on the RP4 thm:four argument (Team-A-audited, not master-accepted)',
                             ['FC1', 'RP4 thm:four argument'], group='NURP'))
    # ---------------- A3: conditional candidates
    for r in v1['count_rules']:
        if r['level'] == 'L2':
            rules.append(count_rule(r['id'], 'A3', r['m'], (r['delta']['unit'], Fr(r['delta']['value'])),
                                    D(Fr(Decimal(r['beta_deg']))), 'TEAM-A-R01-RP4O1 (coverage-map v1 transcription)',
                                    ST_C + ' on lem:chain/lem:chord and the RP3/RP4 proof steps', ['RP3', 'RP4'], group='O1'))
    return rules, notes


def curve_pieces():
    """Return (uniform C13 pieces in mu units, edge pieces, BGA pieces in mu units), each
    checked equal to the adversary's independently certified table."""
    cm = load('teams/team-a/runs/20260923-01/thirteen-core/c13_map.json')['mu_cert_intervals']
    xu = load('teams/team-a/runs/20260923-01/xaudit-thirteen-core/xa_area_uniform.json')
    assert xu['all_ok'] and len(xu['results']) == len(cm) == 177
    cu = []
    for (a, b, v), x in zip(cm, xu['results']):
        assert x['ok'] and Fr(x['target']) == Fr(v)
        assert cmp(ang(a), ang(x['lo'])) == 0 and cmp(ang(b), ang(x['hi'])) == 0
        cu.append((ang(a), ang(b), Fr(v)))
    for (a1, b1, _), (a2, b2, _) in zip(cu, cu[1:]):
        assert cmp(b1, a2) == 0          # contiguous
    ew = load('teams/team-a/runs/20260923-01/thirteen-core/area_cert_w.json')
    xe = load('teams/team-a/runs/20260923-01/xaudit-thirteen-core/xa_area_edge.json')
    assert xe['all_ok'] and len(xe['results']) == len(ew['results']) == 99
    cw = []
    for p, x in zip(ew['results'], xe['results']):
        assert p['ok'] and x['ok'] and Fr(x['target']) == Fr(ew['target']) == Fr(7501, 10000)
        assert cmp(ang(p['lo']), ang(x['lo'])) == 0 and cmp(ang(p['hi']), ang(x['hi'])) == 0
        cw.append((ang(p['lo']), ang(p['hi']), Fr(ew['target'])))
    for (a1, b1, _), (a2, b2, _) in zip(cw, cw[1:]):
        assert cmp(b1, a2) == 0
    bb = load('teams/team-a/runs/20260923-01/c14-hole-placement/bga_curve.json')['bins']
    xb = load('teams/team-a/runs/20260923-01/xaudit-c14-hole-placement/xa_curve.json')['bins']
    assert len(bb) == len(xb) == 94
    h2 = H_BAND * H_BAND
    bg = []
    for p, x in zip(bb, xb):
        assert p['status'] == 'PASS' and x['status'] == 'PASS'
        assert (p['a_deg'], p['b_deg'], p['theta']) == (x['a_deg'], x['b_deg'], x['theta'])
        mu = Fr(p['theta']) / h2
        assert 0 <= mu <= 1
        bg.append((ang(p['a_deg']), ang(p['b_deg']), mu))
    return cu, cw, bg


LEVELS = ['A0', 'A1', 'A2noMP', 'A2', 'A3']


def rules_at(rules, level):
    order = {'A0': 0, 'A1': 1, 'A2': 2, 'A3': 3}
    if level == 'A2noMP':
        return [r for r in rules if order[r.level] <= 2 and not r.id.startswith('MP')]
    return [r for r in rules if order[r.level] <= order[level]]


def pmax(k, T, x=None):
    """maximal profile with exactly k tilts > 1/64 rad, tau_1 <= T and (if given) tau_2 <= x."""
    x = T if x is None else x
    if k == 0:
        return [R64] * 17
    return [T] + [x] * (k - 1) + [R64] * (17 - k)


def excluded_env(rs, p):
    for r in rs:
        if r.excl_env(p):
            return r.id
    return None


def excluded_true(rs, p):
    for r in rs:
        if r.excl(p):
            return r.id
    return None
