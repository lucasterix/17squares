<!-- Materialized by the Team A spawner from the worker's structured final output (wf_0978d2e3-ac4). -->

# Result — c14-rev5-lemmas

## Summary

# c14-rev5-lemmas: independent audit of master's pair rank cut and reduced diagonal S1, plus an exact integration module (A-20260923-007 rev 2)

(The harness refused a REPORT.md write. The full report is in REPORT.txt in this directory. This summary reproduces its content.)

- **Who and what.** Worker c14-rev5-lemmas, Team A run 20260924-01 (queue revision 5, eb7d432). I authored none of the audited items. Master inputs were read with `git show f2ed548:research/master/h16-c14-review-20260923/<file>`: MASTER_LEMMAS.tex, REPORT.md, TEAM_A_NEXT.md, check_master_math.py (read only, not run), H16_v2.tex (Thm R3 and Cor M), and control/claims.json (the CM9 wording).
- **Claim ID.** TEAM-A-R02-C14RKS1 (family A-14), status candidate.
- **Verdicts.** Item 1 SOUND. Item 2 SOUND. Item 3 delivered: both kernels (o20_verify and kernel A kc_strong) accept certificates that use the two devices.
- **New results.**
  - The reduced S1 generalises to every sign-determined core pair (PROVED). On real si-20 tiles it removes 44% of the exact leaves.
  - Triple cut and closure Rule 2 (PROVED).
  - Exact obstruction (COMPUTED_RIGOROUS, relaxation only): the rank cut cannot close the si-20 cross pair (0101,0202).

## 0. Conventions

- Closed unit squares, disjoint interiors, contact allowed, container [0,L]^2 with L <= V = 11689/2500. L <= V reduces to L = V by containment.
- Unsigned tilt t in [0, pi/4]. Width w = cos t + sin t. m = tan(t/2), so w(m) = (1 - m^2 + 2m)/(1 + m^2).
- C14: exactly three squares have t > 1/64 and fourteen have t <= 1/64.
- W0 = 5479/5000. r = 54310919/2^30. MMIN = 1/128. M = 41422/100000.

## 1. Item 1: pair rank cut (SOUND)

1. **Near-axis squares are narrow.** t <= 1/64 gives w <= 1 + t <= 65/64 < W0.
2. **H16-R3 (accepted).** Sixteen squares of width <= W0 at L <= V leave no free open disk of radius 1/2.
3. **Why a pair.** Suppose two exceptional squares both have width <= W0.
   - With the fourteen near-axis squares they make sixteen narrow squares.
   - The third exceptional square's inscribed open disk lies in its interior, inside [0,L]^2. It is disjoint from the other interiors, which contradicts H16-R3.
   - So at most one of the three exceptional squares is narrow, and every pair contains a wide one.
   - This needs H16-R3's count of two. It holds only in the exactly-three class.
4. **Threshold, safe direction.**
   - The exact threshold is m0 = (5000 - sqrt(19980559))/10479.
   - Exact integer checks give r < m0 <= r + 2^-32.
   - Monotonicity comes from the identity (1+2b-b^2)(1+a^2) - (1+2a-a^2)(1+b^2) = 2(b-a)(1-a-b-ab), with 1 - 2r - r^2 > 0.
   - So m <= r implies w <= w(r) < W0. r is a lower enclosure of m0; H16's upper angle enclosure is not used.
5. **Boundaries.**
   - The cut [1/128, r]^2 is closed and lies inside the true excluded set {m <= m0}.
   - An exceptional square has m > tan(1/128) >= 1/128.
6. **Cover.**
   - [MMIN,M]^2 = cut ∪ [r,M]x[MMIN,M] ∪ [MMIN,M]x[r,M]. The pieces are closed and overlap only on m_i = r.
   - This was checked by an exact cell test. The triple analogue E'_3 = {at least two m_i <= r} was checked the same way.
7. **Sign-specific F-domains.**
   - The cut does not depend on sign.
   - For the si-20 F-domains of (0101,0202) in all four sign pairs:
     - no initial box lies inside the cut, so 'drop' changes nothing;
     - the corner box straddles the cut, and 'clip' replaces it by two pieces;
     - clip plus cut covers the domain exactly, and clip alone does not.
8. **Witnesses.**
   - The old witness (1/64,1/64) has width 4223/4097 < W0, so it lies in the cut.
   - Of the shard's 1478 float points, exactly 4 lie in the cut: the sign variants of that witness.
   - orbit20-2's exact point (1/128,1/128) lies in the cut.
   - All 10 high-angle witnesses lie outside the cut.
9. **E1 control.** E1 has 7 tilts > 1/64 (outside C14) and 7 widths > W0.
10. **Rule 2 (PROVED).** A triple is excluded if all three of its sub-pairs are excluded on [r,M]^2.

## 2. Item 2: reduced S1 for 12:21 (SOUND)

- **Box.** The Fix ranges hold for all 91 constant structures that occupy both cells. They give A = X21 - X12 and B = Y12 - Y21 in [s-d, s+d] = [4913/20000, 34457/20000]. W14 and W+ boxes are subsets.
- **Equivalence.**
  - On the quadrant A, B >= 0, every x-option is pointwise <= x+- (A + B/64) and every y-option is pointwise <= y-+ (B + A/64).
  - So the 8-option S1 disjunction is equivalent to (A + B/64 >= 1) or (B + A/64 >= 1). Only A, B >= 0 is needed.
- **Dropped options.** Four are impossible on the box: x-+ and y+- have max -63869/256000, and x-- and y++ have max -11199/51200. Two are satisfiable but dominated: x++ and y--.
- **Generalisation.** Any pair with sign-determined differences reduces to x{sx}{sy}, y{sy}{sx}. On the Fix boxes that is 72 cell pairs; the adapter checks the signs at each node.

## 3. Item 3: integration

- **Module c14_rankcut_s1red.py** (exact, explicit raises):
  - rank-cut functions: contains, kept pieces, status, prefilter drop/clip, sign-specific F-domain products;
  - header validation naming H16-R3 and restricting to class C14;
  - exact non-dyadic coverage;
  - S1 reduction and tree conversion.
- **Adapters.**
  - They load o20_verify and kc_strong sha256-pinned, and install a subclass with the 'ad' disjunction. The signs are checked on the node box.
  - c14x_verify covers() accepts rank-cut leaves and clipped roots.
  - The adapters refuse python -O.
- **Results.**
  - 8 reduced point certificates: CERT OK in both kernels (92 branches reduced).
  - Demo tiles built from c14-orbit20-2 tiles, with rk/rkclip records and ad branches: TILE VERIFY PASS in both kernels.
    - H1H1_pm: 72528 -> 40457 leaves.
    - H1H1_pp: 181688 -> 101598 leaves.
  - Tests: TESTS PASS. Under -O: TESTS PASS (-O).
  - 28 mutations were rejected across the two kernels.
- **Dependencies.**
  - Rank cut: H16-R3 plus the C14 class definition.
  - Reduced S1: accepted foundations only.
  - Everything else: C14X (candidate).
- INTEGRATION.txt gives the plan for the closure workers.

## 4. Obstruction (COMPUTED_RIGOROUS, relaxation)

- **Points.** Exact R14X+ points for (0101,0202):
  - (r+2^-20, 1/128) with signs ++;
  - (r+2^-20, 1/64) with signs ++ and +-;
  - (1/8, 1/8) with signs ++.
- **Checks.** My checker used both kernels' rows, with all 91 S1 pairs, all ta, 36 base rows and 156 disjunctions. The minimum slack is 0.1096 for the first three points and 0.0152 for the last.
- **Consequence.** No pair certificate closes (0101,0202), even on the wide-wide box. The si-20 triples that contain it need the same-cell pairs or genuine triple jobs.
- **Provenance.** The points were found with the producer's float B&B and rationalised with its exact_point.py. Both are disclosed and used for discovery only.

## Replay

Run from the worktree root with /opt/homebrew/bin/python3 and D = teams/team-a/runs/20260924-01/c14-rev5-lemmas:
- `rank_cut_check.py` -> RANK CUT CHECK PASS
- `s1_reduce_check.py` -> S1 REDUCTION CHECK PASS
- `c14_rankcut_s1red.py verify-point {o20|kc} $D/reduced_point/*_ad.json` -> POINT VERIFY PASS
- `build_demo_tiles.py`, then `verify-tile {o20|kc} $D/demo_tiles/DEMO_*` (~160 s and ~125 s)
- `test_c14_rankcut_s1red.py` -> TESTS PASS
- `exact_point_check.py $D/obstruction/exact_*.json` -> EXACT POINT CHECK PASS

## Disclosures

- The host kernels are imported only for item 3.
- My first adapter run wrote a git-ignored bytecode cache into c14-orbit20/__pycache__. I removed it at once; bytecode writing is now disabled.
- The registry at f2ed548 still lists H16-R3 as review-pending, although master's report says it is accepted.

## Remaining gap

- No orbit is closed.
- si 20 still needs the (0101,0101) and (0202,0202) tilings or triple jobs.
- All results stay CONDITIONAL on C14X. G is unresolved: 147/32 <= s_17 <= U.

## Overall

Items 1 and 2 are SOUND, with no load-bearing objection. Item 3 is delivered and verified by both kernels. The rank cut and the reduced S1 are proved and integrated. The generalised S1 reduction removes 44% of certificate leaves. The rank cut provably cannot close the si-20 cross pair by pair certificates. No orbit is closed, and everything stays conditional on C14X.

### 1. Pair rank cut: H16-R3 excludes [1/128,54310919/2^30]^2 in the exactly-three class; covered by two closed rectangles intersected with sign-specific F-domains; old witness m1=m2=1/64 excluded — SOUND

This is my own derivation. At most one of the three exceptional squares can have width <= W0: otherwise, with the 14 near-axis squares (w <= 65/64), there are 16 narrow squares, and the third square's inscribed disk contradicts H16-R3. That needs H16-R3's count of two, and it holds only in the exactly-three class. The threshold m0 = (5000 - sqrt(19980559))/10479 satisfies r < m0 <= r + 2^-32, checked exactly. Monotonicity follows from an exact identity. The cut is closed and conservative. The three pieces cover [MMIN,M]^2 exactly, and the triple analogue also holds. On si-20 F-domains the 'drop' mode removes nothing and 'clip' replaces one corner box. Of 1478 old float points, exactly 4 lie in the cut: (0101,0202) at (1/64,1/64). All 10 high-angle witnesses lie outside. E1 is outside C14.

Repair / gap: None needed. The cut is a proved branch, not a closure. Its uses stay conditional on C14X.

### 2. Reduced diagonal S1 for 12:21: eight options equivalent to A+B/64>=1 or B+A/64>=1 with A,B>0 — SOUND

Fix ranges (accepted scoped foundations) give A, B in [s-d, s+d] for all 91 constant structures with both cells occupied. On the quadrant A, B >= 0, every x-option is pointwise <= x+- and every y-option is pointwise <= y-+. Four options are impossible on the box: x-+, x--, y++ and y+- all have maximum < 1. Two options, x++ and y--, are satisfiable but dominated. Only A, B >= 0 is needed. The same proof generalises to any pair with sign-determined differences, which covers 72 cell pairs on the Fix boxes.

Repair / gap: None.

### 3. Integration module: rank-cut prefilter and records plus reduced S1 branch, checkable by o20_verify and the C14 kernels — SOUND

c14_rankcut_s1red.py loads o20_verify and kc_strong sha256-pinned and installs the 'ad' disjunction; c14x covers() is reused. Supported records are rk, rkclip and 'ad' branches, with header dependency declarations. Both kernels accept the 8 reduced point certificates and 3 demo tiles built from real c14-orbit20-2 certificates. The H1H1 demos lose 44% of their leaves. The tests pass, both normally and under -O. 28 mutations are rejected. The loaders refuse python -O.

Repair / gap: c14x_verify.verify_job needs the documented change to its F-domain 'expect' line before F-domain jobs with the cut can be verified there. o20 tile mode is replaced by the module's verify-tile.

### Exact obstruction: rank cut does not close si-20 cross pair (0101,0202) — SOUND

I found exact R14X+ points at (r+2^-20, 1/128) with signs ++, at (r+2^-20, 1/64) with signs ++ and +-, and at (1/8, 1/8) with signs ++. My own checker confirms them with both kernels' rows, including all 91 S1 pairs, all ta rows, 36 base rows and 156 disjunctions. The minimum slack is 0.1096, or 0.0152 for the last point. These are points of the relaxation, not packings.

Repair / gap: The si-20 closure must go through the same-cell pairs or triple jobs, which can use the triple cut E'_3.

