# Transfer lemmas and exact scope

These are elementary derivations explaining applicability of the cited work,
not claims of originality or a completed 17-square proof. They are not substitutes
for the independent analytic audits assigned to the teams.

## 1. Threshold charging for disjoint cores

Let P_1,...,P_N be contained squares with disjoint interiors. Select a closed
core Q_i strictly inside each P_i. Then the Q_i are pairwise disjoint as sets,
including their boundaries. Let H range over a finite family of finite point
sets, with m_H=|H|, threshold 1<=k_H<=m_H, and nonnegative weight w_H. Define

    C(Q) = sum_H w_H 1{|H intersect Q| >= k_H},
    M    = sum_H w_H floor(m_H/k_H).

For fixed H, all sets H intersect Q_i are disjoint subsets of H. Consequently
at most floor(m_H/k_H) of them have size at least k_H. Summing first over i
and then over H proves sum_i C(Q_i)<=M. This argument permits arbitrary
overlap between different feature sets H; each has its own valid budget.

Thus, if every admissible parent placement has a selected strict core of
charge at least gamma, and N gamma>M, N such parents cannot be packed.
The core selection may depend on the parent's orientation. Its containment,
coverage and charge bound must be proved for every parent position and angle.
For m=3,k=2 the capacity is one; for m=5,k=2 it is two; for m=5,k=3 it is one.
Point weights are m=k=1. A ceiling for this last subclass is not a ceiling
for general threshold features. This is the counting principle implemented
by the cited Kleddamag releases, rederived here to expose its hypotheses.

If the certificate excludes parents of side A in a square of side L,
rescaling gives exclusion of unit squares in side L/A. To conclude the strict
optimum inequality s_N>L/A, also use attainment: a minimizing sequence of
N-square packings has a subsequence of centres and orientations converging
in a compact bounded pose space; containment and interior-disjointness are
closed conditions. The limit attains the infimum. Exclusion at L/A therefore
excludes equality, not merely an individual construction there.

## 2. The precise relationship of MOM to Bessel

For measurable subsets R_i of C of positive area with pairwise intersections
of measure zero, the functions e_i=1_R_i/sqrt(area(R_i)) are orthonormal in
L^2(C). Expanding the squared norm of
p - sum_i <p,e_i>e_i gives

    sum_i (integral_R_i p)^2/area(R_i) <= integral_C p^2.

This proves our MOM inequality for every p in L^2(C), hence for polynomials.
Higher degree tests a larger function space but cannot invalidate any genuinely
disjoint family R_i. A stronger square-packing inference must enter through
additional constraints on the shapes, common orientations or feasible moments.
This is Bessel's inequality; it is not, by itself, the full packing-graph
hierarchy of de Laat and Vallentin.

## 3. The compact graph of square poses

For a fixed container [0,L]^2, L>=1, let V_L contain every pose of a unit square
wholly inside the container. Represent its angle modulo pi/2 and its centre
in [0,L]^2. V_L is a closed subset of a compact space, so it is compact.
Two distinct vertices are adjacent exactly when their square interiors
intersect. An independent set of size N is exactly a packing of N squares,
with boundary contacts permitted. Area gives the finite bound alpha<=floor(L^2).

The graph satisfies the open-clique-neighbourhood condition used for
topological packing graphs. Interior overlap of two squares is stable under
small changes of both poses. For a finite clique, choose pairwise small pose
neighbourhoods preserving every cross-pair overlap. Shrink each neighbourhood
further so all squares within it share an interior disk around its original
centre. Their union is then an open clique containing the original finite
clique. This also handles single-vertex cliques. Consequently the compact
packing-graph framework applies to freely oriented squares in the container.

An elementary sufficient bound illustrates the dual principle. Suppose a
real symmetric kernel K on V_L is positive semidefinite on every finite
list of poses, K(q,q)<=t-1, and K(q,r)<=-1 for distinct nonadjacent poses.
For a packing q_1,...,q_n,

    0 <= sum_ij K(q_i,q_j) <= n(t-1)-n(n-1) = n(t-n).

Hence n<=t. The universally quantified inequalities and kernel positivity
need proof; a finite sampled matrix does not suffice. Higher-order hierarchies
encode more joint-placement information. The cited exactness theorems do not
bound a practicable polynomial degree or the size of a finite implementation.

For OPT, one needs exclusion at every L<U, or a uniform argument covering that
range. A valid certificate with t<17 at a single L<U yields a lower bound,
not equality with U. At U, a feasible 17-square packing forces t>=17 for every
valid kernel of this form. Boundary equality cannot be discarded to evade it.

## 4. A safe finite outer graph

Cover the continuous pose domain by finitely many cells C_v, each known to be
a clique in the full conflict graph. Introduce an edge vw only when every
pose in C_v conflicts with every pose in C_w. Assign each actual square to
one containing cell, breaking cover ties deterministically. Two squares of a
packing cannot receive the same cell, nor adjacent cells. Therefore the
packing size is at most the independence number of this finite graph.
Every cell-clique proof, cross-cell edge and domain-cover claim is necessary.
Unproved edges must be omitted, weakening the bound safely. Testing cell
centres gives no such guarantee. Finite clique covers, exact theta duals,
odd-cycle inequalities or independently justified multibody constraints may
then bound this outer graph. A pilot must demonstrate a gain over the existing
strip/flow conditions on the same continuous domain.

These transfers connect threshold certificates, no-fit regions and packing
graphs. They do not prove that a low-order certificate can close our residual
17-square domain, nor that any observed relaxation witness is a real packing.
