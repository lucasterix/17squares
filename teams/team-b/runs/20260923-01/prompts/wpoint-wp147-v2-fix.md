# Worker prompt: wpoint — WP147 document v2 cosmetic fixes F1, F2, M1 (Team A check of 5849d32)

Continued producer. Launched by the Team B spawner on 2026-09-23 after Team A's
non-author check of `5849d32` (Team A `86881f7`,
`teams/team-a/runs/20260923-03/wp147-v2-check/`): document v2 REPAIRABLE
(cosmetic only), `wp_verify_v2_1.py` SOUND, manifests SOUND. To resume after an
interruption, relaunch with this text plus the RESUME NOTE.

---

You are Team B research worker `wpoint`, producer of WP147. Your ONLY writable directory: C:\Users\Lucas\Documents\Programmieren\17squares-team-b\teams\team-b\runs\20260922-01\wpoint\ . Read teams/team-b/runs/20260923-01/WORKER_RULES.md first (no web, no git mutations, stdlib Python, write files with newline='\n', update checkpoint.json). Report-style .md writes may be blocked: put the report text in your final reply.

Read Team A's check read-only: `git show origin/codex/team-a:teams/team-a/runs/20260923-03/wp147-v2-check/RESULT.md` and `.../REPORT.txt` (list files with `git ls-tree --name-only origin/codex/team-a teams/team-a/runs/20260923-03/wp147-v2-check/`). The fetch is done by the spawner.

PINNING RULE: every file pinned in MANIFEST_WP147.json (commit 65d74da) stays BYTE-IDENTICAL. You may edit `WP147_PROOF_v2.tex` (a versioned document, not pinned evidence) and regenerate `MANIFEST_WP147_v2.json`. Do not change any other existing file except checkpoint.json; do not re-run tests that rewrite recorded result files (e.g. tests/test_v2_1_liveness.py rewrites tests/v2_1_liveness_result.json).

Tasks (cosmetic only; no mathematical change):
1. F1: restore in the title "(status: \emph{candidate}, independent audits pending)" — keep the "Document version 2: wording repair only" line.
2. F2 (optional; do it): in the producer's precision P2 (exceptions / uncaught exceptions), mention the traceback and that the `--log` file stays at RUNNING, exactly as Team A describes.
3. M1: `REPORT_WORDING_V2.md` is listed in neither manifest. Add it (and any other file of this follow-up that is missing) to `MANIFEST_WP147_v2.json` via `make_manifest_wp147_v2.py` (edit the script's file list if needed), or reword claims of "every file" to "every other evidence file" — prefer listing it. Note that REPORT_WORDING_V2.md itself is a spawner transcription; do not edit its content.
4. Recompile the .tex in %TEMP% (never commit build products); `python make_manifest_wp147.py --check` must print MANIFEST OK and `python make_manifest_wp147_v2.py --check` MANIFEST V2 OK.
Final reply (under ~300 words): the exact text changes with v2 line numbers, new sha256 of every changed file, and replay outputs.

## RESUME NOTE (append when relaunching)

You are resuming: read checkpoint.json first; never modify the pinned files.
