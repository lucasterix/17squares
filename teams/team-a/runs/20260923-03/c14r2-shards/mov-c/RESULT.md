<!-- Materialized by the Team A spawner from the worker's structured final output. -->

# Result — c14r2 shard mov-c

## Summary

Shard mov-c: both of my structures now close in the producer kernel's check. si 182 closes with decoupled certificates alone (165 open multisets -> 0). si 185 closes (220 -> 0) only with 36 coupled mcpairs jobs; without them, 9 multisets of the form {a_i, x, b1} stay open. My byte-identical c14x_verify.py (sha256 930223c9...) on certs/ gave VERIFY PASS: 434 jobs, 390 complete tilings, 0 failures. The non-author kernel A was not run, and it cannot check coupled rows until c14r2-kernelA-coupled delivers its extension. Everything is CONDITIONAL on C14-TOK (c),(d),(e) and C14X.md (candidates, not master-accepted); si 185 also depends on the coupled rows being valid on moving patterns, which I re-derived myself in REPORT.txt. No producer code was changed. Float discovery was used only to plan; no exact feasible R14^X14 point was found. E1 has 7 tilts > 1/64 (exact), both at U and in Team B's rational packing at V, so it lies outside C14.

## Report

# c14r2-shards/mov-c -- C14 round 2, moving-hole structures si 182, 185 (Team A run 20260923-03)
(The harness refused REPORT.md, so this is REPORT.txt. Progress log: SHARD.txt.)

- Claim ID / family: contributes to TEAM-A-R02-C14X-MERGED / TEAM-A-R03-C14X-MOVE (family A-14). No new claim id.
- Immutable input: commit cbdaffe.
  - certs/ holds 96 hard links from c14-merge/certs; all match MERGED_CERT_MANIFEST.json (LINKED_SHA256.txt).
  - The code is a byte-identical copy of c14-struct-decide @ 08b11ad, checked with git show (COPIED_SHA256.txt).
  - Verifier sha256: 930223c9ba380043789804ce47b6dc8e85037a5cb12d42f816cad0567faaf2ae.
- Status: candidate evidence, COMPUTED_RIGOROUS and CONDITIONAL.
  - si 182: CLOSED, decoupled certificates only.
  - si 185: CLOSED only with coupled (mcpairs) certificates. The decoupled-only closure leaves 9 multisets open.
  - Only the producer kernel (my byte-identical c14x_verify.py) has checked these certificates. Non-author kernel A was NOT run.
    Coupled rows can be checked by a non-author kernel only after c14r2-kernelA-coupled delivers.
- Domain:
  - admissible packings of 17 closed unit squares in [0,L]^2 with L <= V = 11689/2500, treated in [0,V]^2;
  - interiors disjoint, boundary contact allowed, open chords, generic phases (C14-TOK);
  - EXACTLY three unsigned tilts in (1/64, pi/4], m = tan(t/2) in [1/128, 41422/100000], both signs;
  - Lemma M pattern si:
    - 182: chain V column 1, rows 1-2; fixed hole (0,0);
    - 185: chain V column 1, rows 1-2; fixed hole (2,0).
  - t_max > 8.03 deg is not used.
- Dependencies:
  - TEAM-A-R02-C14-TOK (c),(d),(e): candidate, audited SOUND, NOT master-accepted.
  - C14X.md ss1-4 and s6 (TEAM-A-R03-C14X-W14/-MOVE): candidates.
  - For 185 only: the coupled rows (ch, coupled TC, lc/hc) on moving patterns; my own derivation is below.
  - Not used: RP3/RP4 (Team-A-audited, not master-accepted), MP6/MP7 (unaudited), TEAM-A-R01-STRUCT, TEAM-A-R01-RP4O1, SC1, TA1, FF1.

## Result

- VERIFY PASS on certs/: 434 jobs, 390 complete tilings, 0 failures (logs/verify_final2.log).
- closure_moving: si 182 has 0 open (was 165); si 185 has 0 open (was 220).
- closure_split.py (the verifier's own closure_of on the verified records):
  - all records: {182: 0, 185: 0};
  - mcpairs removed (decoupled only): {182: 0, 185: 9}. The 9 are {a_i, x, b1} with:
    - a_i in {0e110e00, 0e110e11, 0e110e01};
    - x in {0e111e22, 0e221e22, 0e121e22};
    - b1 = 0e220e00.
- Load-bearing coupled jobs: the 36 mcpairs jobs of {a1,a2,a3} x {a4,b4,c4}, all four signs.

**Statement (CONDITIONAL; COMPUTED_RIGOROUS).**
- (182) No admissible packing in the domain realises pattern 182. Decoupled certificates only.
- (185) No admissible packing in the domain realises pattern 185. This also needs the coupled rows on moving patterns.
  Without them, the 9 multisets above stay open.

**Proof.** It follows the C14X.md s4 sign-wise pigeonhole, with the closure recomputed by the verifier from checked certificates.

Cell names: a1=0e110e00 a2=0e110e11 a3=0e110e01 a4=0e111e22 b1=0e220e00 b2=0e220e11 b3=0e220e01 b4=0e221e22 c1=0e120e00 c2=0e120e11 c3=0e120e01 c4=0e121e22. For 182, H = 0e000e00.

- **182.**
  - Singles close the three y-band-2 cells.
  - All 9 same-cell pairs are complete, and so are all 28 pairs among the 8 non-H open cells.
  - The unclosed pairs therefore form the star at H, which is triangle-free. So every multiset contains a closed pair.
- **185.**
  - The 12 same-cell pairs were closed in round 1.
  - Decoupled pairs closed now:
    - within Z = {b1,b2,b3,c1,c2,c3} (15);
    - within X = {a4,b4,c4} (3);
    - among a1..a3 (3);
    - a_i x {b2,b3,c1,c2,c3} (15).
  - Coupled pairs closed: {a1,a2,a3} x X.
  - The unclosed graph is X x Z together with b1-{a1,a2,a3}. It is triangle-free:
    - a triangle inside X x Z would need an edge inside X or inside Z, and those are closed;
    - a triangle through b1-a_i would need a_i-a_j (closed), a_i-x (coupled) or a_i-z (closed).

**My derivation that the coupled rows hold on moving patterns** (not an independent kernel).
- **Shared variables.** Each token is one actual A square. Its core centre is fixed by the packing and lies in its pattern W14 box, so one shared variable per token is valid.
- **ch rows.** This is W2 between any two A squares with |dY| <= d. Ordered x-boxes fix the sign, so X_b - X_a >= sigma0.
- **Coupled TC rows.** This is the separating axis between T_i and the closed core of the token.
- **lc/hc rows.**
  - Suppose exactly 4 cores are guaranteed to meet the lines just outside E, and their boxes are ordered.
  - If j of the core chords lie below the T chord, then the T chord lies in [j, j+gamma].
  - The windows are disjoint because gamma < 1, so j equals the window option m.
  - Taking the limit at E, with the poke strict, gives the lc/hc rows.
- The argument uses only token boxes. The remaining audit item is a non-author kernel for coupled rows.

## Reproduction (in mov-c/, /opt/homebrew/bin/python3)

- **Baseline.** `C14X_VERIFY_PROCS=2 python3 c14x_verify.py certs` gave PASS on 96 jobs, with 165 and 220 open.
- **Discovery (floats, not evidence).** `discover.py 182|185 [--coupled]` and `discover3.py`.
- **Stage 1 (decoupled).** `C14X_JOB_SECONDS=600 python3 c14x_run.py mpairs --fdomain --same-first --select sel_s1_decoupled_nonF.json --only 182,185 --procs 1 --depth 12`, then:
  - sel_s1b.json (1 proc, 600 s);
  - sel_s1c.json (2 procs, 900 s, --only 185).
- **Stage 2 (coupled).** `C14X_JOB_SECONDS=900 python3 c14x_run.py mcpairs --fdomain --select sel_s2_coupled.json --only 185 --procs 1 --depth 12`, then sel_s2b_coupled.json.
- **Stage 3 (decoupled).** `C14X_JOB_SECONDS=900 python3 c14x_run.py mpairs --fdomain --select sel_s3_az.json --only 185 --procs 2 --depth 12` completed 60 of 60 jobs.
- **Final checks.** `C14X_VERIFY_PROCS=2 python3 c14x_verify.py certs` gave PASS, 434/390/0. Then `python3 closure_split.py`, `python3 e1_control.py` (E1 CONTROL PASS) and `python3 hashes.py`.

**Counts.**
- New jobs:
  - 157 mpairs for 182 (156 complete);
  - 144 mpairs for 185 (all complete);
  - 37 mcpairs for 185 (36 complete).
- Leaves in complete jobs: mpairs 3,994,557; mcpairs 33,462.
- Minimum normalised margins: 5.66e-8 (mpairs) and 4.2e-4 (mcpairs).
- Two jobs are incomplete and unused:
  - mpairs_182_0e000e00-0e110e00_pp;
  - mcpairs_185_0e111e22-0e220e00_pp.

**Hashes.**
- certs/verify.json: b3daf34bff0a2cc642d1b67d795828b8d144b4ee6d0dc0a27dfd001f25c38fc3.
- certs/mpairs_summary.json: 24c0d124...
- certs/mcpairs_summary.json: b3d93866...
- certs/msingles_summary.json: cb14d398... This is filtered from the merged summary bf98a49f..., which matches the manifest.
- closure_split.json: 9988448d...
- NEW_CERTS_SHA256.txt lists 342 files (30.4 MB). The certificates are kept local.

## Adversarial checks and disclosures

- **Code and data handling.**
  - No producer code was changed, and the round-1 speed-ups were not used.
  - Helper scripts are information only.
  - Summaries are filtered copies, which the verifier re-checks.
- **Killed drivers.** I killed three drivers to change priorities (s1, s1b, s2). Killed jobs leave no files or records, and I checked there are no orphans.
- **Float discovery.** The 'F' results are not witnesses.
  - Decoupled triples {a_i, x, b1} are LP-feasible at centre tilts. That is HEURISTIC evidence that the 9 multisets need coupled mode.
  - No exact feasible point of R14^X14 was found.
- **Controls.**
  - E1 at U and Team B's rational packing at V (49d4f23) both have 7 tilts > 1/64, so both lie outside C14.
  - PAIR-WITNESS, N1, s' and NCORE_r1 were not re-checked; their status is inherited.
- **Resources.** At most 2 of my compute processes ran at once. The load average on the shared machine was about 55-60.

## Remaining gap

- Merged moving count: 177/190. That is 176 with decoupled-only kernels, plus 185 conditional on the coupled rows.
- Still needed:
  - a kernel-A replay of the new decoupled certificates;
  - a non-author check of the 36 load-bearing mcpairs jobs (c14r2-kernelA-coupled);
  - master acceptance of C14-TOK and C14X.
- G is untouched. The lower bound stays 73/16.

## Resume

Nothing remains to run. Replay: `cd teams/team-a/runs/20260923-03/c14r2-shards/mov-c && C14X_VERIFY_PROCS=2 /opt/homebrew/bin/python3 c14x_verify.py certs && /opt/homebrew/bin/python3 closure_split.py && /opt/homebrew/bin/python3 e1_control.py`

## Per structure

- si 182: closed (open 0) none; decoupled mpairs only (producer kernel verified; kernel A replay pending in merge)
- si 185: closed (open 0) closure uses 36 coupled mcpairs jobs ({a1,a2,a3}x{a4,b4,c4}); decoupled-only closure leaves 9 multisets {a_i,x,b1}; coupled rows await non-author kernel (c14r2-kernelA-coupled)

## Verifier

Byte-identical c14x_verify.py (sha256 930223c9...) on mov-c/certs with C14X_VERIFY_PROCS=2: jobs verified 434, complete tilings 390, failures 0, VERIFY PASS (11:58 wall). closure_moving: si 182 open 0, si 185 open 0. Decoupled-only (closure_split.py): 182 open 0, 185 open 9. certs/verify.json sha256 b3daf34bff0a2cc642d1b67d795828b8d144b4ee6d0dc0a27dfd001f25c38fc3.
