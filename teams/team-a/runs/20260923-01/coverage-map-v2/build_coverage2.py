"""build_coverage2.py -- writes coverage2.json (worker coverage-map-v2).  Deterministic.

Run from anywhere:  PYTHONDONTWRITEBYTECODE=1 /opt/homebrew/bin/python3 build_coverage2.py
Own code; imports only cm2_kernel.py and cmap2.py of this directory.
"""
import json
import os
import subprocess
import hashlib
from fractions import Fraction as Fr

import cm2_kernel as K
import cmap2 as M
from cm2_kernel import R64, D45, D, le, lt, cmp

GIT = '/Library/Developer/CommandLineTools/usr/bin/git'
STEP = Fr(1, 10000)            # degree grid of all thresholds reported here
KS = list(range(0, 18))


def git_blob_sha(commit, rel):
    out = subprocess.run([GIT, '-C', M.ROOT, 'show', '%s:%s' % (commit, rel)],
                         capture_output=True, check=True).stdout
    return hashlib.sha256(out).hexdigest()


def pins():
    res = {}
    for rel in sorted(M.INPUTS):
        wt = M.sha256_file(rel)
        blob = git_blob_sha(M.IMMUTABLE, rel)
        res[rel] = {'sha256': wt, 'equals_blob_at_%s' % M.IMMUTABLE: wt == blob}
    tb = 'teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json'
    res['teams/team-a/runs/20260923-01/coverage-map/inputs/e1_rational_at_V.49d4f23.json'][
        'equals_team_b_blob_49d4f23:' + tb] = (
        M.sha256_file('teams/team-a/runs/20260923-01/coverage-map/inputs/e1_rational_at_V.49d4f23.json')
        == git_blob_sha('49d4f23', tb))
    return res


def g(n):
    return D(Fr(n) * STEP)


def ex_env(rs, p):
    return M.excluded_env(rs, p)


def threshold(rs, k):
    """Largest grid T (degrees, multiple of 1e-4) with Pmax(k,T) excluded by the down-closed
    (envelope) rules; returns (T_lo, T_hi) with T_hi = T_lo + 1e-4, or special values."""
    if k == 0:
        return ('all', None) if ex_env(rs, M.pmax(0, R64)) else ('none', None)
    lo_n = 9000                              # 0.9 deg > 1/64 rad
    hi_n = 450000                            # 45 deg
    if ex_env(rs, M.pmax(k, g(hi_n))):
        return ('all', None)
    if not ex_env(rs, M.pmax(k, g(lo_n))):
        return ('none', None)
    while hi_n - lo_n > 1:
        mid = (lo_n + hi_n) // 2
        if ex_env(rs, M.pmax(k, g(mid))):
            lo_n = mid
        else:
            hi_n = mid
    return (Fr(lo_n) * STEP, Fr(hi_n) * STEP)


def witness(rs, budgets, k, T):
    """A profile with exactly k tilts > 1/64 rad and tau_1 = T that escapes every TRUE rule
    of rs (not only the envelopes).  Tries Pmax first, then mixtures with the argmin tilts
    of the budget curves."""
    cands = [M.pmax(k, T)]
    alts = []
    for b in budgets:
        for l, r, v in b.segs:
            if lt(l, T):
                lo = K.deg_encl(l)[1]
                hi = min(K.deg_encl(r)[0], Fr(T[1]))
                if hi > lo:
                    alts.append((v, D((lo + hi) / 2)))
    alts.sort(key=lambda x: x[0])
    for v, a in alts[:6]:
        for j in range(1, k + 1):
            p = [T] * j + [a] * (k - j) + [R64] * (17 - k)
            p.sort(key=K.key, reverse=True)
            cands.append(p)
    for p in cands:
        if M.excluded_true(rs, p) is None:
            return p
    return None


def staircase(rs, k, T1):
    """sup (1e-4 grid) of x <= T1 with Pmax_k(T1, x) excluded (envelope rules).
    Meaning (PROVED by down-closure): every surviving profile with exactly k tilts > 1/64 rad
    and tau_1 <= T1 has tau_2 > x.  'all' = the whole slice k, tau_1 <= T1 is excluded;
    'none' = even tau_2 in (1/64 rad, 0.9 deg] is not excluded."""
    n1 = int(Fr(T1[1]) / STEP)
    if ex_env(rs, M.pmax(k, T1, T1)):
        return 'all'
    lo_n, hi_n = 9000, n1
    if not ex_env(rs, M.pmax(k, T1, g(lo_n))):
        return 'none'
    while hi_n - lo_n > 1:
        mid = (lo_n + hi_n) // 2
        if ex_env(rs, M.pmax(k, T1, g(mid))):
            lo_n = mid
        else:
            hi_n = mid
    return str(Fr(lo_n) * STEP)


def fstr(x):
    return M.angstr(D(x)) if isinstance(x, Fr) else x


def tilt_interval(c, s):
    """Degree interval [a,b] (grid 1e-6) containing the unsigned folded tilt of direction (c,s)."""
    c, s = abs(Fr(c)), abs(Fr(s))
    tf = min(c, s) / max(c, s)
    if tf == 0:
        return Fr(0), Fr(0)
    lo, hi = 0, 45 * 10 ** 6
    # invariant: tan(lo) <= tf (certified), tan(hi) >= tf (certified)
    while hi - lo > 1:
        mid = (lo + hi) // 2
        tl, th = K.tan_bounds_deg(Fr(mid, 10 ** 6))
        if th <= tf:
            lo = mid
        elif tl >= tf:
            hi = mid
        else:
            break
    return Fr(lo, 10 ** 6), Fr(hi, 10 ** 6)


def packing_profile(rel):
    d = M.load(rel)
    sq = d['squares']
    ivs = []
    for q in sq:
        c = Fr(q['cos'])
        s = Fr(q['sin'])
        ivs.append(tilt_interval(c, s))
    ivs.sort(key=lambda x: x[0], reverse=True)
    return d, ivs


def box_not_excluded(rs, ivs):
    """For an interval profile (tau_i in [a_i,b_i]): a down-closed rule excludes nothing of the
    box if it does not exclude the lower corner; a budget rule excludes nothing if the sum of the
    suprema of lb over the intervals is <= 16.  Returns list of rules that might exclude."""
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


def implications(rules):
    """Published consequences that must follow from the rules at A1 (checked with envelopes)."""
    A1 = M.rules_at(rules, 'A1')
    U = [r for r in A1 if r.id == 'AREA-U'][0]
    W = [r for r in A1 if r.id == 'AREA-W'][0]
    out = []
    bc = M.load('teams/team-a/runs/20260923-01/c14-hole-placement/bga_consequences.json')
    for n, t, _ in bc['general_all_tilts_le_tau_impossible_with_exactly_n_tilted']:
        p = M.pmax(n, D(Fr(t)))
        out.append(['BGA-COUNT n=%d tau_n=%s' % (n, t), U.excl_env(p)])
    out.append(['BGA-C14 (k=3, t_max <= 221/20)', U.excl_env(M.pmax(3, D(Fr(221, 20))))])
    out.append(['BGA-C14 (k=3, t_mid <= 5 => t_max >= 103/4): Pmax(3,103/4-,5) excl.',
                U.excl_env(M.pmax(3, D(Fr(103, 4) - Fr(1, 10 ** 6)), D(5)))])
    out.append(['C13-AREA-RC (k=4, t1 <= 11.18)', W.excl_env(M.pmax(4, D('11.18')))])
    out.append(['by-product R-B t_max <= 11.18 (edge)', W.excl_env(M.pmax(3, D('11.18')))])
    out.append(['by-product R-A t1 <= 12.6 (uniform)', U.excl_env(M.pmax(2, D('12.6')))])
    for T, k in (('8.28', 6), ('8.17', 6), ('7.82', 7)):
        out.append(['by-product all tilts <= %s => k >= %d' % (T, k + 1), U.excl_env(M.pmax(k, D(T)))])
    cm = M.load('teams/team-a/runs/20260923-01/thirteen-core/c13_map.json')
    okrows = 0
    for r in cm['AB_rows']:
        p = [M.ang(r['t1_excluded_up_to']), M.ang(r['t2_max']), M.ang(r['t3_max']), M.ang(r['t4_max'])] + [R64] * 13
        p = sorted(p, key=K.key, reverse=True)
        okrows += U.excl_env(p) or W.excl_env(p)
    out.append(['C13-AREA-RC orthant rows implied by AREA-U/AREA-W envelopes: %d of %d' % (okrows, len(cm['AB_rows'])),
                okrows == len(cm['AB_rows'])])
    return out


def count_band_table(rs):
    """v1-style reduced band table over the COUNT rules only (orthants of count form)."""
    cr = [r for r in rs if r.kind == 'orthant' and hasattr(r, 'm')]
    betas = sorted({r.beta for r in cr}, key=K.key)
    uniq = []
    for b in betas:
        if not uniq or cmp(uniq[-1], b) != 0:
            uniq.append(b)
    table = []
    prev = K.ZERO
    for hi in uniq:
        reqs = []
        for r in cr:
            if le(hi, r.beta):
                reqs.append((r.m + 1, r.delta))
        # remove implied: (c1,d1) implies (c2,d2) if c1 >= c2 and d1 >= d2
        red = []
        for c, d in reqs:
            if any((c2 >= c and le(d, d2)) and (c2, d2) != (c, d) for c2, d2 in reqs):
                continue
            if (c, d) in red:
                continue
            red.append((c, d))
        red.sort(key=lambda x: (K.key(x[1]), x[0]))
        table.append({'band': '(%s, %s]' % (M.angstr(prev), M.angstr(hi)),
                      'requires': ['n(%s) >= %d' % (M.angstr(d), c) for c, d in red] or ['excluded' if not reqs else '']})
        prev = hi
    # a requirement n(delta) >= 18 is impossible: the band is excluded (FC1-uniform, m = 17)
    for row in table:
        if any(x.endswith('>= 18') for x in row['requires']):
            row['requires'] = ['EXCLUDED']
    return table


def subsumption(rules):
    """For every orthant rule of A0, A2, A3: is its generator (= the maximal point of its closed
    orthant) excluded by the envelope rules of A1?  If yes the whole orthant lies inside the A1
    union (down-closure).  For A0 rules only the NEW A1 rules plus FC1-bsum are used."""
    A1 = M.rules_at(rules, 'A1')
    A1new = [x for x in A1 if x.level == 'A1' or x.id == 'FC1-bsum']
    out = {}
    for r in rules:
        if r.kind != 'orthant' or r.level == 'A1':
            continue
        ref = A1new if r.level == 'A0' else A1
        e = M.excluded_env(ref, r.gen)
        extra = None
        for x in ref:
            if x.kind == 'budget' and e == x.id:
                extra = str(sum(x.mbar(t) for t in r.gen))
        out[r.id] = {'level': r.level, 'implied_by': e, 'envelope_sum': extra}
    return out


RT_T = ['7.4517', '7.5', '7.75', '7.82', '8', '8.17', '8.25', '8.28', '8.5', '9', '9.75', '10', '11', '11.18',
        '11.5', '12', '13', '14', '15', '16', '18', '20', '22', '25', '27.25', '30', '35', '40', '45']
RT_DELTA = ['R64', '1.28', '2', '3', '4', '5', '5.25', '6', '7', '8']


def requirement_table(rs):
    """For theta_max <= T and a count threshold delta < T: the largest j such that the maximal
    profile (T x j, delta x (17-j)) is excluded (envelopes).  Then EVERY survivor with
    tau_1 <= T has n(delta) >= j+1 (PROVED by down-closure).  'EXCLUDED' if even T x 17 is excluded."""
    tab = {}
    for Ts in RT_T:
        T = M.ang(Ts)
        row = {}
        if M.excluded_env(rs, [T] * 17) is not None:
            tab[Ts] = 'EXCLUDED'
            continue
        for ds in RT_DELTA:
            dl = R64 if ds == 'R64' else M.ang(ds)
            if not lt(dl, T):
                continue
            j = -1
            for jj in range(0, 17):
                if M.excluded_env(rs, [T] * jj + [dl] * (17 - jj)) is not None:
                    j = jj
                else:
                    break
            row[M.angstr(dl)] = j + 1
        tab[Ts] = row
    return tab


def true_grid(rs, k, t_lo):
    """COMPUTED: on the grid t_lo + 1e-4 + 0.05 i (up to 45 deg) count the maximal profiles
    Pmax(k,T) that escape every TRUE rule."""
    good = bad = 0
    T = Fr(t_lo) + STEP
    while T <= 45:
        if M.excluded_true(rs, M.pmax(k, D(T))) is None:
            good += 1
        else:
            bad += 1
        T += Fr(1, 20)
    return good, bad


def tau3_table(rs, k, T1, T2):
    """sup (1e-4 grid) of x <= T2 with (T1, T2, x x (k-2), 1/64 rad x (17-k)) excluded (envelopes):
    every survivor with exactly k tilts > 1/64 rad, tau_1 <= T1, tau_2 <= T2 has tau_3 > x."""
    def prof(x):
        return [T1, T2] + [x] * (k - 2) + [R64] * (17 - k)
    if M.excluded_env(rs, prof(T2)) is not None:
        return 'all'
    lo_n, hi_n = 9000, int(Fr(T2[1]) / STEP)
    if M.excluded_env(rs, prof(g(lo_n))) is None:
        return 'none'
    while hi_n - lo_n > 1:
        mid = (lo_n + hi_n) // 2
        if M.excluded_env(rs, prof(g(mid))) is not None:
            lo_n = mid
        else:
            hi_n = mid
    return str(Fr(lo_n) * STEP)


def main():
    rules, notes = M.build_rules()
    out = {'schema': 'coverage-map-v2/1', 'producer': 'Team A worker coverage-map-v2, run 20260923-01 wave 5',
           'immutable_input_commit': M.IMMUTABLE, 'notes': notes}
    out['input_pins'] = pins()
    out['levels'] = {
        'A0': 'inherited-audited (control/claims.json): FC1, M1, FF1 (+ its two certified evidence instances, freshly re-audited SOUND by ff1-manuscript-audit), SC1 (non-profile, k = 2)',
        'A1': 'A0 + Team-A candidates of this run with a SOUND non-author adversary and NO dependence on RP3/RP4/MP6/MP7/STRUCT/RP4O1: TEAM-A-R02-FIFTEEN (routes I-R, II, III), M1+, C14-M1PLUS/C14-RED15 rows (T16, T15), C13-T15NU, C13-NUFF1, uniform area budget (C13-AREA = BGA; certified curves of C13 and BGA-CURVE), edge-weight budget (C13-AREA Thm 3.6)',
        'A2noMP': 'A1 + RP3 rows C1-C12, RP4 rows F1-F13 (Team-A-audited SOUND, not master-accepted) + C13-NURP (conditional on the RP4 thm:four argument) + Team B FRAME/HALFVOID/VOIDBUDGET/DTLCOMMON (non-profile)',
        'A2': 'A2noMP + MP6a/b, MP7a/b (two Team-A wave-1 audits SOUND; WORKER_RULES lists MP6/MP7 as unaudited; not master-accepted)',
        'A3': 'A2 + TEAM-A-R01-RP4O1 rows (candidate, SOUND, CONDITIONAL on lem:chain/lem:chord and the RP3/RP4 proof steps); TEAM-A-R02-JX route I-X (CONDITIONAL on STRUCT) adds nothing beyond A1',
    }
    out['rules'] = []
    for r in rules:
        j = r.as_json()
        j.update({'source': r.source, 'status': r.status, 'dependencies': r.deps})
        if r.kind == 'orthant' and r.group != r.id:
            j.pop('source')
        out['rules'].append(j)
    # --- per-level per-k thresholds
    thr = {}
    wit = {}
    for lv in M.LEVELS:
        rs = M.rules_at(rules, lv)
        budgets = [r for r in rs if r.kind == 'budget']
        thr[lv], wit[lv] = {}, {}
        for k in KS:
            t = threshold(rs, k)
            if t[0] in ('all', 'none'):
                thr[lv][k] = t[0]
                continue
            lo, hi = t
            p = witness(rs, budgets, k, D(hi))
            thr[lv][k] = {'excluded_up_to': str(lo), 'witness_tau1': str(hi) if p else None,
                          'excluded_by_at_lo': M.excluded_env(rs, M.pmax(k, D(lo)))}
            if p is None:
                # widen: search a true-rule witness on a coarse grid above hi
                n = int(hi / STEP)
                for step in range(1, 400):
                    q = witness(rs, budgets, k, g(n + 25 * step))
                    if q is not None:
                        thr[lv][k]['witness_tau1'] = str(Fr(n + 25 * step) * STEP)
                        p = q
                        break
            if p is not None:
                wit[lv][k] = [M.angstr(x) for x in p if lt(R64, x)]
        print('level', lv, 'thresholds', {k: (v if isinstance(v, str) else (v['excluded_up_to'], v['witness_tau1'])) for k, v in thr[lv].items()})
    out['per_k_thresholds'] = {lv: {str(k): v for k, v in d.items()} for lv, d in thr.items()}
    out['per_k_witness_tilted_tilts'] = {lv: {str(k): v for k, v in d.items()} for lv, d in wit.items()}
    # --- staircases (k, T1) -> x
    grid = ['8.03', '8.28', '9', '10', '11', '11.18', '11.5', '12', '12.5', '13', '14', '15', '16', '18', '20', '22', '25', '30', '35', '40', '45']
    st = {}
    for lv in ('A1', 'A2', 'A3'):
        rs = M.rules_at(rules, lv)
        st[lv] = {}
        for k in (3, 4, 5, 6, 7, 8):
            st[lv][str(k)] = {T: staircase(rs, k, D(Fr(T) if '/' in T else Fr(T))) for T in grid}
        print('staircase', lv, 'k=3', st[lv]['3'])
        print('staircase', lv, 'k=4', st[lv]['4'])
    out['staircases_tau2_lower_bound'] = st
    # --- ablation: per-k thresholds at A2 (all audited rules incl. RP/MP/NURP) with one A1 group removed
    abl = {}
    rsA2 = M.rules_at(rules, 'A2')
    for G in ('FIFTEEN', 'M1+', 'T16', 'T15', 'T15NU', 'NUFF1', 'NUFF1_RB', 'AREA-U', 'AREA-W'):
        rs = [r for r in rsA2 if r.group != G]
        row = {}
        for k in range(2, 12):
            t = threshold(rs, k)
            row[str(k)] = t[0] if t[0] in ('all', 'none') else str(t[0])
        abl[G] = row
        print('ablation without', G, row)
    out['ablation_A2_minus_group'] = abl
    # --- tau_3 tables (k = 3, 4) at A1
    rs1 = M.rules_at(rules, 'A1')
    t3 = {}
    for k in (3, 4):
        t3[str(k)] = {}
        for T1s in ('11.5', '12', '13', '15', '20', '25', '30', '45'):
            for T2s in ('45', '30', '20', '15', '12', '10', '8', '6', '4', '2'):
                if Fr(T2s) > Fr(T1s):
                    continue
                t3[str(k)]['%s|%s' % (T1s, T2s)] = tau3_table(rs1, k, M.ang(T1s), M.ang(T2s))
    out['tau3_tables_A1'] = t3
    print('tau3 k=3', t3['3'])
    # --- count band tables
    out['count_band_tables'] = {lv: count_band_table(M.rules_at(rules, lv)) for lv in ('A0', 'A1', 'A2', 'A3')}
    # --- subsumption of A0/A2/A3 orthants by A1
    sub = subsumption(rules)
    out['subsumption_by_A1'] = sub
    print('subsumption: implied', sum(1 for v in sub.values() if v['implied_by']), 'of', len(sub),
          'not implied', [k for k, v in sub.items() if not v['implied_by']])
    # --- requirement tables
    out['requirement_tables'] = {lv: requirement_table(M.rules_at(rules, lv)) for lv in ('A0', 'A1')}
    print('requirements A1', {k: v for k, v in list(out['requirement_tables']['A1'].items())[:9]})
    # --- true-rule survival of Pmax above the thresholds (COMPUTED grid)
    tg = {}
    rs1 = M.rules_at(rules, 'A1')
    for k in range(3, 18):
        v = thr['A1'][k]
        if isinstance(v, dict):
            tg[str(k)] = true_grid(rs1, k, Fr(v['excluded_up_to']))
    out['A1_true_survival_grid_above_threshold'] = tg
    print('true grid', tg)
    # --- implications
    imp = implications(rules)
    out['implications_checked'] = imp
    print('implications', sum(1 for x in imp if x[1]), 'of', len(imp), 'hold')
    # --- E1 and actual packings
    pk = {}
    for name, rel in (('E1V (Team B exact at V)', 'teams/team-a/runs/20260923-01/coverage-map/inputs/e1_rational_at_V.49d4f23.json'),
                      ('E1 legacy at U', 'archive/legacy_workspace/candidate_data.json'),
                      ('FCUB-best_forced (L > V)', 'teams/team-a/runs/20260923-01/fifteen-core-sanity/exact_out/best_forced.json'),
                      ('HOME witness 0033 (3 T squares; relaxation)', 'teams/team-a/runs/20260923-01/c14-hole-placement/witness_home_0033.json')):
        d, ivs = packing_profile(rel)
        if len(ivs) < 17:
            ivs = ivs + [(Fr(0), Fr(0))] * (17 - len(ivs))
        k_lo = sum(1 for a, b in ivs if lt(R64, D(a)))
        k_hi = sum(1 for a, b in ivs if lt(R64, D(b)))
        entry = {'k': k_lo if k_lo == k_hi else [k_lo, k_hi],
                 'tilted_deg_intervals': [[str(a), str(b)] for a, b in ivs if lt(R64, D(b))],
                 'L': d.get('L')}
        for lv in M.LEVELS:
            entry['possibly_excluded_by_%s' % lv] = box_not_excluded(M.rules_at(rules, lv), ivs)
        pk[name] = entry
        print('packing', name, 'k', entry['k'], 'A3 hits', entry['possibly_excluded_by_A3'])
    out['packings_and_witnesses'] = pk
    path = os.path.join(M.HERE, 'coverage2.json')
    with open(path, 'w') as fh:
        json.dump(out, fh, indent=None, separators=(',', ':'), sort_keys=True)
    with open(path, 'rb') as fh:
        print('coverage2.json sha256', hashlib.sha256(fh.read()).hexdigest())


if __name__ == '__main__':
    main()
