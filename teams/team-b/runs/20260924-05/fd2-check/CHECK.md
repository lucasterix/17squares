# CHECK — fd2-check (non-author exact replay)

Provenance: transcribed by the Team B spawner from the final reply of `fd2-check` (relaunch workflow `wf_825ee237-9f2` (queue revisions 13-16, 2026-09-24)); report `.md` writes are blocked for subagents.

**fd2-check verdict (checker, not the author; run 20260924-05; object `teams/team-b/runs/20260924-05/fd2/`, not committed, base ab8daa0)**

Overall, fd2's claims hold. The only witness it claims is the FD_6 control, and my own exact checker (Fractions only, no producer code imported) confirms it. There is no FD_2 witness, and fd2 says so correctly. Three problems, none of which changes the result: one undisclosed budget deviation and some wording to fix.

1. **FD_6 control export (`ctrl_fd6_e1v0_exact.json`): CONFIRMED.** It is an exact FD_6(21/20) witness.
   - L = V exactly; 10 axis-parallel squares (width 1) and 6 free squares; every square lies inside [0,V]².
   - The smallest separating-axis gap is 1.4946e-5 > 0. The disk is inside, with 1.5616 to the nearest wall.
   - The smallest squared disk-to-square distance, 9858811603997772734977/31250000000000000000000 (about 0.31548), is at least 1/4 and equals the producer's value exactly.
   - As an FD_5 candidate it fails only because 10 squares are narrow and 11 are needed.
2. **E1V control: CONFIRMED.** The pinned `e1v.json` has the same sha256 as the file at 833d690.
   - E1V is an exact 17-square packing at L = V: 7 tilted squares (smallest width 1.399128) and 10 axis-parallel ones.
   - All 21 (tilted square, w) combinations pass as FD_6 witnesses and fail as FD_5 witnesses only on the narrow count.
3. **Near-miss exports: all 5 CONFIRMED.**
   - Each is an exact valid configuration at L = V with its free disk exactly certified at r_x < 1/2 (smallest gaps 1.58e-7 to 2.08e-7).
   - All 14 designated narrow squares have width ≤ w, and an independent tan(θ/2) bound gives the same answer. Largest narrow width: 1.02955 at w = 21/20, 1.0000508 at w = 127/125.
   - Hashes, r_x values, tilts, seeds and roles match the manifest and the source runs. None is an FD_2 witness.
4. **Null reporting: CONFIRMED.**
   - fd2 reports each null in the form "not found in 328 starts / 8.18e7 (8.20e7) iterations".
   - I read all 1640 run records myself. Each family has exactly the number of starts fixed in `gate.json`.
   - The only runs reaching radius ≥ 1/2 are the 32 E1V-seeded m = 6 runs, and every "hit" flag matches its radius.
   - Every other best radius is below the cross value (V−4)/√2. The total is 402,625,017 iterations, within the 4.1e8 cap.
5. **Budget fixed before running: supported, with one undisclosed deviation.**
   - `gate.json` was last modified before the campaign script, the search code and every log, and the code defaults match it. File times are the only evidence, because the directory is not committed.
   - **Deviation:** the gate says "at most 250,000" iterations per run, but the code checks the cap only between steps. 1576 of 1640 runs went over (maximum 255,041, 2.0% over). The reply calls this a "soft cap", but the report's list of deviations leaves it out. It does not weaken the null.
6. **m = 0 and m = 1 controls: CONFIRMED null** (0 hits; best 0.4777213055 and 0.4777212140). Because the blind m = 6 calibration failed, these nulls only show the search gives no false positives; they do not show it can find a witness.
7. **Determinism: CONFIRMED.** I re-ran 9 starts with the producer's search code and all 9 records came out byte-identical. They include the first runs of three campaigns, one start from the m = 6 families that were deleted and rerun, and one start that never reached a feasible configuration.
8. **Other controls: CONFIRMED** with my own constructions: the GDEF-ENDPOINT-01 boundary case, the three earlier H16W witnesses, and the 1e-9 mutation tests.

**Wording to correct:**
- "No start in any campaign exceeded [the cross value]" must exclude the E1V-seeded m = 6 runs, which reach 0.588.
- At w = 127/125 the gap to the cross value is 4.01e-7, not "within 4e-7".
- "Axis-parallel" free squares are tilted by about 1e-5°, not exactly 0.

**Not re-checked:** Team A's minimum gaps on the five 16-square packings. The continuation-in-L values (4.70711, 4.72024) were only read, not recomputed.

---

# CHECK — fd2-check (non-author exact replay of fd2, B-20260924-008 rev 2, P4)

- **Checker:** fd2-check (non-author). Checkout codex/team-b at ab8daa0. The object directory `teams/team-b/runs/20260924-05/fd2/` is not committed, so its files are identified by sha256.
  - Producer hashes check out: `fd_search.js` b2ee2053…0a87, `fd_exact.py` 17c9dec1…dfc4, `fd_rationalise.py` 6d81f9fc…c9c9.
  - Input hashes match the git copies: e1v.json at 833d690 and the five pack16 files at f70406c.
- **Status:** check complete. There is no mathematical claim to promote; this checks the gate's execution and its exact exports.

## Method

- My own exact checker, `fd2-check/fdc_exact.py` (sha256 f6e4b60f…8f85). Fractions only, explicit exceptions, no producer imports.
  - **Rotations:** c = (1−t²)/(1+t²), s = 2t/(1+t²). For cos/sin inputs, c² + s² = 1 is checked exactly.
  - **Containment:** all four vertices of each square lie in [0,L]².
  - **Disjoint interiors:** a separating-axis test on the four unit edge normals, requiring gap ≥ 0 on some axis. This is sound because a weakly separating line gives disjoint interiors. It is also complete for convex polygons, which is what the mutation rejections rely on.
  - **Disk vs square:** squared distance from the disk centre to each closed square, computed in the square's own frame, must be ≥ r². **Disk inside:** p ∈ [r, L−r]². Disk-disk: |p−q|² ≥ (r₁+r₂)².
  - **FD_m(w) witness:** 16 squares, 1 disk, r ≥ 1/2, L ≤ V, and #{|c|+|s| ≤ w} ≥ 16−m.
  - **Independent narrowness test:** |t| ≤ t_w = (1 − √(2−w²))/(1+w), decided without square roots. It must agree with the width test for every designated narrow square.
- `fdc_controls.py` (681eeee0…0a934): exact controls, log `fdc_controls.log`, ends with "FD2-CHECK CONTROLS PASS".
- `fdc_campaign.py` (d3748e5c…8c44) and `fdc_provenance.py` (a9f70c16…0b72): float, discovery level only. Logs `fdc_campaign.log` and `fdc_provenance.log`.
- `replay/`: 9 starts re-run with the producer's `fd_search.js`; comparison in `replay/replay_compare.txt`.

## Results

**A. FD_6 control export `ctrl_fd6_e1v0_exact.json` (manifest sha256 4353e6ea…, raw-byte match): VALID FD_6(21/20) witness.**
- L = V exactly. 10 squares have t = 0 (width 1); 6 are free (50.195° ×5, 36.62°).
- Smallest gap 1.4946e-5. Smallest squared disk distance 9858811603997772734977/31250000000000000000000 (about 0.315482), equal to the producer's value exactly. Smallest wall distance 1.5616.
- As an FD_5 candidate it is rejected, and the only reason is "narrow count 10 < 11".

**B. E1V (`inputs/e1v.json`):**
- It is an exact 17-square packing in [0,V]², smallest gap 1.495e-5.
- It has 7 tilted squares, all wider than 5479/5000 (smallest width 1.399128), and 10 axis-parallel ones.
- For each tilted square, removing it and putting a radius-1/2 disk at its centre gives an FD_6 witness at w = 21/20, 127/125 and 5479/5000 (21 of 21). Each of these fails FD_5 only on the narrow count 10 < 11.

**C. Near-miss exports: all valid exact configurations at L = V, none an FD_2 witness.**

| file | r_x | smallest gap | smallest d² − r_x² | largest designated narrow width |
|---|---|---|---|---|
| nm_m2a_wA24 (21/20) | 95543663/200000000 | 2.05e-7 | 2.25e-6 | 1.0000119 |
| nm_m2a_grid24 (21/20) | 19108767/40000000 | 1.97e-7 | 8.4e-8 | 1.0268323 |
| nm_m2a_grid21 (21/20) | 463855609/1e9 | 2.00e-7 | 1.88e-6 | 1.0295511 |
| nm_m2b_wA10 (127/125) | 477720689/1e9 | 1.58e-7 | 3.2e-8 | 1.0000010 |
| nm_m2b_grid20 (127/125) | 463850353/1e9 | 2.08e-7 | 1.84e-6 | 1.0000508 |

- Every file has exactly 14 designated narrow squares, all with width ≤ w, and the tan bound agrees. r_x < 1/2 in every file.
- Raw-byte sha256, r_x, free-square tilts, seeds and roles match `exact/MANIFEST.json` and the source run records.
- The exact coordinates are within 8.7e-7 of the float records. r_best − r_x is 2.5e-7 or 2.95e-6.
- The "axis-parallel" free squares in wA24 and wA10 have |t| ≤ 6e-8, which is about 1e-5°, not exactly 0.

**D. Run records (floats):**
- For all five campaigns, each family's start indices are exactly 0..N−1, with N as fixed in the gate (40/32/32/32/48/32/32/32/48).
- Starts reaching a feasible configuration at L = V: C-m0 327, C-m1 322, C-m2a 306, C-m2b 309, C-m6 306 (274 blind + 32 E1V-seeded).
- Runs with radius ≥ 1/2: only C-m6 e1v, 32 of 32, radius 0.5000 to 0.5880. No hit flag disagrees with its radius.
- At every exported disk centre, the float clearance equals the reported best radius, so no hit was missed.
- Largest best radius: C-m0 0.4777213055, C-m1 0.4777212140, C-m2a 0.4777212653, C-m2b 0.4777209400, C-m6 blind 0.4777211370. All are below the cross value 0.4777213414, by 3.6e-8 to 4.01e-7.
- Largest float residuals: containment 9.8e-12, overlap 9.5e-12. No designated narrow square is wider than w.
- Iterations: 82,346,668 / 82,061,587 / 81,845,649 / 81,967,584 / 74,403,529, total 402,625,017 (≤ 4.1e8).
- Per-start maximum: 255,041. Starts above 250,000: 328 / 325 / 314 / 321 / 288, 1576 of 1640 in total.
- Best radius with both free squares tilted ≥ 5° from the axes: 0.46385856 (C-m2a grid 21) and 0.46385330 (C-m2b grid 20).
- Continuation-in-L files read (not recomputed): L = 4.70711 from the best configurations, 4.72024 from the tilted ones.

**E. Determinism:** these 9 starts reproduce byte-identically: C-m0 pack16 0, C-m1 pack16 0, C-m6 pack16 0, C-m6 wB 5, C-m6 e1v 0, C-m2a wA 24, C-m2a grid 21, C-m2a diag 11 (no feasible start) and C-m2b wA 10. The producer's own replay commands also reproduce: "FD2 EXACT CONTROLS PASS" and the six verdict lines.

**F. GDEF-ENDPOINT-01 (own construction):**
- With t = 1/100: c = 9999/10001, s = 200/10001. Then ell/2 = (c+s)/2 − sc = 98000599/200040002, and v − (c−s)/2 = s(1−c) > 0.
- The chord is exactly 1 at offset ell/2. It equals 1/c for |offset| ≤ (c−s)/2, is > 1 just inside ell/2 and < 1 just outside it (tested on both sides, ±1e-9 and ±1e-4).
- This supports the corrected wording for t > 0: chord ≥ 1 iff |v| ≤ ell/2, chord > 1 iff strict. It follows from the piecewise formula chord = ((c+s)/2 − |v|)/(sc) on [(c−s)/2, (c+s)/2], together with ell/2 > (c−s)/2 whenever c < 1.
- The tilted square in a window of width exactly 1 is accepted with gaps exactly 0. It is rejected after narrowing the window by 1e-9 or lowering the square by 1e-9, and accepted after raising it by 1e-9.

**G. Other exact controls:**
- H16W witnesses A and B (15 squares + 2 disks, L = 467/100) and C (14 squares + 3 disks, L = 23/5) are valid configurations. My checker rejects each as an FD_m candidate for m = 0..6 on the body count.
- Mutations are all rejected: L = V + 1e-9, a square pushed 1e-9 past exact contact (exact contact itself accepted), a disk moved 1e-9 into an edge and into a corner (exact tangency accepted), and a rational t just above t_w (width − w ≈ 2e-12 and 3e-12).

## Findings

1. There are no mathematical errors. Every exact object is what fd2 says it is.
2. **Deviation that fd2's report does not list:** the gate's per-start limit ("at most 250000") was enforced only between steps. 1576 of 1640 starts exceeded it, by up to 2.0%. The report's list of deviations should include this. It only adds search effort, so it does not change the null. The aggregate cap was respected.
3. **Evidence that the budget was fixed first:** based on file times only (gate.json 18:41:24, before run_campaign.sh 18:52, fd_search.js 18:55 and all logs), plus the start counts and code defaults matching the gate. It is not proven, because the directory is not committed.
4. **Wording:** the three items listed in the verdict above.
5. **Agreement with the producer on search power:** the blind m = 6 calibration fails (the searches do not find the E1V mechanism, even though an exact FD_6 witness exists), so the m = 0, 1 and 2 nulls are weak. They show no false positives, not that the search can find a witness. FD_2(21/20) and FD_2(127/125) remain completely open.
6. **Not re-checked:** Team A's pack16 minimum gaps, and the continuation-in-L values beyond reading them.

## Replay

Run from the repository root:
```
python -B teams/team-b/runs/20260924-05/fd2-check/fdc_exact.py check teams/team-b/runs/20260924-05/fd2/exact/<name>_exact.json
python -B teams/team-b/runs/20260924-05/fd2-check/fdc_controls.py      # -> FD2-CHECK CONTROLS PASS
python -B teams/team-b/runs/20260924-05/fd2-check/fdc_campaign.py      # floats, discovery level
python -B teams/team-b/runs/20260924-05/fd2-check/fdc_provenance.py    # floats, discovery level
cd teams/team-b/runs/20260924-05/fd2/discovery && node fd_search.js <cid> <m> <w> <fam> <i> <i+1> ../../fd2-check/replay/<cid>_<fam>_<i>.jsonl
```

Files are in C:\Users\Lucas\Documents\Programmieren\17squares-team-b\teams\team-b\runs\20260924-05\fd2-check\:
- fdc_exact.py
- fdc_controls.py
- fdc_campaign.py
- fdc_provenance.py
- fdc_controls.log
- fdc_campaign.log
- fdc_provenance.log
- replay\ (9 replayed runs, replay_compare.txt, replay.log)
- checkpoint.json
