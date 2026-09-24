"""cmap3.py -- rule model of the sorted-tilt coverage ledger v3 (Team A, run 20260923-04,
worker coverage-map-v3).

Standard library only; Fraction arithmetic in every decision.  Floats are used only in
key() (sorting / printing) of the reused kernel, never in a decision.

REUSE (disclosed).  The exact kernel cm2_kernel.py and the rule model cmap2.py of Team A's
own coverage-map-v2 (run 20260923-01, commit 061367e) are imported READ-ONLY from their
directory; their sha256 is pinned below and equals the blob at 061367e and at HEAD.  They are
Team A synthesis code (not producer checkers of any audited claim).  Bytecode writing is
disabled so that nothing is written into the v2 directory.

NEW in v3 (this file):
  * WidthRule: the accepted CM9 (some width > 2289/2000) and the candidate H16-R3 (at least two
    widths > 5479/5000) as exact down-closed profile rules, via the width w = cos t + sin t,
    which is increasing on [0, 45 deg], so "the i-th largest width <= W0" is
    "w(tau_i) <= W0" on sorted tilts.  Closed sets, as in the sources.
  * F15 (accepted): count rule (2, 1/64 rad, 45 deg), i.e. tau_3 <= 1/64 rad is excluded.
  * the master-canonical level structure of be99299 (see LEVELS below);
  * rd-zone-2 WIP statements as a HYPOTHETICAL rule set that is never part of any union.
"""
import sys
sys.dont_write_bytecode = True
import os
import json
import hashlib
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..', '..'))
V2DIR = os.path.join(ROOT, 'teams', 'team-a', 'runs', '20260923-01', 'coverage-map-v2')
sys.path.insert(0, V2DIR)

import cm2_kernel as K            # noqa: E402
import cmap2 as M2                # noqa: E402
from cm2_kernel import (V, R64, D45, D, le, lt, cmp, w_bounds, b_bounds, tan_bounds_deg,
                        Undecided, deg_encl)  # noqa: E402

PINS = {
    'teams/team-a/runs/20260923-01/coverage-map-v2/cm2_kernel.py':
        '0e7311c547c7f74f32cdcfc6da877345fceef985d3265692584693183bb3bfaa',
    'teams/team-a/runs/20260923-01/coverage-map-v2/cmap2.py':
        '4bb5bde98e9b09eb32aa611a826e11b9eef6a58022711ccd4ce86228e3cfb7bc',
    'teams/team-a/runs/20260923-01/coverage-map-v2/coverage2.json':
        'b22a77c2277bc3a5525c32c49926e81ba7972ac9c4a5c01c840e89b71ccd0864',
}

W_CM9 = Fr(2289, 2000)      # CM9: some width > 2289/2000
W_H16 = Fr(5479, 5000)      # H16-R3: at least two widths > 5479/5000
L_WP147 = Fr(147, 32)       # WP147: every packing has L >= 147/32


def sha256_rel(rel):
    with open(os.path.join(ROOT, rel), 'rb') as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def check_pins():
    bad = {}
    for rel, h in PINS.items():
        got = sha256_rel(rel)
        if got != h:
            bad[rel] = got
    for rel in M2.INPUTS:
        pass  # the v2 inputs are pinned through coverage2.json['input_pins'] (checked below)
    v2 = json.load(open(os.path.join(ROOT, 'teams/team-a/runs/20260923-01/coverage-map-v2/coverage2.json')))
    for rel, ent in v2['input_pins'].items():
        got = sha256_rel(rel)
        if got != ent['sha256']:
            bad[rel] = got
    return bad


class WidthRule:
    """Excludes {w(tau_idx) <= W0} (closed, down-closed on sorted profiles)."""
    kind = 'width'

    def __init__(self, rid, level, idx, W0, source, status, deps):
        self.id, self.group, self.level = rid, rid, level
        self.idx, self.W0 = idx, Fr(W0)
        self.source, self.status, self.deps = source, status, deps

    def excl(self, p):
        lo, hi = w_bounds(p[self.idx])
        if hi <= self.W0:
            return True
        if lo > self.W0:
            return False
        raise Undecided((self.id, p[self.idx]))

    excl_env = excl

    def as_json(self):
        return {'id': self.id, 'kind': 'width', 'level': self.level,
                'excluded': 'w(tau_%d) <= %s, w = cos t + sin t' % (self.idx + 1, self.W0)}


ST_ACC = 'master-accepted (control/claims.json at be99299: accepted-master-audited)'
ST_INH = 'inherited-audited (control/claims.json at be99299)'
ST_TA = 'Team-A candidate; non-author adversary SOUND; NOT master-accepted'
ST_H16 = 'Team B candidate; B internal and Team A cross-audit SOUND; master review pending (independent-audit-delivered-master-review-pending)'
ST_COND = 'audited-not-accepted or CONDITIONAL candidate (RP3/RP4/MP6/MP7 master review pending; NURP conditional on RP4 thm:four; O1 conditional)'
ST_WIP = 'WORK IN PROGRESS (rd-zone-2, run 20260923-03, INTERRUPTED, unreviewed): NOT evidence, never in a union'


def build():
    """Return dict of rule groups and the levels."""
    r2, notes = M2.build_rules()
    byid = {r.id: r for r in r2}
    inh = [byid[i] for i in ('FC1-uniform', 'FC1-bsum', 'M1', 'FF1', 'FF1-i05', 'FF1-i0')]
    cm9 = WidthRule('CM9', 'ACC', 0, W_CM9, 'claims.json CM9 (be99299)', ST_ACC, [])
    f15 = M2.count_rule('F15', 'ACC', 2, R64, D45, 'claims.json F15 (be99299), Route I-X', ST_ACC,
                        ['TKPG', 'TA1', 'W1-W5 (discharged)'])
    h16 = WidthRule('H16', 'CAND', 1, W_H16, 'claims.json H16-R3 (be99299)', ST_H16, [])
    ta = [r for r in r2 if r.level == 'A1' and r.group != 'FIFTEEN']
    for r in ta:
        r.status = ST_TA
    rdext = M2.count_rule('RD-EXT', 'TA', 17, R64, D(9),
                          'TEAM-A-R03-RD-EXT (rd-area, run 20260923-01; xaudit-rd-area SOUND)', ST_TA,
                          ['Theorem WB', 'Lemma Z', 'Lemma C', 'Theorem ZC', '10x10 weight certificate'])
    ta = ta + [rdext]
    cond = [r for r in r2 if r.level in ('A2', 'A3')]
    for r in cond:
        r.status = ST_COND
    wip = [
        M2.count_rule('WIP-K3', 'WIP', 3, R64, D('17.46'), 'rd-zone-2 Theorem K3 (WIP)', ST_WIP, []),
        M2.count_rule('WIP-K4', 'WIP', 4, R64, D('12.5'), 'rd-zone-2 KW k=4 (WIP)', ST_WIP, []),
        M2.count_rule('WIP-K5', 'WIP', 5, R64, D('11.18'), 'rd-zone-2 KW k=5 (WIP)', ST_WIP, []),
        M2.count_rule('WIP-K6', 'WIP', 6, R64, D('10.4'), 'rd-zone-2 KW k=6 (WIP)', ST_WIP, []),
        M2.count_rule('WIP-K7', 'WIP', 7, R64, D(10), 'rd-zone-2 KW k=7 (WIP)', ST_WIP, []),
        M2.count_rule('WIP-K8', 'WIP', 8, R64, D('9.75'), 'rd-zone-2 KW k=8 (WIP)', ST_WIP, []),
        M2.count_rule('WIP-Z95', 'WIP', 17, R64, D('9.5'), 'rd-zone-2 Z95 (WIP)', ST_WIP, []),
    ]
    base = [cm9, f15]
    L0 = inh + base
    levels = {
        'BASE': base,                 # CM9 + F15 only (the reference for "new")
        'L0': L0,                     # master canonical: accepted + inherited
        'L0H': L0 + [h16],            # + H16-R3 (candidate, cross-audited)
        'L1': L0 + ta,                # + Team-A-audited candidates
        'L1H': L0 + ta + [h16],       # + both
        'L2': L0 + ta + [h16] + cond,  # + audited-not-accepted / conditional profile rules
        'WIPX': L0 + ta + [h16] + wip,  # HYPOTHETICAL: never a union, only a projection
    }
    groups = {'inherited': inh, 'CM9': [cm9], 'F15': [f15], 'H16': [h16], 'TA': ta, 'COND': cond, 'WIP': wip}
    return levels, groups, notes


LEVEL_TEXT = {
    'BASE': 'CM9 + F15 only (reference set for "new")',
    'L0': 'ACCEPTED: master-accepted CM9, F15 (+ WP147 on L, RC1 no coverage) and the inherited-audited FC1 (uniform and 3-term corollary of thm:main), M1, FF1 (+ two certified instances)',
    'L0H': 'L0 + H16-R3 (candidate; B internal + A cross-audit SOUND; master review pending)',
    'L1': 'L0 + Team-A-audited candidates (SOUND non-author adversary, not master-accepted): AREA-U, AREA-W (C13-AREA = BGA budgets with certified curves), M1+, T16, T15, T15NU, NUFF1(+RB), RD-EXT',
    'L1H': 'L1 + H16-R3',
    'L2': 'L1H + audited-not-accepted / CONDITIONAL profile rules: RP3, RP4, MP6, MP7, C13-NURP, O1',
    'WIPX': 'HYPOTHETICAL projection L1H + rd-zone-2 WIP statements (K3..K8, Z95); not evidence, not a union',
}


def pmax(k, T, x=None):
    return M2.pmax(k, T, x)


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


def g4(n):
    """degree angle n/10000."""
    return D(Fr(n, 10000))


def threshold_k(rs, k, lo_n=8953, hi_n=450000):
    """Largest n (grid 1e-4 deg) such that Pmax(k, n/1e4) is excluded (envelope rules).
    Returns ('all', rid) | ('none', None) | (n, rid_at_n, n_true_survivor)."""
    if excluded_env(rs, pmax(k, g4(hi_n))):
        return ('all', excluded_env(rs, pmax(k, g4(hi_n))))
    if not excluded_env(rs, pmax(k, g4(lo_n))):
        return ('none', None, None)
    a, b = lo_n, hi_n          # excluded at a, not at b
    while b - a > 1:
        m = (a + b) // 2
        if excluded_env(rs, pmax(k, g4(m))):
            a = m
        else:
            b = m
    n = b
    while excluded_true(rs, pmax(k, g4(n))) is not None:
        n += 1
    return (a, excluded_env(rs, pmax(k, g4(a))), n)


def staircase(rs, k, T1, lo_c=90):
    """Largest x (grid 0.01 deg, x >= 0.90) such that (T1, x^(k-1), R64^(17-k)) is excluded.
    Returns 'EMPTY' if even x = T1 is excluded, None if x = 0.90 is not excluded, else
    (x_centi, rid, first true survivor centi)."""
    hi_c = int(Fr(T1[1]) * 100)
    if excluded_env(rs, pmax(k, T1, T1)):
        return 'EMPTY'
    if not excluded_env(rs, pmax(k, T1, D(Fr(lo_c, 100)))):
        return None
    a, b = lo_c, hi_c
    while b - a > 1:
        m = (a + b) // 2
        if excluded_env(rs, pmax(k, T1, D(Fr(m, 100)))):
            a = m
        else:
            b = m
    n = b
    while n <= hi_c and excluded_true(rs, pmax(k, T1, D(Fr(n, 100)))) is not None:
        n += 1
    return (a, excluded_env(rs, pmax(k, T1, D(Fr(a, 100)))), n)


def requirement(rs, T, delta):
    """Largest c such that every profile with tau_1 <= T and n(delta) <= c-1 is excluded
    (envelope), i.e. n(delta) >= c is forced.  Profile (T^(c-1), delta^(18-c))."""
    best = 0
    for c in range(1, 18):
        p = [T] * (c - 1) + [delta] * (18 - c)
        if excluded_env(rs, p):
            best = c
        else:
            break
    return best


# ---------------------------------------------------------------- exact tilt enclosures
def tilt_interval_deg(c, s, grid=10 ** 7):
    """Enclosure [a, b] (degrees, rational, grid 1e-7) of the unsigned folded tilt of the
    rotation with direction (c, s) (need not be normalised): tilt = atan(r) with
    r = min(|c|,|s|)/max(|c|,|s|) in [0, 1].  Uses tan enclosures of the exact kernel:
    tan_hi(a) < r  implies  a < tilt;  tan_lo(b) > r implies tilt < b."""
    c, s = abs(Fr(c)), abs(Fr(s))
    r = min(c, s) / max(c, s)
    if r == 0:
        return Fr(0), Fr(0)
    lo, hi = 0, 45 * grid        # tan(lo) <= r <= tan(hi) in grid units
    while hi - lo > 1:
        m = (lo + hi) // 2
        tl, th = tan_bounds_deg(Fr(m, grid))
        if th < r:
            lo = m
        elif tl > r:
            hi = m
        else:
            # undecided at this grid point: widen and stop
            return Fr(lo, grid), Fr(hi, grid)
    return Fr(lo, grid), Fr(hi, grid)


def packing_intervals(rel):
    d = json.load(open(os.path.join(ROOT, rel)))
    ivs = [tilt_interval_deg(q['cos'], q['sin']) for q in d['squares']]
    ivs.sort(key=lambda x: x[0], reverse=True)
    return d, ivs


def box_possibly_excluded(rs, ivs):
    """Rules that might exclude some profile in the box prod [a_i, b_i] (sorted by lower ends).
    Down-closed rules: test the lower corner.  Budget rules: sum of sup lb over the intervals."""
    lower = [D(a) for a, b in ivs]
    bad = []
    for r in rs:
        if r.kind == 'budget':
            tot = Fr(0)
            for a, b in ivs:
                A, B = D(a), D(b)
                if le(B, R64):
                    tot += 1
                    continue
                v = Fr(1) if le(A, R64) else Fr(0)
                for pa, pb, val in r.pieces:
                    if le(pa, B) and le(A, pb):
                        v = max(v, val)
                tot += v
            if tot > 16:
                bad.append(r.id)
        elif r.excl(lower):
            bad.append(r.id)
    return bad


def width_threshold_deg(W0, grid=10 ** 7):
    """Enclosure (a, b) in degrees (grid 1e-7) of the tilt t with w(t) = W0, 1 < W0 < sqrt2:
    w_hi(a) <= W0 < w_lo(b) with b = a + 1/grid."""
    lo, hi = 0, 45 * grid
    while hi - lo > 1:
        m = (lo + hi) // 2
        wl, wh = w_bounds(D(Fr(m, grid)))
        if wh <= W0:
            lo = m
        elif wl > W0:
            hi = m
        else:
            raise Undecided(('width', W0, m))
    return Fr(lo, grid), Fr(hi, grid)
