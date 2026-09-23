# c14r2-kernelA-coupled — non-author coupled-row extension of kernel A (Team A, run 20260923-03)

STATUS: IN PROGRESS (skeleton written first; updated after every result).

- Claim / family: A-14; verification of COUPLED C14 certificates (cpairs, ctriples; moving variants).
- Producer of the coupled rows: c14-struct-decide (C14X.md section 3, "Coupled mode"), round-1 shard const-0,
  round-2 shards c14r2-shards/*. This worker is NOT an author of any of them.
- Base: worktree branch codex/team-a (HEAD 02f79d0 at start).

## Sections to be filled
- Derivation of every coupled row (DERIVATION.md).
- Kernel extension (copy of xa_lib.py, byte-identical, plus own kc_coupled.py).
- Validation: positive controls, the exact const-0 witnesses, mutation tests.
- Per-job verdicts (VERDICTS.json).

## Interim results (updated 2026-09-23)

1. DERIVATION.md written (own derivation of ch, coupled tc, lc/hc rows; Lemma LW with proof).
2. kc_coupled.py (own coupled rows) + byte-identical copies xa_lib.py / xa_math.py of kernel A.
3. `python3 kc_replay.py ../../20260923-01/c14-merge/certs merge_cbdaffe 2`:
   42 coupled jobs in c14-merge/certs: 29 PASS, 13 INCOMPLETE (summary lists open boxes; unusable),
   0 FAIL. The 8 si-20 cpairs all PASS. 165,906 exact leaves (= producer's count);
   3,826 leaves use ch/lc/hc rows. min normalised margin 1.43e-6.
4. `python3 kc_witness.py`: all 10 const-0 witnesses satisfy my rows (8 coupled: box, 36 ch rows,
   37 disjunctions each; 2 decoupled with kernel A rows). KC_WITNESS PASS.
