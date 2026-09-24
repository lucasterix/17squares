# Incoming results received during the structural research turn

Latest released pins read: A f81ccf414d38392899514812d0b11fa45d863eee,
B 356309d3efa6edb28c753fcc9a6ec01d40b307b8. Read-only Git objects;
no team worktree edits or automatic merge.

## RR-041: joint model and wall-adaptive core

The full A run-18 `joint-audit/REPORT.txt` is delivered. It independently
rederives the distance inequality, checks every exact row and perturbation
bound, reads the whole adaptive-core proof, and verifies the same scoped
limitations. No load-bearing objection. Its source and result are separately
replayed unchanged by the master; see REPLAY_RESULTS.json.

Decision: **admit JOINT-CEILING and WALL-ADAPTIVE-CORE**, separately from the
original COREBAR-CEILING. The later witness data do not inherit the older audit.
The open/interior-row convention and dependency repairs of RR-039 apply.
For arbitrary near angles the necessary rows are the actual ATC open chords;
at the witnesses' zero near angles these give the stated bars. Closed strict
bar separation is a sufficient witness check, not an extra necessary premise.

Additional adopted wording: reduce relative delta modulo a quarter turn before
using cos(delta)+sin(delta); the displayed absolute-value formula was correct.
The adaptive bound H refers to the **centre's** distance from the wall. The
reference/actual frames must both be genuine unit frames. The other square's
frame is confined to its stated box; it is not freed by the all-angle claim.
Simplification provenance is exact uniform scaling to 2337/500 followed by
rounding centre coordinates to 1e-9; the certificate does not rely on the
numerical provenance. The independent checker reproduces it.

The universal wall lemma is an admitted proof ingredient, not a global lower
bound. The original (10,0) application requires L<=4.674. The auditor additionally
checks nine of ten witness overlaps by the same filter, six using only the
left/bottom walls and therefore independent of the upper/right walls. For
example square 1 against 7 gives the exact negative SAT margin
-98707672375312654270379209/58620251737534447355000000000 at rho=1e-6.
The left-wall version is obtained directly from w/2<=a'_x<=a_x+rho; the same
translated inner-obstacle proof applies. These six centre/frame neighbourhoods
remain excluded at every container side. This strengthens the *local* application,
not its availability at every possible packing. Fifteen other poses are unused.

Legal E1V controls are exact. The auditor's additional E1-at-U decimal-data
control is treated as a numerical-data consistency check, not a new exact
construction or a replacement for E1's inherited proof. No acceptance depends
on that auxiliary control. The admitted conclusion uses the symbolic lemma,
exact rational witness and exact E1V controls.

Category: admitted method obstruction plus proof ingredient; no scalar-bound
change. No ceiling for joint+adaptive, all-chord, full-pair or full-corner
models is known. No such model is rerun. Any running finding check is preserved;
new concrete objections must still be resolved on their merits.

## RR-042: A consumer design, XR/TE/INNERWIT78

Producer run-16 `consumer-design/RESULT.md` and the independent
`consumer-design-check/RESULT.md` read. These are independently audited
candidates, not a new master admission or a new exclusion. The next version
of the consumer design is already launched and is preserved.

The design extracts forced anchored rectangles (XR), uses fixed-angle
support-line pairs (TE), and exhibits an exact two-body witness INNERWIT78
that survives token-inner-body tests based only on the broad Fix ranges. It
violates XR, so it is NOT a witness for the full ATC model and caps no such
model. The proposed interval I7 x I8 is still uncovered; exact tilt-point
checks have measure zero. The reported numerical pair margin is heuristic.

Adopt the concrete statement repairs before reuse: XR reaches up to 63/1000,
not 0.0315; require the stated nonempty-interior obstacle hypothesis for TE;
include TY and SL in the proposed pilot dependencies; explicitly state no
same-model si12 feasible control is available; distinguish an interval
exclusion from an XR+PR-feasible obstruction. Old status references in these
frozen reports are historical: ATCBOX77 and original ATC-CROSS are now admitted,
and this checkpoint admits mathematical FREE-SQUARE-Q4.

Decision: keep **DEFER**, no pilot reopening or 118-box scale-up. Receive the
already running version-2 design first. Master foundation/code admission of
XR/TE/INNERWIT78 remains a pinned review item. Low-dimensional elimination
cannot restore missing information in weak obstacle enclosures by itself.
This agrees with, but is logically distinct from, the new component-interface
obstruction. Current global bounds and accepted domains do not change.

## RR-043: B construction reuse and TLS finite repairs

Read `cons-frame-fix-check/CHECK.md`, `tls-fix-check/CHECK.md` and the released
file inventory at 356309d3. Classification: **infrastructure/verification,
triaged delivery**, not a new packing, exclusion or admitted software release.
No master fresh replay of these repair controls was performed in this turn.

The non-author report confirms relabelling-invariant cache reuse, mismatch
rejection and raw-stage retention for the specified revised runners. It
corrects 80 wrong-core and 1,411 inherited census rows; the claimed factor-three
advantage is not established. FROZEN records in the repair/control folders
are synthetic controls, not discovered improved packings. The scope excludes
legacy runners and intermediate MBH states. Preserve input/code pins.

TLS v2 has the finite proof/wording repairs, 22 contacts (not 24), and the
wall-centred dilation control. The printed H16 lemma-letter correction in the
old task premise was itself wrong: the source's alphabetic numbering is to
be cited correctly. The non-author check upholds that objection; do not demand
a false correction. No TLS numerical restart or larger scan follows.

Decision: receive delivered repair evidence; keep the original mathematical
and calibration limits. Dedicated master release admission remains separate.
Continue independent RETRO construction; do not repeat completed repair work.

## RR-044: item-7 reconciliation

The ca2dd007 addendum was read completely and freshly replayed unchanged.
The original count objection is now explicitly **resolved** by the master's
erratum. The bit-complexity read is explicitly partial, not a complete audit.
W1 and W2 are adopted in BIT_WORDING_REPAIR.md. That supplement and the new
solver implementation retain their separate pending-audit status.

Across these deliveries: 461300/99853 < s17 <= U, unchanged. No global
breakthrough or completed optimality proof is being reported.
