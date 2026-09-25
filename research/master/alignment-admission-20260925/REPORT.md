# RR-105--108 — rigidity admitted; new master geometry and its limits

25 September 2026. Baseline **bc6c08ac9ea3c4be132f17d6d03daec5dab7d0ae**.
All numerical bounds remain **23099/5000 < s17 <= U**. No full k7 closure.
The new master proofs below are candidates pending non-author audit, not a
global breakthrough or an optimality proof.

## RR-105: ALIGNMENT-RIGIDITY admitted

Producer: master **2ff7fb35787febe4eca7a7df5cd747b38581218c**.
Full Team A audit: **7e85ab18e3dcf326a3b03f29d1d7cd2c60a6925b**;
handoff **0830c7c0f77c8c9d7c8024729919e779cc4b30e5**.
A43 receipt was read at **9c375925a9ab0e61c3a9c76d58db17fb140df08a**.

The master read the complete geometric equality, closed-branch, compactness,
cap-preservation and adversary reports. Their load-bearing arguments agree.
The versioned full-English `ADMITTED_RIGIDITY.tex` makes these points explicit:

- The triangulation is of the entire convex hull, with exactly all centres
  as vertices, including collinear boundary centres. Non-collinearity is
  explicit. A disconnected collection of triangles would invalidate the
  unqualified propagation claim.
- Strictness in the Heron equality argument is stated by its derivatives.
- The residual path charges an **unconsumed** incident triangle.
- The auditor's separated-triples example has minimum cross-distance
  sqrt(1780)/5, not at least 9; the corrected bound still exceeds sqrt(2).
  This numerical slip is in the audit example, not the rigidity proof.

Admitted scope: q=1/2 precisely for a common frame and centres
(0,0),(1,0),(u,1), 0<=u<=1, up to isometry/relabeling. E=0 forces global
alignment on a full centre triangulation. A fixed positive angular spread
and bounded diameter give a positive, unevaluated margin. Every interior
centre survives deficient-cap deletion for n>=5. At n17,L<=V at least three
interior centres survive. General residual connectivity is false, with the
exact side-eight six-square counterexample retained.

Fresh unchanged A branch and six-square controls agree with the frozen
outputs after removing only the three recorded timing lines. The old decimal
E1 data in one diagnostic are not recertified as an exact packing.

Classification: **verification / proof ingredient**, master accepted. New
versus previously admitted scope: equality/rigidity and cap preservation
are now usable. No scalar gain, forced mixed component, effective complete
small-angle estimate or universal boundary control. Close A028; do not repeat.

## RR-106: CLIPPED-ETA admitted

Same Team A producer pin, with the separate `eta-estimate` proof and
`resolve/eta-estimate-adversary` audit fully read. The optional theorem
does not assume the formerly pending rigidity theorem.

For squared sides 1<=a<=b<=c with c>=2:

- b<=2: q-1/2 >= (3(a+b-2)+(c-2)^2)/(8(8+c)).
- a<=2<=b: q>=sqrt(7)/4, sharp for an actual parallel-square triple.
- a>=2: q>=sqrt(3)/2.
- For actual packed triples of spread epsilon>0 with some edge >=sqrt(2),
  q-1/2 >= 3(sqrt(2)-1)epsilon/(64pi) >= epsilon/164, without a diameter bound.

Both audit repairs are included: nondegeneracy is explicit, and the
large-case constant is compared with the stated larger intermediate bound.
The exact identity grid and finite rational controls replayed unchanged;
the analytic inequalities, not the finite grid, establish the estimates.

Classification: **proof ingredient**, master accepted. It evaluates a
margin only on the clipped domain; all-short triangles remain outside this
result. No global exclusion follows from a positive local cost alone.

## RR-107: B014 residual cut admitted in its actual scope

Author **47a591b29db8d59915b3e9a42e5dd43ba070baa6**; non-author audit and
versioned erratum at **681630d3** (full hash in PROVENANCE.json); final handoff
**de60da31dec0aa7f45f1908baa602f81482552b1**. Nothing remains running in B014.

The complete author proof, non-author audit and erratum were read. The
master independently checked the dual-path/apex-change argument and the
supporting-line geometry. `Z_CUT_SECTION.tex` records the admitted scope:
two components imply an interior short chord between boundary centres,
flanked by deficient caps with opposite apices. The hull is trapped between
their supporting lines; their angle is <pi/4 and their offsets <1/sqrt(2).
Each closed side has four centres **including both chord endpoints**.

Repairs and dependency reconciliation:

- No chord implies *at most one* residual component. Nonemptiness is required
  to say connected; the admitted interior-centre lemma supplies it for n17.
- The residual excess implication uses termwise q>=1/2 and an unconsumed
  incident triangle. Rigidity applies also to long-edge triangles and to
  triangles of area <1/2. Delaunay is needed for the global nonnegative I,
  not for the local q or residual path assertion.
- B's rederived interior-centre preservation overlaps RR-105 completely;
  no further audit or new-result credit is needed for that argument.
- The background disk-area inequality follows by the disjoint radius-1/2
  disks, polygonal Steiner formula and P(K)<=4(L-1). It is not a premise of Z.
- “The remaining gap is exactly Z exclusion” is too broad: even connectivity
  leaves forced angular spread, useful total cost and boundary accounting open.

The original calibration and the independently coded calibration were
replayed unchanged in isolated temporary layouts against the same exact E1V
input. All exact fields agree. The original floating angle display differs
by one last digit on this runtime; it is explicitly diagnostic only.
Additional exact checks confirm pairwise triangle interior-disjointness
and every supporting hull edge. Both triangulations have 22 faces, b=10,
S_minus empty and one residual component on all 17 vertices, with 17 mixed
edges. Triangle (5,14,16), area below 1/2, remains because it has two long
edges. Empty S_minus does not mean all face areas are >=1/2.

The adversary's finite random falsification records are retained only as
diagnostics and were **not** rerun or used as continuum proof.

Classification: **proof ingredient**, master accepted. This is new cut
structure but containment-insensitive. B014 did not meet its original
containment-sensitive exclusion target. Close the completed pilot; do not
rename the still missing universal Z-exclusion lemma and restart it.

## RR-108: new master author proofs and a new obstruction

Complete proofs are in `NEW_GEOMETRY_SECTION.tex`, included together with
all preceding proofs in the compilable `GEOMETRIC_CONTINUATION.tex`.
Evidence stage: **complete author proof, independent audit pending**.

1. **Z-STRIP-CAPACITY.** Seventeen squares at L<=V cannot have a residual
   Z-chord whose supporting-line angle gamma lies in **[0,1/22] radians**.
   A unit-separated n-point set in a width-w<1 strip has longitudinal span
   at least (n-1)sqrt(1-w^2). The Z half-planes yield strip width less than
   1/sqrt(2)+D sin(gamma), with D=sqrt(2)(L-1)<26/5. The exact rational
   comparisons in the proof contradict n17 on the stated entire interval.
   This finally supplies a genuinely containment-sensitive subdomain,
   conditional only on this new proof's audit. The range
   **1/22 < gamma < pi/4** remains open. No residual connectivity claim.

2. **ANGLE-COST.** Let f(epsilon)=((1+cos(epsilon)+sin(epsilon))/2)^2.
   Every packed nondegenerate triple satisfies
   q >= sqrt(4f(epsilon)-1)/4, and a clipped triple satisfies the stronger
   q >= sqrt(1+3f(epsilon))/4. In particular, spread >=pi/8 gives
   **q-1/2>1/52 on the whole triangle domain**, including all-short faces.
   The proof combines the common square identities, concavity of f, the
   orientation triangle inequality, Heron monotonicity and the clipped
   formula. It does not quantify the difficult small-spread all-short case.
   The exact E1V control has 15 qualifying faces, giving E>15/52 under the
   candidate theorem; this is a consistency control, not an exclusion of E1V
   or an assertion that arbitrary packings have 15 such faces.

3. **PARALLEL-CAP.** A deficient cap formed by three parallel unit squares
   satisfies Delta + actual-apex-cap-area >=1/2. The endpoint centres bracket
   a section of 2Q. Concavity of square section lengths pays the triangle
   deficit from the actual area beyond the supporting hull line.
   For distinct interior apices this removes the old requirement ell>=2m
   and bounds the combined contribution by the actual wall mass f_o.
   An exact four-square packing in side 3 gains **1/8** in this single
   accounting term where the former linear strip estimate gives zero.
   The same square or consumed E_T must not be charged twice.

4. **CAP-LINEAR-OBSTRUCTION.** The exact rational family in the proof shows
   Delta+actual-apex-cap-area<1/2 for arbitrarily small nonzero orientation
   spread epsilon, with deficit/epsilon tending to **1/32**. Thus the
   unrestricted extension of parallel compensation is false, and no
   uniform O(epsilon^2) error can repair it. A linear repair must have
   coefficient at least 1/32. Exact rational instances, real square SAT
   constraints, corners, area identities and all new constants were checked.

These are related branches of the same centre-triangle/boundary family,
not independent global approaches. They create usable targets and remove
two tempting false extensions; they do not prove that the surviving global
configuration space is small or that the remaining calculations terminate.

## Next bounded decisions

A029 independently audits ANGLE-COST, PARALLEL-CAP and the exact linear
obstruction, with an independent adversary on any material repair. B015
independently audits the near-parallel exclusion, then has a concrete new
two-variable mechanism for a universal cap-deficit bound, described in its
brief. Neither task is permission for a mesh, a scalar target ladder or a
restarted construction campaign. Full k7 and OPT remain unresolved.

Both briefs have a single shared 45 elapsed minute / 3 aggregate CPU minute /
2 simultaneous CPU-process cap per task, including all roles. If the new
mechanism stalls, state its precise failed inequality and stop that pilot.
Existing construction STOP/reopening gates and all older master integration
backlog, including SI4's packing-to-pattern/typed/closure reconciliation,
remain in force. No older certificate sweep is repeated.
