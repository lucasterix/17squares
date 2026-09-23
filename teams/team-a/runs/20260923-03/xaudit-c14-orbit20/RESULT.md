<!-- Materialized by the Team A spawner from the worker's structured final output. -->

# Result — xaudit-c14-orbit20 (non-author)

## Summary

# Audit xaudit-c14-orbit20: non-author adversary of worker c14-orbit20 (family A-14, orbit 20)

(The harness refused the REPORT.md write, so the current report is REPORT.txt. REPORT.md is the early interim stub.)

- Audited claims: TEAM-A-R04-C14O20-LOST, Lemma S1, Lemma S2, Lemma W+, TEAM-A-R04-C14O20-KILL, TILE-PARTIAL (0101,0101), and the E1 negative control. Family A-14 (typed relaxation R14 ^ X14, constant hole orbit {(1,1),(2,2)}).
- Auditor: xaudit-c14-orbit20, Team A run 20260923-03. I did not author any of the audited work.
- Producer files are uncommitted in the worktree (HEAD ef27daf). I audited the files whose sha256 are listed in out/audited_inputs_sha256.txt. The inherited inputs are identical to commit 0b065d6: git diff 0b065d6 is empty for c14-struct-decide/, fourteen-core/ and c14-shards/const-0/, and all 10 witness files have the same sha256 as the const-0 originals.
- Status: audit complete. Nothing here proves G, changes the recorded bound 73/16, or touches E1.

## Verdicts

- **TEAM-A-R04-C14O20-LOST** (producer: COMPUTED_RIGOROUS): GAP, with an exact repair.
  - L1, L3, L4, L5 and the T-T item are reproduced exactly.
  - L2 is wrong as worded. The claim says "14 pairs at each witness", but the true counts are 14/14/13/14 (H1H1 mm/mp/pm/pp) and 13/14/11/13 (H2H2 mm/mp/pm/pp).
- **Lemma S1** (PROVED): SOUND. Re-proved. It also holds on the actual packing E1 at V (45 pairs, min slack 1.495e-5).
- **Lemma S2** (PROVED): SOUND. Re-proved, including alpha slightly below 0. It holds on E1 at V (70 pairs, min slack 1.104e-3). It is not used by any result.
- **Lemma W+** (CONDITIONAL on Fix): SOUND. Re-proved. It is conditional on Fix, i.e. C14-TOK (e),(g).
- **TEAM-A-R04-C14O20-KILL** (CONDITIONAL): SOUND, conditional.
  - My own verifier passes 12 of 12 certificates.
  - The float-only sub-claim "W+ alone does not kill pm/mp" is now exact: 4 exact relaxation points.
  - A record correction is needed (objection O2).
- **TILE-PARTIAL (0101,0101)** (CONDITIONAL): SOUND, conditional. Coverage is incomplete, as the producer states.
  - My own verifier passes 246 boxes and 222,952 leaves.
  - My own exact certified fractions: 0.406250 (pp with swaps) and 0.208008 (pm).
  - The same O2 correction applies.
- **E1 negative control** (COMPUTED_RIGOROUS): SOUND. E1 has 7 tilts > 1/64 by my own rigorous tan bound, so it is not in C14. The same holds for Team B's exact E1 at V.

## 1. Proofs re-derived by the auditor

Conventions: closed unit squares with disjoint interiors, boundary contact allowed, container [0,L]^2 in [0,V]^2 with L <= V = 11689/2500, open chords, generic phases as in FOURTEEN. A-square cores are open axis-parallel squares of side s = 3937/4000 centred at the A-square centre (FOURTEEN Lemma core). The direction of every statement below is "actual packing => condition".

**1.1 Certificate semantics (centred Farkas with interval data).**
- A row is sum_j C_j z_j <= b, where the true C_j and b lie in the computed intervals for every tilt in the box.
- In centred variables delta = z - zeta the row reads sum_j C_j delta_j <= rho, with rho = b - sum_j C_j zeta_j in an enclosing interval.
- Fix multipliers y >= 0 and let S_j = sum_i y_i C_ij, which lies in [S_j^lo, S_j^hi]. Any actual configuration in the box Z satisfies
  -sum_j max(|S_j^lo|,|S_j^hi|) hw_j <= sum_j S_j delta_j <= sum_i y_i rho_i <= sum_i y_i rho_i^hi.
  A positive margin -(sum y rho^hi + sum max|S| hw) > 0 therefore excludes it.
- Spatial splits z_j <= c | z_j >= c cover the parent box.
- A branch is valid only if its children list ALL options of the disjunction. My verifier enumerates the options itself.
- A leaf may use only rows of options chosen on its path, plus the unconditional W2 rows ch:*.

The semantics are sound.

**1.2 Structure of orbit 20** (own computation, xv_verify.py struct).
- With plain W14 bounds (Fix, W1 and W2 chains): X4 = (3693/5000, 7937/8000) U (147339/40000, 3937/1000). Y4 is the same.
- The only live component on each axis is J = [7937/8000, 147339/40000]. It meets the hole bands C_1 and C_2.
- The pieces [0,d] and [4s,V] have length d < sqrt2 - gamma (margin about 1.36e-5, decided exactly), so they are dead.
- C_0 and C_3 = (73827/20000, 3937/1000) lie in X4 exactly.

(B3) for J, with g = 2s:
- Label 1 (A misses C_2): the alternative piece [3s, e_R] has length 29229/40000 = 0.730725 < sqrt2 - gamma <= f. This gives x + f/2 <= 2s + d.
- Label 2 is symmetric: the piece [e_L, s+d] has the same length. This gives x - f/2 >= 2s.
- Label B (A meets both bands): x - f/2 <= 2s and x + f/2 >= 2s + d.

The labels are exhaustive. Cell 0101 means label 1 on both axes. Label 1 forces A to meet C_1, since otherwise A would lie in G_1 n J or in G_2, both of length <= d. So the producer's gloss "meets C_1 and misses C_2" is correct.

**1.3 Inherited rows, re-derived.**
- (B1) Containment: w/2 <= x <= V - w/2, with w_lo taken over the box.
- (B2) Typing: A_i = (x - f/2, x + f/2) lies in J, because every T chord on an X4 line is <= gamma. Four guaranteed A chords of length >= 1 lie on such a line, together with FOURTEEN Lemma gapm. f is decreasing in w on [1, sqrt2], and 2 gamma w_lo > 1 is asserted exactly.
- (TT): separating axis theorem for the closed T square against the other T square. Half-widths are 1/2 and (|n.u'| + |n.v'|)/2.
- Coupled (TC): separating axis theorem for the closed T square against the closed core. The core is in the interior of its A square, so interiors are disjoint. Half-widths are s/2 and s w/2. In coupled mode the core centre is one variable shared by all rows. This is valid because it is the actual A-square centre.
- (ch) W2 applies when the centre boxes force |dY| <= d and give ordered X-boxes. It yields X_b - X_a >= sig0, unconditionally.
- (P) np / m-windows:
  - Either x - w/2 >= E holds, or the poke is strict. A strict poke has depth <= (w - f)/2 = gamma a c < min(a, c), so the line x = E crosses exactly the two edges at the extreme vertex.
  - Lines just outside E are in X4. On them the T chord lies between the chords of the covering cores, with m of them below. So it lies in [m, m + gamma] (rows lo/hi), above the top of core m-1 (lc), and below the bottom of core m (hc). The core ranges are fixed.
  - Pass to the limit along a subsequence with constant m. The edge normals at the extreme vertex are decided by exact signs, since a, c > 0 on every box.
  - The author's weakest step 1 was that covering() uses the W+ boxes. With plain W14 boxes and with W+ boxes, the covering sets at the eight ends are the same four cores (column 0, column 3, row 0 and row 3; checked), so this has no effect here. In any case it is valid, because any four guaranteed covering chords give the same index m for lo/hi and for lc/hc.

**1.4 Lemma W+** (SOUND, CONDITIONAL on Fix, i.e. C14-TOK (e),(g)).
- Take x0 in C_k. Fix gives p_kl <= ks + d < x0 < (k+1)s <= p_kl + s for every occupied (k,l), so the line crosses every open core of column k.
- Each such A square has an open chord J_kl, containing (q_kl, q_kl + s), of length >= 1 (Lemma core).
- The chords are pairwise disjoint and lie in (0,L), which is inside (0,V).
- The core chords are ordered strictly by l, since q_kl <= ls + d < (l+1)s <= q_{k,l+1}, and they are disjoint.
- Hence the J's are ordered in the same way. If J_p lay above J_q while q_p < q_q, then inf J_p <= q_p < q_q + s <= sup J_q <= inf J_p, a contradiction.
- The three inequalities follow by counting unit lengths.
- Combining them with Fix, W1 and W2 is a longest-path computation on a DAG. I compute it with one forward and one backward sweep per line (not Bellman-Ford). My boxes are printed by xv_verify.py struct; for example, top-row cores have Y >= 3 + s/2.

**1.5 Lemma S1** (SOUND).
- Two convex polygons with disjoint interiors are weakly separated by a line parallel to an edge of one of them: 0 is not in the interior of the difference polygon, whose edges are parallel to theirs.
- The owner's normals are +-(cos psi, sin psi) and +-(-sin psi, cos psi) with |psi| <= 1/64, because the normal set is invariant under quarter turns.
- The owner's half-width is 1/2 and the other's is >= 1/2. So 1 <= |n.D| <= |Dx| + |sin psi||Dy| <= |Dx| + |Dy|/64, or the transposed bound.

**1.6 Lemma S2** (SOUND; unused).
- In both frames the half-width of one square along a normal of the other is w~(t - sigma tau)/2, where w~(alpha) = |cos alpha| + |sin alpha| and |tau| <= 1/64.
- For alpha in (-pi/2, pi/2]: w~(alpha) >= cos alpha + sin alpha = (c+a) cos tau' + (a-c) sin tau' >= w_lo(1 - eps^2/2) - |c-a|_hi eps.
- This also covers m down to 1/128, where t can be marginally below 1/64 and alpha marginally negative.
- The A-normal options are as in S1.

**1.7 From the certificates to KILL and TILE.**
- An actual packing of C14^c({(1,1),(2,2)}) with two T squares in cell 0101 (or 0202), with the given signs and with tilts in the box, gives a point of the coupled relaxation plus S1 (plus the W+ boxes for 'wl'), by 1.3-1.6.
- The third T square is dropped, which only weakens the relaxation.
- A verified certificate says no such point exists.
- sym01 is sound. For pair jobs with equal cell and equal sign, relabelling the two T squares maps a packing with tilt pair (t0,t1) to one with (t1,t0). So the swapped image of a certified box is excluded too.
- Likewise a (+,-) box excludes (-,+) with the swapped box, although this is not claimed.

## 2. Exact replays (own code only; sh run_all.sh, about 75 s)

- **xv_verify.py point**, 12 certificates: all pass (XV POINT PASS).
  - 8 aa certificates: 1840-2751 leaves each, min normalised margin 1.146e-4. The only aa disjunction used is aa:12:21.
  - 4 wl certificates: 2419 leaves each, min normalised margin 4.791e-4.
  - No point certificate uses ch, lc or hc rows.
- **xv_verify.py tile** (XV TILE PASS):
  - H1H1_pm: 83 boxes, 60,640 leaves, min normalised margin 1.331e-7.
  - H1H1_pp: 163 boxes, 162,312 leaves, min normalised margin 3.783e-6.
  - Rows used: aa (pairs within the 11 listed), ch, pk (including lc/hc), tc, tt.
- **xv_cover.py** (all boxes lie in [1/128, 41422/100000]^2; coverage incomplete):
  - pp with swaps: 0.406250, exactly 13/32 of the domain.
  - pp without swaps: 0.234375.
  - pm: 0.208008.
- **xv_witness.py**:
  - Positive control of my rows: each of the 8 coupled witnesses is a point of MY original coupled relaxation. It is in the box, the ch rows hold, and all 37 disjunctions are satisfied. Min slack is 1.5751e-4 (pp/mm) or 6.3468e-4 (pm/mp).
  - Each witness lies outside the W+ boxes (9-12 coordinates) and violates aa:12:21 (best slack -0.01280 / -0.01329 / -0.01282).
  - All 10 witnesses, including the 2 decoupled ones, match a verified aa certificate in cells, signs and tilts.
- **xv_lost.py** (independent formulas; a Lipschitz cover instead of the corner test; my own line greedy):
  - L1: cores 12-21 overlap by 0.01224-0.01272 at all 8 witnesses. Cores 01-10 overlap at H1H1 pp/mm (0.01046) and mp (0.00837); 23-32 at H2H2 mp; 10-21 by 0.72 at H2H2 pp/mm/pm.
  - L2: 14, 14, 13, 14, 13, 14, 11, 13 pairs.
  - L3: 4-6 pairs, -0.00885 to -0.00974.
  - L4 infeasible lines (x, y): 632/752, 719/633, 718/484, 752/632, 631/778, 719/633, 631/781, 631/781.
  - L5: complete cover (109-117 boxes).
- **xv_e1.py** (XV E1 CONTROL PASS):
  - E1 (60-digit data): 7 tilts > 1/64 (tan tilt 0.743 and 0.833) and 10 tilts exactly 0.
  - Team B's E1 at V (exact, c^2 + s^2 = 1): 7 tilts > 1/64.
  - On that actual packing: S1 holds on 45 A pairs (min slack 1.495e-5), S2 on 70 pairs (min 1.104e-3), and the line lemma on all 1998 lines.
- **xv_neg.py** (XV NEGATIVE CONTROLS PASS): each tampered certificate is rejected. The tampering: aa certificate relabelled as original, one multiplier divided by 1000, one option deleted, one off-path row, wl certificate without the W+ boxes, shifted tilt point.
- **xv_lp.py** (my own exact simplex):
  - Exact points of R14X+ with wl ONLY at the pm and mp witness tilts, cells 0101 and 0202 (out/lp_point_*.json).
  - Each point satisfies the box, all ch rows and all 37 disjunctions (re-checked by xv_lp.py --check). Each violates aa:12:21 by 0.01637.

Replay:
```
cd teams/team-a/runs/20260923-03/xaudit-c14-orbit20 && sh run_all.sh
```
The expected tails are the PASS lines above. out/e1_rational_at_V.json is `git show 49d4f23:teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json` (sha256 80517f41...).

## 3. Objections (each with derivation and resolution)

**O1. LOST, L2 count.** Resolved: an exact counterexample to the wording, and an exact repair.
- The claim says S1 fails on 14 pairs at each of the 8 coupled witnesses. ORBIT20 says "14 pairs per H1H1 witness".
- My exact counts: 13 at w20_H1H1_pm_coupled, 13 at H2H2 mm and pp, and 11 at H2H2 pm. The producer's own out/wit_analyze.log shows the same counts.
- Repair: "S1 fails on 11-14 pairs (14 at H1H1 pp, mm, mp and H2H2 mp; 13 at H1H1 pm and H2H2 pp, mm; 11 at H2H2 pm)".
- The rest of LOST is reproduced exactly.

**O2. KILL/TILE dependency record.** Resolved by derivation; a record correction is required.
- Both claims cite "C14X.md sections 1-4 (adversary-SOUND)".
- The coupled-mode rows of C14X section 3 (coupled tc, ch, lc/hc) were not covered by that verdict. xaudit-c14-struct-decide/REPORT.txt states that no coupled row occurs in the certificates it used, and that its checker rejects them.
- Every certificate here uses coupled tc. The tile certificates also use ch and lc/hc.
- I re-derived these rows (section 1.3). The separate worker c14r2-kernelA-coupled (DERIVATION.md, candidate) also derived them. So the mathematics stands.
- Correction: the dependency list should read "C14X sections 1-4; coupled rows derived in xaudit-c14-orbit20 section 1.3 and c14r2-kernelA-coupled (candidate)", not "adversary-SOUND".

**O3. KILL, float-only negative.** Resolved by exact computation.
- "W+ alone does not kill pm/mp" rested on a float branch-and-bound.
- out/lp_point_{0101,0202}_{pm,mp}_wl.json are exact points of the wl-only relaxation at those tilts.
- The sub-claim is now COMPUTED_RIGOROUS, and it confirms the author.

No objection to W+, S1, S2, sym01, the B3 labels, the component computation or the certificate semantics. I checked each of the author's weakest steps 1-7 (sections 1.2-1.7 and 2). Steps 5-7 concern discovery results only, and those are not claimed.

## 4. Adversarial checks and disclosures

- My checkers are xv_geom.py, xv_verify.py, xv_witness.py, xv_lost.py, xv_cover.py, xv_e1.py, xv_neg.py and xv_lp.py. They import only each other and the standard library, and they use exact Fractions.
- The sqrt2 enclosure is my own: 14142135623/10^10 < sqrt2 < 14142135624/10^10.
- I read the producer's o20_verify.py, geomq.py, wit_analyze.py, o20_controls.py, e1_control.py and tile_area.py only to learn the row naming and the file formats. I did not run any producer code.
- I did not re-run the float search (claim SEARCH, HEURISTIC as labelled). Its logs show that the 320 runs have minimum L = 4.7071068 > V, so there is no candidate packing to admit.
- Relaxation direction: every row is a necessary condition, and dropping the third T square only weakens the relaxation.
- Negative control: E1 and Team B's E1 at V are outside C14, so no audited statement can contain them. S1, S2 and the line lemma hold on that actual packing.

## 5. Coverage gained and exact remaining gap

- KILL (conditional on C14-TOK (e),(g)):
  - The ten const-0 witnesses of orbit 20 are excluded at their exact tilts, cells and signs.
  - Diagonal A-A separation (S1 on the pair 12-21) is the decisive information that the relaxation lost.
  - W+ alone is not enough at pm/mp; this is now exact.
- TILE (conditional): 0.40625 (pp, with swaps) and 0.208008 (pm) of the tilt domain of the pair (0101,0101) are certified.
- Still open, so orbit 20 is NOT closed:
  - the pair (0101,0101) is incomplete for pp and pm, and mm has not been started;
  - (0202,0202) has not been run;
  - neither have the cross pairs or the 56 distinct-cell triples.
- Everything stays CONDITIONAL on TEAM-A-R02-C14-TOK (e),(g) (candidate, not master-accepted). G is unresolved.

### TEAM-A-R04-C14O20-LOST — GAP

Own exact replay (xv_lost.py and xv_witness.py) with independent formulas: a Lipschitz cover for L5 and my own line greedy for L4. L1 is reproduced exactly: cores 12-21 overlap by 0.01224-0.01272 at all 8. L3 is reproduced exactly: 4-6 pairs, -0.00885 to -0.00974. L4 is reproduced exactly: 484-781 infeasible lines per axis, the same counts per witness. L5 is reproduced exactly: complete cover. T-T separation is exact in the relaxation. The L2 wording is false: the claim says S1 fails on 14 pairs at each of the 8 witnesses, but the true counts are 14/14/13/14 (H1H1 mm/mp/pm/pp) and 13/14/11/13 (H2H2 mm/mp/pm/pp). The producer's own log agrees with my counts. This is a diagnostic claim and excludes nothing.

Repair / counterexample: Counterexample to the wording: w20_H2H2_pm_coupled.json has only 11 S1-violating pairs, and w20_H1H1_pm_coupled.json has 13. Repair: 'S1 fails on 11-14 pairs (14 at H1H1 pp, mm, mp and H2H2 mp; 13 at H1H1 pm and H2H2 pp, mm; 11 at H2H2 pm)'.

### Lemma S1 (A-A separation) — SOUND

Re-proved. SAT for convex polygons with disjoint interiors gives weak separation along an edge normal of one of them. The owner's normals are the quarter-turn representatives with |psi| <= 1/64. The half-widths are 1/2 and >= 1/2, and |sin psi| <= |psi| <= 1/64. As a negative control, it holds on all 45 pairs of tilt <= 1/64 in Team B's exact E1 at V (min slack 1.495e-5).

### Lemma S2 (T vs full A square) — SOUND

Re-proved. The relative angle is t - sigma*tau. w~(alpha) >= cos(alpha) + sin(alpha) on (-pi/2, pi/2], which also covers m >= 1/128 with t marginally below 1/64. The bound (c+a)cos(tau') + (a-c)sin(tau') >= w_lo(1 - eps^2/2) - |c-a|_hi*eps holds. The A-normal options are as in S1. It holds on 70 (T,A) pairs of E1 at V (min slack 1.104e-3). It is unused by the results.

### Lemma W+ (full-chord insets) — SOUND

Re-proved, CONDITIONAL on Fix (C14-TOK (e),(g)), as labelled. Lines in C_k cross every open core of column k. The A chords have length >= 1, contain the core chords, are pairwise disjoint and lie in (0,L). The core chords are strictly ordered by l, so the A chords are ordered the same way. The three inequalities follow by counting. The combination with Fix, W1 and W2 is a DAG longest path, which I recomputed by sweeps rather than Bellman-Ford.

### TEAM-A-R04-C14O20-KILL — SOUND

My own verifier (xv_verify.py) re-derives every row and enumerates the options itself. It passes all 12 point certificates: 8 aa certificates (min margin 1.146e-4, only disjunction aa:12:21, W14 boxes, no W+) and 4 wl certificates. All 10 witnesses match a verified aa certificate in cells, signs and tilts. The witnesses violate aa:12:21 directly. Negative controls reject tampered certificates. The float sub-claim 'W+ alone does not kill pm/mp' is now exact: my exact simplex found points of the wl-only relaxation at the pm/mp tilts, cells 0101 and 0202. The claim is CONDITIONAL on C14-TOK (e),(g). Record correction (O2): the coupled rows (coupled tc, ch, lc/hc) were not covered by the C14X adversary verdict cited as 'adversary-SOUND'. They are re-derived in this audit, section 1.3, and in c14r2-kernelA-coupled (candidate).

Repair / counterexample: Dependency list: replace 'C14X.md sections 1-4 (adversary-SOUND)' with 'C14X sections 1-4; coupled rows derived by xaudit-c14-orbit20 1.3 and c14r2-kernelA-coupled (candidate)'. Upgrade 'W+ alone does not kill pm/mp' to COMPUTED_RIGOROUS (out/lp_point_*_wl.json).

### TILE-PARTIAL (0101,0101) — SOUND

My own verifier passes all 163 pp boxes (162,312 leaves, min margin 3.783e-6) and all 83 pm boxes (60,640 leaves, 1.331e-7). They use rows aa (pairs within the 11 listed), ch, pk incl. lc/hc, tc and tt. My own exact union areas are 0.406250 (pp with label-swap images) and 0.208008 (pm), and every box lies in the domain. The sym01 label swap is sound. The claim is CONDITIONAL on C14-TOK and W+ (Fix). Coverage is incomplete, as stated. The O2 record correction for coupled rows applies.

Repair / counterexample: Same dependency-label correction as for KILL (O2).

### E1 negative control — SOUND

Own check with a rigorous enclosure 1/64 < tan(1/64) <= (1/64)/(1 - 1/8192). E1 (60-digit data) has 7 tilts > 1/64 (tan 0.743 and 0.833) and 10 tilts exactly 0, so the classification is robust. Team B's exact E1 at V also has 7. So neither is in C14, and no audited statement contains them.

