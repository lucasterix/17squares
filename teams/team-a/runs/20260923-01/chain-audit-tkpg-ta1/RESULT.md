<!-- Materialized by the Team A spawner from this worker's structured final output (workflow run wf_6460ae73-908). The harness refused some workers' own report-file writes; the text below is the worker's, verbatim. -->

# Result — chain-audit-tkpg-ta1

## Summary

# Fresh adversarial audit of TKPG and TA1 (worker chain-audit-tkpg-ta1)

NOTE FOR SPAWNER: the harness refused the final write of REPORT.md ("subagents should return findings as text"). The REPORT.md on disk is the early skeleton, still marked IN PROGRESS. Please materialize this text as REPORT.md. Proofs are in AUDIT_PROOFS.md and the exact checkers are in check_task*.py; those were written successfully.

- **Claim ID / approach family:** audit of the inherited claims TKPG and TA1.
  - TKPG covers the token structure, the pinned full-row cores and the contained-interval gap lemma.
  - TA1 covers the two-angle footprints.
  - Both are in archive/packing17_proof_7pc6f5x7/responses/master-parallel-20260922/TOKEN_STRUCTURE.tex.
  - Worker chain-audit-tkpg-ta1, Team A run 20260923-01, wave 2.
- **Producer and immutable base commit:** TOKEN_STRUCTURE.tex has sha256 4fd26bc29bda...9ef33b.
  - It is byte-identical at c317736, at 8a8f82d (the wave-2 input) and at HEAD 479b329.
  - It already contains the master's repair E ⊂ [0,L] of lem:gaps.
- **Status:** audit complete.
  - TKPG is SOUND.
  - TA1 is SOUND.
  - cor:thirteen is SOUND in exact form (w > 121/100; the safe decimal is > 13.8259 deg).
  - I found five presentation or interface repairs. None of them is a gap in a proved statement.
  - There is no new candidate claim.
- **Domain:** an admissible packing of 17 unit squares in [0,L]^2 with L <= V = 11689/2500.
  - The container is enlarged to V; this preserves admissibility, tilts and cores.
  - Fifteen selected squares have unsigned tilt <= 1/64 rad. The two remaining squares have arbitrary orientation.
  - s = 3937/4000, d = V-4s, gamma = V-4, D = s+d.
  - Interiors are disjoint and boundary contact is allowed.
  - Chords are open interior chords, so a chord on a supporting line is empty.
  - A phase is generic when no probe equals a core endpoint.
- **Dependencies:** none. RP3, RP4, MP6, MP7, TEAM-A-R01-STRUCT and RP4O1 are not used. STRUCT appears only as a downstream consumer in Task 5.

## Verdicts

- **Chord profile:** the trapezoidal profile is exact, and {chord > z} has length f_z = w - z(w^2-1) because sin 2t = w^2-1. **SOUND.**
- **Core lemma:** if s <= ell(1/64), the open core lies in int Q and every line through it meets Q in a chord of length >= 1. The key identity is w*ell = 1-(w-1)^2(w+1). **SOUND.**
- **Probes:** at a generic phase there are exactly four probes. The column counts are (4,4,4,3), and the unoccupied cell has product form (kappa(a), lambda(b)). **SOUND.**
- **thm:tokens:** **SOUND.** An exhaustive check on small boards found 0 violations; for n=4, |A|=|B|=2 it has 104 configurations.
- **Pinned positions:** p lies in [ks, ks+d] and q in [rs, rs+d]. **SOUND.**
- **lem:gaps (repaired):** **SOUND.** The unrepaired wording is false: E = (10,11) with L = 9/2 is a counterexample.
- **cor:pin:** **SOUND.**
- **TA1:** proof steps S1-S8 re-derived. **SOUND.**
- **Correction 4:** TA1 uses the actual signed orientation difference Delta, so it is consistent.
- **cor:thirteen:** **SOUND** in exact form. The decimal 13.826 overstates the threshold.
- **AH1/CF1 (courtesy check, outside the assigned objects):** **SOUND.**

## Proof

My own derivations are in AUDIT_PROOFS.md. The TA1 chain:

- **S1.** A_i is exactly the open set where the vertical chord exceeds gamma. It has length f_i and is centred at x_i.
- **S2.** At a generic probe a+ks in A_i, a full column would carry five disjoint open chords of total length > 4+gamma = V. Hence kappa(a) = k.
- **S3.** f is decreasing on [1, sqrt2] because 2*gamma > 1. Its minimum sqrt2 - gamma exceeds d because 7071^2 < 2*5000^2. The complement of J in (0,V) consists of closed pieces of length exactly d, so A_i meets J.
- **S4.** A_i cannot meet two bands: that would force kappa = k near s from below and kappa = k+1 near d from above. Hence A_i ⊂ [k_i s, (k_i+1)s+d].
- **S5.** |T_i| >= min(h, f_i - d), by a four-case check.
- **S6.** If F > D and k_1 != k_2, then T_1 and T_2 are disjoint with lengths summing to more than h, which is impossible. So k_1 = k_2.
- **S7.** |x_1-x_2| <= D - F/2 and |y_1-y_2| <= D - F/2. The row bound needs no assumption on F.
- **S8.** By SAT, the half-width sum is (1+W(Delta))/2 on every branch. Hoelder with ||n||_1 = w_i gives ||dz||_inf >= p_12.

## Reproduction

Run from teams/team-a/runs/20260923-01/chain-audit-tkpg-ta1/. The command ./run_all.sh uses /opt/homebrew/bin/python3 -B with no -O and takes about 20 s. Expected output:

- check_task1_constants.py: SUMMARY 38/38 PASS
- check_task2_tokens_gaps.py: SUMMARY 15/15 PASS
- check_task3_ta1.py: SUMMARY 14/14 PASS
- check_task4_controls.py: SUMMARY 19/19 PASS
- check_task5_interfaces.py: SUMMARY 8/8 PASS

Scope of the computations:
- **COMPUTED_RIGOROUS (exact):** constants, identities, tight configurations and interface constants.
- **COMPUTED_RIGOROUS for those sizes only:** the small-board tokens check.
- **COMPUTED (supplementary):** the gaps/band grids and the p_12 sample.

Enclosures:
- square roots via isqrt;
- sin, cos and atan via Leibniz brackets with the monotonicity of the terms asserted;
- pi via Machin;
- degree thresholds are rounded in the safe direction.

sha256 prefixes: kernel.py 024e4e715035, check_task1 3f913f120498, check_task2 920c853eb24f, check_task3 71cb35f478c9, check_task4 fa1a56cd144f, check_task5 82394db7b733, AUDIT_PROOFS.md a6249e1b8d85, run_all.sh 5a2f783dfc4d.

## Adversarial checks

**Constants and rounding.**
- The core-side window is razor-thin. The core lemma needs s <= ell(1/64); the Taylor margin is exactly 451/196608000, about 2.3e-6. The inequality gamma+d < sqrt2 needs s > (2V-4-sqrt2)/4; that margin is about 3.39e-6.
- eps = sqrt2-gamma-d > 339/25000000.
- The cor:thirteen margins are 437863/6250000 and 152221/3025000000.
- The threshold angle t* lies in (13.8259955, 13.8259956) deg.
- SC1's rounded bounds 2.40 and 18.19 deg are safe; the exact values are 2.40009 and 18.1904.

**Negative controls.**
- E1 has L < V by 6.99e-5 and exactly 10 near-axis squares (indices 1,2,6,9,10,11,12,14,15,16). It is outside the class and is not excluded.
- Team B's exact rational packing at L = V (commit 49d4f23) also has 10 near-axis squares.
- PAIR-WITNESS uses distinct columns and has F < D, consistent with TA1.
- In N1, f_2 - d = 67403/4851125000.
- At s' = 12303/12500, gamma+d' > sqrt2 and f_2 < d', so TA1's step S3 genuinely fails there. TA1 is claimed only at s.

**Tightness.**
- lem:gaps is tight: the gap (j, j+gamma) is realised for every j.
- The pinned endpoints p = js and p = js+d are exact.
- p_12 is attained by exactly touching pairs (3136 pairs tested).
- ALT1 is attained exactly:
  - square 1 has tilt 2*atan(1/9);
  - f_2 = D - f_1, with t_2 given by the intermediate value theorem;
  - T_1 = (d, f_1) and T_2 = (f_1, s) abut;
  - the two squares are disjoint and inside the container.
- ALT2 is attained in the limit:
  - both squares have the same tilt and orientation, touch along the diagonal, and w* ≈ 1.2100382 solves f(w)+1/w = D;
  - a Pythagorean frame (2614,317) with 0 < w - w* < 3e-7 satisfies every TA1 premise exactly, with slack 5.4e-7;
  - so 121/100 is within 4e-5 of this method's ceiling.
- These near-tight pairs violate 4 pinned rectangles each. This is consistent with SC1, but it is not a check of SC1.

**Correction 4.**
- W(x+y) - W(y-x) = 2 sin x (cos y - sin y) >= 0 holds exactly.
- The master r2 witnesses reproduce: TA1 forces only one large tilt.
- The exact pair (6844/6845, 117/6845), (105/137, 88/137) passes ALT2 with equal signs and fails with opposite signs. So the relative angle is not free.

**Axis-parallel partner.** If one remaining square is axis-parallel, TA1 rules the pair out. ALT2 fails by (3/2)sqrt2 - gamma > 2D - 2, a margin of about 2.03e-5.

**Counterexample attempts, all failed:**
- two bands under a monotone kappa;
- the |T| bound, over 48,060 exact cases;
- ||dz||_inf < p_12 for disjoint pairs, over 2,607 exact pairs;
- the tokens theorem on small boards.

**Disclosure.**
- I did not run or import any producer code.
- Producer JSON files (phase_witness_certificate, nearmiss_N1, altscale_witness, E1, and Team B's rational packing at V) were read only as coordinates.
- I read the old audits only after my own derivations. Agreement with them is not used as evidence.

## Task 5: downstream uses

Each consumer below uses a statement that TKPG or TA1 actually proves:

- **SC1 eq:box:** uses TA1 proof steps S4, S6 and S7. The containment of A' in its row cell is only implicit in the TA1 text (repair 1).
- **SC1 eq:rows:** uses the last clause of cor:pin.
- **SC1 lem:cols:** uses S2, the tokens theorem, cor:pin and S3. The phrase "a < inf T" should read "a <= inf T" (repair 5).
- **SC1 corollary constants and signed SAT:** consistent with S3 and S8.
- **Family C R and A-JOINT myR.py:**
  - the H_m windows come from cor:pin plus lem:gaps;
  - the chord budgets gamma and gamma+1 follow from the probe counts;
  - kappa is a monotone step function by the tokens theorem;
  - (T1) uses S2 and S3;
  - (T2) uses the master r2 boundary-column lemma, whose identity I re-checked.
- **STRUCT:**
  - section 0 uses probes P3-P5;
  - Theorem X applies lem:gaps, a bare one-dimensional lemma valid on any line (the chords come from STRUCT's own W3/W4);
  - chord >= 1 is P2; f_j is P1; f > d is S3.
- **A-CORE:**
  - (T) and (P) as above;
  - Lemma 2 is TA1's argument;
  - (A) is AH1/CF1, sound by my courtesy check;
  - (S) is SC1, which is outside this audit.
- **A-JX:** inherits the R and STRUCT rows above.

## Repairs

1. State as a lemma that A'_i ⊂ [rs, (r+1)s+d] and |y_1-y_2| <= D - F/2 hold unconditionally, together with the F > D consequences (k_1 = k_2 and A_i in the common cell).
2. In "at most one adjacent gap", the both-gaps case means A contains the whole band and |T| = h.
3. Give cor:thirteen only as w > 121/100 or tilt > 13.8259 deg, never as 13.826.
4. In the claims.json TKPG domain, write "generic phases exclude core endpoints". The remaining squares' supporting lines need no exclusion, because their interior chords there are empty.
5. In SC1 lem:cols, replace "a < inf T" with "a <= inf T".

## Coverage and remaining gap

This audit adds no new exclusion. It confirms the foundation of all fifteen-core results at the official scale. The chain relies on two thin margins:
- gamma+d < sqrt2, by about 1.36e-5;
- s <= ell(1/64), by about 2.3e-6.

TKPG and TA1 exclude nothing outside the fifteen-near-axis class. The branch F <= D survives TA1. The fifteen-core class is not excluded, G is unresolved, and the lower bound on record stays 4.5625.

## Overall

TKPG SOUND and TA1 SOUND. I found no FAILED or REPAIRABLE finding, only five presentation and interface repairs. All five exact checkers pass: 38/38, 15/15, 14/14, 19/19 and 8/8. E1 lies outside the class and is not excluded. The chain depends on two thin margins that must not be perturbed downstream: gamma+d < sqrt2 by about 1.36e-5, and s <= ell(1/64) by about 2.3e-6. G remains unresolved.

### Chord profile and superlevel length f_z = w - z(w^2-1), sin 2t = w^2-1 (TKPG/TA1 input) — SOUND

Own derivation from the two edge inequalities. Exact check for 139 Pythagorean frames (all quadrants and signs, vertical and horizontal chords) at the knots and piece midpoints. Superlevel endpoints are exact. At t=0 the open projection is used.

Evidence: teams/team-a/runs/20260923-01/chain-audit-tkpg-ta1/AUDIT_PROOFS.md, teams/team-a/runs/20260923-01/chain-audit-tkpg-ta1/check_task3_ta1.py

### Core lemma: s=3937/4000 <= ell(1/64); open core inside int Q; chords >= 1 through the core — SOUND

ell' = (c-s)(1-2w) <= 0. The identity w*ell = 1-(w-1)^2(w+1) is checked coefficient-wise. The Taylor margin 451/196608000 has the correct directions and is confirmed by a Leibniz enclosure. s lies in the window (s*, ell(1/64)) of width about 6e-6.

Evidence: teams/team-a/runs/20260923-01/chain-audit-tkpg-ta1/check_task1_constants.py

### Probe structure: four probes, column counts (4,4,4,3), product-form hole (kappa(a),lambda(b)), monotone token indices — SOUND

a-s<0 and a+4s>V. Genericity excludes only core endpoints. At most 4 disjoint chords of length >= 1 fit since V<5. Disjoint cores occupy distinct cells.

Evidence: teams/team-a/runs/20260923-01/chain-audit-tkpg-ta1/AUDIT_PROOFS.md

### thm:tokens (one missing index constant; rows constant; full-row columns constant) — SOUND

Own sum-identity proof. Exhaustive enumeration for n=2,3 (|A|=|B| in {2,3}) and n=4 ((2,2),(3,2)) found 0 violations. The abstract theorem allows row-r tokens to jump; the geometry preserves their order anyway.

Evidence: teams/team-a/runs/20260923-01/chain-audit-tkpg-ta1/check_task2_tokens_gaps.py

### cor:packing pinned full-row positions p in [ks,ks+d], q in [rs,rs+d] — SOUND

Index j holds at every generic phase iff (d,s) ⊂ [p-js, p-js+s]. Exact grid test at 204 points including the endpoints plus or minus 1e-9.

Evidence: teams/team-a/runs/20260923-01/chain-audit-tkpg-ta1/check_task2_tokens_gaps.py

### lem:gaps as repaired (E ⊂ [0,L]) — SOUND

Own proof. The repair is necessary: E=(10,11), L=9/2 is an exact counterexample to the unrepaired wording. The bound is tight: (j, j+gamma) is realised for every j. 4000 random exact configurations passed.

Repair / gap: Already repaired in the file at 8a8f82d.

Evidence: teams/team-a/runs/20260923-01/chain-audit-tkpg-ta1/check_task2_tokens_gaps.py

### cor:pin (full-line pinned windows; B x C_l avoided for l != r) — SOUND

Only selected chords strictly inside cores are counted with length >= 1. A remaining square's chord may be empty on a supporting line, which is harmless. The open-set argument extends the statement to all phases.

Evidence: teams/team-a/runs/20260923-01/chain-audit-tkpg-ta1/AUDIT_PROOFS.md

### TA1 thm:twoparameter: F <= D or F + 2 p_12 <= 2D — SOUND

Steps S1-S8 re-derived. The band lemmas were checked on 48,060 exact grid cases. The p_12 per-normal identity and exact touching tight pairs were checked on 3136 pairs. ALT1 is attained exactly; ALT2 is attained in the limit (w* ≈ 1.2100382; a Pythagorean config has slack 5.4e-7).

Repair / gap: Presentation: state A'_i ⊂ [rs,(r+1)s+d] and the F>D consequences explicitly as a lemma, since SC1 and A-CORE use them.

Evidence: teams/team-a/runs/20260923-01/chain-audit-tkpg-ta1/check_task3_ta1.py, teams/team-a/runs/20260923-01/chain-audit-tkpg-ta1/check_task4_controls.py

### Signs and relative angle in TA1 (Correction 4) — SOUND

TA1 uses the actual signed Delta. The identity W(x+y)-W(y-x) = 2 sin x (cos y - sin y) >= 0 holds exactly. The master r2 witnesses reproduce: only one large tilt is forced. An exact pair is ALT2-feasible with equal signs and infeasible with opposite signs, so 2/max w and p_min are valid outer filters, not equivalences.

Evidence: teams/team-a/runs/20260923-01/chain-audit-tkpg-ta1/check_task3_ta1.py

### cor:thirteen (w > 121/100 for one remaining square) — SOUND

The margins 437863/6250000 and 152221/3025000000 are exact. The threshold lies in (13.8259955, 13.8259956) deg.

Repair / gap: Use the exact form or '> 13.8259 deg', never '13.826' (Correction 8).

Evidence: teams/team-a/runs/20260923-01/chain-audit-tkpg-ta1/check_task1_constants.py

### Negative controls: E1 and Team B rational packing at V outside the class; relaxation witnesses consistent with TA1 — SOUND

E1 and the 49d4f23 rational packing each have 10 near-axis squares. PAIR-WITNESS and N1 have F < D. At the s' witness, gamma+d' > sqrt2 and f_2 < d', so TA1 is correctly restricted to s.

Evidence: teams/team-a/runs/20260923-01/chain-audit-tkpg-ta1/check_task4_controls.py

### Task 5 downstream uses (SC1, family C R / A-JOINT, STRUCT, A-CORE, A-JX) — SOUND

Every use matches a proved statement. Uses beyond the displayed TA1 disjunction (eq:box, A-CORE Lemma 2) are proved inside TA1's proof. The boundary-column lemma comes from the master r2 review, and its identity was re-checked. Interface constants were checked exactly.

Repair / gap: Wording: in SC1 lem:cols, 'generic a < inf T' should read 'a <= inf T'. In the claims.json TKPG domain, the genericity condition should read 'core endpoints'.

Evidence: teams/team-a/runs/20260923-01/chain-audit-tkpg-ta1/check_task5_interfaces.py, teams/team-a/runs/20260923-01/chain-audit-tkpg-ta1/AUDIT_PROOFS.md

### AH1/CF1 courtesy check (lem:overlap, cor:connected, thm:anisotropic, cor:unique), used by A-CORE Lemma 1 — SOUND

Own derivations; outside the assigned objects.

Evidence: teams/team-a/runs/20260923-01/chain-audit-tkpg-ta1/AUDIT_PROOFS.md

## excluded_domains_if_sound

Only inside the fifteen-near-axis class (fifteen tilts <= 1/64 rad, L <= V = 11689/2500). Excluded: every pair of remaining squares with F > D and F + 2p_12 > 2D. In particular, both remaining widths w <= 121/100 (both tilts <= 13.8259 deg) is excluded, and so is any axis-parallel remaining square (margin about 2.03e-5). Nothing outside the class is excluded, and E1 (10 near-axis squares) is untouched. The branch F <= D survives TA1; SC1, audited separately, addresses F > D.

## adversary_should_attack

(1) The razor-thin constants. gamma+d < sqrt2 has a margin of about 1.36e-5, and s <= ell(1/64) has a margin of about 2.3e-6. Any downstream change of s or V breaks S3 or the core lemma; the s' witness shows S3 genuinely fails just outside the window. (2) Downstream use of TA1 proof internals rather than its displayed statement: SC1 eq:box and A-CORE Lemma 2, including the implicit containment of A' in [rs,(r+1)s+d]. (3) The boundary-column lemma used by family C (T2). It is in the master r2 review, not in TOKEN_STRUCTURE. (4) Extending the budgets and windows from generic phases to one-sided limits in R/myR and A-CORE (JB). (5) SC1 lem:cols at a = inf T. (6) Any relaxation that treats 2/max w or a free relative angle as an equivalence rather than an outer filter.

## Files written

- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/chain-audit-tkpg-ta1/AUDIT_PROOFS.md
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/chain-audit-tkpg-ta1/REPORT.md
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/chain-audit-tkpg-ta1/kernel.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/chain-audit-tkpg-ta1/check_task1_constants.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/chain-audit-tkpg-ta1/check_task2_tokens_gaps.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/chain-audit-tkpg-ta1/check_task3_ta1.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/chain-audit-tkpg-ta1/check_task4_controls.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/chain-audit-tkpg-ta1/check_task5_interfaces.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/chain-audit-tkpg-ta1/run_all.sh
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/chain-audit-tkpg-ta1/task1_constants.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/chain-audit-tkpg-ta1/task2_tokens_gaps.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/chain-audit-tkpg-ta1/task3_ta1.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/chain-audit-tkpg-ta1/task4_controls.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/chain-audit-tkpg-ta1/task5_interfaces.json
