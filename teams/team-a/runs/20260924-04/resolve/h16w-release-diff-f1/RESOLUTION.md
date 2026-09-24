<!-- Materialized by the Team A spawner from the worker's structured final output (wf_31e553d7-4f8). -->

# Objection resolution — resolve/h16w-release-diff-f1

- resolution: **repair**
- severity_if_defect: cosmetic

## Derivation

# Objection resolution — resolve/h16w-release-diff-f1

(This is REPORT.txt; the harness refused the .md write.)

- Item: h16w-release-diff presentation notes R2-R4.
- Object: Team B release cfe8ee49b15e93d5b482805b389dea335dea3c2f, directory teams/team-b/runs/20260923-01/h16w/ (68 files), claim TEAM-B-R02-H16W. Team B's HANDOFF at d7cda02 names this commit.
- Auditor's verdict: REPAIRABLE.
- Resolver: I wrote neither the release nor the audit.

RESOLUTION: REPAIR, severity cosmetic.
- All three reported facts hold.
- The auditor's "none affects the proof" is PROVED below (D4).
- R2 and R3 cover more references than stated.
- R4 is not a defect of the release: a null value is forced (D5).
- The auditor's proposed repair is sufficient after two refinements: record the full commit id, and confine any new commit's diff to the listed lines.

Labels: COMPUTED_RIGOROUS for the byte and tree facts (read-only git, exact integers, SHA digests); PROVED for D4 (static parse of the verifier source).

## Setting

A "proof input" is a file read by a step of the written proof of Theorem H16W or Corollary M3, or by the certificate verification. Everything below is about the bytes at cfe8ee4. No mathematical statement changes.

## Derivation

(D1) R2 facts.
- claim.json evidence lists .../cert/cert_w1050.verify.log.
- That file is not in the tree.
- It is not in EXCLUDED_FILES_MANIFEST.json (168 entries; total_bytes 10085111 equals their exact sum).
- git log --all finds it in no commit of any ref.
- The cause is the root .gitignore rule "*.log". There are zero *.log files in cfe8ee4, HEAD, origin/main or origin/codex/team-b-wip.

(D2) R2 is broader. I scanned the six TeX files, REPORT.md, claim.json and checkpoint.json: 170 distinct file references. Eighteen point to uncommitted logs:
- claim.json l.15;
- H16W_limits.tex l.29 and l.127-129;
- H16W_results.tex l.134, 148-149 and 172;
- checkpoint.json l.19, 25/30, 28/32, 32 and 37.

Each log is the stdout of a committed command whose inputs are also committed: h16w_certificate.py, h16w_residual.py, or controls/soundness_targets.py, mutation_test.py, zdisk_control.py, random_control.py, or discovery/h16w_search.js.

(D3) R3 is broader. Thirteen references point only to excluded files, all hash-pinned in the manifest:
- H16W_cert.tex l.101;
- H16W_limits.tex l.133-134;
- H16W_results.tex l.29 (cert/sub/w1050_*, 156 entries);
- H16W_results.tex l.39 (cert/cert_w1_full.json, which R3 did not name);
- REPORT.md l.3, 64 and 65;
- checkpoint.json l.13, 26, 36/39 and 37.

One more reference is in neither Git nor the manifest: the spawner transcript tasks/a5249c57ca21af45c.output. The other 138 references resolve to committed files; claim_*.json resolves to 9 files at 92c4878.

(D4) No proof weight (PROVED).
- (i) The written proof. The proof and statement environments span 299 lines. They cite only H16.tex (the accepted dependency at 370fcae), cert/cert_w1050.json.gz and h16w_lemmas_check.py, all committed. All 32 non-committed references are in method, provenance, replay, control or discovery text.
- (ii) The verifier. I parsed h16w_certificate.py with ast; I did not execute it.
  - It imports only gzip, json, sys and fractions. It uses no exec, eval, __import__, os, io, pathlib, subprocess or getattr.
  - Its only open() calls take verify's path argument, in mode 'rt'. main() verifies argv[1:].
  - So replay[0] reads only cert/cert_w1050.json.gz (sha256 f8f5c465...a64df5, the same blob as b80738a) and writes no file. The verify.log could only ever have been redirected stdout.
  - verify() reads only the keys H1, HM, L, NL, NS, NT, codes, n_fail, timeout, w1 and witnesses. The keys grafted (13) and subtrees (37), the only fields that name cert/sub pieces, are never read.
  - n_fail = 0, fails is empty, there is no timeout and no 'f' code, and R0 is rebuilt from L and HM. So the certificate is complete from the root, and no excluded file fills a hole.
- (iii) Team A's own verifier also reads only argv[1].

Hence annotating or deleting any of the 32 references changes no proof input.

(D5) R4: null is forced.
- claim.json is the same blob at b80738a and at cfe8ee4.
- I recomputed its blob SHA-1 and the tree hashes up to the root tree 972e74e61c.... That value equals the commit's tree field.
- So the commit id depends on the bytes of claim.json. A claim.json naming its own commit would require a SHA-1 fixed point. At a producer commit, null is therefore the only feasible value, and it is also the template's value.

## Repair (for Team B or master to apply)

R2':
- Drop the claim.json evidence entry for the verify.log. replay[0] already states the command and the expected output "H16W CERTIFICATE PASS (113923 leaves)".
- In H16W_limits.tex (l.29, 127-129) and H16W_results.tex (l.134, 148-149, 172), mark the logs "(local stdout; *.log git-ignored repository-wide, not committed)".
- I do not recommend committing the log: that needs git add -f, which no ref in the repository uses.

R3':
- Annotate every cert/sub/ reference and cert/cert_w1_full.json with "(excluded from Git; sha256 in EXCLUDED_FILES_MANIFEST.json; not a proof input)".
- Annotate the transcript reference with "(spawner-local)".

R4':
- At import, record producer_commit = cfe8ee49b15e93d5b482805b389dea335dea3c2f in the registry. Use the full id, not the abbreviation cfe8ee4.
- Do not rewrite claim.json only for this, since that would change audited bytes.

Sufficiency: a new Team B commit keeps the audit only if its git diff against cfe8ee4 touches only these lines (plus the separate R1 fix), no line inside a theorem or proof environment, and no .py or .json.gz byte. Rerunning the checker with REL set to that commit re-proves D4. A registry-only erratum, leaving the release unchanged, is equally sufficient.

## Dependencies and scope

- There are no mathematical dependencies.
- H16W and M3 keep their own status: candidate, with Team A's cross-audit SOUND and transferred to cfe8ee4.
- R1 is a separate objection and is still open: "tau_3 > 2.9416 deg" must become "> t(21/20)".
- This resolution uses none of CM9, F15, RP3/RP4, MP6/MP7, WP147, RC1, TEAM-A-R01-STRUCT, RP4O1 or the fifteen-core closure.

## Replay

/opt/homebrew/bin/python3 teams/team-a/runs/20260924-04/resolve/h16w-release-diff-f1/r2r4_checks.py
- Run from the worktree root. Script sha256 43f6970abe0f22f31f39e8e6528fe1db9a841427b93d4e651d0a083552d959ab. About 3 s.
- Expected last line: R2R4 RESOLVER CHECKS PASS.
- Output is in r2r4_checks_output.txt (not .log, because of the ignore rule in D1). The reference table is refs_table.json.

## Controls and disclosure

- Negative control: E1 (L = U < V) has 7 squares of width > 21/20 (Fraction check, margin 1e-50), so M3 holds for it. No exclusion is claimed or changed.
- Producer code was read with ast only; I never executed or imported it. I did not rerun the certificate, and this resolution does not depend on that.

## Remaining gap

- Apply the repair text.
- R1 is still open.
- Master acceptance of H16W is pending.
- H16W for w1 in (21/20, 1.0958768) is open.
- G is open.
