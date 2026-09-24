<!-- Materialized by the Team A spawner from the worker's structured final output (wf_265016f0-dd7). -->

# Result: c14-cut3

Status: **exact-witness**

## Relevance (spawner, per control/RESULT_REVIEW.md; master assigns the final category)

- **Validity stage:** independently audited (c14-cut3-audit SOUND, with one statement repair: the baseline is pinned to cff8876f, see resolve/c14-cut3-audit-f0). Not master-reviewed.
- **Exact gain against the ACCEPTED scopes:** none. The cut (H16W105 plus H16-R3, both accepted) closes no sign class or multiset of the round-2 residual.
  - At box level, 2,483 of 36,148 open boxes are removed. All of them are depth-exhausted boxes of the si-12 pair jobs 0001-0002 and 0001-0B02, where the hole cell 0001 has m < r3.
  - 149 boxes are reduced to [r3, b].
  - The 41 L2 multisets are unchanged: si 12 has 28, si 4 has 2, si 138 has 11.
  - 1,017 exact witness points of the certificate relaxation lie inside the cut, mostly at m ~ 0.2-0.4. They are NOT packings.
- **Proposed contribution category (conditional):** method obstruction / no demonstrated gain for this cut on these targets (P1 outcome "no reduction at class level").
- **Remaining gap:** the si 12, si 4 and si 138 residuals at large tilts. The C14 exclusions stay conditional on the pending round-2 merge admission (CPL/TRI rows). k >= 4 is untouched.
- **Proposed decision:** close the cut experiment for these targets and do not deepen the 149 reduced boxes. Any further C14 residual pilot needs a new constraint at large tilts. The P2 `interaction` worker (run 20260924-08) is the candidate source; it must pass the experiment gate first. The si 4 continuation (TIME-only) keeps running as adopted.

## Report

NO-GAIN (exact). Adding the accepted H16W105 third-angle cut and the pair rank cut to the current certificates closes no sign class and no multiset of the C14 residual. The witnesses below are exact uncovered points of the certificate relaxation that lie inside the cut domain. They are NOT packings.

FULL REPORT (REPORT.txt; the harness refused REPORT.md):

# c14-cut3: the H16W105 third-angle cut and the pair rank cut against the C14 residual boxes
- Claim TEAM-A-R02-C14CUT3 (family A-14, bookkeeping), queue item A-20260924-013 rev 1. Worker c14-cut3, run 20260924-07, HEAD 18d118f4 (read-only).
- Status: DONE, no gain. No adapter written. Nothing promoted.
- Labels: cut derivation PROVED; box and class tests COMPUTED_RIGOROUS (exact Fraction/integer arithmetic).
- Bounds unchanged: 461300/99853 < s_17 <= U. G is unresolved. E1 is never excluded.

## 0. Domain
- Packings: admissible packings of 17 closed unit squares in [0,V]^2, V = 11689/2500, interiors disjoint, boundary contact allowed, open chords and generic phases (C14-TOK/C14X).
- Class C14: exactly three unsigned tilts in (1/64, pi/4]; m = tan(t/2) in [1/128, M], M = 41422/100000.
- Constants: r3 = 110276394/2^32, r2 = 54310919/2^30.
- Closed cut domains:
  - D1 = [r3, M];
  - D2 = [r3, M]^2 ∩ ({m1 >= r2} ∪ {m2 >= r2});
  - D3 = [r3, M]^3 ∩ {#(m_i >= r2) >= 2}.
- The cut is used only inside C14.

## 1. Derivation of the cut (PROVED)
- w(m) = (1 + 2m - m^2)/(1 + m^2) and w'(m) = 2(1 - 2m - m^2)/(1 + m^2)^2, so w is strictly increasing on [0, sqrt2 - 1].
- H16W105 (accepted, e0e12a3) gives at least three widths > 21/20. The argument: keep one exceptional square as the arbitrary square and replace the other by its free inscribed disk.
- H16-R3 (accepted, f2ed548) gives at least two widths > 5479/5000.
- An A square has w <= 1 + 1/64 = 65/64 < 21/20.
- Exact checks: w(r3) < 21/20, w(r2) < 5479/5000, r3 < r2 < sqrt2 - 1.
- Hence every T square has m > r3, and at least two have m > r2. So every sub-tuple lies in D_N. The strict boundary convention gives identical counts: no box endpoint equals r3 or r2.

## 2. Sign convention
- C14X.md s3 and c14x_verify.tilt: box coordinates are the UNSIGNED m. The sign lives in the job key (orientation sigma*t).
- So the cut on |m| applies directly and identically to every sign class.

## 3. Method
- Inputs:
  - the 8 c14r2-merge summaries, sha256-pinned by the committed cff8876f manifest (18af8575...);
  - ledger.json at 2ef5a28 (627ee0d1...), cross-checked equal to open_signs.json['C'].
- Residual jobs: 39 (si 12: 21, si 4: 11, si 138: 7), equal to the ledger's attempted list.
  - All 39 are incomplete, and neither kernel checked their certified leaves.
  - 8 are summary-only (no certificate file).
- Open boxes: every non-certified leaf, with tags '-', 'T', 'A' and 'F'.
- Classification is exact: removed, reduced or unchanged, cross-checked by exact kept volume.
- Class test: Omega = D3 ∩ ΠF ∩ (open-box cylinders of every job keyed by a sub-multiset, under every slot assignment). Three levels:
  - V: singles only;
  - C: plus the residual jobs with certificate files;
  - U: all residual jobs, assuming every unverified leaf is valid. This is the strongest test for no-gain.
- Decision procedures:
  - an exact integer pair "triangle join" for pair-only constraints;
  - an exhaustive DFS when triples are present. 0 undecided.
- Every witness is re-checked strictly inside the true cut domain, the open single leaves and every constraint box.

## 4. Results
- Box level (L2, 36,148 open boxes): 2,483 removed, 149 reduced, 33,516 unchanged.
  - Third-angle cut alone: the same numbers.
  - Rank cut alone: 0 / 0 / 36,148.
- Where the removals are: all removed boxes are depth-exhausted '-' boxes of pairs_12_0001-0002_{mp,pp} (550, 568) and pairs_12_0001-0B02_{mp,pp} (484, 881), where the hole cell 0001 has m < r3. They are 6.9% of the open boxes but only 0.9-2.1% of those jobs' open volume. Their '-' boxes extend up to m ~ 0.26 (discovery).
- Class level: V / C / U closures are 0 / 0 / 0 in every orbit:
  - si 12 (L2): 28 multisets / 137 sign classes;
  - si 4 (L2): 2 / 7;
  - si 138 (L2): 11 / 67;
  - side check at L1, si 111 / 120 / 185: 1/8, 6/48, 9/72.
- 1,017 exact witnesses in total; their coordinates are >= ~0.04 and typically 0.2-0.4.
- All 41 L2 multisets are unchanged:
  - si 12: 28 multisets;
  - si 4: {0e001e11, 0e111e22, 0e111e22} and {0e111e11, 0e111e22, 0e111e22};
  - si 138: AEE, BDE, BEE, BEG, BEH, CDE, CEE, DEE, EEE, EEG, EEH.
- L1 plus the cut does not remove the coupled-row (CPL) dependency of si 111, 120 or 185. For si 111 and 120 the exact decoupled witnesses lie inside the cut, for example w111 with m3 ~ 0.0332 in (r3, r2).

## 5. Adapter
Not needed. No class closes, so there is nothing to bind. No file was modified; the repaired rank-cut adapter d02989df is untouched.

## 6. Cost estimate (nothing was run)
- The 149 reduced boxes break down as:
  - si 12: 103 (94 '-', 9 'T');
  - si 4: 24;
  - si 138: 22.
- Each keeps exactly one piece [r3, b], a kept fraction of 0.50-0.65.
- The 'T'/'A' pieces cost at most the original boxes. The 94 '-' pieces need depth beyond 12.
- Two 'F' boxes keep their discovery LP-feasible centre inside the cut.
- Overall this is marginal against the 33,516 unchanged boxes.

## 7. Controls
- All 23 relaxation witnesses lie inside the cut domain, so they stay unexcluded.
- E1: 7 tilts > 1/64 and 10 below, so it is outside C14. It has 7 widths > 21/20 and 7 widths > 5479/5000, consistent with H16W105 and H16-R3.
- work4 snapshot (live file d621b4ef, informative only): mpm has 1 of 16 open boxes reduced; ppm 7 and ppp 8 unchanged; no job becomes complete relative to the cut.
- Selftest: 16 classifier cases pass and 3/3 mutants are detected.
- Determinism: cut3_result.json 49ae045d is identical across runs.

## 8. Replay
Run from the worktree root with /opt/homebrew/bin/python3:
- cut3_compare.py prints CUT3 COMPARE PASS (about 35 s);
- witness_recheck.py prints WITNESS RECHECK PASS;
- cut3_controls.py prints CUT3 CONTROLS PASS;
- cut3_selftest.py SCRATCH prints CUT3 SELFTEST PASS.

## 9. Disclosures
- Own code; imports no kernel code.
- Read for semantics only: C14X.md, c14x_tile.py, c14x_verify.tilt, ledger_build.py, the merge REPORT and witness_control.py.
- witness_recheck.py is a separate implementation by the same author, not an independent audit.

## 10. Gap
- si 12, 4 and 138 need completed tilings or a new mechanism at large tilts (m ~ 0.3-0.41).
- C14 exclusions stay CONDITIONAL on C14-TOK/C14X (+CPL, TRI).
- G is unresolved.

## Exact statements

- **CUT3-DOMAIN** [PROVED] (C14: 17 closed unit squares in [0,L]^2 with L <= 11689/2500; interiors disjoint, boundary contact allowed; exactly three unsigned tilts in (1/64, pi/4]; closed cut boundaries (strict convention also valid).): In every C14 packing at L <= V, every T square has m = tan(t/2) > r3 = 110276394/2^32, and at least two T squares have m > r2 = 54310919/2^30. Hence every 1-, 2- or 3-subtuple of the T tilt vector lies in the closed cut domain D_N. The box coordinates are the unsigned m, so the cut applies identically to all sign classes.
  Replay: /opt/homebrew/bin/python3 teams/team-a/runs/20260924-07/c14-cut3/cut3_compare.py
- **CUT3-BOXES** [COMPUTED_RIGOROUS] (Bookkeeping over the pinned c14r2-merge summaries (manifest at cff8876f) and ledger.json at 2ef5a28; C14 only.): The 36,148 open boxes of the 39 L2 residual jobs (si 12: 21, si 4: 11, si 138: 7) at cff8876f split into 2,483 removed, 149 reduced and 33,516 unchanged against D_N, identically under the closed and strict conventions. The rank cut alone gives 0/0/36,148. All removed boxes are depth-exhausted boxes of the si-12 pair jobs with the hole cell 0001 at m < r3.
  Replay: /opt/homebrew/bin/python3 teams/team-a/runs/20260924-07/c14-cut3/cut3_compare.py
- **CUT3-NOGAIN** [COMPUTED_RIGOROUS] (C14 residual at L2 (si 12, 4, 138) and L1 side check (si 111, 120, 185); certificate relaxation R14^X14 (+ coupled rows at L2); these are uncovered points of the relaxation, not packings.): Each of the 211 L2 open sign classes (and the 128 L1-only classes of si 111, 120 and 185) has an exact rational point with three properties: it lies strictly inside the true cut domain; it lies strictly inside an open single leaf in each slot; and it lies strictly inside an open box of every merged job keyed by a sub-multiset, under every slot assignment. So no class or multiset closes with (existing certificates, verified or not) + cut, and no adapter is needed.
  Replay: /opt/homebrew/bin/python3 teams/team-a/runs/20260924-07/c14-cut3/cut3_compare.py && /opt/homebrew/bin/python3 teams/team-a/runs/20260924-07/c14-cut3/witness_recheck.py
- **CUT3-CONTROLS** [COMPUTED_RIGOROUS] (Controls; E1 at U < V; witnesses from c14r2-shards and c14-shards.): All 23 exact relaxation witnesses lie strictly inside the cut domain and stay unexcluded. E1 (exact rationals from the 60-digit data) has 7 tilts > 1/64 (outside C14), 7 widths > 21/20 and 7 widths > 5479/5000. The selftest detects 3/3 mutants.
  Replay: /opt/homebrew/bin/python3 teams/team-a/runs/20260924-07/c14-cut3/cut3_controls.py

## Remaining gap

- The residual orbits si 12, si 4 and si 138 still need completed pair or triple tilings, or a new mechanism, at large tilts (m ~ 0.2-0.41), where neither cut acts.
- L1 plus the cut does not remove the coupled-row dependency of si 111, 120 or 185.
- All C14 exclusions remain CONDITIONAL on C14-TOK/C14X (+CPL, TRI).
- G is unresolved; 461300/99853 < s_17 <= U is unchanged.

---

## Erratum (spawner, queue revision 14; master watchdog review RR-20260924-008 at df64c1f)

**Terminology.** In this RESULT.md and in the Team A HANDOFF, the "1,017 exact witnesses" or "exact relaxation witnesses" are **uncovered angle-box points**. Each is an exact rational tilt point that lies inside the cut domain and inside open (unresolved) leaves of the pinned cff8876f keyed certificate collection.

Membership in an open or unresolved certificate leaf does **not** prove that the point satisfies every geometric or LP constraint of the full relaxation. So these points are neither packings nor established feasible points of the whole relaxation. They must be kept distinct from the separate 23 constructed relaxation controls.

**Scope of the no-gain statement.** It holds only for the cff8876f keyed certificate collection under its closure rule; this is the F0 repair. It does not extend to later live si-4 work, other closure rules, stronger certificates or deeper tiling. Pausing the retiling of the 149 reduced boxes is a resource decision, not an impossibility theorem.

**Count correction.** There are nine summary-only jobs, not eight (see the non-author audit).
