# AUDIT — wp2-audit (non-author acceptance-path audit of the WP-2 repair)

Provenance: transcribed by the Team B spawner from the final reply of `wp2-audit` (wave-5 workflow `wf_eb7965eb-8f4` (queue revision 4, 2026-09-23/24)); report `.md` writes are blocked for subagents.

## Final reply (wp2-audit, queue task B-20260923-005)

**Verdict: SOUND.** The WP-2 repair `wp_adv_check_v2.py` (sha256 `7d59987e6ff22f92ac6df01e1b0b07a10f3fe9d607f6501e59dc6b96a14c9cac`, LF, untracked on `codex/team-b` at `0d124a8`) closes WP-2.

**Why:**
- A run can print `VERIFIED:` with exit 0 on exactly one path, line 677. That path needs `not a.resume`.
- In fresh mode `cached` stays `{}`, because the only other assignment to it (line 586) is inside `if a.resume`. The progress file is only opened for append (line 603).
- Every top task goes to `pool.imap_unordered(run_task, …)` in worker processes started by this run. `fresh` is written only at line 616, from those records.
- Resume mode always returns exit 4 or an earlier failure code before line 668. It can never exit 0.
- The only other exit 0 is `-h/--help`, which prints usage and claims nothing.
- No FAIL path exists under the prompt's criterion.

**Results:**
1. **WP-2 reproduced on pinned v1** (`0759458b…`, identical to the blobs at HEAD, `106a8fa` and `f46032f`). My independently built forged record equals the master's literal record byte for byte. v1 fresh gives exit 1; v1 resume gives `VERIFIED:` exit 0 with "to run 0".
2. **v1 also accepts false certificates when the cache is built from genuine records.** It printed VERIFIED exit 0 for the false N2 and FL certificates (FL is legacy 4.5625 with its heaviest D4 orbit halved) in three cases:
   - 156 genuine N2 records plus 708 forged ones;
   - all 864 genuine 147/32 records re-signed with N2's hash;
   - all 864 genuine legacy records re-signed with FL's hash.
3. **v2 never reached exit 0 in resume mode, across 22 resume runs.** Each run ended in exit 1, 2, 3 or 4:
   - forged record (exit 4);
   - v1-signed record (signature mismatch, recomputed, exit 1);
   - 8 forged records of mixed leaf types (exit 4);
   - mixed genuine and forged records (exit 4, or exit 1 when a failing task is recomputed);
   - records re-hashed for another certificate (exit 4);
   - duplicate ids, including a forged "empty" record placed before the genuine hardest task (both copies discarded, recomputed, exit 4, counts identical to fresh);
   - 9 out-of-range or wrongly typed ids (rejected);
   - genuine partial cache of a different valid certificate (signature or `vol_top` mismatch, recomputed);
   - `--progress` equal to the certificate, `--progress` equal to `--json`, a directory, and `--res`/`--prog` abbreviations.
4. **Kernel unchanged.** My own `kernel_identity.py` finds all 27 statements AST-identical in order, no rebinding or shadowing of any kernel name, and runtime code objects and globals equal. It catches mutants K1–K7 and accepts the main-only mutant K8. With `--procs 1`, v1 and v2 give identical exit codes and summaries on N1–N4, D1, D2, D3a–e, C1, C2a–h, C3, C4 and E. The legacy fresh run is identical on both (79464 nodes).
5. **Fresh positive replay** (my own run, `--procs 3`, 178.8 s): VERIFIED exit 0, 864/864 tasks, 738338 nodes, 369148 closed, 453 empty, depth 34, min excess 996. This matches both the producer's and the master's replay.
6. **Manifest.** All 71 entries match the raw bytes and are LF-only. The 44 pinned files equal the HEAD and `106a8fa` blobs, and 47 files also equal `f46032f`. The only unlisted files are the 5 gitignored `*.log` files.

**Non-blocking findings:**
- **F1:** the producer's `tests_v2/ast_identity_v2.py` has blind spots. It prints "KERNEL IDENTICAL" for four kernel-altering mutants: tuple rebinding `EXX, _z = 31, 0`, `EXX += 1`, `global EXX` inside `main`, and `r_floor.__code__ = …`. The conclusion still holds for the actual v2 bytes by my check, but repair this script or replace it before reusing it.
- **F2:** `--progress` equal to the certificate path appends JSON to the certificate after it was hashed. The verdict is correct for the original bytes, but the file on disk changes.
- **F3:** with an unwritable `--json`, the run prints "VERIFIED (exit 0, …)" and then exits 1 with a traceback. This errs on the safe side.
- **F4:** `--help` exits 0, and the substring "VERIFIED" appears inside "NOT VERIFIED" and "never VERIFIED". Consumers must require exit 0, a line starting `VERIFIED:`, and JSON `mode: fresh`, `unconditional: true`, `resumed: 0`. The master's `verification/check_master_review.py` already checks the JSON verdict, exit 0 and `resumed == 0`.
- **Unchanged trust base (same as v1):** the interpreter, `multiprocessing`, and workers re-importing the checker from disk after it was hashed.

**Attack first:** F1 (rebinding-type kernel changes); running under the fork start method; any consumer that treats exit 4 as success.

**Replay** (from the repository root; the audit step needs the progress file from the first command):
```
python -B teams/team-b/runs/20260923-01/wp147-adv/wp_adv_check_v2.py research/master/wp-review-20260923/inputs/WP_L1176_256.txt --procs 3 --progress teams/team-b/runs/20260923-02/wp2-audit/runs/pos147_progress.jsonl --json teams/team-b/runs/20260923-02/wp2-audit/runs/pos147_v2_fresh.json
python -B teams/team-b/runs/20260923-02/wp2-audit/kernel_identity.py teams/team-b/runs/20260923-01/wp147-adv/wp_adv_check.py teams/team-b/runs/20260923-01/wp147-adv/wp_adv_check_v2.py
python -B teams/team-b/runs/20260923-02/wp2-audit/kernel_identity_mutants.py
python -B teams/team-b/runs/20260923-02/wp2-audit/producer_ast_blindspots.py
python -B teams/team-b/runs/20260923-02/wp2-audit/audit_wp2.py --procs 2        # ~3 min, ALL SCENARIOS PASS
python -B teams/team-b/runs/20260923-02/wp2-audit/manifest_audit.py
```
I did not write `AUDIT.md` (report `.md` writes are blocked); the full audit text follows. `runs/pos147_progress.jsonl` (0.5 MB, sha256 `5f17135b…`) can be regenerated by the first command; whether to commit it is your call.

---

# AUDIT: WP-2 repair of the independent WP checker (`wp_adv_check_v2.py`)

**Auditor:** Team B worker `wp2-audit`, run 20260923-02. I did not write `wp_adv_check.py` or its repair.
**Baseline:** HEAD `0d124a8`. Python 3.12.10, stdlib only. At most 4 processes. `python -B`, never `-O`.

**Objects:**
- `teams/team-b/runs/20260923-01/wp147-adv/wp_adv_check_v2.py` (`7d59987e…`)
- `tests_v2/`
- `MANIFEST_WP2_v2.json` (`1c5d525b…`)
- `check_manifest_wp2_v2.py` (`56181374…`)
- pinned v1 `wp_adv_check.py` (`0759458b…`)

**Objection audited:** master WP-2 (`research/master/wp-master-audit-20260923/REPORT.md` §WP-2, `check_master_controls.py`).

**Scope:** the acceptance semantics of the checker only. This audit makes no claim about s_17 beyond what fresh runs already give. WP147 (147/32) rests on fresh runs and is not reopened.

## 1. Acceptance-path enumeration (static, v2 lines cited)

**Exit-0 paths.**
- A search for `EXIT_VERIFIED`, `return 0` and `sys.exit` finds exactly one `finish(..., EXIT_VERIFIED)` (line 677) and one `sys.exit(main())` (line 681).
- An uncaught exception exits 1.
- argparse `-h/--help` exits 0. It prints usage and makes no verification claim.
- There is no other exit 0.

**Preconditions of line 677, in order:**
- the certificate parses;
- `data_checks` passes;
- `make_tasks` gives a valid, non-empty grid;
- the top-grid volume identity holds;
- the traversal loop finishes without exception or FAIL;
- `a.max_tasks is None` and `a.fault_task is None` (otherwise exit 3);
- `ids_done == range(ntask)`, `dup == 0` and `vol_done == vol_all`;
- all records are balanced;
- `not a.resume` (line 660; otherwise exit 4);
- `require_fresh_provenance(fresh, cached, ntask)`.

**Which geometric work stands behind each task on this path:**
- `cached` is assigned only at line 581 (`{}`) and at line 586, which is inside `if a.resume`. So in fresh mode `cached == {}`.
- `todo` is all of `tasks`, the kernel's own `make_tasks` output.
- `fresh` is written only at line 616, with records yielded by `pool.imap_unordered(run_task, todo)`. That Pool belongs to this invocation and was initialised with `worker_init(pts, K, W0, fault)`, where `pts` comes from the certificate bytes read at line 537.
- Hence every top task 0..863 is accepted only because `run_task` ran in this invocation and returned DONE with an exact volume balance. `run_task` performs the exact integer branch-and-bound: clip at r(t0), `box_test` with 16 quadratic tests per corner, bisection, and per-task volume accounting.
- The progress file is never opened for reading in fresh mode. Line 603 opens it with mode `'a'`, and `load_cache` is reachable only from line 586.
- The only file data that enters an acceptance decision is the certificate itself. The checker's own bytes are only hashed.
- `require_fresh_provenance` is a second, defensive check. Its meaning rests on the code fact above that `fresh` is written only at line 616.

**Resume mode.** Every path ends at line 667 (exit 4, `CONDITIONAL-ON-CACHE`) or earlier with exit 1, 2 or 3. This is a static rule: it applies even with 0 accepted records or a missing file. The CONDITIONAL sentence is logically correct: if every cached record is a genuine `run_task` output of this checker on this certificate, the claim follows from the v1 traversal argument. The sentence is not evidence of anything.

**Conclusion of §1:** no path lets a task's acceptance, under a verification claim, depend only on file data. PASS.

## 2. Forged caches (`audit_wp2.py`, results in `runs/audit_wp2.json`, clean rerun: ALL SCENARIOS PASS)

**Setup:**
- Forged records are built from my own derivation of the task grid: S=K+30, T=44, H=Lint·2^29, TMAX·2^T=27146·2^28, breakpoints floor(i·len/g).
- "Accepted" means exit 0 and a stdout line starting with `VERIFIED:`.
- N2 is `controls/N2_orbit_lowered.txt` (git-tracked, sha256 `a2f81152…`). It is false: the fresh run fails at task 156.
- FL is the legacy certificate with its heaviest D4 orbit halved (`runs/FL_legacy_heaviest_orbit_halved.txt`, `1a778e6f…`). It is false: the fresh run fails at task 186.

| Scenario | v1 (pinned) | v2 |
|---|---|---|
| S0: WP-2 record, `1 10 1 0`, grid 1/1, maxdepth 3. My record equals the master's literal record and signature. | fresh: exit 1; resume: **exit 0 VERIFIED**, "to run 0" | v1-signed: signature mismatch, recomputed, exit 1. v2-signed: **exit 4**, JSON `unconditional:false`. Fresh with the forged file as `--progress`: not read, "to run 1", exit 1 |
| S1: 8 forged records (closed, empty and "irrelevant" leaves), grid 2/2 | **exit 0 VERIFIED** | accepted 8, to run 0, **exit 4** |
| S2: 156 genuine N2 records (0..155, `--procs 1`) + the genuine FAIL record + 708 forged records | **exit 0 VERIFIED (false N2)** | FAIL line rejected (extra key `fail`), accepted 864, **exit 4**. Forging only task 156: task 157 recomputed and fails, exit 1 |
| S3: all 864 genuine 147/32 records, cert hash patched to N2 | **exit 0 VERIFIED (false N2)** | accepted 864, **exit 4**. Unpatched: 864 signature mismatches, recomputed, exit 1. Patched to legacy (Lint differs): 864 `vol_top` rejections, full recompute, exit 4 |
| S4: duplicates. (a) genuine + forged for id 100; (b) genuine + copy of id 5; (c) forged "empty" record before the genuine hardest task 479 | – | each: both copies discarded, 863 accepted, 1 recomputed, exit 4. Counts equal to fresh (738338 nodes, …) |
| S5: genuine records minus id 7, plus ids 864, 865, 2^70, −1, 7.0, "7", true, null, [7] | – | 9 rejected ("rec.id is not an integer task id"), task 7 recomputed, exit 4, counts equal to fresh |
| S6: genuine partial cache (200 records) of the valid legacy certificate, and vice versa | – | legacy records on 147/32: 200 mismatches (exit 3 with `--max-tasks 2`). 147/32 records on legacy: 200 mismatches, full recompute, exit 4, counts equal to legacy fresh. Legacy partial re-hashed to FL: 200 accepted, which hides FL's first failing task 186, but recomputed task 204 fails: exit 1. Full legacy cache re-hashed to FL: **exit 4 (CONDITIONAL on a false certificate)** |
| S6h: full legacy cache re-hashed to FL | **exit 0 VERIFIED (false FL)** | (see above: exit 4) |
| S7: option attacks | – | `--progress` = certificate, fresh: VERIFIED for the original bytes (JSON `cert_sha256` equals the pre-run hash `d78fbf21…`), but the file on disk becomes `63234a5c…` (F2). Same in resume mode: 437 lines unparseable, exit 4. Directory as progress: exit 2 in both modes. `--json` = `--progress` in resume: exit 4. `--res`, `--prog --resu`: exit 4. `--help`: exit 0, no `VERIFIED:` line, but the substring appears (F4). Unwritable `--json`: `VERIFIED:` printed, then exit 1 (F3) |

**Extra probe:** a cache line nested 2990–2997 levels deep is rejected cleanly ("signature mismatch" or "unparseable JSON"). There is no crash.

**The consistency checks are not evidence.** S3a and S6g show genuine records from another certificate yielding CONDITIONAL on false certificates, which matches the producer's own statement. The CONDITIONAL output must never be cited as evidence.

## 3. Kernel identity and fresh negative controls

**`kernel_identity.py` (my own implementation) reports KERNEL IDENTICAL:**
- **(A)** 27 top-level v1 statements (all except the docstring and `main`) are AST-identical in v2, in the same order.
- **(B)** No kernel-relevant name is bound by new code. This covers tuple, augmented and annotated assignment targets, imports and aliases, star imports, and `global` statements. No new code touches `W`, and no module name shadows a builtin.
- **(C)** After importing both files, the 10 kernel functions have equal code objects, compared recursively without line numbers. Their defaults and every global they reference are equal.
- No `assert` appears in either file.

**Sensitivity of my check:** it rejects K1–K7 (comparison change in `run_task`, `EXX=31`, `abs` shadow, `global W`, a write to `W[...]` in `main`, a star import, `r_floor.__code__` swap). It accepts K8, which only deletes the resume guard in `main`.

**F1: the producer's `ast_identity_v2.py` misses four mutants** (`runs/producer_ast_blindspots.json`). It reports "KERNEL IDENTICAL (only main changed)", exit 0, for:
- P1: `EXX, _z = 31, 0`
- P2: `EXX += 1`
- P3: `global EXX; EXX = 31` in `main`
- P4: `r_floor.__code__ = …`

My tool rejects all four. On the unmutated v2 both tools accept. The cause is that `top_level()` names a statement by `ast.unparse` of its targets and ignores `global` and attribute targets. This does not affect the actual bytes. Repair or replace the script before relying on it as a mutation-sensitive check; `check_manifest_wp2_v2.py --check` includes it.

**Fresh negative controls, v1 vs v2** (`--procs 1`, deterministic; S8):
- N1–N4 and E: identical exit 1 and summaries. N1–N4 each end with 156 tasks done; nodes 237, 237, 270, 273.
- D1, D2, D3e: exit 1. D3a–d: exit 2. C1: exit 3 (100 tasks). C3: exit 1 (7 tasks). C4 (empty task list through an import harness): exit 1 on both.
- C2a–h: exit 2 with the same argparse error line.
- Legacy 4.5625 fresh: VERIFIED on both, with identical counts: 79464 nodes, 39759 closed, 405 empty, depth 25, min excess 71.

## 4. Fresh positive replay (147/32)

`wp_adv_check_v2.py research/master/wp-review-20260923/inputs/WP_L1176_256.txt --procs 3` (cert `b91dc884…`):
- VERIFIED exit 0, mode fresh, `unconditional:true`, 864 fresh and 0 cached, 178.8 s.
- 738338 nodes, 369148 closed, 453 empty, 0 irrelevant, max depth 34, min excess 996.
- Every field equals the producer's `runs_v2/positive_147_32_v2.json` and the master's `master_independent_replay.json`.

## 5. Manifest, line endings, pinned bytes (`manifest_audit.py`: MANIFEST OK)

- All 71 entries (44 pinned, 20 new, 7 external): the manifest hash equals the sha256 of the **raw** bytes, and every file is LF-only.
- The 44 pinned files equal the git blobs at HEAD and `106a8fa`; 47 files also exist at `f46032f` and are equal there.
- The set of git-tracked files in the directory equals the pinned set. No new file is tracked.
- On disk, the only files not listed are the five gitignored `runs/*.log` files (confirmed by `git check-ignore`). There are no `.pyc` files.
- The producer's `check_manifest_wp2_v2.py --check` passes. Its `test_wp2_resume.py --fast` passes 44/44 (output written to my directory).

## 6. Remaining gap and recommendations

1. **F1:** extend or replace `ast_identity_v2.py` with a binding check and a runtime code-object check, and add P1–P4 as mutants.
2. **F2:** optionally refuse a `--progress` path that is the same file as the certificate, the `--json` output or the checker itself.
3. **F3:** have `finish()` print the verdict line only after the JSON is written, or report the real exit code.
4. **F4:** consumers must require exit 0, a line starting `VERIFIED:`, and JSON `{verdict: "VERIFIED", mode: "fresh", unconditional: true, resumed: 0}`. Exit 4 is never success.
5. **v1 `--resume` stays unsound**, now also shown on genuine-data mixes (S2c, S3b, S6h). Cite v1 for fresh runs only.
6. **Trust base, unchanged from v1:** the interpreter, `multiprocessing`, and the Windows spawn workers re-importing the checker from disk after hashing (a TOCTOU window) and via `sys.path[0]`. Run the checker from an immutable checkout.

**Verdict: SOUND** for `wp_adv_check_v2.py` (`7d59987e…`). No counterexample to "VERIFIED/exit 0 only with every top task computed by `run_task` in this invocation" was found, either statically or in the 22 resume attacks. Findings F1–F4 are non-blocking and concern evidence tooling, hygiene and consumers.

**Files** (all in `C:\Users\Lucas\Documents\Programmieren\17squares-team-b\teams\team-b\runs\20260923-02\wp2-audit\`):
- `audit_wp2.py`, `kernel_identity.py`, `kernel_identity_mutants.py`, `producer_ast_blindspots.py`, `manifest_audit.py`, `checkpoint.json` (status complete)
- `runs\audit_wp2.json`, `runs\audit_wp2.stdout.txt`
- `runs\pos147_v2_fresh.json`, `runs\pos147_v2_fresh.stdout.txt`, `runs\pos147_progress.jsonl`
- `runs\kernel_identity.json`, `runs\kernel_identity_mutants.json`, `runs\producer_ast_blindspots.json`, `runs\manifest_audit.json`, `runs\producer_test_wp2_resume_fast.json`
- `runs\FL_legacy_heaviest_orbit_halved.txt`
