# New research mechanisms — 24 September 2026

Two materially different families were developed by the master. Full proofs
are in NEW_ROUTES.tex. These are **master-derived candidates pending a
non-author audit**, not newly accepted global theorems or an optimum proof.
The previous accepted interval and H16/C14 decisions are unchanged.

## Erosion of available centre positions: concrete new domains

A square must fit along all of its width at once. Compute the centre region
by subtracting the open Minkowski sums of obstacles and the placed square.
Partition the centres into half-open strips of width b. Within one strip,
centre heights are b-separated. Their allowed-height union has an exact
one-dimensional greedy packing number; summing these numbers gives an upper
bound. Closed projection computations are safe because actual centres are
assigned to half-open strips. Contacts, point components and line components
are retained.

Two exact methods agree on ALL projected intervals: sequential polygon
subtraction, and a height sweep through the complete boundary-line arrangement.
The latter uses a different projection construction, but both are by master;
this is not a claim of independent authorship.

### Concrete restricted exclusion ER6

Take the seven tilted reference squares, indices S={0,3,4,5,7,8,13}, in the
pinned admitted E1V construction. Choose r in {0,4,5,8,13} and retain the six
reference frames S\{r}. For each of the six actual unit squares allow each
centre coordinate and each cos/sin frame component to differ from its
reference by at most **rho=1/128**. The actual frames must still be unit frames.
Every such square contains its reference-oriented concentric square of side
**15/16**. This inclusion is proved by an explicit support-function bound.

Every other unit square with unsigned tilt <=1/64 contains an axis-parallel
core of side **64/65**. The centre-capacity calculation for the six inner
obstacles gives at most **10** such cores in [0,V]^2, V=11689/2500:

| omitted tilted reference | strip phase | successive capacities | total |
|---|---|---|---|
| 0 | 1/4 | 4,1,2,3 | 10 |
| 4 | 1/4 | 4,1,2,3 | 10 |
| 5 | 0 | 4,1,1,1,3 | 10 |
| 8 | 0 | 4,1,1,1,3 | 10 |
| 13 | 1/4 | 4,1,2,3 | 10 |

Thus **eleven near-axis unit squares plus these six spatially perturbed
obstacles cannot fit**. This is a full continuum exclusion on the stated
parameter neighbourhoods, not a fixed-angle sampling claim. The five domains
need not be disjoint and do not cover all six-obstacle configurations.
These are mixed-angle profiles outside the all-small-angle cube and the
exactly-three/exactly-four exceptional regimes. No universal reduction to
these spatial neighbourhoods is asserted.

For the SAME six shrunken obstacles and b-cores, the ordinary whole-container
vertical/horizontal integrated line capacities are respectively approximately:

| omitted | vertical | horizontal | new bound |
|---|---|---|---|
| 0 | 11.8133 | 12.4276 | 10 |
| 4 | 11.6080 | 12.0847 | 10 |
| 5 | 11.7649 | 12.4214 | 10 |
| 8 | 11.3847 | 11.9846 | 10 |
| 13 | 11.7245 | 12.3555 | 10 |

All comparisons >=11 are exact rational comparisons in line_comparison.json.
The two individual line tests therefore fail to exclude eleven while the
new centre condition excludes them. This is not a claim to dominate every
RTI refinement, every fault-line combination, or an unpublished team result.

Positive controls: with all seven original obstacles, both b=1 and b=64/65
have bound 10 and retain all ten centres of the admitted construction. A
slanted free corridor has integrated vertical capacity one but no available
unit-square centre; the empty erosion is checked directly. The original E1
packing is not excluded: it has seven tilted squares and ten near-axis ones.

### Next mechanism with an actual proof

NEW_ROUTES.tex also proves a finite bipartite-flow strengthening: centre strips
in the two directions form the vertices, their exact capacities bound the
vertices, and a cell whose closed intersection with the centre region is
nonempty gives an edge of capacity one. Every packing induces an integer
flow. This joins the two directions using the SAME square identities.
No numerical gain from this added flow has yet been computed.

Team B should audit ER6 first, then adopt a matching existing RTI worker if
appropriate. The next discriminating experiment is to test the centre/flow
bound on exact relaxation rays or obstacle configurations already surviving
the team's finer line tests. Report an explicit stronger exclusion or exact
survival, not another percentage of measured void. Do not claim that all
packings have E1's six-obstacle subconfiguration. That would be a separate
missing structural theorem, not a routine lemma.

The same geometry can screen constructive obstacle-first searches: vary the
obstacles, keep candidate centre regions that can host the desired residual
count, and solve actual-square placement and exact admission afterwards.
A feasible flow or positive capacity is not an actual packing. Keep the
unrestricted construction route alongside this structured search.

## Polynomial moments: a working certificate and an explicit limit

For any disjoint mandatory pieces R_i inside the container C, with area A_i,
Cauchy--Schwarz gives for every polynomial p

    sum_i (integral_R_i p)^2 / A_i <= integral_C p^2.

Equivalently H-M^T M is positive semidefinite for any finite polynomial basis.
This is valid for arbitrary orientations and all counts. It couples positions
and orientations across every square; no common frame is assumed.

A degree-8 rational polynomial with 45 coefficients rejects the frozen
w20_H2H2_pp coupled witness, using its fourteen mandatory cores and two actual
T squares. The exact violation exceeds **0.089**. A derivative bound proves
the violation persists if each centre/frame component changes by at most
**1/65536**, with a remaining gap exceeding **0.021**. This is checked by
rational coefficient integration and separately by exact tensor quadrature.
The admitted E1V example passes the SAME polynomial test. A duplicated-square
negative control and a zero-polynomial control exercise the arithmetic.

**Adversarial finding:** the demonstration overlaps already excluded S1
territory. Since s*(1+1/64)<1, pairwise S1 implies disjoint s-cores. Together
with exact coupled TC/TT constraints, such a point passes ALL core-only
moment inequalities. Merely increasing polynomial degree on that exact
core model adds no geometric information. This continuation is marked
blocked; it must not consume a new multi-round programme.

The materially different continuation is to use FULL-square moments with
shared actual angle variables, or interval moment cuts on boxes where the
separate row enclosures lose angle consistency. Degree <=3 is angle-blind;
degree 4 first contains cos(4theta), sin(4theta), with explicit identities in
NEW_ROUTES.tex. Our kernel already integrates arbitrary rational frames.
A bounded next experiment must either provide a cut on a region surviving
the old constraints or exhibit failure. No global lower bound is claimed.
The milder H1H1 witness was not rejected in the floating discovery through
degree 10; this is neither an exact feasibility proof nor a method ceiling.

## Portfolio, audit and reproduction

Do not displace the productive C14 continuum work with these candidates.
Team A receives a bounded non-author moment audit and a strict go/no-go
criterion for the full-square continuation. Team B receives the stronger
ER6 audit and the centre/flow experiment; preserve its construction work.
No fixed worker quota or new master-spawned team is prescribed.

Run from this directory, Python standard library only:

- `python3 replay_moment.py`: exact alternate integration, derivative-radius
  certificate and positive/negative controls.
- `python3 replay_capacity.py`: seven-obstacle controls and all projection
  intervals by the alternate sweep, including the empty corridor control.
- `python3 robust_erosion.py`: all five uniform six-obstacle domains and
  every projection interval rechecked by the alternate sweep.
- `python3 line_capacity.py`: exact comparison to the two whole-container
  line capacities (not every RTI method).
- `python3 moment_probe.py`: discovery uses floats ONLY to select a polynomial;
  its accepted inequality is checked rationally and replayed separately.

The scripts do not download data. PROVENANCE.json pins the supplied local
source bytes. NEW_ROUTES.tex is a complete English article; no TeX engine is
available, so compilation is not claimed. These restricted research results
are not the requested final optimality manuscript or Lean theorem.

Team A has acknowledged queue revision 5 at 5d08e58; the receipt is frozen.
Team B has acknowledged revision 5 at 0d124a8; that receipt is now frozen too.
New revision-6 tasks require their own next-planning-boundary receipts.

## New intake correction: pairwise width condition is not three large widths

Team B's new receipt says that within C14 all three exceptional squares
already have width >5479/5000. This does not follow from the accepted master
pair-rank corollary. Every exceptional pair contains a large-width square
means at most ONE of the three is narrow, hence at least TWO are large.
The abstract width list (6/5,6/5,33/32) satisfies that pair condition while
its third width is <=5479/5000 and corresponds to a tilt above 1/64. This is
a logical control, not an asserted packing. A proposed H16W/M3 theorem forcing
at least three large widths could add C14 coverage as well as coverage in the
four-or-more-exceptional complement. Do not discard that C14 domain unless a
separate proved and audited stronger implication is supplied. Preserve the
correct pair-domain exclusion and its current boundary audit.
