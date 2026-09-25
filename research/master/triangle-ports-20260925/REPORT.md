# Master research: complete triangle-area proof candidate

25 September 2026. Baseline 916c751c6d885bd11ddd6853a4b050b427ba853b.
**RR-097. Validity: author proof complete, independent audit pending.**
Potential contribution: partial theorem / geometric proof ingredient. No
claim of a global optimality breakthrough or literature priority is made.

## Exact result

For **three interior-disjoint unit squares, with arbitrary orientations**, if
every pair of centres is at distance at most sqrt(2), the centre triangle
has area at least **1/2**. Contacts and equality are included. The constant
is attained by axis-parallel squares at (0,0), (1,0), (1/2,1).

The complete standalone English proof is TRIANGLE_PORTS.tex, with its compiled
PDF. No solver or finite search is a premise. SHORT-NEIGHBOUR supplies familiar
short-port facts, reproduced with their proofs. Earlier numerical evidence
in spatial-structure-20260924/triangle_discovery.json is not proof and was
not rerun. The materially new mechanism is the finite port/owner reduction
and analytic closure below, reopening that formerly unproved three-body route.

## What made the proof close

An area below 1/2 forces two centre edges strictly shorter than sqrt(5)/2.
At their shared square they must use adjacent, distinct ports. Their centres
can be written (x,y), (z,t) with x,t>=1 and 0<y,z<1/2. The area deficit is
exactly xt-yz<1. The geometry retains the same angle at both contacts of
each square. It reduces a counterexample to eight separating-owner cases.

The repeated-owner inequality gives a strict determinant margin in two cases.
The other six close by three analytic arguments: a charge of angle mismatch
against the positive gaps x-1 and t-1; monotonicity of the long-edge projection;
and a rotated-coordinate corner argument whose final contradiction is
**d < (125/168)d** with d>0. No branch is left to a future polynomial solver.
The rational half-angle systems and all numerical constants are explicit.

The author controls check 7200 exact row identities, 1000 additional rational
algebra identities and two exact geometric controls. They validate formulas;
they do not establish the universally quantified theorem. Offline compilation
is clean. No new public source or subagent was used by the master.

## The global consequence, and its limits

If n packed centres have a straight triangulation with all edges <=sqrt(2),
and b counts **all boundary centres, including collinear ones**, the theorem
implies

    n <= (L-1)^2 + b/2 + 1.

Thus seventeen squares at L<=11689/2500 cannot have both such a triangulation
and b<=4. This is a complete conditional exclusion in the author proof.
The number of extreme hull vertices must not be substituted for b.

We have **not** proved that every candidate packing has a triangulation with
that edge bound, nor that b<=4. Large voids/long triangulation edges and larger
boundary populations remain. The accepted scalar interval is unchanged:
**23099/5000 < s17 <= U**. No entire tilt-count class is closed, including k=7.
The hypothesis-free local three-body area cost is the new prospective tool;
its availability in a global decomposition still needs a separate argument.

## Portfolio decisions and review

- Fixed-weight wall shadows: now admitted but unable to repair their frozen
  4.62 witness; no further scan of that application.
- Wall-near unit-chord counts: rederived during exploration, but already
  implicit in existing chord profiles and without a new availability premise.
  No new claim or computational campaign was created from that observation.
- Triangle areas and planar centre geometry: reopened by the explicit new
  eight-branch mechanism, all branches now closed at author-proof level.
  This belongs to the existing short-neighbour family, not an independent
  portfolio counted twice under different names.
- Construction search remains outcome-open. The completed B-012 diagnosis
  supplied only thirteen squares; it is not support for U-optimality.

**Decision:** priority A-026 non-author adversarial audit of the complete
triangle theorem and its conditional global consequence. Attack all owner
choices, reflections, strict/weak boundaries, exact constants, and coordinate
changes. Do not launch a global mesh, new numeric lower-bound ladder or local
packing search on the strength of an unaudited theorem. After admission,
the next research question is a proved treatment of long edges and boundary
populations, not the blanket assumption that they do not occur.

Compared with accepted scopes, the short-port lemmas themselves are old;
the full three-body area conclusion was not previously admitted. Known
local examples or numerical searches do not establish it. Its exact global
exclusion overlap with all earlier tests has not been computed and is not
claimed as additional measured coverage. O2/O7/O8; P2/P4.
