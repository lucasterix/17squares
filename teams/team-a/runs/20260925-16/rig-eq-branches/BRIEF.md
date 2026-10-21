# Brief: rig-eq-branches (A-20260925-028 revision 1, lens 1b: lem:closedbranches, the D < 1 to D <= 1 upgrade, item 1)

You are a NON-AUTHOR.
- Source: `git show 2a892cb:research/master/boundary-transfer-admission-20260925/ALIGNMENT_RIGIDITY.tex`. The admitted base holds the eight-branch strict proof (lines ~91-413). The new lem:closedbranches is in ALIGNMENT_SECTION.tex.
- **Budget:** finish within 20 elapsed minutes. At most ONE small exact process (<= 30 CPU-s), and only AFTER your written analysis.

**PHASE A.** Before reading lem:closedbranches, determine YOURSELF, from the admitted strict proof, which inequalities in each of the eight branches (A1-Cq owner, the two Cq closures, B0-Cr, B1-Cr) remain valid when D < 1 is weakened to D <= 1. Which strict steps become weak, and where could equality D = 1 survive? Write this into REPORT.txt first.

**PHASE B.** Then audit lem:closedbranches line by line. Give PROVED / REPAIRABLE / FAILED:
1. **The weak budget per branch.** Does every branch still close with D <= 1? Or does it force exactly the equality configuration? Check the repeated owner, eq:budget and eq:relative, the Cq closures (eq:roughq) and the B0-Cr and B1-Cr arguments.
2. **The delicate endpoint y = 21/50, f = 0.** Check the "strict cosine inequality" that closes it, and its exact constant.
3. **The domain eq:domain with D <= 1.** Do the reduction hypotheses (0 < y, z < 1/2 strictly, and so on) still hold, or do boundary cases y = 0 or z = 0 need separate treatment?
4. **Continuity.** Does any step infer equality from continuity of a strict contradiction? That is not allowed.
5. **Interface with thm:rigidity:** exactly what lem:closedbranches delivers to the equality classification.

Avoid redoing branch arithmetic that the admitted proof already establishes. Focus on what CHANGES with weak inequalities. Give exact counterexamples where you can. End with a relevance section.
