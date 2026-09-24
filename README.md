# Seventeen squares: shared proof research

Two research teams, one master responsible for mathematical scope, adversarial
review, and integration. The exact unrestricted optimum is **not proved by the
current project**. The recorded bounds are `461300/99853 < s_17 <= U`, where
`U ≈ 4.67553009360455` has an exact algebraic construction.

The objective is to determine `s_17`; equality with U is a testable conjecture.
Our [research program](control/RESEARCH_PROGRAM.md) keeps three tracks active:
better actual packings, universal lower bounds, and exhaustive closure. Team B
leads construction search; Team A independently audits candidate certificates.

## Start here

1. Read [AGENTS.md](AGENTS.md), [the problem](PROBLEM.tex), and [current status](control/STATUS.md).
2. **Spawner A:** use [SPAWNER_TEAM_A.md](prompts/SPAWNER_TEAM_A.md).
3. **Spawner B:** use [SPAWNER_TEAM_B.md](prompts/SPAWNER_TEAM_B.md).
4. Follow [the protocol](control/PROTOCOL.md) and [approach registry](control/APPROACHES.md).

**Every new run and planning wave follows the [team inbox protocol](control/dispatch/README.md):**
read the latest [A queue](control/dispatch/team-a.json) or
[B queue](control/dispatch/team-b.json) from `origin/main` and commit a receipt.
Master's next mathematical target is in [MASTER_PLAN.md](control/MASTER_PLAN.md).

Both spawners dynamically launch workers. The master remains the mathematical
integrator. Neither spawner is the other team's supervisor.

## Separate workspaces

Use a separate clone or Git worktree for each spawner. On this machine, the
master checkout is `17squares`; the prepared team worktrees are its siblings
`17squares-team-a` and `17squares-team-b`, on branches `codex/team-a` and
`codex/team-b`. Never switch a branch underneath another process.
See [local setup](docs/LOCAL_SETUP.md).

On another machine:

```sh
git clone https://github.com/lucasterix/17squares.git
cd 17squares
git switch codex/team-a   # use codex/team-b for Team B
python3 verification/run_checks.py
```

Clone separately for the other team. This private repository requires an
authorized GitHub identity; a branch or prompt does not grant account access.

## Evidence and verification

- [Newest team status](research/master/status-review-20260924-r10/REPORT.md):
  H16W corrections complete, SI20 dependency map delivered, ZB angle-profile
  candidate independently audited; current experiments and revision-10 tasks.

- [Late audit/release deliveries](research/master/progress-review-20260924-late/REPORT.md):
  WP-2 cross-review and both H16W audits complete; ER6-Plus/flow formally released.
- [Latest progress and EXT461 acceptance](research/master/progress-review-20260924/REPORT.md):
  stronger external lower bound admitted; SI20/H16W audits delivered, final
  master integration pending; next-team briefs and queue revision 9.

- [Comprehensive evening review](research/master/state-review-20260923/REPORT.md):
  accepted results, actual searches, remaining cases and next-team briefs.
- [WP147 acceptance](research/master/wp-master-audit-20260923/REPORT.md):
  improved unrestricted lower bound **147/32**, two fresh complete replays;
  separate optional-resume defect WP-2 documented and repair queued.
- [Fifteen-core exclusion F15](research/master/fifteen-review-20260923/REPORT.md):
  **accepted** via Route I-X; at L<=4.6756 at least three tilts exceed 1/64 rad.
- [Nine-degree theorem CM9](research/master/chain-chord-mass-20260922/NINE_DEGREE_THEOREM.tex):
  **accepted** after independent audits and master review; mixed angles remain.
- [Construction campaign](research/master/open-search-20260923/PLAN.md):
  RC1 analytic lemma accepted; admission hardening queued. Four formulations
  ran; all 49 frozen exact exports pass master replay and lie strictly above U.
- [Current handoff](control/MASTER_HANDOFF.md): H16-R3 cross-audit delivered,
  C14 conditional/partial; RP/MP audits delivered without repeat assignments.
- [Claim registry](control/claims.json): exact scopes, inherited audits, fresh replay and gaps.
- [Evidence archive](archive/README.md): prior proofs, certificates, reports and retractions.
- [Verification scope](verification/README.md): what the fast checks do and do not prove.

```sh
python3 verification/run_checks.py
```

Requires Python 3.10+ and its standard library only. Checks metadata, snapshot
integrity, thirty rational parameter certificates using two kernels, and exact
packing-admission controls, new audit-package integrity and 49 exact exports. It does
not install packages, fetch mathematical sources, compile Lean, or certify the
analytic proof. Green CI is not a global optimality proof. The historical
manuscript is retained as a working manuscript, not a final solution.
