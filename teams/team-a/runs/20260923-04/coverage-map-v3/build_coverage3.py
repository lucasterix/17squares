"""build_coverage3.py -- writes coverage3.json (deterministic).  Worker coverage-map-v3,
Team A run 20260923-04.  Replay from this directory:

    PYTHONDONTWRITEBYTECODE=1 /opt/homebrew/bin/python3 build_coverage3.py

Every exclusion entry is found by bisection over down-closed envelope rules (valid because
a union of down-closed sets is down-closed: excluding the maximal profile excludes every
profile below it) and every survival entry is an explicit profile evaluated against the TRUE
rules.  check_coverage3.py re-verifies each recorded entry directly (no search).
"""
import sys
sys.dont_write_bytecode = True
import os
import json
import hashlib
from fractions import Fraction as Fr

import cmap3 as C
from cm2_kernel import D, R64

LEVELS = ['BASE', 'L0', 'L0H', 'L1', 'L1H', 'L2', 'WIPX']
T1S = ['9.05', '9.5', '10', '10.5', '11', '11.18', '11.5', '12', '12.5', '13', '14', '15', '16', '18',
       '20', '22', '25', '30', '35', '40', '45']
REQ_T = ['9.05', '9.5', '10', '10.5', '11', '11.18', '11.5', '12', '13', '14', '16', '20', '25', '30', '45']
REQ_D = [('1/64 rad', R64), ('1.28', D('1.28')), ('3', D(3)), ('5', D(5)), ('5.79', D('5.79')),
         ('6', D(6)), ('7', D(7)), ('8', D(8)), ('9', D(9))]

# explicit "new region" witnesses: (name, profile head in degrees, zeros for the rest)
NEW_WITNESSES = [
    ('FC1-bsum beyond CM9+F15', ['10', '6', '1'], 'L0', 'FC1-bsum'),
    ('H16 beyond L0', ['30', '3', '3'], 'L0H', 'H16'),
    ('AREA-W beyond L0H (k=3)', ['11.18', '11.18', '11.18'], 'L1', 'AREA-W'),
    ('AREA-U beyond L0H (k=5)', ['9.05', '9', '9', '9', '9'], 'L1', 'AREA-U'),
    ('T15 row beyond L0H (tau_3 just above 1/64 rad)', ['13.8', '13.8', '0.9', '0.9', '0.9', '0.9',
                                                         '0.9', '0.9', '0.9', '0.9', '0.9', '0.9',
                                                         '0.9', '0.9', '0.9', '0.9', '0.9'], 'L1', 'T15'),
]

# Non-profile results (transcribed from the named reports at HEAD 26a6f15; NOT recomputed here).
NONPROFILE = {
    'WP147 (ACCEPTED)': {'acts_on': 'L', 'statement': 'every admissible packing has L >= 147/32',
                         'effect': 'ledger domain is 147/32 <= L <= V; for G the relevant part is L < U'},
    'RC1 (ACCEPTED)': {'acts_on': 'admission', 'effect': 'no coverage; any strict improvement has a strict rational certificate below U'},
    'C14 two-kernel common closure (CONDITIONAL on C14-TOK (c),(d),(e),(g) and C14X.md; candidates, audited SOUND, not master-accepted)': {
        'slice': 'k = 3 exactly', 'source': 'teams/team-a/runs/20260923-01/c14-merge/ (cbdaffe)',
        'constant_orbits_excluded': '19/21 (si 0..11, 13..19; 110/120 hole pairs)',
        'moving_orbits_excluded': '175/190',
        'open_constant': ['si 12 (165 multisets)', 'si 20 (88 kernel A / 72 kernel B multisets)'],
        'open_moving': [4, 8, 30, 111, 112, 120, 123, 136, 138, 155, 166, 168, 182, 185, 186]},
    'C14 round 2 (producer kernel only; NOT yet in the two-kernel merge; CONDITIONAL as above)': {
        'source': 'teams/team-a/runs/20260923-03/c14r2-shards/{mov-b,mov-c}/',
        'closed_decoupled_pending_nonauthor_kernel': [166, 168, 182],
        'closed_only_with_coupled_rows_pending_coupled_kernel': [185],
        'interrupted_and_resumed_in_run_04': ['si 12 (const12)', '30, 138 (mov-a)', '4, 136 (mov-d)',
                                               '8, 111, 112, 120, 123, 155, 186 (mov-coupled)']},
    'C14 si 20 (c14-orbit20; CONDITIONAL on C14-TOK (e),(g) and C14X.md 1-4)': {
        'source': 'teams/team-a/runs/20260923-03/c14-orbit20/',
        'result': 'Lemma S1 (with W+, S2) kills all 10 relaxation witnesses; adversary SOUND except one GAP on LOST (resolver pending)',
        'tiling': 'certified partial: pp 163 boxes (0.4062 of the domain), pm 83 boxes (0.2080), mm not started',
        'status': 'si 20 OPEN'},
    'C13 (CONDITIONAL on C13-AREA-RC and BGA/BGA-CURVE/HOME/LINE; adversary SOUND)': {
        'slice': 'k = 4 exactly', 'source': 'teams/team-a/runs/20260923-01/c13-residual/ + xaudit-c13-residual/',
        'result': 'T12-C: no k=4 packing with tau_1 <= 12 has a constant hole pattern; RS-CERT/C2D empty on B12 for the stated profile classes',
        'open': 'XY patterns, X/Y patterns with hard profiles, tau_1 > 12 apart from pattern-specific results'},
    'Team B non-profile (FRAME, HALFVOID, VOIDBUDGET, DTLCOMMON)': {'status': 'Team B candidates, Team A cross-audited SOUND (see coverage-map-v2)', 'effect': 'not represented'},
    'WIP (not evidence)': {'rd-zone-2': 'K3..K8, Z95 (interrupted, unreviewed; resumed in run 04)',
                           'c13-residual-2': 'two-direction coupled relaxation for moving three-hole patterns (interrupted)',
                           'Team B H16W, RTI': 'WIP at Team B; not delivered'},
}


def prof(head):
    p = [D(Fr(x)) for x in head] + [D(0)] * (17 - len(head))
    return p


def main():
    bad = C.check_pins()
    assert not bad, bad
    levels, groups, notes = C.build()
    out = {'schema': 'coverage-map-v3/1', 'producer': 'Team A worker coverage-map-v3, run 20260923-04',
           'master_state': {'canonical_commit': 'be99299', 'state_review_commit': '4c58761'},
           'reused_code_pins': C.PINS, 'levels': C.LEVEL_TEXT, 'notes_v2_rules': notes}
    a, b = C.width_threshold_deg(C.W_CM9)
    c, d = C.width_threshold_deg(C.W_H16)
    out['width_thresholds_deg'] = {'CM9 w=2289/2000': [str(a), str(b)], 'H16 w=5479/5000': [str(c), str(d)]}
    print('t_CM9 in', float(a), float(b), '; t_H16 in', float(c), float(d))
    # rule inventory
    inv = {}
    for g, rs in groups.items():
        for r in rs:
            key = '%s/%s' % (g, r.group)
            e = inv.setdefault(key, {'count': 0, 'status': r.status, 'kind': r.kind})
            e['count'] += 1
    out['rule_inventory'] = inv
    # subsumption of orthant rules
    sub = {}
    for ref in ('BASE', 'L0', 'L0H', 'L1'):
        cnt = {}
        for g, rs in groups.items():
            for r in rs:
                if r.kind != 'orthant':
                    continue
                k_ = '%s/%s' % (g, r.group)
                e = cnt.setdefault(k_, [0, 0])
                e[1] += 1
                if C.excluded_env(levels[ref], r.gen) is None:
                    e[0] += 1
        sub['not_contained_in_' + ref] = {k_: v for k_, v in cnt.items()}
    out['orthant_rules_not_contained'] = sub
    print('subsumption done')
    # per-k thresholds
    thr = {}
    for L in LEVELS:
        row = {}
        for k in range(2, 18):
            t = C.threshold_k(levels[L], k)
            if t[0] == 'all':
                row[str(k)] = {'excluded': 'all', 'rule': t[1]}
            elif t[0] == 'none':
                row[str(k)] = {'excluded': 'none'}
            else:
                row[str(k)] = {'T_star_1e4': t[0], 'rule': t[1], 'true_survivor_1e4': t[2]}
        thr[L] = row
        print('thresholds', L, [(k_, v.get('T_star_1e4', v.get('excluded'))) for k_, v in row.items()][:9])
    out['per_k_thresholds'] = thr
    # tau_2 staircases
    st = {}
    for L in ['L0', 'L0H', 'L1', 'L1H', 'WIPX']:
        st[L] = {}
        for k in (3, 4, 5, 6, 7, 8):
            row = {}
            for t in T1S:
                s = C.staircase(levels[L], k, D(Fr(t)))
                if s == 'EMPTY' or s is None:
                    row[t] = s if s else 'none (x=0.90 survives)'
                else:
                    row[t] = {'x_excl_centi': s[0], 'rule': s[1], 'true_survivor_centi': s[2]}
            st[L][str(k)] = row
        print('staircases', L)
    out['tau2_staircases'] = st
    # requirement tables
    req = {}
    for L in ['L0', 'L0H', 'L1', 'L1H', 'WIPX']:
        req[L] = {}
        for t in REQ_T:
            T = D(Fr(t))
            if C.excluded_env(levels[L], [T] * 17):
                req[L][t] = 'EMPTY'
                continue
            req[L][t] = {dn: C.requirement(levels[L], T, dv) for dn, dv in REQ_D}
    out['requirement_tables'] = req
    out['requirement_deltas'] = [dn for dn, _ in REQ_D]
    print('requirements done')
    # explicit new-region witnesses
    nw = []
    for name, head, lvl, rule in NEW_WITNESSES:
        p = prof(head)
        lower = {'BASE': 'BASE', 'L0': 'BASE', 'L0H': 'L0', 'L1': 'L0H'}[lvl]
        ent = {'name': name, 'profile_head_deg': head, 'level': lvl, 'rule': rule,
               'excluded_by_rule': C.excluded_true([r for r in levels[lvl] if r.id == rule or r.group == rule], p),
               'excluded_by_lower_level_' + lower: C.excluded_true(levels[lower], p)}
        nw.append(ent)
        print('witness', ent)
    out['new_region_witnesses'] = nw
    # packings
    pk = {}
    for name, rel in (('E1V (Team B exact at V, blob 49d4f23)', 'teams/team-a/runs/20260923-01/coverage-map/inputs/e1_rational_at_V.49d4f23.json'),
                      ('E1 legacy at U (60-digit decimals)', 'archive/legacy_workspace/candidate_data.json')):
        dd, ivs = C.packing_intervals(rel)
        k_lo = sum(1 for x, y in ivs if C.lt(R64, D(x)))
        k_hi = sum(1 for x, y in ivs if C.lt(R64, D(y)))
        ent = {'L': dd.get('L'), 'k': [k_lo, k_hi],
               'tilt_deg_intervals': [[str(x), str(y)] for x, y in ivs if y > 0]}
        for L in LEVELS:
            ent['possibly_excluded_by_' + L] = C.box_possibly_excluded(levels[L], ivs)
        pk[name] = ent
        print('packing', name, ent['k'], [ent['possibly_excluded_by_' + L] for L in LEVELS])
    out['packings'] = pk
    out['nonprofile_ledger'] = NONPROFILE
    path = os.path.join(C.HERE, 'coverage3.json')
    with open(path, 'w') as fh:
        json.dump(out, fh, indent=None, separators=(',', ':'), sort_keys=True)
    with open(path, 'rb') as fh:
        print('coverage3.json sha256', hashlib.sha256(fh.read()).hexdigest())


if __name__ == '__main__':
    main()
