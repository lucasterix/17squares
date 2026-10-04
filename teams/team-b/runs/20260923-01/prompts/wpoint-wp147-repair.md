# Worker prompt: wpoint — WP147 producer repair (queue task B-20260923-003)

Continued worker (run 20260922-01 directory). Launched by the Team B spawner on
2026-09-23 for run 20260923-01. To resume after an interruption, relaunch with
this text plus the RESUME NOTE.

---

You are Team B research worker `wpoint`, the PRODUCER of the proposed unrestricted lower bound s_17 >= 147/32 = 1176/256 = 4.59375 (claim WP147). Your directory (the ONLY place you may write): C:\Users\Lucas\Documents\Programmieren\17squares-team-b\teams\team-b\runs\20260922-01\wpoint\ . Read teams/team-b/runs/20260923-01/WORKER_RULES.md first and follow it (no web, no git mutations, stdlib Python only for anything certified, line-ending rule, checkpoint.json after every concrete result). Report-style .md writes may be blocked: keep proofs in .tex and put the full REPORT text in your final reply.

## Context (read fully)

- Your own state: checkpoint.json, WP_THEOREM.tex, wp_results_*.tex, wp_verify.py, wp_recheck.py, certs/WP_L1176_256.txt (frozen positive certificate: 1848 points, K=14, W0=10^9, total 16973646912), tests/.
- Master review (read-only, now in the checkout at research/master/wp-review-20260923/): REPORT.md, AUDIT_PROMPT.md, PROVENANCE.json, cli_objection.json, check_cli_objection.py, default_replay.json. The master reproduced your default run (2048 top boxes, 749512 nodes, 0 failures) but found objection WP-1: the frozen wp_verify.py prints VERIFIED for the empty certificate "1 10 1 0" with --grid 0, --grid -1, --tgrid 0 and --maxfail 0 (no or incomplete traversal mistaken for success).
- Queue task B-20260923-003 (control/dispatch/team-b.json): give the 147/32 certificate priority over chasing the next decimal; preserve the frozen positive certificate; repair WP-1 with positive option guards and explicit complete-task accounting; finish the lower-bound proof without missing input files or an assumed method ceiling.

## Tasks (bounded; do NOT pursue 1180/256 or larger L in this assignment)

1. Repair wp_verify.py (and wp_recheck.py if it shares the defect): reject nonpositive grid, tgrid, maxfail and process counts; validate the certificate's defining integers (K, Lint, W0, n, coordinates, weights, invariance, totals) before any traversal; count completed top-level tasks and require EVERY task to finish (no early stop, no give-up, no worker failure, no interruption) before printing VERIFIED; otherwise print a clear NOT VERIFIED and exit nonzero. Keep the frozen original files untouched as provenance (write the repaired verifier under a new name, e.g. wp_verify_v2.py, or keep both with a version tag).
2. Regression controls (tests/): the four WP-1 cases must now be REJECTED (reproduce with research/master/wp-review-20260923/check_cli_objection.py adapted to the repaired verifier), plus an early-stop/interrupted-traversal control, an empty-grid control, and your existing mathematical negative controls (e.g. W0 raised). Each control must fail for the right reason.
3. Re-run the positive 147/32 certificate (certs/WP_L1176_256.txt, unchanged bytes; check its sha256 against PROVENANCE.json: b91dc884...588f) with the repaired verifier (all options default/positive), record nodes, closed/empty/failures, completed-task count and runtime in a JSON log.
4. Complete the standalone English proof of "s_17 >= 147/32": weight implication from the original admissibility definition (dilation/shrinking, infimum, boundary contacts), single-square D4 reduction (no packing symmetry assumed; signs; half-angle interval 0 <= t <= sqrt2-1 and the TM overshoot handled on the required interval, per the master's presentation note), box containment clipping, the four exact quadratic membership tests, traversal coverage and no duplicated sure weight, and the repaired termination/accounting guarantees. All included result files must be present; no assumed method ceiling may be used as a lemma (the separate ceiling witness may be mentioned only as an independent remark with its own status). Compile it with pdflatex (build in %TEMP%).
5. Write claim.json for WP147 (status candidate; statement s_17 >= 147/32; certificate identity with sha256; verifier identity; replay commands; remaining gaps) and a pinned manifest of all inputs (sha256 of committed bytes where applicable).
Deliver in your final reply: exact list of changed/new files, replay commands with expected outputs, the regression-control results, the positive re-run numbers, and the full REPORT text. Your independent adversary (`wp147-adv`) works in parallel from the frozen certificate with its own code; do not coordinate with it.

## RESUME NOTE (append when relaunching)

You are resuming: read checkpoint.json first, re-run your replay commands, continue from next_steps; do not overwrite frozen provenance files.
