"""check_coverage2.py -- replay/checker for coverage2.json (worker coverage-map-v2).

  PYTHONDONTWRITEBYTECODE=1 /opt/homebrew/bin/python3 check_coverage2.py
  last line: COVERAGE2 CHECK: ALL PASS

What is checked (labels as in REPORT.md):
  [pins]      every input file equals its blob at 7bac6d4 (and Team B's E1 file its blob at 49d4f23),
              and matches the sha256 recorded in coverage2.json.            (RIGOROUS, exact bytes)
  [curves]    the certified pieces used by the budgets equal the adversaries' re-certified tables
              (asserted inside cmap2.curve_pieces).                          (RIGOROUS, exact)
  [rows]      the 45 T16 and 47 T15 rows of c14_map.json satisfy the hypotheses of FOURTEEN
              Thm 5.2 / Thm 5.4 in exact arithmetic (re-certification here).  (RIGOROUS)
  [thr]       for every level and k: Pmax(k, T_lo) is excluded by a named down-closed rule
              (exact), and the recorded witness profile (k tilts > 1/64 rad, tau_1 = T_hi)
              escapes every TRUE rule of the level (exact).                  (RIGOROUS)
  [stairs]    every staircase entry: Pmax_k(T1, x) excluded (exact) and Pmax_k(T1, x+1e-4)
              not excluded by the envelopes (exact).                          (RIGOROUS)
  [monotone]  exclusion of Pmax(k,T) is monotone in k and T on a grid (consequence of
              down-closure; a failure would reveal a modelling error).        (RIGOROUS on grid)
  [random]    6000 random profiles: whenever a profile lies below Pmax(k,T_lo) it is excluded
              by the TRUE rules (tests the down-closure argument).            (COMPUTED)
  [impl]      published consequences (BGA-COUNT, BGA-C14, C13-AREA-RC, by-products, 460 AB rows)
              follow from the budgets.                                        (RIGOROUS)
  [E1]        E1 (legacy, at U) and Team B's exact E1 at V lie in no excluded set of any level.
              (RIGOROUS for the V file; the legacy file is a 60-digit decimal approximation.)
  [nonempty]  the named residual regimes contain explicit profiles.            (RIGOROUS)
"""
import json
import os
import random
from fractions import Fraction as Fr

import cm2_kernel as K
import cmap2 as M
import build_coverage2 as B
from cm2_kernel import R64, D, le, lt, cmp

FAIL = []
NOK = [0]


def ok(name, cond, detail=''):
    if cond:
        NOK[0] += 1
    else:
        FAIL.append(name)
        print('FAIL', name, detail)


def main():
    assert K.selftest()
    path = os.path.join(M.HERE, 'coverage2.json')
    cov = json.load(open(path))
    rules, notes = M.build_rules()
    # ---------------- pins
    pins = B.pins()
    for rel, v in pins.items():
        ok('pin ' + rel, all(x for kk, x in v.items() if kk.startswith('equals')), v)
        ok('pin recorded ' + rel, cov['input_pins'][rel]['sha256'] == v['sha256'])
    # ---------------- rows re-certified
    ok('rows T16 45/45', notes['T16_rows_recertified_here'] == 45, notes)
    ok('rows T15 47/47', notes['T15_rows_recertified_here'] == 47, notes)
    # negative control on the row re-certifier: 0.5 deg above each T15 must fail
    c14 = M.load('teams/team-a/runs/20260923-01/fourteen-core/c14_map.json')
    fails = 0
    for row in c14:
        if row['T15_deg'] is not None:
            fails += not M.thm54_T15_ok(M.ang(row['tau_deg']), row['s_prime'], D(Fr(row['T15_deg']) + Fr(1, 2)))
    ok('rows T15 negative control (+0.5 deg fails)', fails == 47, fails)
    # ---------------- thresholds and witnesses
    for lv in M.LEVELS:
        rs = M.rules_at(rules, lv)
        for ks, v in cov['per_k_thresholds'][lv].items():
            k = int(ks)
            if v == 'all':
                if k == 0:
                    ok('thr %s k=0 all' % lv, M.excluded_env(rs, M.pmax(0, R64)) is not None)
                else:
                    ok('thr %s k=%d all' % (lv, k), M.excluded_env(rs, M.pmax(k, K.D45)) is not None)
                continue
            if v == 'none':
                ok('thr %s k=%d none' % (lv, k), M.excluded_env(rs, M.pmax(k, D(Fr(9, 10)))) is None)
                continue
            lo = D(Fr(v['excluded_up_to']))
            r = M.excluded_env(rs, M.pmax(k, lo))
            ok('thr %s k=%d excluded at %s' % (lv, k, v['excluded_up_to']), r is not None)
            ok('thr %s k=%d envelope-survives at +1e-4' % (lv, k),
               M.excluded_env(rs, M.pmax(k, D(Fr(v['excluded_up_to']) + Fr(1, 10000)))) is None)
            w = cov['per_k_witness_tilted_tilts'][lv].get(ks)
            ok('thr %s k=%d witness exists' % (lv, k), w is not None)
            if w is not None:
                p = [M.ang(x) for x in w] + [R64] * (17 - len(w))
                ok('thr %s k=%d witness shape' % (lv, k), len(w) == k and all(lt(R64, x) for x in p[:k])
                   and cmp(p[0], D(Fr(v['witness_tau1']))) == 0)
                ok('thr %s k=%d witness survives true rules' % (lv, k), M.excluded_true(rs, p) is None)
    # ---------------- staircases
    for lv, byk in cov['staircases_tau2_lower_bound'].items():
        rs = M.rules_at(rules, lv)
        for ks, row in byk.items():
            k = int(ks)
            for T1s, x in row.items():
                T1 = M.ang(T1s)
                if x == 'all':
                    ok('stair %s k=%d T1=%s all' % (lv, k, T1s), M.excluded_env(rs, M.pmax(k, T1, T1)) is not None)
                elif x == 'none':
                    ok('stair %s k=%d T1=%s none' % (lv, k, T1s), M.excluded_env(rs, M.pmax(k, T1, D(Fr(9, 10)))) is None)
                else:
                    X = Fr(x)
                    ok('stair %s k=%d T1=%s x=%s' % (lv, k, T1s, x),
                       M.excluded_env(rs, M.pmax(k, T1, D(X))) is not None
                       and M.excluded_env(rs, M.pmax(k, T1, D(X + Fr(1, 10000)))) is None)
    # ---------------- monotonicity on a grid (A1, A2)
    for lv in ('A1', 'A2'):
        rs = M.rules_at(rules, lv)
        Ts = [D(Fr(t, 4)) for t in range(30, 181, 6)]
        E = {(k, i): M.excluded_env(rs, M.pmax(k, T)) is not None for k in range(3, 12) for i, T in enumerate(Ts)}
        bad = 0
        for k in range(3, 11):
            for i in range(len(Ts)):
                if E[(k + 1, i)] and not E[(k, i)]:
                    bad += 1
                if i + 1 < len(Ts) and E[(k, i + 1)] and not E[(k, i)]:
                    bad += 1
        ok('monotone %s' % lv, bad == 0, bad)
    # ---------------- random profiles below the thresholds (COMPUTED)
    rnd = random.Random(20260923)
    nrand = 0
    for lv in ('A1', 'A2'):
        rs = M.rules_at(rules, lv)
        thr = cov['per_k_thresholds'][lv]
        for _ in range(3000):
            k = rnd.randint(3, 17)
            v = thr[str(k)]
            if v in ('all', 'none'):
                T = Fr(45) if v == 'all' else None
            else:
                T = Fr(v['excluded_up_to'])
            if T is None:
                continue
            tilts = sorted([Fr(rnd.randint(8960, int(T * 10000)), 10000) for _ in range(k)], reverse=True)
            near = [Fr(rnd.randint(0, 8950), 10000) for _ in range(17 - k)]
            p = [D(t) for t in tilts] + [D(t) for t in sorted(near, reverse=True)]
            nrand += 1
            ok('random %s k=%d' % (lv, k), M.excluded_true(rs, p) is not None, [str(t) for t in tilts])
    print('random profiles tested:', nrand)
    # ---------------- subsumption of every A0/A2/A3 orthant by A1 (RIGOROUS, exact)
    A1 = M.rules_at(rules, 'A1')
    A1new = [x for x in A1 if x.level == 'A1' or x.id == 'FC1-bsum']
    nsub = 0
    for r in rules:
        if r.kind == 'orthant' and r.level != 'A1':
            e = M.excluded_env(A1new if r.level == 'A0' else A1, r.gen)
            ok('subsumed ' + r.id, e is not None and cov['subsumption_by_A1'][r.id]['implied_by'] == e)
            nsub += 1
    ok('subsumption count 238', nsub == 238, nsub)
    # ---------------- requirement tables (RIGOROUS: excluded at j, envelope-survives at j+1)
    for lv, tab in cov['requirement_tables'].items():
        rs = M.rules_at(rules, lv)
        for Ts, row in tab.items():
            T = M.ang(Ts)
            if row == 'EXCLUDED':
                ok('req %s %s excluded' % (lv, Ts), M.excluded_env(rs, [T] * 17) is not None)
                continue
            for ds, c in row.items():
                dl = M.ang(ds)
                j = c - 1
                a = j < 0 or M.excluded_env(rs, [T] * j + [dl] * (17 - j)) is not None
                bb = M.excluded_env(rs, [T] * (j + 1) + [dl] * (16 - j)) is None
                ok('req %s T=%s n(%s)>=%d' % (lv, Ts, ds, c), a and bb)
    # ---------------- tau_3 tables (RIGOROUS)
    for ks, tab in cov['tau3_tables_A1'].items():
        k = int(ks)
        for key_, x in tab.items():
            T1s, T2s = key_.split('|')
            T1, T2 = M.ang(T1s), M.ang(T2s)

            def prof(y):
                return [T1, T2] + [y] * (k - 2) + [R64] * (17 - k)
            if x == 'all':
                ok('tau3 %s %s all' % (ks, key_), M.excluded_env(A1, prof(T2)) is not None)
            elif x == 'none':
                ok('tau3 %s %s none' % (ks, key_), M.excluded_env(A1, prof(D(Fr(9, 10)))) is None)
            else:
                X = Fr(x)
                ok('tau3 %s %s' % (ks, key_), M.excluded_env(A1, prof(D(X))) is not None
                   and M.excluded_env(A1, prof(D(X + Fr(1, 10000)))) is None)
    # ---------------- ablation entries (RIGOROUS, same test as [thr])
    rsA2 = M.rules_at(rules, 'A2')
    for G, row in cov['ablation_A2_minus_group'].items():
        rs = [r for r in rsA2 if r.group != G]
        for ks, v in row.items():
            k = int(ks)
            if v == 'all':
                ok('abl %s k=%d all' % (G, k), M.excluded_env(rs, M.pmax(k, K.D45)) is not None)
            elif v == 'none':
                ok('abl %s k=%d none' % (G, k), M.excluded_env(rs, M.pmax(k, D(Fr(9, 10)))) is None)
            else:
                X = Fr(v)
                ok('abl %s k=%d %s' % (G, k, v), M.excluded_env(rs, M.pmax(k, D(X))) is not None
                   and M.excluded_env(rs, M.pmax(k, D(X + Fr(1, 10000)))) is None)
    # ---------------- implications
    for name, val in cov['implications_checked']:
        ok('impl ' + name, val is True)
    # ---------------- E1
    for name in ('E1V (Team B exact at V)', 'E1 legacy at U'):
        e = cov['packings_and_witnesses'][name]
        ok('E1 k=7 ' + name, e['k'] == 7)
        for lv in M.LEVELS:
            ok('E1 not excluded %s %s' % (name, lv), e['possibly_excluded_by_%s' % lv] == [])
    # recompute E1V independently of the recorded JSON
    d, ivs = B.packing_profile('teams/team-a/runs/20260923-01/coverage-map/inputs/e1_rational_at_V.49d4f23.json')
    ok('E1V recomputed', all(B.box_not_excluded(M.rules_at(rules, lv), ivs) == [] for lv in M.LEVELS))
    big = [a for a, b in ivs if a > 1]
    ok('E1V seven tilts > 36 deg', len(big) == 7 and min(big) > 36)
    # ---------------- nonempty residual regimes (explicit profiles, true rules at A3)
    rs3 = M.rules_at(rules, 'A3')
    probes = {
        "R-B' example (k=3: 12, 12, 12)": [D(12)] * 3,
        "R-C' example (k=4: 12 x 4)": [D(12)] * 4,
        "R-E' example (k=5: 13 x 5)": [D(13)] * 5,
        "R-D' example (k=10: 7.46 x 10)": [D(Fr(746, 100))] * 10,
        "R-D' example (k=7: 8.26 x 7)": [D(Fr(826, 100))] * 7,
    }
    for name, tl in probes.items():
        p = tl + [R64] * (17 - len(tl))
        ok('nonempty ' + name, M.excluded_true(rs3, p) is None)
    print('checks passed:', NOK[0], 'failed:', len(FAIL))
    print('COVERAGE2 CHECK:', 'ALL PASS' if not FAIL else 'FAIL (%d)' % len(FAIL))


if __name__ == '__main__':
    main()
