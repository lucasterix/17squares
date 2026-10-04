# fd2 — versioned errata v2 (B-20260924-008 rev 5)

Added by the Team B spawner on 2026-09-24 per queue revision 17 ("record the
reported per-start cap overshoot and finite wording corrections"), without a new
worker and without any new computation. REPORT.md, gate.json, result.json and all
code/logs committed at `f5856638` stay byte-identical as evidence; this file
supersedes the sentences quoted below. Source of every item: the non-author check
`../fd2-check/CHECK.md` (verdict items 5 and "Wording to correct").

## E1 — undisclosed per-start budget overshoot (deviation, added to the list at REPORT.md line 76)

`gate.json` fixed "at most 250,000" iterations per start. `fd_search.js` tests the
cap only between optimisation steps, so a start can finish its current step past
the cap. 1576 of 1640 starts exceeded 250,000 iterations; the maximum was 255,041
(2.0% over). Per campaign: 328 / 325 / 314 / 321 / 288 starts above the cap. The
aggregate cap (4.1e8) was respected: 402,625,017 iterations in total.
Effect: only extra search effort; the null is not weakened, and it remains a weak
null (the unseeded FD_6 calibration fails).

## E2 — REPORT.md line 11 and line 125 ("No start in any campaign exceeded ...")

Replace by: "No start outside the E1V-seeded m = 6 control runs exceeded the cross
value (V−4)/√2 = 0.4777213414 by more than 1e-9; the 32 E1V-seeded m = 6 runs
reach radius ≈ 0.588 (these are the FD_6 positive controls)."

## E3 — REPORT.md line 11 ("to within 4e-7")

At w = 127/125 the gap is 0.4777213414 − 0.4777209400 = 4.01e-7, which is not
within 4e-7. Replace by "to within 4.1e-7" (21/20: 7.6e-8; 127/125: 4.01e-7).

## E4 — REPORT.md line 11 and table rows 26, 29 ("axis-parallel")

The best free squares are tilted by about 1e-5 degrees, not exactly 0. Replace
"axis-parallel" by "near-axis (tilt about 1e-5 degrees)".

## E5 — stale labels

REPORT.md line 47 ("non-author exact replay check is pending") and line 134: the
non-author exact replay is delivered (`../fd2-check/CHECK.md`, CONFIRMED items
1-8). Any "EXT461 pending" wording in this run is stale: 461300/99853 < s_17 is
master-accepted (queue revision 17).

## Unchanged

Status: heuristic weak null; no exclusion and no feasibility theorem for FD_2; no
automatic numerical or r = 2 continuum restart (paused by the master, queue
revision 17). Controls and exact exports are preserved as committed.
