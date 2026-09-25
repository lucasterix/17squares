# Exact notch geometry, a stronger-model obstruction, and new team deliveries

Master research, 24 September 2026. Baseline main e199fa3c. New master
mathematics is **author-proof-audit-pending**; no independent verdict is
claimed for it. The accepted interval remains
`461300/99853 < s17 <= U`. No global breakthrough or improved packing.

## RR-20260924-049 — NOTCH: a simultaneous all-angle interface criterion

**Potential category: proof ingredient / Fortschritt in Aufgabe Interface.**
The first theorem of `NOTCH_AND_CENTRES.tex` exactly characterizes when a
unit square of prescribed centre can avoid two sufficiently large axis
rectangles forming a notch. The rectangles may be mandatory inner parts of
arbitrarily rotated squares. Its hypotheses include rectangle widths/heights
at least sqrt(2)/2, centre inside the vertical gap, gap below one, and horizontal
centre clearance d in (0,1/2). No container, tilt count, or graph pattern is
assumed by the theorem.

Put a,b for the upper/lower clearances. Feasibility is precisely
distance(0, segment[(a,d),(d,b)]) >= 1/2. A rational convex combination of
norm less than 1/2 proves impossibility. This is a closed rational test;
in the interior projection case it is the explicit quartic inequality
`4(d^2-a*b)^2 >= (a-d)^2+(d-b)^2`. Endpoint cases are essential.

**Demonstrated consumer:** the new combined-model witness at L=4.6743
contains a forbidden three-centre cylinder. The two wall anchors and the
middle square have ALL orientations free; all other fourteen squares are
unused and unrestricted. The final certificate is the integer comparison
`159^2+121^2=39922<40000`. All three pairs of the SAME exact centres are
separately packable at L=4.6743, with explicit rational frames; the triple
is impossible. This proves a shared-orientation obstruction missed by
pairwise existential feasibility, as well as by the strengthened model below.

Validation: complete elementary proof; exact rational checks of the uniform
boxes, forced rectangle containment, the dual inequality, three legal pair
controls, and a sharp legal double-contact control. Eight additional exact
comparisons with the previously audited general one-angle SAT solver agree.
These controls do not substitute for the requested non-author analytic audit.
The full-English TeX compiles with cached Tectonic.

Overlap with accepted work: the wall-core lemma and fixed-obstacle
ROTATION-ARC machinery are reused ideas. The new contribution is the explicit
sharp two-obstacle elimination and its simultaneous, fully angle-free,
positive-volume application. It does not claim that three-body reasoning,
SAT, inner rectangles, or convex duality were invented here. It does not
supersede the full angle solver, which independently checks the finite controls.

The same proof yields a collective gap budget: for vertically ordered large
rectangles with a common right edge and total gap G<sqrt(3)/2, further unit
square centres in the adjacent half-unit strip occupy distinct gaps and
consume at least sqrt(2)-2d each. Four such forced rectangles of height at
least 3937/4000 inside height V have G<=3693/5000<3/4 and admit at most ONE
such centre. The common edge and adequate surviving width are real premises;
four near-axis squares alone do not imply them. This is an aggregate counting
consequence, not only a single-point exclusion.

**Remaining gap:** no theorem forces every below-U packing to contain a
notch satisfying this inequality, and no exhaustive centre cover is supplied.
Global information about availability of the two forced rectangles is still
required. Do not replace that obligation with an equivalent unproved lemma.

**Decision:** A receives a bounded non-author proof/certificate audit at its
next safe boundary, without restarting SHORT-NEIGHBOUR. After its existing
independent design is exposed, B may assess an actual global/interval consumer.
No skeleton census, repeated LP, full centre scan, or angle-threshold campaign.

## RR-20260924-050 — CENTRE-STARS and its exact model ceiling

**Potential categories: proof ingredient and method obstruction.**
The centre-star theorem of the new TeX eliminates all angles of the square-versus-incircle
relaxation at rational centres. Each independent star has at most seven
sensitive neighbours, at most 121 candidate frames, and quadratic arithmetic.
The geometric allowed arcs and all degenerate/contact boundaries are derived.
`centre_stars.py` is an author implementation, not admitted software.

The old joint witness fails for stars 9 and 10 even with all angles free.
For centres 9/13 a coordinate radius 1e-4 cylinder is excluded using only
the bottom wall and the other incircle. This is stronger in angle scope than
the older wall-core application with a prescribed obstacle-frame box.

Crucially, the strengthened model remains feasible BELOW U. One changed-model
LP under the predeclared 10-second cap took about 0.025 seconds. Its output
was repaired rationally and simplified to L=46743/10000. Direct fraction
checks verify the old 320 bars, 21 tilted pairs, 45 S1, 70 S2, 136
orientation-distance inequalities, rank screens and containment, PLUS all
272 directed square/incircle constraints. Full squares still overlap.
The exact packing E1V passes the new projection. Thus this is a ceiling only
for the named combined relaxation; it does not cap full shared-angle or notch
constraints. The new notch cylinder excludes the witness for all orientations.

**Decision:** retain the cheap centre projection as a filter, with the ceiling
attached. No optimization rerun or campaign for this relaxation alone. Audit
the new code separately if a real consumer needs it; prioritize the short
analytic notch theorem and exact three-square application.

## RR-20260924-051 — C13 T(27/2)-RC delivery

**Independently audited candidate; potential partial theorem.** Read A through
07ea2cd881be8f42f1e3bce3b8b59029f5c4753e: producer RESULT.md and T14RC.txt,
non-author RESULT.md and REPORT.txt, and the updated A23 intake. Normal
release includes previously ignored replay logs. Sources are the run-06
`c13-t14` and `xaudit-c13-t14` directories.

Reported scope: at L<=V, exactly four unsigned tilts exceed 1/64 rad,
and all four are at most 13.5 degrees; every hole pattern. The producer's
256-file decomposition has 6,154,377 recorded nodes; the non-author certifier
reports all eight roots closed independently in 1,466,316 nodes. Those counts
are reproduction data, not progress percentages. The independent run does
not need the reused T12 certificate. The base PIN'/FREE/P3/FOLD-HM lemmas
still require master admission. A ledger alone checks bookkeeping, not the
mathematical validity of every search refutation. No full replay or foundation
admission was performed by the master in this research turn.

New reported band over the EARLIER CANDIDATE is 12 < largest tilt <=13.5.
Master comparison/admission of the union of foundations and covered domains
remains pending. k=7, k>=5, the remaining C13 angles and global optimality
are untouched. The 14-degree target was not achieved. The adverse cost of
ranked versus symmetric boxes is useful operational evidence, not a theorem
that a different method cannot succeed.

**Decision:** preserve and queue the delivered admission material; do not
restart or automatically extend to 14 degrees. Do not relaunch TLS to fill
a supposed seam. Such a run would need its own informative new gate.

## RR-20260924-052 — SHORT-NEIGHBOUR admitted after adversarial audit

**Master accepted; proof ingredient plus verification.** New delivery A
34c56c2d6d8a518fc4a844a044e201fcbbdf80e1 contains the non-author `sn-audit`.
The master read the entire analytic report and exact checker, compared every
load-bearing step with the original proof, and freshly replayed the unmodified
checker in an isolated clone. Its output is byte-identical to the committed
one, SHA256 ca2924898e81ecb005117e2279b11536fed198ce68d518cad5b9110718aa099e.
No sampling replay was needed or counted as proof.

Admit four injective ports, degree <=4, triangle-freeness, planar <=2N-4
edge bound/three-degeneracy, winding budget and componentwise face lifting,
with E1-E5 explicitly adopted in the versioned clarification. The auditor's
exact enlarged triple boxes (radius 3/200 retaining disk separation, or 1/40
for the exclusion alone) and robust degree-five star are verified applications
of the same admitted theorem, not a new global classification.

**Decision:** close A-016's original audit. Preserve the frozen original
package and use the versioned clarification; no repeat audit or stress sample.
The new notch task is separate. Nonedges of the short graph can still interact,
and the global interface/centre-cover obligation remains open.

## Reproduction and provenance

From the repository root, without `python -O`:

    python3 research/master/centre-stars-20260924/check.py
    python3 research/master/centre-stars-20260924/compare_notch.py
    tectonic --only-cached research/master/centre-stars-20260924/NOTCH_AND_CENTRES.tex

These do not run the LP. `DISCOVERY_RESULT.json` and the selected LP rows
are provenance only; direct exact geometric checks prove the witness claims.
`SHORT_NEIGHBOUR_REPLAY.json` records the independent unchanged replay.
Never treat a model witness as a packing or an author proof as admitted.
