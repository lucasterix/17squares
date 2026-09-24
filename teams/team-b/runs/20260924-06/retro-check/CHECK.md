<!-- Transcribed verbatim by the Team B spawner on 2026-09-25 from the retro-check
worker's final reply (workflow wf_5dc58da1-f5f); the worker did not write CHECK.md. -->

# CHECK — retro-check (non-author check of teams/team-b/runs/20260924-06/retro/)

I did not write CHECK.md because the subagent rules forbid report .md files. The spawner should save this text as `retro-check/CHECK.md`. Nothing here bears on s_17 (label: verification/infrastructure).

**Verdict: CONSISTENT.** There are five minor documentation or provenance defects. None of them changes a count, a rate or the R1a verdict.

1. **Prereg before any campaign CPU: confirmed.**
   - `prereg.json` (sha 8d1c6eaf…, mtime 22:06:47Z) is older than every file in `runs/` and `exact/`. The first run record appears at 22:07:17Z.
   - Every control, smoke and step-0 file is older than the prereg.
   - Both `pins.json` files have the prereg sha, and the pinned hashes still match the files on disk. `MANIFEST.json`: 513 entries, 0 mismatches.
   - Seeds and start indices 0..99 per family match the registration. The n-scaling parameters recompute to the registered values; slpBelow differs by 1 ulp, which is harmless.
   - The largest start used 3.72e6 evaluations and 1,150 minimizations, so neither cap was ever reached. The only change between `campaign_v1.py` and `campaign_v2.py` is the n29 condition. That condition held: 4,921.3 s ≤ 7,200 s.
2. **Controls re-run with my own code: all pass.**
   - (b) 13 inputs × 2 modes, the producer's 8 plus 5 adversarial inputs of my own. Output bytes and exit codes are identical between the master and versioned verifiers, and my own exact checker gives the same verdicts.
   - (d) I built both pose choices myself. Each has exactly one conflict, (7,15) or (3,15), and no wall violation.
   - Determinism: 3 randomly drawn n28 starts (grid 25, grid 96, insert 29) plus the HIT start replayed bit-identically, retained files included. Only the timing fields differ.
   - (a) All 23 stored replays match the reference logs field for field.
   - (c), (e) and (f) were re-executed and pass.
3. **Recount from the raw records: matches the report.**
   - n28: 415,998,626 evaluations; 1 distinct HIT start; 0.0865 per 1e8 [0.0022, 0.482]; normalised 0.0114 [0.00029, 0.064].
   - n17 CMP1: 56 hits in 740,381,494 evaluations over 822 starts. The raw hashes match the cons-obst manifest.
   - n28 had 4 Göbel-level starts; n29 had 0 HITs.
4. **Public sources.** Browser navigation was refused, so I read the pages with WebFetch. That tool passes the page through a model rather than returning raw text, so this is weaker evidence than a direct read.
   - Ellsworth main page: n28 value 5.82444461667405, "Rigid", and the full "starting from randomness" sentence; the n29, n17 and n10 entries also match.
   - Ellsworth older-records page: n28 previous record 3+2√2, Göbel, early 1979; the n29 history and n17 values also match.
   - The Friedman snapshot on web.archive.org was **unreachable** from both tools.
5. **HIT confirmed with my own exact code.** 28 squares; L = 420359160719393/72171543964209 < 3+2√2; no conflicts; minimum wall margin 1/1492537313432834. L is 1.89e-14 above 5.82444461667405. The census is 16 axis-parallel squares and 12 at 30.2914°.
6. **No n = 17 exclusion or bound claim anywhere.** Session CPU was 7,684.9 s, under the 14,400 s stop.

**Defects (minor):**
- D1: `SOURCES.md` and `sources_pins.json` still say n29 was "dropped", but it ran under the prereg condition.
- D2: `runs/n29/pins.json` pins `campaign_v1.py`, but the run used `campaign_v2.py`, whose hash appears only in `MANIFEST.json`.
- D3: The decision file for the SLP-sourced record says "stage: repaired", and the `exact_admit_n_v2.py` docstring names verifier v1. Both are cosmetic.
- D4: The n17 per-CPU-h rate of 48.7 uses wall-clock ms, while n28 uses CPU ms. The secondary CPU-weight ratio is 0.0139, reported as 0.0140.
- D5: Web check limits: model-mediated reads only, and the archive snapshot was not read.

FILES (all under `C:\Users\Lucas\Documents\Programmieren\17squares-team-b\teams\team-b\runs\20260924-06\retro-check\`; `CHECK_MANIFEST.json` lists all 65 other files with sha256):
- CHECK_MANIFEST.json f211d353e13c68361bd5fae60998bd5631ffe7e254582b7a61a57d9d20f0ec13
- checkpoint.json 9fd1b6b5b5125f1f96933d89a6bdd1ee3c5eda2389bb6c333b374131ad88c018
- own_exact_v1.py c5866b7275e1db34448487d8f8138e4e50ff8cf5f74ee1cb820025052546312a
- check_hit_v1.py e0dedcf562b9aaa6de2cc886d92e4f0c2fdfb88741e64e3009f10ca557d453a8
- hit_check_result_v1.json 3786d80f4c9ee964cca6b9945828de90d111084a3c4682c4183e9ac682e34b16
- recount_v1.py 11d42755e168c05be2f76b2a1c213a3b447e46dd3740db19adf5cde7afb369c6
- recount_result_v1.json b24131d797e0d9bb04e6bc74b8807618f2307cf37f1a05a33cf761bccd0d5fd4
- control_b_own_v1.py e8bc62ae9ee0f4cc2342442a6018381333648e971cbf6b3adfc49ec121c6f70d
- control_b_own_result_v1.json 7d872e12a79868bc04f901ba8932a4424cc9ee112d398a3e30da24f46d814f7c
- control_d_own_v1.py 3355be4f61d68ff637629f46f49a997330ce71ada4606f75ddc1d684cbf2f85b
- control_d_own_result_v1.json 83555709a2b534688008e1082f5b60c93740182717579a79f0d7a5195c715a95
- determinism_v1.py 83c866bd7a64ebe1edaaac7ee47d7d934bcc7ef244eb171613bfea8e3e935e21
- determinism_choice_v1.json da3e8f9ebffea63886b9782700354e559a2748d5df377f3c742343e1dc077521
- determinism_result_v1.json 50f16fcac7ae602abe3117f8c4b5b1acf79210f414b612a306e58c810af7c6a9
- control_e_own_v1.js 2a88b0d51cc7ac4666087ddacff5370e8b0de1923934146e38aef9cab297d489
- control_e_own_result_v1.json 18664a295c994607af952fb62e55d2a43f19abbd8fc55ed9c3be3a7bed26ec7b
- controls_cf_own_v1.py 18b781a68903bd57f9c2b9ddbcc58c62352dc7335491729dae9becb5875c0ea7
- controls_cf_own_result_v1.json 3237bd6ee4fe732d4b3f0da6c25f6b077d9667f68a1c27c3ad176fc26c3942c6
- control_c_own_e1_decimal_input.json be3bf196a4a67418cdf8b85ee49e41062a06dff07e2a7703061bd5a44f9b3bef
- control_d_own_choice_tminus.json 88fdb5f7ce347e44c61e942930e1e878f92d1ca68df88f0df5060accee79f321
- control_d_own_choice_tplus.json 697596d48ae86b6a4aab0ca2242df6c230763dcd9c73d7c45d142b5e43e421d6
- recount_stdout.txt fe2671c550cc0d00796d7188f8f0a1d74746d9a90d5a78db5d4abe8fa12b1484
- Subdirectories (hashed in the manifest):
  - `inputs_git/`: 4 files taken byte-identical from origin/main with `git show`
  - `replay/`: 14 files
  - `control_e_own_runs/`: 17 files
  - `control_f_own_replay/`: 4 files
  - `control_b_own_inputs/`: 5 files
