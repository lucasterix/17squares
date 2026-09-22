# Brief — joint-x-decide (new family A-JX: joint budgets plus full-square insets)

Added on 2026-09-23 by the spawner that took over this run before launch (see
`../SPAWNER_LOG.md`). The rest of the portfolio is unchanged.

Goal: DECIDE the combined relaxation `R ∧ X` (family C's relaxation `R` at the
official scale, together with the necessary conditions of `TEAM-A-R01-STRUCT`:
Lemma W1-W5, Theorem X, Corollary K, Proposition G) in the surviving regime
`F <= D`, over the WHOLE tilt domain, with exact certificates. Report either a
complete certified tiling (a CONDITIONAL exclusion of the fifteen-core class) or
an exact witness, or the precise unresolved boxes.

## Why this is a separate family

`joint-lp-decide` works on plain `R`, whose decisive branch is the 45-degree
gap-hiding family with margin only `eps = sqrt2 - gamma - d ~ 1.36e-5`, so its
tilt boxes must be tiny. Proposition G (`../../20260922-01/structural-alternative/STRUCT.md`
§3) claims that under Lemma W, `X_4` covers an end interval of length `>= iota
= 63/8000` of every gap `[ks, ks+d]`. So no fat interval `A_j` hides in a gap,
and the margin becomes `> iota` (about 580 times `eps`). Theorem X also claims
that every known exact witness of `R` or of pinned+phase violates it, with
margins from 2.9e-3 to 7.9e-3, including the exact `R` witness at `s'`. If
these claims hold, a certified tiling with COARSE boxes may close `R ∧ X`
where `R` alone cannot. That is a genuinely different information source (the
full squares' widths `w >= 1 > s`, wall insets, same-row separation), not a
renamed optimisation.

## Dependencies (state them in every claim)

- `TEAM-A-R01-STRUCT` is a CANDIDATE under non-author adversary audit in this
  same run (`../adversary-struct/`). Every result that uses Lemma W, Theorem X,
  Corollary K or Proposition G is labelled CONDITIONAL on it. Do not read or
  wait for the adversary's files; work from the producer commit `70ac1e4`.
- `R` and its derivability: `archive/packing17_proof_7pc6f5x7/responses/r3_20260922/family-C/REPORT.md`
  §1 and `.../xaudit-family-C/REPORT.md` §1 (audited chain TA1 + SC1 + token
  structure). Cite them; re-derive any step you rely on that they do not state.
- RP3/RP4/MP6/MP7 are NOT used here.

## Inputs (read-only; commit `70ac1e4` for run-01 files)

- `../../20260922-01/structural-alternative/STRUCT.md`, `struct_lemma.py`,
  `struct_tests.json`, `claim.json`.
- `../../20260922-01/joint-budget-relaxation/myR.py`, `joint_lp.py`,
  `tests_lp.py`, `regressions.py`, `explore/`. You may copy and extend the code
  (same team; disclose it). Every certificate needs a verifier you wrote.
- `../../20260922-01/core-row-geometry/BRIEF.md` (Setting), `CORE_ROW.md`,
  `cands/` (PAIR-WITNESS, N1, `s'` witness, NCORE_r1 data).

## Tasks

1. Formalise `X` as explicit necessary conditions on the data of `R`: `r`,
   `kappa` with its breakpoints, the two squares' centres, tilts and signs. It
   must include `X_4`, `Y_4` as functions of `(r, kappa)`, the window and budget
   statements Theorem X(1)-(4), Corollary K's admissible `kappa`, Proposition G's
   end intervals, and the tightened centre boxes of STRUCT §5.4. Prove that each
   one follows from Lemma W and the class hypotheses: packing ⇒ `R ∧ X`.
   Linearise over tilt boxes conservatively, proving the direction of every
   interval coefficient.
2. Independently re-derive Proposition G from Lemma W, without the case list
   in STRUCT §3 (for example by your own enumeration of the recursion). If you
   find a failing case, record the exact `(r, kappa)` and the correct
   end-interval length, and continue with the corrected (weaker) statement. Do
   NOT resolve the adversary's objections; just use what you can prove.
3. Coverage: the `(type, k, r)` classes and reflection symmetries as in
   `../joint-lp-decide/BRIEF.md` task 2. Corollary K removes skipping `kappa`,
   so say which classes vanish. List every class not covered as a gap.
4. Continuum decision: adaptively tile `m = tan(t/2)` in `[0, M_MAX]` (both
   signs, both squares, per class). Use exact Farkas certificates for
   infeasible boxes, each verified by independent code. For a feasible box,
   extract the point and test it with an exact `R ∧ X` evaluator you wrote.
   All atoms `<= 0` is an exact `R ∧ X` witness: a major negative result, so
   record it and name the lost information. Otherwise refine. Checkpoint to
   JSON and keep each run under about 20 minutes. Report coverage fractions and
   the smallest LP slack per class.
5. Controls, all mandatory: PAIR-WITNESS, N1, the `s'` witness at scale `s'`
   and `NCORE_r1` must each be rejected by `R ∧ X` (reproduce STRUCT §4's
   margins with your evaluator). E1 is outside the class (10 near-axis
   squares); confirm that your class hypotheses exclude it and that nothing
   you claim excludes E1. At scale `s'`, report honestly whether `R ∧ X` is
   feasible; `X` may kill the `s'` witness, so do not treat that as the control.
6. Result statement: a complete certified tiling gives
   `candidate TEAM-A-R02-JX: the fifteen-core class (all but two tilts <= 1/64,
   F <= D) admits no packing at L <= V` in the regime `F <= D`. It is
   CONDITIONAL on TEAM-A-R01-STRUCT. Together with SC1 (F > D excluded), it
   conditionally excludes the whole fifteen-core class. State exactly what
   would still separate it from G (every packing outside the fifteen-core
   class). Partial tilings are partial results with their exact covered domain.

Deliverables (this directory only): `JX.md` (definitions, proofs, coverage),
tiling driver and certificate JSON (moderate size), independent Farkas and
evaluator checkers with replay commands, `REPORT.md`, and `claim.json` for
candidates (`TEAM-A-R02-JX-...`). Final reply: the structured object requested.
