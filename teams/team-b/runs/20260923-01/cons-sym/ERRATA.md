# ERRATA — cons-sym records (added by the Team B spawner, 2026-09-23)

Source: non-author check `../cons-check-cons-sym/CHECK.md` (notes N1-N10) and the
master state review at `4c58761`. The committed records are NOT rewritten; read
them with these corrections.

- N1 / freeze gate: the runners freeze only when L < U - 1e-9, a 1e-9 gap
  against the FREEZE rule (no logged value is below U, so no effect here). New
  batches follow `../../20260923-02/CONSTRUCTION_RULES_v2.md` (no gate).
- N2: `sym_search.js` and `release.js` allocate time by wall clock; "deterministic
  per seed" holds only for the first records (replays diverged after 10 records
  in B1 and 101 in B2). These batches are wall-clock experiments, prefix-
  reproducible only; `compress_mc` prefixes replay exactly.
- N3: no campaign record contains a runner hash, and `src/deep_polish.js` was
  changed after all batches had finished; the batch-time versions of
  `release.js` / `compress_mc.js` could not be replayed. Treat the records as
  unpinned.
- N4: the best side in the B4-B6 records is the lowest value in the top list;
  the lowest logged value is smaller by at most 4.6e-13 (documented quirk); the
  report's table mixes the two for B4.
- N5 (family matching overclaim): all 10 cons-free L values below 4.70 were found
  again, but only the FIVE lowest cons-sym values match cons-free F0-F5 (F1 and
  F2 share one L); 4.681689518562 (S007) is new relative to cons-free's recorded
  pool; the new values number 63 in total (62 in (4.6817, 4.70) plus S007). The
  checkpoint line "6 lowest = F0-F6" is wrong (F6 is 4.683831).
- N6: 600 of 731 candidates were clustered (the 131 left out all have L >=
  4.7071); the checkpoint replay command still says `--max 400`.
- N7: S000's 13 matching squares agree with E1 to within 4.0e-13 (not "about
  1e-13"); the 4 loose squares differ by at most 0.0813.
- N8: S019 (L = 4.685293) is mirror-symmetric about a midline to within 1.04e-6;
  "no exact symmetry" holds only at the 1e-6 threshold.
- N9: the 16-cell completeness remark is correct; the B1 record's "15 cells"
  should read 16; the B5 wording "fully enumerated" means the list of cells is
  complete, the search inside each cell is random.
- N10: `tools/__pycache__` is not committed; the exact-check status in the
  records mentions only S000, S001, S007 (S004-S006 were also checked).
- Raw per-start logs are outside Git (`EXCLUDED_LOGS_MANIFEST.json`,
  `runs/packed_logs_manifest.json`): hashes commit to the bytes but do not make
  them available or replayable.
