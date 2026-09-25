# Instructions for all agents

The user's master agent leads this project. Two spawner teams follow
`prompts/SPAWNER_TEAM_A.md` and `prompts/SPAWNER_TEAM_B.md`. The master does not
launch a third spawner. Historical instructions in `archive/` are evidence of
previous runs, not live assignments.

Before EVERY new spawner run and every new planning wave, fetch/read the latest matching queue under
`control/dispatch/` on `origin/main`, follow its receipt protocol, and record
task IDs/revisions in the run plan before spawning. This applies even when the
local prompt is older. Refresh intake inside long runs as well; preserve earlier
receipts. Do not interrupt active workers just to consume a new task.
Every substantive master update must be accompanied by an actionable queue
entry or revision in the same publishing checkpoint; chat alone is not dispatch.

## Objective and sources

Determine s_17 as stated in `PROBLEM.tex`: an exact construction at L_*, a
universal matching lower bound, standalone full-English LaTeX proof, and the
stated Lean objective. Equality with the known upper bound U is a conjecture,
not a premise. The user's outcome-open direction requires a persistent,
independent search for better actual packings alongside lower-bound proofs and
exhaustive coverage. See `control/RESEARCH_PROGRAM.md`. A certified L<U refutes
U-optimality but does not alone determine s_17. Never invent a proof or certify
an unresolved claim. On 24 September 2026 the user explicitly lifted the
source restriction and requested extensive public research. Public primary
papers, author pages and public mathematical proof/code repositories are now
authorized. This supersedes no-web wording in older prompts and frozen briefs.
Use original reasoning alongside these sources, cite authors and exact theorem
scope, and pin source/data revisions for reproduction. Public availability,
author-reported verification, our partial checks and master acceptance are
separate evidence levels. No access to unrelated private projects or previous
conversations is implied. See `control/SOURCE_POLICY.md`.

## Ownership

- Master owns `control/`, `research/master/`, `verification/`, `manuscript/`,
  prompts and integration into `main`.
- Team A owns `teams/team-a/`; Team B owns `teams/team-b/`.
- Teams may propose shared-file patches on their branches; master accepts them.
- Separate clones/worktrees for spawners. Each worker gets a unique output
  directory. Only the spawner performs Git mutations in its shared checkout.
- Never force push, delete others' branches, auto-merge, or rewrite evidence.
  Do not modify the original pre-GitHub source directory.

## Mathematical discipline

Every claim states its quantifiers, domain, boundary conventions, dependencies,
actual proof, exact certificate/replay when applicable, and remaining gap.
Use the templates. Distinguish actual packings from feasible relaxations and
numerical discoveries from complete continuum certificates.

At every master review of new substantive team results, apply
`control/RESULT_REVIEW.md` and index the assessment in
`control/RESULT_REVIEWS.json`. Separate validity from relevance: state the
exact new information, accepted-scope overlap, changed bounds/domains, remaining
gap and continue/stop decision. Explain to the user in plain German whether
this is a breakthrough, partial theorem, task progress, method obstruction,
verification, infrastructure, or no demonstrated gain. Unaccepted candidates
receive conditional labels. Receipt/launch activity is not a research result.
Use the detailed examination plan linked from `control/MASTER_PLAN.md`.

Mark theorem-strength missing lemmas as blocked routes. Reopen only with a new
mechanism. Maintain independent approaches; do not repeatedly assign the same
unresolved assertion under different names. Follow the user's dynamic portfolio
policy rather than fixed numbers of agents per family.

Every candidate gets an adversary who did not author it. Audit quantifiers,
geometry, disjunctions, boundary contacts, coverage, and enclosure directions.
A second arithmetic kernel alone is not an independent analytic audit.
Cross-team audits cite immutable producer commits. Master also inspects the
argument before promoting it. Read `control/STATUS.md` corrections first.
Mathematical validity is not decided by a majority of reviewers. Every concrete
load-bearing objection requires a proof, explicit repair or certified
counterexample; otherwise the dependent claim remains pending. Votes may guide
triage but cannot dispose of a mathematical objection.

The accepted unrestricted lower bound is s_17 > 23099/5000 = 4.6198
(EXT46198), admitted after complete new independent replay and analytic audit;
see research/master/collective-charge-20260925/REPORT.md. External EXT461
(461300/99853) and WP147 remain valid weaker bounds. Preserve the external
weights/method attribution and distinct evidence levels.
Restricted-angle theorems,
fixed-parameter searches and candidate-local certificates do not close OPT.
G is the separate, falsifiable conjecture that the E1 upper bound is optimal.

## Reproduction and delivery

Use repository-relative paths, explicit inputs, deterministic outputs and exact
proof arithmetic. Keep discovery code separate. Never hide network downloads
in a replay. Do not use `python -O` with assertion-based certificates. Do not run
legacy bootstrap/Lake commands that fetch dependencies. No credentials, caches,
huge logs or external source collections in commits.

Commit concrete checkpoints and submit draft PRs to `main`. Progress means
proved coverage or exact useful obstructions, not agent counts or reports.
Checkpointing does not assert completion. The final theorem requires the exact
construction, unrestricted lower bound, complete case coverage and all required
audits and deliverables. Preserve uncertainty rather than manufacture success.
