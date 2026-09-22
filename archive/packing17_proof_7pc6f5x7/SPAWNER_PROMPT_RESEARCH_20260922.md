# Research direction after the independent master replay, 22 September 2026

You are the spawner and research coordinator. The master has not spawned
agents. Continue the existing task under its no-web/no-connected-source rule.
Use the current project's artifacts and original reasoning; do not consult
unrelated projects or conversations. The final objective is still the exact
unrestricted optimum, its construction, the candidate comparison, and the
requested Lean proof. No partial result may be presented as that final proof.

Read `reviews/master_20260922/ASSESSMENT.md`, the proofs in
`reviews/master_20260922/RESEARCH_LEMMAS.tex`, and the three new job briefs
listed below. Do not begin by rediscovering already delivered results.

## Accept the actual progress and retire completed work

The master independently replayed all 132 saved local multiplier identities
and signs, and 44 exact nonnegative expansions covering all 1024 reduced
branch assignments. M<1024 was checked exactly. All 129 unavailable branches
of the 20 retained pairs have a negative atom below -1/20. The radius eta=6e-6
survives with repaired rational constants D=7, C=8, Lip=12. The portable checker
`reviews/master_20260922/replay_local.py` uses standard Python, no solver or
producer arithmetic libraries. A perturbed multiplier was rejected.

Package this local result once, with the precise 48-coordinate domain and
square 9 free, then remove it from the main research queue. Do not rerun
thousands of already certified identities or optimize the radius unless a
specific global complement proof needs that improvement.

All eleven angle certificates were replayed; B1/B2/B3/B6/B7 give bounds greater
than the rigorous upper enclosure U<4.6756. Keep this real progress. However,
these are applications of the cell lemma, not delivered robust-LP certificates.
Maintain separate registry entries for those two mathematical mechanisms.

## New facts requiring independent mathematical audit

The master has supplied full proofs, not missing-lemma placeholders:

* The chord-core argument A'' is repaired using open intervals of a common
  length. Every admissible packing with L<=4.6756 has at least TWO tilts >1/64
  radians (about 0.89525 degrees), including all L<U. This is a uniform,
  quantitative condition, stronger than merely requiring two nonzero angles.
* The present cell family really cannot certify a box containing an angle
  vector with THREE tilts >delta* (about 5.3116 degrees). The previous round
  had only a grid search; now there is an analytic proof for the exact stated
  family. Every m-by-n rectangular grid with mn<=16 is dominated by 4x4 within
  that same relaxation. Searching more grids or a finer angle mesh cannot
  overcome this obstruction. It says nothing against stronger coupled methods.
* A new moving-missing-cell theorem couples horizontal and vertical placement
  information for FIFTEEN nearly axis-parallel squares. It removes their thirty
  centre variables from a necessary-condition problem, retaining two squares
  and at most six monotone threshold parameters. It is a relaxation, not an
  asserted equivalence. It supplies a genuinely different next attack.
* An exact two-square witness at L=4.67 defeats the separate integer chord
  budgets but violates the coupled grid condition. Use it as a negative control;
  do not waste a round trying to prove those separate budgets infeasible.

Assign `jobs/M20260922_AUDIT.md` independently of the authors of the earlier
structural/cell reports. Pending audit, mark these new proofs MASTER_PROVED /
AWAITING_INDEPENDENT_AUDIT. Do not silently promote a numerical check to a proof.

## Move the search into genuinely new domains

Two concrete research briefs are ready, and can run independently:

* `jobs/M20260922_MISSING_CELL.md`: attack the coupled fifteen-core/two-square
  relaxation. The target is either an exact exclusion with complete parameter
  coverage, or an exact feasible relaxation witness revealing the missing
  information. An exclusion would force at least three tilts >1/64; a witness
  would block this relaxation and guide a materially stronger one. It would
  not refute the original optimum. Do not claim success from a failed optimizer.
* `jobs/M20260922_COUPLED_LP.md`: produce a genuine coupled placement certificate
  on a continuous angle box with at least three tilts >delta*. The brief gives
  a concrete first box that the current cell family cannot handle. Preserve
  the OR over separating branches, share valid partial-branch certificates,
  and retain the angle dependence of equilibrium residuals. An actual exact
  exclusion, or a precise certified obstruction to the proposed relaxation,
  is required; another LP reformulation is not a deliverable.

Keep an independently formulated global geometry/algebra route alive as well.
Give fresh explorers the original problem and only the established lemmas they
need, rather than this entire favored-approach narrative. A useful independent
task must name a concrete invariant or construction involving more than one
pair and explain which unresolved class it would exclude. Do not accept an
unproved "capacity of sixteen" claim as a new lemma. Do not repackage the already
known five-cycle example as new progress without a new global coverage argument.

Do not use a fixed assignment of N agents to a strategy. Allocate and redirect
work as mechanisms survive or fail. Group work by mathematical mechanism and
terminal gap. Preserve different routes through multiple rounds; transfer a
proved idea across families only after its real scope and failure modes are
clear. An elegant equivalent reduction is still blocked at its missing theorem.

## Necessary infrastructure, kept subordinate to the mathematics

Before reusing the old interval B&B engine, replace floating-volume-based
acceptance with an integer count of unresolved leaves and an auditable coverage
tree. Its exact feasible nine-square counterexample must no longer be labelled
infeasible. Witness-tracking mode cannot issue a global verdict. Keep symmetry
normalization and projection-disjunction correctness separate from acceptance
tests. Do not launch a large proof computation on the old success predicate.

Do not make the unverified 4.64 continuum depth ceiling the basis for closing
off unrelated families. It remains conditional. Do not spend a main research
slot replaying it unless an active argument needs it.

Update one canonical live registry and state. Archive superseded statuses:
the current Markdown registry still has a PROVED multiplier-independence row
followed later by its retraction; the JSON state is still the original prepared
state; several REPORT.md files contain initial plans although results exist.
Workers write in distinct directories. Only the coordinator changes shared
acceptance records and the aggregate manuscript. Preserve the master audit files.

## What the next round must return

For each accepted item give the quantified theorem, its exact domain, proof or
certificate, independent audit, and the specific previously unresolved domain
it removes. For each failure give an exact counterexample, a failed identity,
or a precisely stated bottleneck. A new gap equivalent to all of G is a blocked
route, not a near-proof. Reopen it only with a materially new mechanism.

Report the remaining complement explicitly. A positive-radius box is not
measure zero; excluding positive volume is not completeness either. Do not
describe the current global bound as improved when it remains 4.5625, but do
not erase actual domain exclusions by saying literally nothing has advanced.

Continue subsequent rounds after failures. The final stopping criterion remains
a complete affirmative proof that survives adversarial audit and covers the
formalization obligation. Internal progress reports must stay candid while
that target is unresolved. No proof claim may rest on a solver status, a
sampling grid, an incomplete branch cover, or a merely conditional lemma.
