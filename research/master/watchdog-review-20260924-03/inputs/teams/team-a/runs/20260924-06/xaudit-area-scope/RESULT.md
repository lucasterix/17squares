<!-- Materialized by the Team A spawner from the worker's structured final output (wf_8aad1c6b-831). -->

# Result: xaudit-area-scope (non-author)

Overall: ****

## Verdicts

- **AS-MAP**: SOUND. I re-derived the rule encodings from the master statements and FIVE_CHAIN thm:main; the FC1 b-sum rule is a valid corollary. With my own kernel, all 112 frontier values match as_map.out, with 0 undecided cases and monotone rows. U1, U1b, TP0 and TP1 are excluded by no rule, and even the full five-chain theorem does not exclude them. E1, read from the exact archived data, is excluded by no rule. Excluding a corner point excludes its whole orthant for every rule except T12-RC; the T12-RC rows (C3, x = 11 or 12) are covered via F15 and ZB60, checked exactly. Notes: at exactly 45 deg the producer's upper bound on w is not justified by monotonicity (O2; no effect on any result). Its report prose says the frontier is 10.75 at x = 6 for every family, but family B is 9.25 (O3). TP0 lies in the C14 class. Repair: O2: use a sqrt2 bracket at t = 45, or cap the upper bound at sqrt2. O3: correct the report sentence for family B (9.25).
- **M1-GAP**: SOUND. Replayed exactly: the probe capacities (16, 20 and 25), the A0, X6 and E45 placements, 16 + lam <= 16 + 9 lam, kappa = 1.044052 < 9/8, and E45 containing at most 2 points of any coset. Zone refinements cannot change the exact deficits 0, 0 and 1. Scope note O5: the general-G part covers only (45;0^16), which F15 already excludes. I closed this with extension M1-X (PROVED, exact): no period-s separable count, for any phase measure, excludes (45; x6^n6, 0^(16-n6)) for n6 = 0..16. These points are uncovered by the listed rules when n6 >= 2. Repair: No repair is needed. The extension M1-X uses windows J^2 for A0 and [w/2, d+s-w/2]^2 for X6, with alpha = 1.033902 and beta = 1.182661. The worst pointwise totals are 18.5424 <= 20 and 21.5641 <= 25.
- **TEAM-A-R06-UG**: GAP. UG1, UG2, Theorem UG (a <= 15) and corollary (i) (s' = 99213/100000 is admissible at V) are PROVED; I re-derived and replayed them exactly, and random and adversarial sanity checks found no violations. Corollary (ii) is true, but its written proof fails: 's' slightly above (L-1/sqrt2)/4' gives h' <= 0 when L <= 5/sqrt2. Repair: Counterexample to the step: L = 3, s' = 3/5 gives h' = 0, so s' is not admissible. Exact repair: take s' in (max((L-r)/4, L/5), min(L/4, (L+r)/5, 1)) with r = 1/sqrt2. This interval is nonempty for every 0 < L < 4+r, and its points give d' > 0, 2d'^2 < 1, h' in (0,r), 5s' > L and s' < 1. Alternatively, use the area bound for L <= 5/sqrt2.
- **UG-LIMIT**: SOUND. All exact at s' = 993/1000. (L-a) holds. Both near-axis and 6-degree placements have total 3 (per-phase [0,1,1,1] and [1,1,1,0]). E45 has count 4 at the gap-cell centre and 2 after the shift. The total is 50 <= 64. I added weighted corner atoms via the reflection x -> L-x. Scope note O4: the producer's report claims 'every admissible s''. The E45 part holds for all s' (proved); the near-axis count <= 3 is exact only at 5 sampled values of s'. Repair: Restrict the report's 'every admissible s'' wording, or label it COMPUTED at the samples 0.99213, 0.995, 1, 1.03 and 1.076 (exact counts 3, 3, 3, 1, 1). The E45 count of 2 holds for all admissible s' with a shift delta in [1/sqrt2 - d', s' - 1/sqrt2].
- **M3-MARGINS**: SOUND. Exact: the margin is 1.356237e-5, inside the stated bracket. The 6-degree square covers B_01 once, lies inside the container, and its open chord on y = 2s is 4377241643/5064393750 = 0.864317. 2A + 3l = 4 + 5w - 4w^2, as in H16-R3 Lemma F. f(5479/5000) - V = 1809/6250000, and f(w) - V <= -2.266545e-4 < -2.26e-4 for w >= w(5.8 deg). The producer's code checked only < 0. Repair: None needed.

## Report

# xaudit-area-scope: non-author adversarial audit of worker area-scope (Team A run 20260924-06, A-20260924-012 part 2)

(The harness refused a REPORT.md write; this REPORT.txt is the report file.)

- Claim IDs audited: AS-MAP, M1-GAP, TEAM-A-R06-UG (claim_ug.json), UG-LIMIT, M3-MARGINS.
- Producer: Team A worker area-scope. Its files are UNCOMMITTED working-tree files (last commit touching the directory: 65af1e69). Pinned by sha256 prefix: REPORT.txt 4f2a35ae, claim_ug.json 07308fa3, as_kernel.py 93afee08, as_geom.py f5b9a6fb, as_map.py 75c7b583, as_map.out 61c4e778, as_m1_gap.py 9e4a2dc7, as_ug.py 83f6ec12, as_m3_margins.py 2f12bc0c, as_controls.py 6820ecae. ZB data spec_ZB.json 8030db1b (= claim_zb_v2 pin). E1 data archive/legacy_workspace/candidate_data.json 3928c7e5. Auditor worktree HEAD 156abe70 (codex/team-a).
- Sources for the rule statements: control/claims.json at origin/main 8425ba2, FIVE_CHAIN.tex (FC1), RD_ZONE2.md sections 5, 6, 8 and 12 (ZB), claim_zb_v2.json (orthant semantics), teams/team-a/HANDOFF.md (T12-RC wording), xaudit-b-h16/REPORT.txt (H16-R3 Lemma F).
- Independence: every certificate is replayed with the auditor's OWN code (xa_kernel.py, xa_geom.py, xa_map.py, xa_m1.py, xa_m1x.py, xa_ug.py, xa_m3.py). Nothing is imported from the producer. For information only (NOT evidence), the producer's as_m1_gap.py, as_ug.py and as_m3_margins.py were run on a scratch copy; all passed.
- Conventions:
  - 17 closed unit squares with disjoint interiors, boundary contact allowed, in [0,L]^2, L <= V = 11689/2500.
  - Unsigned tilts lie in [0,45] deg; w(t) = cos t + sin t.
  - Probe points count only in OPEN interiors and in the OPEN container (0,L)^2.
  - Relaxation placements (independent squares, overlaps allowed) are NOT packings. Every "cannot exclude" statement is about a certificate family, never about packings.
  - E1 is an actual packing at U < V.
- Labels: PROVED / COMPUTED_RIGOROUS / COMPUTED (samples) / HEURISTIC (floats, only in disc/).

## Verdicts (summary)

- **AS-MAP: SOUND.**
  - My own rule encodings and kernel reproduce all 112 frontier entries, with 0 undecided cases and monotone rows.
  - The named profiles and E1 (exact archived data) are excluded by no rule.
  - The statement is about corner points; I also checked the reading over whole orthants.
  - One wording error in the producer's report (O3), which is not part of the claim.
- **M1-GAP: SOUND.**
  - The gap-atom placements and the general-G kappa argument are re-derived and replayed exactly.
  - Scope note O5 is closed by my extension M1-X (PROVED).
- **TEAM-A-R06-UG: GAP (exact repair).**
  - UG1, UG2, Theorem UG and corollary (i) are PROVED.
  - The written proof of corollary (ii) fails for L <= 5/sqrt2 (exact counterexample to the step).
  - The exact repair is given below. After it, the statement is PROVED.
- **UG-LIMIT: SOUND.**
  - All four facts replay exactly at s' = 993/1000.
  - I added the weighted-corner version, using a reflection.
  - Scope note O4 concerns the producer report's "every admissible s'" wording.
- **M3-MARGINS: SOUND.**
  - All three arithmetic facts replay exactly, including the stated bound -2.26e-4.
  - The producer's code checked only "< 0".

## 1. AS-MAP (SOUND)

Rule encodings, re-derived by me (all at L <= V; "excluded" means certainly excluded):
- CM9 (accepted): "some width > 2289/2000". Excluded iff w(tau_1) <= 2289/2000.
- F15 (accepted): "at least three tilts strictly > 1/64 rad". Excluded iff at least 15 tilts are <= 1/64 rad.
- H16-R3 (accepted): "at least two widths > 5479/5000". Excluded iff w(tau_2) <= 5479/5000.
- FC1 b-sum (inherited-audited). My derivation from FIVE_CHAIN thm:main:
  - The cost of a 5-tuple is sum b + mu(end1) + mu(end2), with b = 1/w and b + mu = (w + 1/w)/2 >= 1 (AM-GM).
  - So every 5-tuple of distinct squares costs at least 2 + b(tau_1) + b(tau_2) + b(tau_3).
  - If this exceeds V >= L, thm:main applies. So "excluded iff sum 1/w(tau_m) over m <= 3 is > V - 2" is a VALID corollary.
- ZB60 (candidate): closed, downward-closed orthants, with the 1/64 rad tail exact.
- H16W (candidate): excluded iff w(tau_3) <= 21/20.
- T12-RC (candidate): excluded iff exactly four tilts are > 1/64 rad and tau_1 <= 12 deg. This is the only rule that is not downward-closed.

Replay with xa_map.py (own kernel: pi bracketed by Euler's formula, Taylor series with Lagrange remainders, exact sqrt2 bracket at 45 deg):
- 16212 profile evaluations, 0 undecided cases, 0 non-monotone rows.
- All 56 ALL-rule frontier values and all 56 ACC frontier values match the producer's as_map.out and its report table.
- U1, U1b, TP0 and TP1 are excluded by no rule and undecided by none. (45;0^16) is excluded by F15, H16R3, FC1b and H16W.
- Could the full five-chain theorem exclude the named points? No. For each point I exhibit a 5-tuple of cost <= 4.5358 < V, so the theorem's hypothesis fails.
- E1 control, from the 60-digit archived data read as exact rationals:
  - L_E1 < V;
  - 7 tilts exceed 1/64 rad, and 10 are exactly 0;
  - excluded by no rule, undecided by none: PASS.
- Reading over whole orthants:
  - All rules except T12-RC are downward-closed, so excluding a corner point excludes its whole orthant.
  - T12-RC decides only rows C3 with x in {11, 12} and y <= 12. There:
    - k <= 2 tilts above 1/64 rad are excluded by F15;
    - k = 4 are excluded by T12-RC;
    - k = 3 lies in (y, x, x; t^14), which ZB60 excludes (checked exactly).

Notes (none changes the verdict):
- **O2.** At exactly 45 deg, the producer's upper bound on w evaluates w at 45*PI_hi/180, which is > pi/4, so the monotonicity argument does not cover it.
  - The computed value still exceeds sqrt2, by 2.56e-36 (run on a copy, information only).
  - Every margin at 45 deg exceeds 0.1, so no result changes.
  - Repair: use a sqrt2 bracket at 45 deg, or cap the bound at sqrt2.
- **O3.** Wording error in the producer's report: it says "from 10.75 at x = 6" for every family. Family B is 9.25, and as_map.out itself shows this. The claim's table is correct.
- **Scoping.** TP0 has exactly three tilts > 1/64 rad and fourteen <= 1/64 rad, so it lies in the C14 class (exactly three tilts in (1/64, pi/4]).
  - C14 is covered only at candidate level: L2 closes 19/21 constant orbits and 188/190 moving orbits; SI20 closes si 20; si 12, si 4 and si 138 remain open.
  - TP0 is uncovered only relative to the seven listed rules. It should be tracked under C14.

## 2. M1-GAP (SOUND)

My derivation:
- Capacities.
  - A coordinate in (0,d) has 5 coset points in (0,V); a coordinate in [d,s] has 4.
  - Band phases therefore have 16 probes, mixed phases 20, doubly non-band phases 25. The gap centre p* has 25.
- A0 and X6.
  - The closed cell B_00 lies in the open interior (checked at its corners).
  - The other 15 cells are separated along edge normals.
  - So N_p = 1 at every p in Pi. Each has exactly one gap-centre probe and lies inside [0,V]^2.
  - The width of X6 is 1.0983261, which lies strictly between 5479/5000 and w(6 deg).
- E45 at g_11.
  - Its L1 distance to every band cell is >= 1/sqrt2, so it has 0 band probes.
  - It has exactly one gap-centre probe and lies inside the container.
- Gap atom.
  - The per-square values are 1, 1 and lam, so the sum is 16 + lam <= 16 + 9 lam, the capacity.
  - Zone refinements (ZB, ZC) integrate the deficits 1 - N_p over D u E. Here the deficits are exactly 0, 0 and 1, so (ZB) holds with equality.
  - The only joint ingredient, |D| <= 9, therefore does not matter.
  - K3's corner atoms are band phases.
- General G.
  - On J = [1/2, s+d-1/2] the band count is exactly 1, and N_p = a*b with a, b in {1,2}.
  - The set where a = 2 consists of intervals of length 1-s, spaced s apart. Since |J| < 2s-1, at most one meets J.
  - Hence kappa = 1.044052 < 9/8.
  - E45 contains at most 2 points of any coset: two points inside the open diamond are at L1 distance < sqrt2 < 2s, so they are unit-adjacent, and no three lattice points are pairwise unit-adjacent.
  - So the sum is < 16 + 4 lam <= capacity.
- Exact replay (xa_m1.py):
  - the two-point set measured exactly for 500 phases: maximum = 1-s, the bound is attained;
  - the E45 coset count over 2500 exact phases: maximum 2, and every band phase gives 0.
  - PASS.

**O5 (scope).** The general-G statement concerns only (45;0^16), which F15 already excludes. It therefore does not show that general measures fail on the part of U1, TP0 and TP1 that is actually uncovered, and the producer's decision (its obstruction 2) needs exactly that. I close this gap as follows.

**M1-X (my extension, PROVED; xa_m1x.py, exact).**
- Statement. Let x6 = 2atan(13/250) and n6 = 0..16. For EVERY phase measure of period s, there are placements A0 on J^2, X6 on Wx = [w/2, d+s-w/2]^2 and E45 at g_11 whose total count is <= E(capacity).
  - So no separable period-s count excludes (45; x6^n6, 0^(16-n6)), zone-refined or not.
  - For n6 >= 2 no listed rule excludes these points (checked exactly); for n6 = 1, F15 and H16W do.
  - They lie in U1 and U1b for every n6, in TP1 for n6 <= 4, and in TP0 for n6 = 2.
- Proof.
  - (i) Window. On Wx the open inscribed square of X6 contains B_00, and the circumscribed square lies in [0, d+s]. So the band count is 1.
  - (ii) Horizontal chords. They have length <= 1/cos t6 = lam1, and they move rigidly with c_x. Since ell = d+s-w < 2s - lam1, the average count is <= alpha = 1.033902.
  - (iii) Mixed phases. Only one line meets the square, so the average is <= alpha; vertical chords give the symmetric case.
  - (iv) Doubly non-band phases. At most two lines meet the square, two only on a set of measure <= w-s. So the average is <= alpha*beta, with beta = 1.182661.
  - (v) A0 contributes alpha0 (mixed) or alpha0^2 (doubly non-band). E45 contributes <= 2.
  - (vi) Pointwise totals: <= 18.5424 <= 20 on mixed phases, <= 21.5641 <= 25 on doubly non-band phases, and exactly 16 on band phases. Averaging over the windows (Fubini) gives the result.
- Check. The per-line bound was checked exactly in c_x on 1830 samples. The maximum equals alpha, so the bound is attained and never exceeded.

## 3. TEAM-A-R06-UG (GAP with exact repair; PROVED after repair)

- UG1.
  - X = {0,d'} + s'Z has gaps d' and h' alternately, and X x X is the union of the four corner lattices.
  - The point of X x X nearest the centre is at distance <= max(d',h')/sqrt2 < 1/2, so it lies in the open inscribed disc, which lies in int Q, which lies in (0,L)^2.
  - That point belongs to exactly one corner lattice, and each corner phase has 16 probes.
- UG2. The open concentric axis-parallel square of side 1/w lies in int Q.
- Theorem UG. 64 >= 17 + 3a, so a <= 15.
- Corollary (i). s' = 99213/100000 is admissible at L = V: 2d'^2 = 0.99992 < 1.
- Replay. Admissibility and the probe sets (64 distinct points) at two values of s'. Sanity checks, not proofs: 0 violations of UG1 or UG2 on 3000 random exact squares plus targeted squares; a float adversarial search found minimum count 2 (HEURISTIC).
- E1 is consistent: 10 widths equal 1, and 7 widths are >= 1.39 > 1/s'.

**O1: counterexample to the written step of corollary (ii).**
- The producer writes: take s' "slightly above (L-1/sqrt2)/4. All the constraints hold for L < 4+1/sqrt2."
- This is false for L <= 5/sqrt2. Exact case: L = 3, s' = 3/5 gives h' = 0, so s' is not admissible.
- **Exact repair.** Take s' in (max((L-r)/4, L/5), min(L/4, (L+r)/5, 1)), with r = 1/sqrt2.
  - The interval is nonempty for every 0 < L < 4+r (six endpoint comparisons, using 4+r < 9r and 4+r < 5).
  - Its points give d' > 0, 2d'^2 < 1, h' in (0, r), 5s' > L and s' < 1.
  - Alternatively, use the area bound: no packing exists for L <= 5/sqrt2 < sqrt17.
- Checked exactly at 10 values of L. The result is sharp at L = 4+r. Coverage: none at L <= V, since F15 dominates.

## 4. UG-LIMIT (SOUND at s' = 993/1000, as stated)

All checks exact:
- (L-a) w(1/64 rad)*(V - 1/sqrt2) > 4, with w(1/64 rad) >= 1.0155022964.
- (L-b) The square of tilt 2atan(1/128) has per-phase counts [0,1,1,1], total 3. The 6-degree square has counts [1,1,1,0], total exactly 3 (the producer's code checked only <= 3). Both lie in the box.
- (L-c) E45 at the gap-cell centre has count 4. Shifted by (1/20,0), its count is 2 and it lies inside.
- (L-d) The total is 50 <= 64.

Added: the reflection x -> L-x swaps the phase coordinates d' and s'. With corner weights mu, the total is therefore <= 16(1 - max mu) + 2 max mu <= 16.

**O4 (scope).** The producer's report extends this to "every admissible s'". Status of the two parts:
- The E45 count of 2 holds for every admissible s' at L = V: shift by delta in [1/sqrt2 - d', s' - 1/sqrt2], which is nonempty since s' + d' > sqrt2. This part is proved.
- The near-axis count <= 3 is verified only at the samples s' = 0.99213, 0.995, 1, 1.03 and 1.076, with exact counts 3, 3, 3, 1 and 1.
- Floats (HEURISTIC) give a minimum of 4 for tilts <= 0.6875 deg when s' <= 0.9925. So count 3 needs tilts near 1/64 rad.
- Repair: label the extension COMPUTED at samples.

## 5. M3-MARGINS (SOUND)

- The margin 4 + sqrt2 + 4s - 2V equals 1.356237e-5, inside [1.350e-5, 1.360e-5].
- The 6-degree square:
  - B_01 lies in its open interior, and it misses the other 15 cells;
  - it lies inside [0,V]^2;
  - its exact open chord on the line y = 2s is 4377241643/5064393750 = 0.864317006.
- The identity 2A + 3l = 4 + 5w - 4w^2 holds; this matches Lemma F in the H16 audit. At w0 = 5479/5000, f(w0) - V = 1809/6250000.
- f is decreasing for w > 5/8, and w(5.8 deg) >= 1.095937006. Hence f(w) - V <= -2.266545e-4 < -2.26e-4 for every w >= w(5.8 deg).

## 6. Author's weakest steps

- (1) UG1 gap bound: proved.
- (2) M1 averaging: proved exactly; zone information cannot raise the exact values.
- (3) Separability:
  - WB and KW are separable.
  - ZB and ZC are separable, plus the constraint |D| <= 9, which is irrelevant here because the deficits are zero.
  - K3's atoms are band phases.
  - PC is not separable, but R45-type relaxations satisfy it.
- (4) Rule encodings: re-derived; FC1b is valid; T12-RC is handled over whole orthants.
- (5) Enclosure directions: correct, with O2 at exactly 45 deg.
- (6) Corollary (ii): GAP, repaired exactly (O1).

## Reproduction

- Command: from teams/team-a/runs/20260924-06/xaudit-area-scope/ run sh ./xa_final_checks.sh (stdlib only, never -O, about 5 minutes).
- It prints XA KERNEL SELFTEST PASS, then XA M1, M1X, UG, M3 and MAP CHECK PASS.
- Logs: xa_full.log and xa_final_checks.log. Floats are only in disc/ (HEURISTIC).
- Hashes (sha256 prefix): xa_kernel c44546fe, xa_geom be782dea, xa_map 3b569896, xa_m1 bb4e0d77, xa_m1x 4563a0b3, xa_ug 4a036339, xa_m3 9b1459a3.

## Coverage and remaining gap

- No change to coverage. The bounds stay 461300/99853 < s_17 <= U. G is unresolved, and E1 is never excluded.
- The producer's decision (b), "no area round now", is supported by exact obstructions:
  - period-s band measures (R45);
  - ALL period-s measures on uncovered points of U1, TP0 and TP1 (M1 plus my M1-X);
  - corner atoms at s' = 993/1000;
  - line coupling.
- Still open:
  - general measures at unit-type periods s' (the producer has only a HEURISTIC float game);
  - pointwise or joint certificates (R1/R2).
