# Clarification at publication: retain the separate rank conditions

The frozen REPORT.md says that the joint condition "replaces three independent
scalar screens as the available cheap baseline". The intended new baseline is
the CONJUNCTION of the existing three screens and FC1-RANK. Do not remove the
existing CM9, H16-R3 or H16W105 conditions.

FC1-RANK is not stronger in the sense of implying all three conditions. For
example, the width profile (sqrt(2), sqrt(2), 1,...,1) satisfies its test at V
because 3+sqrt(2)<V, but violates the accepted third-width condition. Conversely,
the exact controls in check_rank.py pass all three separate conditions and
fail FC1-RANK. Thus these necessary conditions are incomparable individually;
their conjunction is strictly stronger than the three scalar screens alone.
Neither of these angle profiles is claimed to be a packing.

The theorem, proof, interval consumer, all exact controls and the no-new-global-
bound conclusion are unchanged. The canonical map/queue instruction is to ADD
the condition, preserving the accepted predicates already present.
