<!-- Materialized by the Team A spawner from the worker's structured final output (wf_da0ecc51-5a9). -->

# Result — admission-release-v11-check (non-author)

Overall: **SOUND. Release v1.1 may replace v1 as the Team A admission release. The verifier is byte-identical. The check-item-6 test gap is closed, confirmed by my own mutants in both directions. O-R2-help is resolved by proof and by computation. The asset is independently reproduced. No bound changes (147/32 <= s_17 <= U), and E1 is never excluded.**

## Verdicts

- **1. File-by-file diff v1 -> v1.1; classify every change**: SOUND. 8 of 16 files byte-identical. The 8 changed files hold only: the R2 one-line parser repair; the crosscheck INDEP pin; the suite docstring, R2 pin, SECTION_COUNTS (S1 51, S7 26), 2 reject + 2 accept S1 cases and appended S7 argv checks; one appended mutant; forced CHANGELOG/INTEGRATION/SHA256SUMS/MANIFEST updates. AST-level checks confirm nothing else changed. The author's v1_to_v11.diff reproduces v1.1 exactly. Note: none
- **2. Verifier byte-identical**: SOUND. sha256 122cff2643508dd89d6828127a3cff547d3228ad7dfc003c37735b2eaaa89168 in v1, v1.1 and the extracted asset. Note: none
- **3. Mutant gap closed; own guard and R2-parser mutants**: SOUND. Author 26/26 caught (-O, designated sections; plain replay 26/26). The prior check's X-num-len-off-by-one is now caught in S1. My numerator-guard mutants (+1, +2, dropped, only-with-den, only-without-den) survive the v1 suite and are caught by v1.1 in S1, plain and -O. Each new reject case is necessary. Numerator -1 and denominator +-1 are caught by both suites. R2 mutants: the pin makes the suite refuse (exit 2). Re-pinned, the S7 argv checks catch 5 of 6; prefix_chars='-+' survives (informational). My first run used the wrong pinned criterion; corrected and re-run. Note: optional: a '+'-prefixed-path argv test for R2 (cosmetic)
- **4. R2 help/abbreviations exit 2 and read no file; control verdicts unchanged**: SOUND. PROVED from CPython 3.14.6 argparse: no help or version action, so parse_args returns or exits 2; unknown options exit 2 before the open; full-name parses equal v1's, so outputs equal v1's up to checker_sha256. COMPUTED: 26 argv shapes exit 2 with no verdict and no open (FIFO trap and audit hook). 768 runs per version give identical exits and stdout bytes up to the hash; the three E1 controls are always FEASIBLE / FEASIBLE_NOT_IMPROVEMENT. crosscheck on the E1 controls gives AGREE 'greater', equal to v1; pin mismatch gives exit 2. Note: caveat: a non-ArgumentError exception, for which I found no path, would give exit 1, never 0
- **5. Tarball rebuilt twice equals the author's .sha256; extracted asset passes alone**: SOUND. A hand-written ustar builder (independent of build_release.py) gives 9b5be34f069eef54409b59c0f497b497d15ee601662b075f8ac1ffad409fa26f, 48519 bytes, twice. The asset decompresses to my stream; it has 17 safe entries (dir + 16 files). Extracted: 15/15 checksums OK, PASS 340 plain and -O. In place with --repo-root: PASS 344 plain and -O. Note: none (wording: '16 members' means 16 files)
- **6. Overall: may v1.1 replace v1?**: SOUND. Yes. Exactly the two repairs, no other substantive change, both gaps closed. Cosmetic remarks only: pinned 'release' strings, the INTEGRATION variable name, the member-count wording, the prefix mutant. Note: master acceptance pending; A1-A6 not master-accepted

## Report

# admission-release-v11-check (run 20260924-04): non-author Stage-2 check of Team A admission release v1.1

The harness refused the final REPORT.md write, so this text is the report. The REPORT.md in the directory holds only early progress notes.

**Scope and status**
- Audit of `team-a-admission-v1.1` (`teams/team-a/runs/20260924-04/admission-release-v11/v11/`, uncommitted) against v1 (committed ece1cd53) and the prior check (20260923-04).
- Status: COMPLETE. No new claim.
- Labels: COMPUTED_RIGOROUS for the byte and exact checks; PROVED for R2's argv behaviour (R2_ARGV_PROOF.md).
- No bound changes: 147/32 <= s_17 <= U. E1 is never excluded.
- Dependencies: A1-A6 (Team-A-audited, not master-accepted) only for what a PASS means. E1 serves as the negative control.

**Disclosure**
- I ran the release programs only as programs under test, on copies: verifier, both suites, mutants_v1.py, crosscheck and R2.
- All check scripts are mine and import nothing from the release. The author's MUTANTS list and the prior check's 20 mutants are used as data.
- `-O` was used only for the invariance test.

**Verdicts**

1. **Diff: SOUND** (my_static_v11.py, STATIC11 OK).
   - 8 files are byte-identical, including the verifier.
   - R2 is v1 plus exactly the prior check's sed line.
   - crosscheck changes only the INDEP pin (AST-checked).
   - The test suite changes only in:
     - the docstring;
     - the INPUT_SHA256 R2 entry;
     - SECTION_COUNTS: S1 47->51, S7 17->26;
     - 2+2 appended S1 cases: 4001-digit numerator over "/2" and 4001-digit integer (reject), and their 4000-digit controls;
     - appended S7 statements (v1 body is a prefix).
   - mutants_v1.py = v1 list plus A7c-num-len-off-by-one {S1}.
   - CHANGELOG, INTEGRATION, SHA256SUMS and MANIFEST changes are all forced; the MANIFEST supersedes block holds the real v1 asset hash.
   - The author's v1_to_v11.diff, applied with patch -p3, reproduces v1.1 byte for byte.
   - Every .py has 0 asserts and marshal-identical code at optimize 0 and 1.
2. **Verifier: SOUND.** sha256 122cff2643508dd89d6828127a3cff547d3228ad7dfc003c37735b2eaaa89168 in v1, v1.1 and the asset.
3. **Mutants: SOUND** (my_mutants_v11.py, 90 runs).
   - Author's 26 mutants: all caught under -O in a designated section. mutants_v1.py plain gives 26/26.
   - Prior check's 20 mutants: 19 caught, including X-num-len-off-by-one. X-sturm survives; it was proved equivalent earlier and is out of scope.
   - My numerator-guard mutants (+1, +2, dropped, only-with-den, only-without-den) survive the v1 suite and are caught in S1 by v1.1, plain and -O. Each new reject case is necessary.
   - Numerator guard -1 and denominator guard +-1 are caught by both suites.
   - My R2 parser mutants:
     - pinned: the suite refuses to run (exit 2, R2 pin);
     - re-pinned: the S7 argv checks catch 5 of 6. prefix_chars='-+' survives (informational only).
   - Disclosure: my first run used the wrong pinned criterion. It was corrected and re-run.
4. **R2: SOUND.**
   - PROVED from CPython 3.14.6 argparse:
     - with no help or version action, parse_args either returns or exits 2;
     - help spellings and abbreviations are unknown options and exit 2 before the open;
     - full-name parses equal v1's, and the outputs equal v1's apart from checker_sha256;
     - hence crosscheck verdicts are unchanged.
   - COMPUTED:
     - 26 argv shapes exit 2 with no verdict, and the FIFO trap and audit hook both show no candidate opened; v1 shows the defect on 21 of them;
     - 96 files x 8 modes (768 runs) give identical exits and identical stdout bytes up to the hash, and the E1 controls are always FEASIBLE or FEASIBLE_NOT_IMPROVEMENT;
     - crosscheck on 3 E1 controls: AGREE, 'greater', exit 0/1, equal to v1; pin mismatch gives exit 2.
5. **Tarball: SOUND.**
   - A hand-written ustar, built twice, gives 9b5be34f...a26f (48519 bytes), equal to the asset. The asset has 17 entries (1 dir + 16 files), all safe.
   - The extracted asset passes 15/15 checksums and PASS 340 both plain and -O.
   - The in-place suite gives PASS 344 both plain and -O.

**Overall: YES. v1.1 may replace v1.**

**Remarks (cosmetic)**
- "16 members" means 16 files.
- The pinned `release` strings still say v1; CHANGELOG documents this.
- INTEGRATION keeps the `admission_v1` name.
- The prefix mutant is caught only by the pin.

**Not re-run**
- XC mutants: crosscheck differs only by a constant.
- The optional S6 toy.

**Replay:** `sh teams/team-a/runs/20260924-04/admission-release-v11-check/replay.sh` (35 min, 2 processes, ends CHECK11 REPLAY DONE, exit 0).

**Remaining gap:** master acceptance of the release and of A1-A6. G and OPT are open.
