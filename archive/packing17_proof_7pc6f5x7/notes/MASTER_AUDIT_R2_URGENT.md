# Master parallel audit: correct the surviving-angle restriction immediately

22 September 2026. Detailed results go in
`reviews/master_parallel_audit_r2_20260922/`.

The coordinator note `control/COORD_20260922_SURVIVING_TWOANGLE_REGION.md`
contains two mathematically invalid inferences. Do not use these to prune
the active family searches.

1. **FALSE: "The only surviving pairs have both tilts >=13.83 degrees."**
   TA1's corollary gives AT LEAST ONE tilt above the threshold, not both.
   An exact counterexample to the claimed restriction uses unit rotation
   frames (99/101,20/101) and (4/5,3/5). Then w1=119/101<121/100,
   w2=7/5, and f1+f2<D: ALT1 holds strictly. Thus these angles survive
   the theorem's necessary condition while the first tilt is below the
   claimed cutoff. This is an angle-domain witness, not a packing witness.

2. **FALSE: the displayed criterion using 2/max(w1,w2) is an "iff" for
   exclusion over orientation differences.** It is sufficient, not
   necessary. For fixed tilts the relative angle is constrained: it cannot
   be chosen parallel unless the tilts coincide. In particular, if t1=0,
   the exact pair term is 2*p=1+1/w2, not merely 2/w2. TA1 actually excludes
   ALL partners of an axis-parallel remaining square at the current scale,
   whereas the note's weakened table says that partners above about 18.2
   degrees survive. That table is an outer approximation only.

Retain asymmetric pairs: one tilt below 13.826 degrees and the other
substantially higher. For fixed tilts test the actual relative-angle
choices t1-t2 and t1+t2 (modulo quarter-turns), not an independently free
orientation difference. A complete exact correction and replay follow in
the audit directory. These findings do NOT refute TA1 itself.

## Second exact finding: phase ordering alone cannot exclude interior columns

The family-A rational endpoint counterexample now passes an INDEPENDENT
SAT/edge-intersection replay, not the producer's clipping code. More strongly,
reflecting its low-u witness in x=V/2 gives TWO DISJOINT squares that satisfy
both individual pinned conditions with common row r=3 and a common monotone
kappa. Their forced columns are 1 and 2, with forced phase intervals

    S1=(3693/5000, 592633/800000),
    S2=(s+d-592633/800000, s).

Choose kappa=1 below (s+d)/2 and kappa=2 above it. Hence no phase-only
uniform-overlap lemma can eliminate all different-column pairs. Do not
replace the failed endpoint claim by an unproved weaker phase barrier.

The same pair FAILS the joint M+ horizontal chord budget: at y=59/20 in
full row C2, total chord length is 511433/400000, whereas the budget is
gamma=1689/2500; excess=241193/400000>0. Therefore this is not a packing
or an M+ witness. The next viable distinct-column task must couple phase
order to the two-square chord budgets (or to the actual 15 core positions).

Exact centre of the first square:
(4556719/3364000, 112277907/33640000), frame (21/29,20/29),
(-20/29,21/29). Reflect this square horizontally for the second.
Replay and all 48 forbidden-rectangle certificates:
`reviews/master_parallel_audit_r2_20260922/check_phase_witness.py` and
`phase_witness_certificate.json`.
