<!-- Transcribed by the Team B spawner on 2026-09-25 from the q4repair worker's final reply
(task notification); the worker's REPORT.md write was blocked by the harness. -->

# q4repair — frozen-state one-square repair diagnostic (B-20260925-012 rev 1)

Worker `q4repair`, Team B, 2026-09-25. Queue revision 30 (`0f87e23`). Brief: `research/master/collective-charge-20260925/TEAM_B_NEXT.md` (input commit `45b213a4`). This is a bounded diagnostic. It is not a search, not a 17-square packing and not a theorem about s_17.

## Result in one sentence
The admitted Q4 v2 contract applies to the exact 12-obstacle instance extracted from the failed P2-019 state. The one capped call returned **feasible** (complete) in 0.08 CPU-s. My own code confirmed exactly that the added square fits: an axis-parallel unit square at centre (1/2, 10439/2500), i.e. [0,1]×[V−1,V], in the top-left corner vacated by the discarded left-column squares. This is a real but **trivial** constructive move. It yields 13 exactly packed unit squares in [0,V]², which carries no information about s_17. It does not repair the defect that made P2-019 fail.

## Pinned inputs
- Pilot release `76525b120834d6d7d3cbc2a3adeb1a0b07164866`:
  - `teams/team-b/runs/20260925-01/snredock/stages/stageP/BEST_P2.json` sha256 `856a994e2040e0172a979546c3d397361a599a5cb5dbaaa72a7690497074aa5e`
  - `.../stageP/records/P2-019.json` sha256 `072d61db262b8ab64b9ca341e8e6137dd9444690b8fc29d925851ae9d241831d`
  - **Same state, confirmed.** BEST_P2.best has id P2-019 and record_sha256 equal to the record bytes. The key energy equals record.best.E = 0.024841814404185491, and the key L equals job.L = 4.675599. config_for_admission.squares equals best.expanded string for string.
  - The state is a FAILURE (rigid_zero_overlap false; wall residual −0.0556, pair residual −0.0774). It is not a packing.
- Q4 v2 at origin/main `0f87e23eb3aa6b0f59f3a0170cf24d58f0e5e5c9`, `research/master/free-square-q4-v2-20260924/`:
  - solver.py `81d4ea3d…90abe477e` and rational_poly.py `67f6bb1e…c2f3c2c2`; both equal their MANIFEST entries.
  - README, MANIFEST and PROVENANCE hashes are in `extension_call.json`.
  - I ran byte-identical copies from `q4v2_pinned/`.
- **Contract** (README + source):
  - Inputs: rational L and moving side; fixed rational centres, positive sides and exact unit frames, all as rational strings.
  - On completion the solver returns a feasible exact pose or a complete infeasibility result. A timeout or nonzero exit is not infeasibility.
  - Scope: a one-square extension with closed contacts allowed. It is not a global decider or a domain cover.
  - The solver does **not** check obstacle containment or disjointness itself, so I checked both separately.

## Extraction (extract_v1.py, rechecked by check_v1.py)
- **Rationalization.** Centres are the frozen decimal strings, read exactly, so they do not change. For each frame, φ = θ mod π/2 in [0,π/2), computed as a 60-digit decimal. Then t = round_half_even(tan(φ/2)·10⁹)/10⁹ and (cos, sin) = ((1−t²)/(1+t²), 2t/(1+t²)), which is exactly unit. The angle change is at most 9.443e-10 rad. There are four distinct t values.
- **Containment.** V = 11689/2500, container [0,V]² (closed), centre convention. Squares **1, 2, 9, 14** are not exactly contained. They exceed the wall by about 0.055, 0.0021, 1.6e-4 and 0.056.
- **Overlap graph** (interiors intersect, exact separating-axis test) on the 13 kept squares: one edge, {0,10}.
- **Maximum independent subset.** Order: record index ascending. Tie rule: the lexicographically smallest ascending tuple among all maximum independent sets. α = 12, with 2 maximum sets. Chosen: [0,3,4,5,6,7,8,11,12,13,15,16], so 10 is removed. In total, 5 of the 17 squares are gone.
- **Exact validation** by independent code (edge-line cross products; bitmask brute force for the maximum independent set):
  - All 12 obstacles are contained (minimum wall clearance 0.00771) and pairwise interior-disjoint (minimum edge gap 1.49e-5).
  - These margins are at least 10⁴ times the rationalization change (about 1e-9). So the discard and overlap decisions are the same for the frozen float data.

## Instance and consumer comparison
The instance is container side V, one moving unit square and the 12 obstacles (`q4_input.json`, embedded in `INSTANCE.json`). All contract conditions hold, including wall containment and initially disjoint obstacles.

For comparison with the older consumers:
- **Fixed-angle LP:** decides one prescribed angle only.
- **FD2:** a null search that failed its known positive calibrations. It is not a decider.
- **RETRO / exact_admit / verify_n_v2:** verify whole packings rather than decide extensions.
- **Q4 v2** covers all angles. However, the witness was found at the first fixed-angle endpoint q = 0 after 2 predicate evaluations. A fixed-angle LP at angle 0 would have found it too, so Q4's rotational completeness was not exercised.

Reusing these tools is not a new theorem. My descriptions of FD2 and RETRO come only from the control/STATUS summaries.

## Extension call (run_extension_v1.py, exactly one call)
- **Run:** 60 s external cap; not capped. Exit 0, 0.094 s elapsed, 0.078 CPU-s for the child (OS).
- **Solver output:** status feasible, complete true.
- **Frontier:** 1 sector entered out of 5, then it returned.
- **Witness:** q=0, x=1/2, y=10439/2500, cos=1, sin=0, on support line pair (left, top).
- **Own recheck (check_v1.py): PASS.**
  - The frame is exactly unit.
  - The square is closed-contained, touching the left and top walls.
  - It is interior-disjoint from all 12 obstacles, with no obstacle contacts.
  - Minimum edge gap 51702008868850192729597245391871/407374086344623610000000000000000 ≈ 0.1269, to Q4 obstacle 5 (record square 7).

## Outcome (one of three)
**A specific constructive move is demonstrated, in its weakest form.** One exact unit square was re-docked into the free top-left corner among the fixed maximum-independent anchors, and the pose was rechecked exactly.
- The move restores 13 of 17 squares, and 13 squares fit trivially into side 4.6756 (16 fit axis-parallel).
- It is not evidence that these anchors admit the 4 further squares needed for 17.
- It is not evidence that the anchors must be changed.
- The pipeline works end to end: frozen failed state → exact rational anchors → admitted Q4 v2 → exactly checked added square.
- An unrestricted one-square extension cannot diagnose this defect: the 5 discards free a whole corner, so the answer is trivially yes.

Whether the 12 anchors admit 5 additional squares remains open. The free area is 21.86 − 12 = 9.86, so area gives no obstruction. Q4 v2 is a one-square tool, and sequential refill is not authorized and would not be complete.

## Later design (text only, NOT authorized)
**Localized re-dock with the Q4 centre box.** The additional information is, for each discarded square i (1, 2, 9, 10, 14), a closed rational centre box around its frozen centre, e.g. ±0.06. Q4 v2 already supports this box, so the question becomes "can square i be re-docked near its defect?" instead of "anywhere?".

**Calibration gate before any use:** on the exact E1V-at-V packing, remove one square and require:
- a positive control: a box around its true centre returns feasible, and the own recheck passes;
- a negative control: a box inside an occupied region returns a complete infeasibility within 60 s.

A complete infeasible answer for a localized box would show that the anchors must change *locally*. A feasible one is still only a single-square step.

## Budget
- **Elapsed:** 02:36:12Z to 02:44Z (under 10 min).
- **CPU:** extract 0.06 s ×2, check about 0.09 s ×3 (one aborted), extension child 0.08 s, plus interpreter and git startups. The total is well under 5 CPU-s against the 120 s cap.
- **Processes:** at most 2 at once (parent + child). One extension call.

## RESULT_REVIEW classification
- **Validity stage:** reported, author-checked. Exact own recheck PASS; no independent adversary yet.
- **Contribution:** Absicherung / Technischer Fortschritt (the pipeline works). Mathematically: **Kein belegter zusätzlicher Gewinn** for s_17.
- **Changed bounds:** none; the interval stays 23099/5000 < s_17 ≤ U.
- **Remaining gap:** the joint 5-square refill of the P2 anchors, or a localized diagnosis.
- **Decision:** stop this unrestricted route. Continue only via a separately authorized, calibrated localized design.
