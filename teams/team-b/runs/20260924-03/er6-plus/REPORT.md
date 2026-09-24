# REPORT — TEAM-B-R03-ER6PLUS (five- and three/four-obstacle strengthening of ER6)

Provenance: transcribed by the Team B spawner from the final reply of `er6-plus` (wave-8 workflow `wf_d3ec02fa-87e` (queue revision 8, 2026-09-24)); report `.md` writes are blocked for subagents.

# ER6PLUS: final reply to the spawner

## Summary (`er6-plus`, task B-20260924-006 rev 2)

The requested five-obstacle strengthening is proved: all seven sets give capacity 10. An exact phase-and-direction scan then found a stronger result, which I've kept as a separate theorem: sets of three or four obstacles are already enough. Checker run: `python erp_check.py all` ends with `ER6PLUS PASS` (about 2 minutes). The TeX file compiles in %TEMP% to 8 pages with no errors. No git mutations were made and no external sources were used.

**Theorem A (the requested statement).** Take any L ≤ V. There are no 16 unit squares in [0,V]² with disjoint interiors made of:
- one square Q_i in each neighbourhood N_i, for i in T;
- eleven squares with unsigned tilt ≤ 1/64.

Here N_i is the componentwise ρ = 1/128 box around the E1V reference, applied to the centre and to some unit-frame representative. The seven sets T are:
- {3,5,7,8,13}, {3,4,5,7,13}, {3,4,5,7,8}, {0,3,5,7,13}, {0,3,4,5,7} and {0,3,4,7,8}: vertical strips, phase 1/4, capacities 4,1,2,3;
- {0,3,4,7,13}: phase 0, capacities 4,1,1,1,3.

So no packing at L ≤ V has a square in every N_i (i ∈ T) together with at least 11 near-axis squares. The second omitted reference (the "sixth obstacle" of ER6) and the seventeenth square are unrestricted.

**No double counting.** A square in N_i has sin τ = min(|c|,|t|) ≥ min(c_i,t_i) − ρ ≥ 0.5887 > 1/64, so it is never near-axis. Its tilt is about 39.8° (label 7: about 36.6°). The neighbourhoods are pairwise disjoint because reference centres differ by at least 0.717 > 2ρ in some coordinate.

**Theorem B (extra, found by the scan).** The same exclusion holds with |T| + 11 squares for these six sets:
- {0,3,4}, vertical, phase 144/325
- {0,3,5,13}, {0,4,8,13} and {0,5,8,13}, vertical, phase 144/325
- {3,4,5,7}, vertical, phase 16/65
- {5,7,8,13}, horizontal, phase 16/65 (handled by reflecting in the diagonal)

Every Theorem A set contains a Theorem B set, and every ER6 domain is contained in both families. Theorem A is still proved separately by its own computation.

**Certification.** My primary kernel `erp_kernel.py` is independent of the master's code and uses two different projection methods:
- **W:** a new boundary-witness method, with its own correctness lemma.
- **H:** a critical-height sweep.

For all 13 cases the checks are:
- W and H give exactly the same projections.
- The er6-audit library's sweep and clipping (sha-pinned, attributed) give the same projections.
- Greedy maximality holds, and every greedy height is realised by an explicit centre, confirmed by a separating-axis test.
- A 120×120 rational grid probe finds no free centre outside the projections.
- The kernel reproduces the master's ER6 intervals and greedy points exactly.
- The lemma constants hold exactly per obstacle. An exact random test (4200 samples) confirms the 15/16 inner square; side 99/100 fails 3670 of them, so the test can catch errors.

**Controls.** Every bound is sharp: the ten E1V axis centres are admissible for every obstacle set and lie inside the projections, and no phase or direction ever gives less than 10. E1 and E1V have exactly ten near-axis squares, so neither they nor any isometric image lie in any domain.

**Mutations.** All moved in the expected direction:
- **Larger ρ:** the bound never decreases. At the stated phase it first exceeds 10 at ρ = 1/120 for {0,3,4}, {0,4,8,13}, {0,3,4,7,8} and {0,3,4,7,13}, so the slack is small there.
- **Dropping an obstacle:** the bound never decreases, strip by strip.
- **Strip conventions:** (a,b] strips are identical; strips shrunk by 10⁻⁹ (bounding the open-strip convention) still give 10; obstacles grown by 10⁻⁹ (bounding the contact-forbidden convention) still give 10.

**Discovery scan (not a claim).** Over 40 phases in both directions, exactly 25 subsets reach 10: the six Theorem B sets and all their supersets. Every pair of labels gives at least 12. The other six five-element sets give at least 11 on this grid, which does not prove they can't reach 10 another way.

**Not covered.** Nothing here says packings must have squares in any N_i. There is no scalar bound on s_17 and no exhaustive cover.

**What an adversary should attack first:**
1. The boundary-witness projection lemma (Lemma 8) and its implementation.
2. The horizontal row {5,7,8,13} and its reflection argument.
3. The {0,3,4} row at phase 144/325, which has the smallest radius slack.
4. The convention that the ρ-box applies to *some* frame representative.

Theorem B goes beyond the queue text, so the master has to decide whether to promote it.

---

# Report

- **Claim ID / family:** TEAM-B-R03-ER6PLUS; centre-capacity / robust obstacle erosion (strengthening of master ER6).
- **Producer and base:** Team B `er6-plus`; working tree at b401b57 (contains origin/main 8aa475b). ER6 inputs are at 1184c11.
- **Status:** candidate, exact-replayed, pending non-author audit (`er6-plus-adv`).
- **Domain:** admissible packings in [0,L]², L ≤ V = 11689/2500. More generally, any family of squares inside [0,V]². Boundary contact is allowed; interiors are disjoint.
  - N_i is defined with ρ = 1/128 on the centre and on some frame representative (c,t) with c² + t² = 1.
  - A square is near-axis when its unsigned tilt is ≤ 1/64.
  - D_T(L) = packings with a square in N_i for every i ∈ T and at least 11 near-axis squares. The other 17 − |T| − 11 squares are arbitrary.
  - Images under the 8 isometries of [0,V]² are also covered.
- **Statement:** Theorems A and B as in the summary. Both give D_T(L) = ∅. Theorem B also gives D_{T'}(L) = ∅ for every T' ⊇ T inside S.
- **Dependencies:**
  - E1V reference data: `research/master/new-routes-20260924/inputs/e1v.json` at 1184c11, sha256 80517f41…ddbddc70 (bytes identical to `lp-branch/e1_rational_at_V.json`).
  - ER6's lemmas, all re-proved in `ER6PLUS.tex`.
  - No dependence on RP3/RP4, F15, CM9, H16 or C14.

## Proof

The full proof is in `ER6PLUS.tex`.
- Lemma 2: a square in N_i contains the fixed square K_i of side 15/16, since n·(p − z) ≤ a/2 + ρa + 2ρ ≤ 1/2 − ρ.
- Lemma 3: a near-axis square contains its axis-parallel core of side 64/65.
- Lemma 4: no double counting (tilt separation; disjoint neighbourhoods).
- Lemma 5: exact open forbidden octagon int(K + B_b), from Minkowski sums and support functions.
- Lemma 6: strip capacity, with half-open assignment of centres and closed-strip projections.
- Lemma 7: greedy count is optimal (exchange argument).
- Lemma 8: boundary-witness projection. The least free point of each slice is either on the left strip edge or on an octagon edge.
- Theorems A and B: eleven cores lie in E_T, whose exact strip capacity is 10, a contradiction. For the horizontal row, the diagonal reflection maps K_i to the square with centre (y_i, x_i) and frame (t_i, c_i).

## Reproduction

Run from `teams/team-b/runs/20260924-03/er6-plus/` with Python 3.12, standard library only, never `-O`:
- `python erp_check.py all` → MAIN, CROSS, CONTROLS, LEMMA, MUTATIONS and PROBE PASS, then `ER6PLUS PASS …` (log in `out_all_log.txt`).
- `python erp_check.py explore` → `EXPLORE DONE … 25 subsets reach 10`. Discovery only.

Everything is exact Fraction arithmetic and the outputs are deterministic (a rerun of `out_main.json` gave an identical hash). `ER6PLUS.tex` compiles with pdflatex in %TEMP%\tb_tex_er6plus to 8 pages with no errors.

## Adversarial checks

- Primary kernel: two mechanisms (W and H), both written by me.
- Second check: er6-audit's `er6_lib` (sha256 5189b2b1…), both its sweep and its clipping, equal on every strip.
- Regression against the master's ER6 JSON: exact match.
- Probe (no projection too small), E1V positive control, E1 negative control, toy controls (point, segment, strip boundary, slanted corridor) and the mutations listed in the summary.
- Weakest points: Lemma 8, the reflected row, the small ρ slack for {0,3,4}, and the frame-representative convention.

## Coverage gained and remaining gap

- **Gained:** restricted domains that are strictly larger than ER6's. They are exactly the sets containing one of the six Theorem B sets, with the other references and the remaining squares free.
- **Remaining gap:** there is no reduction from all packings to these neighbourhoods, so the universal lower bound is unchanged.
- **Reopening criterion:** extensions to other sets need their own exact certificate. Options are other phases, the flow corollary, or larger ρ with smaller cores.

## Files

All in `C:\Users\Lucas\Documents\Programmieren\17squares-team-b\teams\team-b\runs\20260924-03\er6-plus\`:
- ER6PLUS.tex
- erp_kernel.py
- erp_check.py
- claim.json
- checkpoint.json
- out_main.json, out_cross.json, out_controls.json, out_mutations.json, out_probe.json, out_lemma.json, out_explore.json
- out_explore_log.txt, out_all_log.txt
