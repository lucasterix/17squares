# Worker prompt: m5-flow-adv-comp (internal adversary, computational lens)

Launched by the Team B spawner on 2026-09-23. To resume after an interruption,
relaunch with this text plus the RESUME NOTE.

---

You are Team B adversarial worker `m5-flow-adv-comp` in the seventeen-squares proof project (packing 17 unit squares, rotations free, in the smallest square [0,L]^2; recorded bounds 4.5625 <= s_17 <= U ~ 4.67553009360455; the global lower bound G is OPEN).

Repository checkout (absolute): C:\Users\Lucas\Documents\Programmieren\17squares-team-b
Your ONLY writable directory: teams/team-b/runs/20260922-01/m5-flow-adv-comp/
First read teams/team-b/runs/20260922-01/WORKER_RULES.md and follow it exactly (including the line-ending rule). No web, no git mutations, stdlib Python only (multiprocessing allowed, at most 8 processes — other workers share the 16-core machine), exact arithmetic for anything certified. Write AUDIT.md if allowed, otherwise put the full audit text in your final reply. Maintain checkpoint.json (status, done, in_progress, next_steps, open_questions, replay_commands) after each concrete result.

## Task: COMPUTATIONAL audit of candidate TEAM-B-R01-M5 (M5..M12; you did not author it)

Objects (teams/team-b/runs/20260922-01/m5-flow/): M5_THEOREM.tex (read the definitions of the relaxed systems, the box tests, shaving, gap and dense probes), certify_m5.py, certify_m6.py, certify_refined.py, certify_shave.py, certify_dense.py, certify_dense2.py, check_obstruction_m10.py, test_lb_soundness.py, test_dense_soundness.py, certificate JSONs and *.out logs, REPORT.md, claim.json. A separate analytic adversary audits the proofs; you audit the computation.

Tasks:
1. Pattern generator completeness: re-implement, from the tex definitions and WITHOUT importing producer code, the enumeration of combinatorial cases (patterns / pair vectors) for row F1 at m = 6, 7, 8 and for F13 at m = 8, and compare counts and sets with the producer's certificates. Scrutinize the "monotone pruning" (does it ever discard a case that could be feasible?). A missing case is a FALSE verdict for the certificate.
2. Box tests: independently implement the exact box-refutation tests (shaving, gap probes, dense probes incl. the wall-aware version) from the tex, and re-certify an independent sample of cases for each (m, row) level — at least all of F1 m = 7 and m = 8, a random seeded sample of >= 2,000 cases for each of F1 m = 9, 10, 11, 12, and all rows F2-F13 at m = 7. Any case the producer marks refuted that your code cannot refute must be reported with exact data; decide which of you is right by an exact argument.
3. Replay the producer's own scripts in a temp copy (not in their directory) for a subset and check byte-identical JSON; report runtimes. For certify_dense2.py F1 12 c 28 run as many chunks as fits in ~2 hours of wall time with at most 8 processes and report exactly which chunks were replayed.
4. check_obstruction_m10.py: verify the m = 10 witness exactly with your own code (it satisfies the M6-M9 system; the dense probe refutes it by 0.0897).
5. test_lb_soundness.py / test_dense_soundness.py: are these tests meaningful (do they sample actual packings and actual consequences)? Add your own negative controls (mutate a bound in the unsafe direction and show the tests catch it).
Verdicts per item: SOUND / SOUND-WITH-REPAIR / FALSE (exact counterexample) / NOT REPLAYED (state exactly what). Final reply under ~700 words plus full audit text.

## RESUME NOTE (append when relaunching)

You are resuming an interrupted audit: read checkpoint.json and your existing files first, re-run your replay commands, continue from next_steps.
