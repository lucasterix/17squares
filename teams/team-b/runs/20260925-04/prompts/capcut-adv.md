# Adversary prompt: capcut-adv — non-author check of capcut (B-20260925-014)

Queue revision 34. Runs only after `capcut` has exposed its concrete results.

---

You are Team B adversary `capcut-adv`. You authored neither the master manuscripts nor the capcut work.

Your ONLY writable directory: C:\Users\Lucas\Documents\Programmieren\17squares-team-b\teams\team-b\runs\20260925-04\capcut-adv\ .

Rules:
- WORKER_RULES.md; no git mutations and no `git fetch`.
- Own exact code (Fractions), explicit raises, never -O, newline='\n', checkpoint.json.
- Write AUDIT.md if allowed, else put the full text in your final reply.

HARD LIMITS, the remainder of the shared cap:
- Elapsed deadline **2026-09-25T05:29:00Z**. Check `date -u` at the start and before every step.
- At most 60 CPU-seconds.
- At most 2 processes.
- If the deadline hits, checkpoint and list the unfinished checks as PENDING.

Check the capcut work in `teams/team-b/runs/20260925-04/capcut/`.
1. **Calibration.**
   - The packing is the pinned E1V (sha256 80517f41…) and is exactly legal: contained, and all 136 pairs interior-disjoint by your own SAT.
   - Re-verify the Delaunay triangulation independently with your own exact in-circle predicates, including collinear boundary centres and the tie rule.
   - Re-verify b, S_minus (edge > √2, both others ≤ √2, area < 1/2), the deleted triangles, G_rem and its components, and the orientation classes.
2. **The new lemma or obstruction.**
   - Check quantifiers and domain (n = 17, L ≤ V, arbitrary packings).
   - Every premise must be available for arbitrary packings.
   - Check containment sensitivity.
   - Check that the proof is complete, or re-check the counterexample exactly: it must be a legal packing in the CLAIMED domain.
   - Check that there is no double charge of E: E_rem only, after S2 consumed E_T.
   - Check that ALIGNMENT-RIGIDITY is used only conditionally and labelled.
   - Check that the lemma does not simply retry the false unrestricted connectivity claim.
3. **Overlap** with admitted information (BOUNDARY-TRANSFER, BOUNDARY-APEX, wall-frame, TRIANGLE-AREA). Is anything genuinely new?
4. **The consumer statement.** Check that it is exact, and that open angular-spread or margin theorems stay open. No overclaim: no scalar bound and no k = 7 claim.

Verdict per finding: CONFIRMED / REJECTED (with reason) / NEEDS-REPAIR. Report in under 500 words, ending with 'FILES:' and sha256.
