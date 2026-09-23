# Claim or experiment

- Claim ID / approach family: non-author audit of Team A's WP147 replay kernel (TEAM-A-R02-WPKERNEL) and its sharded replay/merge (TEAM-A-R02-WP147MERGE); queue A-20260923-005.
- Producer and immutable base commit: Team A workers wp147-kernel, wp147-shard-0..5, wp147-merge at commit 31385c8. Auditor: wp147-kernel-audit (authored none of them).
- Status: IN PROGRESS (interim checkpoint 1)

## Interim results (checkpoint 1)

- Hashes: wp_indep.py 10a51d84..., certificate b91dc884... equal PROVENANCE (04b96a7); working tree equals 31385c8 for all three object directories.
- audit_statement.py: 15/15 PASS (L'=147/32, W0, weights, D4 under all 8 generated symmetries, conjugation rule, grid tiling, 345 root-empty boxes = exact outside set).
- audit_membership.py: PASS. Part A 30,000 adversarial decisions: kernel sure set == own exact sure set (0 unsound, 0 missed; 2,066 interior-only violations correctly rejected; 21,663 not-sure decisions each certified by an exact violating placement). Part B: kernel scan checked at 8,766 nodes of 15 real tasks (incl. 1366) against the own method: 0 disagreements. Part C sampling: 12,544 exact placements, 0 failures.
- audit_replay.py: 6 ranges replayed (incl. 1366, 1519, 1902, 1662): per-task lists identical to shards and author run.
- audit_traversal.py: own independent traversal (own clip, own sure test, no kernel code) reproduces tasks 0, 1206, 2479, 1366 exactly (1366: 24,501 nodes, slack 166).
- Running: own full replay of all 3200 tasks with own code.
