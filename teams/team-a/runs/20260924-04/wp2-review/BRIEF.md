# Brief — wp2-review (A-20260923-008: bounded non-author cross-audit of Team B's WP-2 resume repair)

Objection WP-2 (master): unsupported progress-summary (resume/cache) acceptance
in Team B's independent WP147 checker. Master's exact forged-cache
counterexample: `git show 8aa475b:research/master/wp-master-audit-20260923/` (read
REPORT.md and the counterexample files; the directory may also exist at an
earlier master commit). Master: "Matching hashes and balanced counters do not
prove cached leaves. Fresh WP147 is accepted and is not reopened; the target is
unconditional resume acceptance only."
Team B's pinned repair: `12d1f9586f0992017f9b041754e110b9e385676e` (on
`codex/team-b`), `teams/team-b/runs/20260923-01/wp147-adv/wp_adv_check_v2.py`
(sha256 7d59987e...9cac), `tests_v2/`, `MANIFEST_WP2_v2.json` and
`check_manifest_wp2_v2.py`; report `teams/team-b/runs/20260923-02/wp2-repair/REPORT.md`;
Team B's internal audit `runs/20260923-02/wp2-audit/AUDIT.md` (B's own; you are
the cross-team non-author). Pinned v1 bytes 0759458b...
Tasks, with a verdict each:
1. Reproduce master's forged-cache objection on v1 (exact), then show that v2
   rejects it or ends CONDITIONAL-ON-CACHE (exit 4), never VERIFIED.
2. Read v2's acceptance path line by line: prove that VERIFIED (and exit 0)
   is printed ONLY in fresh mode with every top task computed in this run, and
   that no cached, resumed or partial state can reach it, including
   interrupts, exceptions after partial writes, and mixed fresh/resumed runs.
3. Diff v1 -> v2: the geometry decision path must be unchanged (or audited).
4. Run the tests (46 resume, 27 fresh controls, 11 mutants), and design at least
   5 NEW adversarial resume/cache cases of your own.
5. Manifest check at 12d1f95. Note Team B's disclosed incident (an overwritten
   result file restored from the WIP snapshot); confirm the bytes.
6. Optional, bounded: rerun the fresh positive control (the 147/32 certificate,
   864 tasks) with --procs 2 if runtime allows (below about 1 h), to show v2
   still VERIFIES fresh.
Deliver: verdicts, your own tests, and a recommendation (WP-2 RESOLVED for
unconditional resume acceptance, or not).
