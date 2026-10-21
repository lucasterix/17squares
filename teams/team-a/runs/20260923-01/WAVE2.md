# Wave 2 of run 20260923-01 (spawner decision, 2026-09-23)

The user asked for more parallel capacity. Wave 1's workflow (`launch_workflow.js`,
run `wf_b9dfe0c3-85a`) still runs its three research workers and their stage-2
adversaries. Wave 2 (`launch_wave2.js`) is a second, concurrent workflow. It
takes work that wave-1 results unblocked, plus open obligations that nobody
had been assigned. Immutable input for everything wave 1 delivered: commit
`8a8f82d` on `codex/team-a`.

| Worker | Kind | Object | Why now |
|---|---|---|---|
| `adversary-o1r` | audit | TEAM-A-R02-O1R (Lemma R) @ `8a8f82d` | new candidate from `adversary-rp4o1`; needs a non-author adversary |
| `verify-x5-repair` | audit | the repair of STRUCT Theorem X(5) by `resolve/adversary-struct-f0` @ `8a8f82d` | severity `proof-gap`; A-JX depends on STRUCT, so the repair itself gets a non-author check |
| `chain-audit-tkpg-ta1` | audit | TKPG and TA1 (inherited, not newly audited during migration) | foundation of every fifteen-core result; becomes load-bearing if A-JX closes the class |
| `sc1-audit` | audit | SC1 (`SAME_CELL.tex`, 16,120-leaf certificate) | same reason: `F > D` exclusion is half of any fifteen-core closure |
| `ff1-manuscript-audit` | audit | FF1 and the SC1/FF1 write-up in `archive/legacy_workspace/SOLUTION.tex` | STATUS: "the later manuscript SC1/FF1 write-up still needs its own final adversarial check" |
| `e1-exact-at-U` | audit | E1 (inherited-exact construction at `U`) | the construction half of the final theorem; no fresh independent exact check on record |
| `coverage-map` | synthesis | exact map of excluded domains from all audited or candidate results, and of the complement | directs the next rounds; quantifies what a fifteen-core closure contributes to G |
| `fourteen-core` | research (new family A-14) | exactly three tilts `> 1/64` with max tilt `> 8.03 deg` (outside FF1), and the analogous token structure | the next class after fifteen-core, as the prompt directs ("shift some effort toward linking it to broader angle cases") |
| `closeout/replay-*` (4) | replay | every wave-1 checker delivered at `8a8f82d` | the LAUNCH.md after-run checklist step 1, parallelised |

The rules (`WORKER_RULES.md`) apply unchanged. Stage 2 applies as in wave 1:
one resolver for each FAILED/REPAIRABLE finding, and one non-author adversary
for the new statements of `fourteen-core`. Not assigned, on purpose: master's
saturation-transfer lemma (`control/MASTER_PLAN.md`, master's own next
target), extending RP to `m >= 5` (Team B), and any refinement of decimals.
