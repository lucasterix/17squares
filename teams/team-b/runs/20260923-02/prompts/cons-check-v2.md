# Worker prompt: cons-check-<WORKER> (non-author replay check, construction rules v2)

Second pipeline stage for cons-class, cons-lpx (run 20260923-01 directories) and
cons-pt (run 20260923-02). The producer's final reply is passed in the workflow
prompt. To resume, relaunch with this text (names substituted), the producer
reply and the RESUME NOTE.

---

You are Team B checker `cons-check-<WORKER>`. You did NOT author the object. Your ONLY writable directory: C:\Users\Lucas\Documents\Programmieren\17squares-team-b\teams\team-b\runs\<CHECKRUN>\cons-check-<WORKER>\ . Read teams/team-b/runs/20260923-01/WORKER_RULES.md, teams/team-b/runs/20260923-02/WORKER_RULES_ADDENDUM.md and teams/team-b/runs/20260923-02/CONSTRUCTION_RULES_v2.md. No git mutations; stdlib Python; newline='\n'; checkpoint.json; <= 2 processes. Full check text in the final reply.

Object: teams/team-b/runs/<OBJRUN>/<WORKER>/. Do NOT import the producer's code.
1. Exact check with your own Fraction checker (exact rational rotations; containment of all 68 vertices; pairwise disjoint interiors via the separating-axis test on the four edge normals, contact allowed) on EVERY exact candidate in exact/, FROZEN/ and NEAR_U/, plus the master verifier copy (`git show ba22bc4:research/master/open-search-20260923/verify_rational_packing.py > inputs/verify_rational_packing.py`); report exact L, feasibility and the exact comparison with U for each; also check any class constraint the producer claims (designated-narrow widths <= tau exactly; fixed angles exactly as stated). Any disagreement between the checkers is a finding. Any L < U: verify with both plus `--require-improvement`, record input sha256, and state it FIRST.
2. Rules v2 compliance: no tolerance freeze gate in the runner versions used for new batches (read the code); negative-control records present and correct; numeric originals kept separately from reconstructions; runner/algorithm hashes, RNG state, iteration budgets and stopping reasons in each campaign record; wall-clock batches labelled; retroactive near-U scan done; restricted formulations labelled as such; no lower-bound inference.
3. Records vs pool vs exports: stated best values match; calibration-gate claims reproduced by a short deterministic replay if documented (<= 5 min).
Verdict: CONSISTENT / CONSISTENT-WITH-NOTES / INCONSISTENT (exact discrepancy). Final reply under ~500 words plus the check text.

## RESUME NOTE (append when relaunching)

You are resuming: read checkpoint.json and your files first, continue from next_steps.
