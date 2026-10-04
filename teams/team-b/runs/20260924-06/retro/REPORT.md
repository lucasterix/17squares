<!-- Transcribed verbatim by the Team B spawner on 2026-09-25 from the retro worker's
final reply (workflow wf_5dc58da1-f5f); the worker's REPORT.md write was blocked by the
harness. Non-author check: ../retro-check/CHECK.md. -->

# REPORT — retro (RETRO: known-answer calibration of the pinned free search)

The harness blocked the REPORT.md write. The spawner should save this text as `teams/team-b/runs/20260924-06/retro/REPORT.md`.

## Header

- **Claim ID / family:** none; no `claim.json`. B-CONS, queue B-20260923-004 rev 8, design record construction-1 with both judges' required changes.
- **Label:** verification/infrastructure, zero exclusion content.
- **Producer:** worker `retro`, run 20260924-06.
  - Base: `codex/team-b` at 3d762bab. Inputs from origin/main 5b7ff746.
  - Everything is uncommitted.
- **Status:** heuristic discovery in floating point. Every retained record and every best record was decided exactly; there is one exact HIT at n = 28.
- **Domain (n = 28 and n = 29):**
  - n closed unit squares `c_i + R(θ_i)[−½,½]²` in `[0,L]²`.
  - Centres and signed angles are free; boundary contact is allowed; interiors are disjoint.
- **Exact statement (n = 28):**
  - The rational configuration `exact/n28/n28_uniform_s2801_k11_slp_raw_exact.json` (sha256 bb7f416d…a35b) is an admissible packing of 28 unit squares.
  - Its side is L = 420359160719393/72171543964209 < 3 + 2√2, checked by our own exact SAT check and by `verify_rational_packing_n_v2.py --n 28 --reference q2:3,2`.
  - The comparison uses L < 3 + 2√2 ⇔ L < 3 or (L − 3)² < 8.
  - Minimum wall margin: 1/1492537313432834.
- **Relation to the record:** none claimed. L exceeds the published truncation 5.82444461667405 by 1.9e-14, and also exceeds 5.82444461667406. It is a rediscovery of the published value to all 15 published digits, not an improvement.
- **Lower-bound implication for s_17:** none.

## Sources and blindness

See `SOURCES.md` and `sources_pins.json`.

- **Primary pages:**
  - D. Ellsworth, "Squares in Squares", https://kingbird.myphotos.cc/packing/squares_in_squares.html (lastModified 09/24/2026 17:18:52).
  - D. Ellsworth, "older records and/or alternative packings", https://kingbird.myphotos.cc/packing/squares_in_squares__compared.html (lastModified 09/24/2026 04:21:57).
  - E. Friedman's page as archived by the Internet Archive on 2023-05-30, https://web.archive.org/web/20230530194618/https://erich-friedman.github.io/packing/squinsqu/.
- **Access:** 2026-09-24, about 21:30–21:45 UTC. Page text was extracted with in-page JavaScript; no screenshots were taken.
- **n = 28:**
  - New record 5.82444461667405… (degree-6 lock icon). Quote: "Rigid. Found by David Ellsworth in December 2025, using his modified version of Thomas Schadt's simulated annealing program, starting from randomness."
  - Previous record 3 + 2√2 = 5.82842712474619…, "Found by Frits Göbel in early 1979." Friedman's 2023 caption: "s = 3 + 2 √2 = 5.828+ Found by Frits Göbel in 1979."
- **n = 29:**
  - Previous record 5.93434180499654… (Gensane and Ryckelynck, April 2004; Friedman's caption gives 5.934+).
  - New record 5.93383346267692… (Schadt, December 2025, "starting from randomness"; "Optimized by David Ellsworth in December 2025"; "Similar to the packing found by Thierry Gensane and Philippe Ryckelynck in April 2004").
- **n = 17:**
  - Hämäläinen 7/3 + 5√2/3 = 4.69035593728849…;
  - Cantrell (symmetric, September 2023) 4.68012531131999…;
  - Bidwell/E1 4.67553009360455… ("Based on packing found by Pertti Hämäläinen in 1980");
  - Göbel 4 + 1/√2.
  - The Burns value is secondary and comes from cons-frame's SOURCES.md.
- **Recorded discrepancy:** the Bidwell year is 1997 in Friedman's archive and 1998 in Ellsworth's list. It does not matter here.
- **n = 10:** s(10) = 3 + 1/√2, "Proved by Walter Stromquist in 2003." (from the pages; the paper itself was not read).
- **Evidence level:** all record values are public releases on a maintained list.
- **Blindness intact.** No figure, SVG, coordinate listing or explore-group view of the n = 28 or n = 29 records was opened, before or after the runs. REDISCOVERY is the preregistered float criterion. The structure match was not inspected.

## Method

`retro_search_v1.js` is an n-generic port of the pinned route: cons-free `cons_free_search.js` (sha bd7db178) with B1 settings, mode cont, moveset v1, and families uniform, grid and insert. It includes L-BFGS, monotonic basin hopping, continuation, bisection polish, dilation repair and in-run SLP.

- **Components:**
  - Kernel `lib/core_v1.js`: a verbatim copy of cons-obst (sha d517369f).
  - `slp_polish_n_v1.js`: the cons-free SLP (sha 6ed31667), with N turned into a parameter.
  - `retain_n_v1.js`: the rules-v2 retention path with an n-specific threshold.
- **n-scaling rule (preregistered):**
  - L0 = 4.90·√(n/17) and polishBelow = 4.76·√(n/17).
  - slpBelow = T_prev(n) + (4.70 − U)·√(n/17), which equals 4.70 at n = 17.
  - retainThr = T_prev(n).
  - grid_v1 dims: all (r,c) with r,c ∈ {m, m+1, m+2}, m = ⌊√n⌋ and r·c ≥ n, sorted by (max, min, r). This reproduces cons-free's list at n = 17, which is asserted at start-up.
  - Everything else is cons-free's (maxMin 1500).
  - Added cap: maxEvals 8e6, which is 2.08 × the smoke maximum and bound no start in any run.
- **Exact admission:** `exact_admit_n_v2.py`. It uses the cons-obst recipe:
  - rational half-angle and 1e15 denominators;
  - a dilation lemma with exact recomputation;
  - its own SAT check and its own Q(√2) or rational comparison;
  - the versioned verifier `verify_rational_packing_n_v2.py`, which is the master verifier plus `--n`, the q2 and rat references and `--all-conflicts`.

## Controls (all before the prereg and before any campaign CPU)

| Control | Result |
|---|---|
| a | `controls/control_a_result_v1.json`: B1 uniform {0–5, 55}, grid {0–4, 55} and insert {0–5, 46} (20 records), plus CMP1 uniform 0, grid 0 and insert 81 with in-run SLP. All bit-identical (every cons-free field; wall-clock `ms` excluded). PASS. |
| b | `control_b_result_v1.json` and `_v2.json`: byte-identical stdout and identical exit codes against the master verifier (sha f81c4eab) on E1V, cons-free B1_insert46, B1_uniform8, B2_F3, F4, cons-lpx SA_ref_4p69035594, the committed SAC17 file and a float-format input, each with and without `--require-improvement`. Also n-generic grid checks at n = 28, 10 and 29, and q2 and rat unit tests. PASS. |
| c | `control_c_result_v1.json`: `kfield.check_e1_exact` (rti, 2781838) finds E1 admissible in K with 24 contact pairs by kfield's count. The reference_U polynomial evaluated at L_E1 in K is exactly 0, and L_E1 lies in the isolating interval, so L_E1 = U. Decimal E1 through the rational verifier gives INPUT_REJECTED (exit 2). PASS. |
| d | `control_d_result_v1.json`: SAC17 (sha d8223b64) with square 15 at −2atan(1/50000) is rejected with the single conflict (7,15); at +2atan(1/50000), with (3,15). Checked with the versioned and the original verifier, and `--all-conflicts` lists exactly one pair and no wall violation. SAC17 is never a seed. PASS. |
| e | `control_e_result_v1.json`: T − 1e-12 goes to FROZEN, T + 5e-7 to NEAR, T + 2e-6 is not retained, and a residual of −5e-10 goes to NEAR, for both T = U and T = 3 + 2√2. End to end through the runner: FROZEN and NEAR. PASS. |
| f | `control_f_result_v1.json`: 9 of 9 n = 10 starts reach s(10) after SLP. The synthetic record at 3 + 1/√2 − 1e-12 compares "less" (own check and compare_q2), fails geometry (wall violation) and is not a HIT; its dilation compares "greater". PASS. |

## Step 0 (zero CPU): n = 17 coverage

`coverage_n17.json`, produced by `step0/coverage_n17_v1.py`, is a text scan of 13,464 files in 10 construction directories, with E1 dependence as each worker reported it.

| Packing | Where it appears |
|---|---|
| Göbel 4 + 1/√2 | All formulations. It is the dominant attractor from random starts (cons-free B1: 275/316). |
| Hämäläinen 4.6903559 | Only in cons-lpx fixed-angle strata. The single cons-frame hit is its census of the cons-lpx file. |
| Cantrell 4.6801253 | cons-free (B5, tabu on own finds), cons-sym (E1-independent), cons-pt and others. |
| Burns 4.6776483 | Everywhere; it is the second attractor (cons-free B1, E1-independent). |
| E1 = U | Found from random starts by the pinned route (B1: 24/316; CMP1: 56/822). |

- **Hämäläinen free-angle polish.** `step0/hamalainen_polish_result_v1.json` is one SLP run of 300 iterations on `SA_ref_4p69035594`.
  - Result: 4.690355937290 → 4.678926432080 after 198 accepted steps.
  - It descends (not a free local optimum), but to the known F4 level 4.6789264, not to U.
  - E1 matcher (cons-free tabu rule, radius 0.15): 15/17 before, 12/17 after.
- This is not a known-answer miss, because E1 is based on Hämäläinen's packing. It triggers nothing.

## Smoke and preregistration

- **Smoke** (`smoke/smoke_n28_result_v1.json`; seeds 92801–92803, not campaign seeds):
  - 32 starts, 571.0 CPU-s (578.1 s wall for all calls).
  - Mean 17.8 CPU-s per start, maximum 52.0 s; maximum 3.85e6 evaluations and 1,197 minimizations.
  - Best result: 5.8284271247462, the Göbel level.
- **`prereg.json`** (sha 8d1c6eaf…ff6b):
  - Written 2026-09-24T22:06:47Z, before campaign CPU; the n28 campaign launched at 22:07:05Z.
  - Pinned files and hashes, seeds 2801/2802/2803 × k = 0..99 (300 seeds), parameters and caps.
  - HIT and REDISCOVERY definitions, the rate normalisation, and the decision rule:
    - R1: exact HIT (R1a with REDISCOVERY, R1b HIT only);
    - R2: no HIT but an apparent float improvement or an undecided record;
    - R3: nothing, i.e. "not found at budget B", with no automatic next step.
  - The n29 condition.
  - CPU guard 12,600 s (n28) and 13,500 s (n29).

## Results

**n = 28 (primary).** Data: `runs/n28/analysis_v1.json` and `exact/n28/INDEX.json`.

- **Volume:**
  - 300/300 starts, all ok.
  - 415,998,626 evaluations, 156,994 minimizations, 4,140.9 CPU-s, 1,487 s wall with 3 processes.
  - No start hit the evaluation cap; 41 starts ran SLP.
- **Final float sides** (SLP value if SLP ran):
  - 1 start at 5.8244446 (uniform, start 11);
  - 4 at the Göbel level 5.8284271 (uniform 3, insert 1);
  - 15 at 5.8331799;
  - about 17 at 5.83026;
  - the remainder at 5.85 and above, including trivial 6.0 endings.
- **Exact admission:**
  - 47 records decided (44 retained plus 3 best-of-family); own check and verifier agree in all.
  - 3 records are exact HITs, all from the same start. As distinct starts: HIT = 1, REDISCOVERY = 1.
  - The retained records at the Göbel level are all exactly feasible and compare "greater".
- **The HIT start:** 553 minimizations, 1,025,728 evaluations, 11.8 CPU-s.
  - Repaired output: 5.824444616710652. SLP output: 5.824444616674069 (exact L above).
  - Structure: 16 axis-parallel squares and 12 at a common tilt of 30.2914°.
  - Replay is bit-identical (`controls/replay_hit_n28_result_v1.json`).
- **Rates** (raw rate: 0.240 per 1e8 evaluations):

| Measure | n = 28 value | Normalised to the n = 17 E1 rate |
|---|---|---|
| Per 1e8 eval-equivalents (w = 378/136 = 2.779) | 0.0865, 95% CI [0.0022, 0.482] | 0.0114, CI [0.00029, 0.064] |
| With the measured CPU-per-evaluation weight 2.28 (secondary) | — | 0.0140 |
| Per start | 1/300 | 0.049 of 56/822 |
| Per CPU-h | 0.87 | 0.018 of 48.7 |

- The Göbel level alone: 4 starts, normalised 0.046, CI [0.012, 0.117].
- The n = 17 E1 rate of the same binary is 56 U-level hits in 740,381,494 evaluations and 822 starts (cons-obst CMP1, sha bd7db178 with in-run SLP). The ≤ U + 1e-6 criterion also gives 56.

**n = 29 (conditional, weak, reported separately).** The condition held (session CPU 4,921.3 s ≤ 7,200 s). Data: `runs/n29/analysis_v1.json`.

- 300/300 starts, 289,984,894 evaluations, 2,729.8 CPU-s.
- 26 records decided exactly: 0 HITs, 0 REDISCOVERYs.
- Best 5.948250471; one start at 5.9648025, which is Bidwell's 1998 level.
- Upper 95% bound of the normalised rate: 0.056.

## Verdict

- **R1a:** exact HIT with REDISCOVERY at n = 28. The pinned free route found the December 2025 record value from random starts, in 1 of 300 starts, at about 1.15 CPU-h.
- **The per-start probability is low and poorly determined:** 0.33%, with a count CI of 0.025–5.57 hits in 300. An independent replicate would find nothing with probability of about 0.37.
- **Scale:** per evaluation-equivalent, the route finds this record about 1/88 as often as it finds E1 at n = 17 (CI 1/3,400 to 1/16).
- **What it does not mean:**
  - It is not evidence that the n = 17 null is calibrated complete.
  - The success probability for an unknown n = 17 structure is unknown.
  - Schadt's and Ellsworth's budgets are unknown.
- **n = 29:** no HIT at budget B. It is weak and does not change R.
- **Next step:** a master decision (maintenance-only construction or otherwise). There is no automatic next step and nothing is posted.

## Deviations and errata

1. The REPORT.md write was blocked; this text is the report.
2. `campaign_v1.py` required `run = true` and could not execute the preregistered conditional n29. `campaign_v2.py` adds only the condition check (cpu_ledger `total_before_n29_cpu_s` ≤ 7,200). No parameter, seed or guard changed, and `campaign_v1.py` is unchanged.
3. `admit_batch_v1.py` and `analyze_v1.py` were written after the prereg, while the n28 campaign was running. They implement the prereg rules. `analyze_v1.py` was edited before its first run so that it counts distinct starts; the admission index counts records.
4. Erratum to `prereg.json`, which is not modified: the smoke note says "1 start per family was cut by the smoke budget". In fact no call was cut; each family loop stopped once less than 10 s of budget remained.
5. Under rules v2 there is no tolerance gate, so outputs with float residuals in (−1e-9, 0), including some at the trivial 6.0 level, were retained as NEAR. All were decided exactly and compare "greater".
6. Some CPU items use wall time as an upper bound (`cpu_ledger.json`). Session total: 7,684.9 s = 2.13 CPU-h.
7. Control (c): kfield counts 24 contact pairs, while the judge's text said 22 contacts. The counting conventions differ; this is not load-bearing.

## Reproduction

Run from `teams/team-b/runs/20260924-06/retro/` (full list in `checkpoint.json`):

- `python controls/control_a_replay_v1.py`
- `python controls/control_b_verifier_equiv_v2.py`
- `python controls/control_c_typed_e1_v1.py`
- `python controls/control_d_sac17_v1.py`
- `node controls/control_e_retention_v1.js`
- `python controls/control_f_q2_n10_v1.py`
- `node step0/hamalainen_polish_v1.js`
- `python step0/coverage_n17_v1.py`
- `python campaign_v1.py n28`
- `python admit_batch_v1.py n28 --cpu-limit-s 1800`
- `python analyze_v1.py n28`
- `python verify_rational_packing_n_v2.py exact/n28/n28_uniform_s2801_k11_slp_raw_exact.json --n 28 --reference q2:3,2 --require-improvement` → PASS, less, exit 0.
- Single-start replay of the HIT: `node retro_search_v1.js --n 28 --seed 2801 --family uniform --first 11 --starts 1 --L0 6.288551689613529 --polishBelow 6.1088787841959995 --slpBelow 5.859831261727371 --retainThr 5.82842712474619 --maxMin 1500 --maxEvals 8000000 --out DIR`

## Coverage and remaining gap

- Excludes nothing, and there is no gain against accepted results.
- It measures the search power of one route on one known answer.
- Open questions:
  - replication with other seed sets;
  - the per-start rate with a usable CI;
  - comparison at a matched annealing budget, which is unknown;
  - any bearing on n = 17 structures, which is unknown.

## Adversarial checks (attack first)

1. Exact replay of the HIT file with an independent checker.
2. Prereg-before-CPU timestamps and hashes (`runs/n28/pins.json`).
3. The n-scaling rule: the only record-derived inputs are T_prev and the float REDISCOVERY threshold.
4. The `campaign_v2.py` diff.
5. Distinct-start counting.
6. The retention scope: only outputs are retained; intermediate hop states are not examined.

FILES:
The retro directory now holds 513 files; every one is listed with bytes and sha256 in `MANIFEST.json`. Bulk subdirectories, hashed only there: `exact/n28/` (144 files), `exact/n29/` (82), `controls/control_a_runs/` (72), `runs/n28/` (56), `runs/n29/` (35), `controls/control_f_runs/` (23), `smoke/n28/` (16), `controls/control_e_runs/` (14), `controls/control_f_exact/` (8), `controls/replay_hit_n28/` (5), `controls/control_b2_exact/` (3). No file outside this directory was created or changed.

All paths below are under `C:\Users\Lucas\Documents\Programmieren\17squares-team-b\teams\team-b\runs\20260924-06\retro\`.

- `MANIFEST.json` aec89bcbb19b6bd389c60fe1038d03f490c9d2bdf9410c48a7046c01bc3125f9
- `SOURCES.md` b09043adc4665213cad20880604a9a849b0fda95496531cdf3077c1f34127747
- `sources_pins.json` 7058d1fa39d664955386b892bd589e5fedd0ea5e9a764d5f6309df5878100433
- `checkpoint.json` cec2a5e3d74fa237e9931b1b5fe18cd844a0d6c1ccb6215b805f655289adac70
- `cpu_ledger.json` e0edeee32dd800bced9cb5d4420558c622e03eacf09406e91d5950b399adab9b
- `prereg.json` 8d1c6eafa04f0baa3b91c6cc46207987742fa60bbf8367c62b0c1a4b0872ff6b
- `make_prereg_v1.py` f2f400ae9dac2bc431e1d8b5cb000b69aa3509379fad7eba388e8e4193922f34
- `retro_search_v1.js` 0becbff9c25d4c2225df000dd95e89eac61b541d9db2fe95efa3c1aacf7f797e
- `lib/core_v1.js` d517369f6d942c49c463112546a7c7ae279628c89e3a3fd84d8a8171eb4257ce
- `slp_polish_n_v1.js` 3c0fdfa3996abc8b395e43f77bf7cb75e9176e1082425f618f2bb82281af9a3e
- `retain_n_v1.js` 981f2f14380ceccbebbe965426289f86203c5d1bd0db193186e333ac6a6bf4d7
- `verify_rational_packing_n_v1.py` e4e9b403102b0f25e700ce0aba3e54d5b2abb43ab9c13d18d473cee0274603e8
- `verify_rational_packing_n_v2.py` 4ff5818475863bd0e4215d1b139aa4a8f3a64f554bc45e035e29078d0fd3e5c4
- `exact_admit_n_v1.py` f8a95bc29ff51a214425966b65d9fdaf82897b0ac79588ee8cc760983a1427c5
- `exact_admit_n_v2.py` 960eb2a2d8d6a9b40e79df42120cb9a3402d366ce6343aa29be713f63c8e1499
- `campaign_v1.py` 59236ab43d07ed9d81405c47e4c3dcda5d7e653ff1cbd7abd941635be50626ba
- `campaign_v2.py` 0c0f7aeca346eeee612717a92478e806124f2b591cb742b4661ff6202a1b2155
- `admit_batch_v1.py` 5e46134d522540e0e95ba970be254c8faf931f0961d6390026cdebad8752bd8d
- `analyze_v1.py` 85f665ba9f571486d0eb0ead29e57f5af058e8f4d812842aacd1cf2f194225da
- `coverage_n17.json` e7837ab5534aecf6cd6658b6a2b4cd180a32de7d3208a77a4438f67220303f5f
- `inputs/SAC17_POSES.json` d8223b645c64e4d0a77203fb4222e47485cdb0da20d73bf14286acf7e333834f
- `inputs/control_packing_at_V.json` 80517f416215e07ae4202a28d53c9fdbb0f3e6d27ebf00de9d059d82ddbddc70
- `inputs/reference_U.json` 5442c89227944035f707f2ef763840ab898d64401289fade4b9397d4d817fa47
- `inputs/verify_rational_packing.py` f81c4eabb5a64bf99849250db3e05117586bf17b873157c4ab4af9edc6c4904a
- `step0/hamalainen_polish_v1.js` e25ad1bedb01c5b8189af9b22197f5d3ded1ff6bcfe113cbca34814eeb47e890
- `step0/coverage_n17_v1.py` f2bd5ac98fad1ef2b4e46880922a65fc1f892df25569efa9b7fc671e715723d7
- `step0/hamalainen_polish_result_v1.json` a1d8adfef64cba734763db8c4a57680f6d1c8f1a4dc974fa93e17d5e511fddf7
- `step0/coverage_n17_stdout.txt` b959d2f27cde4239189734fbd966e05f0643c62380b82dcba39049dce662e9ad
- `smoke/smoke_n28_v1.py` 8de8dced8d3dc6ba96afe6455564590afcc61df273d2ff0749c93e59a3aedfa2
- `smoke/smoke_n28_result_v1.json` 2be21381b8ad00be0ce3086bbd341d45cebb25265200c333388f3606d4c3cc47
- `controls/control_a_replay_v1.py` 54202ed0c824b37cc487f2769482508ae9d3af446bf36e023ca6de542a32b686
- `controls/control_a_result_v1.json` cc3c48449dfd38b9a8043f74cd6af5f2cfd5c52d1ca971e5f5f1a85c9035c968
- `controls/control_b_verifier_equiv_v1.py` e577e6b97e3aad08fe9488948f83bf5c6881f5f3b2c030df85c7cbb776f7629f
- `controls/control_b_verifier_equiv_v2.py` a8c5ad484c20af40c26ce649e32d9f1e5546c2c2360100c5ab569ac25db0c8e7
- `controls/control_b_result_v1.json` ee7003e34d4578b0698febff073c40e91d859879bf160667fd3b56c2e3252a70
- `controls/control_b_result_v2.json` 10d4082e49214ef9b9795ff4b0c61a48dbe586ef5aea6a41e18ae4f3bc2c2b41
- `controls/control_b_float_input.json` e81fe9ad0e94f97c7b04abe0608f340ec069d2e063952661db241f691b462766
- `controls/control_b_grid_n10.json` cf7e87c0e498dc5a1cb1b13787e7f392c054c9276d18d43f743390511fcfcba5
- `controls/control_b_grid_n28.json` 8146058039b2c90358a8902f85f92ee1b657743d9f9bbe47bc0efc822bcd4b65
- `controls/control_b2_grid_n10.json` cf7e87c0e498dc5a1cb1b13787e7f392c054c9276d18d43f743390511fcfcba5
- `controls/control_b2_grid_n28.json` 8146058039b2c90358a8902f85f92ee1b657743d9f9bbe47bc0efc822bcd4b65
- `controls/control_b2_grid_n29.json` 978a31f2157119a340a921abd14ddee4951d668a2480ef378a7a8efd16627527
- `controls/control_c_typed_e1_v1.py` 34456fba19e1f58609d1933a279380671c7c1cb1e1b0203d9e4d694ae54f58ca
- `controls/control_c_result_v1.json` 1017cd0e826a1db0144bf76f4aa90326238f7549d5d22411251273e31513610a
- `controls/control_c_e1_decimal_input.json` be3bf196a4a67418cdf8b85ee49e41062a06dff07e2a7703061bd5a44f9b3bef
- `controls/control_d_sac17_v1.py` 6d59ab8a69b0f3078d7be6798fb32a6fd561b078431236c4780fe0b10acab4f3
- `controls/control_d_result_v1.json` ccff280f1ae2f02e3ef9ba6c2fa3264184c1e559ef3815a5bbec8b4c499210d6
- `controls/control_d_sac17_choice_minus.json` fd44a492783a7b32074b899b0e5d1e1ace74f402c13a783bf6760a5350bbf79b
- `controls/control_d_sac17_choice_plus.json` 30899520363c2a1499e4868b086f1a29286e996ba52141a749f9c398ff6d2326
- `controls/control_e_retention_v1.js` ea9d4e7c9dc6a487f8d9634e6718720503ff6222f1829cd55d015bb2d5d7b309
- `controls/control_e_result_v1.json` ac3147456e1aa9f81b6a88660e75344e7d67f1e5a293e6403191ea70f8ada07a
- `controls/control_f_q2_n10_v1.py` a9385e46ab58fbf5b521f9d100862799de00826f00cac5c4e356c0a0440f427a
- `controls/control_f_result_v1.json` c85d925cacf4757adebfd766111b8f17490bc4986ebb03fd6e61ca1a10e6aa5c
- `controls/replay_hit_n28_result_v1.json` 0f9a7ed66c6bc236709d3fe4e8f67e45f3b8ddec7bd4b7ed06184a94f72ff565
- `runs/n28/pins.json` 5f103e00614498f163815687ef70b4fa32fae408c87b5536c807b15d17866fb8
- `runs/n28/campaign_record.json` bca78caceb37fc46a08c74688f0361d94fe52ceb21cea5152fefaf37866ddc42
- `runs/n28/analysis_v1.json` 24afffb78010366a1fe339efd901216c92edf14ae55db6e9b13a27cbf2bcd44d
- `runs/n28/uniform/starts.jsonl` 25a2b8926ae9c223c3c5a6ec0acac3dfbdd2c0c853cf7d75b20fd1ada41678b0
- `runs/n28/grid/starts.jsonl` 7a07f00d7b0e72199d2b78be80307a89704cd98f1546135cef97c8239a188fe7
- `runs/n28/insert/starts.jsonl` 7901531553be7f3d4f08807f60988239d7f45f5fb14c191371c2cf6d745175bc
- `runs/n29/pins.json` 2de1fe3c4f776b7b8d7705995c2a966690a32263a1127fa1d368fcd7b8af4c98
- `runs/n29/campaign_record.json` 482c429b475fb29829ce97feeb12aa36ab92c144332eb0801f3dd345a0a59549
- `runs/n29/analysis_v1.json` 5d4babe9b5646414e58bdf66fce8338ac3f2b9511cb960e7578104918fb31f95
- `runs/n29/uniform/starts.jsonl` 5de497c3f5ba1e1d609a2b52087609ad5af5657358904d097d336bc6dd64ce50
- `runs/n29/grid/starts.jsonl` 095cb96534361d3409e05a343f571f8d2c22cbb75ee683057662d3dfa508f55a
- `runs/n29/insert/starts.jsonl` 98b73b74bf178440d311fee9aac331f63f224719bfcf10f1927bccbe63d3ff43
- `runs/n28_campaign_stdout.txt` 23c4316c1c86473ae2e9f3f1d427e9dfb17fe9411939150081e9652ec3798dd0
- `runs/n29_campaign_stdout.txt` 7fa55571931ab1802cc4da92cdd684d25d6322870822ee0696988ff9a1a975d1
- `exact/n28/INDEX.json` 7ed02a96120a713d9f871b173ac60e9188271e6c0392a5cbe0f92c133ced906c
- `exact/n29/INDEX.json` 7aaad755f46262c078e683dc69d458b86900474cf2e2006918378edd2455270a
- `exact/n28/n28_uniform_s2801_k11_slp_raw_exact.json` bb7f416d04f1f8cfa5e6988842897dca7128238bdbe2ddc1e6eefb705de3a35b
- `exact/n28/n28_uniform_s2801_k11_slp_decision.json` eac9f9e546ebf8b4d3272cced6bd0fc4e7cf152d58e02e637f8fb2c4aae27b1e
