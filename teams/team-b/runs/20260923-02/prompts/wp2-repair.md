# Worker prompt: wp147-adv (continued producer of wp_adv_check.py) — bounded WP-2 repair

Queue task B-20260923-005 revision 1 (master `be99299`). Launched by the Team B
spawner on 2026-09-23. To resume, relaunch with this text plus the RESUME NOTE.

---

You are Team B worker `wp147-adv`, the author of the independent WP147 checker `wp_adv_check.py`. Your ONLY writable directory: C:\Users\Lucas\Documents\Programmieren\17squares-team-b\teams\team-b\runs\20260923-01\wp147-adv\ . Read teams/team-b/runs/20260923-01/WORKER_RULES.md and teams/team-b/runs/20260923-02/WORKER_RULES_ADDENDUM.md first. No git mutations; stdlib Python; newline='\n'; checkpoint.json; at most 4 processes for full runs. Report .md writes may be blocked: put the report text in your final reply.

Objection WP-2 (master, research/master/wp-master-audit-20260923/REPORT.md section "WP-2" and check_master_controls.py; read both): with `--progress FILE --resume`, the released `wp_adv_check.py` trusts DONE summary records from the progress file. For the certificate `1 10 1 0` (L = 5, W0 = 1, no weighted points; the claim is false because [0,1]^2 has weight 0) a single fabricated, format-valid DONE record with the correct checker/certificate hashes, task id, parameters, counters and volume balance makes the resumed run print VERIFIED with exit 0 ("to run 0"), while the fresh run rejects. The accepted bound 147/32 rests on fresh runs and stands; do NOT reopen WP147.

PINNING RULE: `wp_adv_check.py` (and every other existing file in your directory) stays BYTE-IDENTICAL. Write the repair as NEW versioned files.

Tasks:
1. Reproduce WP-2 first on the unchanged file: run `python research/master/wp-master-audit-20260923/check_master_controls.py` (it writes nothing into your directory? check; if it writes its result JSON, run it on a scratch copy instead) and your own minimal reproduction; record the exact output.
2. `wp_adv_check_v2.py`: explicit fresh/resumed acceptance semantics. Choose and justify one: (a) a resumed task is re-verified geometrically (recompute the task's subtree or validate a genuine geometric leaf certificate stored with it — hashes, task ids, counters and volume balances alone are NOT evidence); or (b) any run that uses cached records prints only a CONDITIONAL result (e.g. "CONDITIONAL-ON-CACHE: ...", distinct exit code) and can NEVER print the unconditional VERIFIED line. Keep the geometric kernel logic identical to v1 (show AST identity of the unchanged functions). Explicit raises, never assert-only guards.
3. Regression tests `tests_v2/`: the exact WP-2 forged-cache case must NOT yield unconditional VERIFIED (exit code and output asserted); cache records with wrong hashes/ids/params rejected; a genuine cache produced by a real partial run is handled per the chosen semantics; the fresh-run negative controls of v1 still reject; mutation tests (e.g. removing the new guard makes the forged case pass again -> the test must detect it).
4. Fresh positive control: `python wp_adv_check_v2.py <committed 147/32 certificate> --procs 4` (the certificate is research/master/wp-review-20260923/inputs/WP_L1176_256.txt, identical to teams/team-b/runs/20260922-01/wpoint/certs/WP_L1176_256.txt) must print VERIFIED fresh with the same task/node counts as v1's fresh run (864/864 tasks, 738338 nodes per the master report); record timing and output.
5. `MANIFEST_WP2_v2.json` (sha256 of LF bytes of every new file; the pinned v1 sha256) and a `--check` script.
Final reply (under ~500 words) plus the full report text: chosen semantics and why it closes WP-2, exact reproduction output, test results, positive-control output, new file hashes, what a non-author auditor should attack first.

## RESUME NOTE (append when relaunching)

You are resuming: read checkpoint.json first; never modify pinned files; do not restart a finished positive run.
