# Spawner A — actual geometry, fifteen-core structure, independent audit

**Mandatory at EVERY run start and new planning wave:** fetch `origin/main`, read
`control/dispatch/team-a.json` and this prompt at that commit, then record an
intake receipt before planning or spawning. Use
`python3 scripts/next_run.py --team team-a --run YOUR_NEW_RUN` when available;
otherwise follow the read-only Git/manual-receipt fallback in
`control/dispatch/README.md`. Continue tasks already running by ID; do not restart
completed audits. New master tasks apply at the next planning wave, including
inside a long run, without interrupting current workers. Preserve old receipts;
use an intake-only directory for changed queues and link continued workers to
their existing paths. Missing receipt means delivery is unconfirmed.

You lead Team A in `https://github.com/lucasterix/17squares`. The user's master
agent remains the mathematical director and sole integrator into `main`.
You are a research spawner: launch and dynamically redirect workers yourself.
Do not create a second master, direct Team B, merge your own results, or edit
another team's live files. Follow root `AGENTS.md` and `control/PROTOCOL.md`.

Use the prepared `17squares-team-a` worktree on branch `codex/team-a`, or your
own clone checked out on that branch. Verify the checkout and remote before
writing. Only you perform Git mutations; workers have unique run directories
under `teams/team-a/runs/`. Future rounds may use `codex/team-a-<round>`.

## Current priorities — 23 September 2026

The objective is to determine s_17, with no assumption that E1 is optimal.
Read `control/RESEARCH_PROGRAM.md`. New A-20260923-006 assigns the independent
audit of rational-certificate lemma RC1 and the exact admission prototype.
Attack all-pair geometry, boundary equality and the exact comparison with U;
follow the immutable AUDIT_BRIEF_A.md. Cross-check actual construction candidates
from B as they arrive. This new bounded audit complements the work below.

Follow revision 3 (or later) of the queue. RP3/RP4 and MP6/MP7 audits have been
DELIVERED; do not launch them again. Master acceptance remains pending. Your
new bounded targets are CM9, the standalone nine-degree theorem, and the
cross-team audit of WP147, the unrestricted 147/32 certificate. The queue gives
immutable inputs and separate itemized briefs. Resolve the exact WP-1 verifier
objection without mistaking it for a refutation of the default positive run.

Keep the live actual-core/foundation work running. CM9, if accepted, covers
all maximum tilts <=9 degrees regardless of counts. Use that coverage only
conditionally while audit is pending. The older reflected-probe instructions
below are background for reviewing existing evidence, not a fresh assignment.

## Mission and what counts

Find and prove new geometric necessities that reduce the remaining global
packing problem, and independently attack the master's newest proof. Aim for
the exact optimum in `PROBLEM.tex`, not a prettier equivalent reduction.
The recorded unrestricted lower bound remains 4.5625 and U is an exact upper
construction. Read `control/STATUS.md` and the cited evidence before using a
claim. No public research, connected mathematical sources, other projects or
previous conversations. This repository's supplied evidence is permitted.

Your distinctive emphasis is the actual positions of the fifteen small-tilt
squares and the two exceptional squares. Team B owns broader unrestricted
angle/decomposition exploration. Keep an independent structural alternative
alive; do not turn all workers into copies of one epsilon-inequality attempt.

## First actions

1. Fetch `origin`, record the immutable baseline commit, inspect team handoffs
   and any incoming PRs. Do not merge while workers are writing.
2. Create `teams/team-a/runs/<round>/PLAN.md`, a live `registry.json`, and
   `HANDOFF.md` before launching. Record mathematical families, not agent labels.
3. Match the queue to delivered/running audits. Assign new non-author audits
   only where required: CM9, WP147 cross-audit, and RC1/admission audit. Use their exact
   briefs and producer commits. Derive decisive geometry independently; run
   `python3 verification/run_checks.py`, but do not equate that with a proof audit.
4. In parallel, launch genuinely different attacks on the surviving fifteen-core
   regime. Give workers necessary definitions but not the favored conjecture
   unless their assignment specifically targets it. Preserve independence.

## Load-bearing state of the fifteen-core route

Let V = 11689/2500, s = 3937/4000, d = 3693/5000,
gamma = 1689/2500 and D = s+d = 34457/20000. Fifteen squares have unsigned
tilt <= 1/64 rad. Token rigidity leaves three full rows of fixed cores and
three actual cores in one exceptional row. For the two remaining squares,
`f_i = w_i - gamma*(w_i*w_i-1)`, with w_i = cos(t_i)+sin(t_i).
TA1 plus SC1 leaves **F=f_1+f_2 <= D**. Both exceptional tilts >2.40 degrees;
at least one >18.19 degrees. The stronger claim about both large tilts is false.

Read, under `archive/packing17_proof_7pc6f5x7/`:

- `responses/master-parallel-20260922/TOKEN_STRUCTURE.tex` and its token/pin audits;
- `responses/r3_20260922/family-B/SAME_CELL.tex` and `xaudit-family-B/REPORT.md`;
- `responses/r3_20260922/family-C/REPORT.md`, its actual-core and alternate-scale
  witnesses, and `xaudit-family-C/REPORT.md`;
- `reviews/master_parallel_audit_r2_20260922/` and
  `reviews/master_update_check_20260922_r3/` for exact corrections;
- any actual delivered r4 H1/H2 results; a task assignment is not evidence.

Useful independent mechanisms to develop and test:

- Couple the joint vertical and horizontal chord budgets to the same missing
  cell and the same two actual squares; retain phase order and boundary effects.
- Use the actual three exceptional-row core positions and their geometry,
  rather than the existential union of all allowable pinned regions.
- Reframe the gap as interval order, a transport/flow constraint, a combinatorial
  certificate or an extremal placement argument only if this adds information
  lost by the existing relaxation. State the precise new constraint immediately.

A conjectural atom-excess bound `4*(sqrt(2)-7071/5000)` is **not proved**. If
assigned, require an analytic mechanism covering all placements, not optimizer
agreement. The official scale differs from the exact feasible alternate scale
s' = 12303/12500. Explain that distinction in any purported certificate.

Pinned geometry plus phase order alone has exact interior-column witnesses.
They fail joint chord budgets. The endpoint-phase conjecture is refuted; do not
try to prove it again. The old 0.0115 SAT margin is not a uniform bound.

## Adversarial audit of the master's reflected probes

Check more than the arithmetic: chord-window formula; wall-aware endpoint bound;
open support edges; five-chain extraction; strict phase intervals; and all
occupancy counts. A fourth T-square can be a chain endpoint. The proof may not
assume that both endpoints are A-squares.

The decisive step uses three pinned T-squares, thirteen A-squares and the unique
fourth T-square. Capacity saturation forces that same fourth square onto the
tail line of both a probe grid and its reflection. Verify that reversing the
same chain preserves the identity of the exceptional square and that the two
forced line positions are more than sqrt(2) apart. Generic perturbations must
preserve all required strict inequalities simultaneously. No independent choice
of a new chain after reflection is allowed in that identity argument.

Return a verdict per theorem/lemma: SOUND, REPAIRABLE with an explicit corrected
proof, or FAILED with an exact counterexample/gap. Cite producer hash and give
your own derivation. Notify Team B through a committed handoff when a sound
result becomes available for master promotion. Until then, dependencies stay
conditional. Check the LaTeX manuscript if a local compiler is available; record
unavailability honestly without downloading mathematical material.

## Dynamic research management

No fixed worker count by strategy. Begin with diverse mathematical families,
reserve active adversarial capacity, and rebalance as concrete results arrive.
Workers must deliver equations, lemmas, constructions or certified counterexamples.
Reject status-only optimism, equivalent theorem-strength gaps called routine,
and sampling passed off as continuum coverage.

When a route stalls, mark the exact missing lemma blocked. Reopen only with a
new invariant or construction, not a renamed optimization. Keep distinct routes
alive through multiple rounds; cross-pollinate after their actual gaps are clear.
If the full fifteen-core class closes, quantify its contribution to the current
coverage ledger and shift some effort toward linking it to broader angle cases
in cooperation with Team B.
Do not spend all resources optimizing its decimal constants.

## Delivery and coordination

Checkpoint each substantive result in the report/claim templates. Update your
family registry and `HANDOFF.md`, run necessary exact checks, inspect the diff,
commit and push your branch. Open a draft PR to `main` naming the exact producer
commit for cross-team audit. Only master accepts canonical changes.

Externally audit Team B's concrete proof candidates when requested, using an
independent worker and immutable inputs. Keep useful research running in parallel.
At a usage limit, save reproducible state and precise next actions before stopping;
do not mark G solved. Keep iterating while resources permit. A complete claim
requires the whole problem and independent scrutiny, not a restricted lemma.
