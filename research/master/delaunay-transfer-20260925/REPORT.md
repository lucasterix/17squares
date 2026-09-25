# Master research: a global boundary transfer from the triangle theorem

25 September 2026. Baseline: 36ab10e778a551c1ea35f3eb327e46e7c1a225ec.
No public search, external solver, or additional master-spawned agent was used.

## Most consequential change

**BOUNDARY-TRANSFER is a complete new author proof, independent audit pending.**
It removes the previous hypothesis that a centre triangulation has *all*
edges of length at most sqrt(2). Interior edges may have any length, and
individual triangles may have area below 1/2. Their adverse contributions
are accounted for by an explicit formula and paired across a Delaunay
triangulation. The paired interior contribution is nonnegative.

For non-collinear centres of n freely oriented packed unit squares, set
K = their convex hull, and let b count ALL boundary centres. The new result is

    area(K) = n - b/2 - 1 + E + I + B,
    E >= 0, I >= 0,
    n <= area(K) + b/2 + 1 - I - B.

Here B is a fully specified sum over boundary edges. It can be negative;
discarding it in general would be false. If consecutive boundary centres
are all at distance <=sqrt(2), B=0 and the former counting inequality
follows without ANY short-interior-edge premise. There is also an explicit
wall-frame bound and a boundary penalty for edges shorter than two.

**Classification:** candidate for a partial theorem / global geometric
proof ingredient. It resolves an identified application obstacle at the
author-proof stage. It does **not** prove an optimality breakthrough,
a higher scalar bound, or a complete many-tilt class. The remaining
quantitative boundary problem is stated rather than renamed as a solved lemma.

## RR-098: local triangle theorem admitted

Producer: df82e8c38c80cc55556a0ab5f4a7336617d1ff7e.
Non-author audit: 8975c0bcd51a32c27f5951c16c452d8fefd6651b;
released handoff: ca458e44 (full immutable pin in PROVENANCE.json).
The master read all three full REPORT.txt files, the structured verdicts,
the original proof and both independent checkers. Every load-bearing
reduction, owner branch, constant and boundary convention was checked.
No unresolved mathematical objection was delivered.

The revised standalone BOUNDARY_TRANSFER.tex retains the complete local
proof and incorporates G1--G4, the support-sum/monotonicity clarifications,
the corrected `at most` step, and an explicit non-collinear edge-to-edge
triangulation scope. The collinear seventeen-centre case at L<=V is
impossible by unit centre separation and the container diagonal.

Fresh unchanged independent replays reproduce the reduction result exactly
and all 60 closure controls pass. All 13 copied source hashes match.
The E1 checks in these scripts use stored decimal centres as rationals:
they are diagnostic controls, **not** new exact algebraic E1 certificates.
Their success is not a premise of the analytic theorem.

Decision: admit **TRIANGLE-AREA** and its precisely conditional original
counting consequence; close A-026. No repeat of its analytic audit or old
numerical searches. This is a partial theorem, with no scalar-bound change.

## RR-099: new mechanism and complete author derivation

For each centre triangle T define

    p(T,e) = ((length(e)^2-2)_+/4) cot(angle opposite e),
    q(T)   = area(T) - sum_e p(T,e).

The new metric lemma proves q(T)>=1/2 whenever the side lengths are >=1
and at least one is >=sqrt(2). It has three exhaustive algebraic cases,
with explicit nonnegative polynomial decompositions. When all sides are
short, the now-admitted triangle theorem proves the same conclusion.
This is a complete local statement for EVERY nondegenerate packed centre
triangle, with no edge bound.

Across a Delaunay interior edge, the opposite angles alpha,beta satisfy
alpha+beta<=pi, so cot(alpha)+cot(beta)>=0. The two correction terms on
that edge have the same nonnegative length coefficient. Summing gives
the displayed global identity and inequality. Delaunay existence,
cocircular degeneracies and collinear boundary points are handled by the
finite paraboloid lifting proof; no empty-circle or triangulation premise
is being assumed for a hypothetical packing.

The wall-frame part develops **N1 proposed by Team A's tri-global auditor**:
a supporting line through a boundary centre bisects its square, and
disjoint outer half-square pieces consume area outside K. This attribution
is separate from the master's new clipping/transfer argument. Combining
them yields, with C=[1/2,L-1/2]^2 and F the container minus C,

    n <= (L-1)^2 + 1 + sum_boundary min(1/2, area(Q_p intersect F)) - I - B.

This keeps all centres/square identities shared; there is no relaxation
that assigns each pair a different square angle. It applies to every
square count and every rotation pattern, but alone supplies no improved
numerical threshold.

## Exact controls and overlap

Author code checks four polynomial identities coefficientwise, 28,333
finite metric examples, and actual rational packed examples: 28,507 checks
in total. The continuum statements rely on the written proofs, not on the
finite examples. The full English LaTeX file compiles offline.

An especially important control uses four axis-parallel centres

    (0,0), (1,-1/10), (6/5,6/5), (-1/10,1).

All four hull edges are short, but BOTH diagonals exceed sqrt(2): the old
short-triangulation premise is false. The Delaunay triangulation contains
a triangle of area 99/200 < 1/2 and one of area 33/40. The new terms are
exactly E=1271/4125, I=49/4125, B=0, hull area=33/25. Nonoverlap,
containment after translation, empty circumdisks, edge incidence and the
full identity are freshly checked using rational arithmetic only.
The 3x3 grid gives equality and checks that b counts eight boundary centres.

This proves strict weakening of the old theorem's hypothesis on a real
packing. It is NOT a measured increase in excluded seventeen-square
coverage; comparison against the entire union of prior exclusions is not
claimed. No E1 optimality evidence is inferred from the small controls.

## Remaining gap and bounded next decisions

Accepted interval stays **23099/5000 < s17 <= U**.
No improvement to either endpoint, no k=7 closure and no final Lean theorem.
The unresolved question is a sufficiently strong, universally available
boundary/wall/angle estimate near U. For arbitrary packings B can be
negative, b need not be small, and boundary squares can occupy much of F.
The new proof eliminates the interior-edge gap; it does not eliminate these
boundary degrees of freedom or provide a termination guarantee for OPT.

- Team A: audit the new clipping lemma, lifting/Delaunay signs and global
  identity; reuse TRIANGLE-AREA. Preserve independence from author controls.
- Team B: independent wall-frame and boundary-penalty audit, then one
  bounded geometric boundary implication if those arguments hold. Treat
  the A-dependent transfer as conditional until it is admitted. No mesh,
  numerical lower-bound ladder or enlarged certificate campaign.
- Preserve the outcome-open construction branch and existing STOP gates.
  Do not restart B012 or invent a second solver call from this result.
- Older SI4 and other master integration work remains pending. No full
  SI4 geometry/closure admission is claimed from prior source reads.

New A40/B33 receipts are unconfirmed at publication. Receipt-only A39/B32
messages and the A026 delivery were read; historical resource claims are
reported by the team, not independently timed retroactively.
