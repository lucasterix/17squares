# Brief — wp147-v2-check (non-author check of Team B's WP147 document v2 and liveness fix)

Team B immutable commit `5849d32` (`codex/team-b`), under
`teams/team-b/runs/20260922-01/wpoint/`: `WP147_PROOF_v2.tex` (sha256 03de5608...1bcb),
`REPORT_WORDING_V2.md`, `MANIFEST_WP147_v2.json`, `make_manifest_wp147_v2.py`,
`wp_verify_v2_1.py` (sha256 1d76cf4f...6f3d; optional liveness fix, NOT pinned
evidence) and `tests/test_v2_1_liveness.py`. Pinned v1 evidence is at `65d74da`
(WP147_PROOF.tex, wp_verify_v2.py 67d20201...f068). Team A's repairs RW-1..RW-5
are in `teams/team-a/runs/20260923-03/resolve/wp1-repaired-check-f0/` (at
`8970130`); the L1 finding is in `wp1-repaired-check/`. You authored none of
this.
1. Diff `WP147_PROOF.tex` (at 65d74da) against `WP147_PROOF_v2.tex` (at 5849d32).
   Every change must map to RW-1..RW-5 or to one of the producer's two stated
   precisions (the rational give-up width; exceptions after the VERIFIED
   line). Check that each precision is TRUE against the code. No change to
   the theorem, lemmas, proofs, certificate identity or the pinned premise.
   Check the LaTeX structurally with your own script (there is no TeX
   engine here).
2. Diff `wp_verify_v2.py` against `wp_verify_v2_1.py`. The changes must affect
   only liveness (signal handling, pool termination, timeouts). The
   acceptance condition (VERIFIED with exit 0 only when all top tasks are
   complete) must be unchanged. Re-run the nine false-acceptance cases from
   `wp1-repaired-check` against v2_1 (all must be rejected), and one
   worker-kill scenario, which must now terminate with a nonzero exit and
   never print VERIFIED. Use `--procs 2` at most.
3. Check that `MANIFEST_WP147_v2.json` hashes match the blobs at `5849d32` and
   that the pinned files at `65d74da` are byte-unchanged.
Verdict per item: SOUND / REPAIRABLE (with an exact fix) / FAILED.
