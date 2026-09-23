"""build_coverage.py -- writes coverage.json (coverage map of excluded domains).

Worker coverage-map, Team A run 20260923-01, wave 2. Synthesis only: every
rule below is transcribed from the literal statement of an existing result
(source path + commit given per rule); nothing is proved here except the small
auxiliary facts computed in check_coverage.py.

Coordinates. For a packing P with L <= V put tau_1 >= tau_2 >= ... >= tau_17
for its unsigned folded tilts (fold t = dist(t, (pi/2)Z) in [0, 45 deg]),
theta_max = tau_1, n(delta) = #{i : tau_i > delta} (strict), so
n(delta) <= m  <=>  tau_{m+1} <= delta.  k := n(1/64 rad).
A count rule (m, delta, beta) is the literal exclusion
    "no packing with L <= V has all tilts <= beta and at most m tilts > delta"
i.e. it removes E(m, delta, beta) = {tau_1 <= beta and tau_{m+1} <= delta}
(both inequalities non-strict, as in every source statement).

Run: PYTHONDONTWRITEBYTECODE=1 /opt/homebrew/bin/python3 build_coverage.py
(from this directory). Output: coverage.json (deterministic).
"""
import json
from fractions import Fraction as Fr
from cm_kernel import deg_bounds_of_rad

RAD64 = ('rad', '1/64')

RP_TEX = 'research/master/reflected-probes-20260922/CHORD_CORE_THEOREM.tex @ c91f22d4'
MP_TEX = 'research/master/adjacent-chord-budgets-20260922/ADJACENT_CHORD_THEOREM.tex @ 4973931'

C_ROWS = [  # (row, delta, beta) from CHORD_CORE_THEOREM.tex table after thm:main
    ('C1', RAD64, '8.28'), ('C2', ('deg', '0.5'), '8.28'), ('C3', ('deg', '2'), '8.27'),
    ('C4', ('deg', '3'), '8.24'), ('C5', ('deg', '4'), '8.21'), ('C6', ('deg', '4.4'), '8.20'),
    ('C7', ('deg', '4.5'), '8.14'), ('C8', ('deg', '4.6'), '7.99'), ('C9', ('deg', '4.7'), '7.85'),
    ('C10', ('deg', '4.8'), '7.73'), ('C11', ('deg', '4.9'), '7.60'), ('C12', ('deg', '5'), '7.46')]
F_ROWS = [  # thm:four table
    ('F1', RAD64, '8.28'), ('F2', ('deg', '0.5'), '8.28'), ('F3', ('deg', '2'), '8.27'),
    ('F4', ('deg', '3'), '8.24'), ('F5', ('deg', '3.5'), '8.23'), ('F6', ('deg', '4'), '8.2'),
    ('F7', ('deg', '4.1'), '8.16'), ('F8', ('deg', '4.2'), '8.12'), ('F9', ('deg', '4.3'), '8.08'),
    ('F10', ('deg', '4.4'), '8.04'), ('F11', ('deg', '4.5'), '8.01'), ('F12', ('deg', '4.6'), '7.97'),
    ('F13', ('deg', '4.7'), '7.76')]

LEVELS = [
    {'id': 'L0', 'name': 'inherited-audited',
     'meaning': 'control/claims.json status inherited-audited/inherited-certified (not newly audited during migration). '
                'TKPG/TA1, SC1, FF1 and E1 are being freshly re-audited in wave 2 (chain-audit-tkpg-ta1, sc1-audit, '
                'ff1-manuscript-audit, e1-exact-at-U); their verdicts were not available to this worker.'},
    {'id': 'L1', 'name': 'audited SOUND by a non-author team audit, NOT master-accepted',
     'meaning': 'RP3/RP4: Team-A verdict SOUND (run 20260922-01, RP4_AUDIT_VERDICT.md @ 8a8f82d). MP6/MP7: two Team-A '
                'wave-1 audits SOUND (mp-audit-analytic, mp-audit-replay @ 8a8f82d), not yet in the spawner ledger; '
                'WORKER_RULES still lists MP6/MP7 as unaudited. Team-B FRAME, HALFVOID, VOIDBUDGET, DTLCOMMON: Team-B '
                'candidates, internal Team-B adversary SOUND, Team-A cross-audit SOUND (xaudit-b-struct, xaudit-b-dtl '
                '@ 8a8f82d). Union L1 includes L0.'},
    {'id': 'L2', 'name': 'candidate with a SOUND non-author audit, CONDITIONAL',
     'meaning': 'TEAM-A-R01-RP4O1 (Theorem O1): audited SOUND by adversary-rp4o1 (@ 8a8f82d), statement hygiene '
                'repaired by resolve/adversary-rp4o1-f0; CONDITIONAL on lem:chain/lem:chord and proof steps of the '
                'RP3/RP4 file (L1, not master-accepted). TEAM-A-R02-O1R (Lemma R) adds no rows and is unaudited '
                '(adversary-o1r pending). TEAM-A-R01-STRUCT: audited SOUND with a repaired X(5) (verify-x5-repair '
                'pending) but excludes nothing by itself. Union L2 includes L1.'},
    {'id': 'H15', 'name': 'HYPOTHETICAL fifteen-core closure (task 5 scenario, not a result)',
     'meaning': 'adds "k = n(1/64 rad) <= 2 is impossible at L <= V", CONDITIONAL on TEAM-A-R01-STRUCT via family '
                'A-JX (running; nothing committed at 8a8f82d). Union H15 includes L2.'},
]


def rule(rid, level, m, delta, beta, source, status, note=''):
    return {'id': rid, 'level': level, 'm': m, 'delta': {'unit': delta[0], 'value': delta[1]},
            'beta_deg': beta, 'source': source, 'status': status, 'note': note,
            'excluded_set': f'tau_1 <= {beta} deg and tau_{m + 1} <= {delta[1]} {delta[0]} (L <= V)'}


RULES = [
    rule('FC1-uniform', 'L0', 0, ('deg', '45'), '7.45',
         'archive/.../r2_20260922/family-D/FIVE_CHAIN.tex (FC1), cor. numerical consequences (1)',
         'inherited-audited',
         'm=0 with delta=45 deg encodes "all tilts <= 7.45 deg". The exact threshold beta_FC1 in (7.45, 7.4536) '
         'deg is covered by predicate FC1-5tuple.'),
    rule('M1', 'L0', 1, RAD64, '45', 'control/claims.json M1', 'inherited-audited',
         'at most one tilt > 1/64 rad is impossible; implied by FC1-5tuple (checker verifies).'),
    rule('FF1', 'L0', 3, RAD64, '8.03', 'control/claims.json FF1; F1_THEOREM.md', 'inherited-audited'),
    rule('FF1-i05', 'L0', 3, ('deg', '0.5'), '8.14',
         'F1_THEOREM.md certified instance; xaudit-family-F certified threshold 8.141671 (rounded down)',
         'inherited-audited (evidence file; claims.json statement lists only 8.03 at 1/64 rad)'),
    rule('FF1-i0', 'L0', 3, ('deg', '0'), '8.28',
         'F1_THEOREM.md certified instance; xaudit-family-F certified threshold 8.289282 (rounded down)',
         'inherited-audited (evidence file; claims.json statement lists only 8.03 at 1/64 rad)'),
]
for r_, d_, b_ in C_ROWS:
    RULES.append(rule('RP3-' + r_, 'L1', 3, d_, b_, RP_TEX + ' thm:main row ' + r_,
                      'Team-A-audited SOUND, not master-accepted'))
for r_, d_, b_ in F_ROWS:
    RULES.append(rule('RP4-' + r_, 'L1', 4, d_, b_, RP_TEX + ' thm:four row ' + r_,
                      'Team-A-audited SOUND, not master-accepted'))
RULES += [
    rule('MP6a', 'L1', 5, RAD64, '8.17', MP_TEX, 'master-proof-audit-pending; Team-A wave-1 audits SOUND x2',
         'implied by MP6b'),
    rule('MP6b', 'L1', 5, ('deg', '4.8'), '8.17', MP_TEX, 'master-proof-audit-pending; Team-A wave-1 audits SOUND x2'),
    rule('MP7a', 'L1', 6, RAD64, '7.82', MP_TEX, 'master-proof-audit-pending; Team-A wave-1 audits SOUND x2',
         'implied by MP7b'),
    rule('MP7b', 'L1', 6, ('deg', '5.25'), '7.82', MP_TEX, 'master-proof-audit-pending; Team-A wave-1 audits SOUND x2'),
]
for r_, d_, b_ in C_ROWS:
    RULES.append(rule('O1-' + r_, 'L2', 4, d_, b_,
                      'teams/team-a/runs/20260922-01/rp4-audit-adversary/O1_reflected_wall_count.md @ dc6dba0, row ' + r_,
                      'candidate TEAM-A-R01-RP4O1, audited SOUND (adversary-rp4o1), CONDITIONAL on RP3/RP4 lemmas'))

PREDICATES = [
    {'id': 'L1-bound', 'level': 'L0', 'excluded_set': 'L < 73/16 = 4.5625 (all tilts)',
     'source': 'control/claims.json L1', 'status': 'inherited-certified'},
    {'id': 'FC1-5tuple', 'level': 'L0',
     'excluded_set': 'b(tau_1)+b(tau_2)+b(tau_3)+e(tau_16)+e(tau_17) > V, b=1/w, e=(w+1/w)/2, w=cos+sin '
                     '(the minimum five-tuple cost of FIVE_CHAIN.tex thm:main; conservative form used in unions: '
                     'b(tau_1)+b(tau_2)+b(tau_3) > V-2, since e >= 1)',
     'source': 'FIVE_CHAIN.tex thm:main (first sentence) and cor:count', 'status': 'inherited-audited',
     'note': 'minimum over 5-tuples: interior slots take the three largest tilts (b decreasing), ends the two '
             'smallest (e increasing); exchange argument, both terms independent. Contains FC1-uniform, cor:count '
             '(all m) and M1.'},
    {'id': 'SC1', 'level': 'L0',
     'excluded_set': 'k = n(1/64 rad) <= 2 (fifteen-core class) and f(w(tau_1)) + f(w(tau_2)) > D, '
                     'f(w) = w - gamma(w^2-1), gamma = 1689/2500, D = 34457/20000',
     'source': 'control/claims.json TKPG, TA1, SC1', 'status': 'inherited-audited',
     'note': 'survivor F <= D forces tau_1 > 18.19 deg and tau_2 > 2.40 deg (SC1 statement; re-checked).'},
    {'id': 'FRAME', 'level': 'L1',
     'excluded_set': 'every square not inside [49/80, L-49/80]^2 has sin(fold tilt) >= 49/80 (interior free)',
     'source': 'teams/team-b/runs/20260922-01/large-band/FRAME_THEOREM.tex @ f20a049',
     'status': 'Team-B candidate; Team-B internal SOUND; Team-A cross-audit SOUND',
     'note': 'contained in {n(37.7 deg) >= 6} (area bound, checker), hence inside regime R-E.'},
    {'id': 'HALFVOID', 'level': 'L1',
     'excluded_set': 'exists h in (h0, 1/sqrt2], h0 = V(V^2-17)/34, with every square meeting {dist < h} having '
                     'sin(tilt) >= h', 'source': 'struct-extremal/FRAME_VOID_AND_MINIMIZERS.tex @ 8788a6b',
     'status': 'Team-B candidate; Team-B internal SOUND; Team-A cross-audit SOUND',
     'note': 'subset of FRAME (h > h0 > 49/80 and the open 49/80-frame lies in the open h-frame).'},
    {'id': 'VOIDBUDGET', 'level': 'L1',
     'excluded_set': 'k_w all-apex walls at h* and m1+m2 disjoint clean triangles with k_w psi* + m1 v0 + m2 v_e '
                     '> V^2-17; thresholds (k_w,m1) >= (4,0),(3,12),(2,23),(1,35),(0,46)',
     'source': 'struct-void/VOID_BUDGET.tex @ f01df2d',
     'status': 'Team-B candidate; Team-B internal SOUND; Team-A cross-audit SOUND',
     'note': 'defined by wall/triangle data, not a count-type set; no containment in a single regime is claimed '
             '(an all-apex wall could in principle be met by few squares), so every regime is taken "outside '
             'VOIDBUDGET"; the k_w <= 2 branches may be nearly vacuous (xaudit-b-struct).'},
    {'id': 'DTLCOMMON', 'level': 'L1',
     'excluded_set': 'all 17 signed angles within eps of a common theta0 with F(fold theta0) < 5 lambda(eps,1) and '
                     'V < 5 cos(fold theta0); certified (beta2, eps) ~ (7.495,0.1375),(7.689,0.0573),(7.792,0.0115),'
                     '(7.849,0) deg', 'source': 'dtl-audit/DTL_REPAIRED.tex @ 532630f (repaired wording X-COMMON-1)',
     'status': 'Team-B candidate; Team-B internal SOUND; Team-A cross-audit SOUND',
     'note': 'thin tube; its part outside FC1-uniform has fold theta0 < 7.856 deg (xaudit-b-dtl), hence '
             'tau_1 < 7.99, spread <= 2 eps <= 0.275 deg, all tilts > 7.17 deg, k = 17: inside R-D.'},
    {'id': 'H15-closure', 'level': 'H15', 'excluded_set': 'k = n(1/64 rad) <= 2',
     'source': 'hypothetical (A-JX, joint-x-decide; running)', 'status': 'NOT A RESULT'},
]

NON_EXCLUDING = [
    {'id': 'PAIR-WITNESS', 'kind': 'exact relaxation witness (fifteen-core, pinned+phase)', 'excludes': 'nothing'},
    {'id': 'TEAM-A-R01-STRUCT', 'kind': 'necessary conditions in fifteen-core class', 'excludes': 'nothing by itself'},
    {'id': 'TEAM-A-R02-O1R', 'kind': 'Lemma R: O1-extra redundant (candidate, adversary pending)', 'excludes': 'no new rows'},
    {'id': 'TEAM-B-R01-MINRED', 'kind': 'WLOG reduction for minimizers', 'excludes': 'nothing'},
    {'id': 'TEAM-B-R01-LPSUPPORT', 'kind': 'obstruction (pair-supported certificates need >= 45 pairs; none on boxes containing E1)', 'excludes': 'nothing'},
    {'id': 'TEAM-B-R01-DTLC', 'kind': 'obstruction (R_perp feasible at 93/20 near E1 tilts; repaired P4 scope)', 'excludes': 'nothing'},
    {'id': 'DTL-DRAFT audit', 'kind': 'no-go: single-direction DTL cannot certify L >= 1+sqrt(19/2) ~ 4.0822', 'excludes': 'nothing'},
]


def delta_deg_interval(d):
    unit, val = d['unit'], Fr(d['value'])
    if unit == 'deg':
        return val, val
    return deg_bounds_of_rad(val)


def implied_by(a, b):
    """requirement (delta, c) means 'n(delta) >= c'. a is implied by b iff delta_b >= delta_a and c_b >= c_a."""
    (da, ca), (db, cb) = a, b
    if cb < ca:
        return False
    if da == db:
        return True
    return delta_deg_interval(db)[0] >= delta_deg_interval(da)[1]


def feasible_for_k(band, k, rad64_lo):
    """count rules only: given k = n(1/64 rad) exactly, a requirement n(delta) >= c with delta >= 1/64 rad
    needs c <= k; one with delta < 1/64 rad can be met by squares of tilt in (delta, 1/64 rad]."""
    if band['excluded_entirely']:
        return False
    for q in band['requirements']:
        if delta_deg_interval(q['n_of'])[0] >= rad64_lo and q['at_least'] > k:
            return False
        if q['at_least'] > 17:
            return False
    return True


def build_level(level_ids):
    rules = [r for r in RULES if r['level'] in level_ids]
    betas = sorted({Fr(r['beta_deg']) for r in rules} | {Fr(0), Fr(45)})
    bands = []
    for lo, hi in zip(betas, betas[1:]):
        applicable = [r for r in rules if Fr(r['beta_deg']) >= hi]
        reqs = [(r['delta'], r['m'] + 1, r['id']) for r in applicable]
        impossible = [q for q in reqs if Fr(q[0]['value']) >= 45 and q[0]['unit'] == 'deg']
        if impossible:
            bands.append({'theta_max_open_lo': str(lo), 'theta_max_hi': str(hi), 'excluded_entirely': True,
                          'by': impossible[0][2]})
            continue
        kept = []
        for q in reqs:
            others = [p for p in reqs if p is not q]
            if any((p[0], p[1]) != (q[0], q[1]) and implied_by((q[0], q[1]), (p[0], p[1])) for p in others):
                continue
            if any((p[0], p[1]) == (q[0], q[1]) for p in kept):
                continue
            kept.append(q)
        bands.append({'theta_max_open_lo': str(lo), 'theta_max_hi': str(hi), 'excluded_entirely': False,
                      'requirements': [{'n_of': q[0], 'at_least': q[1], 'from': q[2]} for q in kept]})
    # per-k surviving theta_max bands (count rules only; FC1-5tuple/SC1 treated separately)
    rad64_lo = delta_deg_interval({'unit': 'rad', 'value': '1/64'})[0]
    Tk = {}
    for k in range(2, 18):
        feas = [feasible_for_k(b, k, rad64_lo) for b in bands]
        first = feas.index(True)
        assert all(feas[first:]), ('non-contiguous survivor bands', k)
        Tk[str(k)] = bands[first]['theta_max_open_lo']
    return {'rules': [r['id'] for r in rules], 'bands': bands, 'min_theta_max_open_by_k_count_rules_only': Tk}


from cm_kernel import trig, V, GAMMA, D_TA1, sqrt_bounds  # noqa: E402

B_CUT = '8.28'   # R-D / R-E boundary: largest beta of any L1 count rule

REGIMES = [
    {'id': 'R-A', 'name': 'fifteen-core class, F <= D',
     'definition': 'k = 2 and f(w(tau_1)) + f(w(tau_2)) <= D, outside VOIDBUDGET',
     'by_level': {'L0': 'surviving', 'L1': 'surviving (no L1 rule applies: tau_1 > 18.19 > 8.28)',
                  'L2': 'surviving', 'H15': 'EXCLUDED (hypothetical)'},
     'consequences': 'tau_1 > 18.19 deg, tau_2 > 2.41 deg (re-checked); FC1-5tuple removes NOTHING here (lemma A, '
                     'checker); FF1/RP/MP rows need tau_1 <= 8.28 and remove nothing either',
     'contains_actual_packings': 'unknown (no packing known in this class)'},
    {'id': 'R-B', 'name': 'fourteen-core class (exactly three tilts > 1/64 rad)',
     'definition': 'k = 3, tau_1 > T_3 (L0: 8.03; L1/L2: 8.28), and FC1 necessary condition '
                   'b(tau_1)+b(tau_2)+b(tau_3) <= V - e(tau_16) - e(tau_17) <= V - 2, outside VOIDBUDGET',
     'by_level': {'L0': 'tau_1 > 8.03 (and tau_4 > 0.5 deg if tau_1 <= 8.14, tau_4 > 0 if tau_1 <= 8.28)',
                  'L1': 'tau_1 > 8.28', 'L2': 'tau_1 > 8.28', 'H15': 'unchanged (tau_1 > 8.28)'},
     'contains_actual_packings': 'unknown'},
    {'id': 'R-C', 'name': 'thirteen-core class (exactly four tilts > 1/64 rad)',
     'definition': 'k = 4, tau_1 > T_4 (L0: beta_FC1 ~ 7.4516; L1/L2: 8.28), FC1 necessary condition, outside VOIDBUDGET',
     'by_level': {'L0': 'tau_1 > beta_FC1', 'L1': 'tau_1 > 8.28', 'L2': 'tau_1 > 8.28', 'H15': 'unchanged'},
     'contains_actual_packings': 'unknown'},
    {'id': 'R-D', 'name': 'moderate band with many moderately tilted squares',
     'definition': 'k >= 5, beta_FC1 < tau_1 <= 8.28, all band requirements of the level, FC1 necessary '
                   'condition, outside the DTLCOMMON tube and VOIDBUDGET',
     'by_level': {'L0': 'all of k >= 5 with tau_1 in (beta_FC1, 8.28] (FC1 condition only)',
                  'L1': 'band table L1: tau_1 <= 7.82 needs n(5.25) >= 7; <= 8.17 needs n(4.8) >= 6; '
                        '(8.17, 8.28] needs the RP rows (e.g. (8.27,8.28]: k >= 5)',
                  'L2': 'as L1 with O1 rows: (8.17,8.20] needs n(4.4) >= 5, (8.20,8.21] needs n(4) >= 5',
                  'H15': 'unchanged'},
     'contains_actual_packings': 'unknown; the single-frame box relaxation is feasible here (FC1 20-box witness)'},
    {'id': 'R-E', 'name': 'large-angle regime with at least five tilted squares (contains E1)',
     'definition': 'k >= 5, tau_1 > 8.28, FC1 necessary condition, outside FRAME (hence HALFVOID) and VOIDBUDGET',
     'by_level': {'L0': 'surviving (FRAME/VOIDBUDGET not yet counted)', 'L1': 'surviving minus FRAME, VOIDBUDGET',
                  'L2': 'as L1', 'H15': 'unchanged'},
     'contains_actual_packings': 'YES: E1 at L = U < V (k = 7, tau_1 ~ 39.805 deg). Hence R-E can never be emptied '
                                 'at L <= V; for G the target in R-E is L >= U, sharp at E1.'},
]

WITNESSES = [
    {'id': 'E1', 'kind': 'actual packing at L = U', 'data': 'archive/legacy_workspace/candidate_data.json',
     'placement': 'R-E', 'k': 7, 'tilts': '0 x10, ~36.6238 x1, ~39.8050 x6 (NOT seven at 39.8)'},
    {'id': 'E1R', 'kind': 'actual packing at L = V (Team B rational)',
     'data': 'git show 49d4f23:teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json',
     'placement': 'R-E', 'k': 7},
    {'id': 'E1V', 'kind': 'actual packing at L = V (Team B, no contacts)',
     'data': 'git show 49d4f23:teams/team-b/runs/20260922-01/struct-extremal/e1v_certificate.json',
     'placement': 'R-E', 'k': 7},
    {'id': 'W*', 'kind': 'R_perp relaxation witness at L = 93/20 (Team B DTLC); not a packing',
     'data': 'teams/team-a/runs/20260923-01/xaudit-b-dtl/inputs/witness_E1class_L465.json @ 8a8f82d',
     'placement': 'R-E (as a tilt vector)', 'blocks': 'R_perp-valid inference types above 93/20 on domains containing its fold class'},
    {"id": "W'", 'kind': 'robust R_perp witness at 93/20 with E1-class tilts (resolver xaudit-b-dtl-f1); not a packing',
     'data': 'teams/team-a/runs/20260923-01/resolve/xaudit-b-dtl-f1/robust_witness_E1tilts_L465.json @ 8a8f82d',
     'placement': 'R-E', 'blocks': 'FC1/RP3/RP4/MP6/MP7-type inferences above 93/20 on every domain meeting the '
                                   '4e-6 rad fold neighbourhood of E1 (repaired P4)'},
    {'id': 'FC1-box-W1', 'kind': 'single-frame box relaxation witness, 20 boxes, 12 at 7.5 deg and 8 at 0, L = V',
     'data': 'FIVE_CHAIN.tex section "Exactness of the mechanism"', 'placement': 'R-D (L1 band (7.46,7.73]: n(5.25) >= 7 holds)',
     'blocks': 'any argument valid on the typed box relaxation, for theta_max >= 7.46 deg with many tilts'},
    {'id': 'PAIR-WITNESS', 'kind': 'pinned+phase relaxation witness (fifteen-core); not a packing',
     'data': 'archive/.../master_parallel_audit_r2_20260922/phase_witness_certificate.json; frame (21/29, 20/29)',
     'placement': 'R-A (F = 2 f(41/29) < D, tilts atan(20/21) ~ 43.6 deg)', 'blocks': '"kill by cores"; R_core^0'},
    {'id': 'NCORE_r1', 'kind': 'exact eps-level near miss of R_core (fifteen-core, r = 1); not a packing',
     'data': 'teams/team-a/runs/20260922-01/core-row-geometry/cands/NCORE_r1.json',
     'placement': 'R-A (frames (4059/5741, 4060/5741) and (840/841, -41/841))',
     'blocks': 'R_core without vertical positions (eps = 1.36e-5 barrier); violates Theorem X by >= 1.2e-2'},
    {'id': 'N1 / s-prime witness / thm:negative square', 'kind': 'fifteen-core relaxation witnesses (N1 a near miss)',
     'data': 'replayed by adversary-struct (replay_witnesses.json @ 8a8f82d)', 'placement': 'R-A (s-prime at scale 12303/12500)',
     'blocks': 'classical relaxation R at eps; all violate Theorem X'},
    {'id': 'RP4 m=5 pattern', 'kind': 'abstract capacity pattern (not geometric)',
     'data': 'RP4_AUDIT_VERDICT.md: Vis={3}, n=(4,3,3,3) / saturated (3,3,3,3) with 5 T squares',
     'placement': 'R-D/R-E with k = 5', 'blocks': 'the eight-probe reflected abstraction at five T squares'},
    {'id': 'MP controls N6/N7/NA', 'kind': 'parameter rows failing the MP criterion',
     'data': 'mp-audit-replay threshold_scan.json', 'placement': 'R-D',
     'blocks': 'MP template beyond beta 8.178860 (six-T) / 7.828044 (seven-T)'},
]

FRONTIER = [
    {'regime': 'R-A', 'rank': 1, 'nearest_method': 'SC1/TA1 (F > D) and family C relaxation R; A-JX (R and X)',
     'how_hypothesis_fails': 'F <= D is exactly the complement of SC1; R and R_core stop at an eps = 1.36e-5 margin',
     'obstruction': 'PAIR-WITNESS (exact R_core^0 witness), NCORE_r1 (eps-level near miss), N1, s-prime witness',
     'next_result': 'A-JX certified tiling of R and X (Prop G lifts the margin to > iota = 63/8000); '
                    'live uncommitted candidates TEAM-A-R02-JX, TEAM-A-R02-JOINT-TILE, TEAM-A-R02-CORE-CORNER',
     'removes': 'the whole k = 2 slice (M1 becomes n(1/64 rad) >= 3)'},
    {'regime': 'R-B', 'rank': 2, 'nearest_method': 'RP3 row C1 (L1) / FF1 (L0)',
     'how_hypothesis_fails': 'theta_max > 8.28 (FF1: > 8.03); the criterion template certifies only up to '
                             '8.2856 (thm:four at 1/64 rad) and 8.0317 (FF1)',
     'obstruction': 'criterion limits (rp4-audit-replay and xaudit-family-F threshold scans); FC1 box witness from 7.46; '
                    'no token/pinned structure for 14 cores yet',
     'next_result': 'family A-14 (fourteen-core worker, running): TKPG-type token structure with 14 cores',
     'removes': 'the whole k = 3 slice for all theta_max > 8.28'},
    {'regime': 'R-C', 'rank': 3, 'nearest_method': 'RP4 row F1 / O1 row C1',
     'how_hypothesis_fails': 'theta_max > 8.28; same template limit 8.2856',
     'obstruction': 'same as R-B; no 13-core structure',
     'next_result': 'extension of A-14 to 13 cores, or a coupled-frame argument',
     'removes': 'the whole k = 4 slice for theta_max > 8.28'},
    {'regime': 'R-D', 'rank': 4, 'nearest_method': 'MP6b / MP7b / RP4 rows (count hypothesis fails by one square)',
     'how_hypothesis_fails': 'n(4.8) >= 6 or n(5.25) >= 7 (MP allow at most 5 or 6); beyond 8.1789/7.8280 the MP '
                             'template cannot certify',
     'obstruction': 'MP thresholds and controls N6/N7/NA; RP4 m=5 capacity pattern; FC1 20-box witness (box '
                    'relaxation feasible at 7.5 deg with 12 tilted); DTLCOMMON removes only a thin common-tilt tube',
     'next_result': 'master saturation-transfer lemma (control/MASTER_PLAN.md) or Team B m5-flow',
     'removes': 'part of the band theta_max in (7.45, 8.28], all k >= 5 (thin in theta_max)'},
    {'regime': 'R-E', 'rank': 5, 'nearest_method': 'FRAME (Team B) and FC1-5tuple',
     'how_hypothesis_fails': 'FRAME needs every frame square tilted >= 37.8 deg (E1 has axis-parallel frame squares); '
                             'FC1 min five-tuple cost of E1 is ~4.130 < U; VOIDBUDGET: E1 has k_w = 0 and 8 clean triangles',
     'obstruction': "E1 itself (actual packing at U < V); W*, W' (R_perp feasible at 93/20 near E1 tilts, repaired "
                    "P4); LPSUPPORT (no pair-supported certificate on boxes containing E1)",
     'next_result': 'none plausible at L <= V near E1; any closure must prove L >= U with an argument tight at E1 '
                    'and must use information outside R_perp',
     'removes': 'the bulk of the complement; this is where G is decided'},
]

CLOSURE = {
    'scenario': 'every packing with L <= V has k = n(1/64 rad) >= 3 (fifteen-core class empty)',
    'dependencies': ['TEAM-A-R01-STRUCT (candidate; adversary-struct SOUND with X(5) repair; verify-x5-repair pending)',
                     'TKPG (inherited-audited; fresh audit chain-audit-tkpg-ta1 pending)',
                     'TA1/SC1 only if the closure uses the F <= D filter (the live JX claim says it does not)',
                     'family C relaxation R and its direction of implication (xaudit-family-C)',
                     'A-JX non-author adversary (stage 2)'],
    'regime_removed': 'R-A only',
    'combined_with_levels': {'L0': 'k = 3 then needs tau_1 > 8.03 (FF1); k >= 4 unchanged',
                             'L1': 'k = 3 needs tau_1 > 8.28 (RP3 C1); k = 4 needs tau_1 > 8.28 (RP4 F1)'},
    'what_remains_before_G': 'R-B, R-C, R-D, R-E intersected with L in [4.5625, U); R-E contains E1 at U, so the '
                             'remaining obligation there is a sharp bound L >= U, not an exclusion at V',
    'does_not_change': ['recorded lower bound 4.5625', 'E1 placement', 'status of G (unresolved)'],
}

LIVE_NOT_INPUT = [
    {'id': 'TEAM-A-R02-JX', 'dir': 'joint-x-decide', 'claim': 'no packing at L <= V with >= 15 tilts <= 1/64 rad '
     '(CONDITIONAL on STRUCT)', 'state': 'in progress, uncommitted at 8a8f82d; not used in any union'},
    {'id': 'TEAM-A-R02-JOINT-TILE', 'dir': 'joint-lp-decide', 'claim': 'family C relaxation R infeasible with F <= D',
     'state': 'in progress, uncommitted; not used'},
    {'id': 'TEAM-A-R02-CORE-CORNER', 'dir': 'core-plus-x', 'claim': 'corner lemma excludes missing rows r in {1,2}',
     'state': 'in progress, uncommitted; not used'},
]


def _w(d):
    return trig(('deg', Fr(d)))['w']


def _bisect(lo, hi, excl, notexcl, step):
    while hi - lo > step:
        mid = (lo + hi) / 2
        if excl(mid):
            lo = mid
        elif notexcl(mid):
            hi = mid
        else:
            raise RuntimeError('undecided')
    return lo, hi


def aux_numbers():
    step = Fr(1, 10 ** 6)
    lo, hi = _bisect(Fr(745, 100), Fr(746, 100), lambda b: 2 + 3 / _w(b)[1] > V,
                     lambda b: 2 + 3 / _w(b)[0] < V, step)
    out = {'beta_FC1_deg': {'excluded_at': str(lo), 'not_excluded_at': str(hi),
                            'meaning': '2+3/w(beta) > V certified at excluded_at, < V at not_excluded_at'}}
    rows = []
    for T in ['7.46', '7.5', '7.6', '7.82', '8', '8.17', '8.28', '9', '10', '12', '15', '20', '30', '45']:
        bT = 1 / _w(T)[1]                      # lower bound of b(theta_max) at theta_max = T
        # tau_2 bound: survivors have b(tau_2) <= (V-2-b(tau_1))/2 <= (V-2-bT)/2 when tau_1 <= T
        rhs2 = (V - 2 - bT) / 2
        t2 = _bisect(Fr(0), Fr(T), lambda t: 1 / _w(t)[1] > rhs2, lambda t: 1 / _w(t)[0] < rhs2, Fr(1, 10 ** 4))[0]
        rhs3 = V - 2 - 2 * bT
        t3 = _bisect(Fr(0), Fr(T), lambda t: 1 / _w(t)[1] > rhs3, lambda t: 1 / _w(t)[0] < rhs3, Fr(1, 10 ** 4))[0] \
            if 1 / _w(0)[0] > rhs3 else Fr(0)
        rows.append({'theta_max_at_most_deg': T, 'tau2_greater_than_deg': str(t2), 'tau3_greater_than_deg': str(t3)})
    out['FC1_companion'] = {'meaning': 'for every survivor (any level) with tau_1 <= T: tau_2 > t2 and tau_3 > t3, '
                                       'from b(tau_1)+b(tau_2)+b(tau_3) <= V-2, b(tau_1) >= b(T), b(tau_2) <= b(tau_3)',
                            'rows': rows}
    return out


def main():
    derived = {}
    acc = []
    for lv in LEVELS:
        if lv['id'] == 'H15':
            derived['H15'] = {'same_count_rules_as': 'L2', 'extra': 'k <= 2 excluded'}
            continue
        acc.append(lv['id'])
        derived[lv['id']] = build_level(set(acc))
    out = {
        'schema': 'coverage-map/1',
        'producer': 'Team A worker coverage-map, run 20260923-01 wave 2',
        'inputs': {'team_a_commit': '8a8f82d', 'team_b_commit': '49d4f23',
                   'rp_tex_commit': 'c91f22d4', 'mp_tex_commit': '4973931'},
        'conventions': {
            'V': '11689/2500', 'U': 'E1 side, ~4.67553009360455 (< V)',
            'tilt': 'unsigned folded tilt in [0, 45 deg]; tau_1 >= ... >= tau_17; theta_max = tau_1',
            'n(delta)': '#{i: tau_i > delta} (strict); n(delta) <= m iff tau_{m+1} <= delta',
            'k': 'n(1/64 rad); 1/64 rad ~ 0.8952466 deg',
            'count_rule': 'E(m,delta,beta) = {tau_1 <= beta, tau_{m+1} <= delta}; every rule is "at L <= V"',
            'band_table': 'for theta_max in (lo, hi], a packing avoids every count rule of the level iff it '
                          'satisfies all listed requirements n(delta) >= c (Pareto-reduced); FC1-5tuple, SC1, '
                          'FRAME, VOIDBUDGET, DTLCOMMON, L1-bound act in addition',
            'boundary': 'closed squares, disjoint interiors, boundary contact allowed; rule inequalities non-strict'},
        'status_levels': LEVELS,
        'count_rules': RULES,
        'other_predicates': PREDICATES,
        'non_excluding_results': NON_EXCLUDING,
        'derived': derived,
        'aux_numbers': aux_numbers(),
        'regimes': REGIMES,
        'witnesses_and_no_gos': WITNESSES,
        'frontier': FRONTIER,
        'fifteen_core_closure': CLOSURE,
        'live_not_input': LIVE_NOT_INPUT,
    }
    with open('coverage.json', 'w') as fh:
        json.dump(out, fh, indent=1, sort_keys=False)
        fh.write('\n')
    print('wrote coverage.json; levels', list(derived))
    for r in out['aux_numbers']['FC1_companion']['rows']:
        print(' FC1 companion', r['theta_max_at_most_deg'], float(Fr(r['tau2_greater_than_deg'])),
              float(Fr(r['tau3_greater_than_deg'])))
    print(' beta_FC1', float(Fr(out['aux_numbers']['beta_FC1_deg']['excluded_at'])))
    for lv in ('L0', 'L1', 'L2'):
        print(lv, 'T_k:', derived[lv]['min_theta_max_open_by_k_count_rules_only'])


if __name__ == '__main__':
    main()
