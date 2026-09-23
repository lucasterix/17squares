<!-- Materialized by the Team A spawner from the worker's structured final output (workflow run wf_3a606e0d-7ea). -->

# Result — closure-v2-check (non-author)

## Summary

I checked FIFTEEN_CORE_CLOSURE_v2.tex, claim_v2.json and CHANGES.md against the pinned v1 (7bac6d4, sha256 c3809c47...). v2 is a faithful documentary repair. Every listed repair is applied, every change maps to a listed finding, there is no mathematical change and no status is upgraded. The LaTeX is structurally sound. No TeX engine is available, so v2 was checked structurally, not compiled.

FULL REPORT (REPORT.md, verbatim):

# closure-v2-check: non-author check of FIFTEEN_CORE_CLOSURE_v2 (Team A run 20260923-03)

## Claim or experiment
- Object: teams/team-a/runs/20260923-03/closure-v2/FIFTEEN_CORE_CLOSURE_v2.tex (sha256 c6eac1a3ce861d96...), claim_v2.json and CHANGES.md.
- Reference: the pinned original teams/team-a/runs/20260923-01/closure-writeup/FIFTEEN_CORE_CLOSURE.tex at 7bac6d4 (sha256 c3809c47c0e61327...).
  - The working-tree v1 is byte-identical to git show 7bac6d4 (verified).
  - The v1 claim.json is also unchanged (9288aa38...).
- Claim ID: TEAM-A-R02-FIFTEEN (candidate). I did not author v1, v2 or any route.
- Status of this check: complete. No new mathematical claim.
- Domain of the underlying claim, unchanged in v2:
  - For every L <= V = 11689/2500, no admissible packing of 17 closed unit squares in [0,L]^2 has at least 15 unsigned tilts <= 1/64 rad.
  - Admissible means disjoint interiors, contact allowed and unrestricted rotation.
  - Chords are open and empty on supporting lines. The windows H_m are closed. Generic phases avoid core endpoints.
  - Nothing is claimed for L > V. It is not a lower bound for s_17; the recorded bound stays 73/16.
- Dependencies of the claim, unchanged:
  - TKPG and the TA1 steps: shared, inherited-audited.
  - SC1, packing => R and T1.
  - STRUCT: candidate; used by Route I-X only.
  - AH1 and CF1: Route III only.
  - Not used: RP3/RP4, MP6/MP7 and CM9 (Team-A-audited SOUND, not master-accepted); WP147, RC1 and the admission prototype.
- No TeX engine is available. I checked the LaTeX structurally only, with my own checker; it is not derived from check_v2.py.

## What I did (own derivations and own code)

1. Full diff v1 -> v2 (diff, and diff_map.py with difflib).
   - 26 hunks; the V0 author/date change counts as two. Every hunk maps to a listed change; 0 are unmapped.
   - All 24 theorem-like environments of v1 are byte-identical in v2. The one exception is lem:gaps, which differs only by the D1 braces.
   - The only new environment is Remark rem:F1.
   - The verbatim hash appendix is byte-identical. No fraction of v1 disappears; the only "new fractions" are the counts 6/6 and 5/5.

2. Structural checker tex_struct.py. It checks:
   - brace balance;
   - the first-unbraced-] rule for optional arguments of \begin{env}[..], \item[..] and \section[..], and the \\[ pitfall;
   - environment nesting;
   - $ and \[ \] math balance per paragraph;
   - bare _ ^ # & in text;
   - that labels are unique and every \ref is defined.

   Results:
   - v1 fails with exactly one error, the D1 bracket at line 184. This is the positive control.
   - v2 passes (STRUCT OK): 1505 lines, 38 labels, 29 refs, 62 environments and 46 optional arguments checked.
   - struct_controls.py: all 7 mutations of v2 are detected, and the column counts of all 6 tables are consistent.

3. I re-derived the new wording.
   - T1(C2): the chord length of int Q along parallel lines is lower semicontinuous, not continuous. The example Q=[0,1]^2 with vertical lines at x=1 is correct.
   - T1-b: "the chord lies in one H_m" is equivalent to "the chord misses the open set B", because [0,V] minus B is the union of the closed, separated windows H_m.
     - So gap violations happen on open sets of lines.
     - Sum violations are open by lower semicontinuity.
     - An open set contains a generic probe. Continuity is really not used.
   - T1-c: at a strict poke the chord endpoints are affine in the position of the line. Correct.
   - T3: the limit is taken from lines just outside the end. Correct.
   - T4: the inclusion direction is now correct.
   - T2: t2_pairs.py enumerates the pairs of non-shared failures that break every route. There are exactly 8, the same as v2's list.

4. Provenance.
   - own_canon.py, my own implementation of Team B's canonical-digest convention:
     - calibration 36/36;
     - manifest 38/38;
     - equal to Team B's regen_R_hashes.json at ac19a81, 36/36.
   - pin-route2 matches v2:
     - 24 files;
     - certs/ 6/6 COMPLETE, 3,086,627 leaves (the per-file counts sum to this);
     - certs_full 5/5, 2,756,014 leaves;
     - patch INCOMPLETE, 230 boxes.
   - pin-route3 matches v2:
     - 41 files;
     - B1 VALID, 1,236 tasks and 3,206,184 leaves;
     - B0 VALID, 7,267 tasks and 16,750,399 leaves;
     - the negative control fails the tree check, as it must.
   - Team B AUDIT.md (9bb200c, unchanged at ac19a81; v1 at 3952f75 = 7bac6d4): every number and verdict that v2 quotes matches.
   - commit_cites.py: 16/16 cited RESULT files were first added at the cited commits.
   - I re-read the verdicts in each RESULT.json.
   - For information only, I ran an unmodified copy of rs_constants.py: RS-CONSTANTS PASS (228 checks).

5. claim_v2.json.
   - Unchanged: id, family, status (candidate), label, statement, domain, dependencies, routes, certificate_set_digests, input_commit and route_audits.
   - Changed as briefed: producer_commit 7bac6d4; independent_audit, an array of 11 entries; the robustness list, now 8 pairs; the D4 wording; remaining_gap.
   - New: version, version_note, supersedes (the sha256 values match) and cross_team_findings_F1 (not adopted).

6. A scan of every added line finds no upgrade of a label, status or scope. I-X stays CONDITIONAL on STRUCT, and v2 is still not master-accepted.

7. E1 control (e1_outside.py, exact): L < V, and 7 squares have tilt > 1/64. E1 is therefore outside the class, and v2 does not exclude it.

## Verdicts
All SOUND:
- V0 and V1;
- D1;
- D2 (T1-a, T1-b, T1-c);
- T2, T3 and T4;
- CONSTANTS-a and CONSTANTS-b;
- CERT-PROVENANCE (PROV-I, II, III, III-b, R, A);
- D3 and D4;
- F1-a and F1-b;
- the audit record (AUD-a to AUD-d, STAT);
- no mathematical change; no status upgrade;
- LaTeX structure (structural check only).

Notes. None is load-bearing:
- (i) The manifest note "Adversaries pinned the same hashes" in run-01 LARGE_CERT_MANIFEST.json is false for Route II. Correcting it is outside v2's scope. v2 does not repeat the note and states the true pins.
- (ii) claim_v2 coverage_gain has redundant wording: "...non-author verifiers and separate non-author adversaries".
- (iii) The independent_audit array omits the fresh audits of inputs (chain-audit-tkpg-ta1, sc1-audit, adversary-struct and its resolver, verify-x5-repair). They are listed in dependencies and in the TeX audit record.
- (iv) The audit record omits xaudit-joint-lp-decide's sixth SOUND item, the s' witness.

## Reproduction (from the worktree root, /opt/homebrew/bin/python3)
| command | expected |
|---|---|
| `tex_struct.py <v1> <v2>` | v1: one error at line 184; v2: STRUCT OK |
| `struct_controls.py` | CONTROLS PASS |
| `diff_map.py` | DIFF MAP PASS |
| `t2_pairs.py` | T2 EIGHT PAIRS MATCH |
| `commit_cites.py` | COMMIT CITES OK |
| `own_canon.py` | OWN CANON PASS |
| `e1_outside.py` | E1 OUTSIDE CLASS |
| `info_copies/rs_constants.py` (information only) | RS-CONSTANTS PASS (228 checks) |

Disclosure: I read but did not run or import check_v2.py, make_v2.py or canonical_compare.py.

## Remaining gap
- Compilation with a real TeX engine.
- Optional notes (i) to (iv).
- Master review of TEAM-A-R02-FIFTEEN, and the master's decision on F1.
- G is unresolved, the recorded bound is 73/16, and E1 is untouched.

## Overall

SOUND. v2 is a faithful documentary repair of v1. Every listed repair is applied, every diff hunk maps to a listed finding, and there is no mathematical change or status upgrade. The LaTeX is structurally balanced but was not compiled. Four optional bookkeeping notes remain, none load-bearing.

### V0/V1 (version identification, Team B compile note, Version-2 paragraph) — SOUND

Accurate. Team B compiled v1 with only D1 applied: 0 errors and 0 undefined references (AUDIT.md sec. 6 at 9bb200c, unchanged at ac19a81). The v2 and v1 pins are stated correctly.

### D1 (optional argument of lem:gaps) — SOUND

The brief's exact text is applied. My own checker flags v1 line 184 (positive control) and finds no other unbraced ] in any optional argument of v2 and no \\[ pitfall.

### D2/T1 (T1-a C2, T1-b Prop. R sketch, T1-c side disjunction) — SOUND

The false continuity sentence is removed at v1 lines 93-94 and 276. Re-derived: chord length is lower semicontinuous, and Q=[0,1]^2 at x=1 is a correct counterexample to continuity. A gap-atom violation means the chord meets the open set B, so it happens on an open set of lines. Sum violations are open by lower semicontinuity. Continuity is kept only at strict pokes, where the chord endpoints are affine.

### T2 (breaking pairs) — SOUND

From the unchanged dependency table, exactly 8 pairs of non-shared failures break every route, identical to v2 and claim_v2. R and SC1 are single-survivor dependencies.

### T3 (psum) — SOUND

The limit is now taken from lines just outside the end. The strict-poke chord tends to p/K and a non-poking square has an empty chord there. Correct.

### T4 (Lemma 7) — SOUND

The inclusion direction is corrected: the inner square (half side 1/2-m) lies in every box square, and every box square lies in the outer square (half side 1/2+m).

### CONSTANTS (a: lines 80-85; b: replay item 2) — SOUND

The resolver's replacement text (RESOLUTION.md) is used, and the true caveat on cited margins is kept. For information, an unmodified copy of rs_constants.py prints RS-CONSTANTS PASS (228 checks) and reads the v1 TeX, as v2 states.

### CERT-PROVENANCE (PROV-I, II, III, III-b, R, A) — SOUND

Checked against the sources:
- pin-route2: 24 files; certs/ 3,086,627 leaves; certs_full 2,756,014; patch INCOMPLETE with 230 boxes.
- pin-route3: 41 files; B1 VALID 1,236/3,206,184; B0 VALID 7,267/16,750,399.
- The replay strings match the scripts.
- My own canonical comparison: certs_R equals Team B's regeneration 36/36, the manifest 38/38, calibration 36/36.
One residual, outside v2's scope: the false run-01 manifest note should still be corrected.

Repair: Optional, for the spawner or master: correct the note 'Adversaries pinned the same hashes' in teams/team-a/runs/20260923-01/LARGE_CERT_MANIFEST.json. It is false for Route II.

### D3 (claim_v2.json) — SOUND

producer_commit is 7bac6d4. independent_audit is an array of 11 entries with verdicts, including a pending entry for this check. Status is candidate and the label is unchanged. The supersedes sha256 values match. All mathematical fields are identical to v1.

Repair: Optional: add the input audits (chain-audit-tkpg-ta1 and sc1-audit at f505750, adversary-struct and its resolver at 8a8f82d, verify-x5-repair at f505750) to the independent_audit array.

### D4 (wording) — SOUND

The TeX says 'with separate producers and non-author verifiers'. The claim_v2 coverage_gain is correct but redundant.

Repair: Optional: in coverage_gain, replace 'with separate producers and non-author verifiers and separate non-author adversaries' with 'with separate producers and separate non-author verifiers'.

### F1 (F1-a pointer, F1-b Remark rem:F1) — SOUND

Recorded as Team B's finding for the master's decision, and not adopted. Route I-X stays CONDITIONAL on STRUCT. The content matches AUDIT.md sec. 3.5 and 7.

### Audit record (AUD-a..d, STAT) — SOUND

16/16 cited RESULT files were first added at the cited commits. The verdicts were re-read from RESULT.json and all Team B numbers match. MP6/MP7 were audited SOUND at 8a8f82d and are not master-accepted. One harmless omission: the s' witness, xaudit-joint-lp-decide's sixth SOUND item.

### No mathematical change / no status upgrade — SOUND

All 26 diff hunks are mapped. The 24/24 theorem-like environments are identical apart from the D1 braces. The constants, fractions and verbatim appendix are unchanged. A scan of the added lines finds no upgrade. E1 (L<V, 7 tilts >1/64, exact) lies outside the class.

### LaTeX structural balance — SOUND

Checked structurally only; there is no TeX engine. v2 passes on braces, optional arguments, environments, math, bare specials and labels/refs, and all 7 mutation controls are detected.

Repair: Compiling with a real TeX engine is still to do.

