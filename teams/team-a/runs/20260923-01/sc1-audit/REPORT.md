# sc1-audit — fresh adversarial audit of SC1 (F > D impossible in the fifteen-core class)

- Claim ID / approach family: SC1 (same-cell-geometry), inherited-audited
- Producer and immutable base commit: family-B r3 (archive), read at worktree HEAD; wave-2 input commit 8a8f82d
- Status: IN PROGRESS (report created at start; updated after each result)
- Exact domain: fifteen-near-axis class at L = V = 11689/2500, s = 3937/4000, delta = 1/64
- Statement audited: f_1 + f_2 <= D (D = 34457/20000); both exceptional tilts > 2.40 deg; one > 18.19 deg.
- Dependencies: TKPG, TA1 (inherited-audited; being audited in parallel by chain-audit-tkpg-ta1; NOT re-audited here except where SC1 uses them).

## Progress log
- [start] rules, AGENTS, PROBLEM, STATUS, PROTOCOL, claims, templates, PLAN, WAVE2, BRIEF read.
- [evidence] All 25 present family-B evidence files verify against SHA256SUMS.txt; the 9 listed log files
  (driver_all.log, replay_*.log) are ABSENT from the archive, so the producer's replay claim has no surviving log.
  The old auditor's myreplay logs are also absent. The archive files are unchanged since c317736 (no diff to 8a8f82d).
- [coverage, COMPUTED_RIGOROUS] coverage_check.py (own method: exact elementary-cell multiplicity count, different
  from producer's area+pairwise and from the old auditor's strips): 16/16 cells exact cover of [-UMAX,UMAX]^2,
  16120 leaves = 13336 OK + 2784 F<=D, hashes equal master's update_certificate.json. PASS.
- [cross-validation] my region code, run with my re-implementation of the producer's enclosures, reproduces the
  producer's recorded float margins to relative 1.6e-16 on 72 leaves (incl. the thinnest 1.33e-5 ones).
- [replay started] own-enclosure replay of all 16120 leaves launched (7 shards).
- [replay, COMPUTED_RIGOROUS] own-enclosure replay (leaf_replay.py own + aggregate.py own): 16/16 cells, 16120/16120
  leaves, F<=D confirmed 2784/2784, OK certified 13336/13336 directly (0 refinements), 0 failures. Exact minimum
  margin over all OK leaves = 0.0047427... >= 47/10000 (a UNIFORM certified directional-SAT gap on every OK leaf).
- [soundness sanity, COMPUTED_RIGOROUS on tested points] region_soundness.py: 57 adversarially chosen leaves (the two
  or four thinnest per cell + random), 456 exact orientations, 25665 exactly admissible extreme points (admissibility by
  exact clipping AREA, contact lines from extreme vertices): 0 outside my outer regions; exact true SAT margin at 912
  orientation pairs >= 0.010617 > 0.
- [constants, PROVED/exact] lemma_constants.py: 31/31 PASS; corollary angles 2.400091 deg and 18.190390 deg, so the
  stated 2.40 and 18.19 are rounded DOWN (safe).
