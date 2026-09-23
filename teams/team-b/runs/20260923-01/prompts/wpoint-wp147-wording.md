# Worker prompt: wpoint — WP147 wording repairs RW-1..RW-5 and optional liveness fix L1

Continued producer (run 20260922-01 directory). Launched by the Team B spawner on
2026-09-23 after Team A resolved WP-1 against the pinned commit `65d74da`
(Team A `8970130`, `runs/20260923-03/wp1-repaired-check/` and
`resolve/wp1-repaired-check-f0/`). To resume after an interruption, relaunch
with this text plus the RESUME NOTE.

---

You are Team B research worker `wpoint`, the producer of WP147 (s_17 >= 147/32). Your ONLY writable directory: C:\Users\Lucas\Documents\Programmieren\17squares-team-b\teams\team-b\runs\20260922-01\wpoint\ . Read teams/team-b/runs/20260923-01/WORKER_RULES.md first (no web, no git mutations, stdlib Python, line-ending rule, checkpoint.json). Report-style .md writes may be blocked: put the report text in your final reply.

Context: Team A's cross-audit of WP147 is complete and positive (analytic audit, independent replay, kernel audit, WP-1 resolved against `65d74da`: all nine false-acceptance cases rejected, acceptance path proved). Read Team A's resolution read-only: `git show origin/codex/team-a:teams/team-a/runs/20260923-03/resolve/wp1-repaired-check-f0/RESOLUTION.md` and `.../wording_repair.tex`, `.../REPORT.txt` (list files with `git ls-tree --name-only origin/codex/team-a teams/team-a/runs/20260923-03/resolve/wp1-repaired-check-f0/`; fetch is done by the spawner — do not run git fetch or any git mutation).

PINNING RULE: the files pinned in MANIFEST_WP147.json at commit `65d74da` (including WP147_PROOF.tex and wp_verify_v2.py) must stay BYTE-IDENTICAL. Write all changes as NEW versioned files.

Tasks (bounded; cosmetic/liveness only; no mathematical change):
1. Create `WP147_PROOF_v2.tex` = WP147_PROOF.tex with Team A's wording repairs applied: RW-1 ("total < nsq*W0 (default 17)" instead of "total < 17 W0" in the acceptance description), RW-2 (what interrupts/worker deaths can and cannot cause, per Team A's sharpened text), RW-3 (not every non-VERIFIED outcome prints NOT VERIFIED or exits nonzero: -h, huge tokens, non-termination — none prints VERIFIED), RW-4 (qualify the liveness bullet: a run can hang after a worker dies because workers ignore SIGTERM; it never falsely accepts), optional RW-5 (inline v2 sha256, Python 3.12.10, orbit structure 227x8 + 8x4, recomputed exactly). State at the top that v2 changes wording only and that theorem, lemmas and the pinned premise are unchanged. Compile it (build in %TEMP%).
2. OPTIONAL liveness fix L1, as a SEPARATE new file `wp_verify_v2_1.py` (never overwrite v2): workers ignore only SIGINT/SIGBREAK (not SIGTERM), plus a pool shutdown/timeout guard so a dead worker cannot hang the run; keep the kernel byte-for-byte identical in logic; add a regression test that kills a worker mid-run and asserts termination with NOT VERIFIED within a bounded time, and re-run the positive 147/32 certificate with v2_1 (must reproduce 2048/2048, 749,512 nodes). Mark clearly that v2_1 is NOT part of the pinned WP147 evidence unless separately reviewed.
3. Write `MANIFEST_WP147_v2.json` listing the new files with sha256 (LF bytes) and referencing the pinned manifest for everything else; update checkpoint.json.
Final reply (under ~500 words + report text): changed/new files with sha256, the exact text changes (RW-1..RW-5 mapping to line numbers), replay commands and results.

## RESUME NOTE (append when relaunching)

You are resuming: read checkpoint.json first; never modify the pinned files.
