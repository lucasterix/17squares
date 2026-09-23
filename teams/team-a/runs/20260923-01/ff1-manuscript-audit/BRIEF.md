# Brief — ff1-manuscript-audit (FF1 and the manuscript's SC1/FF1 write-up)

STATUS says: "FF1: audited exclusion with at most three tilts above 1/64 rad
and all tilts <= 8.03 degrees. The later manuscript SC1/FF1 write-up still
needs its own final adversarial check." Do that check.

Objects (read-only): FF1 evidence `archive/packing17_proof_7pc6f5x7/responses/r3_20260922/family-F/F1_THEOREM.md`,
`certificate_F1_three_tilted.py`, `exact_kernel.py`, `regression_fc4_twoframe.py`;
old audit `archive/packing17_proof_7pc6f5x7/responses/r3_20260922/xaudit-family-F/REPORT.md` (+ its `.py`/`.out`); the
historical manuscript `archive/legacy_workspace/SOLUTION.tex`, sections
`sec:fivechain`, `sec:threetilted`, "Two squares are tilted by more than 1/64",
`sec:fifteen`, `sec:samecell`, `sec:complement` (lines ~708-1491); FC1 (five-chain
theorem, inherited-audited) as used by FF1; STATUS Corrections (esp. 8: safe
rounding; the repaired `sigma >= b_min` hypothesis for FF1).

Tasks (verdict per item; own derivations; own Fraction checker):
1. FF1 proof: re-derive the single-grid chord-budget argument with at most
   three tilts `> 1/64` and all tilts `<= 8.03 deg`; the repaired `sigma >= b_min`
   hypothesis; the certificate's rows and constants; safe rounding of 8.03.
   Replay the certificate with your own kernel.
2. Manuscript faithfulness: for every theorem in those sections, state whether
   the manuscript's statement and proof match the audited source (FF1 file,
   SAME_CELL.tex, TOKEN_STRUCTURE.tex), or overclaim, underclaim, or omit a
   hypothesis or a correction (Corrections 4-10 in STATUS). List exact line
   numbers and proposed replacement text. Put proposed edits in a file
   `PROPOSED_MANUSCRIPT_EDITS.md` in this directory; do not edit the manuscript.
3. `sec:complement`: is the stated complement (what remains open) exactly right
   given SC1, FF1, M1, FC1?
4. No TeX engine exists: check the LaTeX structurally (environments, labels,
   refs) with a script and say so.
