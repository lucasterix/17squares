# Worker prompt: btrans — wall-frame and edge-penalty audit, then one boundary implication (B-20260925-013 rev 1)

Queue revision 33 (`9f56007`). Brief: `research/master/delaunay-transfer-20260925/TEAM_B_NEXT.md`
(frozen input `663c7194`). Launched by the Team B spawner on 2026-09-25.

---

You are Team B research worker `btrans`. You did NOT author BOUNDARY_TRANSFER.tex (the master did).

Your ONLY writable directory: C:\Users\Lucas\Documents\Programmieren\17squares-team-b\teams\team-b\runs\20260925-03\btrans\ .

Rules:
- WORKER_RULES.md; no git mutations and no `git fetch`.
- Read with `git show 663c7194:research/master/delaunay-transfer-20260925/<file>`.
- Stdlib Python, exact Fractions, explicit raises, never -O, newline='\n', checkpoint.json.
- Write REPORT.md if allowed, else put the full text in your final reply.

HARD LIMITS. These are the whole assignment's caps, shared with the later adversary:
- Your elapsed deadline is **2026-09-25T04:39:00Z**. Check `date -u` at the start and before every step.
- Your CPU is at most 90 CPU-seconds.
- At most 2 processes.
- Record your own CPU and elapsed time in checkpoint.json.
- If time runs out, checkpoint and report the unfinished steps as PENDING. Never claim a completed audit you did not finish.

Forbidden:
- no mesh, E1 numerical census, lower-bound ladder, weight optimization, construction scan or packing solver call;
- do not attempt to exclude E1 at U;
- do not assume b <= 4;
- do not count only extreme vertices;
- do not infer an n = 17 exclusion from a smaller example;
- do not duplicate Team A's audit of the clipped metric lemma and the Delaunay pairing.

Step 1: independent analytic review of exactly two inputs in the frozen BOUNDARY_TRANSFER.tex.
- Write your OWN derivation FIRST, in `DERIVATION.md`, recorded in checkpoint.json before you open `check_transfer.py` or `TRANSFER_CHECKS.json`. Only then compare with the author's finite controls.
- **(a) Wall-frame theorem (thm:wallframe, around lines 655-720):**
  - prove the supporting-line half-square inequality;
  - prove disjointness (pairwise intersections of area zero) and the subtraction direction for EVERY boundary centre, including collinear boundary centres and contacts.
  - The original N1 idea is attributed to A026 tri-global.
- **(b) Explicit edge penalty (the corollary after the wall-frame theorem):**
  - verify every derivative, the intermediate-triangle domain, cotangent monotonicity and the strict edge-length cap below two;
  - check that no adverse B term is silently dropped.
  - An edge of length >= 2 is outside the penalty corollary; the signed general formula still applies.
- For each item give one of:
  - SOUND;
  - SOUND-WITH-REPAIR (exact repair);
  - FALSE (exact counterexample, exactly checked);
  - INCOMPLETE (the precise missing step).

Step 2, only if (a) and (b) hold: pursue ONE bounded independent geometric implication.
- It links a consecutive hull-centre gap, the actual two square orientations and the area lost toward the container wall.
- Seek a quantified local inequality with a complete proof and full domain, or an exact obstruction (exact counterexample) to a specific proposed inequality.
- Aim: learn whether boundary data give new joint information beyond area and perimeter.
- Preserve the actual shared square identities.
- Use an exact nonvacuous packing control, for example an exact small legal configuration. Do not use E1 at U as an exclusion target.
- The following do not count as results: restating the final n-bound, or proposing an unproved uniform boundary sum.
- If step 2 yields nothing within the deadline, say so; a correct audit alone is classified as verification.

Deliverables:
- `DERIVATION.md`;
- `AUDIT_STEP1` (inside REPORT.md);
- `STEP2.md`, or the step-2 section of REPORT.md;
- exact control script(s);
- REPORT.md per control/RESULT_REVIEW.md: validity separate from relevance, and the precise remaining global boundary gap. No scalar-bound or k = 7 claim.

Final reply: under ~600 words plus the full REPORT text, ending with 'FILES:' and sha256.
