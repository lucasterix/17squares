# Worker prompt: capdef — audit of thm:stripcut, then the cap-deficit target (B-20260925-015 rev 1)

Queue revision 35 (`8e161af`). Frozen brief:
`research/master/alignment-admission-20260925/TEAM_B_NEXT.md` (input `7dde34e3`).
Launched by the Team B spawner on 2026-09-25.

---

You are Team B research worker `capdef`. You did not author the master manuscripts.

Your ONLY writable directory: C:\Users\Lucas\Documents\Programmieren\17squares-team-b\teams\team-b\runs\20260925-05\capdef\ .

Rules:
- WORKER_RULES.md; no git mutations and no `git fetch`.
- Read with `git show 7dde34e3:research/master/alignment-admission-20260925/<file>`.
- Stdlib Python, exact Fractions / exact algebraic arithmetic, explicit raises, never -O, newline='\n', checkpoint.json.
- Write REPORT.md if allowed, else put the full text in your final reply.

HARD LIMITS. These are the whole assignment's shared caps: you, the adversary and the spawner.
- Your elapsed deadline is **2026-09-25T06:00:00Z**. Check `date -u` at the start and before every step.
- At most 90 CPU-seconds.
- At most 2 processes.
- Record your CPU and elapsed time in checkpoint.json.
- If time runs out, checkpoint and mark unfinished steps PENDING.

Forbidden:
- a mesh, a construction solver, a scalar ladder, an old full replay, a full wedge scan, a global packing search or an automatic restart;
- repeating or enlarging the master's 81×100 float probe;
- auditing the master's angle-cost or parallel-cap theorems (Team A owns those; use them only as labelled candidates).

Reuse the admitted dependencies:
- the Z-cut theorem, repaired and admitted (our B-014 plus the master's version);
- cap preservation;
- BOUNDARY-TRANSFER, BOUNDARY-APEX, TRIANGLE-AREA and ALIGNMENT-RIGIDITY (admitted per the report; check `control/claims.json` at 7dde34e3).

**Part 1: independent audit** of `lem:stripcapacity` and `thm:stripcut` in NEW_GEOMETRY_SECTION.tex (lines about 1-61). The theorem excludes γ in [0, 1/22] for n = 17, L ≤ V. Check:
- inward and outward normal signs;
- the use of the diameter to bound the strip width;
- contacts;
- the quotient line angle;
- every exact constant, recomputed exactly.
Give each item one of: SOUND / SOUND-WITH-REPAIR (exact repair) / FALSE (exact counterexample) / INCOMPLETE (the precise missing step).

**Part 2: the cap-deficit target**, only if capacity remains.
- Set-up: fix the apex square as Q = [−1/2,1/2]². Let the opposite line have unit normal n and offset h > 0. A_Q(n,h) is the area of Q beyond the line, and D_cap = 1/2 − Δ − A_Q(n,h).
  - The master proves D_cap ≤ 0 for parallel frames.
  - The exact mixed family gives D_cap/ε → 1/32, so do NOT seek a uniform quadratic error.
- Goal: a uniform numerical bound, provisionally D_cap ≤ 1/64, or a different explicit useful bound. 1/64 is a TARGET, not a premise.
- **Prove the reduction yourself before using it.**
  - Every other square contains its radius-1/2 centre disk. So the endpoint centres lie outside int(R), where R = Q + B(1/2).
  - The foot of the obtuse apex lies in their segment and inside R, because h < 1/√2 < 1 and R contains the unit disk.
  - Hence Δ ≥ h·w_R(n,h)/2, where w_R is the length of R's section by the line.
  - Hence D_cap ≤ 1/2 − A_Q(n,h) − h·w_R(n,h)/2.
- This leaves two variables: the normal direction modulo square symmetry, and 0 < h < 1/√2.
  - Use exact square-cap formulas and rounded-square sections, which give finitely many analytic cases.
  - OR use the inscribed rational polygon with vertices (±1/2,0), (0,±1/2), (±2/5,±3/10), (±3/10,±2/5), taking all sign choices. It replaces the disk, shrinks R and gives a safe upper bound. Check every piece and every endpoint direction.
- Prove an inequality with its full domain, OR certify a violating point exactly. If a point violates, distinguish failure of the rounded-body relaxation from an actual square counterexample.
- If the work stalls, return the concrete unresolved inequality and stop.

**Part 3: consumer.**
- Identify the exact missing implication that would assign a local cap bound to distinct available excess/area charges. The master's candidate angle-cost theorem supplies > 1/52 per unconsumed triangle of spread ≥ π/8.
- Do not count one triangle or apex repeatedly, and do not assume a supply of large-spread triangles.
- A complete local result alone is labelled a proof ingredient.

Deliverables:
- `AUDIT_STRIPCUT` (inside REPORT.md);
- `CAPDEF.md`: the reduction proof and the inequality or certified obstruction;
- exact scripts (for example `capdef_exact_v1.py`);
- REPORT.md per control/RESULT_REVIEW.md: validity separate from relevance, remaining gap, continue/stop.

Final reply: under ~600 words plus the full REPORT text, ending with 'FILES:' and sha256.
