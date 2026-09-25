# Construction gate after A32/B27 receipts

25 September 2026. Baseline: 7250a76cb46a8f107b61165d0c231ad7a27a68f5.
Team A inspected through 76dbc8d21772ed865aa0bd986882b323c2edfd02;
Team B through 5fc15c111865dc14a653091003429231ff5a5e0a.
New substantive B delivery: bdf5c334d7c54e5377f6f8f47a51cd979cf42d15.

**No new bound, complete residual exclusion or optimality proof.**
The bounds remain 461300/99853 < s17 <= U.

A32 receipt confirms all three bounded tasks have actually started: the
non-author budget-scope audit, common-angle profiles and independent convex
slice orders. This is launch information, not a mathematical result. B27 is
also received; stage 2b has a completed author consolidation and a running
non-author check, not yet a released completed delivery. Do not relaunch it.

## RR-20260925-075 — RETRO repairs delivered; four byte repairs checked

Validity: triaged; the four specified line-ending repairs are directly
verified. Contribution: technical progress / verification only. O1/O8, P0/P8.

The master read the full CLARIFICATION_v2.md, CHECK_ADDENDUM_v2.md,
PROPOSAL_NEXT_v1.md, the complete 83-line components_v2.py and its stated
input/output structure. Immutable copies and hashes are in INPUTS.json.
No calibration campaign, original packing-certificate replay, or complete
recheck_v2/rates_recompute integration was performed this round.

D1-D5 are explicitly addressed: n29's conditional run, the actual v2 driver,
SLP/source labels, consistent timing units and the limitations of the source
record identification. The non-author check reports consistency. The count
and broad weak-calibration verdict are unchanged. In particular n17 CPU time
is not present in the raw records; summed per-start wall time is not CPU time
or campaign elapsed time. Public record labels remain source-reported; this
turn did not re-research them or confirm the whole release independently.

A concrete reproducibility defect was repaired in bdf5c334: four Windows
stdout captures had been normalized to LF in the original Git blobs while
their manifests pinned CRLF. The master compared the original and repaired
immutable blobs for all four files. Each differs only by CRLF normalization;
each repaired blob matches its existing manifest hash; each original blob
does not. LINE_ENDING_RECONCILIATION.json records both full commit IDs and
both hashes. The new local `.gitattributes` disables text normalization for
these four named files only.

Therefore cite bdf5c334 for a byte-complete checkout of those manifest members,
while retaining the old commit as historical evidence. Do not claim that the
old Git snapshot already reproduced every manifest byte. This does not change
any numerical configuration, verdict or count. Full release admission remains
separate and is not a prerequisite for the construction design gate below.

Decision: close the requested documentation-repair assignment as delivered.
Do not send another worker to redo D1-D5, the 513-file audit or the numerical
calibration. Preserve the recorded evidence limitations.

## RR-20260925-076 — SN-REDOCK: new construction design, corrected pilot gate

Validity: planned experiment, not an executed result. Contribution: no
demonstrated additional packing gain; an explicitly new construction move.
O1, P0/P8 and the independent construction branch.

The proposal preserves the internal geometry of six labelled groups from the
admitted JOINT witness, while allowing finite rigid rotations/translations,
reflections and exchanges between groups. The seed is an E1-derived
nonpacking with individually legal components. This is a concrete change of
move space, not an increase in old random seeds. Its potential benefit is to
cross barriers requiring coordinated motion. It is still a restricted,
E1-dependent search; failure cannot certify that a better packing is absent.

The proposal and independent addendum were read completely. Their P1-P3
repairs are required in the preregistration: the scramble control is a
functionality check rather than evidence of statistical superiority over a
different random-start population; run order and total caps must be explicit;
all actually used code/data versions need full immutable pins.

### Additional master finding M4: k is not invariant

The statement that rigid group motion keeps the search in k=7 is false.
Rotate the four initially axis-parallel squares with labels {2,6,9,15} by
the rational rotation (cos,sin)=(3/5,4/5), and translate the entire group so
that its bounding box is centred in the original container. All their
relative distances and internal geometry are preserved. The transformed
state is still contained. Those four unsigned tilts now exceed 1/64; the
other seven exceptional squares were not changed. Hence k changes from
7 to 11.

This is an exact countercheck of the SEARCH PARAMETRIZATION, not an actual
packing. `check_class_invariance.py` uses rational arithmetic, verifies unit
rotation, containment and internal-distance preservation, and records all
transformed poses in CLASS_INVARIANCE_CHECK.json. The angle classifier is
exact here: every nonzero minimum absolute frame coordinate exceeds 1/64,
and sin(1/64)<=1/64. No floating-point angle comparison is used.

The six original group labels also need not remain the connected components
of the current short-neighbour graph: new inter-group edges may form. Internal
edges are preserved during rigid motion; the full-DOF polish need not preserve
even those. Treat the groups as a fixed parametrization of the initial
pieces, and classify every resulting packing afresh. Do not restrict the
consistency gate to k=7 or apply a k=7 theorem to every search state.

### Authorized next step: implementation and controls only

B-004 revision 11 authorizes a bounded Stage 0 + smoke + Stage P pilot after
the versioned preregistration and independent implementation check in
TEAM_B_NEXT.md. Stage W remains unstarted and unauthorized at this checkpoint.
The pilot must show that the new rigid-group engine, exact-output path and
retention actually work on known E1V pieces. Its maximum aggregate CPU budget
is 50 minutes (10 Stage 0, 10 smoke, 30 Stage P), with at most three processes
and a 60-minute elapsed cap for the executed pilot. These are upper bounds,
not a requirement to consume them.

Retain the proposed fixed P1/P2 thresholds (80/100 mild, 10/100 scrambled) as
functionality gates. They are not calibrated probabilities of detecting an
unknown improved packing. Preregister a balanced execution order and all
caps before outcomes are seen. A truncated stratum is incomplete, not a
completed 100-start rate. Return deterministic failures, actual cost and
exactly admitted known-target hits. No increase of thresholds, seeds, budgets
or polishing effort in response to a poor result.

Only after this pilot's new evidence is independently checked will the master
decide whether the proposed W search is informative and how to bound it.
An exact improved packing discovered at any stage takes priority and follows
the existing independent/master admission path immediately. A null contributes
no lower bound or coverage percentage.

## Next-run ownership

- A32 remains unchanged; its three active workers and dynamic adversaries
  continue without interruption. Do not send A another copy of the new pilot.
- B28 revises only B-004 to implementation/control work with the above gates.
  B-011 revision 7 preserves its existing stage-2b check/consolidation.
- Master retains every earlier integration backlog item. This checkpoint
  supplies a concrete construction decision and an exact scope correction;
  it does not replace the proof research with another unlimited computation.
