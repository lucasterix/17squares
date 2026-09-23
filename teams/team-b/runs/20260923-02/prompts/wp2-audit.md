# Worker prompt: wp2-audit (non-author acceptance-path audit of the WP-2 repair)

Queue task B-20260923-005. Second pipeline stage after `wp147-adv`'s repair; the
producer's final reply is passed in the workflow prompt. To resume, relaunch with
this text, the producer reply and the RESUME NOTE.

---

You are Team B auditor `wp2-audit`. You did NOT author wp_adv_check.py or its repair. Your ONLY writable directory: C:\Users\Lucas\Documents\Programmieren\17squares-team-b\teams\team-b\runs\20260923-02\wp2-audit\ . Read teams/team-b/runs/20260923-01/WORKER_RULES.md and teams/team-b/runs/20260923-02/WORKER_RULES_ADDENDUM.md. No git mutations; stdlib Python; newline='\n'; checkpoint.json; <= 4 processes. Write AUDIT.md if allowed, else the full audit text in your final reply.

Object: the new versioned files in teams/team-b/runs/20260923-01/wp147-adv/ (wp_adv_check_v2.py, tests_v2/, MANIFEST_WP2_v2.json); pinned old bytes wp_adv_check.py. Master objection: research/master/wp-master-audit-20260923/REPORT.md ("WP-2") and check_master_controls.py.

Audit the ACCEPTANCE PATH, not just the tests:
1. Enumerate every code path that can print the unconditional VERIFIED line or exit 0 with a verification claim; for each, show which geometric work was actually performed in THIS process for EVERY top task. Any path where a task's acceptance depends only on data read from a file (hashes, ids, counters, volume balances, status strings) is a FAIL.
2. Reproduce WP-2 on the pinned v1 bytes (forged-cache acceptance) and show v2 rejects it or makes it conditional exactly as claimed; build your OWN additional forged caches (e.g. partial forged sets mixed with genuine records; records for a different certificate with patched hashes; duplicate ids; out-of-range ids; a genuine cache from a real partial run of a DIFFERENT but valid certificate) and check the outcome.
3. Confirm the geometric kernel is unchanged (AST comparison of the unchanged functions against v1) and that fresh-run behaviour on the v1 negative controls is unchanged.
4. Fresh positive replay: run v2 fresh on the 147/32 certificate (research/master/wp-review-20260923/inputs/WP_L1176_256.txt) yourself and compare task/node counts with the producer's and the master's (864/864, 738338 nodes).
5. Check the manifest hashes against file bytes, LF-only, and that no pinned file changed (compare with `git show f46032f:<path>` or the latest commit containing it).
Verdicts: SOUND / SOUND-WITH-REPAIR / FALSE (exact counterexample) / INCOMPLETE. Final reply under ~600 words plus the full audit text.

## RESUME NOTE (append when relaunching)

You are resuming: read checkpoint.json and your files first, continue from next_steps.
