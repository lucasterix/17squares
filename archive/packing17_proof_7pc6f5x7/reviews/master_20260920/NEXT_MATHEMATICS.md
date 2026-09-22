# Concrete mathematical mechanisms for the next round

These arguments were written during the master's review. They are not a
solution of the 17-square problem. Workers must audit them before treating
them as accepted dependencies. The exact finite computations for the example
are reproduced by `audit_repro.py` and `evidence/audit_repro.json`.

## A. A genuine inequality beyond pointwise fractional depth

Let S_0,...,S_4 be axis-aligned closed unit squares with centers

    a_0 = (9/10, 1/2),     a_1 = (17/10, 1/2),
    a_2 = (21/10, 13/10),  a_3 = (13/10, 21/10),
    a_4 = (1/2, 13/10).

They all lie in [0,13/5]^2. Their interior-overlap graph is the cycle

    0 -- 1 -- 2 -- 3 -- 4 -- 0.

Indeed, for axis-aligned unit squares, interiors intersect precisely when
both coordinate differences of the centers have absolute value less than 1.
For the five adjacent pairs the maximum absolute coordinate difference is
4/5. For each nonadjacent pair that maximum is at least 6/5, so the *closed*
squares in such a pair are strictly separated.

Every three vertices of a five-cycle contain a nonadjacent pair. Thus no point
belongs to three of the closed squares. Assign mass 1/2 to each square. The
pointwise closed covering depth is at most 1, but total mass is 5/2.

On the other hand, an actual disjoint selection from these five squares has
at most two members. To prove this without enumeration, let z_i be the 0/1
indicators of a disjoint selection. Then z_i+z_{i+1}<=1, with subscripts modulo
5. Summing gives 2 sum_i z_i<=5; integrality yields sum_i z_i<=2.

Consequently the valid integer inequality

    z_0 + z_1 + z_2 + z_3 + z_4 <= 2

cuts off the explicit feasible fractional vector (1/2,...,1/2). Point-depth
constraints alone do not imply this inequality for these placements. This is
a concrete mechanism, not the assertion that an unspecified stronger cut
must exist. It does not establish a method ceiling or an optimal side for 17.

### Robust cells, including varying rotations

The example extends to full parameter neighborhoods. Let C_i consist of unit
squares whose centers differ coordinatewise from a_i by at most 1/100 and
whose orientations have the rational half-angle parameter

    -1/200 <= t <= 1/200,
    c=(1-t²)/(1+t²),   s=2t/(1+t²).

For these orientations, c>=0 and |c|+|s|<=101/100. Each such unit square
contains a concentric axis-aligned square of side b=100/101: for a point
with both local world-coordinate deviations at most b/2, the inverse rotated
coordinates have absolute values at most (b/2)(|c|+|s|)<=1/2. If the point is
strictly inside that smaller square the inequalities are strict.

Centers in adjacent cells have maximum coordinate difference at most
4/5+2/100=41/50<100/101. Their smaller axis-aligned squares therefore have
overlapping interiors, so every member of one cell overlaps every member of
the adjacent cell. Two members of the same cell also overlap, since their
maximum coordinate difference is at most 1/50<100/101.

For nonadjacent cells, some coordinate difference remains at least
6/5-2/100=59/50, whereas the sum of the two halfwidths in that coordinate is
at most 101/100. Their closed squares remain strictly separated, with gap
at least 17/100. Thus the conflict pattern is robust in all three placement
parameters. One may intersect the cells with the domain of squares actually
contained in the target container; all the stated implications survive.

Every true packing contains at most two squares belonging to
H=C_0 union ... union C_4. At most one can lie in any one cell, and no two
can be in adjacent cells. Choose one cell label for each selected square if
needed; the labels form an independent subset of the cycle.

The signed half-angle chart is only local. A global first-quadrant chart must
handle the wrap at an axis-aligned orientation through explicitly covered
charts, not discard negative local rotations.

## B. The correct general capacity lemma

Let P_L denote the domain of all individual closed unit squares contained in
[0,L]^2, with every rotation permitted. Let H_1,...,H_m be specified subsets
of this placement domain. Suppose that for every genuine packing,

    number of its squares belonging to H_r <= kappa_r.

These are substantive geometric hypotheses and need individual proofs.
Suppose y_r>=0 and, for every Q in P_L,

    sum over r with Q in H_r of y_r >= 1.

Then every packing of n squares satisfies

    n <= sum_r y_r kappa_r.

Proof: sum the coverage inequality over its n squares, exchange the two finite
sums, and use the proved capacity of each H_r with y_r>=0. If the right side
is below 17, no packing of 17 exists at that L, hence none exists below L by
monotonicity. This is an exclusion statement for the full continuum only if
the individual-square coverage really covers that continuum.

Point hits can be expressed as H_p={Q:p in int(Q)}, kappa_p=1. This formulation
does not confuse a singleton's zero area with a positive-area threshold.
The robust cycle supplies a different H with kappa=2 and an explicit
fractional obstruction showing why such constraints can add information.

Research task: find an exactly certified family of such H_r at a relevant
target L, and a covering combination that actually excludes 17. Merely
rewriting the problem as an unknown capacity kappa<=16 is no progress.

## C. Sound finite conflict graphs from continuous cells

Cover the full single-square placement domain P_L by finitely many cells
C_v. Prove that any two distinct squares from the same cell overlap in their
interiors. Put an edge uv in a graph only after proving that **every** member
of C_u overlaps **every** member of C_v in its interior.

Every genuine packing maps injectively into the vertices: assign a containing
cell to each member. Two squares cannot receive the same label by the
self-overlap property, and their labels cannot be adjacent by edge soundness.
Therefore its size is at most the independence number of this finite graph.

A verified bound alpha(G)<=16, together with full-domain coverage and the
geometric edge certificates, excludes 17. An arbitrary coarse graph, sampled
edges, or an unverified SAT output does not. Missing edges weaken a bound and
are safe; false edges can make it unsound. At touching/degenerate cases an
overlap edge requires strict interior overlap, not nonnegative overlap.

Odd-cycle and other small-subgraph capacities are useful intermediate cuts.
The eventual graph or capacity certificate must be combined with certified
continuous coverage. A graph of only the numerically sampled placements is
not that coverage. Assess scalability on exact pilot instances before
creating enormous Lean source files.

## D. Correct local contact logic

For each pair i,j and each directed owner/normal choice b, let

    g_(ij,b,k)(z) = n_owner,b(z) dot (P_other,k(z)-a_owner(z)) - 1/2.

The pair is interior-disjoint exactly when

    OR over b [ AND over k=0,...,3 of g_(ij,b,k)(z)>=0 ].

At the candidate z_0, a valid branch b has all four inequalities nonnegative.
An invalid branch has at least one strictly negative inequality, so it stays
invalid in a sufficiently small neighborhood by continuity. Since the number
of branches and pairs is finite, all invalid branches can be excluded in one
neighborhood, once their strict margins are certified.

For each choice sigma of a valid branch for every relevant pair, form a
linearized cone K_sigma using the gradients of the zero constraints of those
selected branches and all active wall inequalities. A tangent direction of
the real feasible set belongs to the union of these cones: a tangent sequence
has a subsequence using the same finite branch choice, and differentiation
of its active inequalities gives their nonnegative directional derivatives.
The cones may contain spurious directions from second-order obstructions;
this is an outer approximation, not automatically an equality.

To exclude a tangent direction with d_L<0 it suffices to prove exclusion in
**every** K_sigma. Exclusion in their intersection is insufficient. A pair
having a strictly separating branch imposes no first-order restriction in a
small neighborhood and should not acquire fake restrictions from collinear
vertices on other supporting-line extensions.

Even exclusion of d_L<0 leaves curves whose first nonzero decrease in L is
of order two or higher. A true local theorem must state a neighborhood and
prove that every feasible configuration in it has L>=L_candidate, including
sliders, rattlers, branch changes, and their limiting positions. An exact
stress identity is useful only after establishing which branches it controls.

## E. What a complete global argument would still require

A possible hybrid route proves a genuine local theorem on explicit
neighborhoods of candidate families and an independently checked exclusion
on their complement in a proved compact normalized domain. It must prove
coverage of that complement; no empirical list of local minima is exhaustive
without an additional theorem or certificate.

The conflict/capacity route, this local-plus-global route, and independent
analytic inequalities should remain competing mechanisms. None should be
declared close to completion merely because its missing statement is an
elegant reformulation of the original universal lower bound.
