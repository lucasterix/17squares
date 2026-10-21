# Brief — verify-manuscript-repairs (non-author check of the SC1/FF1 manuscript repairs)

Object at `f505750`: `teams/team-a/runs/20260923-01/ff1-manuscript-audit/`
(`RESULT.md`, `PROPOSED_MANUSCRIPT_EDITS.md`, checkers) and the two
resolutions `resolve/ff1-manuscript-audit-f0/` (RESOLUTION.md or
RESOLUTION_SPAWNER.md, files) and `resolve/ff1-manuscript-audit-f1/`. Target
text: `archive/legacy_workspace/SOLUTION.tex` lines 708-1491 (read-only).
Master will use the approved edits when integrating the manuscript, so each
must be correct.

For EACH proposed edit (M1, M2, ... as numbered there):
1. Is the defect real? For "false sentence" items, re-construct the exact
   counter-configuration with your own Fraction code. For "overclaim" items,
   state exactly what was proved. For "proof gap" items, locate the gap.
2. Is the replacement text correct and sufficient? Re-derive every
   replacement proof (M6, M9 and any other), and check quantifiers,
   conventions (closed squares, open chords, generic phases) and safe
   rounding.
3. Does it match the audited sources (TOKEN_STRUCTURE.tex, SAME_CELL.tex,
   F1_THEOREM.md, STATUS Corrections 4-10)?
Output `APPROVED_EDITS.md` (or `.txt` if refused), one row per edit:
APPROVE / APPROVE-WITH-CHANGE (give the exact text) / REJECT (with an exact
reason). Do not edit the manuscript.
