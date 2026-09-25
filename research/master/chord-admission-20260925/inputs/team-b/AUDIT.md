<!-- Transcribed verbatim by the Team B spawner on 2026-09-25 from the iface-notch-adv
worker's final reply (workflow wf_2f641b79-9ed); its AUDIT.md write was blocked. -->

# AUDIT — iface-notch-adv, B-20260924-011 stage 2 (non-author)

**Object.** `teams/team-b/runs/20260924-07/iface/`, untracked. I bound the audit by sha256 to these files:
- `AVAILABILITY.tex` 6652defd…
- `INTERFACE_v2.tex` aa17522a…
- `check_availability.py` bb87ad3e…
- `CHECKS_STAGE2.json` e41235f9…
- `claim_stage2.json` 8b59389d…
- the REPORT_STAGE2 text in the author's final reply

**Inputs.** Byte copies from git, pinned in my script:
- `e1v.json` 80517f41… and `WITNESS_SIMPLE.json` 1436aff5…, both at 7779d0f2
- `RELAXATION_WITNESS_SIMPLE.json` fb26342a… at 8ef36209, matching the master MANIFEST
- `COUNTEREXAMPLE_S1.json`, `CERTIFICATE.json` and iface-adv `AUDIT_CHECKS.json`, all at 9ac34c76
- the E1 record `candidate_data.json` 3928c7e5…

**Author replay.** On a scratch copy, `CHECKS_STAGE2.json` is byte-identical and deterministic. `AVAILABILITY.tex` (6 pages) and `INTERFACE_v2.tex` (8 pages) compile with no overfull boxes and no undefined references.

**My replay.** `python teams/team-b/runs/20260924-07/iface-notch-adv/adv_notch_check.py` prints "PASS: iface-notch-adv exact controls (sections 1-12)" and writes a deterministic `ADV_CHECKS.json`. It takes about 4 s.

## Verdicts

| Item | Verdict |
|---|---|
| Quantifiers and conventions (closed squares, open band, open cores, L ≤ V) | SOUND |
| Lemma 2.1 (chord formula, (a)–(c)) | SOUND; attribution repair N1 |
| Lemma 3.1, Theorem 3.2 (band budget) | SOUND |
| Lemma 4.1 (lattice counting, F3+F4 ≥ A−8, F4 ≥ A−12) | SOUND |
| Cor 4.2 (four owners) | SOUND; same result as UNIT-CHORD-FENCE (N1) |
| Remark on FULL-COLUMN-FENCE | SOUND with respect to 7228c84b |
| Cor 4.4 (A ≥ 9, k = 7) | SOUND |
| Prop 5.1 (obstruction) | SOUND-WITH-REPAIR (W1, W2) |
| Prop 5.3, Example 5.3 | SOUND |
| Section 6 comparison | SOUND-WITH-REPAIR (C1–C3) |
| Section 7, k = 7 assessment | SOUND-WITH-REPAIR (N2, W1) |
| Stage-1 repairs in INTERFACE_v2 | SOUND-WITH-REPAIR (R3a missing) |

## 1. The proofs

**Lemma 2.1.**
- The reductions are valid: a quarter turn, reflection in the horizontal line through the centre (θ → −θ), and the point reflection (δ → −δ).
- The interval-intersection length is max(0, min(q1−p1, q2−p2, q1−p2, q2−p1)).
- Using c² + σ² = 1: q1 − p2 = (w/2 − δ)/(cσ) and q2 − p1 = (w/2 + δ)/(cσ).
- For (a): f(w) = (w − 2δ)/(w² − 1), and the numerator of f′ is −w² + 4δw − 1 < −(w−1)² ≤ 0 for δ < 1/2. So f(w) ≥ √2 − 2δ.
- For (c): 8063·4000 = 32,252,000 > 3937·8192 = 32,251,904, so 8063/8192 > s.
- Checked exactly on 62,472 instances with 127 frames, both signs and both axes. I used a slab-intersection chord, not the author's edge intersection. The instances include δ at w/2 − 10⁻⁹, at 1/2 − 10⁻⁹, at (c − σ)/2 and at s/2 − 10⁻⁹. At δ = w/2 the line misses the interior.

**Lemma 3.1 and Theorem 3.2.**
- The open chords are relatively open segments lying in the interiors, so they are pairwise disjoint. Their lengths therefore sum to at most L.
- The sets O and P are disjoint by definition. Parts (i)–(iii) follow because each term is greater than √2 − 1 and terms equal to 1 are counted by (ii).
- Checked exactly on 798 lines of E1V: the full chord sum is at most V, the band bound holds, and Cor 4.2 and Cor 4.4 hold on every line.

**Lemma 4.1.**
- Centres satisfy 1/2 ≤ x_i ≤ L − 1/2, so each open core projection lies inside (0, L).
- Because d < a < s, the lattice points of a + sℤ in (0, V) are exactly a, a+s, a+2s, a+3s.
- Each line meets at most four cores, since 5s > V.
- The two counting inequalities are correct.
- On E1V at 600 random generic phases the patterns are (4,1,2,3) and (4,2,1,3) for columns and (4,2,1,3) for rows. So E1V has a full line at every phase.

**Cor 4.2 and Cor 4.4.**
- The constants are correct: L − 4 ≤ 1689/2500 < 2(√2 − 1), and the depth bound is δ ≥ 0.369307.
- 50 > (16689/2500)² = 278522721/6250000.
- The step "|P| ≤ 2 if one member is within (√2−1)/2" is correct: that member becomes a fourth owner with chord ≥ 1.

**My own control (section 12).** I used the FULL-COLUMN-FENCE V2 control at the project value of s and slid the fifth square to exact first contact at x* = 1.369445…
- It is legal at x* and overlaps one column square at x* − 10⁻⁹.
- The smallest depth over lines through all four cores is 0.37732, above the bound 0.36931. The band budget ignores the owners' edges, so it loses about 0.008 against the NOTCH gap cost, which is nearly tight here (d = 0.36945).

## 2. The obstruction

Prop 5.1 is exactly confirmed and lies inside its hypotheses:
- E1V is legal (all 136 pairs separated, contained). A = 10, and the near-axis squares are exactly axis-parallel.
- b = 2989/4000 lies in (d, s) and is generic for the actual cores.
- The row counts at this phase are (4, 2, 1, 3).
- The owners are exactly 1, 10 and 14, each with chord exactly 1.
- P = {0, 7}. Both centres are strictly below the line, inside the open half-strip, deeper than (√2−1)/2, and exceptional.
- The pattern persists for every row phase b in (0.7386, 0.9198).

**W1 (quantifier).** The refuted statement P3 is universal over lines: every line meeting three cores has at most one further centre. It does not refute the existential per-phase form: at each generic phase, some line has at most one further centre. E1V satisfies that form, because it has a full row and a full column at every phase. A fourth owner is shown to suffice (Cor 4.2), not to be necessary. Repair: replace "At-most-one needs a fourth owner" and "k = 7 needs a fourth owner" with "a three-core line alone does not give at-most-one; any k = 7 at-most-one statement must select lines using further information, and a fourth owner suffices."

**W2 (range of L).** The exact counterexample is at L = V > U. My section 6 finds the same pattern in the E1 record at L = U, in 147 of the 199 phases sampled at spacing (s − d)/200: owners 1, 10, 14 and P = {0, 7}, with band margins of about 0.18. So P3 also fails at L = U, but only numerically: the E1 data is not exactly certified here. Nothing refutes P3 restricted to L < U. The statement should add: "no argument valid up to L = V, and numerically up to L = U, proves P3."

## 3. Comparison and novelty

**NOTCH values.**
- Recomputed independently with endpoint minima plus formula (3), and with the MULTI-NOTCH V2 table: W for column 15/1|7, N for rows 1/10|7 and 10/14|0, S for row 9/12|13. The author's conventions match.
- All 17 values equal the author's exactly.
- The joint witness is excluded at four notches, and MULTI-NOTCH gives 0.248345, below both single values. The ceiling witness is excluded at 15/1|7 and 10/14|0, and its MULTI-NOTCH value equals the column value.
- E1V passes every notch, including MULTI-NOTCH at 0.2500179. S1 gives M² = 1/4 exactly; drop point '4-16' gives 0.250175.

**ISC.** My own Φ* ≈ 4.6755300936 and force balance agree. The ceiling witness lies in D(u*) (worst gap −0.0564) and L − Φ* = −0.00123. Theorem-B box bounds, computed with iface-adv's code: 4.674561 at (1/1000, 1/200), 4.675005 at (1/2000, 1/100), and R1 at 4.674475.

**Drop point '4-16'.** Among the ten squares only (4,16) overlaps. The point is inside the ρ = 1/200 box and contained in the container.

**Repairs to the comparison.**
- **C1.** `notch_row_above` and `notch_row_below` do not check positive transverse overlap or ordering. Both hold in every evaluated instance, so no value changes.
- **C2.** Say that ISC's exclusion of the ceiling witness point is trivial. At u* the witness overlaps in (0,10), (0,14), (1,7), (3,6), (3,15), (4,16), (7,10), (7,15), (9,13) and (12,13). Only the box statements carry content.
- **C3.** The distance 0.572 for (4,16) is the E1V value; in both witnesses it is about 0.60. Both exceed 1/2, so the "not notch-type" classification stands. Also, "as a legal configuration must" for M² = 1/4 should read "consistent with the necessary condition M ≥ 1/2".

**N1 (novelty and attribution).**
- The chord formula of Lemma 2.1 already appears as `lem:chord` in `research/master/reflected-probes-20260922/CHORD_CORE_THEOREM.tex`. The line budget is the project's existing long-chord and per-line chord budget method.
- Cor 4.2, including the empty central band, is the same result as UNIT-CHORD-FENCE (master candidate RR-20260925-066, origin/main 5c3aff0e), with a marginally sharper constant: 0.369307 against 0.3693.
- The claim that it adds two-sidedness is correct relative to FULL-COLUMN-FENCE at 7228c84b, but not new at queue revision 25.
- New relative to 61ef939: Cor 4.4, Prop 5.1, Example 5.3, and the refinement F3 + F4 ≥ A − 8.

**N2 (availability).** At A = 10, lines meeting three cores give common-line stacks of height s, and truncated rectangles of positive width. But the unused height can reach V − 3s = 1.7229 ≥ 1, which violates FULL-COLUMN-FENCE's hypothesis B < 1. The four-core threshold 4809/5000 of the NOTCH gap budget does not apply to three cores either. Only |P| ≤ 4 holds, with at most one centre in the unit zone. The phrase "satisfy the size requirement" should say this.

## 4. Stage-1 repairs

- The originals (`INTERFACE.tex`, `MECHANISM.md`, `check_interface.py`, `CERTIFICATE.json`, `COUNTEREXAMPLE_S1.json`, `CHECKS.json`, `REPORT.md`) are byte-identical to 9ac34c76.
- **R1** is applied correctly.
- **R2:** the seven short edges are correct (my own check). The "unique caps" that iface-adv asked for are not recorded.
- **R3(b)** (not a minimality claim) is applied.
- **R3(a)** is missing: that "open polyhedron" means open in centre space at frames exactly u*, and that this slice lies 4.03e-13 rad from E1. The author took the repairs from iface-adv's `checkpoint.json`, which omits this part. It needs a v3 or an erratum.
- **R4** was optional and is not applied.
- The stage-1 `checkpoint.json` was never committed, so the byte-copy claim for `checkpoint_stage1.json` cannot be verified.

## 5. Proposed classification and decision (conditional)

Proposed wording: "Kandidat für Fortschritt in Aufgabe B-011 (proof_ingredient) mit begrenzter Neuheit; Prüfung durch Gegner erfolgt."
- The band budget specializes an existing method. Cor 4.2 is the same result as UNIT-CHORD-FENCE.
- New: Cor 4.4, and a valid method obstruction (Prop 5.1, universal linewise form only).
- No bound change: 461300/99853 < s17 ≤ U. No exclusion.

I agree with stopping the ISC line. Work on k = 7 lines meeting three cores should reopen only with a mechanism that selects a line at each phase. Whether |P| ≤ 4 is sharp remains open.
