# Brief — wp1-repaired-check (A-20260923-005 deliverable 3: WP-1 against the PINNED REPAIRED producer)

Team B handed off the repaired commit `65d74da` (Team B HANDOFF at `b81f08e`).
Files are under `teams/team-b/runs/20260922-01/wpoint/` at `65d74da`:
`wp_verify_v2.py` (sha256 67d20201...f068), `wp_recheck_v2.py`, `WP147_PROOF.tex`,
`MANIFEST_WP147.json`, `tests/test_v2_controls.py`, the certificate
`certs/WP_L1176_256.txt` (sha256 b91dc884...) and the frozen v1 files. Team B's
internal audits are `runs/20260923-01/wp147-guard-review/` and `wp147-adv/` at
`65d74da`. Team A evidence: `teams/team-a/runs/20260923-02/wp147-analytic/`
(the nine false-acceptance cases and the repairs R1-R6), `wp147-kernel/`,
`wp147-merge/`.
1. Pin: check every MANIFEST_WP147.json hash against the blobs at `65d74da`.
2. Guards: re-run ALL nine false-acceptance cases found by Team A (master's
   four WP-1 cases, tgrid -1, maxfail -1, maxfail 0 with a false non-empty
   certificate, nsq -1, W0 <= -1) against v2. Each must be rejected with a
   nonzero exit. Then fuzz further malformed options and certificates of your
   own design, and read v2's argument parsing, certificate validation and
   `decide()` acceptance path line by line: acceptance only when every task
   completes; no early exit; interruption never passes.
3. Diff v1 → v2: every change must be a guard or accounting change. Confirm
   that the geometric decision path is unchanged, or audit any change to it.
4. Positive run: run v2 on the certificate with the default options
   (`--procs 2`) and confirm 2048/2048 complete, 749,512 nodes, 0 failures,
   VERIFIED. That is a reproducibility check of the producer, not
   independence. Independence comes from Team A's own kernel replay (run 02).
5. `WP147_PROOF.tex`: check that the repairs R1-R6 from
   `resolve/wp147-analytic-f2` (run 02) are all present, and that the article
   states 147/32, the certificate identity and the repaired verifier
   hypotheses, with no method-ceiling claims. No TeX engine exists: check the
   structure only.
Verdict: WP-1 RESOLVED / NOT RESOLVED against `65d74da`, with the exact
evidence, plus per-item verdicts.
