# CHECK — cons-check-cons-infl (non-author, rules v2)

Provenance: transcribed by the Team B spawner from the final reply of `cons-check-cons-infl` (wave-8 workflow `wf_d3ec02fa-87e` (queue revision 8, 2026-09-24)); report `.md` writes are blocked for subagents.

**Verdict: CONSISTENT-WITH-NOTES.** No exact candidate has L < U. All 345 exact candidates pass both my checker and the master verifier, and both put every one above U. The two checkers never disagree.

**Final reply (cons-check-cons-infl)**

- **Scope:** a non-author check of `teams/team-b/runs/20260924-02/cons-infl/` (uncommitted working copy). I did not import any of the producer's code. The one exception is the deterministic replay in item 5, which runs the producer's runner.
- **Exact check (item 1):**
  - `exact/` holds 345 exact candidates (209 decided the first way, 136 decided from raw angle data); `FROZEN/` is empty.
  - Every candidate is PASS in my checker and PASS (exit 0) in the master verifier, and both compare it "greater" than U.
  - For every candidate, L, the minimum wall margin, the minimum pair gap and the sha256 are identical between the two checkers and the producer's stored verify outputs.
  - The smallest exact L is U + 4.72e-13.
- **My own reconstruction:** I rebuilt all 152 NEAR_U numeric originals and the 76 pool numerics myself. Angles are reduced exactly from the true double value, and I apply the smallest uniform dilation that makes each configuration feasible. Every one passes and is greater than U. The raw GR records need a dilation of at most 1.7e-16. The closest record is an SLP output at U + 4.45e-15.
- **Rules v2 (item 2):**
  - The v2–v4 runners have no tolerance gate, and their negative controls are present and correct.
  - Numeric originals are kept separately from the reconstructions.
  - All 7 campaign records carry verified hashes, the RNG/seed scheme, budgets and deterministic termination reasons. There is no wall-clock batch, no restricted formulation and no lower-bound inference.
  - All 1741 hashes in `MANIFEST.json` match the working copy.
- **Replay (item 3):** the GR-only chain to U replays bit-identically (all fields except `ms`, 56 s), including its 25 NEAR_U records. All the calibration and benchmark numbers I re-read from the logs match the report.
- **Benchmark budgets:**
  - The baseline arm matches the committed B1 records at `1908b1a` in all 300 cases (every field except `ms`).
  - Starts and seeds are identical to the baseline's, but per-start budgets are not, and the producer says so.
  - The GR full-protocol arm used 0.232 CPU-h against the baseline's 0.404. Over all GR v4 arms on the same families, the distinct CPU was 0.647 h. The reply's "0.78" counts the shared billiard stage twice.
  - The conclusion is robust: GR had more total CPU than the baseline on these families and got 0 U-level hits against 24.
- **SOURCES.md:** the paper's details are unconfirmed; the rest checks out.
  - I could not open the GR05 full text: Springer redirects to its idp.springer.com sign-in step, which I did not follow.
  - The bibliographic data (DCG 34 (2005) 97–109) matches public metadata and the master's source list.
  - The method description matches the runner, and I re-derived the ψ/φ formulas.
  - Still unconfirmed: the procedure parameters and the printed s₁₁/s₁₇ digits.
- **Attack first:** the paper-side attribution details above; the SLP-assisted counting in the U-level comparisons; and whether the rules' residual clause should apply to raw rather than repaired residuals.

---

# CHECK — cons-check-cons-infl (non-author replay check, construction rules v2; plus the rev7 addendum on budgets and attribution)

## Header
- **Checker:** `cons-check-cons-infl` (Team B); not the author.
- **Object:** `teams/team-b/runs/20260924-02/cons-infl/`, an uncommitted working copy on `codex/team-b`.
- **Prompt:** `20260923-02/prompts/cons-check-v2.md`, with WORKER=cons-infl and OBJRUN=CHECKRUN=20260924-02.
- **Rules applied:** WORKER_RULES (20260923-01), the 20260923-02 addendum, `CONSTRUCTION_RULES_v2`, and `WORKER_RULES_ADDENDUM_rev7`.
- **Inputs:** copied from `ba22bc4` into `inputs/`. `verify_rational_packing.py` f81c4eab…904a, `reference_U.json` 5442c892…fa47, `control_packing_at_V.json` 80517f41…dc70. All equal the producer's copies.
- **Output directory:** `teams/team-b/runs/20260924-02/cons-check-cons-infl/`. No report file was written; this text is the check.
- **Verdict:** CONSISTENT-WITH-NOTES. No exact discrepancy; no L < U.
- **Lower-bound implication:** none.

## Own tools (standard-library Python; independent of the producer's code)
- **`own_exact_check.py`** (sha256 prefix ccc37d63):
  - (x, y, cos, sin) must be rational with cos² + sin² = 1 exactly; float fields are rejected.
  - All 68 vertices are computed explicitly and must satisfy 0 ≤ x, y ≤ L.
  - Pairs use the separating-axis test on the 4 edge normals, written in the centre/support form gap = |n·Δc| − h_i(n) − h_j(n). This is a different formula from the master's vertex min/max. Contact is allowed.
  - U is compared through root isolation by Descartes' rule with exact bisection, not by a Sturm sequence, followed by the sign of p(L).
- **`selftest_own.py`: SELFTEST PASS.**
  - Comparisons with U at the interval endpoints, at U ± 1e-15 and at a 2⁻²⁰⁰ bracket are correct.
  - The control packing at V gives PASS, greater.
  - Overlap and wall violations give FAIL; a non-rotation gives REJECT; a float input is rejected.
  - U = 4.675530093604550951634111270…
- **Master control:** exit 0, PASS, greater; with `--require-improvement`, exit 1.
- **`own_recon.py`** (1ae18ea6): an independent reconstruction.
  - Each 17-digit string is read as the exact double it denotes.
  - θ is reduced modulo π/2 with a 90-digit π, then rational half-angle rotations are formed.
  - Uses the closed-form minimal uniform dilation k* (walls h/x and h/(L0−x); pairs min over the 4 normals of (h_i + h_j)/|n·Δc|).
  - The result is re-checked exactly and compared with U.

## 1. Exact results
- **All 345 exact candidates** (`batch_exact.py` → `results_exact.json`):
  - Own check: PASS in 345/345. Master verifier: PASS, exit 0, in 345/345. All compare "greater".
  - L strings, minimum wall margins (identical exact strings), minimum pair gaps and input sha256 agree between the two checkers and with the producer's `*_verify.json`.
  - Minimum exact L: `exact/NEAR_U_BM1_slp_campaigns_BM1_base_insert_0006_exact.json`, with L − U ≥ 4.720e-13 (reply: "U_float + 4.7e-13", correct).
  - Minimum among the raw-mode decisions: L − U = 3.505e-12 (reply: "3.5e-12", correct).
- **Index and provenance** (`cross_index.py`):
  - `INDEX.json` (209 = 152 NEAR_U + 57 pool representatives) and `INDEX_v2.json` (136 = 117 + 19) match the files exactly.
  - All 152 NEAR_U lines have a decision, and all 117 runner lines also have a raw-mode decision.
  - The numeric copies in `exact/` equal the NEAR_U lines byte for byte. `FROZEN/` is empty.
- **Own reconstruction** (`run_recon.py`, 345 jobs): every job is PASS and greater.
  - The raw angle data of the 117 runner records need a dilation of at most 1.7e-16, including angles up to 1.06e9 in C1S3. The producer's claim "≤ 1e-13" holds as an upper bound; its chosen k is 1.002e-13 because it uses a fixed margin.
  - The best raw record is C1v4S3 at L* = U + 3.04e-12.
  - The v3 wrapped exports need k−1 up to 2.2e-8 and the pool representative C1raw c002 needs 6.3e-6. This confirms the export defect is real, and that those exact files are still valid packings.
  - The 35 SLP outputs need at most 3e-16; the closest is L* = U + 4.45e-15.
- **Class constraints:** none are claimed; the formulation is free.

## 2. Rules v2 compliance
- **Runner and retention code** (`gr_infl_v4.js`, read in full):
  - There is no tolerance gate. FROZEN means min(L_raw, L_repaired) < U_float. NEAR_U means a side in [U_float, U_float + 1e-6], or a repaired residual in (−1e-9, 0).
  - Retention runs at each billiard end, each WP improvement and the final state, which covers the best state of every trajectory.
  - ψ (separating-axis max over 4 normals divided by 1 + |cos Δ| + |sin Δ|) and φ (2·min(x, 1−x, y, 1−y)/(|c| + |s|)) are correct. I re-derived both: they are the largest common side with disjoint interiors, and the largest side that fits in the unit container.
  - The circumdisc shortcut (|d|² ≥ 2s²) is sound.
  - The v4 angle fold keeps geometry invariant, because a square is invariant under rotation by π/2.
- **Negative controls:** v2, v3 and v4 each record U−1e-12 → FROZEN, U+5e-7 → NEAR_U and U+2e-6 → not retained, with records present. There is no control for v1 (smoke only) or for the `slp_post_v1.js` retention path (note N4).
- **Campaign records:** all 7 (C1, C1S3, C1v4, BM1, BM1v4, CAL10, CAL11) are complete:
  - runner sha256 values, re-hashed OK;
  - sub-run file sha256 values, 66/66 OK;
  - seed scheme and per-record RNG states;
  - budgets and parameters;
  - deterministic termination reasons.
  - There is no wall-clock batch, and every labelled variant (Na 10000, `wpRepeat`) is marked as such. `lower_bound_implication` is "none".
  - `MANIFEST.json`: all 1741 working-copy hashes match. The compact `starts_summary.jsonl` files keep per-start L values and RNG states. Stage-2 replays need regeneration from those.
- **Retroactive near-U scan** (`scan_retro.py`, 50 443 records with n = 17 across 106 logs):
  - No float side is below U_float anywhere.
  - All runner and SLP records in the band are in NEAR_U.
  - Exceptions (note N3): the baseline arm's runner (cons-free @`1908b1a`) has no rules-v2 retention. Two baseline raw records lie in the band: BM1 base_uniform lines 5 and 56 (4.6755307978 and 4.6755303523). A further 17 baseline records have repaired residuals of float-noise size, between −4.4e-16 and −9e-18. None of these 19 is in `NEAR_U/`.
  - The 772 v1 smoke NEAR_U records are not decided by the producer.
  - I decided all 791 (`decide_unretained.py`): every one is PASS and greater, the closest at U + 2.59e-7.
- **Raw residuals:** the minimum raw residual in all logs is −1.8e-15. The residual clause of the rules is applied to the repaired export. This is a documented interpretation (runner v2 note), not a gap: the raw residuals are zero by construction, up to float noise.

## 3. Records against pool against exports; calibration; benchmark
- **Replay** (`replay/`, `cmp_replay.py`), using runner v4 (sha256 b4099783):
  - Stage 1 (1703, 323) → 4.675864160334144.
  - Stage 2 rank 0 → 4.675684519407472.
  - Stage 3 (Na 10000) → 4.6755300936075885.
  - Every field except `ms` is identical to the producer's logs, and the 25 stage-3 NEAR_U records are identical. Total time 56 s.
- **Values re-read from the logs, all matching the report:**
  - C1v4 stage 3 with Na 1000 stalls at 4.675684519401.
  - C1S3 with Na 10000 reaches 4.675530114135166; with Na 1000, 4.676327439641 (v3) and 4.6763274208 (v4).
  - Stage 2b reaches U from (1703, 323) → 4.675530093607674 and (1703, 2110) → 4.675530093608501. The latter's billiard output was 4.686166 and it ranked 18th in stage 1. The other 28 outcomes also match (15, 7, 3, 2, 1).
  - CAL10 best: 3.7071068452 (3 + 1/√2 = 3.7071067812). CAL11 best: 3.8770835903.
- **Family distances** (`own_famdist.py`, my own trimmed D4 + relabelling code):
  - All 102 pool clusters reproduce the stated nearest-reference d15 and the stated distance to E1 within 1e-9.
  - Note N2: `pool_C1_raw.json` has **two** unpolished clusters above 0.08, not one: c24 at 0.0816 (to pt-c187) and c29 at 0.0806 (to sym-S071). It also has five clusters between 0.063 and 0.08.
  - Both of the flagged clusters polish to known families: c24 (start 2555) to 4.6801253 (free-c22-F5, d15 0.0128), and c29 (start 2694) to the 4.6915 family.
  - "Every GR cluster ≤ 0.063" holds only for the polished pools and the v4 raw pools. The conclusion "no structure not seen before" stands.
- **Benchmark budgets** (`budget_audit.py`; the CPU values match `bench_table.json`):
  - The baseline takes 300 starts at 0.404 CPU-h. Its 24 U-level hits are already within 1e-4 of U before SLP.
  - The GR full-protocol arm uses the same 300 starts, with the same initial configurations. The generators are textually identical in logic, and v2 equals v4. It used 0.232 h (v4) or 0.344 h (v2).
  - Budgets per start differ in kind and are not equalised by CPU, which the producer discloses.
  - Distinct GR CPU on the same families: 0.647 h (v4 arms) or 1.28 h (v2 and v4 together), with 0 U-level hits. The reply's "0.78 CPU-h" counts the shared stage-1 billiard (0.137 h) twice (note N1).
  - GR from its own starts: 2 hits in 0.932 CPU-h, about 2.1 per hour against the baseline's 59.4, a ratio of about 28. Both hits needed the labelled Na = 10000 variant, and the start families differ between the two arms.
  - The direction of the conclusion is robust.
  - Since every arm polishes its outputs with the same SLP settings, the hit counts are consistent across arms.

## Attribution (`SOURCES.md`)
- **Bibliographic data:** correct. The DOI, DCG 34 (2005) 97–109 (13 pages) and the authors match public metadata and the master's source list entry GR05.
- **Method description:** consistent with the runner (Procedures 1–4, posScale ½, the parameters). The literature values are labelled as quoted, not relied on. Nothing is claimed to be new.
- **The paper itself:** I could not access the full text in this session, because Springer redirects to its idp.springer.com sign-in step, which I did not follow. My reading depth is therefore bibliographic metadata plus the master's source entry. The procedure parameters and the printed s₁₁/s₁₇ digits (including the "dropped digit" remark) are still unconfirmed by a non-author.
- **Other attribution notes:**
  - The cons-free generators and the cons-pt distance are credited correctly.
  - The baseline runner copy (bd7db178, cons-free @`1908b1a`) is not the B1 runner snapshot (b6989409). Its output is nevertheless identical to B1.
  - The checkpoint says the source commit was 47b91f8 while the records say b401b57. This is cosmetic.

## Notes (none load-bearing)
- **N1.** The 0.78 CPU-h total double-counts the shared billiard stage; the distinct figure is 0.647 h.
- **N2.** Two flagged raw clusters, not one; C1 raw distances go up to 0.0816.
- **N3.** The baseline arm and v1 smoke have no rules-v2 retention. The 791 affected records are now decided here, all greater than U.
- **N4.** No negative control exists for v1 or for `slp_post_v1.js`.
- **N5.** The GR05 text still needs a non-author reading.

## Replay
From `cons-check-cons-infl/`:
- `python selftest_own.py`
- `python batch_exact.py`
- `python cross_index.py`
- `python run_recon.py`
- `python scan_retro.py && python decide_unretained.py`
- `python budget_audit.py`
- `python own_famdist.py`
- `python cmp_B1.py <dir>`, where `<dir>` holds `B1_<fam>.jsonl` from `git show 1908b1a:teams/team-b/runs/20260923-01/cons-free/campaigns/B1/<fam>/starts.jsonl`.
- In `replay/`, the three `gr_infl_v4.js` commands from the producer's report, then `python cmp_replay.py`.

Everything is in `C:\Users\Lucas\Documents\Programmieren\17squares-team-b\teams\team-b\runs\20260924-02\cons-check-cons-infl\` (`checkpoint.json` records progress).

Sources consulted: [Springer Nature Link](https://link.springer.com/article/10.1007/s00454-004-1129-z) (redirected, not read), [Semantic Scholar](https://www.semanticscholar.org/paper/Improved-Dense-Packings-of-Congruent-Squares-in-a-Gensane-Ryckelynck/0b74798cf2786bb05eb7d21f6f652eab30666253) (no content returned), and WebSearch metadata (DCG 34(1), 97–109, 2005).
