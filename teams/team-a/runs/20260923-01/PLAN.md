# Team A run 20260923-01 — plan (LAUNCHED 2026-09-23 by the takeover spawner)

- Spawner: Team A (Claude Code, Mac worktree `17squares-team-a`, branch `codex/team-a`).
- Planning boundary: round `20260922-01` closed at the usage limit; its
  close-out is committed (`1f4f661`) and `origin/main` `e2db457` (queue
  revision 1) is merged into this branch (`41be926`). `verification/run_checks.py`
  on the merged tree: PASS (705 hashes, 15 claims, 29 certificates).
- Intake: `INTAKE.json` (receipt via `scripts/next_run.py`, decisions filled).
  `A-20260922-003` adopted here; `A-20260922-001` already delivered in run 01;
  `A-20260922-002` newly assigned (two MP6/MP7 adversaries).
- Cross-team: Team B `HANDOFF.md` at `49d4f23` offers eight objects for Team A
  cross-audit (protocol obligation, three grouped workers below). Team B draft
  PR #1 is open. Team A offers TEAM-A-R01-STRUCT and TEAM-A-R01-RP4O1 to Team B.
- Environment: as run 01 (`/opt/homebrew/bin/python3` 3.14, Command Line Tools
  git, no TeX, no Lean, no `timeout` binary). 10 CPUs: eight concurrent
  workers; the nine below queue automatically.

## Audit policy (binding; replaces round 01's schedule)

A concrete load-bearing objection is resolved only by a valid proof, an
explicit repair, or a certified counterexample, recorded in this run's
`OBJECTION_LEDGER.md` with the derivation. Reviewer counts never decide
soundness; an unresolved objection keeps the dependent claim pending. Every
candidate gets one non-author adversary; every objection gets one resolver
whose output must be a proof, repair or counterexample (or an explicit
"unresolved", which keeps the claim pending).

## Portfolio

| Worker directory | Family / task | Object and immutable input | First deliverable |
|---|---|---|---|
| `mp-audit-analytic` | A-MP adversary (queue `A-20260922-002`) | `research/master/adjacent-chord-budgets-20260922/ADJACENT_CHORD_THEOREM.tex` @ `4973931` | separate SOUND / REPAIRABLE / FAILED verdicts for `lem:chain`, `lem:window` (both wall bounds), `lem:cover` (nonuniform probes), gap bounds (eq:gapbounds), six-T and seven-T conclusions, four rows; own derivations |
| `mp-audit-replay` | A-MP adversary (queue `A-20260922-002`) | same, plus `certificate.json` | third-kernel exact replay of MP6a/b, MP7a/b and controls N6/N7/NA; exact window geometry with both endpoints; coverage edge cases; thresholds; E1 control; two-chord capacity enumeration |
| `xaudit-b-struct` | cross-audit of Team B structural/void family | TEAM-B-R01-HALFVOID `8788a6b`, FRAME `f20a049`, MINRED `8788a6b`, VOIDBUDGET `f01df2d` (on `origin/codex/team-b`) | verdict per claim with own replay; exact counterexamples or repairs |
| `xaudit-b-lp` | cross-audit of Team B LP obstruction | TEAM-B-R01-LPSUPPORT `532630f` (repair record `0369d30`) | verdict on the 8-branch SAT disjunction, the >= 45 / >= 105 / 136 pair-support counts, and the obstruction's scope |
| `xaudit-b-dtl` | cross-audit of Team B DTL family | DTL-DRAFT audit `532630f`, TEAM-B-R01-DTLCOMMON `532630f`, TEAM-B-R01-DTLC `f01df2d` (with remark P4) | verdicts; own replay of DTLC witnesses at `L = 93/20`; independent check of P4's scope statement about RP3/RP4/MP6/MP7 |
| `adversary-struct` | non-author adversary of TEAM-A-R01-STRUCT | `teams/team-a/runs/20260922-01/structural-alternative/` @ `70ac1e4` | verdict per statement (Lemma W1-W5, Theorem X, Corollary K, Proposition G) with own replay and counterexample attempts |
| `adversary-rp4o1` | non-author adversary of TEAM-A-R01-RP4O1 | `teams/team-a/runs/20260922-01/rp4-audit-adversary/O1_reflected_wall_count.md` @ `dc6dba0` | verdict on Steps 1-6 and the twelve row certificates with own kernel |
| `core-plus-x` | A-CORE continuation | run-01 `core-row-geometry/` @ `70ac1e4`; STRUCT (conditional) | finished claim for the exact run-01 facts; `R_core+` (vertical positions) as a relaxation with proof of direction; theorem excluding an explicit sub-regime (interior rows `r in {1,2}` near-miss family, or wall rows `r in {0,3}`) with exact certificate, or an exact `R_core+` witness |
| `joint-lp-decide` | A-JOINT continuation | run-01 `joint-budget-relaxation/` @ `70ac1e4` | `JOINT_BUDGET.md` documenting the exact LP relaxation and the direction of every inequality; a complete tiling of the tilt domain with exact Farkas certificates per box (rigorous exclusion of `R`) or a feasible point verified by `myR.py` (witness); unresolved boxes listed honestly |
| `joint-x-decide` | new family A-JX (added at takeover, before launch) | `R` ∧ `TEAM-A-R01-STRUCT` (Lemma W, Theorem X, Corollary K, Prop G) @ `70ac1e4`; CONDITIONAL on STRUCT | formal `R ∧ X` with proofs of direction; own re-derivation of Prop G; complete tiling with exact Farkas certificates (Prop G lifts the gap-hiding margin from `eps` to `> iota`) or an exact `R ∧ X` witness; unresolved boxes listed |

Deliberately not assigned: refining RP4/MP decimals; extending RP4 to `m >= 5`
(Team B, conditional); refuted or blocked routes in `FAMILIES.md`.

## Takeover amendment (2026-09-23, before launch)

A new spawner session took over Team A and ran the launch checklist in
`LAUNCH.md`. `origin/main` was still `e2db457` (queue revision 1, so this
intake receipt stays valid). `origin/codex/team-b` was still `49d4f23`
(`codex/team-b-wip` `736f467` is a WIP snapshot and not a claim, so it was not
used). `verification/run_checks.py` passed (705 hashes, 15 claims, 29
certificates), and the tree was clean.

One research worker was added: `joint-x-decide` (family A-JX). Reason: the
prompt asks to keep an independent structural alternative alive, and both
continuations (`core-plus-x`, `joint-lp-decide`) face the `eps` barrier of the
gap-hiding branch. Proposition G of the STRUCT candidate claims that this
barrier rises to `> iota = 63/8000`. So a certified tiling of `R ∧ X` is the
most direct test of whether the fifteen-core class closes (conditionally on
STRUCT, which `adversary-struct` audits in parallel and independently). The
new worker's stage-2 treatment is the same as for the other research workers:
one non-author adversary for its PROVED / COMPUTED_RIGOROUS / CONDITIONAL
statements.

## Adversarial schedule

Stage 1: the ten workers above. Stage 2 (automatic in `launch_workflow.js`):
each FAILED/REPAIRABLE audit finding gets one objection-resolver agent (proof /
repair / counterexample / unresolved); each new PROVED or COMPUTED_RIGOROUS
statement from `core-plus-x` or `joint-lp-decide` gets one non-author
adversary. Stage 3: spawner ledger, registry, handoff, commit, push, PR update.

## Checkpoint plan

Inspect diffs; stage Team A paths only; run each claim's checker and
`verification/run_checks.py`; commit per separable claim; push `codex/team-a`;
update the draft PR to `main`. Proposed shared-file edits go into
`PROPOSED_SHARED_EDITS.md` of this run. Record objections in
`OBJECTION_LEDGER.md` with their resolutions.

## Wave 2 amendment (2026-09-23, during the run)

At the user's request for more parallel capacity, a second concurrent workflow
(`launch_wave2.js`) adds twelve workers. See `WAVE2.md` for the table and the
reasons: adversaries for O1R and for the X(5) repair, fresh audits of
TKPG/TA1, SC1, FF1 (with the manuscript write-up) and E1, a coverage map, the
new family A-14 (`fourteen-core`), and four parallel close-out replays of the
wave-1 checkers at `8a8f82d`. The audit policy above applies unchanged.
