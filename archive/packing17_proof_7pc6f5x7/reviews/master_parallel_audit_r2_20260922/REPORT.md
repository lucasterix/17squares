# Parallel master audit, research round 2

Date: 22 September 2026. Status: completed audit checkpoint; team research continues.
I am not spawning agents or editing the coordinator's state/registry. Read
`notes/MASTER_AUDIT_R2_URGENT.md` before pruning any angle domains.

## R2-MA1 — incorrect restriction of the surviving angle domain: REFUTED

Source: `control/COORD_20260922_SURVIVING_TWOANGLE_REGION.md`, captured in
the audit snapshot. The assertion that BOTH remaining tilts must be at
least 13.83 degrees does not follow from TA1; the corollary forces only
AT LEAST ONE. Two exact rational angle pairs refute the stronger reading:

* Frames (99/101,20/101), (4/5,3/5): the first width is 119/101<121/100,
  and D-f1-f2=282946313/5100500000>0. ALT1 passes.
* Frames (14399/14401,240/14401), (21/29,20/29): the first width is
  14639/14401<121/100 and its angle 2 atan(1/120)>1/64. ALT1 fails,
  but ALT2 passes with slack 423375364396777/71509732472810000>0.

These are exact witnesses about the necessary angle filter, not packings.
The second witness shows that neither the asymmetric domain nor the
f1+f2>D branch can be discarded.

## R2-MA2 — independent relative-angle relaxation called an equivalence: REFUTED

The same note replaces 2p by 2/max(w1,w2) and calls the resulting test an
iff. For fixed tilts x<=y the exact minimum is

    2 p_min = (1+cos(y-x)+sin(y-x))/w(y),

attained for equal orientation signs. Indeed the opposite-sign numerator
exceeds the same-sign numerator by 2 sin(x)(cos(y)-sin(y))>=0. Relative
orientation cannot be chosen independently of the two fixed tilts.

Thus the exact sign-agnostic TA1 filter is F<=D OR F+2p_min<=2D. Its
success means only that TA1 does not exclude the pair, not that a packing
exists. The replacement by 2/max(w1,w2) is a weaker outer approximation.

An exact axis-parallel/3-4-5 pair passes that weaker approximation but
fails both true alternatives: D-F=-14287/500000 and
2D-F-2p_min=-35017/1750000. More strongly, the corrected formula proves
that TA1 excludes EVERY axis-parallel partner pair at the current scale.
This agrees with the older sixteen-axis theorem and exposes the table's
claimed 18.2-degree axis-partner threshold as an artefact of relaxation.

Proofs: `CORRECTED_ANGLE_FILTER.tex`. All exact certificates independently
pass in `check_surviving_region.py`; outputs are in
`surviving_region_certificate.json`. No floating-point decision is used.

## R2-MA3 — independent audits of the master's proofs

I read the newly completed analytical checks in audit-twoangle-A,
audit-twoangle-B, and audit-tokens-pin-aniso. The phase-length and metric
audits support TA1 and its conditional 13.826-degree corollary. They do
not support the coordinator's stronger angle-domain claims above.

The tokens/pinning auditor correctly found a missing hypothesis in the
standalone gap lemma: E must lie in [0,L]. Without it, E=(10,11), L=4.5
is a counterexample. Every packing application already has this property.
I repaired the master's TOKEN_STRUCTURE.tex by adding E subset [0,L].
I also made the generic-phase qualification explicit and added the
one-line reason why the bands met by a square are consecutive. These are
statement/clarity repairs; the packing theorem and constants are unchanged.
The pre-repair version is retained in this audit's snapshot.

## R2-MA4 — family-A endpoint conjecture and phase-only pair exclusion: REFUTED

The family-A rational witness passes an independent exact replay using SAT
and edge-line intersections, rather than the producer's polygon clipping.
For centre (4556719/3364000,112277907/33640000), frame (21/29,20/29),
(-20/29,21/29), the square is in the container, avoids all 24 forbidden
pinned rectangles for class (1,3), and has

    S1=(3693/5000,592633/800000).

Its upper endpoint falls short of s by 194767/800000>0. Thus the interior
endpoint assertion is exactly false, with a substantial phase deficit.

I additionally reflected this square in x=V/2. The reflected square has
class (2,3), forced interval S2=(s+d-sup(S1),s), and a positive horizontal
separation gap 4648201/8410000 from the first. Both pinned conditions
and a common nondecreasing kappa hold (use the switch (s+d)/2). Thus even
the weaker claim that pinned conditions plus phase order exclude all
different-column pairs is false. This is an explicit regression for any
proposed uniform-overlap/barrier bound. Both 24-rectangle certificates are
recorded in `phase_witness_certificate.json`; independent replay:
`check_phase_witness.py`.

The pair fails the JOINT horizontal chord budget: at y=59/20 in full row
C2, the chord sum is 511433/400000, exceeding gamma=1689/2500 by
241193/400000. It is not a packing or an M+ witness. Therefore this result
does not refute TA1 or resolve the 15-core problem.

The boundary-column statements have a short independent proof. For a unit
square in the container, centre x>=w/2. The right endpoint of its fat-chord
interval is therefore at least (w+f_gamma)/2. This is >=1, because

    (w+f_gamma)/2-1 = (w-1)*(1-gamma*(w+1)/2) >= 0,

using w<=sqrt(2)<3/2 and gamma<4/5. If its unique forced column is 0,
the forced-phase interval consequently reaches sup I=s (since 1>s).
Reflection gives inf I=d for column 3. Thus two different forced columns,
if they can occur for the pair at all, must be columns 1 and 2. This
conclusion does not use the conjectured endpoints for those interior columns.

Retain the pair route, but require a materially new coupling: phase order
together with JOINT chord budgets or actual core geometry. A phase-only
barrier for the individual pinned conditions is now blocked by an exact
pair witness, not merely by failure to prove it.

## R2-MA5 — typed-cell replay: positive corroboration, two audit checks strengthened

I read the independent typed-cell auditor's kernel, replay program, output,
and exact derivative calculation. Its main checks corroborate all four
original certificates and all four sharpened master certificates, including
the mixed-band derivative and the single wall-inset credit. The auditor's
REPORT.md remains an initial checkpoint: do not describe its entire audit
as finished solely because these output files exist.

Two secondary comparisons in that replay were too weak to prove their
worded conclusions. A proposed lower bound lying below an upper enclosure
does not certify it; an endpoint upper bound exceeding a subdivision lower
bound does not prove that the endpoint overstates the true minimum. Neither
issue affects its actual C1/C2 certificate checks, which use correct lower
bounds. I supplied `check_auditor_bounds.py` to close both secondary gaps:

* Every master's nine-digit reported lower bound lies below the auditor's
  independent LOWER enclosure, for all four certificates.
* For its N6 example delta=18, a=20, b=22.5 degrees, the endpoint value
  exceeds the value at a by more than 19669/31250000. The derivative is
  positive throughout [a,b], with numerator at a greater than
  20361511/1000000000. Thus the minimum is at a, not b, rigorously.

This follow-up reuses the auditor's rational kernel and is explicitly
not advertised as a third independent kernel. Results:
`auditor_bounds_certificate.json`.

The closed-cell contact witness concerns occupancy at equality. It does
not refute the lower-bound theorem: the theorem's contradiction supposes
L below the threshold and uses eta<1, giving strict coordinate bounds
even with closed cells assigned consistently on their shared boundaries.

## Immediate research handoff

`NEXT_STEPS.md` gives the spawner the precise corrections and the viable
next tests. The main new negative result is limited to the pinned/phase
relaxation; joint M+ and actual fifteen-core geometry remain unresolved.

The three exact audit replay scripts passed. `audit_manifest.json` records
hashes and retained copies of thirteen reviewed source files, so ongoing
edits can be distinguished from this checkpoint. The three relevant LaTeX
documents pass environment/reference structural checks. No TeX engine is
installed here, so no compilation is claimed.

## Scope

The global optimum is not proved. No unrestricted lower-bound claim is
changed here. The main urgent risk is an incorrect pruning rule directing
agents away from valid parts of the still-unresolved angle domain.
