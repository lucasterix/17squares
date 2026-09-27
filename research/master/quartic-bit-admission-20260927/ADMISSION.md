# Admission of the theoretical FREE-SQUARE-Q4 bit-time supplement

27 September 2026. Read BIT_COMPLEXITY.tex together with the preserved W1/W2
clarification and event-count erratum. Sources and original non-author audits
are pinned in PROVENANCE.json. This admits the theorem below, not every optional
numerical constant or software-performance observation in the audit.

## Exact admitted statement

For any integer m>=0, positive rational L and a, and m fixed square obstacles
with rational centres, positive rational sides and rational unit frames, decide
whether a closed square of side a can be translated and rotated into [0,L]^2
with interior disjoint from every obstacle. Contact is allowed. The moving
square is the only body whose pose varies.

Let B>=1 be the maximum binary length of the input rational numerators and
positive denominators. There is a complete exact procedure running in time
polynomial in m+1 and B+1 in the ordinary bit model. Its support-sector version
uses O((m+1)^4) comparison polynomials, O((m+1)^5) inequality-sign queries and
O((m+1)^4 log(m+2)) root-order comparisons, each of polynomial bit cost. If
feasible, it outputs a pose in a real number field of degree at most four,
with a polynomial-size exact description.

The geometric reduction is the already admitted FREE-SQUARE-Q4 theorem. Its
hypotheses are satisfied for all inputs just stated, so the bit-time conclusion
is not conditional on a new unproved geometric conjecture. The obstacles are
fixed; this does not decide simultaneous placement of m+1 freely moving bodies.

## Master reconstruction of the proof

**Coefficient sizes.** There are at most m+1 open angular sectors, with rational
endpoints q=s/(1+c) after reducing each rational obstacle frame to the first
quadrant. Each endpoint has O(B) bits. On a sector there are at most N=8m+4
support/wall rows. Their normals are fixed or one of the two rotating axes.
Each right side is affine in 1,cos(theta),sin(theta). An intersection of two
nonparallel rows and its comparison against a third row involve only the
obstacles owning those three rows, L and a. Thus each expression uses a fixed
number of input entries and rational operations, independent of m. The admitted
fixed/fixed, rotating/rotating and mixed-pair formulas reduce each comparison
to a univariate polynomial of degree at most four in q=tan(theta/2).

If H(n/d)=max(|n|,d) for a reduced rational, then for each allowed nonzero
division and each addition, subtraction or multiplication,
H(x operation y)<=2 H(x)H(y). A straight-line expression of fixed length
therefore has log-height O(B), with a constant independent of m. Fixed-degree
polynomial operations and clearing the at most five coefficient denominators
preserve O(B). No product over all obstacles is used. Identically zero event
polynomials mean a permanent equality and are retained in the Boolean test.

**Separation.** For two nonzero event polynomials, clear denominators and take
the primitive squarefree part Q of their product. It has bounded degree at
most eight. Cauchy's bound bounds the roots by2^{O(B)}. By Gauss's lemma the
leading coefficient of the primitive integer factor Q divides that of the
product. Vieta's formulas then bound every coefficient of Q by2^{O(B)}.
Its nonzero integer discriminant is

    a^(2d-2) product_(i<j) (z_i-z_j)^2.

Its absolute value is at least one. Bounding every factor except a selected
root difference from above gives |z_i-z_j|>=2^(-C B). For a rational sector
endpoint include its linear polynomial. C depends on the fixed degree bound
AND the fixed constant in the coefficient O(B) bound (W2). No numerical value
of C is required by the root-count stopping rule.

**Exact operations and W1.** Bounded-degree Euclidean polynomial division,
gcd, squarefree reduction and Sturm sequences use a bounded number of rational
operations on O(B)-bit entries. Integer arithmetic has polynomial bit cost.
Sturm bisection isolates only intervals containing roots. At most four roots
per event polynomial and O(B) subdivision levels suffice; rational roots met
at endpoints or midpoints are detected and retained separately. The resulting
rational endpoints have O(B) bits.

For p(alpha), let I contain exactly the one selected root alpha of squarefree
r, with endpoints not roots of r. Set g=gcd(r,p). Then p(alpha)=0 exactly when
a Sturm count gives a root of g in I. A nonconstant gcd by itself is NOT enough:
r=(4q-1)(4q-3), p=4q-3 has such a gcd, but p(1/4)=-2. If the value is nonzero,
refine away from all roots of p and evaluate at a rational sample of that
root-free interval. Continuity determines the sign. The separation bound gives
polynomial cost and O(B)-bit endpoints. Root equality/order similarly uses gcd
AND isolating intervals, otherwise separation. Open-cell samples are rational.

**Counts and boundary completeness.** For each of O((m+1)^3) sector/pair
choices there are O(m+1) quartics, hence O(m+1) distinct roots and intervening
cells. Sorting costs O((m+1)log(m+2)) comparisons per choice. Testing O(m+1)
rows at O(m+1) candidates gives O((m+1)^2) sign queries per choice. This yields
the stated counts. Identically zero polynomials create no additional isolated
events. Sector endpoints are rational fixed-angle problems and contribute
O((m+1)^4) pair/row tests, already polynomial. Nonparallel determinants never
vanish within a sector; parallel pairs are discarded. The independently
admitted geometric proof covers all feasible vertices, including segments,
points, contacts and degenerate angular events.

Each operation has polynomial bit cost; multiplying by these polynomial counts
proves the theorem. A feasible sample is rational or a root of one quartic.
The rational intersection/frame functions have nonzero denominators and remain
in Q(alpha), giving the stated degree and exact output size. This uses no
empirical performance assumption.

**Actual input length.** For an ordinary variable-length encoding of N_input
bits, m+1=O(N_input) and B<=N_input. Therefore polynomial time in m+1 and B+1
is polynomial in N_input as well. The audits' phrase N_input=Theta((m+1)B)
needs a padded common-width encoding and is unnecessary. The weaker inequalities
just given prove the intended conclusion for normal encodings. This is a wording
qualification of the audits, not a change to BIT_COMPLEXITY.tex's theorem.

## What this admission does not include

- The optional exact coefficients16B+6,4B+2,11B+5 or separation constant1625.
  Those supplementary symbolic certificates are reported and independently
  checked; they are not needed for the qualitative theorem and are not freshly
  master-replayed or promoted here. The fixed-length proof above supplies O(B).
- A bit-operation bound for the existing Python implementation as a whole.
  Its correctness admission remains separate. The audit's interval-Horner
  observation is plausible and explicitly derived, but no software timing or
  whole-implementation complexity guarantee is added by this admission.
- A quartic bound on all arithmetic operations: quartic counts events only.
- A practical runtime guarantee, polynomial placement algorithm for multiple
  free obstacles, exhaustive obstacle-domain cover, new packing exclusion or
  change to either global side-length bound.

No bibliographic details marked as recalled/unverified in the audits are adopted
as checked citations. The qualitative reasoning above uses the standard
fixed-degree algebraic facts with their hypotheses explicitly matched.
