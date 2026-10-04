"""retro: writes prereg.json ONCE (refuses to overwrite). Version make_prereg_v1. Run before any campaign CPU."""
import hashlib, json, math, os, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'prereg.json')
if os.path.exists(OUT):
    raise SystemExit('prereg.json exists; never overwritten')
U = 4.675530093604551
S = lambda n: math.sqrt(n / 17)
G28 = 3 + 2 * math.sqrt(2)
NEW28 = 5.82444461667405
PREV29 = 5.93434180499654
NEW29 = 5.93383346267692
smoke = json.load(open(os.path.join(HERE, 'smoke', 'smoke_n28_result_v1.json')))
ledger = json.load(open(os.path.join(HERE, 'cpu_ledger.json')))
PINNED = ['retro_search_v1.js', 'lib/core_v1.js', 'slp_polish_n_v1.js', 'retain_n_v1.js', 'campaign_v1.py',
          'exact_admit_n_v2.py', 'verify_rational_packing_n_v2.py', 'inputs/reference_U.json', 'inputs/verify_rational_packing.py']
sha = lambda p: hashlib.sha256(open(os.path.join(HERE, p), 'rb').read()).hexdigest()
recs = smoke['records']
pre = {
 'id': 'TEAMB-RETRO-PREREG-v1',
 'task': 'B-20260923-004 rev 8 (RETRO known-answer calibration; design construction-1 with both judges\' required changes)',
 'label': 'verification/infrastructure, zero exclusion content (no statement about s_17; nothing here is a lower-bound or exclusion claim)',
 'written_utc': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
 'written_before_any_campaign_cpu': True,
 'question': 'Can the pinned free route (cons-free B1 route, n-generic port retro_search_v1.js, bit-identical at n = 17) rediscover, from random starts at a budget comparable to Team B n = 17 campaigns, a recent record that others found starting from randomness?',
 'controls_passed_before_prereg': {
   'a': 'controls/control_a_result_v1.json: 20/20 B1 records + 3/3 CMP1 (in-run SLP) replayed bit-identically at n = 17',
   'b': 'controls/control_b_result_v1.json and control_b_result_v2.json: versioned verifier byte-identical to the master verifier on E1V, 5 exported packings, SAC17 file, float input (with and without --require-improvement); q2 and rat unit tests',
   'c': 'controls/control_c_result_v1.json: E1 exact in K; reference polynomial vanishes exactly at L_E1 (L_E1 = U); decimal E1 through the rational verifier is INPUT_REJECTED (format, not geometry)',
   'd': 'controls/control_d_result_v1.json: SAC17 full pose choices rejected with exactly one conflict each: -2atan(1/50000) -> (7,15); +2atan(1/50000) -> (3,15)',
   'e': 'controls/control_e_result_v1.json: retention negative control (direct, both thresholds; and end to end through the runner)',
   'f': 'controls/control_f_result_v1.json: n = 10 synthetic record at 3 + 1/sqrt2 - 1e-12 compares less (exact Q(sqrt2)) and fails geometry; 9/9 n = 10 starts reach s(10) after SLP'},
 'blindness': {'rule': 'Only the scalar thresholds below are used. No figure, SVG, coordinate file or explore-group view of the n = 28 / n = 29 records is opened before the campaign(s) and their exact admission end. Any viewing is recorded here in the report.',
               'status_at_prereg': 'intact (SOURCES.md)'},
 'n_scaling_rule': {
   'principle': 'cons-free B1 settings unchanged except where a parameter is a side length; side-length parameters are scaled by sqrt(n/17) (constant initial density), the SLP trigger margin is anchored at the previous record. No record geometry is used.',
   'L0': '4.90 * sqrt(n/17)', 'polishBelow': '4.76 * sqrt(n/17)', 'slpBelow': 'T_prev(n) + (4.70 - U_float) * sqrt(n/17)  (= 4.70 at n = 17)',
   'retainThr': 'float(T_prev(n))', 'grid': 'grid_v1 dims rule (retro_search_v1.js header; reproduces cons-free at n = 17)',
   'unchanged': 'moveset v1, mode cont, maxIter 3000, delta0 0.03, deltaMin 2e-5, mbh 40/12 (cut 1e-3), maxMin 1500, etol 1e-20, etolPolish 1e-24, largest-hole grid 36x36, SLP 300 iterations'},
 'smoke': {'file': 'smoke/smoke_n28_result_v1.json', 'seeds': [92801, 92802, 92803], 'completed_starts': len(recs), 'cpu_s': smoke['cpu_seconds_completed'],
           'wall_all_calls_s': smoke['wall_seconds_all_calls'], 'mean_cpu_per_start_s': smoke['cpu_seconds_completed'] / len(recs),
           'max_cpu_per_start_s': max(r['cpu_ms'] for r in recs) / 1000, 'mean_evals': sum(r['evals'] for r in recs) / len(recs),
           'max_evals': max(r['evals'] for r in recs), 'max_minimizations': max(r['minimizations'] for r in recs),
           'best_float_L_slp': min(r['L_slp'] for r in recs if r['L_slp'] is not None),
           'note': 'smoke seeds are not campaign seeds; smoke outputs are not counted in any rate; 1 start per family was cut by the smoke budget'},
 'caps_from_smoke': {'maxMin': 1500, 'maxEvals': 8e6,
   'reason': 'maxMin 1500 is the pinned cons-free cap and never bound in the smoke (max 1197 minimizations); maxEvals 8e6 = 2.08 x the smoke maximum 3.85e6 bounds runaway starts without binding any smoke start. Expected campaign CPU = 300 x 17.8 s = 1.5 CPU-h.'},
 'pinned_files': PINNED,
 'pinned_sha256': {p: sha(p) for p in PINNED},
 'instances': {
  'n28': {
   'run': True, 'n': 28, 'role': 'PRIMARY',
   'thresholds': {'previous_record': {'value': '3 + 2*sqrt(2)', 'float': G28, 'who': 'Frits Goebel, early 1979', 'sources': 'SOURCES.md items 2 and 3'},
                  'new_record': {'value_decimal': '5.82444461667405', 'who': 'David Ellsworth, December 2025, starting from randomness', 'sources': 'SOURCES.md items 1 and 2'},
                  'HIT': 'an exact rational packing of 28 closed unit squares (disjoint interiors, contact allowed) with L < 3 + 2 sqrt 2, decided exactly: exact_admit_n_v2.py --reference q2:3,2 (own check) AND verify_rational_packing_n_v2.py --n 28 --reference q2:3,2 PASS with comparison less; L < 3 + 2 sqrt2 <=> L < 3 or (L - 3)^2 < 8',
                  'REDISCOVERY': 'a HIT whose float side (L_slp if SLP ran, else L_repaired) is <= 5.82444461667405 + 1e-6 = %r' % (NEW28 + 1e-6),
                  'GOEBEL_LEVEL': 'float side within 1e-9 of 3 + 2 sqrt2 (recorded, not a HIT)'},
   'families': [{'family': 'uniform', 'seed': 2801}, {'family': 'grid', 'seed': 2802}, {'family': 'insert', 'seed': 2803}],
   'starts_per_family': 100, 'total_seeds': 300, 'rng': 'makeRng(seed, k), k = 0..99 (xoshiro128** seeded by splitmix32; cons-free)',
   'params': {'L0': 4.90 * S(28), 'polishBelow': 4.76 * S(28), 'slpBelow': G28 + (4.70 - U) * S(28), 'retainThr': G28, 'maxMin': 1500, 'maxEvals': 8e6},
   'processes': 3, 'per_call_safety_timeout_s': 900,
   'session_cpu_before_s': ledger['total_before_prereg_cpu_s'], 'guard_session_cpu_s': 12600,
   'guard_rule': 'no new start is launched once session CPU (all items, cpu_ledger.json) + completed campaign CPU >= 12600 s (3.5 CPU-h); leaves >= 1800 s for exact admission under the 14400 s hard stop'},
  'n29': {
   'run': False, 'n': 29, 'role': 'CONDITIONAL, WEAK (the page says the new record is similar to the Gensane-Ryckelynck April 2004 packing and was optimized from Schadt\'s)',
   'condition': 'runs (flip decided by this rule, recorded in cpu_ledger.json; no other change) only if after the n28 campaign AND its exact admission the session CPU is <= 7200 s; its guard_session_cpu_s is 13500',
   'thresholds': {'previous_record': {'value_decimal': '5.93434180499654', 'who': 'Gensane and Ryckelynck, April 2004', 'sources': 'SOURCES.md items 2 and 3 (5.934+)'},
                  'new_record': {'value_decimal': '5.93383346267692', 'who': 'Schadt Dec 2025 (5.93388579981302, starting from randomness), optimized by Ellsworth Dec 2025'},
                  'HIT': 'exact rational packing of 29 squares with L < 593434180499654/10^14 (the published decimal truncated, so a HIT is below the true previous record): --reference rat:593434180499654/100000000000000',
                  'REDISCOVERY': 'a HIT with float side <= 5.93383346267692 + 1e-6'},
   'families': [{'family': 'uniform', 'seed': 2901}, {'family': 'grid', 'seed': 2902}, {'family': 'insert', 'seed': 2903}],
   'starts_per_family': 100, 'total_seeds': 300,
   'params': {'L0': 4.90 * S(29), 'polishBelow': 4.76 * S(29), 'slpBelow': PREV29 + (4.70 - U) * S(29), 'retainThr': PREV29, 'maxMin': 1500, 'maxEvals': 8e6},
   'processes': 3, 'per_call_safety_timeout_s': 900, 'guard_session_cpu_s': 13500,
   'weight': 'reported separately; does not change the R verdict (n28 only)'}},
 'exact_admission': {
   'scope': 'every retained record (FROZEN: float side < threshold; NEAR: within 1e-6 above or a residual in (-1e-9, 0)) of the SLP stage (and of the repaired stage when no SLP output exists), plus the best record per family and overall; decided with exact_admit_n_v2.py (own exact check and versioned verifier). If the records to admit would exceed the remaining CPU under the hard stop, they are admitted in order of increasing float side and the rest are listed as retained, undecided.',
   'tool': 'exact_admit_n_v2.py --n N --reference REF --rediscovery X'},
 'counts_and_rates': {
   'raw_counts': 'per instance and family: starts, ok, float side classes (<= new + 1e-6; < previous; previous level within 1e-9; others), exact HITs, exact REDISCOVERYs, evaluations, minimizations, CPU',
   'rate_per_1e8_eval_equivalents': 'count / (sum of evaluations x w_n) x 1e8, w_n = C(n,2)/C(17,2) (pair-count ratio; 378/136 = 2.779 at n = 28); the measured CPU-per-evaluation ratio (smoke vs control a, 2.28) is reported as a secondary weight',
   'n17_E1_rate_same_binary': {'source': 'cons-obst CMP1 (cons_free_search.js bd7db178 with B1 settings and in-run SLP; the same binary, replayed bit-identically by retro_search_v1.js in control a)',
                               'U_level_hits': 56, 'evaluations': 740381494, 'starts': 822, 'rate_per_1e8_evals': 56 / 740381494 * 1e8, 'rate_per_start': 56 / 822,
                               'definition': '|L_slp - U_float| <= 1e-9 (equivalently <= U + 1e-6: also 56)'},
   'normalised_rate': 'rate_n (per 1e8 eval-equivalents) / 7.5637; also per start relative to 56/822',
   'intervals': 'exact Poisson (Garwood) 95% intervals for counts'},
 'decision_rule': {
   'basis': 'n28 only (primary). n29, if run, is reported separately and labelled weak.',
   'R1': 'at least one exact HIT at n = 28 (subcases R1a: with REDISCOVERY; R1b: HIT only): the pinned route finds a real improvement of a 1979 record from random starts at budget B = 300 starts (~1.5 CPU-h); "the route is powerful at this budget". Construction may then be treated as maintenance-only subject to a MASTER decision; nothing is posted.',
   'R2': 'no exact HIT, but at least one apparent float improvement (FROZEN, float side < 3 + 2 sqrt2) or undecided near-threshold record: an ambiguous outcome, recorded only; exact follow-up is a master decision.',
   'R3': 'no exact HIT and no apparent float improvement: "not found at budget B" - a record only; no automatic next step (no DC17 CPU, no budget increase); the next step is a master decision. Budgets of Schadt / Ellsworth are unknown, so R3 cannot be read as blindness of the route.',
   'never': 'no outcome says anything about s_17; under R1 do not write that the n = 17 null is calibrated complete'},
 'stop_rules': 'budget exhaustion (guard / 4 CPU-h hard stop including controls), or a control failure (fix as a versioned file, no results). No early stop otherwise. No automatic scaling or repeat.',
 'out_of_scope': 'Any n = 28/29 packing better than the public records is recorded only; nothing is posted or sent anywhere without the user\'s decision.'
}
with open(OUT, 'x', encoding='utf-8', newline='\n') as f:
    json.dump(pre, f, indent=1)
print(hashlib.sha256(open(OUT, 'rb').read()).hexdigest())
