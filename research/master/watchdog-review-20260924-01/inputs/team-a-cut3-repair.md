<!-- Materialized by the Team A spawner from the worker's structured final output (wf_265016f0-dd7). -->

# Objection resolution: resolve/c14-cut3-audit-f0

- resolution: **repair**
- severity_if_defect: statement

## Derivation

RESOLUTION: REPAIR (severity: statement). Objection O1 is correct, and my repaired, baseline-pinned statement is proved by my own exact check. Erratum E2 is confirmed. Full report: teams/team-a/runs/20260924-07/resolve/c14-cut3-audit-f0/REPORT.txt (the harness refused REPORT.md).

Scope and dependencies
- Class: C14 packings at L <= V = 11689/2500. Interiors are disjoint and boundary contact is allowed. Exactly three squares have tilt in (1/64, pi/4], with m = tan(t/2) in [1/128, 41422/100000].
- Cut: r3 = 110276394/2^32 and r2 = 54310919/2^30. The true set is S = {r3 < m_i, m_i^2 + 2m_i - 1 < 0, #(m_i > r2) >= 2}, and S lies inside the closed cut domain D3.
- Dependency: CUT3-DOMAIN, from the master-accepted H16W105 and H16-R3. The auditor found it SOUND; I did not re-audit it.
- No exclusion is claimed. E1 has 7 tilts above 1/64, so it lies outside C14. Bounds are unchanged: 461300/99853 < s_17 <= U. G is unresolved.

O1: my own derivation (f0_live.py)
- The live file work4/certs/mtriples_summary.json (sha256 76846bf2) is unmerged and not kernel-verified. PID 79260 was still running when I read it.
- In it, three of the 7 L2-open si-4 classes (taken from open_signs.json at cff8876f) have a complete triple job, keyed directly by the class's signed multiset:
  - m0e001e11 m0e111e22 p0e111e22 by _mpm (open 31 in the pinned merge);
  - m0e111e22 p0e111e11 p0e111e22 by _ppm (open 22);
  - p0e111e11 p0e111e22 p0e111e22 by _ppp (open 19).
- The symmetry-derived jobs _mmp and _pmp are not needed for these closures.
- So "no class closes with existing certificates, verified or not" is literally false for 3 si-4 classes. The cut plays no role in those closures. The computation read only the pinned merge, so it is unaffected.

Repaired CUT3-NOGAIN [COMPUTED_RIGOROUS]
- Baseline B: the round-2 merge at cff8876f. Its manifest MERGED_R2_CERT_MANIFEST.json has sha256 18af8575, identical on disk and in git show. The 8 summaries and every certificate file used each equal their manifest hash. The open classes come from open_signs.json at cff8876f.
- Classes covered:
  - the 211 L2 open classes: const si 12 (137), moving si 4 (7), moving si 138 (67);
  - the 128 L1-only classes of moving si 111, 120 and 185, where only decoupled jobs count.
  - SI20 is out of scope.
- For each class there is an exact rational point m with three properties:
  - (a) m is in S, hence in D3;
  - (b) each m_i lies strictly inside an open leaf of B's single job for its slot;
  - (c) for every non-single B job of the same family and si, keyed by a signed sub-multiset, and for every token-matching injective slot assignment, the projection of m lies strictly inside an open box of the job's summary and in no closed certified box of its certificate file. Singles are checked the same way.
- Hence no class or multiset closes with B's certificates, verified or not, plus the cut, under B's keyed (cell,sign) closure rule.
- Not covered by the repaired statement: unmerged files (work4, certs_deep), symmetry transfers not recorded in B, and other closure rules.

Proof of the repair
- The single jobs and the keyed jobs are incomplete at m, since m lies in open boxes. The certificate scan shows that no certified box, even an unverified one, contains m.
- m is in D3, so the cut does not remove it.
- So m is an uncovered point, and the class is open. Every listed multiset contains a listed open class, so no multiset closes either.
- The U witness alone suffices, because levels V and C use subsets of U's constraints.

Own checker (f0_nogain.py; imports no producer, auditor or kernel code)
- Pins verified. Class lists equal the keys of cut3_result.json in all 6 orbits.
- 1,017 witnesses, 3,051 single-leaf checks and 912 job-assignment checks pass. No keyed job is complete. Keyed-job counts: 21, 11, 7, 20, 52, 0.
- Certificate scan: 141 hash-pinned files, 80,066 boxes, and each file's box count equals its summary. There are 0 hits at any level that uses the job. The float prefilter uses a 1e-9 margin (conversion error < 1e-15), and 71 tests were decided exactly.
- Non-load-bearing wording erratum E4 in the audit: all 71 exact hits are V-level witnesses inside certified boxes of pair jobs that level V does not use. So the audit's "any level" should read "at the jobs each level uses".
- Mutants are detected: a coordinate put on r3 gives 1 fail, and replacing each c12 U witness by its V witness gives 289 fails.

E2 (confirmed)
- The producer's REPORT s7 cites the work4 hash d621b4ef, but cut3_controls.json and cut3_controls.log record 4c18d4f8. The prefix d621b4ef appears nowhere else.
- The per-job counts in that snapshot are superseded by the live state.
- Repair: cite 4c18d4f8 (16:45) and label it superseded.

Scratch repaired claim: claim_repaired_SCRATCH.json. The producer's files are unmodified.

Replay (worktree root, /opt/homebrew/bin/python3)
- f0_nogain.py should print "F0 NOGAIN PASS"; f0_nogain.json has sha256 d864f0ff.
- `--mutate r3` and `--mutate VasU` should each end in FAIL.
- f0_live.py reads live data, so its output is not byte-reproducible.

Remaining gap
- The live si-4 closures count only after merge and verification by both kernels.
- si 12, 4 and 138 remain open.
- C14 stays CONDITIONAL on C14-TOK/C14X (+CPL, TRI).
- G is unresolved.
