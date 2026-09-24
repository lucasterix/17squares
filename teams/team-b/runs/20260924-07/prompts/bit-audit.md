# Worker prompt: bit-audit — complete non-author audit of BIT_COMPLEXITY.tex (B-20260924-010 rev 5, lower priority)

Queue revision 22 (`7779d0f`); brief
`research/master/watchdog-review-20260924-06/TEAM_B_NEXT.md`. This is a bounded
proof task with lower priority than new geometry. Launched by the Team B spawner
on 2026-09-24. To resume, relaunch with this text plus the RESUME NOTE.

---

You are Team B auditor `bit-audit`. You did NOT author the object (the master did).

Your ONLY writable directory: C:\Users\Lucas\Documents\Programmieren\17squares-team-b\teams\team-b\runs\20260924-07\bit-audit\ .

Rules:
- Read teams/team-b/runs/20260923-01/WORKER_RULES.md.
- No git mutations.
- Stdlib Python with exact arithmetic, explicit raises, never -O, newline='\n', checkpoint.json.
- Hard limit: 3 hours of wall time and 20 CPU-min in total.
- Write AUDIT.md if allowed, else put the full text in your final reply.

Object: `git show origin/main:research/master/quartic-complexity-20260924/BIT_COMPLEXITY.tex` (with ERRATUM.md, REPORT.md). Record the sha256 of what you read; the earlier partial read had `493b301e…`. If the file changed, audit the current version and name the difference.

Context:
- The earlier Team B partial read is `teams/team-b/runs/20260924-06/rotarc-audit-check/ADDENDUM_ITEM7_v2.md`, commit `ca2dd00`.
- It checked the written steps S1–S11 of lines 31–118. It did NOT check:
  - the reduction hypothesis as geometry, i.e. that the one-square algorithm of ROTATION_ARCS Thm 8 / the admitted Q4 implementation really reduces to the stated polynomial queries with O(B)-bit coefficients;
  - the standard textbook facts it cites (root separation bounds, Sturm/Sturm–Habicht or subresultant bit costs, the costs of comparing algebraic numbers of bounded degree).
- Preserve its wording points W1 (the literal "a gcd decides whether the value is zero" is wrong; exact counterexample r = (4q−1)(4q−3), p = 4q−3, α = 1/4) and W2 (the constant C also depends on the constant in O(B)). Do not re-derive them as new findings.
- The partial read stays separate; this audit completes it.

Task: complete the audit.
1. The reduction hypothesis.
   - Check every coefficient bit-size claim from the input bit size B, through the event polynomials (FF/RR/FR, degree <= 4), the sector endpoints and the centre formulas (denominators D, Δ).
   - Is O(B) per coefficient independent of m?
2. Every cited standard fact: the exact statement, with a precise primary reference (author, title, theorem number). Check that its hypotheses (degree, square-freeness, integrality after clearing denominators) are met where it is used.
3. The counts: O((m+1)^5) sign queries and O((m+1)^4 log(m+2)) root-order comparisons. These are consistent with the admitted erratum; do not redo them beyond a consistency check.
4. The final polynomial bit-time statement: its quantifiers and exactly what it claims. It is a theoretical bound, not a practical speed claim.

For each item give one of:
- SOUND;
- SOUND-WITH-REPAIR (exact repair);
- FALSE (exact counterexample);
- INCOMPLETE (the precise missing step).
Every objection needs a proof, repair or exact counterexample.

Report per control/RESULT_REVIEW.md. Final reply: under ~500 words plus the full audit text, ending with 'FILES:' and sha256.

## RESUME NOTE (append when relaunching)

You are resuming: read checkpoint.json first.
