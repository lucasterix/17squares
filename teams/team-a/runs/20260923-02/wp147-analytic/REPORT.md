# wp147-analytic: cross-team ANALYTIC audit of WP147 (s_17 >= 147/32)

- Claim ID / approach family: WP147 (Team B, weighted unavoidable points); queue A-20260923-005 (rev 1), items 1-5 and 7 of AUDIT_PROMPT.
- Producer and immutable base commit: Team B WIP 58f2fd1 (worker wpoint); frozen copies at master 04b96a7 research/master/wp-review-20260923/ (sha256 pinned in PROVENANCE.json).
- Status: IN PROGRESS (report skeleton; updated after each result).

## Verdicts (pending)

### Interim results (checkpoint 1)

- Inputs pinned: frozen files at 04b96a7 hash-identical to Team B 58f2fd1 blobs (wp_verify.py 30cd14c9..., WP_THEOREM.tex 2c37e05a..., WP_L1176_256.txt b91dc884...).
- derive_exact.py: all exact derivation checks pass (membership expansions, maximising corners, corner substitution, r' identity, D4 conjugation for all 8 signed permutations, certificate integer facts, counter identity R-Rem=2048 for the recorded run).
- frozen_diff_test.py (information only, producer executed as object under attack): 9,289 box/point cases, 0 soundness violations, 0 exactness deviations.
- wp1_cli_matrix.py (information only): frozen producer falsely accepts exactly for grid<=0, tgrid<=0, maxfail<=0 (7 rows incl. 3 new variants tgrid -1, maxfail -1, maxfail 0 on a non-empty false certificate); all other malformed calls REJECT or CRASH without VERIFIED.
