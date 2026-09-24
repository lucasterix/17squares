<!-- Materialized by the Team A spawner from the worker's structured final output (wf_da0ecc51-5a9). -->

# Result — admission-release-v11

Status: **exact-witness**

## Report

admission-release-v11 (run 20260924-04): Team A admission release v1.1, author report. The harness refused REPORT.md, so the report is REPORT.txt; this summary is its text.

Release v1.1 is in teams/team-a/runs/20260924-04/admission-release-v11/v11/. It makes exactly the two repairs the non-author v1 check found (items 6 and 10). The full replay passed (REPLAY OK). No bounds change: 147/32 <= s_17 <= U, E1 is never excluded, and no packing below U is claimed.

**Verifier unchanged.** verify_rational_packing_v1.py is byte-identical to v1 (sha256 122cff26...a89168), so there is no objection against it. Also byte-identical: its diff against the prototype, RELEASE_PROOF.md, CANDIDATE_FORMAT_v1.md, rotated_contacts.py, reference_U.json and both E1 controls. Its printed "release" field still says team-a-admission-v1, because that string is part of the pinned bytes. crosscheck_v1.py prints the same string. CHANGELOG documents both.

**Repair 1 (check item 6, test-only; the mutant is X-num-len-off-by-one).**
- test_verifier_v1.py keeps its name, with an updated header, so every command, the mutant driver and INTEGRATION.md stay valid.
- S1 gets two new cases that must exit 2 (INPUT_REJECTED):
  - L = "1"+"0"*4000+"/2": a 4001-digit numerator over a 1-digit denominator;
  - L = "1"+"0"*4000: a 4001-digit string integer.
- S1 gets two 4000-digit controls, L = "1"+"0"*3999+"/2" and L = "1"+"0"*3999. They pass the grammar and exit 0 with PASS.
- The pinned S1 count goes from 47 to 51.
- mutants_v1.py gains mutant A7c-num-len-off-by-one (designated section S1), making 26 mutants.

**Repair 2 (O-R2-help).**
- admit_indep_R2.py now calls ArgumentParser(..., add_help=False, allow_abbrev=False). This one-line change is byte-identical to the check's scratch repair.
- Pin change: R2's sha256 goes from 6549fc62...87ae to 43f9fa9c1c2654c016c9674c3224a3c41efa28296f3488d731f5446b8ebd589e. That line is the only change in the file.
- The new hash is re-pinned in two places, with the old value kept in a comment:
  - crosscheck_v1.py PINNED_SHA256 (which crosscheck also compares with R2's printed checker_sha256);
  - test_verifier_v1.py INPUT_SHA256.
- S7 gets 9 argv checks of R2, and its pinned count goes from 17 to 26:
  - -h, --help, --he and --h each exit 2 with no verdict (each is also the name of a file holding an admissible grid);
  - the abbreviations --require, --witn, --allow and --qu exit 2;
  - a file named '-h' after '--' is still verified (exit 0).
- Totals: 340 checks, 344 with --repo-root.

**Proof for R2 (PROVED, reading CPython 3.14.6 argparse).**
- In argparse, only the help and version actions call exit with status 0; error() exits 2.
- R2 registers neither action. So parse_args either returns or exits 2 before any file is opened.
- With allow_abbrev=False there is no prefix matching, so every help spelling and every abbreviation is an unknown option and exits 2.
- For full option names plus a path, argparse produces the same arguments as in v1, and the rest of main is byte-identical. So exit codes and outputs are equal except checker_sha256.

**Replay.** `sh teams/team-a/runs/20260924-04/admission-release-v11/replay.sh` took 17.5 min with at most 2 processes. Every step passed:
- frozen inputs, unchanged files, verifier diff, v1->v1.1 diff and checksums all OK;
- test suite PASS 344 plain and PASS 344 under -O (-O used only as the invariance test);
- MUTANTS 26/26 caught in a designated section;
- MUTANT DEMO OK: the v1 suite misses the mutant, and the v1.1 suite fails exactly the two new S1 checks;
- CORPUS OK: 75 files x 2 modes, exit histogram {0:24, 1:50, 2:76}, crosscheck AGREE or BOTH_REJECTED on every run;
- R2 REGRESSION OK: old vs new R2 on 95 control files x 6 modes (570 runs each), identical apart from checker_sha256;
- R2 HELP CHECK OK;
- RELEASE ASSET REPRODUCED;
- the extracted asset lists 15 files, all OK, and passes 340 checks, also under -O.

**Release asset.** dist/team-a-admission-v1.1.tar.gz, sha256 9b5be34f069eef54409b59c0f497b497d15ee601662b075f8ac1ffad409fa26f, 48519 bytes, 16 members. Two builds are byte-equal. It is not uploaded; the spawner attaches it.

**Other files.** v1_to_v11.diff (8 files) and tooling_v1_to_v11.diff. CHANGELOG, INTEGRATION.md, MANIFEST.json (with a supersedes block naming v1) and SHA256SUMS are updated.

**Not done.** The optional S6 toy x^3+x is outside the two repairs; the mutant it targets was already proved equivalent on the pinned U. XC-no-feas-compare is unchanged.

**Disclosure.** The v1 programs, R2 and the v1 suite were run only as programs under test. crosscheck makes its private temporary copy in the system temp directory, as designed.

## Exact statements

- **ADM11-VERIFIER-UNCHANGED** [COMPUTED_RIGOROUS] (Release files; relative to A1-A6 (Team-A-audited, not master-accepted)): verify_rational_packing_v1.py in release v1.1 is byte-identical to release v1 (sha256 122cff2643508dd89d6828127a3cff547d3228ad7dfc003c37735b2eaaa89168). Its diff against the frozen prototype 00050cf is unchanged. Theorem V1 of RELEASE_PROOF.md therefore holds for v1.1 exactly as for v1.
  Replay: sh teams/team-a/runs/20260924-04/admission-release-v11/replay.sh
- **ADM11-R1-TESTGAP** [COMPUTED_RIGOROUS] (Finite test suite and 26 single-substitution mutants of the verifier; CPython 3.14.6): The v1.1 suite (test_verifier_v1.py, sha256 2835e219...a8cb) rejects a 4001-digit numerator over a 1-digit denominator and a 4001-digit string integer (exit 2), and accepts the matching 4000-digit controls (exit 0, PASS). All 26 mutants in mutants_v1.py, including A7c-num-len-off-by-one, are caught in a designated section. The unmodified verifier passes 344/344 checks with --repo-root and 340/340 without, both plain and under -O. On the mutant, the v1 suite exits 0, while the v1.1 suite exits 1 and fails exactly the two new S1 checks.
  Replay: /opt/homebrew/bin/python3 -B teams/team-a/runs/20260924-04/admission-release-v11/v11/mutants_v1.py --jobs 2; /opt/homebrew/bin/python3 -B teams/team-a/runs/20260924-04/admission-release-v11/mutant_demo.py
- **ADM11-R2-ARGV** [PROVED] (Any argv; CPython 3.14.6 argparse (only _HelpAction and _VersionAction call exit(0); error() exits 2)): For every argv, admit_indep_R2.py v1.1 (sha256 43f9fa9c...589e) can exit 0 only after parse_args has returned and the candidate file has been verified. The argv forms -h, --help, --he, --h and every option abbreviation exit 2 with no verdict. For every argv made of full option names and a candidate path, the exit code and output equal those of the v1 R2 (6549fc62...), except the self-identity member checker_sha256.
  Replay: sh teams/team-a/runs/20260924-04/admission-release-v11/r2_help_check_v11.sh
- **ADM11-R2-REGRESSION** [COMPUTED_RIGOROUS] (Finite corpus): The old and new R2 were run on all 95 existing R2 control files (75 corpus, 18 adversary-admit-f0/gen, V-control, E1 control) in 6 modes each (plain, --require-improvement, --witnesses, --allow-extra-keys, --witnesses --require-improvement, PYTHONINTMAXSTRDIGITS=640), 570 runs per program. Exit codes are identical, and outputs are identical except checker_sha256. Corpus exit codes equal EXPECTED. The 75-file corpus regression of the verifier and crosscheck (150 runs) gives CORPUS OK.
  Replay: /opt/homebrew/bin/python3 -B teams/team-a/runs/20260924-04/admission-release-v11/r2_regression.py --jobs 2; /opt/homebrew/bin/python3 -B teams/team-a/runs/20260924-04/admission-release-v11/corpus_check.py
- **ADM11-PACKAGING** [COMPUTED_RIGOROUS] (Release packaging): dist/team-a-admission-v1.1.tar.gz (sha256 9b5be34f069eef54409b59c0f497b497d15ee601662b075f8ac1ffad409fa26f, 48519 bytes, 16 members) builds deterministically, with two builds byte-equal. It holds exactly the files listed in SHA256SUMS plus SHA256SUMS itself. Once extracted, the files verify 15/15 and the suite passes 340 checks, plain and under -O.
  Replay: /opt/homebrew/bin/python3 -B teams/team-a/runs/20260924-04/admission-release-v11/build_release.py --check
- **ADM11-NO-BOUND-CHANGE** [COMPUTED_RIGOROUS] (Whole project): No bound changes: 147/32 <= s_17 <= U. E1 is never excluded: the V-control and the E1 rational control at 46755301/10^7 pass and compare as 'greater' (exit 1 only under --require-improvement), and the E1 squares at L=4.67553 < U fail a wall. No packing below U is claimed.
  Replay: sh teams/team-a/runs/20260924-04/admission-release-v11/replay.sh

## Remaining gap

Still open:
- the non-author check of v1.1 and master acceptance;
- A1-A6 are Team-A-audited, not master-accepted;
- TEAM-A-R02-ADMIT (R2) remains a candidate;
- the optional S6 toy for the proved-equivalent Sturm mutant was deliberately not added;
- algebraic candidates need a separate certificate format;
- G and OPT are open.
