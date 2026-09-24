# Brief: admission-release-v11 (queue A-20260923-006 follow-up; author)

Base: Team A admission release v1 at
`teams/team-a/runs/20260923-04/admission-release/v1/` (dist tarball sha256 9a0523a8...29c6),
audited by the non-author check `teams/team-a/runs/20260923-04/admission-release-check/`
(SOUND except two REPAIRABLE items). Read both RESULT.md files fully first.

Produce release v1.1 in `v11/` (copy v1 into v11/, then edit), with only these two repairs:

1. **Test boundary gap (check item 6, mutant X-num-len-off-by-one).** Add a test in
   `test_verifier_v1.py` (renamed test_verifier_v11.py, or kept with an updated header; your choice, documented)
   where the numerator alone has 4001 digits and the denominator is short (1 digit),
   plus the matching 4000-digit numerator control that must pass the grammar. Update the pinned per-section check counts.
   Show that the X-num-len-off-by-one mutant (and every other mutant in mutants_v1.py) is now killed.
   The verifier `verify_rational_packing_v1.py` must stay byte-identical (sha256 122cff26...a89168), unless you find a real defect.
   If you do, stop and report it as an objection with a derivation.
2. **O-R2-help.** In `admit_indep_R2.py`, pass `add_help=False, allow_abbrev=False` to ArgumentParser
   (see `admission-release-check/r2_help_check.sh`). Then -h, --he, --help and abbreviations must exit 2 without reading a file,
   and the V-control and every existing R2 control must give identical verdicts. Update the R2 sha256 pin in crosscheck_v1.py
   (and anywhere else it is pinned), and document why the pin changed.

Then: re-run the full test suite with and without -O as the prior check did (compiled code identical; our rule of never running
checkers under -O for verdicts still holds; -O here is only the invariance test), the mutants, the 75-file corpus regression (both
checkers), and `replay.sh`. Update CHANGELOG.md (a v1.1 section citing both check items), SHA256SUMS, MANIFEST.json, INTEGRATION.md.
Build `dist/team-a-admission-v1.1.tar.gz` reproducibly (same method as build_release.py; two builds must hash equal) and its .sha256.
Give a v1 -> v1.1 diff of every file (diff file in your directory) and state that no bound changes: 147/32 <= s_17 <= U, E1 never excluded.
