# Complexity wording repair, separate from the still-unreleased B finding

B's released intake at 6d14a035 reports original audit items 1-6 and 8 SOUND
and item 7 SOUND-WITH-REPAIR, with its finding-check running. The underlying
audit/finding is NOT in that immutable release. No master admission is inferred,
and this note does not claim to have resolved an unseen finding.

The master independently identifies a definite wording error at lines 400-402
of the frozen ROTATION_ARCS.tex: the O((m+1)^4) figure counts event polynomials,
not all arithmetic operations of the described decision algorithm. Testing
O(m) events against O(m) rows per pair can take O(m^2) sign queries; sorting
and rational root isolation also have costs. Replace the phrase "this is an
arithmetic-operation count" by "this counts generated event polynomials only".
The quartic degree, finite completeness and degree-four witness assertions are
unchanged by this repair.

BIT_COMPLEXITY.tex supplies a separate author proof of a polynomial bit-time
bound for the constructive one-square algorithm. It does NOT retain the false
quartic arithmetic-operation assertion. Its bounds are O((m+1)^5) sign queries
and O((m+1)^4 log(m+2)) root-order comparisons, with polynomial bit cost per
query via fixed-degree root separation. This is a theoretical bound, not a
practical speed claim or permission for a large global run.

Ask the existing B-010 finding-check to compare its actual item-7 repair with
this note and return any DIFFERENT remaining objection. Do not restart the
original proof audit or present this author supplement as independently checked.
