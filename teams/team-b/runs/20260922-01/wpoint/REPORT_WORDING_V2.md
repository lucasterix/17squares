# REPORT — WP147 wording repair (document version 2) and optional liveness fix

Provenance: transcribed by the Team B spawner from the final reply of worker
`wpoint` (prompt `../../20260923-01/prompts/wpoint-wp147-wording.md`); report
`.md` writes are blocked for subagents. Follow-up to Team A's resolution
`resolve/wp1-repaired-check-f0` (branch `codex/team-a`, commit `8970130`).

- Claim: TEAM-B-R01-WP147 (s_17 >= 147/32) — UNCHANGED, status candidate;
  master review pending. 147/32 < U, so E1 is not excluded.
- Pinned evidence: `MANIFEST_WP147.json` at `65d74da` — every pinned file is
  byte-identical (`make_manifest_wp147.py --check` -> `MANIFEST OK`, spawner
  replay). Pinned premise: `wp_verify_v2.py` (sha256 `67d20201…f068`) prints
  VERIFIED, exit 0, on `certs/WP_L1176_256.txt` (sha256 `b91dc884…588f`).

## New files (sha256 of committed LF bytes; full list in `MANIFEST_WP147_v2.json`)

| File | sha256 | Role |
|---|---|---|
| `WP147_PROOF_v2.tex` | `03de5608…1bcb` | document version 2, wording only |
| `wp147_v2_facts.py` | `49f2825e…f413` | recomputes the RW-5 facts exactly (not used by the proof) |
| `wp_verify_v2_1.py` | `1d76cf4f…6f3d` | liveness fix L1; NOT pinned WP147 evidence, needs its own review |
| `tests/test_v2_1_liveness.py` | `b5106f2a…01d1` | 19 liveness tests |
| `tests/v2_1_liveness_output.txt` | `050e9383…0975` | producer's test run (Windows 11, Python 3.12.10) |
| `tests/v2_1_liveness_result.json` | `e00206a9…5010` | SPAWNER's replay (see note) |
| `certs/v2_1_replay_WP_L1176_256.json`, `.txt` | `dc8cc414…cb22`, `04a95b1a…6f4d` | producer's v2_1 positive replay |
| `make_manifest_wp147_v2.py` | `f9006da9…148d` | manifest writer / `--check` |

Note on `tests/v2_1_liveness_result.json`: the test rewrites this file on each
run (timings vary). The spawner's replay overwrote the producer's bytes
(`67f6fe0f…6d19`, 7085 bytes, not preserved), and the spawner regenerated
`MANIFEST_WP147_v2.json` with `make_manifest_wp147_v2.py` (only that entry
changed). The producer's own run is recorded in `tests/v2_1_liveness_output.txt`.

## Text changes (v1 line numbers at `65d74da` -> v2)

- Title (17 -> 17-18): "Document version 2: wording repair only".
- New paragraph "About this version" (v2 25-53): wording only; theorem, lemmas,
  proofs, certificate and pinned premise unchanged; every change listed.
- RW-1, RW-2, RW-3 (375-385 -> 409-434): "total < nsq·W0 (default 17)",
  "0 <= K <= 1024"; which interrupts/worker deaths cause a rejection and which
  cannot; -h, an uncaught exception before a verdict line, and non-termination
  print no verdict line, and none prints VERIFIED. Producer's two additions: the
  give-up width is a positive rational (`--minw 1/3` is accepted); an exception
  after the VERIFIED line (e.g. unwritable `--log`) only makes the exit code
  nonzero.
- RW-4 (455-456 -> 504-515): liveness caveat — on POSIX a v2 run can block in
  the pool shutdown after a worker dies (Team A, CPython 3.14.6, macOS); it never
  prints VERIFIED. The Windows statement (TerminateProcess) is the producer's
  statement; the pinned control record does not record the platform.
- RW-5 (68 -> 98-102): inline v2 sha256, Python 3.12.10, orbit structure
  227×8 + 8×4 (recomputed exactly; weight constant on orbits); a section label
  added at v1 123 -> v2 157.
- Abstract (33 -> 63): "Version 2 of the verifier".

Spawner inspection: `diff` of v1 (at `65d74da`) against v2 shows changes only
in these places; no theorem, lemma, proof or certificate statement changed.
Compiles with pdflatex (9 pages, producer; build products not committed).

## Liveness fix L1 (`wp_verify_v2_1.py`; not pinned evidence)

Workers ignore only SIGINT/SIGBREAK (SIGTERM reset to default); bounded pool
shutdown (immediate kill on the rejection path; 30 s grace after a complete
run, then kill; exit with the already-decided code if the pool thread does not
stop). Verdict logic untouched: the geometric kernel has the same AST in v1, v2
and v2_1; the other unchanged functions have identical source in v2 and v2_1.

## Replay (spawner, 2026-09-23, Windows 11, Python 3.12.10)

    python teams/team-b/runs/20260922-01/wpoint/wp147_v2_facts.py              # WP147 v2 FACTS OK
    python teams/team-b/runs/20260922-01/wpoint/make_manifest_wp147_v2.py --check   # MANIFEST V2 OK
    python teams/team-b/runs/20260922-01/wpoint/make_manifest_wp147.py --check      # MANIFEST OK
    python teams/team-b/runs/20260922-01/wpoint/wp_verify_v2_1.py teams/team-b/runs/20260922-01/wpoint/certs/WP_L1176_256.txt --procs 8
        # VERIFIED; all 2048 top-level tasks complete; 64 s
    python teams/team-b/runs/20260922-01/wpoint/tests/test_v2_1_liveness.py    # ALL LIVENESS TESTS OK (106 s)

## Open

- A POSIX run of liveness test T4 (workers ignoring SIGTERM) is still needed;
  the hang cannot be reproduced on this Windows host. On Windows the forced-kill
  path was exercised only in T5.
- `wp_verify_v2_1.py` needs its own review before it counts as evidence.
- WP147 awaits master review. Adversary attack-first: the RW-3 sentence on
  uncaught exceptions; whether killing workers on the rejection path can change
  the verdict (it should not: `decide()` uses only collected results).
