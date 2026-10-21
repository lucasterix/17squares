<!-- Materialized by the Team A spawner from this worker's structured final output (workflow run wf_6460ae73-908). The harness refused some workers' own report-file writes; the text below is the worker's, verbatim. -->

# Result — xaudit:fourteen-core

## Summary

xaudit-fourteen-core: non-author adversarial audit of family A-14 (worker fourteen-core). The full report is in teams/team-a/runs/20260923-01/xaudit-fourteen-core/REPORT.txt; the harness refused REPORT.md, so the same content went to REPORT.txt as instructed. Producer files were used read-only. No producer code is imported by my checkers; for information only, copies of the producer's checkers were run in the scratchpad and all passed.

VERDICTS
- SOUND: C14-TOK (a,b,d,e,g), C14-TOK (c,h), C14-TOK (f), C14-CHAIN, C14-M1PLUS (Thm 5.1/5.2), M1+ at 1.28 deg, C14-RED15 (Thm 5.4), C14-MAP.
- GAP with exact repair: C14-FOOT and C14-LABELWIT.
- Extra verdicts: R14 direction SOUND; coverage-map claim about Team B's VOIDBUDGET GAP.
- Nothing REFUTED. No claim excludes E1.

KEY RESULTS
1. Hand proof of TOK (c). Suppose token i moves from (k,l) to (k',l').
   - Sorted monotonicity forces K(a1)={x',k} and K(a2)={k',y'} with x'<=k'<k<=y'; rows behave the same way.
   - Holes are (k,x),(x',l) at (a1,b1) and (k',x),(y',l) at (a2,b1).
   - The column sum of row x rises from 6-k to 6-k'. This contradicts nonincreasing columns.
2. Stronger (h). If K changes, a column-moving token has a constant row l* lying in Lambda(b) for every generic b. This removes the producer's enumeration-only gap.
3. Own depth-first-search (DFS) enumeration reproduces 3932 unordered and 1560 ordered patterns, with 0 violations.
4. Objection O1 (C14-FOOT, Thm demand(ii), LLR case).
   - The proof step "R disjoint from both L-intervals, f_R + max f_L <= D" is false at demand level.
   - Counter-configuration: L on band 1 with phases (d,d+0.05), L on band 3 with (d,d+0.2), R on band 2 with (s-0.15,s), K going {1,3} to {2,3}.
   - Exact repair: use the L with the smaller right end, giving f_R + f_Lstar <= D. The stated conclusion is unchanged.
5. Objection O2 (C14-LABELWIT).
   - As written, E_L starts exactly at s. Since f > e, A_L demands label 0 near s, but K = {1,2}.
   - Repaired exact witness: w = 23/20 for all three T squares, placed as A_L=(s,s+f), A_R=(3s+d-f,3s+d), A_S centred on G_2.
   - It satisfies the gamma-level labels, E-level exclusivity, types and walls, with 2e-D = 0.0368 > 0.
6. M1+ replayed with my own kernel (Machin pi, Lagrange remainders).
   - At tau = 32/25 deg: g = 0.73822015, (g+gamma)^2 < 2 with margin 3.93e-4, and s' <= ell_lo with margin 2.6e-7.
   - All 14 quoted C14-MAP rows pass, and each is the grid maximum.
7. Chain margins: 9.687e-4 and 1.167e-3. The CONDITIONAL label is over-cautious, since only inherited-audited FC1 is used and I re-derived the parts it needs.
8. Objection O3 (coverage map). FRAME and HALFVOID are correct by area. VOIDBUDGET's count argument covers only m2 = 0.
   - With k = 2 and (m1,m2) in {(0,11),(0,12),(1,11),(2,10)}, Cor. 5's inequality holds.
   - Whether any C14 packing realizes this is open. It affects bookkeeping only, never an exclusion.
9. Controls.
   - E1 at U and Team B's E1 at V each have 10 tilts <= 1/64 (not in C14) and 7 tilts > 1.28 deg and > 3.1 deg.
   - PAIR-WITNESS and NCORE_r1 violate the hypotheses of Thm 5.4.

REPLAY (from the audit directory)
- /opt/homebrew/bin/python3 xa_enum.py prints XA_ENUM PASS
- /opt/homebrew/bin/python3 xa_witness.py prints XA_WITNESS PASS
- /opt/homebrew/bin/python3 xa_reductions.py prints XA_REDUCTIONS PASS
- /opt/homebrew/bin/python3 xa_controls.py prints XA_CONTROLS PASS

REMAINING GAP: the two-hole regime of C14 (t_mid > 1.28 deg outside the tables) is open.

### C14-TOK (a,b,d,e,g) — SOUND

Re-derived from the definitions: counts, nonincreasing indices (drop at most 1), sorted-index monotonicity via mu_j, the column sum 24 - kappa1 - kappa2, full-row constancy, the fixed criterion p in [ks,ks+d], and constancy when Lambda (or K) is constant. (d) depends on (c), which I proved by hand.

Evidence: teams/team-a/runs/20260923-01/xaudit-fourteen-core/REPORT.txt

### C14-TOK (c,h) — SOUND

My own DFS enumeration allows any index drop, a superset of the true model. It reproduces 3932 unordered and 1560 ordered patterns, with 0 violations of (c), (h) and a stronger (h'). Hand proof of (c): the column sum of row x at b1 rises from 6-k to 6-k'. Hand proof of the stronger (h): if K changes, some mover has a constant row l* in Lambda(b) for every b.

Evidence: teams/team-a/runs/20260923-01/xaudit-fourteen-core/xa_enum.py, teams/team-a/runs/20260923-01/xaudit-fourteen-core/xa_enum.json, teams/team-a/runs/20260923-01/xaudit-fourteen-core/REPORT.txt

### C14-TOK (f) negative — SOUND

Own exact replay. The 14 squares are interior-disjoint in [0,4]^2. For every open generic interval, all integer probe indices were tested at two rational points. K={0,3} before 6463/8000 and {1,3} after; Lambda={0,2} before 1343/1600 and {0,3} after. Cells are distinct at all representative pairs.

Evidence: teams/team-a/runs/20260923-01/xaudit-fourteen-core/xa_witness.py

### C14-FOOT — GAP

All sub-statements re-derived, including the exact w+f-2=(w-1)(2-gamma-gamma*w) and delta0=1347/320000. The proof of Thm demand(ii), LLR case, falsely asserts that R is disjoint from both L-intervals and that f_R+max f_L<=D. The label constraint forbids only a triple overlap.

Repair / gap: Counter-configuration to the proof step (demand level, monotone K): L on band 1 with phases (d,d+0.05), L on band 3 with (d,d+0.2), R on band 2 with (s-0.15,s); f-d values 0.05, 0.2 and 0.15. Repair: take the L with the smaller beta; then (s-alpha_R)+(beta_min-d)<=h gives f_R+f_Lstar<=D. The stated conclusion (some pair f_i+f_j<=D) is unchanged. LRR is symmetric.

Evidence: teams/team-a/runs/20260923-01/xaudit-fourteen-core/REPORT.txt

### C14-CHAIN — SOUND

The FC1 parts used were re-derived: box lemma, chain inequality with end cost at least 1, and existence of a five-chain via interval-graph perfectness. Own exact margins: 2+2sigma+1/sqrt2-V = 9.687e-4 and 2+sigma+2/w(11.7deg)-V = 1.167e-3. The CONDITIONAL label is over-cautious. The side remark about FF1 condition (C5) was not audited.

Evidence: teams/team-a/runs/20260923-01/xaudit-fourteen-core/xa_controls.py

### C14-M1PLUS (Thm 5.1, 5.2) — SOUND

Re-derived: four probes per phase at scale s'; 16 fixed tokens; walls p>=iota'; separation with both normal families (H1 excludes the near-vertical normal; the near-horizontal one gives dp>=sigma'=1-d'*tau_hi, using sin theta<=tau_hi); chaining; G'_k nonempty by H3; component lengths g_wall and g_int.

Evidence: teams/team-a/runs/20260923-01/xaudit-fourteen-core/REPORT.txt

### M1+ — SOUND

Own kernel (Machin pi, Lagrange remainders) at tau=32/25 deg and s'=977423/10^6: s'<=ell_lo (margin 2.6e-7), H1-H3 hold, g=0.73822015, and (g+gamma)^2<2 (margin 3.93e-4). E1 controls are consistent (7 tilts above 1.28 deg).

Evidence: teams/team-a/runs/20260923-01/xaudit-fourteen-core/xa_reductions.py, teams/team-a/runs/20260923-01/xaudit-fourteen-core/xa_kernel.py

### C14-RED15 (Thm 5.4) — SOUND

Re-derived: one non-full column with kappa nondecreasing; the transposition via the column sum and full-row constancy; single-band footprints using f>d' and f<=1<D'; disjoint phase sets contradict 2f(W)>D'; the same-cell step contradicts f(W)+1/W>D'. TA1-level witnesses (PAIR-WITNESS, NCORE_r1) fail the hypotheses.

Evidence: teams/team-a/runs/20260923-01/xaudit-fourteen-core/REPORT.txt

### C14-MAP — SOUND

All 14 quoted rows (tau from 0.90 to 3.10) replayed exactly with my own kernel: s' valid, H1-H3 hold, and f(w_hi(T16))>g or all excluded. The Thm 5.4 inequalities hold at W=w_hi(T15), and every next 0.01 value fails. Monotonicity justifies checking the endpoints only. Minor: the remainder description is table-relative; for example T16(1.29)=44.14.

Evidence: teams/team-a/runs/20260923-01/xaudit-fourteen-core/xa_reductions.py, teams/team-a/runs/20260923-01/xaudit-fourteen-core/xa_reductions.json

### C14-LABELWIT — GAP

As written, the witness satisfies only the E-level labels. Its E_L starts exactly at s, and f>e for every w>1, so A_L demands label 0 near s while K={1,2}. This violates Prop. labels, which the proposition cites for the gamma-level footprints.

Repair / gap: Repaired exact witness with w=23/20 for all three: e=1759619/2000000, f=932119/1000000, A_L=(s,s+f), A_R=(3s+d-f,3s+d), A_S=(2s-y-g,2s+d+y+g) with y=(e-d)/2 and g=(f-e)/2, E intervals centred. Checked exactly: types, gamma-level labels in {1,2}, at most two users per label, E exclusivity, E measures, walls, 2e-D=0.0368>0. The conclusion survives.

Evidence: teams/team-a/runs/20260923-01/xaudit-fourteen-core/xa_controls.py, teams/team-a/runs/20260923-01/xaudit-fourteen-core/xa_controls.json

### extra: R14 direction (Sec. 6, weakest step 6) — SOUND

The limit argument for non-generic band lines is valid (continuous endpoints, finitely many closed windows), and (R3) holds on open sets. The window-cover and budget logic of r14_check.py is correct, but it certifies no claim.

Evidence: teams/team-a/runs/20260923-01/xaudit-fourteen-core/REPORT.txt

### extra: coverage map vs Team B VOIDBUDGET (weakest step 7) — GAP

FRAME and HALFVOID are correct by area, and VOIDBUDGET with k>=3 is impossible by area. The count k=2,1,0 needing 23,35,46 triangles covers only m2=0. With psi*=1.2154422, v0=0.1071894, ve=0.2321894 and at most 12 triangles, the pairs k=2 with (m1,m2) in {(0,11),(0,12),(1,11),(2,10)} satisfy the Cor. 5 inequality.

Repair / gap: Restate: VOIDBUDGET may cover the C14 sub-domain with two all-apex walls at h* and at least 10 untouched clean triangles; nonemptiness is open. This is bookkeeping only; no exclusion is affected.

Evidence: teams/team-a/runs/20260923-01/xaudit-fourteen-core/xa_controls.py

## Files written

- teams/team-a/runs/20260923-01/xaudit-fourteen-core/REPORT.txt
- teams/team-a/runs/20260923-01/xaudit-fourteen-core/xa_kernel.py
- teams/team-a/runs/20260923-01/xaudit-fourteen-core/xa_enum.py
- teams/team-a/runs/20260923-01/xaudit-fourteen-core/xa_enum.json
- teams/team-a/runs/20260923-01/xaudit-fourteen-core/xa_witness.py
- teams/team-a/runs/20260923-01/xaudit-fourteen-core/xa_reductions.py
- teams/team-a/runs/20260923-01/xaudit-fourteen-core/xa_reductions.json
- teams/team-a/runs/20260923-01/xaudit-fourteen-core/xa_controls.py
- teams/team-a/runs/20260923-01/xaudit-fourteen-core/xa_controls.json
