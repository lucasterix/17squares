<!-- Materialized by the Team A spawner from this worker's structured final output (workflow run wf_6460ae73-908). The harness refused some workers' own report-file writes; the text below is the worker's, verbatim. -->

# Result — ff1-manuscript-audit

## Summary

FF1 is SOUND. The manuscript write-up has 3 overclaims against STATUS Correction 5 and is otherwise faithful. sec:complement lists only valid conditions but not the exact complement. The LaTeX is structurally clean but was not compiled (no TeX engine).

The harness refused my write of the final REPORT.md: "Subagents should return findings as text". So the full report text is in `overall` below. The REPORT.md on disk is a stale stub marked IN PROGRESS and should be replaced with that text. I did not write a REPORT.txt workaround. PROPOSED_MANUSCRIPT_EDITS.md, which the brief asked for, was written.

FF1 details:
- I re-derived the proof myself, including FC1's five-chain argument. I tried to break it: fewer than three tilted squares, a tilted square at a chain end, chain in the y direction, δ = 0, t = π/4, lines through box endpoints. None worked.
- The repaired hypothesis σ ≥ b_min is exactly what Step 1 needs. The certified cases have σ − b_min ≥ 0.093.
- My own exact kernel (ff1_replay.py, nothing imported from the producer) reproduces the producer's windows exactly. The window at 8.03° has width 5.8e-5 and at 8.031° has width 2.4e-5. The 8.141° and 8.289° instances also pass.
- The round-ups 8.032°, 8.142° and 8.29° fail, so the thresholds in STATUS and the manuscript are rounded safely.
- The three negative controls fail only condition (C3), as the manuscript says.
- E1 is not excluded: it has 7 tilts above 1/64 rad and a largest tilt of about 39.8°.
- A sample of 15,738 exact chord tests over 258 rotations found 0 violations (sample only, not proof).
- Two minor corrections: FF1's registry dependency should name FC1's chain-existence argument, and the old audit's side remark about b ≥ 4° is false at exactly 4°. Neither has any effect.

Manuscript: all 44 numerical constants replay exactly. The three overclaims, all against Correction 5:
- the sampled 0.0115 margin is called the "true separation slack … in the supremum norm" (master's check U1 was never applied);
- a 19,607-pair sample is described as "every pair of admissible centres";
- the heading and opening of sec:samecell say every same-cell configuration is excluded, but only f1+f2 > D is.

The precision gaps are M6–M15 in the edits file; the most substantive is the condensed corner-lemma proof, whose source version is correct.

Complement: every condition it states is valid, but it is looser than what was proved and cites the superseded cor:thirteen. The exact complement is:
- (a) exactly two tilts above 1/64 rad with f1+f2 ≤ D;
- (b) exactly three tilts above 1/64 rad with largest tilt above 8.0317°;
- (c) four or more tilts above 1/64 rad with largest tilt above 7.45°;
- each subject to the five-chain inequality.

LaTeX: 0 problems among 72 labels and 178 references.

## Overall

# ff1-manuscript-audit: final report

(Full text follows. The harness refused the REPORT.md write, so this is the deliverable. The REPORT.md on disk is a stale stub.)

**Scope.**
- Objects: FF1, and SOLUTION.tex lines 708-1491, at immutable commit 8a8f82d. git diff against 8a8f82d is empty for all audited files.
- sha256 of the files audited:
  - SOLUTION.tex abaf43c9…17916
  - F1_THEOREM.md 671d6c66…2d92
  - SAME_CELL.tex d935da0b…8a8d
  - TOKEN_STRUCTURE.tex 4fd26bc2…f33b
- Constraints: no web access, no MCP tools, Git read-only, Python standard library only, no TeX engine.
- Independence: the producer and old-audit scripts were read but neither imported nor run.
- Kernel differences: my kernel (kernel_ta.py) uses Euler's formula for π, Lagrange-remainder Taylor bounds, and sin(2x)/2 for the product sin·cos. The producer used Machin's formula and alternating brackets.

## Task 1: FF1 (SOUND)

**Statement audited:**
- Let L ≤ L0 = 11689/2500 and 0 ≤ δ < b ≤ π/4, with interiors disjoint and boundary contact allowed.
- "Tilted" means tilt in (δ, b], and all tilts are ≤ b.
- Take rationals σ ≤ 1/w(δ) and b_min ≤ 1/w(b) with σ ≥ b_min.
- Assume:
  - (C1) 2 + σ + 2b_min > L0;
  - (C2) 5σ > L0 and ρ = L0 − 4σ > 1/2;
  - (C3) the phase window is nonempty.
- Conclusion: no such packing has at most three tilted squares.

**My derivation, step by step:**
0. **Five-chain existence.**
   - The inscribed box of each square has side 1/w, centred at the square's centre.
   - The x-overlap graph is an interval graph, and greedy colouring shows χ = ω.
   - A clique gives a y-chain and a colour class gives an x-chain. Since 17 > 16, a chain of five exists.
   - Consecutive members satisfy p_{k+1} − p_k ≥ (h_k + h_{k+1})/2, with p_1 ≥ w_1/2 and p_5 ≤ L − w_5/2.
1. **Chain pattern.**
   - Each end costs at least 1. Interior near-axis squares cost at least σ, interior tilted squares at least b_min.
   - With k ≥ 1 near-axis interior members the cost is ≥ 2 + kσ + (3−k)b_min ≥ 2 + σ + 2b_min. This uses exactly σ ≥ b_min, and the non-strict inequality is enough.
   - So the chain is A T T T A, and its three T's are all the tilted squares.
2. **Pinning.** p_{2,3,4} lie between 1 + (1,3,5)b_min/2 and L0 − 1 − (5,3,1)b_min/2.
3. **Zone.**
   - The chord is 1/cos t on the flat part and (w/2 − u)/(sin t cos t) on the tip.
   - For u < z(t) the chord exceeds ρ, and ρ < σ ≤ 1.
   - z' = (cos t − sin t)(1/2 − ρw) ≤ 0, so z(t) ≥ z(b). Using a lower enclosure of z is safe.
4. **Four lines.** Put q_k = c + kσ, with c generic: no box endpoint on c + σZ, which satisfies Correction 9.
   - Every near-axis box contains some q_k with 0 ≤ k ≤ 3: indices k ≤ −1 lie below 0, and indices ≥ 4 alone would force q_3 ≤ α ≤ L0 − 1 < q_3.
   - A line carries at most 4 boxes. It carries at most 3 when a tilted chord longer than ρ is on it.
5. **Tilted squares met.** (C3) makes each of lines 1-3 meet a tilted square in a chord longer than ρ.
6. **Count.** 14 ≤ 13, a contradiction. For L < L0, [0,L]² ⊂ [0,L0]².

**Counterexample attempts.** Fewer than three T's, a T at a chain end, a y-chain, δ = 0, t = π/4, lines through endpoints, and T chords on supporting lines all fail to break the proof. A zone sample (258 exact rotations, 15,738 tests, 0 violations) is SAMPLE ONLY.

**Replay with my own kernel (ff1_replay.py, 15/15 as expected):**
- **Producer's rows reproduced:** windows 9.494e-3, 4.746e-3, 1.079e-3, 1.393e-3 and 1.967e-2. The binding pair is always cover against zone 3, and σ − b_min ≥ 0.093 in every row.
- **Certified thresholds:**
  - (1/64 rad, 8.03°): window 5.808e-5
  - (1/64 rad, 8.031°): window 2.41e-5
  - (½°, 8.141°) and (0, 8.289°): pass
- **Round-ups 8.032°, 8.142°, 8.29° fail.** This is the Correction 8 control: 8.29 would be unsafe; 8.03, 8.031, 8.141 and 8.289 are safe.
- **Negative controls:** (½°, 8.4°), (1/64 rad, 8.2°) and (3°, 8°) fail, and only through (C3).
- **Bisection:** 8.2892824°, 8.1416707°, 8.0317081°.
- **Monotonicity in b:** proved analytically — b_min and z both grow as b decreases, the pinned ranges shrink, and (C2) does not depend on b.
- **E1 control:** L < V; 7 tilts above 1/64 rad, above ½° and above 0; largest w = 1.4084. FF1's hypotheses fail for E1, so it is not excluded.

**Label:** PROVED + COMPUTED_RIGOROUS; SOUND.

**Notes:**
- The registry should say that FF1 depends on FC1's chain-existence proof, not just on FC1's statement. I re-derived that proof here.
- The old xaudit remark "for b ≥ 4° we have σ > 1/w(b)" is false at exactly 4°: 1/w(4°) = 0.93693 > L0/5. It has no effect.

## Task 2: Faithfulness of lines 708-1491 (REPAIRABLE)

**Faithful to their sources:**
- sec:fivechain (FC1). One exception: the statement of thm:fivechain omits the chain property that line 890 uses (M6). The [α,β] form is an addition and correct.
- thm:threetilted and cor:threetilted (FF1), which include σ ≥ b_min. Precision gaps: pinning cites the lemma instead of its proof (M7); "every b up to 8.031" needs a one-line justification (M8); z' < 0 should be ≤ 0 (M15).
- sec:twotilts (M1).
- sec:fifteen (TKPG/TA1). Correction 4 is respected. 13.8259° is safe, 13.826° would not be.
- lem:gaps, cor:pin, lem:pinnedcols and cor:samecell (SC1). In lem:pinnedcols the single phase a = inf T is covered by neither case (M10, trivial). In cor:samecell both identities are exact and 2.40°/18.19° are safe.

**Overclaims against Correction 5:**
- **M1 (lines 1443-1445):** "true separation slack ≈ 0.0115 in the supremum norm". This is a floating-point scan of directional gaps at leaf centres. Master's correction U1 was never applied.
- **M2 (lines 1441-1443):** "every pair of admissible centres" describes a sample of 19,607 pairs.
- **M3 (lines 1299-1303, heading and opening):** says the same-cell alternative "is never realised". Only f1 + f2 > D is excluded; same-band configurations with f1 + f2 ≤ D remain open.

**Precision gaps:**
- **M9, lem:corner:**
  - "The chord at u = X contains all the others" does not follow, because that abscissa is not in C_{k+1}.
  - The small-u remark is wrong when X > s − d.
  - The case t = 0 is omitted.
  - The source SAME_CELL.tex has the correct version.
- **M11:** ε_n is undefined.
- **M12:** "1/64 rad = 0.89525°" rounds up (true value 0.8952466°). In "0.98424661…" the last printed digit is rounded up (true value 0.9842466094…); this one is harmless.
- **M13:** "three ways" should be "four ways".
- **M14 (optional):** a provenance note.

**Constants and structure checks:**
- All 44 constants replay (manuscript_constants.py, 0 FAIL).
- 16,120 leaves with minimum width 2^-9, recomputed from the leaf files.

**Corrections 4-10:**
- 4: respected.
- 5: violated (M1-M3).
- 6: respected (M5 adds precision).
- 7 and 10: not applicable to these sections.
- 8: thresholds are safe; the only round-ups are informational decimals (M12).
- 9: satisfied.

## Task 3: sec:complement (REPAIRABLE)

The exact complement of FC1 + M1 + FF1 + SC1 for L ≤ L0, with N = #{tilt > 1/64 rad}:
- (a) N = 2 and f1 + f2 ≤ D, which implies both w > 1.041 (tilt > 2.40°) and one w > 1.2622 (tilt > 18.19°);
- (b) N = 3 and largest tilt > 8.0317°, rising to 8.1416° if at most three tilts exceed ½°, and to 8.2892° if at most three are nonzero;
- (c) N ≥ 4 and largest tilt > 7.45°;
- all subject to the five-chain inequality.

**How the manuscript differs:**
- It omits f1 + f2 ≤ D.
- It uses 8° where 8.031° is certified.
- It uses 0.895° where 1/64 rad is proved.
- It is stated for L < L_B where L ≤ L0 is proved.
- It cites the superseded cor:thirteen and never cites cor:threetilted or thm:samecell.
- The pair-witness sentence is vague. I replayed the witness exactly: the chord sum is 511433/400000 > γ, and y = 59/20 lies in C_2, which is a full row only because the missing row is r = 3.

Every condition it does state is valid, and E1 (class c) satisfies them. Replacement text is M4/M5.

## Task 4: LaTeX structure (SOUND, not compiled)

- 72 labels, 178 references.
- No undefined references or duplicate labels.
- Environments, braces, \[ \] and $ all balance.
- Two forward references (sec:fifteen, lem:chord), both legal.
- cor:threetilted and cor:count are never referenced.

## Replay

Run from the worktree root. Each script is in teams/team-a/runs/20260923-01/ff1-manuscript-audit/ and is run with /opt/homebrew/bin/python3:

| Script | Expected output |
|---|---|
| ff1_replay.py | ALL CHECKS: PASS |
| manuscript_constants.py | 44 checks, 0 FAIL |
| zone_sample.py | 0 violations |
| tex_structure.py | CLEAN |

## Coverage and remaining gap

- No new domain is excluded.
- FF1 now has a fresh non-author audit (SOUND), with a third kernel.
- The write-up needs M1-M5 before promotion.
- The complement is now stated exactly.
- G remains unresolved. FF1's gap is unchanged: four or more tilts above 1/64 rad, or three tilted squares with largest tilt above 8.0317°.
- SC1's own mathematics belongs to sc1-audit.

### T1 FF1 proof and certificate (at most three tilts >1/64 rad [also >1/2 deg, >0], all tilts <= 8.03 deg [cert. to 8.0317 / 8.1416 / 8.2892], L <= V); repaired sigma>=b_min; safe rounding — SOUND

I re-derived all six steps. Five-chain existence: interval graph, chi = omega. Chain pattern A T T T A: this needs exactly sigma >= b_min, and non-strict suffices. Pinning. Zone: tip chord d(cot t + tan t), z' = (cos t − sin t)(1/2 − rho w) <= 0. Four-line cover with generic c: box endpoints excluded, the k <= -1 and k >= 4 cases handled. Count 14 <= 13. My own kernel reproduces the producer's windows. 8.03 and 8.031 pass. The round-ups 8.032, 8.142 and 8.29 fail. The controls fail (C3) only. E1 is not excluded. Monotonicity in b is proved analytically.

Repair / gap: No repair to the mathematics. Registry precision: FF1 depends on the chain-existence argument in the proof of FC1, which I re-derived here. The old xaudit remark that sigma > 1/w(b) for b >= 4 deg is false at exactly 4 deg (the crossover is about 4.1 deg); it has no effect.

Evidence: teams/team-a/runs/20260923-01/ff1-manuscript-audit/ff1_replay.py, teams/team-a/runs/20260923-01/ff1-manuscript-audit/ff1_replay.out, teams/team-a/runs/20260923-01/ff1-manuscript-audit/kernel_ta.py, teams/team-a/runs/20260923-01/ff1-manuscript-audit/zone_sample.py, teams/team-a/runs/20260923-01/ff1-manuscript-audit/zone_sample.out

### T2 manuscript faithfulness, SOLUTION.tex 708-1491 vs FIVE_CHAIN/F1_THEOREM/RESEARCH_LEMMAS/TOKEN_STRUCTURE/SAME_CELL — REPAIRABLE

The mathematics matches the sources, and thm:threetilted includes sigma >= b_min. All 44 constants replay, and the thresholds 7.45, 8.031, 8.141, 8.289, 13.8259, 2.40 and 18.19 are rounded safely. Correction 4 is respected. Overclaims against Correction 5: line 1443 calls the sampled 0.0115 the 'true separation slack … in the supremum norm'; line 1442 says 'every pair of admissible centres' for a 19,607-pair sample; lines 1299-1303 say the same-cell alternative 'is never realised'. Precision gaps: thm:fivechain's statement lacks the chain property used at line 890; the corner-lemma text at 1373-1377 is a non-sequitur and omits t=0; eps_n is undefined; the 0.89525° and 0.98424661 decimals are rounded up.

Repair / gap: Edits M1-M15 in PROPOSED_MANUSCRIPT_EDITS.md, with exact replacement text. M1-M3 are required before promotion.

Evidence: teams/team-a/runs/20260923-01/ff1-manuscript-audit/PROPOSED_MANUSCRIPT_EDITS.md, teams/team-a/runs/20260923-01/ff1-manuscript-audit/manuscript_constants.py, teams/team-a/runs/20260923-01/ff1-manuscript-audit/manuscript_constants.out

### T3 sec:complement exactness given SC1, FF1, M1, FC1 — REPAIRABLE

Every condition stated is valid, and E1 satisfies them. It is not exact: it omits f1+f2 <= D, uses 8 deg instead of 8.031, uses 0.895 deg instead of 1/64 rad, uses L < L_B instead of L <= L0, cites the superseded cor:thirteen, and never cites cor:threetilted or thm:samecell. Its pair-witness sentence is vague. My exact replay confirms the sum 511433/400000 > gamma, but y = 59/20 in C_2 is a full row only because the missing row is r = 3.

Repair / gap: Exact complement for L <= L0, with N = #{tilt > 1/64 rad}: (a) N=2 and f1+f2<=D; (b) N=3 and max tilt >8.0317 deg, with the 1/2-deg and 0 refinements to 8.1416 and 8.2892; (c) N>=4 and max tilt >7.45 deg; each subject to the five-chain inequality. Replacement text is M4/M5.

Evidence: teams/team-a/runs/20260923-01/ff1-manuscript-audit/PROPOSED_MANUSCRIPT_EDITS.md, teams/team-a/runs/20260923-01/ff1-manuscript-audit/manuscript_constants.out

### T4 LaTeX structure (no TeX engine; structural script only) — SOUND

No problems: environments nest correctly, braces and \[ \] balance, $ parity is even per paragraph, and there are no duplicate labels or undefined references among 72 labels and 178 references. Two forward references are legal. cor:threetilted and cor:count are never referenced. This was not compiled.

Repair / gap: A TeX compile is still needed to catch macro-level errors.

Evidence: teams/team-a/runs/20260923-01/ff1-manuscript-audit/tex_structure.py, teams/team-a/runs/20260923-01/ff1-manuscript-audit/tex_structure.out

## excluded_domains_if_sound

FF1 (re-audited): no admissible packing with L <= 11689/2500 has at most three tilts > 1/64 rad and all tilts <= 8.0317 deg (8.03 as registered). Likewise at most three tilts > 1/2 deg with all tilts <= 8.1416 deg, and at most three nonzero tilts with all tilts <= 8.2892 deg. This audit adds no new domain.

## adversary_should_attack

(1) My claim that (C1)-(C3) are monotone in b. It rests on b_min and z(b) both increasing as b decreases, which needs rho > 1/2. It justifies 'every b up to 8.031' without re-certifying each b. (2) The exact-complement list (a)/(b)/(c): whether any audited result (TA1 alternatives, the FC1 count forms for other delta and m) excludes more than I list, or whether I have overstated what FF1's delta = 0 and 1/2-deg instances add. (3) Proposed edit M9: whether the union-of-nested-chords repair of the lem:corner text is itself complete when X > s − d. (4) Proposed edit M4's wording for class (b).

## Files written

- teams/team-a/runs/20260923-01/ff1-manuscript-audit/REPORT.md
- teams/team-a/runs/20260923-01/ff1-manuscript-audit/PROPOSED_MANUSCRIPT_EDITS.md
- teams/team-a/runs/20260923-01/ff1-manuscript-audit/kernel_ta.py
- teams/team-a/runs/20260923-01/ff1-manuscript-audit/ff1_replay.py
- teams/team-a/runs/20260923-01/ff1-manuscript-audit/ff1_replay.out
- teams/team-a/runs/20260923-01/ff1-manuscript-audit/manuscript_constants.py
- teams/team-a/runs/20260923-01/ff1-manuscript-audit/manuscript_constants.out
- teams/team-a/runs/20260923-01/ff1-manuscript-audit/zone_sample.py
- teams/team-a/runs/20260923-01/ff1-manuscript-audit/zone_sample.out
- teams/team-a/runs/20260923-01/ff1-manuscript-audit/tex_structure.py
- teams/team-a/runs/20260923-01/ff1-manuscript-audit/tex_structure.out
