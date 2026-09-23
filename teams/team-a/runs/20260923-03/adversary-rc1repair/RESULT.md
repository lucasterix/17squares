<!-- Materialized by the Team A spawner from the worker's structured final output (workflow run wf_707fb998-cb5). -->

# Result — adversary-rc1repair

## Summary

This is a non-author audit of TEAM-A-R02-RC1REPAIR at commit 8cff644. RC1-Q (the rounding budget) is SOUND and RC1-A (the penetration repair) is SOUND as stated; I found no load-bearing objection.

**RC1-Q.** Budget r = (L'-L)/(2L). I re-derived the argument myself:
- the enlarged square has margin r;
- the midpoint argument gives pair distance at least λ-1;
- walls get at least r;
- the displacement bound is |a'-λa| + (√2/2)|Δ(c,s)|.

The budget is exactly sharp: a parallel edge contact, or a flush wall, moved by exactly r gives gap 0. It keeps L' < U only when applied to an actual packing, because L' is fixed before rounding.

**RC1-A.** The "worst violation" ε is the larger of the wall overshoot and the pair overlap depth measured along the four edge normals. Scaling is about the origin (the container corner); scaling about any other point gives the same result up to translation. The resulting side is μL with μ > 1/(1-2ε). The Remark's "≈ L(1+2ε)" is first order only.
- **Proof:** the scaled gap is g' = μg + (μ-1)(h_i+h_j) ≥ μ(1-ε) - 1, and the wall margin is at least μ(1/2-ε) - 1/2.
- **Sharpness:** the constant is exactly sharp at walls. At μ = 1/(1-2ε) exactly, the result is still admissible and every pair gap is at least ε/(1-2ε).
- **Getting below U:** a candidate at side L repairs to a side below U iff ε < (U-L)/(2U).
- **Better repair (A', proved, optional):** shift by (ε,ε), then scale by μ > 1/(1-ε). This gives side (L+2ε)/(1-ε) and a window about 1.40 times larger.

**Counterexample attempts.** These are exact samples, not proofs:
- 540 RC1-Q roundings;
- 3000 random RC1-A configurations;
- 1287 rotated pairs pushed into contact by small depths.

None failed, as the proofs predict. One scope note: ε has to be the edge-normal overlap depth, not vertex penetration. My exact crossing pair has no vertex inside the other square yet overlaps by depth about 1.157.

**E1 controls (own code).** I computed my own enclosure of U: a Sturm count of P_t on (3/8, 1/2], bisection, then a monotone N/D bound. My construction is binary-rounded and uses limit_denominator. It gives strict rational packings at V and at ceil(U·2^72)/2^72, both above U. The two mutations (no dilation, and a side below U) are rejected. Their RC1-A repairs land above U. Team B's packing at V also checks strict.

**Cosmetic notes.** The Remark's approximation should be stated as the exact bound. The producer's output prints float digits that look like L' ≠ V.

Replay: `/opt/homebrew/bin/python3 teams/team-a/runs/20260923-03/adversary-rc1repair/adv_rc1_check.py` gives 33 PASS lines, "RESULT: ALL PASS" and exit 0.

FULL REPORT TEXT (verbatim content of REPORT.txt is in files_written; condensed copy):

# adversary-rc1repair: non-author audit of TEAM-A-R02-RC1REPAIR (run 20260923-03)

Object: commit 8cff644, rc1-audit/ (RC1_AUDIT.tex Lemma 1 = RC1-Q, Lemma 2 = RC1-A, claim.json, REPORT.txt, checkers). I authored none of it. I read the producer's rc1_construct_control.py but did not run or import it.

Status: COMPLETE. RC1-Q SOUND. RC1-A SOUND, with a sharp constant and an optional improvement A'. E1 controls replayed with my own code.

Item 1, quantifiers:
- RC1-Q: for every admissible packing in [0,L]^2 and every L' > L, any rounding with δ_i < (L'-L)/(2L) gives a strict packing in (0,L')^2. L' is fixed before rounding, so L' < U holds iff it was chosen that way. The lemma applies only to actual packings.
- RC1-A:
  - ε is the larger of the wall overshoot (vertex coordinates in [-ε, L+ε]) and the pair overlap depth along the four edge normals.
  - Scaling is about the origin. Scaling about any other point is equivalent up to translation.
  - The side is μL > L/(1-2ε).
  - A side below U is possible iff ε < (U-L)/(2U).

Item 2, proofs:
- RC1-Q: margin r, midpoint argument, displacement norm; all steps check. The budget is exactly sharp (gap 0 exactly at δ = r).
- RC1-A: g' = μg + (μ-1)(h_i+h_j) with h ≥ 1/2 for any unit normal. The wall margin is μ(1/2-ε) - 1/2. The constant is sharp at walls; for pairs alone the sharp threshold is 1/(1-ε).
- A': shift by (ε,ε), scale by μ > 1/(1-ε), side μ(L+2ε), window ε < (U-L)/(U+2).
- Exact searches found no counterexample, as expected.
- Scope example: crossing squares with no vertex inside the other, overlap depth about 1.157.

Item 3:
- U ∈ [4.6755300936045509516341112704831466487671…], width < 2^-200.
- A_V: strict at V (min wall = (λ-1)/2, min gap = λ-1).
- B_up: strict at U + 1.30e-23.
- M1 and M2 rejected; their RC1-A repairs land at +1.30e-23 and +2.80e-22 above U.
- Team B's V packing is strict.

Objections: none load-bearing; only the cosmetic N-A1 (Remark approximation) and N-A2 (float display).

Remaining gap: master acceptance; G; Lean.

## Overall

SOUND: both RC1-Q and RC1-A are sound, with no load-bearing objection and two cosmetic notes. An optional stronger repair (A') is proved. No exclusion and no improvement: G and s_17 < U remain open.

### 1. Quantifiers (worst violation definition, scaling centre, resulting side, preservation of L'<U) — SOUND

RC1-Q: for every actual packing in [0,L]^2 and every L'>L, any rounding with δ_i < (L'-L)/(2L) gives a strict packing in (0,L')^2. L' is fixed before rounding, so L'<U is preserved exactly when the input is an actual packing at L<U. RC1-A: ε is the larger of the wall overshoot and the pair overlap depth along the four edge normals (for overlapping pairs this is the true penetration depth). Scaling is about the origin; scaling about any other point is equivalent up to translation. The side is μL with μ > 1/(1-2ε). A side below U exists iff ε < (U-L)/(2U). The quantifiers in RC1_AUDIT.tex and claim.json agree, with no hidden sign, quarter-turn or boundary assumption.

Repair / gap: Cosmetic N-A1: the Remark's 'μL ≈ L(1+2ε)' should be stated as the exact strict bound μL > L/(1-2ε).

### 2a. RC1-Q proof and budget arithmetic — SOUND

Re-derived: the enlarged square has margin r = (λ-1)/2, the midpoint argument gives pair distance at least λ-1, walls get at least r, and the displacement is at most |a'-λa| + (√2/2)|Δ(c,s)| because R'-R is a scaled rotation. The budget is exactly sharp: a parallel (3/5,4/5) edge contact moved by exactly r gives gap exactly 0, and a flush wall square gives margin 0. 540 random exact roundings using up to 99.9% of the budget (with δ bounded from above) gave 0 failures.

### 2b. RC1-A proof: separation after scaling, wall margins, counterexample attempts — SOUND

The scaled gap is g' = μg + (μ-1)(h_i+h_j) ≥ μ(1-ε)-1, using h ≥ 1/2 for every unit normal; the identity was checked exactly on 2000 random rational normals. The wall margin is at least μ(1/2-ε)-1/2 > 0. At μ = 1/(1-2ε) exactly, the result is admissible with pair gaps at least ε/(1-2ε). The constant 1/(1-2ε) is exactly sharp at walls; for pairs alone the sharp threshold is 1/(1-ε). No counterexample was found in 3000 random configurations or 1287 rotated pairs pushed into contact by small depths, and the proof rules one out. Scope note: ε must be the edge-normal overlap depth; an exact crossing pair with no vertex inside the other square has depth about 1.157.

Repair / gap: Optional improvement A' (proved): shift by (ε,ε), then scale by μ > 1/(1-ε). This gives side μ(L+2ε) and the window ε < (U-L)/(U+2), about 1.4 times larger. Not load-bearing.

### 3. E1 controls replayed with own code (strict rational packings at V and just above U) — SOUND

U was enclosed by my own route: a Sturm count of P_t on (3/8,1/2], bisection, then a monotone N/D bound to width < 2^-200. The value agrees with the producer's digits and with the E1 decimal L to 5e-61. My own RC1-Q construction (binary rounding, limit_denominator, quarter-turn normalisation) gives strict packings at V and at ceil(U·2^72)/2^72 = U+1.30e-23. Min wall and min gap equal (λ-1)/2 and λ-1, the predicted floors. The mutations (no dilation; side floor(U·2^72)/2^72 < U) are rejected, and their RC1-A repairs land above U. Team B's e1_rational_at_V at 49d4f23 checks strict. These are controls above U, so E1 is not excluded.

Repair / gap: Cosmetic N-A2: the producer's output prints float(L') with 22 digits (for V it shows 4.675600000000000200373), which is misleading; the exact comparisons themselves are correct.

