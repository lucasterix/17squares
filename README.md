# Seventeen squares: shared proof research

Two research teams, one master responsible for mathematical scope, adversarial
review, and integration. The exact unrestricted optimum is **not proved by the
current project**. The recorded bounds are `23099/5000 < s_17 <= U`, where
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

- [EXT46198 admission](research/master/collective-charge-20260925/REPORT.md):
  **accepted** strict unrestricted bound **4.6198**, complete new primary and
  independent sweeps plus analytic audit; exact gain 4447/499265000 over EXT461.

- [H16W105 admission](research/master/h16w-admission-20260924/REPORT.md):
  **accepted** after two fresh complete exact replays and master proof review;
  at L<=4.6756 the third-largest unsigned tilt exceeds 2.9415 degrees.
- [SI20 admission](research/master/si20-admission-20260924/REPORT.md):
  **accepted** exclusion of the specified C14 constant-hole orbit; 4854 records,
  7732624 exact leaves and complete closed angle coverage freshly checked.
- [New grid-deficit draft](research/master/h16w-admission-20260924/DEFICIT_SATURATION.tex):
  a general conditional containment lemma, assigned for independent audit;
  no new global exclusion is claimed. Queue revision 11 gives both teams
  concrete next steps.
- [EXT461 acceptance](research/master/progress-review-20260924/REPORT.md):
  the strict unrestricted lower bound 461300/99853, with external attribution
  and complete audited evidence.
- [Prior delivery review](research/master/status-review-20260924-r10/REPORT.md):
  historical pre-admission H16W/SI20 status and independently audited RDZB candidate.

- [Comprehensive evening review](research/master/state-review-20260923/REPORT.md):
  accepted results, actual searches, remaining cases and next-team briefs.
- [WP147 acceptance](research/master/wp-master-audit-20260923/REPORT.md):
  weaker valid unrestricted lower bound **147/32**, two fresh complete replays;
  separate optional-resume defect WP-2 documented and subsequently repaired.
- [Fifteen-core exclusion F15](research/master/fifteen-review-20260923/REPORT.md):
  **accepted** via Route I-X; at L<=4.6756 at least three tilts exceed 1/64 rad.
- [Nine-degree theorem CM9](research/master/chain-chord-mass-20260922/NINE_DEGREE_THEOREM.tex):
  **accepted** after independent audits and master review; mixed angles remain.
- [Construction campaign](research/master/open-search-20260923/PLAN.md):
  RC1 analytic lemma accepted; all 49 original frozen exact exports pass master
  replay and lie strictly above U. Nine formulations now report no improvement.
- [Current handoff](control/MASTER_HANDOFF.md): accepted theorems, remaining
  integration work, current team receipts and revision-11 assignments.
- [Claim registry](control/claims.json): exact scopes, inherited audits, fresh replay and gaps.
- [Evidence archive](archive/README.md): prior proofs, certificates, reports and retractions.
- [Verification scope](verification/README.md): what the fast checks do and do not prove.

```sh
python3 verification/run_checks.py
```

Requires Python 3.10+ and its standard library only. Checks metadata, snapshot
integrity, scoped rational parameter certificates, exact packing-admission
controls, 49 exact exports, full-run record identities and SI20 closed angle unions. It does
not install packages, fetch mathematical sources, compile Lean, or certify the
analytic proof. Green CI is not a global optimality proof. The historical
manuscript is retained as a working manuscript, not a final solution.
