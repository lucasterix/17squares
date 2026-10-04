# Revision-4 notes for resumed workers (h16w, rti, cons-class, cons-lpx)

Appended by the Team B spawner (2026-09-23) to each resumed worker's original
prompt (teams/team-b/runs/20260923-01/prompts/<worker>.md) together with its
RESUME NOTE. The first wave-4 attempt stopped at about 19:00 UTC with an access
error of the agent service (not a usage limit); checkpoints and files are intact.

## Common

Read teams/team-b/runs/20260923-02/WORKER_RULES_ADDENDUM.md (queue revision 4:
WP147, CM9 and F15 ACCEPTED; H16-R3 audited by both teams, master review
pending). Read research/master/state-review-20260923/TEAM_B_NEXT.md and the
"Work in progress" section of research/master/state-review-20260923/REPORT.md,
which comment on your WIP. Your checkpoint.json and files are intact: continue
from next_steps; no processes of yours are still running.

## h16w (at most 2 processes)

The master: "H16W WIP at width 1029/1000 is a candidate, not the desired
5479/5000 result; deliver the complete packing-to-rule implication and exact
continuum certificate before promotion." Do not restate the 5479/5000 target as
achieved at 1029/1000. Deliver: the proved statement for the largest width w1
actually certified (with every boundary case and the exact tiling of the
parameter space), the packing-to-rule implications written out (every lemma
that turns an admissible packing into the combinatorial/grid rules the
certificate uses), and the coverage difference against the ACCEPTED CM9 and F15
(sorted-tilt language: CM9 gives tau1 > 9 deg, F15 gives tau3 > 1/64 rad; M3 at
w1 would give tau3 > t(w1)). Tight-grid failures at larger widths are a precise
obstruction to the mechanism, not a global impossibility: state them as such.

Revision 5/6 correction (spawner, 2026-09-24; applies to h16w AND h16w-adv): H16-R3
is master-ACCEPTED (queue rev 5). The accepted C14 pair-rank corollary (master
MASTER_LEMMAS.tex, rev 5) says: in C14 (tau3 > 1/64 rad >= tau4) every PAIR among
the three exceptional squares contains a width > 5479/5000, i.e. at least TWO
large widths, not all three (abstract triple (6/5, 6/5, 33/32) passes every pair
condition). A valid M3 (>= 3 widths > w1) may therefore ALSO add coverage inside
C14; the coverage difference must be computed against CM9, F15, H16-R3 and the
pair-rank corollary without discarding the C14 part (research/master/
new-routes-20260924/TEAM_B_NEXT.md). An earlier spawner message to h16w that said
"all three" was wrong and is withdrawn.

## rti (at most 2 processes)

The master: exact first-order feasible rays at levels H0-H4 obstruct those
particular relaxation levels only; they are not a nonlinear smaller packing.
Reopen a blocked level only with a new NECESSARY geometric constraint (finer
actual-position / window rules are new; more names for the same gap are not).
Any local rigidity result needs a nonlinear argument and a separate global
bridge. Do NOT share or assert an active set as E1's until the neutral worker
`e1-contacts` (teams/team-b/runs/20260923-02/e1-contacts/) reconciles 22 vs 24
pairs; document your own inventory's indexing (0-based order in
candidate_data.json or other), data (E1, E1V, flexed copy), contact definition
(closed intersection vs stressed constraint) and zero multipliers.

## cons-class and cons-lpx (at most 3 processes each)

Adopt teams/team-b/runs/20260923-02/CONSTRUCTION_RULES_v2.md for every batch
from now on: remove any `L < U - 1e-9` (or other tolerance) freeze gate — use
NEW versioned runner files, never edit a runner in place after a batch used it;
retain every apparent below-U value and every near-threshold case (float side
in [U, U + 1e-6] or residuals in (-1e-9, 0)) in FROZEN/ or NEAR_U/ with numeric
originals and separate exact reconstructions; run the negative controls
(synthetic records at U - 1e-12 and U + 5e-7 must be retained); pin runner and
algorithm hashes, RNG state and deterministic iteration budgets per batch, and
label wall-clock-limited batches. Retroactively scan the logs of your completed
batches for any float side below U or within 1e-6 of U and retain those cases.
Your formulations are LABELLED restricted experiments (cons-class: designated
narrow classes; cons-lpx: fixed rational angles, narrow squares at exactly 0):
state this in every record; nothing is exhaustive.
