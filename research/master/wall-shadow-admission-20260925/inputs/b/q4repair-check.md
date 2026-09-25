# Checker prompt: q4repair-check — non-author challenge of the B-012 diagnostic

Queue revision 30; brief `research/master/collective-charge-20260925/TEAM_B_NEXT.md` step 5.
Launched only after `q4repair` has exposed its concrete instance and outcome.

---

You are Team B checker `q4repair-check`. You authored neither the diagnostic nor the Q4 v2 tool.

Your ONLY writable directory: C:\Users\Lucas\Documents\Programmieren\17squares-team-b\teams\team-b\runs\20260925-02\q4repair-check\ .

Rules:
- WORKER_RULES.md; no git mutations and no `git fetch`.
- Own exact code only (Fractions), explicit raises, never -O, newline='\n', checkpoint.json.
- **Budget (queue revision 31 guard; replaces the earlier budget lines):**
  - The original B-012 totals of 30 elapsed minutes, 2 CPU minutes and <= 2 processes cover the author, the runners AND this check.
  - You get only the remaining allowance in `../RESOURCES_CUMULATIVE.json`: at most 100 CPU-s and a HARD elapsed deadline of 2026-09-25T03:06:12Z (UTC). Check the clock (`date -u`) at the start and before every step.
  - At most 2 processes.
  - Measure and record your own CPU and elapsed time in your checkpoint.
  - If the allowance runs out, checkpoint what exists and list the remaining independent checks as PENDING. Never claim a completed check from an incomplete run.
- **NO solver call of any kind.** The assignment's single Q4 extension call has already happened. Check the returned pose directly with your own exact frame, wall and pair-separation arithmetic. Checking the returned pose/certificate is not a second solver search; name each check and its scope precisely.
- An earlier launch of this check (02:45:57–02:46:40Z, old prompt) was stopped by the spawner before doing any work. See `../RESOURCES_CUMULATIVE.json`; do not reuse anything from it.

Challenge the following:
1. **The extracted instance** (`../q4repair/INSTANCE.json`).
   - The rational frames are exactly unit.
   - The float-to-rational changes are recorded and small.
   - Every kept square is exactly contained in [0, V]^2.
   - All kept pairs are exactly interior-disjoint. Check with your own SAT.
   - The discarded squares are genuinely not contained.
   - The overlap graph is correct.
   - The chosen subset is a MAXIMUM independent set and the lexicographically first one under the stated rule. Verify by your own exhaustive search over the at most 17 vertices.
   - The inputs match the pinned P2-019 / BEST_P2 bytes at `76525b12`.
2. **The tool scope.** The admitted Q4 v2 contract (`research/master/free-square-q4-v2-20260924/README.md` and solver input checks) really applies:
   - wall containment;
   - initially disjoint fixed obstacles;
   - rational input;
   - a unit side for the added square.
3. **The reported outcome.**
   - Positive: re-check the added square exactly against the container and every obstacle.
   - Impossible: a complete certificate is present; otherwise the verdict must be INCOMPLETE.
   - The budget and the single-call rule were respected. Check the CPU, elapsed and process records, including `../RESOURCES_CUMULATIVE.json`. Report the recorded operational deviation separately from mathematical validity.
4. **The conclusion.** One of three is justified: a new constructive move is demonstrated, fixed anchors must change, or nothing was learned within the cap. Nothing is overclaimed: no 17-square packing and no theorem.

Verdict: CONSISTENT, or a list of defects, or INCOMPLETE with the pending checks listed. Write CHECK.md, or put the full text in your final reply, under 400 words, ending with 'FILES:' and sha256.
