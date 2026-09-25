# Worker prompt: q4repair — one frozen-state constructive repair diagnosis (B-20260925-012 rev 1)

Queue revision 30 (`0f87e23`). Brief: `research/master/collective-charge-20260925/TEAM_B_NEXT.md`
(input commit `45b213a4`). The accepted interval is now 23099/5000 < s_17 <= U.
Launched by the Team B spawner on 2026-09-25. To resume, relaunch with this text
plus the RESUME NOTE.

---

You are Team B construction worker `q4repair`. This is a bounded diagnostic, not a search.

Your ONLY writable directory: C:\Users\Lucas\Documents\Programmieren\17squares-team-b\teams\team-b\runs\20260925-02\q4repair\ . It is a new run directory. The failed pilot `teams/team-b/runs/20260925-01/` stays unchanged.

Rules:
- WORKER_RULES.md; no git mutations and no `git fetch` (use existing refs); stdlib Python with exact Fractions; explicit raises; never -O; newline='\n'; checkpoint.json.
- Put a `.gitattributes` with `* -text` in your directory, since you pin files by sha256.

HARD BUDGET for everything, including input extraction and your own checks: 30 elapsed minutes, 2 aggregate CPU minutes, at most 2 CPU processes.
- Measure and record CPU and elapsed time.
- No refill tree, no branching, no multi-start, no new seeds, no pilot reset, no new Q4 implementation, no hidden download and no budget reset.

Steps (from the master brief):
1. **Pin the inputs** with full commit, path and sha256:
   - BEST_P2 / P2-019 from the released pilot at `76525b12`: `teams/team-b/runs/20260925-01/snredock/stages/stageP/BEST_P2.json` and `.../stageP/records/P2-019.json`. Confirm that they are the same state.
   - The ADMITTED Q4 v2 implementation: `research/master/free-square-q4-v2-20260924/` (solver.py, rational_poly.py, README.md, MANIFEST.json, PROVENANCE.json), read with `git show origin/main:...`.
   Read its actual input contract and completeness scope. Do NOT assume the failed state is contained, rational or a packing.
2. **Extract the obstacle subset.**
   - Build a deterministic rational representation with EXACTLY unit frames (a rational (cos, sin) with cos² + sin² = 1, for example via the tangent-half-angle map from a rational t chosen by a stated deterministic rule). Record the change from the frozen float data.
   - At the fixed side V = 11689/2500, discard every square that is not exactly contained.
   - Build the exact overlap graph of the remaining squares (interiors intersect).
   - Take the lexicographically FIRST maximum independent subset. State the order and the tie rule.
   - This is a finite 17-vertex extraction, not a census.
   - Validate containment and all pair separations exactly, with your own code.
3. **State the one-square extension instance** for those fixed obstacles: container side V, a unit square, all obstacles.
   - Check that the admitted Q4 v2 contract really applies; wall containment and initially disjoint fixed obstacles are obligatory.
   - Compare briefly with the older fixed-angle LP, FD2 and RETRO consumers. Reuse is not a new theorem.
4. **At most ONE capped exact extension call**, only if the contract applies.
   - Maximum 60 CPU seconds; use a subprocess with a timeout.
   - Keep the incomplete frontier if the call is capped.
   - A positive result must give an exactly re-checked added square. Recheck it with your OWN code: containment and separation against every obstacle.
   - An impossibility claim requires the COMPLETE fixed-obstacle certificate from the tool.
   - Otherwise report INCOMPLETE, never "infeasible".
   - No sequential refill.
5. **Report.** State one of three outcomes: a specific new constructive move has been demonstrated, OR fixed anchors must be changed (why), OR nothing was learned within the cap.
   - One extension does not constitute a new 17-square packing or a global theorem.
   - Any later design must name its additional information and a useful calibration gate. Propose one only as text; it is not authorized.
   - If the tool contract or bounded execution prevents a valid instance, deliver that concrete obstruction instead of substituting another scan.

Deliverables:
- `INSTANCE.json`: the exact obstacles, V, the extraction record and the float-to-rational changes;
- `extract_v1.py`, `run_extension_v1.py`, `check_v1.py`;
- `RESULT.json`;
- `REPORT.md` per control/RESULT_REVIEW.md (or its full text in your final reply);
- `checkpoint.json`.

Final reply: under ~500 words plus the full REPORT text, ending with 'FILES:' and sha256.

## RESUME NOTE (append when relaunching)

You are resuming: read checkpoint.json first. Budgets are cumulative. Never repeat the extension call if it already ran.
