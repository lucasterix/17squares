<!-- Materialized by the Team A spawner from this worker's structured final output (workflow run wf_ada48bba-bae). The harness refused some workers' own report-file writes; the text below is the worker's, verbatim. -->

# Result — ledger-draft

## Summary

I drafted the close-out bookkeeping for run 20260923-01 from the files at 7bac6d4, plus the uncommitted c14-struct-decide/, which is marked IN PROGRESS. The drafts add no mathematical judgement. I opened every RESOLUTION.md before recording it as a resolution. No resolution was inferred from a vote or a summary.

Objection ledger: 28 rows (R2-01..R2-28). No auditor returned FAILED.
- 24 rows have a repair on file. 23 of them have their own resolver directory. R2-17 has none: it is resolved inside the M4 and M5 resolutions (verify-manuscript-repairs-f1/f2), and I opened both files.
- 4 rows are pending. Each has a wave-5 resolver or replay assigned, but no result file exists at 7bac6d4:
  - closure-writeup CERT-PROVENANCE, assigned to pin-route2 and pin-route3;
  - closure-writeup CONSTANTS, assigned to fw5f0;
  - c14-hole-placement HP-CLASS, assigned to fw5f1;
  - c14-hole-placement PAT, assigned to fw5f2.
- 0 rows are unresolved.
- The file also carries L3/L4 over from run 01, lists one UNVERIFIED record item, and gives a triage list of repair notes that sit inside SOUND verdicts.

Claims table:
- 16 inherited, master or Team B objects audited in this run;
- 2 run-01 candidates (RP4O1, STRUCT);
- 32 new TEAM-A-R02/R03 ids, including the two in-progress C14X ids;
- refutations, syntheses and heuristics.
Dependencies that are not master-accepted are marked [NMA].

Families draft: 17 rows in the FAMILIES.md format, with the state at 7bac6d4. It also lists the refutations recorded in this run as candidates for the blocked list.

Claims with no dedicated adversary on file: SC1UB, FC1TWO, VBC14, C13-AREA-EXT-XA, MPREPLAY, C14X-W14 and C14X-CONST.

The harness refused the final REPORT.md write, so the full report is in REPORT.txt. REPORT.md is still the early stub.

## Report

# ledger-draft — report

- Claim ID / approach family: none (close-out bookkeeping; no mathematical claim)
- Producer and immutable base commit: worker ledger-draft (wave 5), input 7bac6d4, plus the uncommitted c14-struct-decide/ (marked IN PROGRESS)
- Status: complete; these are drafts for spawner review
- Exact domain and quantifiers: not applicable; no mathematical statement is made
- Dependencies: none used; the files are transcribed only

## What was done
1. Inventory at 7bac6d4 (git ls-tree / git show, read-only): 58 RESULT.json, 23 RESOLUTION.md and 25 claim*.json under teams/team-a/runs/20260923-01/.
2. I extracted every non-SOUND verdict from the auditors' RESULT.json files. For each REPAIRABLE or GAP finding I found the matching resolver directory and opened its RESOLUTION.md to confirm the object, the resolution type and the severity.
3. I collected claim ids from all claim files and from the producers' exact_statements, and grepped results and resolutions for TEAM-[AB]-R0n-*.

## Deliverables (in teams/team-a/runs/20260923-01/ledger-draft/)
- OBJECTION_LEDGER_DRAFT.md: 28 rows (R2-01..R2-28), none FAILED.
  - 24 rows have a repair on file. 23 of them have their own resolver directory. R2-17 is resolved inside the M4/M5 resolutions.
  - 4 rows are pending, with a wave-5 resolver or replay assigned but no result file at 7bac6d4: CERT-PROVENANCE (R2-25), CONSTANTS (R2-26), HP-CLASS (R2-27) and PAT (R2-28).
  - 0 rows are unresolved.
  - The file also carries rows L3/L4 from run 01, one UNVERIFIED record item, and a triage list of repair notes that sit inside SOUND verdicts.
- CLAIMS_TABLE_DRAFT.md contains:
  - 16 inherited, master or Team B objects audited in this run;
  - 2 run-01 Team A candidates;
  - 32 new ids, including the two in-progress C14X ids;
  - the refutations, syntheses and heuristics recorded in this run.
  Dependencies that are not master-accepted are marked [NMA].
- FAMILIES_DRAFT.md: 17 registry rows in the FAMILIES.md column format, with the state at 7bac6d4, plus the refutations offered for the blocked list.

## Reproduction
The inputs are read-only. For each path named in the drafts, run `/Library/Developer/CommandLineTools/usr/bin/git show 7bac6d4:<path>`. Nothing was computed, so there is no checker.

## Adversarial checks
- The 23 resolver directories map one-to-one onto 23 ledger rows.
- Each row's object matches the header of its RESOLUTION.md.
- No resolution was inferred from a vote or a summary.
- R2-17 rests on an auditor statement ("folded into M4/M5"). I opened both target resolution files and checked that they contain the listed corrections.
- E1 was not touched: the drafts contain no exclusion.

## Coverage gained and exact remaining gap
None mathematically. Open bookkeeping items:
- the four pending rows (wave 5);
- claims with no dedicated adversary on file: SC1UB, FC1TWO, VBC14, C13-AREA-EXT-XA, MPREPLAY, C14X-W14 and C14X-CONST;
- the drafts need a refresh once wave 5 and c14-struct-decide are committed.

The harness refused the final REPORT.md write, so this text is also in REPORT.txt. REPORT.md is the early stub.

### Regime: R-A: k=n(1/64 rad)=2 (fifteen-core), F<=D. Transcribed from coverage-map at 7bac6d4; TEAM-A-R02-FIFTEEN is a candidate claim to close it.

Nearest method: SC1/TA1 (F>D), family C relaxation R, A-JX (R and X); closure routes I/II/III

Obstruction: not master-accepted; CERT-PROVENANCE and CONSTANTS pending (R2-25, R2-26)

Priority: 1 (coverage-map ranking)

### Regime: R-B: k=3, theta_max>8.28 at L1/L2 (>8.03 at L0)

Nearest method: RP3 row C1 / FF1; A-14 (C14 results, BGA)

Obstruction: template limits 8.2856 / 8.0317 (coverage-map); A-14 two-hole regime open

Priority: 2

### Regime: R-C: k=4, theta_max>8.28

Nearest method: RP4 row F1 / O1 row C1; A-13 area budgets (t1>11.18)

Obstruction: residual R-C profiles outside the certified orthants (thirteen-core gap)

Priority: 3

### Regime: R-D: k>=5, theta_max in (7.4516, 8.28], with the band requirements

Nearest method: MP6b/MP7b/RP4 rows; rd-area (wave 5, in progress)

Obstruction: master's saturation-transfer target; not assigned to area budgets before wave 5

Priority: 4

### Regime: R-E: k>=5, theta_max>8.28, outside FRAME/HALFVOID/VOIDBUDGET; contains E1

Nearest method: FRAME, VOIDBUDGET, FC1 five-tuple

Obstruction: E1 is an actual packing at U<V in this regime; no exclusion at V can finish it

Priority: 5

## fifteen_core_closure_effect

This is a transcription from coverage-map at 7bac6d4, with no judgement added. If the fifteen-core class is closed (TEAM-A-R02-FIFTEEN, a candidate that is not master-accepted), exactly regime R-A disappears and M1 is upgraded to n(1/64 rad) >= 3. R-B through R-E remain. Two items on the closure are still pending: CERT-PROVENANCE and CONSTANTS (R2-25, R2-26, wave 5).

## Files written

- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/ledger-draft/OBJECTION_LEDGER_DRAFT.md
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/ledger-draft/CLAIMS_TABLE_DRAFT.md
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/ledger-draft/FAMILIES_DRAFT.md
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/ledger-draft/REPORT.txt
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/ledger-draft/REPORT.md
