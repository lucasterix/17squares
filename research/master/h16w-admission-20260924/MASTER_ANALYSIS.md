# H16W105: master analytic and kernel review

The admission target is precisely the following statement. For every L <=
V = 11689/2500, fifteen closed unit squares of projection width at most 21/20
and one arbitrary closed unit square, with pairwise disjoint interiors in
[0,L]^2, leave no free open disk of radius 1/2. The final certificate is the
single tree with SHA256 f8f5c465de87acb48c1de8fa2024731e46e202509a9e29b7b8fd58c355a64df5.
The source target 5479/5000, the unused NC/DC lemmas, other certificate files,
discovery campaigns and method-limit controls are not admitted by this review.

## Analytic chain independently checked by the master

Write w = cos(t) + sin(t), 0 <= t <= pi/4, ell(w) = 1+w-w^2,
A(w) = w-(w^2-1)/2. A unit square's vertical chord at horizontal offset v
has length 1/cos(t) on the central part and (w/2-|v|)/(sin(t)cos(t)) on
the outer parts. Therefore |v| < ell(w)/2 guarantees an open chord of length
at least one. The axis-parallel case has chord length exactly one.
The formula for the outer part agrees at |v|=(cos(t)-sin(t))/2. This also
checks the equality case in the width hypothesis.

At w1=21/20, A=799/800, ell=379/400. Put
T_k=(V-A-(4-k)ell,A+(k-1)ell), A_k=(V-5+k,k), k=1,...,4.
All T_k have length delta=411/2500, with 0<delta<ell<=1 and A<=1.
The offsets x_k-(k-1)ell of a tight quadruple lie in T_1 and strictly
decrease. Conversely these conditions give gaps in (ell-delta,ell), first
entry below A and last entry above V-A. For loose quadruples replace ell
by 1 and T_1 by (V-4,1). In particular all entries are inside (0,V).

If an open interval (e,f) has first probe below f, last probe above e,
and each consecutive gap less than f-e, it contains a probe: the last
probe below f cannot be at or below e. Each narrow square's horizontal
window has length >=ell, right endpoint >=A and left endpoint <=V-A.
Applying this fact twice shows that every narrow interior contains a point
of every tight-by-loose grid, and of every loose-by-tight grid. These are
the only H16 foundations required; neither H16-R3's exclusion nor its
sixteen-square bijection is used.

The fifteen occupied grid points are distinct. Thus at most one of the
sixteen points can lie in O=D union int(Z). Two labelled points extend to
a common grid exactly when their offsets have the required reverse order
for unequal indices, or are equal for equal indices, in both coordinates.
Sufficiency follows by filling the remaining entries strictly between the
specified offsets and the open endpoints; this is not a sampled claim.

For a tight abscissa x let n(x) count narrow chord windows containing x.
Disjoint chords of length >=1 give n(x)<=4. Every tight quadruple satisfies
sum n(x_k)>=15. Hence every admissible tight line has n>=3, and two
compatible lines cannot both have n<=3. On a full line, ordering four
disjoint chords (e_i,f_i) gives e_i>=i-1 and f_i<=V-4+i, hence
e_i<=V-5+i and f_i>=i. Thus its i-th chord contains the entire open A_i;
its uncovered total length is at most V-4. These facts prove both V1
(the D/Z chord sum cannot exceed V-3) and V2 (two compatible forced lines
are impossible). A line is forced when its D/Z chord sum exceeds V-4 or
one such chord meets A_i. Horizontal versions follow by transposition.

The new rectangle lemmas are valid. In CL, every point P' of the indicated
open rectangle can be paired with a point P of the catching box inside O:
choose the upper or lower box endpoint when the target label is greater or
smaller, and the same offset when labels agree. P and P' share a grid.
The fifteen narrow squares occupy exactly its points other than P, so P'
lies in a narrow interior. A connected open rectangle covered by finitely
many pairwise disjoint open interiors must lie in one of them. Its closure
lies in that closed square. FLL uses the same connectedness argument on
I times A_i: every line in I is compatible with a forced line, hence full.

Open rectangle chains with positive overlaps belong to ONE narrow square.
For P,P' in its closure, q=(P.u)u+(P'.u')u' belongs to that square at its
TRUE orientation. The coordinate expansion in EN follows by multiplying
out the two orthogonal projections. A free open object disjoint from the
interior of a closed square also misses its boundary: any open neighbourhood
of a boundary point meets the square's interior. Therefore q cannot lie in
D or int(Z). A witness covering every narrow half-angle subinterval by
corner pairs whose q always lies in one of those objects is a contradiction.
This checks the important true-orientation quantifier; no assertion is made
that q lies in the square at arbitrary hypothetical orientations.

Containment embeds a configuration at L<=V into [0,V]^2. Reflections and
the diagonal swap put the disk centre in 1/2<=p_x<=p_y<=V/2. The arbitrary
square's centre lies in [1/2,V-1/2]^2 and its representative half-angle lies
in [-(sqrt(2)-1),sqrt(2)-1], inside [-4143/10000,4143/10000]. Thus the
certificate root covers every normalized configuration. Its extra angular
sliver causes no problem: all membership formulae remain valid there.

## Executed kernels and continuum coverage

The master read the complete producer verifier and the complete independent
A verifier. Both reconstruct every closed leaf from the same five-dimensional
root by rational midpoint splits and consume all codes and witnesses. A leaf
cannot be inferred from its historical graft metadata. The independent
verifier also sums exact leaf volumes; volume equality supplements the tree
proof and is not used in place of boundary coverage.

Every leaf predicate is a sufficient contradiction for EVERY parameter of
that closed cell. S rejects a cell strictly outside the folded domain; O
forces overlap of the two inscribed disks; OQ supplies a common interior
point; K contradicts the contained square's projection bounds; G uses two
compatible occupied object points; V1/V2 use the proved chord bounds; E uses
CL/FLL and the true-orientation combined-point argument above.

The producer uses outward rational interval operations. The independent
kernel checks square membership by positive quadratics in h at centre-box
corners, including an interior minimum when present. Its E enclosure is the
affine image of the (sin^2(theta),sin(theta)cos(theta)) box, so convexity
reduces membership to four parallelogram vertices. The sine-square extrema
are endpoints on each one-sided tilt interval; the product is increasing
for |theta|<pi/4. The extra quartic mode checks every disk-target pair again
by exact Bernstein positivity after clearing (1+h^2)^2. All uses of
convexity are in the safe direction: containment of vertices implies
containment of their convex hull in each fixed open convex target.

Witness offsets and line samples choose convenient witnesses, not sample
the parameter domain. All parameter values, including contacts and cell
faces, are covered. Strict inequalities at every membership test preserve
the allowance for square-square and square-wall contact.

The admission wrapper pins the exact width, side, angular ranges, sample
counts, absence of residual codes, complete tree and expected witness
histogram. This matters because the generic producer CLI also has a
partial mode and supports other widths. Only the recorded full invocations
count. Fraction arithmetic in the independent run reads decimal literals
exactly; the producer's binary-fraction reading also supplies exact witnesses.
Neither discovery floats nor timing/minimum-margin displays are evidence.

## Consequence and precise scope

If a seventeen-square packing had at most two widths above 21/20, select
two squares containing all exceptions. Keep one as Z and replace the other
by its inscribed open disk. The remaining fifteen are narrow, contradicting
H16W105. Hence the third largest unsigned tilt satisfies
tau_3 > 2 atan((20-sqrt(359))/41) > 2.9415 degrees. The last decimal has
an exact interval check; 2.9416 is not a valid lower rounding.

In the exactly-three-exceptional C14 class, EVERY exceptional half-angle
m exceeds r3=110276394/2^32. Indeed w(r3)<21/20 and w is increasing up to
sqrt(2)-1. The safe new pair domain is [r3,M]^2, further intersected with
the already proved union ([r2,M] times [r3,M]) union
([r3,M] times [r2,M]), where r2=54310919/2^30 and M=41422/100000.
Retain the closed cut boundaries and all overlaps. This is an analytic
domain reduction, not automatic authorization of an unreviewed kernel
adapter. It does not assert that arbitrary pairs outside C14 have both
widths above 21/20.

The unrestricted side-length bounds do not change. Configurations with
third width greater than 21/20 remain; no optimality conclusion follows.
