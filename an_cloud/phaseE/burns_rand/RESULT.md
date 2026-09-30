# RESULT e3-burns-rim (30 Sep 2026, 10:16 – 14:20 CEST)

- **Dir:** /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/E2/e3-burns-rim
- **Alert:** none. No configuration below U was found; the smallest is the shadow itself at T + 0.00212.
- **CPU:** about 3.3 CPU-h, all at nice 15.
- **Label:** e3-burns-rim
- **German note:** deliver/BURNS_RAND_FUER_CLOUD.md

## Gate report

- **δ-family extent (L range):** the minimum is the shadow itself, T+0.0021182 (f10_c4) / T+0.0023413 (f11_c3). Sibling rim minima spread continuously up to T+0.03.
- **Rotation band of the tilted block:**
  - f10_c4: L−T ≈ 0.0021 + 0.0008|φ| for φ<0 (exact to −4°: T+0.0052);
  - f11_c3: L−T ≈ 0.0023 + 0.002|φ| (−3°: T+0.0082);
  - φ>0 is steep, about 0.01 per degree.
- **Slides:**
  - {1,2,13}: (+0.08, −0.065) at the shadow's own L;
  - 12: −0.071 … +0.032;
  - 16: dy −0.14;
  - rattler 6: dy −0.09, dθ −1 … +4.6°.
- **Copies:** up to 2^4 = 16 sign-twin copies per branch, plus mirrored copies among the leaf survivors.
- **f10_c4 r.0.4 complete?** NO. 216 LP siblings: 2 closed, 214 open; about 0.5 CPU-h.
- **f11_c3 r.1 / r.2 complete?** NO.
  - r.1: 118 LP siblings, 3 closed, 115 open; about 2.6 CPU-h, including the LP probe and aborted deep tests.
  - r.2: not run (mirror image, 118 LP siblings).
- **Leaves exact:** 5 new sibling leaves, check_tg10 v1.1 exit 0 each.
  - Certifier replay: f11_c3 4/4 True (86 splits), f10_c4 6/6 True (174 splits), exit 0.
- **Negative controls:**
  - config checker 80/80 rejected;
  - 't' piece checker: 1 positive PASS, 6/6 negatives rejected;
  - certifier path 4/4 refused.
- **Remaining:** 447 LP siblings (115 + 118 + 214), at least 26 of which contain the shadow level. With the current cut pattern the refinement does not converge.

## Summary

**Main finding: d1's siblings are not free of the family.** It corrects the premise of the task.

- **Census.** A float minimum-L census ran on all LP siblings: shadow-seeded nearpack, 4 s each, 673 CPU-s. Every reported configuration is exact-verified.
  - 7 of 118 (f11_c3 r.1) and 19 of 216 (f10_c4 r.0.4) contain configurations at the shadow's own level, including depth-2 siblings.
  - 19 resp. 69 are below T+0.005.
  - 65 resp. 154 are below T+0.03.
  - An independent exact checker confirms 65/65 and 154/154: it has its own D4 code, the separating-axis test, a perfect matching to the class slots, and uses only Fraction arithmetic.
- **Three causes.**
  1. **Sign twins.** A wall square at θ=0 has two canonical images in the mid strip, x for θ≥0 and T−x for θ≤0. An x-cut between them splits the family by the sign of θ, and both halves contain the shadow. This gives up to 16 copies per branch. Halving the strip is invalid.
  2. **Multi-square slides.** d1's single-square random walk missed them.
  3. **A soft collective rotation band.** d1's ±1° windows cut it, so the members of the 't'-rim siblings sit at a corner of the box.

**Leaves.**
- **Gate fixes.** d1's sibling classifier failed because of max_surv 64 (overflow) and maxfree 2 (it dropped the localized mid pair).
- **Keep the slider in the chain.** Dropping it (g10_skip) lets the 16 remaining squares relax to side T. The fix is E3_NOSKIP=1, with in-leaf x/y/t pieces.
- **Checker extension.** check_tg10 v1.1 accepts integer 't' piece splits. It was tested with 1 positive and 6 negative cases.
- **Producer bug.** The checker caught it: the sym0 window of a wide k0=0 class exceeded check_chain's 3/2 rad limit. It is fixed in tg10.py.
- **Newly closed and checked:** 3 f11_c3 r.1 rim siblings and 2 f10_c4 rim siblings. They contain members down to T+0.00302 / T+0.00396.
- **Open.** Five f11_c3 rim siblings and one intermediate sibling stay open.
  - Their blocking survivor is a mirrored copy of the family: its near-packing at T+0.00393 is exact-verified.
  - This corrects my own interim float claim, "spurious survivor, nothing below 5.15", which used unsigned boxes.
  - Trimmed to ±0.05 / ±0.5° around that member, the node closes in one chain in all 8 D4 images.
  - Trimming one coordinate at a time was still unfinished after 28.5 CPU-min and more than 135 closed pieces.

**Other measurements.**
- g10 capacity on centred boxes: ±0.5° closes 8/8, ±1° closes 5/8, ±2° closes 4/8.
- The LP probe on the deepest far sibling (L*−T=0.235) gives M = need − 1.5e−9 and costs 1407 CPU-s.
- **Level-2 CDR census** in twin r.1.0.0: 128 sub-siblings with the same distribution as level 1. The d1-style refinement does not converge.
- **Hull-covering tree** (observed δ≤0.01 hull): near siblings fall from 31 to 14, but mid siblings rise from 27 to 45, and the 7 twins remain.

**Projection (conjecture).** A redesign that tiles the δ-family hull with leaves:
- 160–320 CPU-h per f11_c3 branch;
- 800–1600 CPU-h per f10_c4 branch;
- about ÷16 with sign-set classes;
- plus rims at T+0.03 or above, whose cost is unknown.

## Claims

| Status | Claim | Evidence | Files |
|---|---|---|---|
| VERIFIZIERT-EXAKT | 7 (f11_c3 r.1) and 19 (f10_c4 r.0.4) of d1's LP siblings contain a packing with L−T<0.0025. Of the 118/216 LP siblings, 65 resp. 154 contain one with L−T<0.03. | nearpack exact_verify, plus the independent checker e3_verify_conf.py, exit 0, 65/65 and 154/154. Negative controls 80/80 rejected (shrunk L, moved square, wrong node, wrong counts). | runs/minL_*.jsonl, runs/conf_*.jsonl, runs/verify_*.log, code/e3_verify_conf.py |
| WIDERLEGT | d1's working premise that the 216/118/118 LP siblings are free of the family (FLOAT estimate) | Exact counterexamples at the shadow's own level in 26 siblings, some at depth 2. | runs/minL_*.jsonl |
| BEWIESEN | Sign-twin mechanism: in the tied mid class an axis-parallel wall square has canonical images x (θ≥0) and T−x (θ≤0). A cut between them separates the two sign halves; each half contains θ=0. Halving the strip is invalid because the reflection flips the canonical tilt. | Direct from the tied semantics (τ=tan(θ/2)≥0 carried by the image). Image analysis lists f11_c3 {9,11,14,15} and f10_c4 {11,12,15,16}. | deliver/BURNS_RAND_FUER_CLOUD.md §1 |
| FLOAT | δ-family extent: rotation-band profiles L(φ) for both shadows, slide ranges and rattler ranges | e3_band.py and the census. The 24 exact_ok band configurations pass the independent checker, 24/24. | runs/band_*.jsonl, runs/verify_band_*.log |
| VERIFIZIERT-EXAKT | 5 new tied g10 sibling leaves (3 in f11_c3 r.1, 2 in f10_c4 r.0.4) exclude every packing with L≤U_hi in their nodes. Conditional on Kleddamag L_min (EXTERN). | check_tg10 v1.1 exit 0 on each leaf. Patched tbnb_certify --verify --partial replays 86/174 family splits exactly: g10 leaves 4/4 and 6/6 True, exit 0. | runs/leaf_r1_d86, runs/leaves/noskip_d85, runs/leaves/ns_f11c3r1_807f02735a67, runs/leaves/f10c4_*, runs/leaves/ns_f10c4_*, e2e/e3_f11c3r1(.log), e2e/e3_f10c4(.log) |
| VERIFIZIERT-EXAKT | check_tg10 v1.1 't' piece extension accepts valid angle pieces and rejects bad ones. The certifier path refuses tampered leaves. | e3_nc_tsplit: positive case PASS; 6/6 rejected (cut=k0, cut=k1, string cut, dim z, one kid, foreign chain). e3_nc_cert: 4/4 refused (hash, binding, target≠U_hi, chain SHA). | runs/nc_tsplit.log, runs/nc_cert.log, deliver/check_tg10_v1.1.patch |
| BEWIESEN | A 't' piece split [k0,cut]∪[cut,k1] of an untied class covers the class; sign sets stay unchanged. | Elementary covering; each piece is still checked by g10_contain_exact and check_chain. | code/check_tg10.py |
| VERIFIZIERT-EXAKT | d1's producer can emit sym0 chains that check_chain rejects (B0 angle range >3/2 rad for a wide k0=0 class). The patched producer avoids this. | check_tg10 exit 1 on the first NOSKIP d85 certificate, check_chain says 'B0 angle range of 0 too long'. After the fix, PASS exit 0. | deliver/tg10_sym0_fix.patch, runs/leaves/noskip_d85 |
| WIDERLEGT | My own interim FLOAT claim that the survivor blocking 5 f11_c3 rim leaves is spurious (nothing below L=5.15) | With signed untied semantics it contains a mirrored-family packing at T+0.00393. nearpack exact_verify, plus the independent checker PASS against the tied sibling node. | runs/conf_mirror_surv5.jsonl |
| FLOAT | The mirrored-copy survivor, trimmed to ±0.05/±0.5° around its member, closes with one g10 chain in all 8 D4 images. Trimming one coordinate at a time (E3_AUTO) was unfinished after 28.5 CPU-min. | Chain bounds 4.6756–4.6944; the auto run stopped at 135 or more closed pieces. | runs/auto_c0b.log, code/e3tg.py |
| FLOAT | g10 capacity on boxes centred on a member | ±0.5°: 8/8 closed; ±1°: 5/8; ±2°: 4/8 | runs/cap_*.jsonl |
| FLOAT | The charge LP (chainfix v2) does not exclude the deepest far sibling of f11_c3 r.1 (L*−T=0.235) | status split, M=2.9999999985 vs need 3, 1407 CPU-s | runs/lp_far.log |
| FLOAT | With d1's cut pattern the refinement does not converge | Level-2 CDR census in twin r.1.0.0 gives 128 sub-siblings with the same distribution as level 1 (2 twins, 12+16 below 0.01, 29 below 0.03). The hull tree only moves rims from below 0.01 to 0.01–0.03. | runs/cdr_r100.json, runs/hulltree_f11c3r1_d01.json |
| VERMUTUNG | Complete closure needs a redesign. Estimates: hull tiling with 16 sign copies, 160–320 CPU-h (f11_c3 branch) and 800–1600 CPU-h (f10_c4); about ÷16 with sign-set classes; plus unknown cost for rims ≥T+0.03. | Extrapolated from the measured leaf costs (150–650 CPU-s, ≥30 CPU-min per mirror copy) and the family extents. | deliver/BURNS_RAND_FUER_CLOUD.md §6 |
| OFFEN | Complete closure of f10_c4 r.0.4 and f11_c3 r.1 / r.2 | 447 LP siblings remain open. | — |

## Corrections to prior work

- **d1 (family-free siblings).** d1's sibling classification ("family-free siblings", 216/118 left for the LP) is wrong:
  - 26 siblings contain the shadow level;
  - 62 more contain members below T+0.005 (12 + 50).
  - The causes are sign twins of the tied mid class, multi-square slides and the rotation band.
- **d1 (rim leaves).** d1's rim diagnosis ("0.5° angle pieces needed") is incomplete. The main blockers of the rim leaves were:
  - classifier settings: max_surv 64 and maxfree 2;
  - the g10_skip of the slider.

  With the slider kept (NOSKIP) plus in-leaf pieces, 5 rim siblings close without tied 0.5° pieces.
- **d1 (family hulls).** The single-square random-walk hulls miss the collective slide {1,2,13} (+0.08, −0.065) at the shadow's own L in f10_c4.
- **d1 (producer).** The tg10 producer's sym0 window can exceed check_chain's 3/2 rad limit for wide k0=0 classes. The checker caught it, so no false certificate was accepted. The fix is in deliver/tg10_sym0_fix.patch.
- **Own interim claim, retracted.** The "spurious survivor" statement ("nothing below 5.15") was wrong. It is a mirrored copy of the family at T+0.00393.

## Key numbers

- **Census** (L*−T bins: <0.0025 / <0.005 / <0.01 / <0.03 / <0.1 / ≥0.1 / none):
  - f11_c3 r.1: 7 / 12 / 19 / 27 / 30 / 21 / 2;
  - f10_c4 r.0.4: 19 / 50 / 26 / 59 / 45 / 17 / 0.
- **Shadow minima:** T+0.0021182 (f10_c4) and T+0.0023413 (f11_c3).
- **Band L(φ)−T:**
  - f11_c3: −3° 0.0082, −1° 0.0054, 0 0.0023, +1° 0.0103, +2° 0.0199;
  - f10_c4: −4° 0.0052, −2° 0.0034, 0 0.0021, +1° 0.0118.
- **Capacity:** ±0.5° 8/8, ±1° 5/8, ±2° 4/8.
- **Leaf costs:** 41+106 s, 119+103 s, 355+293 s, 4+9 s, 229+89 s (producer + checker, CPU-s).
- **Certifier:** f11_c3 4/4 (565 CPU-s), f10_c4 6/6 (334 CPU-s).
- **LP far sibling:** M = need − 1.5e−9, 1407 CPU-s.
- **Mirror copy:** T+0.00393; one-chain closure when trimmed; sequential trimming at least 28.5 CPU-min.
- **Level-2 CDR:** 79 splits, 128 sub-siblings with the same distribution as level 1.

## Milestones

| Milestone | Reached | Detail |
|---|---|---|
| δ-family located (L range, parameter ranges) | yes | Census plus band profiles plus exact checks (§2 of the note). |
| Family-aware rim refinement designed and implemented | partly | NOSKIP gate, x/y/t in-leaf pieces, member-guided trims, signed member finder, CDR and hull-tree prototypes. Sequential trimming is too slow for mirrored copies. |
| Every produced leaf exactly checked, with negative controls | yes | 5 new leaves, check_tg10 v1.1 exit 0. Certifier replay 4/4 and 6/6. Negative controls 80/80, 1+6, 4/4. |
| f10_c4 r.0.4 completely closed | no | 2 of 216 LP siblings closed. |
| f11_c3 r.1 / r.2 completely closed | no | r.1: 3 of 118 closed. r.2 not run. |
| Cost measured and projected | yes | The d1 pattern does not converge (level-2 census). The redesign estimate is a conjecture. |
| German note delivered | yes | deliver/BURNS_RAND_FUER_CLOUD.md |

## Open issues

1. **Open siblings.** 447 LP siblings remain open: 115 in r.1, 118 in r.2 (not run), 214 in f10_c4. At least 26 contain the shadow level.
2. **Sign twins.** They are inherent to the tied mid class, with up to 16 copies per branch. Fixing this needs sign-set tied classes (a change to the tbnb semantics) or a hand-off to the untied bnb2.
3. **Mirrored copies in leaf survivors.** They need all-coordinate member trimming in one step (a k-way split). The present sequential trimming costs 30 CPU-min or more per copy.
4. **Charge LP.** It is degenerate near the family and was degenerate in the one far probe, so the far siblings are unquantified B&B work.
5. **Untested with NOSKIP.** 26 gate-passing f10_c4 rim siblings were not run with NOSKIP, and 5 f11_c3 rim siblings plus 1 intermediate sibling remain open (mirrored copies).
6. **f11_c3 r.2.** Its mirror relation to r.1 is not verified (FLOAT statement from fa-nearpack).

## Next steps

1. Implement all-coordinate member-box trimming: one member box plus 2k disjoint far pieces, with the member found by the signed optimiser. Rerun the 5 open f11_c3 rim siblings and the 26 f10_c4 gate siblings with NOSKIP.
2. Choose the twin fix, either sign-set tied classes or a Burns hand-off to bnb2 + g10 (as E1→SEMI). Then build a hull-tiling family tree with angle tiles along the band and rims at L−T ≥ 0.01.
3. Measure the LP on 3–5 far siblings with a lower budget, to price the far part.
4. Mirror or recompute r.2 and certify with tbnb_certify.

## Files

- **Note:** deliver/BURNS_RAND_FUER_CLOUD.md
- **Patches and bundle:** deliver/check_tg10_v1.1.patch, deliver/tg10_sym0_fix.patch, deliver/e3_bundle/ (16 .py files + MANIFEST.sha256)
- **Code:** code/e3_minL.py, e3_verify_conf.py, e3_conf_export.py, e3_band.py, e3_cap.py, e3tg.py, e3_leaf.py, e3_batch.py, e3_cdr.py, e3_hulltree.py, e3_refute.py, mkrun3.py, e3_nc_tsplit.py, e3_nc_cert.py, check_tg10.py (v1.1), tg10.py (sym0 fix)
- **Runs and certifier:** runs/ (census, band, capacity, leaves, batches, LP, NCs), e2e/e3_f11c3r1, e2e/e3_f10c4
