# AUDIT (computational lens) — TEAM-B-R01-M5 (M5..M12)

Worker: Team B adversary `m5-flow-adv-comp` (did not author the candidate), round 20260922-01.
Status: FINAL (bounded by queue revision 2, B-20260922-001: the master's CM9, audit pending,
claims to exclude every packing with maximum tilt <= 9 deg, which contains all M5..M12 domains).
Additional compute after the resume: 11:20-12:54 on 2026-09-23, at most 8 processes.

Audited objects: `teams/team-b/runs/20260922-01/m5-flow/` at producer commit **`cca7218`**.
Every producer `.py`, `.tex` and certificate `.json` is byte-identical at `cca7218` and at the
current `HEAD` (`86ce301`); between them only `REPORT.md` and `claim.json` changed (the analytic
adversary's coverage-example repair). All producer code was run only in temporary copies
(`git show <commit>:<path>`), never in the producer's directory.

Analytic lens: delivered separately (`m5-flow-adv-proof/AUDIT.md`, SOUND-WITH-REPAIR). I read it
for cross-reference only; every verdict below rests on my own code and runs.

## Verdicts

| item | object | verdict |
|---|---|---|
| 1 | case enumeration (patterns, pair vectors, monotone pruning) | **SOUND** |
| 2 | box tests (walls, J-radii, pins/chain, line budgets, midpoint gap, shaving, dense probes incl. wall-aware) | **SOUND** (every case of every level independently re-refuted) |
| 3 | replay of the producer's scripts | **SOUND** — all 130 certificate JSONs replayed, all identical |
| 4 | m = 10 obstruction witness | **SOUND** |
| 5 | `test_lb_soundness.py`, `test_dense_soundness.py` | **SOUND-WITH-REPAIR** (meaningful, but blind to two unsafe mutations; see 5) |

No FALSE verdict: no missing case, no case the producer marks refuted that my code cannot
refute, no replay mismatch. Remaining gap (common mode): my code implements the same lemmas of
`M5_THEOREM.tex` (D1-D3, F1-F4, Lemma radii, Lemma g, Lemma gap, Lemma dense, pair reduction,
the J-universe of runs of 2..4 lines); an error in a lemma would be shared. Those are the
analytic adversary's object. The result is a relaxation refutation, conditional on D1-D3.

## Independent code (no producer import, stdlib only)

- `adv_kernel.py` — own pi (Machin, certified), own sin/cos (Taylor + Lagrange remainder), own
  outward rounding. Re-verifies the producer's stored free choices (delta, beta, H, S) and
  derived rationals (a, b, E, Z_H, Z_R) against hypotheses (H) of the tex for all 13 rows;
  recomputes the phase window [c_-, c_+] (equal to the stored one), lRin = ell_R(w_delta^-)/2,
  lRout = ell_R(w_beta^+)/2, w_delta^-, w_beta^+.
- `adv_patterns.py` — case enumeration WITHOUT pruning (every multiset of extras is generated
  and tested); `adv_counts.py`, `adv_compare_sets.py` — comparisons (Task 1).
- `adv_box.py` — box refuter (Task 2): exact Fractions for every discard; floats only choose
  which exact inequality to try. `adv_run.py` — driver.
- `adv_obs10.py`, `adv_obs10_box.py` — m = 10 witness (Task 4).
- `adv_replay.py`, `adv_replay_rest.py`, `adv_replay_short.py`, `adv_replay_summary.py` —
  replays of the producer's scripts and the merged coverage list (Task 3).
- `adv_probe_producer.py`, `adv_mutants.py` (producer's code), `adv_selftest.py`,
  `adv_selftest_mutants.py`, `adv_selftest_tight.py` (my code) — soundness harnesses and
  negative controls (Tasks 2 and 5).
- `adv_m5_abstraction.py`, `adv_m5_constants.py`, `adv_e1.py` — M5 combinatorics, (N1)-(N5)
  margins, E1 control.

## Item 1 — case enumeration: SOUND

Definitions re-derived from the tex (`adv_patterns.py` docstring): J(T) is a run of consecutive
merged lines of length >= 2 containing a q- and an r-line; pinned squares have
J(P1) >= {r3,q1}, J(P2) >= {r2,q2}, J(P3) >= {r1,q3} and the pin filter (L in J needs
dist([Pm,Pp], LINT[L]) < lRin, L not in J needs maxdist >= lRout); cap(L) = max n >= 0 with
H(n + n_H(L)) + R n_R(L) < V (<= V if n_R = 0); cases = pair vectors a in Z_{>=0}^7 with
sum 17 - m and a_{k-1} + a_k <= cap(L_k).

Results (`logs/counts.log`, `counts.json`, `logs/compare_sets.log`):
- **Counts**: all 55 (row, m) levels the producer certifies (F1-F13 at m = 6..9; F1 at m = 10,
  11, 12) reproduced exactly, patterns and cases, e.g. F1 m = 12: 159,465 patterns / 384,724
  cases; F13 m = 9: 3,883 / 7,063; m = 6 counted as the producer does (no pin filter, distinct
  line-count vectors): 104 / 104 in every row.
- **Sets**: at F1 m = 6, 7, 8 and F13 m = 8 my unpruned lists are identical — pattern by
  pattern, with capacities and pair vectors — to `certify_shave.patterns` (pruned) and
  `certify_refined.patterns` (plain): F1 m = 7 380 patterns / 449 cases, F1 m = 8 1,616 / 2,492,
  F13 m = 8 1,484 / 2,310. F1 m = 6 without pin filter is identical to `certify_m6.patterns` and
  to the stored list in `certificate_m6_F1.json` (104).
- **Monotone pruning** (`certify_shave.patterns`): a partial multiset is discarded iff
  `max_A(caps) < 17 - m` with the FINAL m. Valid: adding an extra only increases n_R, cap is
  nonincreasing in n_R, max_A is monotone in the caps, and the feasible pair-vector sums form
  a down-closed set {0..max_A}. Empirically it discarded nothing that survives (sets equal where
  compared; counts equal everywhere). More importantly, Item 2 re-refutes MY unpruned lists at
  every level, so no verdict depends on the producer's pruning.
- **Universe**: the producer's J-universe is "every run of 2..4 lines" (justified in
  `certify_m5.py` only by "five lines span 2S >= 1"). My exact geometric universe (runs with
  min_c span < 2 lRin) is a subset in every row: all five 4-line runs are impossible (margin
  >= 0.0397), so the producer's case lists are strict supersets of what can occur (e.g. F1
  m = 12: 242,190 geometric cases of 384,724). Over-coverage is harmless.
- M5 (m <= 5) abstraction (`adv_m5_abstraction.py`): m = 3, 4 no survivor; m = 5: 4 survivors
  (8 labelled), each with split tails, in every row and both universes; F1 labelled m = 6 count
  552. (N1)-(N5) margins recomputed (`adv_m5_constants.py`, minimum margin 0.009755 at F12).

## Item 2 — box tests: SOUND

`adv_box.py` implements, per case, the necessary conditions below (each cited to the tex lemma
it comes from) on boxes of centres x_T, with exact Fractions:
- walls: w_delta^-/2 <= x_T <= V - w_delta^-/2; width w_T <= W(x_T) = min(w_beta^+, 2x_T,
  2(V - x_T)) (wall-aware everywhere);
- J-membership: L in J(T) => min over the box and phase window of |x_T - L| < lRin; L not in
  J(T) => max >= lRout;
- pins and chain: Pm_k <= x_Pk <= Pp_k, x_P2 - x_P1 >= b, x_P3 - x_P2 >= b;
- line budget: H n_a(L) + sum_T lam_T(L) <= V, lam_T = lower bound of
  g(W, u) = min(1, (W - 2u)/(W^2 - 1)) (u < 1/2, else 0) over the box, raised to R if L in J(T);
- midpoint gap (m >= 7): if the midpoint of two consecutive pinned squares lies strictly inside
  gap k for all boxes/phases: H a_k + 2 g(w_beta^+, largest half-distance) + others <= V;
- dense probes (m >= 10): 7 probe points strictly inside each gap for every phase,
  H a_k + sum_T lam_T(s) <= V, raised to R only if BOTH gap lines are in J(T);
- shaving: a slice is discarded only when `dead()` proves it empty by one exact inequality.

g is nonincreasing in W on (1, sqrt 2] (dg/dW = -((W - 2u)^2 + 1 - 4u^2)/(W^2 - 1)^2 < 0 for
u < 1/2) and in u, so upper bounds on W and on the offset give lower bounds. Wall pieces
(x <= w_beta^+/2, W = 2x): for x <= L (e <= L1, L2 < 1), f(x) = g(2x, L2 - x) is 0 while
L2 - x >= 1/2 and then min(1, (4x - 2L2)/(4x^2 - 1)), whose derivative
-4((2x - L2)^2 + 1 - L2^2)/(4x^2 - 1)^2 is < 0, so the minimum over [a, e] is
min(f(a), f(e)); for x >= L2, f(x) = min(1, 2L1/(4x^2 - 1)) then 0, nonincreasing. Otherwise
the piece is subdivided with the decoupled bound g(min(w_beta^+, 2e), max corner distance).

Re-certification (`results/*.json`; `python adv_run.py full ROW M 8`): **every case of every
level**, far beyond the requested sample, all refuted, zero disagreements:

| level | cases | refuted |
|---|---|---|
| F1-F12, m = 6 / 7 / 8 / 9 (each row) | 104 / 449 / 2,492 / 11,961 | all |
| F13, m = 6 / 7 / 8 / 9 | 104 / 447 / 2,310 / 7,063 | all |
| F1, m = 10 (dense) | 49,610 | all |
| F1, m = 11 (dense) | 156,669 | all |
| F1, m = 12 (dense) | 384,724 | all |
| seeded samples F1 m = 9..12 (2,500 each, seed 20260923+m) | 10,000 | all |

Total 780,999 distinct cases (the complete producer case lists, regenerated by my own
enumerator), each refuted by my code at the root (after at most one shave; max nodes 1).
Wall time for F1 m = 12: 1,819 s with 2 processes. m = 6 uses the M6 system (no pin filter, no
midpoint probes; cases are distinct line-count vectors, one representative pair vector each,
which is exact because without midpoint/dense probes the tests depend on a only through the
line counts).

Controls of my own code:
- `adv_selftest.py` (actual 1D configurations: rational Pythagorean tilts, true chain gaps, real
  phase, actual J-sets, a grown greedily under the ACTUAL budgets): F1 2,000 lower-bound checks
  and 150 end-to-end instances (seed 777; reproduced line for line by the unmutated control of
  `adv_selftest_mutants.py`); F13 1,000 and 60 (`logs/selftest.log`; that run's seed was not
  recorded); `dead()` never kills the point box or random boxes containing it, `shave()` keeps
  the point, `refute()` never succeeds.
- `adv_selftest_mutants.py` (six unsafe mutations of `adv_box`, same draws; unmutated
  control passes; `selftest_mutants_F1.json`): the spread-tilt self-test catches 4 of 6
  (`mid_min_corner`, `lRout_large`, `chain_b_plus`, `dense_raise_either`) but MISSES
  `G_plus1pct` (chord bound 1% too large) and `wall_left_end` (monotone wall piece at the wrong
  endpoint). Reason: random tilts leave slack between the actual width w and w_beta^+.
  Repair (done): `adv_selftest_tight.py` uses TIGHT configurations (rational tilt with
  w_beta^+ - w < 1e-12, centres touching a wall so W(x) = w, the actual centre at a box
  corner, the actual line at the far end of the target). Controls sound for F1 and F13 (4,000
  draws each, 3,969 / 3,972 with lb > 0) with tightness min(actual/lb) = 1.000000000000 (the
  bound is attained, never exceeded), and all three lower-bound mutants (`G_plus1pct`,
  `wall_left_end`, `mid_min_corner`) are caught in both rows (`logs/selftest_tight.log`).
- `adv_obs10_box.py`: on the producer's m = 10 witness my refuter does NOT refute the case
  without dense probes (point box alive, point kept by shaving, bisection reaches a box of
  width < 1e-9 after 75 nodes: `refute() -> False`), and refutes it with dense probes (1 node).

## Item 3 — replay of the producer's scripts: SOUND (complete replay)

Temporary copies; JSON compared byte for byte with the committed bytes.
- `replay_small.json` (13 jobs, 46.6 min, 1-5 processes): `certify_m5.py` (379 s),
  `certify_m6.py F1` (761 s), `F13` (86 s), `certify_refined.py F1 7 8 12` (25 s),
  `certify_shave.py F1 7` (26 s), `F13 8` (57 s), `F1 8 1 3` (40 s), `F7 9 0 2` (264 s),
  `certify_dense.py F1 10 3 6` (435 s), `certify_dense2.py F1 11 5 12` (594 s),
  `check_obstruction_m10.py` (35 s), `test_lb_soundness.py` (14 s), `test_dense_soundness.py`
  (81 s). All exit 0 with their PASS lines; all JSON identical — shave/dense/dense2 raw,
  `certify_m5/m6/refined` only after CRLF->LF (they write in Windows text mode; minor
  reproducibility repair: `newline='\n'`).
- `replay_dense2m12.json`: `certify_dense2.py F1 12 k 28` for **all 28 chunks k = 0..27**,
  5 processes, 66.1 min wall (18,485 s summed), every chunk exit 0 and "all refuted: True",
  every JSON raw byte-identical.
- The remaining 92 certificate files, in FRESH directories containing only the producer's
  `.py` files from `cca7218` (so a script that fails to write cannot leave a stale committed
  JSON behind), compared with `git show cca7218:` bytes:
  `adv_replay_rest.py` (5 processes, longest first, start deadline 70 min; 73 jobs run, 21,837 s
  summed job wall; certify_m6 F2-F12, certify_shave m = 9 all chunks of all rows except F7 chunk 0 (in the
  small set), certify_dense
  F1 10 chunks 0,1,2,4,5, certify_dense2 F1 11 chunks 0-4,6-11, certify_shave m = 8 rows F2-F12,
  certify_refined F1 7 chunks 0-5; 18 short jobs not started before the deadline; I stopped its
  last job, a duplicate of refined chunk 6, at 12:54 for the time budget) and
  `adv_replay_short.py` (3 processes, 41.7 min, all 36 short jobs: certify_refined F1 7 chunks
  0-7, 9-11, certify_shave m = 7 rows F2-F13, m = 8 rows F2-F12 and F1 chunks 0, 2).
  Every run exit 0 (the scripts assert that every case is refuted; never run with `-O`).
- **Merged result** (`adv_replay_summary.py` -> `replay_summary.json`): of the **130**
  certificate JSONs committed at `cca7218`, **130 replayed, exit 0, identical**: 104 raw
  byte-identical, 26 identical after CRLF->LF only (`certificate_m5.json`, the 13
  `certificate_m6_*.json`, the 12 `refined_F1_m7_c*of12.json`). Failed/mismatch: none. Not
  replayed: none.
- Runtimes (loaded 16-core machine, other workers active): certify_m6 F2 1,097 s, F3 504 s;
  certify_refined F1 7 chunks 134-1,135 s (chunk 8: 25 s); certify_shave m = 9 chunk ~250-300 s;
  certify_dense F1 10 chunk ~310-435 s; certify_dense2 F1 11 chunk 508-747 s, F1 12 chunk
  544-751 s.

## Item 4 — m = 10 obstruction: SOUND

`adv_obs10.py` (own kernel, own tests, no producer import; centres read from
`check_obstruction_m10.out` and also rebuilt from the tex recipe):
- pattern P1 {r3,q1}, P2 {r2,q2}, P3 {r1,q3}, 4 x {q0,r3}, 3 x {q3,r0} survives in both
  universes with caps (1,1,3,3,3,3,1,2); a = (0,0,3,0,3,0,1) is an admissible pair vector;
- all 105 non-dense tests hold at the point, minimum slack 0.000400 (pin of P1), for the
  producer's centres and for my recipe (extras differ by 7e-41);
- dense probes: 4 of 49 violated; worst excess 0.089666 in gap (q0, r3) at s = 0.983742
  (exact value in `logs/obs10.log`), matching the producer's statement.
So the M6-M9 system is genuinely feasible at m = 10 (a relaxation witness, not a packing) and
the dense probe refutes it. (The analytic adversary finds 0.139 at s = 0.9908 on a finer grid;
consistent — the fixed probe is not the worst point.) `adv_obs10_box.py` confirms both
directions with my box refuter (Item 2).

## Item 5 — the producer's soundness tests: SOUND-WITH-REPAIR

Meaningful: both tests sample ACTUAL one-dimensional configurations (actual tilted squares with
rational Pythagorean tilts, actual chords, actual J-sets at an actual phase, pair vectors grown
under actual budgets) and assert that the lower bounds / box tests never exceed the actual
quantities. The unmutated copy passes all four tests below (control U0).

Negative controls (`adv_mutants.py`; one bound mutated in the UNSAFE direction in a temporary
copy; T1 = `test_lb_soundness.py`, T2 = `test_dense_soundness.py`, T3/T4 = my harness
`adv_probe_producer.py` on the producer's code, rows F1/F13; C = caught, - = missed):

| mutant | T1 | T2 | T3 | T4 |
|---|---|---|---|---|
| U0 none (control) | - | - | - | - |
| U1 chord bound g 1% too large | C | - | C | C |
| U2 middle piece uses smallest corner offset | C | - | C | C |
| U3 monotone wall piece at wrong endpoint | C | - | - | - |
| U4 J-out radius too large | - | C | C | C |
| U5 J-in radius too small | - | C | C | C |
| U6 chain gap b + 0.01 | - | C | C | C |
| U7 dense2 raise to R if ONE gap line in J | - | C | C | C |
| U8 dense2 A count of the wrong gap | - | C | C | C |
| U9 probe bound with smallest corner offset | C | - | C | C |
| U10 midpoint probe with smallest half-distance | - | - | C | C |
| U11 line budget one A square too many | - | C | C | C |
| U12 dense probes partly outside the gap | - | C | - | C |
| U13 probe bound with smallest width | C | C | C | C |
| U14 line budget with H = 1 (wrong for rows with H < 1) | - | - | - | C |
| U15 midpoint probe accepted outside the gap | - | C | C | C |

Every mutant is caught by at least one test, but **two unsafe mutations pass BOTH producer
tests**: U10 (box-direction error in the midpoint probe: the tests evaluate points, where the
smallest and largest half-distance coincide) and U14 (both tests are hard-coded to row F1,
where H = 1). Repair: run the tests for every row (at least F1, F6, F13) and on random boxes
containing an actual point, as `adv_probe_producer.py` does. This does not affect the
certificates: the unmutated code passes, and Item 2 re-refutes every case independently.
My harness T3/T4 also has a blind spot (U3 missed, for the same slack reason as in my own
self-test; T1 catches it), so no single test suffices; the union of T1-T4 catches all 15.
For my own code the analogous gap was closed by the tight self-test (Item 2).

## E1 negative control

`adv_e1.py`: E1 (60-digit archive data and the exact rational packing
`lp-branch/e1_rational_at_V.json`) has 7 tilts certainly > beta_k in every row F1-F13, so it lies
outside every excluded domain (all tilts <= beta_k). No conflict.

## What was not done / not replayed

- Producer scripts: nothing (130/130 certificate JSONs replayed identically, plus
  `check_obstruction_m10.py` and both producer tests).
- My own full re-certification covers every case of every level (Item 2); nothing omitted.
- Self-test mutant runs were done for row F1 only (`adv_selftest_mutants.py`); the tight
  self-test covers F1 and F13; the producer-mutant table covers F1 (T3) and F13 (T4).
- Lemma-level independence: not in scope (analytic lens); see the common-mode remark above.

## Replay commands (from this directory; Python 3.12 stdlib)

```
python adv_kernel.py                       # 13 rows OK
python adv_counts.py                       # COUNTS OK: 55 levels match (8 procs, ~10 min)
python adv_compare_sets.py REPLAY_COPY     # SETS OK (imports the producer copy for comparison only)
python adv_run.py full ROW M 8             # results/ROW_mM_full.json, exit 0 iff all refuted
python adv_run.py sample M 8               # seeded samples F1 m = 9..12
python adv_obs10.py ; python adv_obs10_box.py
python adv_m5_abstraction.py ; python adv_m5_constants.py ; python adv_e1.py
python adv_selftest.py F1 2000 150 777 ; python adv_selftest.py F13 1000 60 SEED
python adv_selftest_mutants.py F1 2000 150 777 7   # control OK; 4 of 6 mutants caught (~20 min)
python adv_selftest_tight.py 4000 4242            # TIGHT SELFTEST OK (seconds)
python adv_replay.py REPLAY_COPY 5 105 small|dense2m12
python adv_replay_rest.py FRESH_TEMP_DIR 5 70 ; python adv_replay_short.py FRESH_TEMP_DIR2 3
python adv_replay_summary.py               # 130 certificates, 130 replayed identical, none missing
python adv_mutants.py REPLAY_COPY WORK_DIR 4
```
