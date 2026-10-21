# Team A run 20260924-04: queue revision 8 receipt and plan

- Receipt: `INTAKE.json` (`8aa475b`, revision 8), read with `research/master/update-review-20260924/TEAM_A_NEXT.md` at `180c04d`.
- Launched now: `xaudit-b-h16w` (A-20260924-011), with resolvers.
- When `c14-orbit20-2` returns: freeze the SI20 release (bytes, kernels,
  fresh replay, coverage), then a non-author audit of S2, typing and ordering,
  the domain union and the closure; integrate the rank-cut repair.
- When `ext461-replay` r1 returns (expected timeout): ONE retry with a
  14400 s guard, then the postflight and the ledger.
- The PR description is updated at this boundary.

## Wave 2 of run 04 (2026-09-24 ~03:40)

- c14-orbit20-2 delivered the candidate SI20 closure (the xaudit finds all seven
  statements SOUND); const12 is partial (28 open).
- EXT461: the analytic chain is SOUND (two textual repairs; CONDITIONAL only on
  the computational premise); the code inspection approved it (six concerns);
  r1 replay PARTIAL/TIMEOUT (with --jobs 1; its guard crashed with killpg
  PermissionError). Everything that ran matched the published evidence.
- `launch_si20_ext461.js`: ext461-replay-2 (the single retry: fixed guard,
  14400 s, --jobs 2, postflight); si20-kernel-check (non-author kernel over all
  4854 records, then the closure recomputed); si20-closure-audit (non-author S2,
  typing, ordering, domain union, closure; plus resolvers). Afterwards the
  spawner freezes the SI20 release (bytes on a GitHub release).
- 2026-09-24: watcher pinged Team B d7cda02: WP-2 repair at 12d1f95 (A-20260923-008) and the H16W formal release at cfe8ee4 (certificate byte-identical to b80738a). Launched wp2-review and h16w-release-diff.
