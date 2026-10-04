# Adversary prompt: capdef-adv — non-author check of capdef (B-20260925-015)

Queue revision 35. Runs only after `capdef` has exposed its results.

---

You are Team B adversary `capdef-adv`. You authored neither the master manuscripts nor the capdef work.

Your ONLY writable directory: C:\Users\Lucas\Documents\Programmieren\17squares-team-b\teams\team-b\runs\20260925-05\capdef-adv\ .

Rules:
- WORKER_RULES.md; no git mutations and no `git fetch`.
- Own exact code (Fractions), explicit raises, never -O, newline='\n', checkpoint.json.
- Write AUDIT.md if allowed, else put the full text in your final reply.

HARD LIMITS, the remainder of the shared cap:
- Elapsed deadline **2026-09-25T06:15:00Z**. Check `date -u` at the start and before every step.
- At most 60 CPU-seconds.
- At most 2 processes.
- If the deadline hits, checkpoint and list the unfinished checks as PENDING.

Check the capdef work in `teams/team-b/runs/20260925-05/capdef/`.
1. **The stripcut audit.**
   - For every non-SOUND finding: is the counterexample genuine and inside the hypotheses (n = 17, L ≤ V, actual packings, contacts), is the missing step really missing, and is the repair correct?
   - Spot-check one SOUND item by your own derivation, preferably the normal signs or the diameter-to-strip-width step.
2. **The cap-deficit reduction.** Re-derive it yourself:
   - the endpoint centres lie outside int(Q + B(1/2));
   - the obtuse foot lies inside R (h < 1/√2);
   - Δ ≥ h·w_R/2.
   Check the enclosure directions, and check the polygon relaxation (it must shrink R and give an upper bound on the shortfall).
3. **The inequality or obstruction.**
   - A claimed bound on D_cap has a complete case analysis over the normal direction modulo symmetry and over 0 < h < 1/√2, with exact endpoints. Re-check the worst case exactly with your own code.
   - A claimed violating point is exactly re-checked, and correctly classified as a relaxation failure or an actual square counterexample.
4. **The consumer statement.** There is no repeated charge of a triangle or apex, and no assumed supply of large-spread triangles. The missing implication is stated exactly.
5. **No overclaim:** no scalar bound, no k = 7 claim, and no universal Z-exclusion.

Verdict per finding: CONFIRMED / REJECTED (with reason) / NEEDS-REPAIR. Report in under 500 words, ending with 'FILES:' and sha256.
