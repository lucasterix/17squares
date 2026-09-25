# NOTCH admission and the next shared-orientation gate

Master review, 25 September 2026. Baseline main f0b6c18a9928ff51fede3e2dad42a9b0924c054f.
Team A read through cb70d1b9813f85e69f3f3440763c9e8f353078fc; mathematical delivery
57d0ea53, queue-A27 receipt cb70d1b9. Team B remains
2378ad501da412d7b5406b1fcb30db7c6b57613b (B22 received, interface result pending).
Neither branch was merged or modified. A reports all its current items delivered
and no worker running. An instruction pushed to Git is not a new receipt.

The scalar bounds remain **461300/99853 < s17 <= U**, with U approximately
4.67553009360455. No global breakthrough or completion percentage is claimed.

## RR-20260925-056: NOTCH, including the positive-size strengthening

**Master accepted; proof ingredient, with a scoped uniform partial exclusion.**
Read the complete original TeX, the complete non-author analytic report and its
611-line exact checker. The proof covers the finite rectangles, incircle/chord
argument, triangular cap, both segment endpoints, equality contacts, collective
gap budget and the uniform three-square cylinder. The stronger positive-size
argument S1 is the auditor's contribution, separately checked here by the master.
Its corner-neighbourhood proof removes the old size requirement entirely.

For a prescribed centre at distance 0<d<1/2 from a common edge, vertical
clearances a,b>=0 with a+b<1, avoidance of the two positive-size rectangles is
equivalent to dist(0,[(a,d),(d,b)])>=1/2. This is a closed exact criterion;
it eliminates every possible orientation. For rectangles inside larger squares,
only the necessary direction transfers to those larger squares.

The collective result also needs only positive widths/heights and the stated
ordering. At G<=2sqrt(2)-2 there is at most one additional centre in the adjacent
half-unit strip **between the bottom and top of the rectangle stack**. Four
rectangles of height at least 4809/5000 in height V suffice if their horizontal
projections overlap with positive length. The exact bound is
G<=2071/2500 and (G+2)^2<=49999041/6250000<8. The exact limiting height of
this argument is (V+2-2sqrt(2))/4; 4809/5000 is a sufficient rational rounding,
not an optimal universal threshold. Core widths w<=5000/4809 supply that height.

The common-edge hypothesis is still a real hypothesis. With equal cores of
side s, centre x-spread <s suffices; no theorem here forces such a stack in every
packing. In particular, a count of four nearly axis-parallel squares does not.

The original centre-cylinder is admitted for all orientations of its three
squares and arbitrary other squares, using only one wall for its two anchors.
Separate-pair feasible controls are exact. This cuts the constructed relaxation
witness. A new excluded domain in the UNION of actual residual packing classes
has not been demonstrated; there is no global centre cover or k=7 classification.

Version 2 fixes the missing TeX backslashes, the out-of-order tag, the larger-body
wording, and incorporates S1/S2 with attribution. Both LaTeX documents in this
package compile offline. The original frozen package is unchanged.

## RR-20260925-057: CENTRE-STARS analytic theorem

**Master accepted, analytic scope only; proof ingredient and verification.**
Complete centre-star elimination for the necessary square/incircle model follows
from finitely many line/circle boundary intersections. The seven-sensitive-neighbour
bound and the separate quadratic field for each candidate frame are verified.
The claimed O(N^2) count concerns arithmetic operations for this relaxation, not
bit complexity or full square packing. The old two-centre wall-cylinder obstruction
is also checked exactly. The implementation centre_stars.py has NOT received full
software admission; the independent report's float differential scan is not proof.

## RR-20260925-058: CENTRE-STAR-CEILING

**Master accepted; exact obstruction to the named necessary model.**
The independent Fraction checker was read in full and executed UNCHANGED in an
isolated tree. Its fresh output is byte-identical to the delivered output:
SHA256 a91c4c2d231c15539d6acc847a72f68d2be42c7363bc1e495f437072ba8d792b.
All 17 original manifest members match. It checks all model predicates on the
L=4.6743 rational witness: 320 owned bars, 21 tilted pairs, 45 S1, 70 S2,
136 relative-orientation distances, 272 directed square/incircle constraints,
containment and width/rank screens. The ten actual overlapping pairs and the
all-orientation NOTCH rejection are separately verified. E1V remains a valid
exact positive control. No LP or search for an improved packing was rerun.

This strengthens the already admitted JOINT-CEILING: adding the full centre-star
relaxation still leaves a below-U model witness. It does not cap the stronger
NOTCH model, full square-square geometry or all shared-angle methods. The witness
is NOT a packing. The finite 143528 SAT checks are supplementary controls for
the analytic NOTCH proof, not a continuum proof by sampling.

## RR-20260925-059: consumer stopped; correct NX's overstatement

**The consumer reports no new exclusion. Its general converse is refuted;
the forward logical implication is valid.** The full consumer report was read.
Its premise_check.py was not independently read or replayed here, so its detailed
36-window inventory remains reported evidence rather than master admission.
The earlier exact raw-XR dimensions and S1J guards are inherited, not recomputed.

Correct NX: if a model retains the SAME tested orientation and exact avoidance
of each obstacle O, and int R is contained in int O, then every model-feasible
pose satisfies every sound NOTCH consequence of avoiding R. Adding that consequence
cannot change the exact feasible set or its exact projection.

The report additionally says the consequence is equivalent to the original two
rows on the notch domain. This does NOT follow when R is a strict subset of O.
Exact counterexample, with all rectangles closed:

- Tested square: centre (9/20,0), frame (3/5,4/5).
- a=7/30, b=23/80; R+=[-99/100,0] x [a,a+1], R-=[-1,0] x [-b-1,-b].
- The NOTCH criterion holds with equality, M^2=1/4, and the square avoids both R.
- O+=[-99/100,1/100] x [a,a+1] is a unit obstacle containing R+.
- q=(1/200,a+1/1000) lies in BOTH open interiors of O+ and the tested square.
  Its frame coordinates are checked exactly in CHECKS.json.

Thus the general converse is false. Equivalence is available for the two actual
notch rectangles themselves; a truncation or subset requires an additional argument.
This correction does not refute the valid forward implication or the consumer's
reported lack of a new exclusion. Also, logical redundancy does not establish
computational uselessness: an angle-eliminated consequence may evaluate existing
rows more cheaply. No such speed or closure gain has yet been demonstrated here.

Accordingly STOP the current XR-only consumer as a claim of new geometry, preserve
DEFER, and do not initiate XR1B-78, a contraction search or a strip campaign.
Positive-size S1 means the old raw-XR size guard is no longer a universal NOTCH
barrier. Availability, coupling to one angle, gap and actual new coverage must
now be examined. S1J's particular core projections are still disjoint, and its
already excluded neighbourhood still cannot count as new coverage.

## RR-20260925-060: MULTI-NOTCH, a new master candidate

**Author proof; independent audit pending. Potential proof ingredient.**
The new standalone MULTI_NOTCH.tex combines several cardinal-facing notches around
one prescribed centre while retaining ONE common orientation. Write V for all
vectors (a_j,d_j),(d_j,b_j). Feasibility is equivalent to
dist(0,conv(V))>=1/2. Because all vectors lie in the nonnegative quadrant and
the origin is excluded, a closest point lies on a supporting face with at most
two input endpoints. Thus every failure has a two-vector rational certificate.

The exact four-small-rectangle control in CHECKS.json passes each notch with
strict margins, but two inequalities belonging to different notches have midpoint
squared norm 4214809/18000000<1/4. It refutes independent angle choices for the
two notches. It is NOT four packed unit-square owners or a new 17-square exclusion.
The theorem is currently an author candidate, unlike the admitted single-notch
theorem. Do not promote it because the algebra is short or the controls pass.

## Decisions and relevance to OPT

P0/P2/P8: the current work supplies an exact interaction mechanism and identifies
which relaxation loses that interaction. It does not yet discharge O6/O7.
The unrestricted bounds and k>=5 complement are unchanged. C13-PIN17 remains an
admitted O5 foundation; C13-T135 still requires full certifier/kernel/closure
admission, which is the master's next existing-result integration task.

- Team A: close the completed original audit; acknowledge the narrowed NX claim;
  independently audit MULTI-NOTCH and identify whether an already available,
  genuinely unresolved input needs this common-angle projection. No duplicate
  original replay or automatic numerical campaign. No input is an acceptable
  precise outcome; do not re-exclude the old witnesses as new coverage.
- Team B: preserve the existing independent interface worker and its stage-1
  independence. Only AFTER its concrete mechanism is recorded, use the admitted
  positive-size theorem in stage 2. Seek a proved availability/aggregation fact
  in a stated many-tilt class, or a certified obstruction to that specific claim.
  Preserve the independent better-packing search RETRO and its exact validation.
- Master: pursue the missing geometry-to-global-coverage implication, while
  completing the already delivered C13 certifier review. Accept no large campaign
  without a finite target, complete domain cover and informative bounded gate.

These are separate success criteria: a new excluded residual domain, a global
structural restriction, or a certified better actual packing. More checked points,
the same model witness or a differently worded equivalent lemma do not meet them.
