# AUDIT — thresh-adv (non-author adversary of TEAM-B-R03-THRESH)

Provenance: transcribed by the Team B spawner from the final reply of `thresh-adv` (wave-10 workflow `wf_eab9377a-ce9` (queue revisions 9-10, 2026-09-24)); report `.md` writes are blocked for subagents.

## Final reply (worker `thresh-adv`, non-author adversary of TEAM-B-R03-THRESH)

**Verdict: SOUND-WITH-REPAIR.** Every exact statement holds, and I reproduced each one with my own code. The repairs are to wording only: some sentences in the final reply and `claim.json` read more into two lower bounds than they support.

**Reproduced independently.** I wrote `adv_exact.py`. It has its own THR1 parser and its own D4 check, and it does not import any producer code. It decides membership differently from the producer: signs of cross products against the four core vertices, instead of projections.

- **Prop. 14:** all 8 named survivor poses reproduced, with legality and charge matching exactly:
  - 999906145 and 998832945 for the P4 weights;
  - 996872335 for T6;
  - 994865932 for T1180_it3;
  - 999612103 and 998387292 for T7;
  - 0.999462606 and 0.998816783 relative to the rescaled W0'.
  - All poses are parent-legal at θ ≈ 43.95–44.15°, so near 45°.
  - The ratio bounds 202292420/11885563 and 1544477456/90802995 are exact reductions.
  - All six certificates are therefore refuted.
- **Prop. 13:** exact match. β₇ = 74248729672616/4398051342773. Mixed ratio = 1062035205/63525428 with c₇ = 1016406848, over 1580 poses that are all legal. That is a separation.
- **Prop. 15:** exact match.
  - (a) β' = 75457305603292/4398051331891.
  - (b) β' = 149587932396776/8796102654223, and the X1184_T6 scheme ratio is 17.489900840.
- **"Every h ≤ 1/2":** confirmed by a spot check at h = 8000/2¹⁴, where β = 16.882197 ≥ β₇. It also follows directly because the cores are nested.
- **Budgets, W0 values, feature types (all 2-of-3) and D4 invariance** of all 8 files match. The weighted sites are a subset of Σ_P, and Σ₇ contains exactly the weighted sites plus the feature members.

**Threshold lemma:** sound (Thm 1, Lemmas 3–4, Thm 6, capacity remark).

**Continuum coverage:** no continuum certificate is claimed, so there is nothing to re-certify.

**Controls:**
- `pos_f11` is exactly WP147 (65d74da) with each point replaced by a 1-of-1 feature. Re-run: VERIFIED, identical tree.
- `neg_f12`: the budget check fails (33947293824 ≥ 17e9).
- `neg_f22`, `neg_f11_move`, `neg_f11_W0up`: each fails at a legal pose I found myself, with exact charge 0, 0.951072283 and 0.999004992 W0' respectively.

**Sources:** I spot-checked K17's README and PROOF.md with WebFetch at a499e2c7; the numbers and the attribution match `SOURCES.md`.

**EXT461:** accepted on origin/main 8425ba23 (`control/STATUS.md`). The pilot uses it only as a scope limit, and nothing depends on it.

**rev9 notes:** compliant. No new round at 1180/256, one W0 rescaling per final weighting, and single dual solves. The negative result is stated as the result.

**Repairs needed (wording):**
- **W1:** The final reply says "the mixed weights are even slightly further from certifiable". `claim.json` says "further from certifiable (≥17.0200) than … (≥17.0091)". Two lower bounds cannot order the true ratios. Replace with "the best known survivor bounds are 17.0200 (mixed) and 17.0091 (points); they do not order the two weightings".
- **W2:** "The finite-relaxation advantage does not survive in the continuum" should read "…was not turned into a continuum certificate by the T7 weights / this pipeline". Whether it can be remains open, as the producer's own "remaining gap" says.
- **W3:** "continuum penalty ≈2% / ≈0.6%" should say "at least". The ~1% advantage applies only to the pose set S₇, which is the support of the point-only dual. The float gap 16.684 vs 16.905 comes from different pose pools, so it is not an identical-domain comparison.
- **W4:** "Largest side certified: mixed none" should add "only 1180/256 was attempted".
- **W5:** "c and τ on the 2⁻⁴⁰ grid" is not quite right. 192 of the S₇ poses (192 and 232 in the 1184 sets) were clamped to exact rationals off that grid; the .tex wording "rounded … clamped" is correct. `producer_commit` is still null, so this audit pins working-tree sha256 values.

**Not load-bearing, but a gap:** k ≥ 2 features have no positive end-to-end control, because no mixed certificate verified. One is needed before any mixed VERIFIED result is accepted.

---

# AUDIT — thresh-adv on TEAM-B-R03-THRESH

**Object and pins.** The object is `teams/team-b/runs/20260924-02/thresh/`, uncommitted working tree at HEAD c3886cff. sha256 (LF):

| file | sha256 |
|---|---|
| `THRESHOLD_LEMMA.tex` | d80869b2…10e2 |
| `claim.json` | 3e1b5898…70b8 |
| `pdual_check.py` | 0b7bb2ba…95d6 |
| `survivor_check.py` | 79804485…fe14 |
| `thr_verify.py` | 534db84e…484c |
| `P1180_it2` | c6d0a910…73bc |
| `P1180_it2s` | d262fa59…eda6 |
| `T1180_it2` | b1619ffc…6932 |
| `T1180_it3` | 6fc39a02…86a0 |
| `T1180_it4` | 4cdfa05a…1cc9 |
| `T1180_it4s` | ef401b09…de23 |
| `dualx_Q7h` | f6f8a6c6…1de8 |
| `dualx_1184_P0h` | 9e351e8e…aa7 |
| `dualx_1184_Q6h` | 0303625f…a8 |
| `S1184_P653_allsites` | c346daf2…b1ea |
| `X1184_T6_scheme` | c9824f88…d842 |
| `pos_f11` | e2ebbc95…e7de |

The master context is origin/main 8425ba23. `control/STATUS.md` there records EXT461 as accepted, and dispatch B-20260924-007 rev 4 applies.

**Auditor tools.** `thresh-adv/adv_exact.py` (sha256 892943cc…3659), stdlib only. It imports no producer code, and every check is an explicit raise.

## 1. Threshold lemma — SOUND
- **Thm 1 (counting).** The pigeonhole argument is correct for any overlap of features and points, because each feature is charged against its own budget W·⌊m/k⌋. Summation order is not an issue: all sums are finite. The argument would even survive repeated members, since each point lies in at most one set.
- **Capacities.** My parser recomputes M from (k, m). All features are 2-of-3 with capacity 1. The 2-of-5 = 2 remark is correct.
- **Lemma 3(a).** Q_h ⊂ int P for h < 1/2, so the closed strict cores are pairwise disjoint.
- **Lemma 3(b) (dilation, from WP147).** It yields pairwise disjoint closed unit squares, as Thm 1 needs.
- **Lemma 4 (attainment).** Correct: containment is a closed condition and overlap of interiors is an open condition.
- **Thm 6.** h < 1/2 gives s_N > L; h = 1/2 gives s_N ≥ L. All pilot certificates use h = 1/2 and state only ≥.
- **Remark (ceiling).** The 3-core example is correct: point depth is at most 1 while the feature constraint gives 3/2.
- **Cosmetic.** "Clique inequality of the disjointness graph" should read "clique of the intersection (conflict) graph".
- **Verifier kernel** (`process_box`, `add_features`), reviewed; not load-bearing here.
  - The quadratic sign tests are correct: endpoints, plus the vertex condition B² > 4AC with the vertex inside the interval.
  - The clip uses rlow ≤ r(t₀) ≤ r(τ).
  - Each feature's weight is added exactly once, when its count reaches k.

## 2. Complete continuum coverage — nothing claimed; refutations CONFIRMED
No certificate is claimed VERIFIED at 1180/256 or 1184/256, so there is no box tree to re-certify. Each refutation is exact. My parent-legality test checks the four vertices in [0,L]², and I count charge with my own membership test.

| cert | pose (2⁻⁴⁰) | exact charge/W0 | M/charge |
|---|---|---|---|
| P1180_it2 | (1980010840272, 2528978046920, 443823590445) | 0.999906145 | 16.9908 |
| P1180_it2 | (1980002902720, 2528880315322, 443695107232) | 0.998832945 | 17.0091 |
| P1180_it2s | same | 0.999462606 (W0') | 17.0091 |
| T1180_it2 | (2526297758720, 1993322306560, 445869074048) | 0.996872335 | 17.0466 |
| T1180_it3 | same | 0.994865932 | 16.9545 |
| T1180_it4 | (2525987331044, 1993630563156, 445881862640) | 0.999612103 | 16.9992 |
| T1180_it4 | (2526027011971, 1993630961711, 445832880432) | 0.998387292 | 17.0200 |
| T1180_it4s | same | 0.998816783 (W0') | 17.0200 |

- All poses are legal, with θ between 43.95° and 44.15°.
- Additional finding: T1180_it3 at the T7 pose has charge 0.991035402, also M/charge = 17.0200. So the ≥ 17.02 bound applies to both integer roundings of T7.
- The ratio fractions reduce exactly.
- Because Q_h ⊂ Q_{1/2}, no choice of h ≤ 1/2 and no W0 rescaling can rescue these weightings.

## 3. Identical-domain comparison — statements SOUND; interpretation OVERSTATED in places
**Prop. 13 reproduced exactly.** I rebuilt the poses from the stated recipe:
- round c and τ to 2⁻⁴⁰;
- clamp the centre into [e, L−e] with e = (|cos|+|sin|)/2;
- D4 images share the mass equally.

Results:
- 1580 poses, all legal;
- σ = 16.882206563, D = 1.000001099;
- β₇ = 74248729672616/4398051342773;
- mixed: M = 16992563280, min charge 1016406848, ratio 1062035205/63525428 < β₇.

The comparison is fair: same L, same h = 1/2, same W0 normalisation, and the same budget accounting (⌊3/2⌋ = 1). Σ₇ is exactly the positive-weight sites plus all 6248 feature members, and no other sites. The depth is computed over all 7576 sites, as the dual bound requires.

**Prop. 15 reproduced exactly:** (a) 75457305603292/4398051331891; (b) 149587932396776/8796102654223, with mixed ratio 17.489900840.

Optional strengthening: Props. 13(i) and 15 hold for any cores contained in the parent, catalogue-oriented cores included. The reason is that the point charge of any sub-core is at most that of the closed parent.

**Overstatements:**
- **W1.** Comparing two survivor lower bounds, 17.0200 against 17.0091, does not order the two weightings.
- **W2.** "Advantage does not survive in the continuum" is shown only for the T7 weights with this pipeline.
- **W3.**
  - The penalties are lower bounds.
  - The ~1% figure depends on S₇, which was chosen as the support of the point-LP dual.
  - The float LP gap 16.684 vs 16.905 comes from different pose pools.
- **W4.** Mixed was attempted only at 1180/256.
- **W5.** 192 of the 1580 S₇ poses (192/1208 and 232/1682 in the two 1184 dual sets) are clamped off the 2⁻⁴⁰ grid. They are exact rationals and legal, but "on the 2⁻⁴⁰ grid" is inaccurate.

The .tex §5.3(2) caveat ("true ratios may be larger") is adequate. The final reply and `claim.json` `coverage_gain` are not.

## 4. Sources and credit — SOUND
- `SOURCES.md` gives authors, pinned commits and reading depth, and honestly says K17 was read through WebFetch summaries.
- I spot-checked K17 at a499e2c7 (README, PROOF.md). These match:
  - the bound 461300/99853;
  - L = 4613/1000 and A = 99853/100000;
  - 1134/852/253 orbits and 2008 triples;
  - budgets 14.640116080 + 2.358311276 = 16.998427356;
  - Γ = 1.000020517;
  - 7,853 angle intervals;
  - credit to Mira, Guzhou/N17, Levy and Codex.
- No discovery claim is made. Nothing was downloaded or executed.
- EXT461 is called master-accepted, which is correct as of 8425ba23. It is used only as a scope limit, not as a dependency.
- The decimal 4.619791 is correct; the "~4.61976" in rev9-notes is the spawner's typo.

## 5. Controls — SOUND
- `pos_f11` is exactly the committed WP147 certificate (65d74da) with each point turned into a 1-of-1 feature. Re-run: VERIFIED, identical tree 749512/374871/909/373732.
- `neg_f12` fails the budget check (my M = 33947293824). A capacity-1 bug would have passed it, so the control is meaningful.
- Legal poses with exact charge below W0, found independently:
  - `neg_f22`: charge 0;
  - `neg_f11_move`: 0.951072283;
  - `neg_f11_W0up`: 0.999004992 W0'.
- Leaf test and mutant: the logs are consistent.
- **Gap (not load-bearing):** k ≥ 2 has no positive end-to-end control.

## Replay (from `thresh-adv/`)
```
python adv_exact.py info ../thresh/certs/*.txt
python adv_exact.py surv ../thresh
python adv_exact.py dual ../thresh/certs/T1180_it4.txt ../thresh/discovery/runs/dualx_Q7h.json --mixed
python adv_exact.py dual ../thresh/discovery/runs/S1184_P653_allsites.txt ../thresh/discovery/runs/dualx_1184_P0h.json
python adv_exact.py dual ../thresh/discovery/runs/X1184_T6_scheme.txt ../thresh/discovery/runs/dualx_1184_Q6h.json --mixed
```

## Remaining gap
Nothing in this pilot bears on s₁₇. It is still open whether threshold features can certify anything beyond EXT461, and whether a point-weight ceiling exists.

Files are in `C:\Users\Lucas\Documents\Programmieren\17squares-team-b\teams\team-b\runs\20260924-02\thresh-adv\`:
- `adv_exact.py`
- `checkpoint.json`
- `logs_*.txt`
