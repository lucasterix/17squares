<!-- Materialized by the Team A spawner from the worker's structured final output (wf_570c97f7-4f7). -->

# Result — c14-residual-ledger

Status: **partial**

## Report

I built the per-orbit C14 residual ledger. It is bookkeeping only: nothing new is excluded and nothing is promoted to a theorem. My own code (ledger_build.py, which runs no kernel code) recomputes the status of all 211 orbits (21 constant, 190 moving) at each evidence level, using the two kernels' verdict files and the refined order-free closure rule. The coverage audit already found that rule SOUND.

**Levels and results**
- **L1** (decoupled certificates, both kernels complete): 19/21 constant and 185/190 moving orbits excluded. Open:
  - si 12: 34 multisets, 185 sign classes
  - si 20: 88 multisets, 632 sign classes
  - moving 4: 2; 111: 1; 120: 6; 138: 39; 185: 9 (multisets)
- **L2** (coupled certificates allowed): 19/21 constant and 188/190 moving excluded. Open:
  - si 12: 28 multisets, 137 sign classes
  - si 20: 72 multisets, 540 sign classes
  - moving si 4: 2 multisets, 7 sign classes
  - moving si 138: 11 multisets, 67 sign classes, all containing the hole cell 1e220e22
- **L3** (the earlier two-kernel criterion, round-1 merge cbdaffe): reproduced exactly as 175/190. The 15 open moving orbits are 4, 8, 30, 111, 112, 120, 123, 136, 138, 155, 166, 168, 182, 185 and 186; si 12 and si 20 are also open.
  - L3 uses the same criterion as L1. It differs only because round-2 certificates were verified after that snapshot, so it is a timing difference, not a change of criterion.
  - The earlier kernel-A-only lists are superseded by L1 and L2.
- **SI20**: si 20 is closed by the separate release (candidate).
  - I checked only that its 9 cells equal the merge's cells for si 20 (18 types, 1140 type multisets).
  - With L2 plus SI20, what remains is constant si 12 and moving si 4 and si 138.

**Cross-checks** (all pass, `problems: 0`)
- My both-kernels-complete job set equals the audit's aud_and_jobs.txt (6966 jobs); 0 jobs are complete in one kernel only.
- The L1/L2 open multisets equal OPEN_SET_R2.json and the audit's open lists.
- The sign classes equal open_signs.json.
- L3 equals the audit's reconstruction of the earlier state.
- The output is deterministic (two runs give identical hashes).

**Dependencies per orbit**
- si 155 needs triple-level certificates at L1; at L2 coupled pairs also suffice.
- si 111, 120 and 185 need the coupled rows.

**Obstacles per open orbit** (taken from the shard reports)
- si 12: exact witnesses, loose tilt-box enclosures, and the flt_lp "unbounded dual" crash, which left cpairs_12_0101-0102_pm not run.
- si 20: pair witnesses block only those pair jobs.
- si 4: compute time only.
- si 138: compute cost only.
- si 111 and si 120 at L1: exact decoupled ppp witnesses, so decoupled jobs can never close them.
- si 185 at L1: LP-feasible triples found in float discovery only.

E1 has 7 tilts above 1/64 (my own exact check), so it is outside C14. Bounds are unchanged: 461300/99853 < s_17 <= U.

Full report text (REPORT.txt; the harness refused .md):

# c14-residual-ledger: per-orbit C14 residual evidence ledger (A-20260923-007 rev 5)
STATUS: DONE 2026-09-24. Bookkeeping only; no new exclusion, no theorem promotion.

- **Claim:** none new. This is a ledger over:
  - c14r2-merge @ cff8876f (release team-a-c14r2-20260924)
  - c14-merge @ cbdaffe
  - the SI20 release team-a-si20-20260924
  - the coverage audit c14r2-coverage-audit (SOUND, read first). As it recommends, I cite r2_closure.json and OPEN_SET_R2.json, not the missing prelim file.
- **Label:** COMPUTED_RIGOROUS for the bookkeeping. Every exclusion is CONDITIONAL.
- **Domain:**
  - 17 closed unit squares in [0,L]^2 with L <= V = 11689/2500; interiors disjoint, boundary contact allowed.
  - Open chords and generic phases as in C14-TOK.
  - Exactly three unsigned tilts in (1/64, pi/4], with m in [1/128, 41422/100000] and both signs.
  - 21 constant orbits and 190 moving orbits.
- **Deliverables:**
  - LEDGER.txt
  - ledger.json (627ee0d1...)
  - ledger_jobs.json (c7bd9580...)
  - ledger_build.py (28f297a3...)
  - e1_check.py (f4403841...)

**Method**
- **Jobs:** 8606 summary records. Legacy producer regions (ix, iy) are read as (ix, '*', iy, '*').
- **Kernel B:** the round-2 views kB_out where present (2002 jobs). Otherwise the cbdaffe verify.json (6604 jobs), used only when the summary record and the certificate sha256 are unchanged.
- **Kernel A:** kA_out for singles and pairs; the non-author kc (last record) for triples and coupled levels.
- **Counting:** a job counts only if both kernels report it complete. That gives 6966 jobs, equal to the audit's set.
- **Cells:** from the cbdaffe verify.json, equal to every round-2 kernel-B view.
- **Closure rule:** an orbit is excluded if, for every multiset of three cells and every one of the 8 sign vectors, some nonempty sub-multiset has a counted job.
- **Levels:**
  - L1: decoupled levels only.
  - L2: all levels.
  - L3: round-1 jobs, both round-1 kernels, decoupled.
  - SI20: taken from the release, cells checked only.

**Results**

| level | constant excluded | moving excluded | open multisets (constant / moving) | open sign classes (constant / moving) |
|---|---|---|---|---|
| L1 | 19/21 | 185/190 | 122 / 57 | 817 / 415 |
| L2 | 19/21 | 188/190 | 100 / 13 | 677 / 74 |
| L3 | 19/21 | 175/190 | 253 / 1223 | 1772 / 8801 |

Per orbit (open multisets / sign classes; x = excluded):

| orbit | L1 | L2 | L3 | note |
|---|---|---|---|---|
| const 12 | 34/185 | 28/137 | 165/1140 | |
| const 20 | 88/632 | 72/540 | 88/632 | SI20: x |
| mov 4 | 2/7 | 2/7 | 59/452 | |
| mov 8 | x | x | 3/6 | |
| mov 30 | x | x | 165/1140 | |
| mov 111 | 1/8 | x | 7/52 | needs coupled rows |
| mov 112 | x | x | 2/16 | |
| mov 120 | 6/48 | x | 24/192 | needs coupled rows |
| mov 123 | x | x | 2/16 | |
| mov 136 | x | x | 50/371 | |
| mov 138 | 39/280 | 11/67 | 165/1140 | |
| mov 155 | x | x | 19/140 | needs triples at L1; mcpairs suffice at L2 |
| mov 166, 168, 182 | x | x | 165/1140 each | |
| mov 185 | 9/72 | x | 220/1760 | needs coupled rows |
| mov 186 | x | x | 12/96 | |

- **L3 versus L1:** L3 is the criterion reported earlier, and I reproduce it exactly. The difference from L1 comes only from round-2 certificates verified after that snapshot. It is a timing difference, not a change of criterion.

**Dependency status**
- Master-accepted: only the scoped C14-FOUND and the twelve orbit-20 point certificates.
- L1 is CONDITIONAL on:
  - C14-TOK: constant parts (c),(e),(g); moving parts (c),(e). Producers also cite (d), which c14-dep-audit found not needed.
  - C14X sections 1-4 and 6.
  - For si 155 and the si 4 reduction, also the triple-level semantics.
- L2 adds the coupled rows (DERIVATION.md, candidate).
- L3 is historical, with the same dependencies as L1.
- SI20 is CONDITIONAL on C14-FOUND, Lemma S2 (candidate) and the certificate premise.
- None of L1-L3 uses S1, S2, W+, the rank cut, WP147, CM9, F15, RC1, RP3/RP4, MP6/MP7, H16-R3 or EXT461.

**Remaining complement**
- At L2:
  - si 12: 28 multisets.
  - si 20: 72 multisets (closed only by the SI20 candidate).
  - si 4: {0e001e11, 0e111e22, 0e111e22}, one sign class (a-, h-, h+); and {0e111e11, 0e111e22, 0e111e22}, 6 sign classes.
  - si 138: 11 multisets (AEE, BDE, BEE, BEG, BEH, CDE, CEE, DEE, EEE, EEG, EEH).
- L1 adds si 12 (+6), si 20 (88), si 111 (1), si 120 (6), si 138 (39) and si 185 (9).

**Obstacles**

| orbit | obstacle |
|---|---|
| si 12 | exact witnesses; loose enclosures (floats, discovery only); flt_lp crash left cpairs_12_0101-0102_pm not run; 22 sign vectors need coupled triples |
| si 20 | pair witnesses block only those pair jobs; triples were never run |
| si 4 | compute time only |
| si 138 | compute cost only |
| si 111, 120 | exact ppp witnesses mean decoupled jobs can never close them |
| si 185 | LP-feasible triples found in float discovery only |

**Replay** (from the worktree root; python = /opt/homebrew/bin/python3)
- `python3 teams/team-a/runs/20260924-06/c14-residual-ledger/ledger_build.py` → `LEDGER BUILD PASS` (about 30 s)
- `python3 teams/team-a/runs/20260924-06/c14-residual-ledger/e1_check.py` → `E1 CONTROL PASS` (7 / 10 / 0)

**Disclosures**
- I did not re-run any Farkas arithmetic.
- I did not re-audit the foundations or the witnesses.
- I read aud_closure.py for information only.
- The builder does not re-hash certs/ on disk.

**Gap**
- Master acceptance of C14-TOK/C14X, the coupled rows, the triple semantics, Lemma S2 and the certificate premise.
- The residual orbits si 12, si 4 and si 138.
- G is unresolved.

## Exact statements

- **LEDGER-L1** [CONDITIONAL] (C14: 17 closed unit squares in [0,L]^2 with L <= 11689/2500; interiors disjoint; exactly three unsigned tilts in (1/64, pi/4]; open chords and generic phases; relaxation R14^X14 without coupled rows): Using only counted decoupled jobs (both kernels complete; 6966 AND-complete jobs in round 2), the refined order-free closure excludes 19/21 constant and 185/190 moving C14 orbits. Open: constant si 12 (34 multisets, 185 sign classes) and si 20 (88, 632); moving si 4 (2, 7), si 111 (1, 8), si 120 (6, 48), si 138 (39, 280) and si 185 (9, 72).
  Replay: /opt/homebrew/bin/python3 teams/team-a/runs/20260924-06/c14-residual-ledger/ledger_build.py
- **LEDGER-L2** [CONDITIONAL] (C14 as in LEDGER-L1, with the coupled rows added): Also allowing coupled certificates (cpairs, mcpairs, mctriples; kernel A is the non-author kc), the closure excludes 19/21 constant and 188/190 moving orbits. Open: si 12 (28 multisets, 137 sign classes), si 20 (72, 540), moving si 4 (2, 7) and moving si 138 (11, 67). Orbits 111, 120 and 185 close only with the coupled rows.
  Replay: /opt/homebrew/bin/python3 teams/team-a/runs/20260924-06/c14-residual-ledger/ledger_build.py
- **LEDGER-L3-RECONCILE** [COMPUTED_RIGOROUS] (bookkeeping over the round-1 verdict files): The earlier two-kernel criterion (round-1 merge cbdaffe, both round-1 kernels, decoupled) is reproduced exactly: 175/190 moving orbits excluded; the open orbits are the 15 moving orbits {4, 8, 30, 111, 112, 120, 123, 136, 138, 155, 166, 168, 182, 185, 186} with 1223 open multisets, plus si 12 (165) and si 20 (88). It uses the same criterion as L1 and differs only because of the round-2 certificates.
  Replay: /opt/homebrew/bin/python3 teams/team-a/runs/20260924-06/c14-residual-ledger/ledger_build.py
- **LEDGER-XCHECK** [COMPUTED_RIGOROUS] (file-level bookkeeping): My AND-complete job set equals the audit's aud_and_jobs.txt (6966 jobs), and 0 jobs are complete in one kernel only. The L1/L2 open multisets equal OPEN_SET_R2.json (AD, BD, AC, BC refined) and the audit's open lists. The sign classes equal open_signs.json. The si 20 cells equal the 9 CELLS of the SI20 closure.
  Replay: /opt/homebrew/bin/python3 teams/team-a/runs/20260924-06/c14-residual-ledger/ledger_build.py
- **E1-CONTROL** [COMPUTED_RIGOROUS] (archive/legacy_workspace/candidate_data.json, with the 60-digit decimals read as exact rationals): E1 at U has exactly 7 unsigned tilts > 1/64 and 10 tilts <= 1/64 (exact Fractions, 0 undecided), so E1 lies outside C14 and no C14 exclusion contains it.
  Replay: /opt/homebrew/bin/python3 teams/team-a/runs/20260924-06/c14-residual-ledger/e1_check.py

## Remaining gap

- Master acceptance of C14-TOK/C14X beyond the scoped C14-FOUND.
- Master acceptance of the coupled rows, the triple-level semantics, Lemma S2 and the SI20 certificate premise.
- The residual orbits const si 12, moving si 4 and moving si 138 (and si 20 at L1/L2 unless SI20 is accepted).
- The wording and registry repairs DEPMAP I5-I8.
- C14 covers only the exactly-three class. G is unresolved, and the bounds 461300/99853 < s_17 <= U are unchanged.
