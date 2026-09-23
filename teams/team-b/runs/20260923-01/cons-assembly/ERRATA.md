# ERRATA — cons-assembly records (added by the Team B spawner, 2026-09-23)

Source: non-author check `../cons-check-cons-assembly/CHECK.md` (notes N1-N6) and
the master state review at `4c58761` (construction section). The committed
records are NOT rewritten; read them with these corrections.

- N1: in the B6 campaign records, `basin_hopping_moves_total` = 0 and
  `starts_completed` = 0 count successes only (energy mode). The raw data show
  about 2.3-2.8 million moves per B6 campaign; the recorded budget is understated.
- N2: `energy_histogram_2sig` is cut to the 20 lowest bins; the threshold behind
  the "122 / 13 / 2 starts at the U-basin energy level" counts was not recorded.
  The checker reproduces the counts with E < 2.55e-6 (with E <= 2.35e-6
  diagband gives 12).
- N3: the B6 minima (1.759e-6) lie below the probe's squeezed U-basin energy
  (1.819e-6); "same level" is approximate, and the identification of those
  states with known basins rests on relaxation only.
- N4: "s401 ... 93 successes" in the report: the record has 95 successes at Lt
  (93 below 4.7071; 2 with non-finite SLP results, a documented known issue).
  The checkpoint's "20 clusters" should read 21 (pool_final.json). s502 stopped
  at 67 starts; its summary was last written at 65.
- N5: the B1-B3 records were rewritten after the first E1 read (11:18 UTC); they
  contain no E1-derived content, but timestamps are not immutable evidence.
- Freeze gate (master review): runners with an `L < U - 1e-9` trigger could
  suppress an apparent improvement within 1e-9; the checker's scan of all 50,120
  result rows found no float side below U except the 18 infeasible records at
  Lt = 4.674. New batches follow `../../20260923-02/CONSTRUCTION_RULES_v2.md`.
- Raw per-start logs are outside Git (`EXCLUDED_LOGS_MANIFEST.json`): the hashes
  commit to the bytes but do not make them available or replayable.
