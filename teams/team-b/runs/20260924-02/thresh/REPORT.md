# REPORT — TEAM-B-R03-THRESH (threshold-feature charging pilot; method comparison below EXT461)

Provenance: transcribed by the Team B spawner from the final reply of `thresh` (wave-10 workflow `wf_eab9377a-ce9` (queue revisions 9-10, 2026-09-24)); report `.md` writes are blocked for subagents. Discovery intermediates excluded from Git (`EXCLUDED_FILES_MANIFEST.json`).

## Final reply (worker `thresh`, B-20260924-007 rev 1 + rev8/rev9 notes)

**Result: at 1180/256, threshold features did not show any new strength in the continuum.** They are strictly stronger only on an identical finite relaxation. Neither method produced a certificate at 1180/256 that covers every centre and angle. Nothing here improves on s_17 > 461300/99853 ≈ 4.619791 (EXT461), and nothing is a frontier claim. I started no new discovery round at 1180/256. T7 was already running and ended at its time limit. Everything after that was exact checking of existing weights, pure W0 rescalings, and single-solve control LPs.

**What is exact** (all in `THRESHOLD_LEMMA.tex` §5; the claim is in `claim.json`, TEAM-B-R03-THRESH, candidate; all replays re-run and matching, see `logs/replay_claim.txt`):
1. **Same sites, same finite poses (Prop. 13).** Sites: the 7576 sites (949 orbits) of `certs/T1180_it4.txt`. Poses: 1580 legal rational poses. With h=1/2:
   - every point-only weighting needs budget ≥ 74248729672616/4398051342773 ≈ 16.882188 W0;
   - the mixed point/2-of-3 scheme reaches 1062035205/63525428 ≈ 16.718269.
   The point side may also put weight on every feature member, so this gap comes from the thresholds. The float LPs agree: 16.684 (mixed) vs 16.905 (points).
2. **Named survivors (Prop. 14).** Six certificates fail at explicit legal rational poses with exact charge below W0: `P1180_it2`, `P1180_it2s`, `T1180_it2`, `T1180_it3`, `T1180_it4`, `T1180_it4s`. It follows that no rescaling can work for either final weighting:
   - mixed (T7 weights): M/min C ≥ 202292420/11885563 ≈ **17.0200**;
   - points (P4 weights): M/min C ≥ 1544477456/90802995 ≈ **17.0091**.
   So the finite-relaxation advantage does not survive in the continuum. The mixed weights are even slightly further from certifiable.
3. **Fixed-site point obstruction at 1184/256 (Prop. 15).** For every h ≤ 1/2, point weights need a budget of at least:
   - 17.156986 W0 on the 5172 rescaled sites;
   - 17.006160 W0 on the 6536 sites of the 1184 mixed scheme.
   So no point-only certificate on these fixed site sets exists at 1184/256. This is not a point-weight ceiling. The unconverged 1184 mixed scheme is worse on those poses (ratio 17.49), so there is no evidence that threshold features succeed there either.
4. **Why the certificates fail.** In all five failing boxes examined, the verifier's lower bound equals the exact charge at a legal pose next to the box, so the failures are real.
   - Mixed dips: a 2-of-3 feature (W up to about 0.06 W0) loses its whole weight when one member leaves.
   - Point dips: "pinched" slivers about 1e-7 wide, where three sites leave through three edges at once.
   The float oracle (resolution 0.005) misses both kinds.

**Largest side certified in this pilot:** none for mixed. For points, nothing new beyond WP147 (1176/256, accepted) and the `wpoint` candidate at 1178/256 (not master-accepted). There is no useful restricted coverage.

**Checks of the verifier.** No mixed certificate verified, so the feature code path was checked on the verified WP147 certificate:
- 1-of-1 features in place of every point: VERIFIED with the identical tree (749512 nodes).
- Threshold lowered to 1-of-2: fails the budget check (capacity 2).
- 2-of-2 pairs, moving a feature orbit, W0 +0.5%: each gives a failing box.
- Exact leaf test on the mixed `T1180_it4`: 1072 leaves and 3216 rational poses all OK; the planted mutant is caught.

**What an adversary should attack first:**
1. `pdual_check.py`:
   - the duality inequality;
   - rounding, clamping and legality of the dual poses;
   - using all sites of the certificate for the depth;
   - the claim that the bound holds for every h ≤ 1/2 (depth only shrinks);
   - the independent parse in the new `--mixed` mode.
2. `survivor_check.py`: the closed-square convention at h=1/2 and the vertex legality test.
3. Scope wording: Props. 13 and 15 are about finite pose sets and fixed site sets, not the continuum and not a ceiling.

**Credit.** The method and its lineage (Levy squares project, Guzhou R038, Mira-acc, Kleddamag n11/n17) are credited in `SOURCES.md`. Nothing was downloaded or executed. No processes are running.

Files are in `C:\Users\Lucas\Documents\Programmieren\17squares-team-b\teams\team-b\runs\20260924-02\thresh\`:
- `THRESHOLD_LEMMA.tex` (compiles cleanly to 8 pages in %TEMP%\tb_tex_thresh), `SOURCES.md`, `claim.json`, `checkpoint.json`
- exact tools: `pdual_check.py`, `survivor_check.py`, `rescale_w0.py`, `thr_verify.py`
- `tests/make_feature_controls.py`, `tests/fcontrols/`
- `certs/`, `logs/`, `discovery/`

---

## REPORT (full text; the harness blocks report `.md` writes)

# Claim or experiment

- **Claim ID / family:** TEAM-B-R03-THRESH. Weighted charging: point weights vs k-of-m threshold features (method-comparison pilot).
- **Producer / base:** Team B worker `thresh`, run 20260924-02. Checkout `codex/team-b` (HEAD c3886cff at delivery; nothing committed by the worker). Queue B-20260924-007 rev 1; rev8/rev9 notes applied.
- **Status:**
  - exact-replayed by the producer; independent audit pending.
  - Refuted as certificates: P1180_it2, P1180_it2s, T1180_it2, T1180_it3, T1180_it4, T1180_it4s.
- **Domain:**
  - Parent unit squares P(c,θ) = c + R_θ[−1/2,1/2]² in the closed container [0,L]²; boundary contact allowed.
  - Charge is taken on the closed core Q_h (h = 1/2 unless stated).
  - Every centre and every angle for the continuum statements.
  - L = 1180/256 = 75520/2^14; probe at L' = 1184/256.
  - Poses in the exact statements are exact rational: c and τ = tan(θ/2) on the 2^−40 grid.
- **Statements:** Props. 13 (finite separation), 14 (named survivors and the rescaling bounds) and 15 (fixed-site point obstruction at 1184/256), as in the final reply above and in `claim.json`. None of them says anything about s_17 beyond known bounds.
- **Dependencies:**
  - `THRESHOLD_LEMMA.tex` Theorems 1 and 6 and Lemmas 3–4 (counting lemma, cores, attainment, exclusion principle) are used only to interpret S2/S3.
  - `thr_verify.py` (sha256 534db84e…484c) extends the accepted `wp_verify_v2.py` kernel.
  - The exact statements themselves are decided by `pdual_check.py` (0b7bb2ba…95d6) and `survivor_check.py` (79804485…fe14).

## Proof or certified construction

- **Prop. 13(i), 15 (LP duality).**
  - Masses x_j ≥ 0 sit on explicit legal rational poses (the D4 images of each pose share its mass equally).
  - Depth: d(p) = Σ_j x_j·1[p ∈ Q_{1/2}(c_j,θ_j)], and D = max over the sites of d(p).
  - For w ≥ 0 with point charge ≥ W0 at those poses: D·Σw ≥ Σ_p w(p)d(p) = Σ_j x_j Σ_{p∈Q_j} w(p) ≥ W0·Σx_j, so Σw ≥ β·W0 with β = Σx/D.
  - Membership is decided in integers from cos θ = (1−τ²)/(1+τ²) and sin θ = 2τ/(1+τ²).
  - Cores shrink for h < 1/2, so d can only decrease and β still holds.
  - In Prop. 15, β > 17 contradicts hypothesis (b), M < 17·W0.
- **Prop. 13(ii).** The certificate's own charge (points plus 2-of-3 features, capacity 1) is evaluated exactly at the same 1580 poses. The minimum is 1016406848, which gives the ratio M/min.
- **Prop. 14.** Exact Fraction charge after an exact check that the four vertices are legal. A rescaled scheme needs W0' ≤ the charge at the survivor, which gives the two ratio bounds.
- **Direction of the implication.** A point-only certificate valid on the continuum satisfies the finite constraints, so β bounds its budget. The converse does not hold: Prop. 13(ii) is not a certificate.

## Reproduction

Run from `teams/team-b/runs/20260924-02/thresh`. Every command and its expected output is in `claim.json` `replay`; the matching outputs are in `logs/replay_claim.txt`.

Continuum runs (`thr_verify.py`, 3 procs):

| certificate | result | notes |
|---|---|---|
| `T1180_it4` | NOT VERIFIED | 2021/2048 tasks complete; box lower bound 0.999612103 |
| `T1180_it4s` | NOT VERIFIED | box lower bound 998387292/999570000 |
| `P1180_it2s` | NOT VERIFIED | 1661/2048 tasks complete |
| regression, `pos_f11` | VERIFIED | 749512 nodes |
| other controls | fail as required | logs in `logs/ctl_*.txt` |

The exact inputs are in `certs/`, `discovery/runs/` and `tests/fcontrols/` (hashes are listed in the session log above).

Discovery (float only, not part of any proof):
- `discovery/mdisc.js`, D4-symmetric LP, 653 frozen point orbits, h_disc = 0.4999.
- Final LP values: P4 16.9047; T7 16.6839 (P653/T509, 77 poses still violated).
- 1184 probe: X1184_P0 17.108 (points); X1184_T6 16.875 (mixed, unconverged).

## Adversarial checks

Controls on the verified WP147 certificate:
- pos_f11: identical tree.
- neg_f12: budget 33947293824 ≥ 17e9, fails the exact check.
- neg_f22, neg_f11_move, neg_f11_W0up: failing boxes.

Other checks:
- Leaf test on `T1180_it4`: ALL OK; the mutant is caught.
- `pdual_check --mixed` consistency: on point-only weights the ratio (16.904728) is ≥ β (16.874987), as it must be.
- E1 control: no exclusion is claimed, so E1 cannot contradict anything here.

Vulnerable steps: see "What an adversary should attack first" above.

## Coverage gained and exact remaining gap

- **For s_17:** none.
- **Method information:**
  - Finite-relaxation advantage of about 1%.
  - Continuum penalty with this pipeline: about 2% for the mixed weights, about 0.6% for the point weights.
  - The mechanism is thin slivers that the float oracle cannot resolve.
- **Open:**
  - whether threshold features certify anything beyond EXT461;
  - point-weight ceilings; the Prop. 15 obstructions are for fixed site sets only.
- **Reopening criterion:** a verifier-driven or exact placement oracle, or catalogue-oriented cores as in K17, and only then a campaign above EXT461.
