# SI20: master proof and kernel integration

Target: no packing of seventeen closed unit squares at L<=V=11689/2500
has exactly three unsigned tilts above epsilon=1/64 and a constant two-hole
set in the orbit {{(1,1),(2,2)}, {(1,2),(2,1)}}. Boundary contact is allowed.
The accepted C14-FOUND lemmas are explicit dependencies, not new obligations.
The extra earlier condition t_max>8.03 degrees is not used. SI20 uses neither
H16-R3 nor H16W105 and does not rely on a rank-cut adapter.

## The new analytic premise S2

Let T have orientation sigma*t, sigma in {+1,-1}, t in [0,pi/4], and let
A have orientation tau with |tau|<=epsilon. Put c=cos(t), a=sin(t),
w=c+a, and Delta=centre(A)-centre(T). The Minkowski difference of two
squares has edge normals among those of the two squares. If their interiors
are disjoint, some such unit normal n satisfies

    |n.Delta| >= (1 + |cos(sigma*t-tau)| + |sin(sigma*t-tau)|)/2.

This also holds at contact: disjoint interiors exclude the interior of the
Minkowski sum, not its boundary. The two off-owner half-widths agree by the
evenness and pi/2 periodicity of |cos|+|sin|.

Write tau'=sigma*tau. For every real alpha, |cos(alpha)|+|sin(alpha)| is at
least cos(alpha)+sin(alpha). Consequently

    |cos(t-tau')|+|sin(t-tau')|
      >= (c+a)cos(tau') + (a-c)sin(tau')
      >= w(1-epsilon^2/2) - |a-c|epsilon.

For a closed half-angle interval, let w_lo be a lower bound for w and b an
upper bound for |a-c|. Since 1-epsilon^2/2>0, the common lower bound is
W=w_lo(1-epsilon^2/2)-b*epsilon; put K=(1+W)/2.
If the separating normal belongs to T, one of the four signed T-normal
inequalities n.Delta>=K holds. If it belongs to A, its absolute dot product
is at most |Delta_x|+epsilon|Delta_y| or the transposed expression. Choosing
the two signs yields one of eight further inequalities. These twelve
alternatives are necessary; no sufficiency is claimed. The centre of the
axis-parallel core is the actual A centre, so the shared core variables
are the correct variables for these rows.

The formula is also safe over the small angle overcoverage beyond pi/4:
c,a are still positive, the inequality |cos|+|sin|>=cos+sin is global, and
the width function is unimodal. Its minimum on a half-angle interval is at
an endpoint; the upper enclosure of |a-c| is taken in the outward direction.

## Typing and transfer of the existing foundations

Use s=3937/4000, d=V-4s, gamma=V-4 and iota=(1-s)/2. The fourteen centred
cores and their constant labels satisfy the fixed ranges of C14-FOUND.
The wall and chain bounds imply guaranteed unit chords. For the representative
H={(1,1),(2,2)}, the four-covered set on each axis is

    X4=(d,s+iota) union (3s+d-iota,4s).

Thus the only live complementary component is
J=[7937/8000,147339/40000]. The two wall components have length d, and
(d+gamma)^2=(7071/5000)^2<2, so they cannot contain a T square's fat interval
of length f=w-gamma(w^2-1)>=sqrt(2)-gamma. The latter interval is precisely
where its open chords exceed gamma; it must avoid X4.

J meets bands 1 and 2. The fat interval either misses band 2 (label 1),
misses band 1 (label 2), or meets both (label B). Missing both would put it
in a component of length at most d. Endpoint contacts are retained by the
weak inequalities in the boxes. These choices on each axis and the two
orientation signs give eighteen exhaustive types. They need not be unique:
one admissible type per actual square is enough for the exclusion argument.

The master reread the relevant C14X and coupled DERIVATION sections. W14
bounds are sums of necessary difference constraints; W+ additionally counts
ordered full-square unit chords. The poke rows use a strict poke or the
closed no-poke alternative. The strict-poke chord is on the two vertex
edges, and a subsequence approaching the component boundary gives one of
five windows. The linked rows use the SAME window index and the SAME core
centres. Separation rows concern actual T squares and contained closed
cores. These are precisely the accepted C14-FOUND implications.

Reflection x -> V-x sends a generic phase a to s+d-a in (d,s), label k to
3-k, and one member of the hole orbit to the other. It preserves widths,
contact conventions and the exactly-three class. Therefore exclusion for
the representative proves exclusion for the entire stated orbit.

## Independent executed kernel

The master read all load-bearing functions of xa_lib.py, kc_coupled.py,
sk_strong.py, sk_verify.py and sk_closure.py. The moving-pattern enumeration
and decoupled certificate checker in xa_lib are not executed in this replay.
The independent kernel imports no producer verification code.

The review checked: exact constant ranges; signed normals; W14 and W+
lower/upper propagation; open four-covered intervals and their components;
conservative typed centre boxes; all eight TC and TT alternatives; all
five poke-window branches plus no-poke; linked-window and unconditional
chain hypotheses; the eight S1 and twelve S2 options; common core-centre
variables; closed splits in both T and core coordinates; path permissions
for each row; strict exact Farkas contradictions.

The centred inequality checker is sound. If actual rows are
sum_j c_ij delta_j<=rho_i, delta_j in [-h_j,h_j], and y_i>0, their
combination has left-hand side at least -sum_j mag(S_j)h_j, where the
interval S_j encloses sum_i y_i c_ij. The kernel rejects only when
sum_i y_i rho_i^hi + sum_j mag(S_j)h_j < 0. Thus it gives a contradiction
for every angle and position in the closed cell. Dependences between
coefficients can only enlarge the interval bounds. Grouping a common
normal coefficient in the constant term preserves its actual dependence
and is valid. No float enters an exclusion decision.

For each disjunction the tree must list exactly the independently rebuilt
option set; spatial branches cover their parent by closed halves. A leaf
can use only rows on its path, except unconditional chain rows whose
hypotheses are rechecked. Empty-box leaves require actual emptiness. Headers
bind cells, signs, angle coordinates and strengthening flags. Unsupported
rank-cut and reduced-S1 devices are rejected. Python assertions stay enabled.

## Full angle union and final counting

The target half-angle interval is I=[1/128,41422/100000], which contains
tan(t/2) for every t in (1/64,pi/4]. The complete collection has 34 jobs
and 4854 records. Every image is checked directly under its own header;
the proof does not assume that a transformation of a certificate preserves
validity. For equal-type pairs only, label exchange means a certified box
also excludes its coordinate swap. For unlike types the actual type order
fixes the two coordinates. The DS/HDS records are separately checked.

The union checker clips the verified closed boxes to I or I^2. For a pair,
partition the first coordinate at every box endpoint. In each positive-width
closed strip, the second-coordinate intervals of boxes spanning the whole
strip must cover I. This proves coverage of every strip, including its
boundary lines, and their union is I^2. It is stronger than a measure-only
test. The one-dimensional sweep similarly checks endpoints and all gaps.
Dropping degenerate boxes cannot cause a false acceptance.

The intended complete union excludes fourteen single types. Only 0101+,
0101-,0202+,0202- remain. Six pair exclusions cover every sign combination
of two squares in the same one of these two cells. Three squares in two
cells have such a pair, giving a contradiction. The 1140-multiset check
is an independent finite reconciliation of this elementary argument.
There is no need to exclude a cross-cell pair; actual sixteen-square
cross-pair controls explain why such a demand would be wrong.

## Scope of the admission

Acceptance requires both the analytic chain above and a complete fresh
kernel/union result in CHECKS.json. A process exit code alone is insufficient:
the worker CLI records FAIL or UNSUPPORTED without necessarily exiting
nonzero. The master wrapper counts every expected record, requires PASS,
matches it to its pinned certificate line and exact box, reconciles all
leaf counts, and checks that each of the twenty required unions is complete.

This admission settles SI20 only. It does not accept the full old constant
or moving-orbit merge, does not settle si12 or the moving residuals, and
does not touch cases with four or more exceptional tilts. In particular it
does not change 461300/99853 < s17 <= U or imply optimality of U.
