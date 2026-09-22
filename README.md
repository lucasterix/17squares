# Seventeen squares: shared proof research

Two research teams, one master responsible for mathematical scope, adversarial
review, and integration. The exact unrestricted optimum is **not proved by the
current project**. The recorded bounds are `4.5625 <= s_17 <= U`, where
`U ≈ 4.67553009360455` has an exact algebraic construction.

## Start here

1. Read [AGENTS.md](AGENTS.md), [the problem](PROBLEM.tex), and [current status](control/STATUS.md).
2. **Spawner A:** use [SPAWNER_TEAM_A.md](prompts/SPAWNER_TEAM_A.md).
3. **Spawner B:** use [SPAWNER_TEAM_B.md](prompts/SPAWNER_TEAM_B.md).
4. Follow [the protocol](control/PROTOCOL.md) and [approach registry](control/APPROACHES.md).

**Every new run starts with the [team inbox protocol](control/dispatch/README.md):**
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

- [New midpoint-probe theorem](research/master/adjacent-chord-budgets-20260922/ADJACENT_CHORD_THEOREM.tex):
  six or seven larger tilts forced on explicit domains; **analytic audit pending**.
  Teams should read the [master handoff](control/MASTER_HANDOFF.md).
- [Master's reflected-probe theorem](research/master/reflected-probes-20260922/CHORD_CORE_THEOREM.tex):
  at most four large tilts excluded on thirteen domains; **analytic audit pending**.
- [Claim registry](control/claims.json): exact scopes, inherited audits, fresh replay and gaps.
- [Evidence archive](archive/README.md): prior proofs, certificates, reports and retractions.
- [Verification scope](verification/README.md): what the fast checks do and do not prove.

```sh
python3 verification/run_checks.py
```

Requires Python 3.10+ and its standard library only. Checks metadata, snapshot
integrity and twenty-nine new rational certificates using two kernels. It does
not install packages, fetch mathematical sources, compile Lean, or certify the
analytic proof. Green CI is not a global optimality proof. The historical
manuscript is retained as a working manuscript, not a final solution.
