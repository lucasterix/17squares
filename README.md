# Seventeen squares: shared proof research

Two research teams, one master responsible for mathematical scope, adversarial
review, and integration. The exact unrestricted optimum is **not proved by the
current project**. The recorded bounds are `4.5625 <= s_17 <= U`, where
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

- [Construction campaign and exact admission](research/master/open-search-20260923/PLAN.md):
  runnable rational geometry checker and a rational-certificate lemma;
  **independent audit pending**. This is search infrastructure, not a new packing.
- [Nine-degree theorem CM9](research/master/chain-chord-mass-20260922/NINE_DEGREE_THEOREM.tex):
  excludes all maximum tilts <=9 degrees at L<=4.6756; **independent audit pending**.
- [Unrestricted 4.59375 candidate WP147](research/master/wp-review-20260923/REPORT.md):
  default exact verifier reproduced; **independent audit and WP-1 repair pending**.
- [Midpoint probes MP6/MP7](research/master/adjacent-chord-budgets-20260922/ADJACENT_CHORD_THEOREM.tex)
  and [reflected probes RP3/RP4](research/master/reflected-probes-20260922/CHORD_CORE_THEOREM.tex):
  positive independent audits delivered; **master review pending**.
  Teams should read the updated [handoff](control/MASTER_HANDOFF.md).
- [Claim registry](control/claims.json): exact scopes, inherited audits, fresh replay and gaps.
- [Evidence archive](archive/README.md): prior proofs, certificates, reports and retractions.
- [Verification scope](verification/README.md): what the fast checks do and do not prove.

```sh
python3 verification/run_checks.py
```

Requires Python 3.10+ and its standard library only. Checks metadata, snapshot
integrity, thirty rational parameter certificates using two kernels, and exact
packing-admission controls. It does
not install packages, fetch mathematical sources, compile Lean, or certify the
analytic proof. Green CI is not a global optimality proof. The historical
manuscript is retained as a working manuscript, not a final solution.
