# Team B construction rules, version 2 (queue B-20260923-004 revision 2)

Supersedes the FREEZE and provenance parts of `../20260923-01/CONSTRUCTION_RULES.md`
for every construction batch started from 2026-09-23 (evening) on. All other
rules there (independence labelling, actual-square exports, campaign schema,
master verifier, no lower-bound inference) still apply. Reason: the master's state
review at `4c58761` (`research/master/state-review-20260923/REPORT.md`,
"Construction search: actual work and limitations").

## 1. Retention instead of a tolerance gate (replaces the old FREEZE trigger)

- There is NO `L < U - 1e-9` (or any other tolerance) gate. Every configuration
  whose float side is below the float value of U (4.67553009360455...) is an
  APPARENT IMPROVEMENT and is retained, whatever its residuals.
- Every configuration with float side in [U, U + 1e-6] or with any residual in
  (-1e-9, 0) is an UNCERTAIN NEAR-THRESHOLD case and is also retained.
- Retained means: written immediately to `FROZEN/` (apparent improvements) or
  `NEAR_U/` (near-threshold cases) with the numeric original (all digits
  produced), residuals, seed / RNG state, runner and algorithm hash, source
  commit and batch; the numeric original is never overwritten by a repair.
- Exact decision: rational (or algebraic) reconstruction as a SEPARATE file,
  checked by the master verifier (`--require-improvement` for apparent
  improvements) and by an independent exact check; the admission comparison is
  against the algebraic U (`reference_U.json`), never a decimal.
- Negative controls (mandatory, once per runner version): inject a synthetic
  record with float side U - 1e-12 and one at U + 5e-7 into the runner's
  retention path and show both are retained; record the control output.

## 2. Provenance and reproducibility

- Pin, per batch: sha256 of every executable file used (runner, polish,
  exporter), an algorithm version string, seeds and RNG state, the iteration
  budget, and the stopping reason.
- Prefer deterministic iteration budgets. A wall-clock-limited batch must say so
  in its record ("wall-clock experiment; prefix-reproducible only"); a replayed
  prefix does not make the whole campaign reproducible.
- Never change a runner file in place after a batch that used it: version it
  (e.g. `deep_polish_v2.js`) and record which batches used which version.
- Raw logs kept outside Git need a hash manifest AND enough committed
  generation records (seeds, budgets, per-start best values) to reproduce the
  reported numbers; say explicitly what is not available.

## 3. Restricted classes and free routes

- Any tilt bound, class or stratum constraint that is not an accepted theorem is
  a LABELLED restricted experiment, never an exhaustive constraint. Accepted at
  queue revision 4: CM9 (max tilt <= 9 deg excluded at L <= V), F15 (>= 15 tilts
  <= 1/64 rad excluded), WP147 (s_17 >= 147/32). H16-R3 is audited by both teams
  but awaits master review.
- Keep at least one free (unrestricted) construction route active.
- Do not repeat identical seed campaigns without a new mechanism.

## 4. Handoff

Any exact improvement: immutable commit handed to Team A's
`teams/team-a/runs/20260923-03/resolve/adversary-admit-f0/repaired/admit_indep_R2.py`
(sha256 `6549fc62...87ae`, see Team A `CANDIDATE_CHECK_TOOL.md`) plus a non-author
Team B audit and master review. A certified improvement refutes G; OPT stays open.
