<!-- Transcribed verbatim by the Team B spawner on 2026-09-25 from the retro worker's
final reply (workflow wf_250987f3-4df); the worker's CLARIFICATION_v2.md write was blocked. -->

# CLARIFICATION v2: retro provenance repairs D1–D5

Task: B-20260923-004 rev 10 (queue revision 26, c62907d; RR-070). Worker: `retro` (continued), 2026-09-25.

- **Label:** verification/infrastructure, zero exclusion content.
- **Source of the defects:** `../retro-check/CHECK.md` (sha256 138cf2dd85e4bee9c506565e6347b4c76a606cac4f4d3f4e6e4e263344984d4d), items D1–D5.
- **Scope:**
  - No new search, calibration or numerical batch.
  - One zero-search recomputation of timing sums from frozen raw records (D4).
  - Nothing here changes a count, a rate verdict, the exact HIT or R1a.

**Frozen evidence.** No frozen file was edited. Each cited file is byte-identical in three places: the working copy, `git show 2c9ec41a:<path>`, and its `MANIFEST.json` entry. The frozen texts remain evidence of what was written. This note corrects them only where it says so. Paths are relative to `teams/team-b/runs/20260924-06/`.

| path | sha256 |
|---|---|
| retro/SOURCES.md | b09043adc4665213cad20880604a9a849b0fda95496531cdf3077c1f34127747 |
| retro/sources_pins.json | 7058d1fa39d664955386b892bd589e5fedd0ea5e9a764d5f6309df5878100433 |
| retro/prereg.json | 8d1c6eafa04f0baa3b91c6cc46207987742fa60bbf8367c62b0c1a4b0872ff6b |
| retro/cpu_ledger.json | e0edeee32dd800bced9cb5d4420558c622e03eacf09406e91d5950b399adab9b |
| retro/MANIFEST.json | aec89bcbb19b6bd389c60fe1038d03f490c9d2bdf9410c48a7046c01bc3125f9 |
| retro/REPORT.md | bcf9d3f05f36d3340700898854ec38c05fea6944dc4a8ee9b73a36ba2f80c326 |
| retro/campaign_v1.py | 59236ab43d07ed9d81405c47e4c3dcda5d7e653ff1cbd7abd941635be50626ba |
| retro/campaign_v2.py | 0c0f7aeca346eeee612717a92478e806124f2b591cb742b4661ff6202a1b2155 |
| retro/runs/n28/pins.json | 5f103e00614498f163815687ef70b4fa32fae408c87b5536c807b15d17866fb8 |
| retro/runs/n28/campaign_record.json | bca78caceb37fc46a08c74688f0361d94fe52ceb21cea5152fefaf37866ddc42 |
| retro/runs/n29/pins.json | 2de1fe3c4f776b7b8d7705995c2a966690a32263a1127fa1d368fcd7b8af4c98 |
| retro/runs/n29/campaign_record.json | 482c429b475fb29829ce97feeb12aa36ab92c144332eb0801f3dd345a0a59549 |
| retro/runs/n29/analysis_v1.json | 5d4babe9b5646414e58bdf66fce8338ac3f2b9511cb960e7578104918fb31f95 |
| retro/runs/n28/analysis_v1.json | 24afffb78010366a1fe339efd901216c92edf14ae55db6e9b13a27cbf2bcd44d |
| retro/exact_admit_n_v2.py | 960eb2a2d8d6a9b40e79df42120cb9a3402d366ce6343aa29be713f63c8e1499 |
| retro/verify_rational_packing_n_v2.py | 4ff5818475863bd0e4215d1b139aa4a8f3a64f554bc45e035e29078d0fd3e5c4 |
| retro/exact/n28/INDEX.json | 7ed02a96120a713d9f871b173ac60e9188271e6c0392a5cbe0f92c133ced906c |
| retro/exact/n29/INDEX.json | 7aaad755f46262c078e683dc69d458b86900474cf2e2006918378edd2455270a |
| retro/exact/n28/n28_uniform_s2801_k11_slp_decision.json | eac9f9e546ebf8b4d3272cced6bd0fc4e7cf152d58e02e637f8fb2c4aae27b1e |
| retro/runs/n28/uniform/retained/FROZEN/n28_uniform_s2801_k11_slp.json | 3a09bb3a115ce45b7f2bfec99949b253d7f60ae3eb795cff199535b7f5530154 |
| retro/exact/n28/n28_uniform_s2801_k11_slp_raw_exact.json | bb7f416d04f1f8cfa5e6988842897dca7128238bdbe2ddc1e6eefb705de3a35b |
| retro/smoke/smoke_n28_result_v1.json | 2be21381b8ad00be0ce3086bbd341d45cebb25265200c333388f3606d4c3cc47 |
| retro/controls/control_a_result_v1.json | cc3c48449dfd38b9a8043f74cd6af5f2cfd5c52d1ca971e5f5f1a85c9035c968 |
| retro-check/recount_result_v1.json | b24131d797e0d9bb04e6bc74b8807618f2307cf37f1a05a33cf761bccd0d5fd4 |
| ../20260924-04/cons-obst/campaigns/CMP1/campaign.json (commit e51c611d) | fe75afe89515c89df6afe81eefe00d29b7045ec8b70aac3ba8d4aa7b906cf001 |

New files, all version 2:
- `retro/rates_recompute_v2.py`: 2bbc67c489525ed69520f5a31865efd888235c50bb477760e7fba3b4dce1f369
- `retro/rates_recompute_v2.json`: 71fdf0f83079eb7a2f66a714bce4bb8bf5aa2eb2f509277cf575eba4e2d68006
- `retro/checkpoint_v2.json`: be5f01faa7391755a0e240976e9a8e1aed8361a75d8951f708f8c51ba8df9e40

## D1 — n29 ran under the preregistered condition; it was not "dropped"

**Frozen statements.** Both were written before the prereg:
- `SOURCES.md` §1 (file time 21:43:52Z): "n = 29 (optional instance, dropped; see prereg)".
- `sources_pins.json` `n29.status` (21:44:02Z): "… dropped in prereg because the 4 CPU-h hard stop is allocated to n=28".

**Correction (v2 note, no edit).** The prereg, written at 22:06:47Z (after both statements), did not drop n29. `prereg.json` `instances.n29` records:
- `"run": false`;
- role "CONDITIONAL, WEAK";
- condition: n29 "runs … only if after the n28 campaign AND its exact admission the session CPU is <= 7200 s".

The condition held and the run completed:
- `cpu_ledger.json` gives `total_before_n29_cpu_s` = 4,921.3 s ≤ 7,200 s. The 14 ledger items before n29 sum to 4,921.34 s when recomputed.
- n29 launched at 22:34:05Z (`runs/n29/pins.json`) and finished at 22:50:43Z (`runs/n29/campaign_record.json`, `"n29_condition_used": true`).
- Volume: 300/300 starts, 289,984,894 evaluations, 2,729.75 CPU-s.
- Exact admission: 26 records decided exactly, 0 HITs and 0 REDISCOVERYs. Best float side 5.948250471.

The correct n29 status is:
- a preregistered conditional instance;
- the condition held and the run completed;
- weak, because the new record resembles the 2004 structure;
- reported separately, and it does not change R.

REPORT.md already says this; only `SOURCES.md` and `sources_pins.json` were stale. retro-check confirmed the condition (CHECK.md, item 1).

## D2 — the pin for the n29 driver that actually ran

**What pins.json says.** `runs/n29/pins.json` lists `campaign_v1.py` (59236ab4…) under `files_sha256`. The reason:
- `campaign_v2.py` builds that list from prereg's `pinned_files`, which was registered before v2 existed.
- It also asserts that every listed file still matches its prereg hash.

So the entry correctly shows that v1 was unchanged, but v1 was not the driver that ran n29.

**Actual n29 driver.** `retro/campaign_v2.py`, 5,562 bytes, sha256 0c0f7aeca346eeee612717a92478e806124f2b591cb742b4661ff6202a1b2155. The hash comes from `MANIFEST.json` and equals the committed bytes at 2c9ec41a. Evidence that it ran n29:
- `runs/n29/campaign_record.json` says `"tool": "campaign_v2.py"` and `"n29_condition_used": true`.
- The file time of `campaign_v2.py` is 22:33:58Z, before the 22:34:05Z launch. This is file-system evidence only.
- retro-check diffed v1 and v2. The only changes are the n29 condition, the docstring and the tool field of the record.

**Other pins are unaffected.** The runner, kernel, SLP, retention, admission and verifier hashes in `runs/n29/pins.json` are the ones that ran. n28 used `campaign_v1.py` (`runs/n28/campaign_record.json`), so `runs/n28/pins.json` is correct.

**Pin to use for n29:**
- prereg 8d1c6eaf…;
- driver `campaign_v2.py` 0c0f7aec…;
- all other executables as listed in `runs/n29/pins.json`.

**n29 replay.** REPORT.md's reproduction list omits these commands. Run from `retro/`:
- `python campaign_v2.py n29`
- `python admit_batch_v1.py n29 --cpu-limit-s 900`
- `python analyze_v1.py n29`

## D3 — stage label and verifier version (cosmetic)

**(a) Stage label.**
- **Cause:** `exact_admit_n_v2.py --stage auto` selects "slp" only when the input has a `config_slp` key. The runner's retained SLP files (`runs/<inst>/<fam>/retained/{FROZEN,NEAR}/*_slp.json`) hold the SLP output under `config`, with a top-level `"stage": "slp"` that the tool does not read.
- **Effect:** 11 decision files, and their INDEX.json rows, say `"stage": "repaired"`, although the configuration decided is the SLP output. The recorded `float_L` equals the source's `L_slp`, and `source_sha256` matches the `_slp.json` file.
- **The eleven files (correct label "slp" for all):**
  - n28 (10): grid k15; insert k32, k67, k76; uniform k2, k10, k11 (the HIT record), k33, k35, k55.
  - n29 (1): insert k86.
- **The HIT decision:** `exact/n28/n28_uniform_s2801_k11_slp_decision.json` (eac9f9e5…) decides `runs/n28/uniform/retained/FROZEN/n28_uniform_s2801_k11_slp.json` (3a09bb3a…, `"stage": "slp"`, L_float 5.824444616674069). It writes the raw exact file bb7f416d….
- **Correctly labelled:** the best-of-family inputs (`exact/<inst>/inputs/best_*.json`).
- **No dependence on the label:** no geometry, comparison, flag or count depends on it. `analyze_v1.py` counts distinct (family, start) pairs from the sources.

**(b) Verifier version.**
- The docstring of `exact_admit_n_v2.py` says "usage: python exact_admit_n_v1.py …" and "The versioned verifier verify_rational_packing_n_v1.py is run".
- The code (line 27) runs `verify_rational_packing_n_v2.py` (4ff58184…), which is the verifier pinned in both `pins.json` files and in control b (v2).
- Read the docstring as `exact_admit_n_v2.py` and `verify_rational_packing_n_v2.py`.

## D4 — timing units, recomputed from the raw records

**Tool.** `retro/rates_recompute_v2.py` (from `retro/`: `python rates_recompute_v2.py`) writes `rates_recompute_v2.json`.
- It is deterministic: two runs gave identical bytes.
- It reads only the frozen `starts.jsonl` files and `exact/n28/INDEX.json`, and records their sha256.
- The CMP1 hashes match cons-obst `campaign.json` (e51c611d) and retro-check's recount.

**Units.**
- **Field `ms`:** per-start wall-clock time, measured with `Date.now` inside the node process, excluding node start-up. Summed over starts, this gives the "summed wall-hour". Both campaigns ran 3 processes in parallel; other load on the machine was not recorded.
- **Field `cpu_ms`:** process user plus system CPU. It is present in retro records and absent from CMP1 records.
- **Mislabel in cons-obst:** cons-obst `campaign.json` calls the CMP1 sum of `ms` (4,136,959) "cpu_ms_sum_of_records". It is wall-clock time (`comparator/cons_free_search.js` line 529: `rec.ms = Date.now() - ts`). That file is outside retro and unchanged; this mislabel is the probable origin of D4.

| | n17 (CMP1, E1 at the U level) | n28 (exact HIT) |
|---|---|---|
| Count | 56 in 822 starts | 1 distinct start in 300 |
| Summed wall-clock | 4,136.959 s | 4,180.264 s |
| CPU | not recorded | 4,140.859 s |
| Per summed wall-hour | 48.73 | 0.861 |
| Per CPU-hour | not computable from raw records | 0.869 |

**Rate comparison in one unit.** In summed wall-hours: 0.861 / 48.73 = 0.0177. REPORT's "Per CPU-h 0.87 … 0.018 of 48.7" mixed n28 CPU time with n17 wall time. It should read: per summed wall-hour, n28 0.861 and n17 48.73, ratio 0.0177.

**Estimate only (not a raw-record value).** Scaling CMP1 wall time by control a's n17 CPU/wall ratio (1.0025; 23 replays with the same kernel) gives about 48.6 per CPU-hour for n17, and a ratio of 0.0179.
- CPU/wall ratios: n28 0.9906, n29 0.9986, smoke 0.9928, control a 1.0025.
- The node processes are single-threaded, so the two units agree to about 1% and the rounded conclusion (about 0.018) stands.
- Elapsed campaign wall time (1,487.2 s for n28 and 998.1 s for n29, 3 processes) is a third unit and is used in no rate.
- The Göbel level at n28: 4 starts, 3.44 per summed wall-hour.

**Secondary CPU weight.** The prereg says "smoke vs control a, 2.28". From the raw records:
- smoke: 571,035 CPU-ms over 53,426,092 evaluations;
- control a: 108,404 CPU-ms over 23,082,547 evaluations;
- so w = 2.2759.

| Weight | Normalised rate |
|---|---|
| preregistered w = 2.28 | 0.013939, i.e. **0.0139** (matches retro-check) |
| unrounded w = 2.2759 | 0.013965 (probable source of REPORT's 0.0140) |
| campaign-based w = 2.1195 (informational) | 0.0150 |

REPORT's value is corrected to 0.0139 at the preregistered weight. The primary normalised rate is unchanged: 0.011435 (w = 378/136), 95% CI [0.00029, 0.064]. R1a and all counts are unchanged.

## D5 — limits of the web evidence

1. **Producer reads** (retro, 2026-09-24, about 21:30–21:45 UTC; per SOURCES.md):
   - Method: Ellsworth's main page and "compared" page were read as page text (`document.body.innerText`) in the Claude Browser pane, not through a summarizer. No screenshot, figure, SVG or coordinates were viewed.
   - No saved copy: the text was not saved (downloads need approval). The quoted strings in SOURCES.md and sources_pins.json are the only record.
   - Weak pins: the version pins are server `document.lastModified` values (09/24/2026 17:18:52 and 04:21:57). They are not content hashes and identify no immutable version.
2. **Friedman archive snapshot** (web.archive.org, 2023-05-30):
   - The producer read it (SOURCES.md §3, captions for n = 10, 17 and 28).
   - The checker could not reach it with either tool.
   - So this second primary source for the previous n28 record (3 + 2√2, Göbel) has no independent read. Independently, the previous record rests only on Ellsworth's compared page.
3. **Checker reads** (CHECK.md, item 4): browser navigation was refused. WebFetch passes pages through a model, which is weaker than a raw page-text read. The checker confirmed the n28 values and phrases on both Ellsworth pages.
4. **Master** (LATE_DELIVERIES.md, RR-070): the record identification is source-reported and was not re-researched.
5. **Record gap** (not raised by the checker): for the n29 previous record, prereg cites "SOURCES.md items 2 and 3 (5.934+)", and REPORT says "Friedman's caption gives 5.934+". SOURCES.md §3 records only the n = 10, 17 and 28 captions. As recorded, the n29 previous-record pin rests on §2 alone (5.93434180499654…).
6. **What the limits affect:**
   - They affect the identification of 3 + 2√2 as the previous record and of 5.82444461667405 as the December 2025 record (the HIT and REDISCOVERY labels), and the n29 thresholds.
   - They do not affect the exact statement: `exact/n28/n28_uniform_s2801_k11_slp_raw_exact.json` (bb7f416d…) is an admissible packing of 28 unit squares with L = 420359160719393/72171543964209 < 3 + 2√2. Two exact checkers and the spawner's replay confirm it.
   - Evidence level of every record value: a public release on a maintained list, not peer reviewed.
7. **What would remove the limits** (not requested and not done): a user-approved saved copy of the pages with its sha256, or a read by the master.

**Status:** the verdict is unchanged (R1a, weak). Nothing here is about s17. After D1–D4, the only open items are the D5 limits, which remain limits.
