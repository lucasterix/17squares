# q4repair-check (object 781fb222, prompt f6d6d4bf)

**Verdict: CONSISTENT.** No mathematical defect. No solver call. Own exact Fraction code: `qcheck_v1.py` → `check_result.json`.

## 1. Instance
- **Pinned bytes.** BEST_P2 and P2-019 read via `git show 76525b12`; both sha256 values match. Same state; it is a failure.
- **Frames.** Centres are the exact decimals, unchanged. All 17 frames follow the t-formula and are exactly unit. Four t values. Rounding reproduced (float probe). Angle change at most 5.2e-10 rad, within the stated 9.443e-10.
- **Rotation convention (float probe).** +θ reproduces the record's residual_pair −0.07736 for the worst pair (5,14); −θ does not.
- **Containment (exact).** 1, 2, 9 and 14 exceed the walls by 0.055, 0.0021, 1.6e-4 and 0.056. The 13 kept squares clear by at least 0.0077.
- **Overlap graph (own SAT).** Only edge {0,10}. Minimum separation of the non-edges: 1.49e-5.
- **Maximum independent set (exhaustive).** α = 12 with exactly 2 maximum sets. The chosen set is the lexicographically first; it drops 10.

## 2. Tool scope
- **Hashes.** Q4 v2 file hashes at 0f87e23 match; the pinned copies are identical. claims.json admits exact rational strings with genuine frames.
- **Input.** Rational strings. L = 11689/2500 = job.L + 10⁻⁶. Moving side 1, no centre box. The obstacles equal the chosen record squares exactly.
- **Obstacles.** Contained and pairwise disjoint, with no contacts. The solver does not check them; they hold.

## 3. Outcome
- **Witness recheck: PASS.** The witness square has centre (1/2, 10439/2500) and cos 1, sin 0. It lies exactly in the top-left corner and is interior-disjoint from all 12 obstacles, with minimum separation 0.1269 and no contacts. This gives 13 exact squares.
- **Single call.** One call, consistent in every record. The author checks spawn only `git show`. The make_rows wrapper passes rows through unchanged.
- **Operational deviations (not validity issues):**
  - This check's launch 1 used the old prompt and did no work.
  - The spawner transcribed REPORT.md.
  - Some author CPU went unmetered; a conservative 5 s is recorded.
  - The solver ran as an instrumented import rather than the CLI. Immaterial for an exactly rechecked positive.

## 4. Conclusion
The claimed option is "constructive move, weakest form". It is justified only as a trivial 13-of-17 re-dock. The report says so itself: no s_17 information, packing or theorem. Nothing is overclaimed.

**Budget.** About 3 CPU-s (conservative; the script took 0.05 s). Elapsed 02:47:39–02:52Z. At most 2 processes.

FILES: sha256 in the final reply.
