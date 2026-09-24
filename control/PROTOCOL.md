# Two-team collaboration protocol

## Before every new run and planning wave: intake first

The spawner must fetch/read its latest `control/dispatch/team-a.json` or
`team-b.json` from `origin/main`, read the current prompt, and record receipt and
assignment decisions in `teams/<team>/runs/<run>/INTAKE.json` and `PLAN.md` before
launching new workers. Follow `control/dispatch/README.md`; use
`python3 scripts/next_run.py --team <team> --run <run>` when available.

For a new wave inside a long run, re-read the queue. If it changed, use a fresh
intake-only directory (for example `--run 20260923-intake-v3`) and link continued
workers to their original paths in its plan. Never overwrite a previous receipt
or rename a running worker directory. Queue refresh does not require a merge.

Compare stable IDs/revisions with earlier receipts and evidence to continue
existing work instead of duplicating it. A master push is queued, not confirmed
received, until the team commits a receipt. New tasks take effect at the next
planning boundary; ongoing workers are not interrupted. Read via `git show`
without merging into a checkout in use. Every new substantive master result
must update the relevant queue in the same publishing checkpoint.

## Ownership and Git

`main` is master-integrated. Inclusion in Git is not mathematical acceptance:
provisional evidence remains explicitly provisional. Bootstrap branches are
`codex/team-a` and `codex/team-b`. Later round branches may use
`codex/team-a-<round>` and `codex/team-b-<round>`, based on current `origin/main`.

Each spawner uses its own clone/worktree and serializes Git operations. Workers
write unique paths such as `teams/team-a/runs/20260922-01/chord-audit/`. Workers
do not commit or switch branches inside a shared spawner checkout. Give workers
separate worktrees if they need Git isolation.

Fetch before planning a round. Do not reset dirty files or merge/rebase while
workers are writing. Checkpoint first, then merge `origin/main` on your branch.
Do not force push. Report mathematical conflicts to master; preserve evidence.

## Checkpoints

Write a concrete `REPORT.md`, theorem/proof, exact checker and certificate where
applicable, `claim.json`, family-registry update and remaining gap. Use templates.
A refuted sublemma should include an exact counterexample. Do not confuse a
relaxation witness with an actual packing.

Only the spawner stages its assigned paths after inspecting the diff. Run the
claim's checkers and `python3 verification/run_checks.py`, commit and push. Open
a draft PR to `main`; use `.github/PULL_REQUEST_TEMPLATE.md`. CLI users may use
`gh pr create --base main --head <branch> --draft --body-file <file>`.
Do not merge your own PR. Keep unrelated claims separable in commits.

## Cross-team audits

Keep `teams/<team>/HANDOFF.md` and `registry.json` current. A handoff names the
immutable producer commit, exact assertion, evidence paths and vulnerable steps.
The other team fetches that commit and reads it via a detached review worktree
or `git show`, without switching its active workers' checkout. It writes its
audit on its own branch and PR. Disclose any imports from producer code.

- Team B externally audits A's fifteen-core/global-facing claims.
- Team A externally audits B's global/decomposition claims.
- Team A first audits master's reflected-probe theorem.
- Keep independent useful work running while reviews are pending.
- Internal adversaries are additional to cross-team and master review.

Master inspects actual proofs and replays, reconciles scopes, and updates the
canonical claim registry/status/manuscript. Teams propose those edits. If a gap
is found, retain evidence, mark it disputed/refuted, and do not promote dependent
claims until repaired. A second kernel is arithmetic verification, not a full
independent analytic audit.

Every new substantive result also receives the master's relevance review under
`control/RESULT_REVIEW.md`, using `templates/MASTER_RESULT_REVIEW.md` inside
the existing review package and a compact entry in `control/RESULT_REVIEWS.json`.
Validity and contribution are separate. State accepted versus candidate scope,
actual before/after gain, the remaining obligation and the next bounded action
or stop condition. The user-facing update uses the German contribution labels.
Teams may propose classifications in their existing reports; only master
assigns final acceptance and strategic classification. No extra reporting worker
or repeated audit is requested. Correct earlier classifications with a new
superseding record when new evidence warrants it.

Do not accept or dismiss mathematical objections by majority vote. Record each
load-bearing objection and its actual proof, repair or counterexample. An
unresolved objection keeps the dependent theorem pending regardless of reviewer
counts. Independent agreement is useful evidence, not a replacement for proof.

## Completion and access

The governing question is OPT: determine s_17. G asks whether the particular
E1 value U is optimal and may be refuted by an exact admissible smaller packing.
Follow `control/RESEARCH_PROGRAM.md`; construction search remains a persistent
family alongside lower-bound and coverage work. Failed numerical searches prove
no exclusion. A new upper bound requires exact geometry, exact comparison,
non-author audit and master acceptance; preserve the old bound as history.

Complete means an exact construction at L_*, universal matching lower bound, exhaustive
case coverage, independent acceptance, standalone English LaTeX file and the
formal verification required in `PROBLEM.tex`. Neither finite sampling, local
neighbourhoods, parameter-restricted exclusions nor equivalent unproved lemmas
can replace universal coverage. Report checkpoints honestly and keep researching.

The repository is private. Local worktrees use the existing owner account.
Separate identities/machines require their own authorized credentials; never
copy tokens into prompts. No collaborator accounts are inferred. CODEOWNERS is
review routing; master-only merging is a protocol, not a claim of enforced
server-side branch protection.
