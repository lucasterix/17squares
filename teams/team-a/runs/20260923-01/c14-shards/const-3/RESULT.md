<!-- Materialized by the Team A spawner from the worker's structured final output (workflow run wf_eadb682e-59b). -->

# Result — c14-shard const-3

## Summary

Both structures in shard const-3 are closed. Structure 13 has holes {(0,1),(1,3)} and orbit size 8; structure 18 has holes {(0,1),(3,2)} and orbit size 4. My byte-identical copy of the producer's verifier c14x_verify.py (C14X_VERIFY_PROCS=2) reports VERIFY PASS: 312 jobs, 108 complete tilings, 0 failures, and structures 13 and 18 each have 0 open multisets. That removes all 76 multisets the producer left open (20 + 56). Pair certificates were enough; no triples were needed. In structure 13 the deciding job was pairs_13_001*-011*_pm. At depth 12 it stopped with 140 open boxes, none of them feasible at the centre tilt. Rerun at depth 16 it completes: 1143 boxes and 23,998 exact Farkas leaves. In structure 18 every pair of cells inside the same x-component closes for all sign combinations. Any three cells must put two in one of the two x-components, so every multiset closes. Pairs across components are LP-feasible at a centre tilt but are not needed. The result is COMPUTED_RIGOROUS and CONDITIONAL on C14-TOK (e),(g) and on C14X.md sections 1-4. No producer code was changed. The summary files were copied rather than hard-linked so that runs could not overwrite the producer's files.

## Report

# C14 shard const-3 (constant-hole structures si = 13, 18) -- Team A run 20260923-01, wave 6
(The harness refused a REPORT.md write, so the report is in SHARD.txt. It has the same content as below, plus a reproduction section and a log.)

STATUS: FINISHED. Both structures are CLOSED; the verifier's closure has 0 open multisets for each.

- Claim ID and family: this shard adds to TEAM-A-R03-C14X-CONST (family A-14). Its own claim.json is TEAM-A-R02-C14X-CONST-S3, status candidate, for c14-merge.
- Producer and immutable input:
  - Producer: worker c14-shards/const-3.
  - Inputs: the code and certificates of c14-struct-decide at 08b11ad. The certificates are local and pinned in LARGE_CERT_MANIFEST.json.
  - Nothing is committed; the spawner commits.
- Status: candidate. My byte-identical copy of the producer's verifier replayed the certificates exactly: VERIFY PASS, 0 failures. No non-author audit yet; c14-merge runs the kernel of xaudit-c14-struct-decide.
- Label: COMPUTED_RIGOROUS, CONDITIONAL on two things:
  - TEAM-A-R02-C14-TOK (e),(g): a candidate, audited SOUND by xaudit-fourteen-core, NOT master-accepted.
  - The proofs in C14X.md sections 1-4: Lemma W14, Theorem X14, the typing lemma, sub-labels, poke rows, separating-axis rows and the sign-wise pigeonhole. Audited SOUND by xaudit-c14-struct-decide, not master-accepted.

## Exact statement

Domain:
- Admissible packings of 17 closed unit squares in [0,L]^2 with L <= V = 11689/2500. The container is enlarged to [0,V]^2.
- Interiors disjoint, boundary contact allowed, open chords, generic phases.
- EXACTLY three unsigned tilts lie in (1/64, pi/4]. Both signs are covered, with m = tan(t/2) in [1/128, 41422/100000].
- The fourteen other squares have tilt <= 1/64.
- The missing multisets K and Lambda of the fourteen near-axis cores are constant on generic phases (class C14^c).
- The condition t_max > 8.03 deg is not used.

Claim: no such packing has its hole set in the dihedral orbit of:
- si 13: {(0,1),(1,3)}, orbit size 8;
- si 18: {(0,1),(3,2)}, orbit size 4.

If c14-merge confirms, this raises the excluded constant orbits from the producer's 13 to 15 of 21. That is 78 + 12 = 90 of the 120 hole pairs.

Dependencies:
- Used: C14-TOK (e),(g) (candidate); C14X.md sections 1-4 (candidate, adversary SOUND); FOURTEEN Lemmas chord, core and gapm (re-derived in C14X.md).
- NOT used: RP3 and RP4 (Team-A-audited SOUND, not master-accepted), MP6/MP7 (unaudited), STRUCT, RP4O1, SC1, TA1, FF1.

## Proof / certified construction

The relaxation is R14 ^ X14 exactly as in C14X.md section 3, with decoupled rows (plus one coupled job). Leaves are exact interval Farkas certificates. The closure is the sign-wise pigeonhole of section 4, which the verifier recomputes from verified jobs only.

**si 13.** The cells are:
- 000*: hole (0,1);
- 011*: hole (1,3);
- 001*: the column-0 zone in the row-3 y-component;
- 0B1*: spanning columns 0 and 1, row-3 y-component;
- 010* and 0B0*.

Singles:
- 010* and 0B0* close for both signs.
- 001* and 0B1* close for sign m. For sign p each has one open box, 39.94-45 deg.

Pairs that close:
- 000*-000* and 011*-011*: all four signs each.
- 001*-001*, 001*-0B1* and 0B1*-0B1*: pp.
- 011*-0B1*: pp and mp.
- 001*-011*: pp and pm.

The deciding job was pairs_13_001*-011*_pm:
- At depth 12 it stopped with 140 open boxes, none flagged as feasible. The 001* tilt was 42.42-45 deg and the 011* tilt 0.895-1.53 deg.
- Rerun at depth 16 it is complete: 8 F-domain initial boxes, 1143 boxes, 23,998 leaves, 212.7 s.
- This closes the last multiset, {000*,001*,011*}.

The pairs 000*-001*, 000*-0B1* and 000*-011* are LP-feasible at a centre tilt. That is a discovery result only; they are not used.

**si 18.**
- There are two live x-components: left [0, 1.71864], which meets C_0, and right [2.95696, V], which meets C_3.
- There is one live y-component, [0.99213, 3.68348], which meets C_1 and C_2 (labels 1, 2 and B).
- The six cells are 0*01 (hole (0,1)), 0*02, 0*0B, 1*01, 1*02 (hole (3,2)) and 1*0B.

Mechanism:
- Every pair of cells in the same x-component closes for all four sign combinations. That is 12 cell pairs with repetition, 6 per side. Each sign combination has a complete verified job or a complete single.
- Any three cells put two in the same x-component, so all 56 multisets close.
- Pairs across the two components are LP-feasible at a centre tilt, so they never close on their own. Triples were not needed.

The per-multiset table is in logs/closure_explained.txt: 76 multisets, all closed.

## Verified numbers

The verifier ran on my certs/ and reported "jobs verified: 312, complete tilings: 108, failures: 0", VERIFY PASS, and 0 open multisets for structures 13 and 18.

| structure | level | jobs | complete and checked | leaves | min normalised margin |
|---|---|---|---|---|---|
| 13 | pairs | 23 | 15 | 695,371 | 3.4e-8 (exact, > 0) |
| 13 | cpairs | 1 (pp, redundant) | 1 | 20,022 | — |
| 18 | pairs | 84 | 48 | 1,661,330 | 4.3e-8 |

- All 204 singles jobs were re-verified from the hard links, because they define the F-domains.
- The other 19 structures show open multisets in my verify.json only because their pair certificates are not in this shard.

## Setup and deviations (all disclosed)

- **Code.** 15 files copied byte-identically; COPIED_SHA256.txt matches the producer's hashes. No producer code was changed, and the certificate format is unchanged.
- **Hard links.**
  - The 204 singles files in certs/ are hard links; their sha256 match the manifest, 205/205 including singles_summary.json.
  - The summary JSON files were COPIED, not linked. c14x_run.py and c14x_verify.py rewrite the summary files and verify.json in place with open(...,"w"), so a hard link would overwrite the producer's files.
  - The producer's summaries and verify.json still match the manifest.
- **Work list.** `--todo` was not used for pairs. In the producer's driver it makes 3-region jobs, which only fits triples. Instead my helper make_select.py wrote the 31 sub-pairs of the open multisets for `--select`.
- **Rerun.** I moved the depth-12 incomplete entry of pairs_13_001*-011*_pm from my pairs_summary.json into logs/pairs_13_bc_pm_depth12_incomplete.summary.json, so that the driver would rerun it at depth 16.
- **Coupled run.** In the coupled cpairs run of 001*-011* at depth 14, the pp job completed and is kept. I killed the pm job once the decoupled job had closed; it left no summary entry and no file.
- **Aborted and incomplete jobs.** Their cert files are empty and the verifier does not use them.
- **Controls.**
  - c14x_controls_shard.py differs from the producer's script only in the repository-root path (logs/controls_shard.diff).
  - Result: CONTROLS PASS. E1 at U and Team B's E1 at V have 10 near-axis squares, so they lie outside C14 and nothing here excludes E1.
  - w14_struct.py reruns with W14_STRUCT PASS and an identical w14_struct.json hash.
- **Hashes and resources.** CERTS_SHA256.txt has 112 entries. At most 2 worker processes ran at a time; wall time was about 1.5 h.

## Reproduction

Run from c14-shards/const-3/ with /opt/homebrew/bin/python3.

1. `python3 make_select.py ../../c14-struct-decide/certs/verify.json 13,18 select_pairs.json`
2. `C14X_JOB_SECONDS=3600 python3 c14x_run.py pairs --labels --fdomain --same-first --select select_pairs.json --only 13,18 --procs 2 --batch 1 --depth 12`
3. Drop the entry pairs_13_001*-011*_pm from certs/pairs_summary.json, then run `C14X_JOB_SECONDS=7200 python3 c14x_run.py pairs --labels --fdomain --select select_13_bc.json --only 13 --procs 1 --batch 1 --depth 16`
4. `C14X_VERIFY_PROCS=2 python3 c14x_verify.py`. Expected: VERIFY PASS, 0 open multisets for 13 and 18. It took about 16 min at load 29.
5. `python3 explain_closure.py`

Scope: the tilt boxes are covered as a continuum, never by samples. Every leaf is checked in exact Fraction arithmetic. Floats appear only in the simplex that proposes multipliers and in the discovery feasibility test.

## Adversarial checks

- A non-author kernel is still pending; c14-merge runs it. My replay uses the producer's own verifier, so it is arithmetic, not an independent analytic audit.
- Negative control: E1 is outside the class.
- Non-vacuity: the hole-hole and cross-component pairs are LP-feasible, so the relaxation is not empty for these structures.
- Vulnerable steps:
  - C14-TOK (e),(g).
  - The typing lemma: each fat interval lies in one live x-component. The si 18 pigeonhole depends on it.
  - The depth-16 si 13 leaves, with the 011* tilt near 1/64 and the 001* tilt near 45 deg.

## Remaining gap

- Nothing remains in this shard.
- Overall, still open: the other constant orbits and the moving-hole patterns (other shards), the non-author re-verification in c14-merge, and master acceptance of C14-TOK and C14X.md.
- Nothing here proves G, changes 73/16 or touches E1.

## Per structure

- si 13: closed (open 0) none. At depth 12, pairs_13_001*-011*_pm was limited by depth (140 open boxes, none feasible). At depth 16 it is complete (1143 boxes, 23,998 leaves).
- si 18: closed (open 0) none. All 12 same-x-component cell pairs close for all signs, and pigeonhole over the two x-components closes all 56 multisets. Cross-component pairs are LP-feasible but not needed.

## Verifier

My byte-identical copy of c14x_verify.py (C14X_VERIFY_PROCS=2) ran on c14-shards/const-3/certs and reported VERIFY PASS: 312 jobs verified, 108 complete tilings, 0 failures. Structures 13 and 18 each have 0 open multisets. Minimum normalised Farkas margins are 3.4e-8 (si 13) and 4.3e-8 (si 18), exact and positive. si 13/18 pair leaves checked: 2,356,701 (2,547,812 leaves in total, including all singles). Output is in certs/verify.json and logs/verify.log.

## Code changes

No producer code was changed; all 15 copied files are byte-identical (COPIED_SHA256.txt). c14x_controls_shard.py differs from c14x_controls.py in one line only: ROOT takes one more '..' because my directory is one level deeper (logs/controls_shard.diff). It was used only for the controls replay, not for any certificate. New helpers of my own (planning and explanation only, not evidence): make_select.py, plan_closure.py and explain_closure.py. Data edit: I moved the depth-12 incomplete entry of pairs_13_001*-011*_pm out of my own copied certs/pairs_summary.json and into logs/, so that it could be rerun at depth 16.

## Witnesses

- No exact R14 ^ X14 witness was found. The cross-component pairs of si 18, and the pairs 000*-001*, 000*-0B1* and 000*-011* of si 13, are LP-feasible at centre tilts in float discovery only, and are not used. They are two-square relaxation points, not packings, and not exact witnesses.

## Resume

`Nothing left to resume. Verify-only replay: cd /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/c14-shards/const-3 && C14X_VERIFY_PROCS=2 /opt/homebrew/bin/python3 c14x_verify.py`
