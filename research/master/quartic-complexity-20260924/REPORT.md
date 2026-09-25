# RR-20260924-037: complexity correction and a separate bit-bound proof

Read ERRATUM.md first. The original O(m^4) statement counted event polynomials;
one sentence incorrectly called it an arithmetic-operation count. The master
has supplied a precise wording repair, preserving the geometric reduction and
degree-four witness conclusion.

BIT_COMPLEXITY.tex proves, under the explicit existing support-sector
construction, polynomial bit complexity by bounded-degree coefficient-height
and discriminant root-separation bounds. It distinguishes O(m^4) generated
polynomials, O(m^5) sign queries and O(m^4 log(m+2)) order comparisons. Its
counts are theoretical and do not license a large solver run or a global
packing claim. This separate author supplement still needs independent audit.

B18 intake at 6d14a035 reports the original audit completed with item 7
SOUND-WITH-REPAIR and other items SOUND; its finding-check and subsequent
software/path audits are running. The underlying analytic finding is NOT yet
released in that immutable head. We have not read it, do not guess its precise
content, and do not mark the original theorem admitted. Ask the existing B-010
role to release the actual finding and compare the supplied repair.

Contribution: verification/repair plus a scoped algorithmic proof ingredient.
No new packing exclusion or scalar bound. Finite one-body termination has
a proved mathematical bound; classification of all retained obstacle poses
remains a separate unresolved problem.
