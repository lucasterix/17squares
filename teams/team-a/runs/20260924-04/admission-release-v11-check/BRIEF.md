# Brief: admission-release-v11-check (non-author Stage-2 check of v1.1)

You did not write v1 or v1.1. Inputs: `teams/team-a/runs/20260924-04/admission-release-v11/` (author output) and the prior
check `teams/team-a/runs/20260923-04/admission-release-check/` (its findings 6 and 10 are the only items v1.1 should change).

1. Diff v1 -> v1.1 yourself, file by file (hashes). Classify each change; any change outside the two repairs is an objection
   unless it is a pin/sum/changelog/manifest update forced by them.
2. Confirm the verifier is byte-identical to v1 (sha256 122cff26...a89168) or audit every changed line.
3. Re-run the prior check's mutant analysis against v1.1 tests (my_mutants.py / X-num-len-off-by-one): the gap must be closed.
   Add your own mutant on the numerator-length guard (off by one in each direction) and on R2's parser flags.
4. R2: -h, --he, --help, abbreviations exit 2 and read no file; the V-control and all R2 controls give the same verdicts as before.
5. Rebuild the tarball from v11/ twice; the hashes must equal the author's .sha256; the extracted tarball must pass its own tests alone.
6. Verdict per item (SOUND / REPAIRABLE / FAILED / UNVERIFIED) and overall: may v1.1 replace v1 as the Team A admission release?
