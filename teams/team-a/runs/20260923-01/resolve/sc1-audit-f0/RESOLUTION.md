<!-- Materialized by the Team A spawner from this worker's structured final output (workflow run wf_6460ae73-908). The harness refused some workers' own report-file writes; the text below is the worker's, verbatim. -->

# Objection resolution — sc1-audit finding 0

- resolution: **repair**
- severity_if_defect: cosmetic
- files: /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/resolve/sc1-audit-f0/REPORT.txt, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/resolve/sc1-audit-f0/check_evidence.py, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/resolve/sc1-audit-f0/check_evidence.json, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/resolve/sc1-audit-f0/check_evidence.out, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/resolve/sc1-audit-f0/record_manifest.json, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/resolve/sc1-audit-f0/repro_subset.py, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/resolve/sc1-audit-f0/copy_sc1audit/sc1_exact.py, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/resolve/sc1-audit-f0/copy_sc1audit/leaf_replay.py, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/resolve/sc1-audit-f0/repro_out/replay_own_k0r0.json, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/resolve/sc1-audit-f0/repro_out/replay_own_k0r1.json, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/resolve/sc1-audit-f0/repro_out/replay_own_k1r1.json, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/resolve/sc1-audit-f0/repro_out/replay_prod_k1r1.json, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/resolve/sc1-audit-f0/repro_own_0_0.log, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/resolve/sc1-audit-f0/repro_own_0_1.log, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/resolve/sc1-audit-f0/repro_own_1_1.log, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/resolve/sc1-audit-f0/repro_own_1_1_rerun.log, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/resolve/sc1-audit-f0/repro_prod_1_1.log

## Derivation

RESOLVER sc1-audit-f0. Item: "Evidence integrity: replay logs of the producer and the old auditor" (SC1, auditor verdict REPAIRABLE). Resolution: REPAIR. The fix is supplied below and shown to be sufficient; all checks are exact (COMPUTED_RIGOROUS). The archive is family-B r3, whose only commit is c317736; it was read at HEAD 479b329. No geometric statement of SC1 changes. SC1's dependencies are unchanged: TKPG and TA1 (inherited-audited). RP3, RP4, MP6, MP7, STRUCT and RP4O1 are not used.

1. THE DISPUTED STEP. SC1 rests on the lemmas of SAME_CELL.tex and on two finite exact facts about cert_k{k}r{r}.jsonl. The coordinates are u_i = tan(theta_i/2) over D_u = [-UMAX,UMAX]^2, with UMAX = 41422/100000.
(T) In each file, the closed leaf boxes cover D_u and have pairwise disjoint interiors.
(V) Every leaf passes an exact exclusion test: SAT separation on the whole box if its status is OK, or f_max1 + f_max2 <= D if its status is F<=D.
The only records of a replay of (V) were the producer's replay_*.log files and the old auditor's myreplay_A/B/C.log. Master's committed update_certificate.json checked (T) and the counts, and states that it did NOT repeat the per-leaf replay.
Verified facts (check_evidence.py A-C): SHA256SUMS has 34 entries, of which 25 are present and match, none mismatch, and 9 are absent. The absent ones are exactly driver_all.log and the 8 replay_*.log files. git log --all shows that none of these, and no log of the old auditor, was ever committed. The logs the old auditor cites (myreplay_A/B/C, attack_*, attack2_*, replay_master) are also absent. The finding is factually correct.

2. VALIDITY AS WRITTEN. No step of SC1 takes a log as a premise. (T) and (V) are exact statements about the certificate bytes, and their truth does not depend on any transcript. The certificate and checkers are present and hash-verified, so SC1 is neither refuted nor stripped of its proof objects. However, the recorded claim of an "independent geometry replay" rested on files that never survived. Before sc1-audit, no surviving record showed that (V) had been replayed.
The auditor's proposed repair is also incomplete as stated:
(i) the sc1-audit record is uncommitted; only sc1-audit/BRIEF.md is tracked at HEAD;
(ii) its per-cell JSONs record neither the certificate hash nor the verifier hash;
(iii) its aggregates cover (V) only, while the missing logs also asserted (T).
So the answer is repair, not proof-step-valid.

3. REPAIR.
R1, binding. record_manifest.json pins sha256 for all 72 files of sc1-audit/ (out, logs and sources) and for 18 inputs: the 16 certificate files, SHA256SUMS.txt and update_certificate.json. The replay read the certificates by path. The archive is unchanged from c317736 to HEAD and in the worktree (both git diffs are empty). All 16 hashes equal both SHA256SUMS and master's pins, so the replayed bytes are the pinned bytes.
R2, completeness. I recomputed the record against the pinned files, in both own and prod modes. Results:
- 16/16 cells; done = total = leaf count in every file, 16120 in total.
- F<=D confirmed: 2784. OK certified: 13336. Both equal the certificate's status counts. 0 leaves refined, 0 failures.
- Each min-margin leaf exists at its recorded index with status OK.
- The exact minimum margins are positive: own 0.0047427..., which is >= 47/10000, and prod 1.33e-5.
- The aggregate JSONs equal my recomputation, and all 16 log lines per mode agree with the JSONs.
R3, reproducibility. This is information only: it re-runs the same kernel and is not an independent analytic audit. I made a byte-identical copy of sc1_exact.py and leaf_replay.py and re-ran it from empty outputs on cells (0,0), (0,1) and (1,1) in own mode, and on (1,1) in prod mode. Every field except wall-clock seconds reproduced, including the exact rational minimum margins. Cell (0,1) holds the global minimum.
R4, own tiling check with the slab-chain method. For each file:
- every box lies in D_u with a < b and c < d;
- the u1-endpoints X include -UMAX and UMAX;
- for each open slab (X_i, X_{i+1}), the sorted u2-intervals of the leaves spanning it chain from -UMAX to UMAX with d_j = c_{j+1};
- the area identity holds.
Proof that this gives (T):
- Cover. A point whose x lies in an open slab lies in a spanning leaf. A point whose x is a slab endpoint is a limit of covered points, and since there are finitely many closed leaves, one of them contains it.
- Disjoint interiors. Suppose two leaves have overlapping interiors. Their common open box meets some open slab S. Both leaves span S, because their endpoints lie in X, and their open u2-intervals overlap. That contradicts the chain.
- Orientations. 2UMAX/(1 - UMAX^2) > 1, so theta(UMAX) > pi/4, which covers all orientations mod pi/2.
The check passes in 16/16 files. The slab counts are 90, 114 and 14, equal to the strip counts of master and the old auditor.
R5, the lost material is not load-bearing. driver_all.log only records how the certificate was generated, and a certificate is checked, not trusted. The attack logs were float discovery. The 6 present files not listed in SHA256SUMS are not imported by checker.py or exact_core.py (checked with ast).

4. SUFFICIENCY. R1 and R2 give a surviving record of (V) on all 16120 pinned leaves with 0 failures. R3 shows that this record can be regenerated from pinned code and inputs, which is the job a log was meant to do. R4 re-establishes (T) with independent code. Together these replace every load-bearing assertion of the lost logs. The gap closes when the spawner commits sc1-audit/ and this directory.
Proposed evidence wording: "per-leaf exact replay record sc1-audit/out/ (16120/16120, 0 failures), pinned by resolve/sc1-audit-f0/record_manifest.json. The 9 family-B log entries in SHA256SUMS were never committed and cannot be verified."

5. REMAINING GAP. This repair restores the RECORD of (T) and (V). It does not show that the enclosures in sc1_exact.leaf_test are valid; that belongs to sc1-audit items 2-3 and to the adversary of TEAM-A-R02-SC1U. SC1 remains conditional on TKPG and TA1. This resolution claims no exclusion, so it cannot exclude E1 or any witness.
Replay, from the resolve/sc1-audit-f0 directory:
- python3 -B check_evidence.py should end with "EVIDENCE CHECK: PASS".
- python3 -B repro_subset.py own 0 0 0 1 1 1 should print "REPRODUCED" for each cell.
- python3 -B repro_subset.py prod 1 1 should print "REPRODUCED".
