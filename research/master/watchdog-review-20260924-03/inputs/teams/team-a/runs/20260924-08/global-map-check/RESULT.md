<!-- Materialized by the Team A spawner from the worker's structured final output (wf_0c3b2d97-ce7). -->

# Result: global-map-check (non-author)

Overall: **GM-v1 checks out (SOUND) apart from three wording fixes (REPAIRABLE) and one UNVERIFIED MOM statement that nothing depends on. No objection affects the map.**

## Verdicts

- **Accepted exclusions cited exist at d17ef22 with that status and scope**: SOUND. All 11 accepted IDs are accepted-master-audited. The candidate and pending statuses are correct. T12-RC, C14-TOK, C14X and the round-2 merge are absent from the registry and are labelled proposed. The claim_status table in global_map.json matches the registry.
- **Accepted and proposed items never mixed or summed**: SOUND. They sit in separate columns. The remainder-if-admitted column is explicitly labelled conditional, and nothing is summed.
- **Class-killing implications (K_0..K_2 empty, RANK, K_3 rank identification)**: SOUND. Re-derived from the monotonicity of w. w(eps) <= 1 + eps < 21/20 gives H16W105 => k >= 3. F15 gives k >= 3. CM9 with H16-R3 gives k >= 2.
- **Threshold enclosures and half-angle floors r1/r2/r3**: SOUND. Checked with a rigorous Machin bound for pi and Taylor remainders, all in exact Fraction arithmetic, plus the rational half-angle form of w.
- **RDZB per-class maximal generators**: SOUND. Independent reduction of the 60 orthants: 9, 8, 8, 7, 5, 5 and 3 generators for k = 3 to 9, and the 3 stated generators for k >= 10. These are identical to the MD and the JSON.
- **T12-RC k=4 remainder**: SOUND. 3 of the 8 class-4 generators are inside T12-RC and the 5 listed are outside. The resulting set identity is exact.
- **ER6 inside K_6**: SOUND. E1V tilted frames are exactly unit with minimum component >= 1/2. After a 1/128 perturbation the minimum component is > 1/64 > sin(1/64), so these squares stay tilted and k = 6.
- **E1 is k=7 and outside every stated exclusion**: SOUND. Checked on E1 and E1V: the tilted labels are 0,3,4,5,7,8,13. Every tilted square has tilt >= 30 degrees and width > 2289/2000. E1 is outside RDZB, T12-RC, ER6 and C14.
- **C14 k=3 remainder counts**: SOUND. The ledger counts match: 19 of 21 constant orbits and 188 of 190 moving orbits are closed at L2, and the remaining si12, si4 and si138 counts are as stated. These are producer counts, conditional as GM-v1 states.
- **c14-cut3 marked pending**: SOUND. The c14-cut3 REPORT.md is still IN PROGRESS, and its sha256 364841d0 equals GM-v1's pin.
- **No percentages**: SOUND. The only match is the disclaimer line itself.
- **MOM neighbourhood lies in si20 orbit**: UNVERIFIED. I derived only that the MOM set lies inside K_3. The provenance is orbit-20 (exact_0101-0202). I did not re-derive the hole orbit of the whole 1/65536 neighbourhood. Repair: Not load-bearing: GM-v1 subtracts nothing for MOM.
- **Wording**: REPAIRABLE. (a) 'None of them is vacuous' should say 'as profile constraints'. (b) '19/2^3' should be written '(19/2)^3'. (c) '19/21 other constant orbits' should be '19 of the 21 constant orbits (si20 and si12 stay open at L2)'. Repair: Text edits only.

## Report

global-map-check: non-author check of GM-v1 (A-20260924-014 rev 1, part 1). The harness refused REPORT.md, so the full report is REPORT.txt.

Checked against the registry `git show d17ef22:control/claims.json`, sha256 94fa6121, which equals the producer's pin. I wrote my own exact checker, gm_check.py. I did not run or import the producer's global_map_build.py.

## Bounds
- Unchanged: 461300/99853 < s_17 <= U.
- EXT461 enters GM-v1 only as the lower end of the L range. WP147 (147/32) and L1 (73/16) are both implied by it. GM-v1 states this correctly.

## New covered sets or proof ingredients
None new. What I re-derived myself:
- **Accepted citations.** These eleven are all accepted-master-audited and used within scope: CM9, H16-R3, F15, H16W105, C14-FOUND, C14-O20-POINT (its domain lies inside SI20), C14-SI20-FULL, EXT461, WP147, RC1 and S2.
- **Proposed items.** RDZB, MOM and ER6 are candidate-master-integration-pending. T12-RC, C14-TOK, C14X and the round-2 merge are not in the registry, and GM-v1 lists them only as proposed or conditional.
- **Class-killing implications.** On [0, pi/4], w = cos + sin is increasing, so "at least j widths > a" is the same as tau_(j) > t_a.
  - Also w(eps) <= 1 + eps < 21/20, so H16W105 alone forces k >= 3. F15 alone does too.
  - So K_0, K_1 and K_2 are empty, and A = union over k = 3..17 of (K_k n RANK), exactly.
  - In K_3, ranks 1 to 3 are exactly the three exceptional squares. For k >= 4, RANK constrains ranks 1 to 3 only.
- **Rigorous enclosures.** t_{2289/2000} is in (9.02, 9.03) degrees, t_{5479/5000} in (5.79, 5.80), and t_{21/20} in (2.94, 2.95). The dyadic floors r1, r2 and r3 are verified.
- **RDZB per class.** I recomputed the maximal generators from zb-spec.json: 9, 8, 8, 7, 5, 5 and 3 for k = 3 to 9, and the three stated generators for each k = 10 to 17. They match GM-v1 exactly.
- **T12-RC in k = 4.** The split into 3 generators inside T12-RC and 5 outside is exact.
- **ER6.** ER6 lies inside K_6: the E1V tilted frames keep tilt > eps under a perturbation of 1/128.
- **C14 counts.** The counts in the frozen ledger (627ee0d1) match: const si12 has 28 multisets and 137 sign classes, moving si4 has 2 and 7, and moving si138 has 11 and 67. They are CONDITIONAL, as GM-v1 says.
- **E1 control.** E1 and E1V both have exactly 7 tilted squares (k = 7). Every tilted square has tilt >= 30 degrees and width > 2289/2000. E1 is outside all class-7 RDZB generators (largest e_1 = 14), outside T12-RC, ER6 and every C14 statement. U lies inside the range (461300/99853, V].

## Obstructions
None. I found no counterexample and no load-bearing objection.

## Verification / infrastructure
- Replay from the worktree root: `/opt/homebrew/bin/python3 teams/team-a/runs/20260924-08/global-map-check/gm_check.py`. It prints "checks passed: 422" and then "GM-CHECK PASS".
- c14-cut3 is still IN PROGRESS, with the same sha256 as GM-v1's pin, so GM-v1 correctly marks it PENDING.
- There are no percentages. The only match was GM-v1's own "No percentages anywhere." line, which the checker now excludes explicitly.
