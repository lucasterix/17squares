# REPORT — WP-2 repair of the independent WP147 checker (wp_adv_check_v2.py)

Provenance: transcribed by the Team B spawner from the final reply of `wp147-adv` (wave-5 workflow `wf_eb7965eb-8f4` (queue revision 4, 2026-09-23/24)); report `.md` writes are blocked for subagents. Stored outside `20260923-01/wp147-adv/` so that its `MANIFEST_WP2_v2.json` check stays exact.

WP-2 is closed in the new file `wp_adv_check_v2.py` using option (b): a run with `--resume` can never print VERIFIED. The exact WP-2 forged cache now gives CONDITIONAL-ON-CACHE with exit 4. All tests pass, and the fresh 147/32 positive control prints VERIFIED with counts identical to v1. `wp_adv_check.py` and the other 43 tracked files in the directory are byte-identical to the git HEAD blobs. The pinned `checkpoint.json` was not touched; this task checkpoints to `checkpoint_wp2.json` (status complete). The harness blocked the write of `REPORT_WP2_v2.md`, so the full report is below.

## Final reply

**Semantics chosen: (b).**
- **Fresh mode (no `--resume`):** the progress file is only appended to, never read. VERIFIED (exit 0) needs all v1 fresh-run conditions plus a new check, `require_fresh_provenance`: every task id must have a DONE, balanced record computed in this same run, and no cached record may be present. If that fails it raises `ProvenanceError`, giving NOT VERIFIED (exit 3).
- **Resume mode:** cached records are used without recomputation, so the run never prints VERIFIED. At best it prints `CONDITIONAL-ON-CACHE: ...` with exit 4. This holds even when 0 records were accepted.
- **Why this closes WP-2:** cached records can enter only through `load_cache`. That is reachable only under `if a.resume`, and resume mode returns before the VERIFIED print.
- **Why not (a):** recomputing every cached task is just a fresh run (about 2 minutes). Storing leaf certificates means about 369k leaves, nearly the same work to re-check, and a new tiling check to trust.
- **Cached-record checks:** records are checked for internal consistency (signature, keys, id range, tree identity, task volume, balance). These are necessary conditions, not evidence; the WP-2 forged record passes all of them.

**Reproduction.**
- The master script, run unchanged on a scratch `git archive` copy, prints `WP1_REPAIR_CONFIRMED_AND_WP2_REPRODUCED` with exit 0. Its JSON matches the committed one apart from run times and the Windows path separator.
- My own forged record equals the master's.
- On v1: fresh gives exit 1; resumed gives `VERIFIED (exit 0, 0.1 s)` with "to run 0".
- On v2: the same record gives exit 1 (signature mismatch, so the task is recomputed and fails). Re-signed for v2 it gives exit 4 CONDITIONAL.

**Kernel identity.** `ast_identity_v2.py` reports "KERNEL IDENTICAL (only main changed)": 27 top-level statements have identical ASTs, and none of the 18 new names is used by kernel code. It also returns exit 1 on three scratch kernel mutants.

**Tests (`tests_v2/`).**

| Suite | Result | What it covers |
|---|---|---|
| `test_wp2_resume` | 46/46 pass | the forged case, 37 corrupted records, genuine partial/resumed/tampered caches on the true 4.5625 certificate |
| `test_fresh_controls_v2` | 27/27 as expected | v1's fresh-run controls on v2, including exact witness squares for N1-N4 |
| `mutation_wp2` | 11/11 mutants caught | removing both guards (MB, MD) makes the forged case print VERIFIED exit 0 again, and the suite catches it |

**Positive control.** `wp_adv_check_v2.py` on the 147/32 certificate with `--procs 4`: VERIFIED exit 0 in 120.2 s. 864/864 tasks, 738338 nodes, 369148 closed, 453 empty, max depth 34, min excess 996 — all identical to the master's fresh v1 replay.

**New file hashes (sha256 of LF bytes).**
- `wp_adv_check_v2.py`: `7d59987e6ff22f92ac6df01e1b0b07a10f3fe9d607f6501e59dc6b96a14c9cac`
- `check_manifest_wp2_v2.py`: `561813741bdd4608ab8d179a3338efd3afd9d3e42c2d8c7334bbd27d6279df78`
- `MANIFEST_WP2_v2.json`: `1c5d525bb9af4c1a9768040f14f6c4b53a8f67ee16a8d0f489d1a9a63cb66fe7`
- pinned v1: `0759458b734b37614c759b45a91be683b3d9ce6c3c425d324e182c6ee5c5f3d2`

`check_manifest_wp2_v2.py --check` returns MANIFEST CHECK: OK (71 files plus the AST identity check).

**What an auditor should attack first:**
1. Look for any input or option combination in v2's `main()` that reaches exit 0 while a counted record was not computed in that run. Candidates: `--progress` equal to the `--json` path or the certificate path, a directory, a symlink, concurrent writers, `--max-tasks`.
2. Whether anything downstream treats exit 4, or the word "VERIFIED" inside "NOT VERIFIED", as success.
3. Whether the AST script really compares what it claims, and whether the mutant list misses a case.

## Full report

### WP-2 repair: explicit fresh/resumed acceptance semantics for the independent WP147 checker

- **Claim:** repair of master objection WP-2 to the WP147 verification tooling. Queue task B-20260923-005 revision 1, master `be99299`.
- **Producer:** Team B worker `wp147-adv`, author of `wp_adv_check.py`. Baseline HEAD `106a8fa`, run 20260923-02.
- **Status:** candidate tooling repair; it needs a non-author audit. WP147 is not reopened: the accepted bound 147/32 rests on fresh runs, which this repair does not touch.
- **Scope:** only the acceptance rules of `wp_adv_check_v2.py`. There is no new mathematical claim about s_17.
- **Pinned files:** `wp_adv_check.py` (`0759458b…`) and the other 43 git-tracked files in the directory are byte-identical to the blobs at `106a8fa`. The five `runs/*.log` files are gitignored and untouched. The earlier task's `checkpoint.json` is pinned too, so this task uses `checkpoint_wp2.json`.

#### 1. Reproducing WP-2

**Master script.** `check_master_controls.py` (`acfa3479…`) writes its result JSON next to itself, so I ran it unchanged on a `git archive` copy of `research/master/wp-master-audit-20260923` in a scratch directory.
- Output: `WP1_REPAIR_CONFIRMED_AND_WP2_REPRODUCED`, exit 0.
- After removing run times and the Windows path separator, the regenerated JSON is identical to the committed `master_controls.json`: v1 fresh gives exit 1, v1 resumed gives exit 0 VERIFIED.
- Evidence: `runs_v2/master_controls_rerun.{json,stdout.txt}`.

**Own reproduction (`tests_v2/repro_wp2_v1.py`).** It builds the forged record independently. The task volume is `(10·2^29)^2 · 27146·2^28 = 210032001915255830890072663654400`, and the record equals the master's literal record.

```
v1 fresh   : 1 NOT VERIFIED (a task failed / gave up) (exit 1, 0.4 s)
v1 resumed : 0 VERIFIED (exit 0, 0.1 s)      # "to run 0", "VERIFIED: every closed unit square ..."
v2 resumed (same v1-signed record):   1 NOT VERIFIED (a task failed / gave up)
v2 resumed (record re-signed for v2): 4 CONDITIONAL-ON-CACHE (not a proof; rerun without --resume)
WP-2 REPRODUCED ON v1 | v2 never VERIFIED on forged cache
```

#### 2. Semantics (b) and why it closes WP-2

**Fresh mode (no `--resume`).**
- The progress file is only appended to, never read.
- VERIFIED (exit 0) requires all v1 fresh-run conditions.
- It also requires `require_fresh_provenance`: task ids 0 to ntask−1 each have a DONE, balanced record returned by `pool.imap_unordered(run_task, …)` in this run, and no cached records exist.
- If the check fails it raises `ProvenanceError`, giving NOT VERIFIED (exit 3).

**Resume mode (`--resume`).**
- Matching records are used without recomputation.
- A static check placed before every path to exit 0 means this mode never prints VERIFIED.
- If all accounting passes, the result is `CONDITIONAL-ON-CACHE`, exit 4. It means only: *if* the cached records are genuine outputs of this checker on this certificate, then claim (C) holds.
- This applies even when 0 records were accepted.

**Exit codes:**
- 0 VERIFIED (fresh mode only)
- 1 NOT VERIFIED
- 2 bad input, bad option or unreadable progress file
- 3 incomplete accounting, negative-control option or provenance check failed
- 4 CONDITIONAL-ON-CACHE

**Cached-record checks (`validate_cache_line`).**
- The signature is compared as canonical JSON. It includes a format tag, the certificate and checker hashes, grid, tgrid and maxdepth.
- The record must have exactly the expected keys, status DONE and an integer id in range.
- Counters must be nonnegative integers and satisfy `nodes = 2·leaves − 1`.
- `vol_top` must equal the task's true volume, and the volume balance must hold.
- `balanced` must be `true`, and `min_excess` must be consistent with the leaf counts.
- Duplicate ids are discarded.

These are necessary conditions, not evidence. The WP-2 record passes all of them, which is why it can only end CONDITIONAL.

**Why (b) rather than (a).**
- Recomputing every cached task is a fresh run, which takes about 2 minutes, so the cache would add nothing.
- Storing and re-checking leaf certificates means about 369k leaves, nearly the same box-test work, plus a new tiling check that would itself need auditing.
- Under (b), VERIFIED depends only on the v1 kernel and v1 accounting, which the master already audited, plus one check.

**Why this closes WP-2.** Records not computed in the run can enter only through `load_cache`, which is reachable only under `if a.resume`. Every resume-mode path returns exit 4 or an earlier failure code before the VERIFIED print. Fresh mode never reads the file, and its extra check requires every record to come from this run.

**Kernel identity (`ast_identity_v2.py`: "KERNEL IDENTICAL (only main changed)").**
- v1 lines 56–356 appear verbatim once in v2.
- 27 top-level statements have identical ASTs, in the same order: the imports, the constants, CertError, `parse_cert`, `data_checks`, `worker_init`, `beyond_sqrt2m1`, `r_floor`, `box_test`, `run_task`, `pos_int`, `nonneg_int`, `make_tasks`, and the `__main__` block.
- Only `main` changed.
- None of the 18 names that exist only in v2 is referenced by unchanged code.
- Neither file contains an `assert`.
- The script returns exit 1 on three scratch mutants: `box_test` changed by +1, `r_floor` with an added `+0`, and an injected `abs` that shadows the builtin.

#### 3. Tests

**`test_wp2_resume.py`: 46/46 pass (79 s).**
- The forged record re-signed for v2 gives exit 4 CONDITIONAL, with no VERIFIED line and JSON `unconditional:false`.
- The same certificate run fresh gives exit 1.
- The master's literal v1 record is rejected (signature mismatch), recomputed, exit 1.
- The forged file passed with `--progress` but no `--resume` is not read; exit 1.
- `--max-tasks 0` in resume mode gives exit 3.
- `--resume` without `--progress` gives exit 2.
- A genuine FAIL record from a real run is never resumed.
- 37 single-field corruptions are each rejected with their specific reason and recomputed, exit 1. They cover hashes, format, parameters, `grid:true`, ids (1, −1, "0", true, false, 0.0), status, keys, volumes (+1, broken balance, int instead of string, leading zero, 5000 digits), `balanced`, `nodes`, leaf-class volume, maxdepth, `min_excess`, truncated or non-UTF-8 lines, arrays, deep nesting and duplicate ids.

Genuine cache on the true 4.5625 certificate (`--procs 4`):

| Step | Result |
|---|---|
| Fresh run | VERIFIED exit 0; 79464 nodes, 39759 closed, 405 empty, depth 25, min excess 71 (same as the pinned v1 run) |
| Partial run, `--max-tasks 300` | exit 3; 300 genuine DONE records |
| Resume | exit 4; 300 accepted, 564 run; counts identical to fresh |
| Resume with full cache | exit 4; "to run 0" |
| One genuine record tampered | rejected; 863 accepted, 1 recomputed; exit 4; counts identical |
| Fresh mode given the full cache file | all 864 tasks recomputed; VERIFIED exit 0 |
| Resume with a missing progress file | exit 4 |

**`test_fresh_controls_v2.py`: 27/27 as expected (194 s).**
- N1–N4 give exit 1, each with an exact witness square (weight below W0, checked with exact fractions) taken from the failing box.
- D1, D2 and D3e give exit 1; D3a–d give exit 2.
- C1 gives exit 3; C2a–g give exit 2; C3 and C4 give exit 1.
- v1's mutants applied to v2: M1, M2, M3 and M6 give exit 1; M5 gives exit 3; M4 falsely accepts N1, as designed.

**`mutation_wp2.py`: 11/11 mutants caught as designed.** Each mutant runs the full 44-test fast suite; unmutated v2 passes 44/44.
- MA: static check removed.
- MB: both checks removed — the forged case prints VERIFIED exit 0 again, and the suite catches it.
- MC: fresh mode reads the cache.
- MD: fresh mode reads the cache and the run-level check is removed — VERIFIED exit 0 again, caught.
- ME: no signature check (caught by 10 tests).
- MF: plain `==` for the signature, so `true == 1`.
- MG: no `vol_top` check.
- MH: duplicate records overwrite each other.
- MI: no tree-identity check.
- MJ: FAIL status accepted.
- MK: no type check on the id.

#### 4. Positive control

`wp_adv_check_v2.py research/master/wp-review-20260923/inputs/WP_L1176_256.txt --procs 4` (certificate `b91dc884…`):
- VERIFIED exit 0, mode fresh, `unconditional: true`.
- 864/864 tasks (864 fresh, 0 cached), 738338 nodes, 369148 closed, 453 empty, 0 irrelevant, max depth 34, min excess 996.
- 120.2 s.
- Every count is identical to `master_independent_replay.json`.

#### 5. Replay (from the repository root)

```
python -B teams/team-b/runs/20260923-01/wp147-adv/check_manifest_wp2_v2.py --check      # ~1 s
python -B teams/team-b/runs/20260923-01/wp147-adv/tests_v2/repro_wp2_v1.py               # ~3 s
python -B teams/team-b/runs/20260923-01/wp147-adv/tests_v2/test_wp2_resume.py            # ~80 s
python -B teams/team-b/runs/20260923-01/wp147-adv/tests_v2/test_fresh_controls_v2.py     # ~200 s, 4 procs
python -B teams/team-b/runs/20260923-01/wp147-adv/tests_v2/mutation_wp2.py               # ~10-14 min
python -B teams/team-b/runs/20260923-01/wp147-adv/wp_adv_check_v2.py research/master/wp-review-20260923/inputs/WP_L1176_256.txt --procs 4   # ~120 s
```

#### 6. Remaining gap and what to attack

- **Exit 4 is not success.** A consumer that accepts exit 4, or matches "VERIFIED" inside "NOT VERIFIED", reintroduces WP-2. Acceptance must require exit 0, a line starting with `VERIFIED:`, and JSON `mode: fresh, unconditional: true`.
- **v1 still has the unsound `--resume`.** Cite v1 for fresh runs only, or cite v2.
- **Trust base otherwise equals v1 fresh runs:** the Python interpreter, `multiprocessing`, and worker processes that re-import the checker from disk. If the checker file were swapped mid-run, nothing would notice. This is not specific to WP-2.
- **Misuse note:** `--progress` pointing at the certificate file appends records to it after it has been read. That damages the file but cannot produce acceptance.
- **Attack first:** find any path to exit 0 in v2's `main()` that counts a record not computed in that run. Then check that the AST script compares what it claims. Then look for mutants the suite misses.

Files are in `C:\Users\Lucas\Documents\Programmieren\17squares-team-b\teams\team-b\runs\20260923-01\wp147-adv\`:
- `wp_adv_check_v2.py`
- `check_manifest_wp2_v2.py`
- `MANIFEST_WP2_v2.json`
- `checkpoint_wp2.json`
- `tests_v2\` (`wp2_common.py`, `ast_identity_v2.py`, `repro_wp2_v1.py`, `test_wp2_resume.py`, `test_fresh_controls_v2.py`, `mutation_wp2.py`, `results\`)
- `runs_v2\` (`positive_147_32_v2.json`, `positive_147_32_v2.stdout.txt`, `master_controls_rerun.json`, `master_controls_rerun.stdout.txt`)
