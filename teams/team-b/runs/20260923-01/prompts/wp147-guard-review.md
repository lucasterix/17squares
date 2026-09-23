# Worker prompt: wp147-guard-review — non-author review of the WP-1 repair

Launched by the Team B spawner on 2026-09-23 for run 20260923-01, AFTER the
producer `wpoint` delivered its WP-1 repair. To resume after an interruption,
relaunch with this text plus the RESUME NOTE.

---

You are Team B adversarial worker `wp147-guard-review`. You did NOT author the verifier or its repair. Your ONLY writable directory: C:\Users\Lucas\Documents\Programmieren\17squares-team-b\teams\team-b\runs\20260923-01\wp147-guard-review\ . Read teams/team-b/runs/20260923-01/WORKER_RULES.md first and follow it. Write AUDIT.md if allowed; otherwise put the full audit text in your final reply.

## Object

The producer's repaired verifier and regression controls in teams/team-b/runs/20260922-01/wpoint/ (see its checkpoint.json, the repaired verifier file(s), tests/, the positive re-run log for certs/WP_L1176_256.txt, the completed WP_THEOREM.tex and claim.json). The objection being repaired is WP-1 (research/master/wp-review-20260923/REPORT.md, cli_objection.json): malformed options (--grid 0, --grid -1, --tgrid 0, --maxfail 0) made the frozen verifier print VERIFIED for the empty certificate "1 10 1 0".

## Tasks

1. Read the repaired code line by line: are ALL option values validated (grid, tgrid, maxfail, procs, any other numeric option), are the certificate's defining integers validated, is every top-level task counted and required to complete, can any exception, worker crash, KeyboardInterrupt, timeout, give-up or early exit still lead to VERIFIED or exit code 0? Try to break it: construct inputs/options (exact files) that yield a false acceptance; run them.
2. Run the regression controls yourself and add your own adversarial controls (e.g. a truncated certificate file, duplicate points, a point outside the container, a certificate that is not D4-invariant, total >= 17 W0, a certificate that is correct except one weight lowered by 1, a forced crash of one worker process). Each must be rejected for the right reason.
3. Re-run the positive 147/32 certificate with the repaired verifier (check the certificate's sha256 equals research/master/wp-review-20260923/PROVENANCE.json's b91dc884...588f) and confirm the recorded numbers (completed tasks = all top boxes, 0 failures).
4. Read the completed WP_THEOREM.tex: does it include all its input files, avoid any assumed method ceiling, and state the termination/accounting guarantees the code now enforces?
Verdicts: WP-1 repair SOUND / SOUND-WITH-REPAIR / FALSE (exact false acceptance); proof completeness COMPLETE / INCOMPLETE (list). Final reply under ~500 words plus full audit text.

## RESUME NOTE (append when relaunching)

You are resuming: read checkpoint.json and your files first, continue from next_steps.
