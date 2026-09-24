# ext461-indep: bounded independent exact check of EXT461 (A-20260924-010)

- Claim ID / approach family: EXT461, `s_17 > 461300/99853` (Kleddamag,
  17-squares-certified-bound v1.0.0); weighted unavoidable sites with strict
  concentric cores (Mira/Guzhou R038/Levy lineage).
- Producer and immutable base: external commit
  `a499e2c739ce7853fa04c8bcdc85caf1c2b01b37`; certificate
  `global-certificate.json` sha256 `0288aaac680131aa675adb63ea6a67e3d363fcca6061d4c788301da7c5d69cec`.
  Team A worktree at `c5e9ba0` (queue revision 7).
- Status: IN PROGRESS. Item 1 done (30 intervals), item 2 and 3 running.

## Reading depth (SOURCE_POLICY)
Read in full: README.md, PROOF.md, VERIFICATION.md, exact_mixed.py,
integer_sweep.py, independent_controls.py; certificate structure; producer
per-interval evidence `evidence/release-replay/python.json` (compared only).
No producer code imported or executed by this worker.

## Item 1: own exact checker on selected intervals

Checker: `indep_sweep.py` (this directory; frozen copy used for all runs
sha256 `46da35473a7ca416e60ea60ac40dc6fb5af11f9192dfcb1a3bbdebd476a049df`).
Python 3.14 standard library, exact integers.  (Details in the final report.)

Result on 30 intervals (18 targeted + 12 random, seed 20260924): own exact
minimum equals the producer's per-interval minimum on 30/30; 510 direct
logical re-evaluations at exact interior points agree with the sweep.
