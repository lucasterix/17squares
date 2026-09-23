# Team B round 20260922-01 — plan

- Spawner: Team B (Claude Code, Windows clone `17squares-team-b`, branch `codex/team-b`).
- Baseline: `origin/main` = `origin/codex/team-a` = `origin/codex/team-b` =
  `c91f22d4ed1227e7af2fe79fa63b3b7825bcfff6` (fetched 2026-09-22). No PRs open.
- Baseline replay: `python verification/run_checks.py` PASS (705 snapshot hashes,
  13 claims, 25 certificates, independent-kernel replay). Integrity/arithmetic only.
- Environment: Python 3.12 standard library only (no numpy/scipy/sympy, no
  pip installs), 16 cores, no TeX engine, no Lean. Proof arithmetic uses
  `fractions.Fraction`; floats only in discovery code, never in a certificate.
- Team A handoff: none yet (Team A branch equals baseline). No cross-audit is
  pending on our side. RP3/RP4 remain master-proof-audit-pending (Team A audits).

## Position at baseline

G is open. Recorded bounds `4.5625 <= s_17 <= U ~ 4.67553009360455`. Every
inherited exclusion is either count-restricted near-axis (FC1, FF1, RP3/RP4
conditional) or confined to the fifteen-near-axis class (TKPG/TA1/SC1). The
candidate E1 has tilt multiset {0 x10, ~36.62 x1, ~39.80 x6}; no inherited result
reaches configurations with several tilts in the large band. See `COVERAGE.md`.

## Portfolio (families, not fixed allocations)

Families are grouped by the mathematical information they use. Every candidate
gets a non-author adversary. Worker output lives in `runs/20260922-01/<worker>/`.

| Worker | Family | Information used | First deliverable |
|---|---|---|---|
| `lp-branch` | B-LP translation elimination | fixed-angle SAT disjunction, LP duality | exact LP/dual derivation incl. boundary; a concrete pair-supported Farkas certificate on a nonzero angle box, or an exact obstruction |
| `dtl-audit` | B-DTL (adversary) | chord profiles, lattice transversals | from-scratch audit of r4 DTL-DRAFT: Facts 1-3, windows, strictness, container sections, Phi corollary |
| `dtl-coupled` | B-DTL coupled incidence | several directions with shared identities | a coupled multi-direction counting lemma with exact identity coupling; a certified excluded domain reaching large tilts, or an exact witness defeating the coupling |
| `struct-extremal` | B-STRUCT decomposition / extremal | contacts, voids, compression, minimality | a concrete falsifiable lemma about minimal packings, tested against E1 and relaxation witnesses; proof or exact counterexample |
| `large-band` | B-LARGE wall/strip waste | boundary strips, corner/wall waste, projections of large tilts | an exact lemma controlling squares with fold angle in a large band near walls/strips; a new excluded domain with many large tilts, or exact obstruction |
| `m5-flow` | B-M5 conditional on RP4 | reflected probes, Hall/flow capacity | an explicitly conditional Hall/flow obstruction for two extras at m=5, with a proof that the incidence abstraction follows from geometry — or an exact feasible abstract pattern blocking it |

Deliberately not assigned: extending RP4 in every worker; refining H/spacing/
endpoint decimals of the four-T theorem; the fifteen-core programme (Team A);
local stress/critical-cone work (secondary); formalization (nothing stable
enough from Team B yet).

## Adversarial schedule

- `dtl-audit` is the adversary for the inherited DTL draft (author: r4 E2 explorer).
- Each candidate returned by an explorer gets a fresh adversary worker that did
  not author it, reading only the delivered files, re-deriving geometry
  independently of the producer's checker.
- Cross-team: any A handoff naming global-facing claims is audited from its
  immutable producer commit via `git show`/detached worktree, written here.

## Rules given to every worker

AGENTS.md, PROTOCOL.md, STATUS.md corrections. No web/connected sources, other
projects or old conversations. No Git mutations. Write only under the assigned
directory. Exact arithmetic for certificates; no `python -O`. Report
incrementally to `REPORT.md` (template), keep final chat reply short, and never
call partial work a proof. Actual equations/lemmas/constructions/counterexamples,
not confidence updates.

## Checkpoint plan

Commit Team B paths only after inspecting diffs; run each claim's checker plus
`python verification/run_checks.py`; push `codex/team-b`; open a draft PR to
`main` for A/master review. Proposed shared-file edits (STATUS, APPROACHES,
claims.json) go into `PROPOSED_SHARED_EDITS.md`, not into the files.

## Intake of master queue (received mid-run)

`control/dispatch/team-b.json` revision 1 at `origin/main` `e2db457` appeared
after this run started. Receipt: `INTAKE.json` (manual; read via `git show`,
no merge while workers write). B-20260922-001 (reconcile m5 with MP6/MP7):
adopted by `m5-flow`, worker informed of MP6/MP7 at input commit `4973931`;
decision recorded on delivery. B-20260922-002 (global routes must deliver a
certificate or obstruction): already running/partly delivered — LP obstruction,
HALFVOID/MINRED, DTL audit; adversaries assigned for each candidate.

## Decision on B-20260922-001 (2026-09-23)

Continue (not redirected): `m5-flow` delivered a new conditional mechanism, not a
re-derivation of MP6/MP7: conditional on D1-D3, F1 (all tilts <= 8.28 deg) forces
>= 13 tilts > 1/64 rad, F2-F13 force >= 10 tilts > delta_k; exact coverage
difference in `m5-flow/M5_THEOREM.tex` Sec. 10. Adversaries `m5-flow-adv-proof`
(analytic) and `m5-flow-adv-comp` (computational) assigned.
