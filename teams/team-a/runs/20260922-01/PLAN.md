# Team A round 20260922-01 — plan

- Spawner: Team A (Claude Code, Mac worktree `17squares-team-a`, branch `codex/team-a`).
- Baseline (immutable): `origin/main` = `origin/codex/team-a` =
  `c91f22d4ed1227e7af2fe79fa63b3b7825bcfff6`, fetched 2026-09-22 19:34 UTC.
  No PRs open. Team B is active on `codex/team-b` at `324fc05` (round
  `20260922-01`, plan/registry only, no claims offered for audit yet). Team B's
  family B-M5 is explicitly conditional on RP4, so our RP3/RP4 audit is on
  their critical path.
- Baseline replay in this worktree: `/opt/homebrew/bin/python3 verification/run_checks.py`
  PASS (705 snapshot hashes, 13 claims, 25 certificates, independent-kernel
  replay). Integrity and arithmetic only.
- Environment: macOS, 10 CPUs. Python 3.14.6 standard library only at
  `/opt/homebrew/bin/python3` (the `python3` on PATH may resolve to 3.9.6 or to
  a shim blocked by an unaccepted Xcode license; always call the full path).
  Git: `/Library/Developer/CommandLineTools/usr/bin/git`. No TeX engine, no
  Lean, no numpy/sympy/mpmath. Proof arithmetic uses `fractions.Fraction`.

## Position at baseline

G is open. `4.5625 <= s_17 <= U`, `V = 11689/2500 = 4.6756 > U`. Team A's
distinctive object is the fifteen-core class: fifteen tilts `<= 1/64` rad at
`L <= V`, cores of side `s = 3937/4000`, `d = 3693/5000`, `gamma = 1689/2500`,
`D = s + d`, `h = s - d`, phase interval `I = (d, s)`, bands
`C_k = (ks+d, (k+1)s)`, `B = U_j (j+gamma, j+1)`.

Inherited, audited (not re-audited here): token rigidity (one missing index
constant, say the missing row `r`; twelve fixed cores in cells; three movable
cores in row `r`); pinned gaps; anisotropic hitting; unique forced column/row;
TA1 (`F <= D` or `F + 2 p_12 <= 2D`); SC1 (`F > D` impossible; both exceptional
tilts `> 2.40 deg`, one `> 18.19 deg`).

Surviving: the regime `F = f_1 + f_2 <= D`. Exact facts about it: the pinned +
phase-order relaxation has exact witnesses (PAIR-WITNESS, columns (1,2)); with
joint chord budgets (family C's `R`) no exact witness is known at the official
scale, the heuristic infimum of the total excess is `4 eps`,
`eps = sqrt2 - gamma - d = 1.356e-5`, while at the alternate core side
`s' = 12303/12500` `R` has an exact witness. The near-miss configurations are
killed by the three exceptional-row cores (exact, per configuration only).
The endpoint-phase lemma is refuted; the `4 eps` excess bound is a conjecture.

Master's new RP3/RP4 (`research/master/reflected-probes-20260922/`) is
`master-proof-audit-pending`; Team A owns the independent analytic audit.

## Portfolio (families by mathematical information, not fixed allocations)

| Worker directory | Family | Information used | First deliverable |
|---|---|---|---|
| `rp4-audit-analytic` | A-RP (adversary) | five-chain, long-chord windows, wall insets, four probes, reflection | per-lemma/theorem verdicts SOUND / REPAIRABLE (with corrected proof) / FAILED (with exact gap), own derivation, hypothesis hygiene |
| `rp4-audit-replay` | A-RP (adversary) | exact rational enclosures, polygon-line intersection | third independent kernel replay of all 25 rows + 5 controls, exact chord-formula validation, threshold sharpness, E1 negative control |
| `rp4-audit-adversary` | A-RP (adversary) | the proof's own interval/capacity abstraction | constructive attack on each step, explicit chain examples incl. T endpoint and reflection identity, list of used-but-unlisted hypotheses |
| `core-row-geometry` | A-CORE | actual x-intervals of the three exceptional-row cores, band `C_r`, probe/token structure | theorem excluding an explicit sub-regime of `F <= D` with exact certificate, or an exact `R_core` witness naming the next lost information |
| `joint-budget-relaxation` | A-JOINT | family C's relaxation `R` (pinned + phase order + joint budgets) | decide `R` at the official scale in `F <= D`: analytic infeasibility with a proved positive excess bound, or an exact rational witness; own evaluator with regressions |
| `structural-alternative` | A-STRUCT | information all chord relaxations discard (areas, full square extents, vertical structure, contacts) | one new precisely stated constraint with proof, tested against E1 and every known relaxation witness |

Deliberately not assigned this round: optimizing RP4's decimal constants;
extending RP4 to `m >= 5` (Team B, conditional); the endpoint-phase lemma
(refuted); a uniform SC1 margin (unsupported); the final SC1/FF1 manuscript
check (master-owned, later round).

## Adversarial schedule

- Stage 1: the three A-RP workers audit the master's theorem independently of
  each other and of the producer's scripts.
- Stage 2: every FAILED or REPAIRABLE audit finding is handed to fresh refuters
  (majority of independent votes decides whether it stands); every candidate
  theorem or exact witness from A-CORE / A-JOINT / A-STRUCT gets a non-author
  adversary that reads only the delivered files and replays with its own code.
- Stage 3: spawner synthesis into `FAMILIES.md`, `HANDOFF.md`, `registry.json`;
  commit, push, draft PR to `main` naming producer commits; Team B notified
  through the committed handoff when a sound result is ready for master.

## Rules given to every worker

`WORKER_RULES.md` in this directory. Summary: repository sources and original
reasoning only; no web, connected sources, other projects or conversations;
write only in the assigned directory; no Git mutations; exact arithmetic for
certificates; incremental `REPORT.md`; E1 negative control; honest labels.

## Checkpoint plan

Spawner inspects diffs, stages Team A paths only, runs each claim's checker and
`verification/run_checks.py`, commits per separable claim, pushes
`codex/team-a`, opens a draft PR to `main`. Proposed edits to shared files go
into `PROPOSED_SHARED_EDITS.md` here, never into the shared files.

## Correction (2026-09-23, queue task A-20260922-003)

The sentence in "Adversarial schedule" saying that a majority of independent
refuter votes decides whether an audit finding stands is withdrawn. A concrete
load-bearing objection is resolved only by a valid proof, an explicit repair or
a certified counterexample; votes may order review but never establish
soundness, and an unresolved objection keeps the dependent claim pending
regardless of reviewer counts. The single objection of this round was resolved
by proof, recorded in `OBJECTION_LEDGER.md`. The corrected policy is binding in
`../20260923-01/PLAN.md` and `WORKER_RULES.md`.
