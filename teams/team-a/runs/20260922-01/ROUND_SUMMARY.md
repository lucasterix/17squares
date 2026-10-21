# Team A round 20260922-01 — close-out summary (usage limit)

Written by the spawner on 2026-09-23 after the session usage limit ended the
run at about 22:24 CEST on 2026-09-22. Six workers ran from 21:43 CEST; three
finished (the RP3/RP4 adversaries) and three were cut off mid-work (the
fifteen-core researchers). Everything below was on disk before the cut and was
re-run by the spawner on 2026-09-23 (`/opt/homebrew/bin/python3`, exit codes and
byte-identical regenerated JSON where a checker writes one). `__pycache__`
directories are excluded by `.gitignore`. Baseline `c91f22d4`; no shared file
was modified; G is open; the recorded unrestricted bound stays 4.5625.

## Completed: RP3/RP4 audit (queue task `A-20260922-001`)

See `RP4_AUDIT_VERDICT.md` and `OBJECTION_LEDGER.md`. Verdict SOUND from three
independent adversaries; one objection resolved by proof; one auditor candidate
(`TEAM-A-R01-RP4O1`) and one replay record (`TEAM-A-R01-RP4REPLAY`) delivered
as `claim.json` files, both `status: candidate`, pending non-author adversary
and master review.

## Interrupted: `core-row-geometry` (family A-CORE)

Delivered (`CORE_ROW.md`, `REPORT.md`, `core_geom.py`, `rcore_check.py`,
`kill_plus.py`, `search_rcore.py`, `cands/`, `out/`, `runs/`):

- Definitions and Lemmas 1-5, Proposition 1 (the relaxation `R_core`: pinned
  conditions + the three row-`r` cores' x-intervals + joint budgets; direction
  packing => `R_core` proved), Lemma 3 (p-free feasibility test by components
  of `[0,V] \ Phi`), Lemma 4 (`f_j <= s - eps` under `F <= D`), Lemma 5 (single
  gap index). Worker-PROVED, not yet audited.
- COMPUTED_RIGOROUS (spawner replay identical): N1 and the `s'` witness are
  killed by the cores alone (2 < 3 and 1 < 3 cores fit; family C's kill
  reproduced, its corrected N1 atom `611393793/19113432500000` reproduced);
  **PAIR-WITNESS with cores `p = (0, 7/4, 92/25)` satisfies all 73 atoms of
  `R_core` without joint budgets and fails exactly one joint-budget atom
  (row `C_2` chord sum, excess `5157563/8400000`)**: the three exceptional-row
  cores alone do NOT kill PAIR-WITNESS; "kill by cores" is configuration-specific.
- COMPUTED_RIGOROUS: exact near-miss `NCORE_r1` (`r = 1`, regime `F <= D`, a
  45-degree square at `(V/2, V/2)` and a 2.79-degree partner) violates `R_core`
  only by atoms `<= 2236627/164795400000 ~ 1.357e-5 = eps`: **`R_core` (x-intervals
  + pinned + joint budgets) is blocked by the same `eps` barrier as family C's
  `R`** in the surviving regime; no macroscopic exclusion through `R_core`.
- COMPUTED_RIGOROUS: `kill_plus.py` (`R_core+`: additionally the vertical
  positions `b_i in [rs, rs+d]` of the three row-`r` cores, decided by convexity
  of the SAT gap in `b`): `NCORE_r1` is KILLED for every `b` (core 3 has no
  admissible vertical position; two certified pieces); PAIR-WITNESS is NOT
  killed by `R_core+` (only by the joint budgets). Spawner replay identical.
- HEURISTIC (`runs/*.jsonl`, floats): regime-restricted searches reach
  `eps`-level violations only for interior missing rows `r in {1,2}`; wall rows
  `r in {0,3}` stop at penalty ~2e-4 (violations ~9e-3).
- Not written: final theorem, `claim.json`. Status of the family: `R_core`
  blocked at `eps` level; `R_core+` (vertical positions) is the live next step,
  together with A-STRUCT's Theorem X.

## Interrupted: `joint-budget-relaxation` (family A-JOINT)

Delivered (`myR.py`, `regressions.py` -> `regressions.json`, `joint_lp.py`,
`tests_lp.py`, `explore/`):

- Task 1 complete: own exact evaluator of family C's `R` with one-sided limits
  at knots; regressions ALL PASS (PAIR-WITNESS: exactly one atom, row `C_2`
  full sum, `5157563/8400000`; `s'` witness: 25 atoms, none violated, max
  non-kappa margin `-189/90200000`; the same pair at the official scale fails 3
  atoms, max `1839259/34332375000`; N1: exactly the four recorded atoms).
- In progress, UNDOCUMENTED (no `JOINT_BUDGET.md`, `REPORT.md` stops at task 1):
  `joint_lp.py`, an exact linear relaxation of `R` over tilt boxes (fat
  containment, walls, poke-window constraints, poke sums, SAT disjunction as a
  branch tree) with a Fraction Phase-I simplex and Farkas-certificate
  verification; `tests_lp.py` passes (LP vs brute force; regression types).
  `explore/scan_fixed.py`: 1161 LP jobs at FIXED rational tilts (grid `N = 10`
  in `m = tan(t/2)` up to `0.41422`, both signs, five representative
  `(type, k, r)` classes) -> 0 feasible in 80 s. This is COMPUTED at grid
  points, not a continuum tiling and not a claim; whether `decide2` over tilt
  BOXES covering the whole angle domain yields exact Farkas certificates (a
  rigorous exclusion of `R`) or a feasible point (a witness) is the open next
  step. Nothing here is labelled a result.

## Interrupted near completion: `structural-alternative` (family A-STRUCT)

Delivered (`STRUCT.md`, `REPORT.md`, `claim.json`, `struct_lemma.py` ->
`struct_tests.json`, `e1_control.py`, `explore_pair*.py`):

- New mechanism using information every chord relaxation discards: the fifteen
  FULL squares (width `w >= 1 > s`). Lemma W (worker-PROVED): wall insets
  `iota = (1-s)/2 = 63/8000`; same-row separation `sigma_0 = 1 - d/64`; full-row
  core ranges shrink to `[ks + iota + k delta_0, ks + d - iota - (3-k) delta_0]`
  with `delta_0 = 1347/320000`; row-`r` cores ordered with probe indices
  complementary to `kappa`. Theorem X: extended full sets `X_4 ⊋ {a + ks}`,
  `Y_4 ⊋ U_{l != r} C_l` on which the remaining squares' chords are windowed and
  budgeted. Corollary K: `kappa` never skips a value; consecutive jumps `>=
  delta_0` apart. Proposition G: no fat interval hides in a gap, margin `> iota`
  instead of `eps = 1.36e-5`.
- COMPUTED_RIGOROUS (spawner replay exit 0): every known exact witness violates
  Theorem X — `thm:negative` square (2.9e-3), PAIR-WITNESS (7.1e-3 each), N1
  (7.9e-3), the `s'` witness at scale `s'` (7.9e-3); Corollary K excludes 63 of
  165 sampled breakpoint triples; E1 is outside the class (10 near-axis squares)
  and its class-free ingredients W1/W2 hold on it.
- Not finished: `REPORT.md` sections "Adversarial checks" and "Coverage gained"
  (the worker listed its own vulnerable steps in `STRUCT.md` section 6).
  Candidate `TEAM-A-R01-STRUCT` pending non-author adversary; Team B is offered
  the cross-audit (`HANDOFF.md`).

## Environment notes for the next run

`timeout` does not exist on macOS (use `perl -e 'alarm shift; exec @ARGV' N cmd`);
`kill_plus.py` needs a candidate argument; the long replays take about 20
minutes (`replay_rp.py`) and 10 minutes (`chord_geometry_check.py`).
