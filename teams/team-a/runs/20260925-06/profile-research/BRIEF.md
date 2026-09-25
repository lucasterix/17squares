# Brief: profile-research (queue A-20260925-021 revision 1: sharp shared-angle chord profiles; independent research)

The exact task text is section "A-20260925-021 revision 1" of research/master/chord-admission-20260925/TEAM_A_NEXT.md at main 7250a76 (read it via git show 7250a76:<path>). Read that section and follow it exactly.

**HARD CAP (first checkpoint):** 45 minutes of wall time and 5 CPU minutes, at most 1 process. No tree search and no
numerical campaign. Fixed-parameter numerical samples count only as discovery evidence and must be labelled.

**Question.** What is lost when a near-axis square outside its own core contributes only an angle-free lower bound? Can
one keep its SAME angle on several lines without restoring every pose variable?

**Setting.** Start with one free square with a fixed centre or a stated rational centre interval, and unsigned tilt in
[0, 1/64]. Take two or three specified vertical or horizontal lines with rational nonnegative weights.

**Target.** An exact description, or a certified minimum, of the weighted sum of INTERIOR chord lengths. Quantify
separately over position and angle. Never replace the common angle by independently chosen angles on different lines.

Deliverables:
1. A proved, sharp one-line lower envelope, including the discontinuous tangent case at offset 1/2, or a concrete
   objection to a proposed envelope. Then state precisely whether a joint two- or three-line profile adds information.
2. A complete small analytic/semialgebraic certificate for any positive gap between the common-angle minimum and the
   sum of the separate minima, OR a proved equality or obstruction on a precisely stated class. Do NOT merely invoke
   the admitted general one-body quartic solver (FREE-SQUARE-Q4) as the new result.
3. A comparison with the admitted ATC, ATC-CROSS/SHARED-ANGLE and the CHORD-BUDGET-SCOPE author's explicit model.
   The old witness is a control, not new coverage: full-chord sums at fixed zero near angles already reject the
   COREBAR control, so do not rediscover that as the success criterion. State whether the added input applies to any
   currently unresolved class, and what remains unproved. Assume no global availability premise by fiat.

A new result must quantify over a nontrivial angle/position domain or prove the profile limitation. If you reach a
theorem-strength missing global lemma, stop at the precise gap.

Do NOT read the order-research directory or its mechanism; keep your derivation independent.
Bounds: 461300/99853 < s_17 <= U.
