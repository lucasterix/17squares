# Brief — admission-release (A-20260923-006: one versioned Team A admission release)

Master: "Consolidate the already delivered A7-A10 repairs in a versioned
Team A release: duplicate keys/unknown square fields and exact numeric
grammar, recursion/error exits, a pinned U definition printed with its digest,
and tests that cannot silently disappear under -O. Reuse your proved repairs
and independent checker rather than repeat the initial audit. ... Hand master
exact files and commands for integration." Frozen inputs must stay unchanged.

Inputs:
- The frozen master prototype: `git show 00050cf:research/master/open-search-20260923/verify_rational_packing.py`,
  `test_verifier.py`, `reference_U.json`, `CANDIDATE_FORMAT.md` and
  `control_packing_at_V.json`.
- The A7-A10 findings and proved repairs: `teams/team-a/runs/20260923-03/admission-audit/`
  and `resolve/admission-audit-f0..f3/`.
- The independent checker and its repaired R2: `resolve/adversary-admit-f0/repaired/admit_indep_R2.py`
  (with `adversary-admit/`) and `CANDIDATE_CHECK_TOOL.md`.
Deliver, in THIS directory, a release `v1/`:
1. `verify_rational_packing_v1.py`: the master prototype with ALL A7-A10
   repairs applied (strict JSON: reject duplicate keys and unknown fields;
   an exact numeric grammar; no recursion crash; well-defined exits 0/1/2;
   the pinned U polynomial embedded, and its digest printed in the output).
   Minimal diff; every hunk cites its finding.
2. `test_verifier_v1.py`: tests that raise explicitly (no bare `assert`), so
   they cannot vanish under -O, and that cover A7-A10, the controls, the
   mutations and rotated exact contacts.
3. `admit_indep` (R2) included as the independent cross-checker, with a
   script that runs both on a candidate and fails on ANY disagreement.
4. `CHANGELOG.md`, a `SHA256SUMS` of all release files, and exact
   integration commands for master (where to place the files, how to run the
   tests, and the expected outputs).
Stage 2 (automatic): a non-author diff/acceptance check of the release.
