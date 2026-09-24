<!-- Transcribed verbatim by the Team B spawner on 2026-09-25 from the retro-check addendum
final reply (workflow wf_250987f3-4df). -->

**retro-check addendum v2 — Verdict: CONSISTENT.** The producer fixed D1–D5 correctly. The proposal passes the gate but has three minor defects to fix in its prereg. This is verification only; nothing here bears on s_17. Checks used exact Fractions (`recheck_v2.py`, `components_v2.py`).

**(1) Repairs D1–D5**
- **D1:** the 14 ledger items before n29 sum to 246067/50 = 4921.34 ≤ 7200. The n29 record names `campaign_v2.py` with `n29_condition_used` true and 2729.75 CPU-s. n29 INDEX: 26/26 decided, 0 HIT, 0 REDISCOVERY, best 5.948250471. The frozen files still say "dropped", which is correct because they were not edited.
- **D2:** `campaign_v2.py` is 5,562 bytes, sha 0c0f7aec…2155. That hash matches the file, the 2c9ec41a blob and MANIFEST. n29 `pins.json` lists only v1. The v1→v2 diff is the condition, the docstring and the record fields. My CHECK wrongly said "only the condition"; the producer's wording is right.
- **D3:** exactly 11 decisions (10 n28, 1 n29) say "repaired" but come from `_slp.json` sources with stage slp, and all source shas match. `float_L` equals the source field `L_float`; the text calls it "L_slp", a wording slip only. The docstring says v1 and the code runs v2, as stated.
- **D4:** every figure reproduces:
  - n17: 56 hits in 4,136,959 ms; there is no cpu_ms field; 48.7314 per summed wall-hour.
  - n28: 0.86119 per summed wall-hour and 0.86938 per CPU-hour; ratio 0.017672.
  - w = 2.27587; normalised 0.013939 at 2.28, 0.013965 unrounded; primary 0.0114346.
  - Estimate: 48.608 per CPU-hour for n17, ratio 0.017886.
  - `cons_free_search.js`:529 measures wall-clock time.
  - The producer's JSON and input hashes agree with mine.
- **D5:** accurate. "5.934+" is indeed absent from SOURCES.md.

**(2) Frozen files:** `git diff --quiet` exits 0. All 25 cited hashes and CMP1@e51c611d match the working copy, the blob and MANIFEST, and MANIFEST checks 513/513.
- **N1 (pre-existing, not a change):** 3 retro stdout `.txt` files, and my own `recount_stdout.txt`, differ from their blobs only by CR bytes. Their mtimes predate the commit, and the working copies match their manifests. A fresh clone would fail the manifest check for them.

**(3) Proposal:** it is structurally different, not a seed increase: rigid moves, D4 flips and exchanges of components from a relaxation witness. M2 checks out exactly:
- W and E1V share the 13 short edges and the 6 components.
- W's 10 overlaps equal the ISC list, all between components, and all squares are contained.

All pins resolve to the stated hashes. No SN-REDOCK or `retro_search_v2` files exist, so nothing was run. The success gate is the established one (the `--require-improvement` flag exists), with stops S1–S5, no scale-up and an honest null.

Defects:
- **P1:** the P2 threshold is no power test. At the 6.8% base rate, P(≥10/100) = 0.144. That base rate also counts random single-square starts reaching the U level, not re-docking E1V's already-assembled components at V. Relabel P2 as a functionality control.
- **P2:** worst-case Stage-W caps come to about 61 CPU-min, over its 60-min limit, at control a's 4.70 µs per evaluation. S5 would then cut starts with no preregistered order, which biases the strata. Fix the order or lower the caps.
- **P3:** M1 `ADMISSION.md` is absent at 1a66aa9b. It, E1V, `core_v1.js` and CONSTRUCTION_RULES_v2 are cited without commit ids, and kfield has no sha.
