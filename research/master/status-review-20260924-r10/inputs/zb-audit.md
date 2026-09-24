<!-- Materialized by the Team A spawner from the worker's structured final output (wf_53dad7be-c5f). -->

# Result — xaudit-rd-zone-2 (non-author)

## Verdicts

- **ZB-THM**: SOUND. Re-derived from the definitions (AUDIT_ZB.md): Lemma P0, CH, Z/Z', C, WB-A, Theorem ZB and the orthant lemma. The three flagged steps are correct: the exceptional squares E cost one term each via N_p >= 0; non-zone squares of tilt <= T_z are handled at their own tilt (l_s decreasing, so zone intervals nest, and w(t) <= w(T_z) <= w*); the min(k,9+j) reduction holds because bound is non-negative and non-decreasing. Lam's strict inequality and drop_bins (coverage re-checked) are sound. T_z = 25/2 admissibility and WB-A were checked exactly by my own code, with safe rounding directions. Remark: Lemma CH's 'iff' fails at t = 0 at the two supporting offsets, which only adds a null set (Z' and ZB are a.e. statements).
- **ZB-1EXC-9**: SOUND. Orthant (21/2; 9^16) with WA: deficit sum 0.994 < 1, checked with my own certified bins. All WA bins on [0,10.5] were certified independently, including WA [8,9] at 451/500 with 306,744 leaves (minimum accepted leaf 0.90200000045; float minimum 0.9020647). The orthant needs theta_WA > 0.90125 on [0,9]. E1 lies outside the orthant.
- **ZB-2EXC-9**: SOUND. Orthant (39/4,39/4; 9^15) with WA: deficit sum 0.974 < 1 using my own certified bins (WA [0,9] at 451/500, [9,9.5] at 437/500, [9.5,9.75] at 107/125).
- **ZB-1EXC-9.5**: SOUND. Orthant (99/10; (19/2)^16) with WB: deficit sum 0.995 < 1. My own certification covers WB [0,9.5] at 447/500 (96,371 leaves; the [9,9.5] bin alone has 70,800) and [9.75,9.9] at 853/1000. The orthant needs theta > 0.893625; the float minimum is 0.89677.
- **ZB-KTABLE**: SOUND. All 60 orthants of spec_ZB.json are excluded by my own checker with my own certified bins (WA 23 bins, 413,869 leaves; WB 18 bins, 186,678 leaves). 38 of the 60 are not contained in a run-03 cube (Z95, K3-K8). The minimum y_1 is 9.5 > 9.026, so every orthant reaches outside the CM9 cube. The example staircase values (21,19,17,16,14,11.75,10.5) are confirmed. Wording note: the 'x in {...}, k, e' phrase means exactly the 60 listed orthants, not every combination. The run-03 cubes it compares against are themselves candidates.
- **KERNEL-REPLAYS**: SOUND. The logs match the claim: all 31 run-03 certificate bins have a second-kernel AGREE line (matched by leaf hash), and 40 of the 41 used run-04 bins have a third-kernel AGREE line, the exception being WA [8,9]. For information only, I ran the producer's kernel3 on a copy for two bins and it reproduced AGREE. Scope: kernels 2 and 3 replace only the area routine and reuse rdz_cert's search tree, tangent bounds and Lemma IR code, so they are arithmetic replays. My independent certification now covers all 41 bins, including WA [8,9].
- **WITNESS-E1**: SOUND. E1 was taken from git 49d4f23 (sha256 identical to the producer's copy). Exact checks: unit rotations, containment in [0,V]^2, pairwise disjoint interiors by separating axes, 7 tilts above 1/64 rad (39.805 x6 and 36.624 deg). It lies outside all 60 orthants. S_WA = 15.099128 and S_WB = 15.099491, both <= 16, computed by my own Green kernel.
- **WITNESS-REJECTED-18-19**: SOUND. Strengthened: an explicit square with u = u_below(19) (tilt rigorously in [18,19] deg) and centre (133795539/10^8, 2064963/1562500) has exact I_WA = 0.3239711 < 81/250. The rejection is therefore a true negative. The producer's quoted float value 0.32402 was not the minimum. My certifier also fails near this point at 81/250 and passes at 39/125.
- **WITNESS-R45**: SOUND. Every band cell is at L1 distance >= d from the gap centre, and d^2 = 13638249/25000000 > 1/2. So the open 45-degree unit square there misses the band set, giving m_W(45) = 0 for every band weight.

## Report

xaudit-rd-zone-2 (run 20260923-04): non-author audit of TEAM-A-R04-RDZ2-ZB (worker rd-zone-2)

Everything checks out. All six claimed statements and all three witnesses are SOUND. No objection is left open. I checked them two ways: a written re-derivation of the proofs, and a fully independent exact certification of every certified bin the claims use.

**Scope and pinning.** The producer's run-04 files are not committed (HEAD 170bfec; `r04/` and `claim_zb.json` are untracked, `RD_ZONE2.md` is modified). I pinned what I audited by sha256 prefix:
- RD_ZONE2.md `dfcf9f43ddad8352`, claim_zb.json `f5393fb6eb0cc3f2`
- spec_ZB.json `8030db1ba65e0799`, spec_curves.json `b9a0b38adc07a1c0`
- weights: WA `e8d07a7b897e0019`, WB `3b9cc85e16a6a7cc`
- code: rdz_cert.py `8884761e2cb7a197`, rdz_kernel.py `340120168328a9e5`, rdz4_kernel3.py `8f5879ad15c54153`

Nothing in the claims depends on CM9, WP147, F15, RC1 or any candidate result. G is still unresolved.

**Domain.** Every admissible packing of 17 closed unit squares in [0,L]^2 with L <= V = 11689/2500. Interiors are disjoint and boundary contact is allowed. Unsigned tilts lie in [0,45] deg, all tilt conditions are closed, and the tail `1/64rad` means tilt <= 1/64 rad exactly. Parameters: s = 3937/4000, T_z = 25/2.

**1. Proof re-derivation (full text in AUDIT_ZB.md).**
- I re-derived Lemma P0 (including E_W N_p(Q) = I_W(Q)), Lemmas CH, Z/Z', C and WB-A, Theorem ZB, the orthant lemma, Lemma IR and the symmetry reduction.
- Theorem ZB holds as stated, including the three steps the author flagged:
  - The squares above T_z enter only through N_p >= 0, so each costs exactly one extra deficit term.
  - Non-zone squares of tilt t <= T_z are handled at their own tilt. Because l_s decreases, the zone intervals for t sit inside those for T_z, and w(t) <= w(T_z) <= w*.
  - Keeping only the min(k, 9+j) largest terms is valid because bound is non-negative, non-decreasing, and zero at tilts <= 1/64 rad.
- The strict inequality in Lam(y) = min{theta_b : a_b < y} is right, and drop_bins is sound: only coverage of [0,y] by the remaining bins is needed, and that coverage is re-checked.
- All rounding goes the safe way. The T_z check uses an upper bound on w and a concavity argument; its exact margin g - s = 0.0005 is small but positive.
- One precision remark, not a gap: at t = 0, Lemma CH's "iff" fails at the two supporting offsets. Lemma Z' and ZB only claim "for almost every phase", so this adds a null set and changes nothing.

**2. Independent exact computation (own Fraction code, nothing imported from the producer).**
- My kernel (`xa_kernel.py`) computes the band integral by Green's theorem, with a closed-form second antiderivative per sub-row. That is a different method from all three producer kernels. It also has its own pi bracket (Euler's formula), its own atan brackets, and its own half-angle parametrisation of the tilt bins.
- The kernel was validated before use: it agreed exactly (exact equality of fractions) with a brute-force clipping reference on 40 polygons, and it is exactly invariant under translation, reflection and quarter-turn.
- I ran my own branch and bound (`xa_cert.py`, `xa_run.py`) over an 8x8x8 chunk grid, exactly tiling the heavy chunks into sub-chunks.
- **Result:** all 41 used bins are certified at the producer's theta values: WA 23 bins (413,869 leaves), WB 18 bins (186,678 leaves).
- This includes WA [8,9] at 451/500, the bin that had only the primary kernel before: 306,744 leaves, minimum accepted leaf value 0.90200000045. A float search puts the true minimum at 0.9020647 (heuristic only).
- **Orthants:** my own checker (`xa_profile.py`) confirms all 60 orthants are excluded, with deficit sums equal to the producer's (0.994, 0.974 and 0.995 for the three headline orthants). 38 of the 60 are not contained in a run-03 cube, and every orthant has y_1 >= 9.5, so each reaches outside the CM9 cube.
- **Sensitivity:** the (21/2; 9^16) orthant needs theta_WA > 0.90125 on [0,9]; the certified value is 0.902.

**3. Controls and witnesses (all exact).**
- **E1:** taken from git 49d4f23, same sha256 as the producer's copy. I confirmed exact unit rotations, containment in [0,V]^2 and pairwise disjoint interiors by separating axes: it is an actual packing at V. It lies outside all 60 orthants. Theorem WB holds for it: S_WA = 15.099128 and S_WB = 15.099491, both <= 16, matching the producer's figures.
- **Rejected bin [18,19]:** there is an explicit square with tilt rigorously in [18,19] deg and exact I_WA = 0.3239711 < 81/250. So the certifier's rejection was a true negative, not a resolution failure.
- **R45:** d^2 > 1/2, so the 45-degree square at the gap centre misses the band set and m_W(45) = 0 for every band weight.
- **Extra controls:**
  - Squares from the producer's covering witnesses are consistent with every certified bin (minimum slack 0.030).
  - Negative controls behave as they must: (43/4; 9^16) gives 1.036, so it is not excluded.
  - My certifier fails near the counterexample at 81/250 and passes at 39/125.
  - The producer's stored tangent enclosures are all outward under my brackets.

**4. KERNEL-REPLAYS.** The logs are consistent with the claim: all 31 run-03 bins have a second-kernel AGREE line, and 40 of the 41 used run-04 bins have a third-kernel AGREE line, the exception being WA [8,9]. For information only, I ran the producer's kernel3 on a copy for two bins, and it reproduced AGREE. One scope remark: kernels 2 and 3 replace only the area routine and reuse the producer's own search tree, tangent bounds and Lemma IR code. They are arithmetic replays, not independent certificates; my certification now independently covers all 41 bins.

**Replay.** Run `./xa_final_checks.sh` (log: `xa_final_checks.log`). Re-certifying from scratch takes about 45 CPU minutes: `xa_run.py` on `jobs_P1.txt` and `jobs_P2.txt`, repeated until complete.

**Files.** The harness refused the full REPORT.md write. This text is the full report; REPORT.txt only points to it, and the REPORT.md in the directory is a stale "IN PROGRESS" skeleton that should be replaced with this text.

**Remaining gap.** The profile orthants cover nothing with tau_1 > 22 deg, and an unbounded exceptional square is out of reach of this route (R45). G, the lower bound 147/32 and E1 are unchanged.
