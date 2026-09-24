# Versioned clarification of the bit-complexity supplement (RR-044)

Source: BIT_COMPLEXITY.tex at 1a66aa9b; non-author addendum at ca2dd007,
`teams/team-b/runs/20260924-06/rotarc-audit-check/ADDENDUM_ITEM7_v2.md`.
The original frozen file is preserved. These clarifications supersede its
abbreviated sentences, without changing its result or evidence stage.

W1: Replace "a gcd decides whether the value is zero" with:

> Let alpha be the unique root of the squarefree polynomial r in its rational
> isolating interval I, with endpoints not roots. For g=gcd(r,p), p(alpha)=0
> if and only if a Sturm count shows that g has a root in I. This follows
> because every root of g is a root of r and I contains exactly one root of r.

A nonconstant gcd alone is insufficient. For
r=(4q-1)(4q-3), alpha=1/4 in (0,1/2), and p=4q-3, the gcd is nonconstant
but p(alpha)=-2. This explicitly resolves the abbreviated rule. The original
lemma and earlier paragraph already specify gcd **and isolating intervals**;
no prototype change follows from this wording repair.

W2: The root-separation constant C depends only on the fixed degree bound
**and the fixed constant implicit in the coefficient-bit O(B) bound**.
The bisection algorithm stops using exact root counts and does not need to
know C numerically.

The non-author addendum confirms that the root's event-count erratum resolves
Team B item 7, with no different unresolved issue. Its bit-proof reading is
explicitly partial. A full independent audit of the bit-time claim remains
pending; no software, practical-runtime or global-cover conclusion is added.
The proposed incremental sweep in that addendum is a separate procedure,
not the O(m^5) sign-query procedure currently described by the root.
