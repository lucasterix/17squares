<!-- Materialized by the Team A spawner from the worker's structured final output (wf_9a7eb835-100). -->

# Result: budget-audit (non-author audit of the master's CORE-BUDGET-SCOPE) (non-author)

Overall: **SOUND with two documentation repairs (ATC dependency; L0<U attribution). Relevance: independently audited candidate, method_obstruction/verification extending COREBAR-CEILING. No coverage gain, no new k=7 exclusion; bounds unchanged at 461300/99853 < s_17 <= U. Proposed decision: admit with the repairs and stop densifying these budgets.**

## Relevance (spawner, per control/RESULT_REVIEW.md; master assigns the final category)

- **Validity:** non-author audit of the master candidate CORE-BUDGET-SCOPE. All 5 statements are SOUND.
  - Documentation repairs: add ATC to the dependencies, and attribute L0 < U to the E1 enclosure.
  - Latent checker remark: exceptional rows with z = 0 would be handled wrongly, but no such row is in scope.
- **Exact:** the true hybrid supremum is computed in Q(sqrt2) with no envelope. It equals the author's maxima: x ~ 4.649579 and y ~ 4.661081, both below L0 = 2337/500.
- **The escape:** the full-chord controls exceed L0 + 1/125 using interior chords. All of the loss comes from near squares whose cores miss the line, at offsets just below 1/2. The information that escapes is the coupling between near-square angle and offset near a square's edge.
- **Gain against the ACCEPTED scopes:** none. This is a method obstruction/verification extending COREBAR, with no k = 7 exclusion.
- **Proposed decision:** admit CORE-BUDGET-SCOPE with the repairs, and stop densifying these budgets.

## Verdicts

- **S1 generic-phase budget sum max(0,ceil(4-V+S_i)) <= k-1 (empty chords, contacts, k=7, necessity only)**: SOUND. Re-derived the core count exactly. ATC proved via 8063/8192 > s. The open convention is needed. k=7 gives <= 6 with no full column. Used only as a necessary condition. Repair: Documentation only: list ATC as a dependency of CORE-BUDGET-SCOPE.
- **S2 simultaneous inheritance from the ORIGINAL COREBAR witness**: SOUND. Byte-identical to c62907d WITNESS_SIMPLE.json (sha256 316506e1...) and different from WITNESS.json/JOINT. Zero near frames and containment checked exactly. The hybrid supremum independently dominates r+S. Repair: Wording: L0<U comes from the E1 enclosure 2337/500<9351/2000<U, not from the separating-axis certificate.
- **S3 hybrid budget validity plus all-line continuum endpoint certificate**: SOUND. Own monotonicity proof of chord >= min(1,sqrt2-2u). Independently derived the complete event set. The exact supremum with the true b in Q(sqrt2) is x~4.649579221 and y~4.661081167, with slacks 0.024421>1/50 and 0.012919>1/100. These equal the author's maxima. Repair: Latent: the author's checker would be wrong for an exceptional square with z=0. Outside the tex scope and absent here.
- **S4 capped implication (model + phase + hybrid budgets cannot give L>=U)**: SOUND. The witness at L0=2337/500<U satisfies all of them. A supplement shows the cap persists even with the tilt-aware (<=1/64) band bound: sups ~4.649594 and ~4.661089 < L0. Repair: No ceiling for full chords, placement, arbitrary owner chords or the accepted union.
- **S5 full-chord controls at x=1, y=1837/500**: SOUND. Interior chords with no offset equal to 1/2. Excesses ~0.0080343 and ~0.0080370 > 1/125. All loss comes from near squares 1,2,6,15 and 1,10,14, whose cores miss the line, at offset 1/2-337/250000000. Repair: The escaping information is the angle-offset coupling near a square's edge; this rejects only an already-excluded model.

## Report

Non-author A-020 audit of CORE-BUDGET-SCOPE (7250a76). All five statements check out (SOUND). No objection changes a result. There are two documentation repairs (add ATC to the dependencies; attribute L0<U to the E1 enclosure 2337/500<9351/2000<U, not to the separating-axis certificate) and one checker remark that does not affect this witness (exceptional rows with z=0). My own exact code computed the true supremum of the hybrid budget in Q(sqrt2), with no envelope, using event values plus exact one-sided limits. Results: x ~4.649579221 (slack ~0.024421 > 1/50), y ~4.661081167 (slack ~0.012919 > 1/100). These equal the author's stored maxima exactly. The witness is byte-identical to the ORIGINAL COREBAR WITNESS_SIMPLE.json (c62907d, sha256 316506e1...), not the JOINT witness. Full-chord controls at X=1 and Y=1837/500 use interior chords and have excess ~0.0080343 and ~0.0080370, both above 1/125. All of the loss comes from near squares whose cores miss the line: squares 1,2,6,15 at X=1 and 1,10,14 at Y=1837/500, each at offset 1/2-337/250000000. As a supplement, the cap persists even with a band bound that uses only tilt <= 1/64, so what escapes is the coupling between angle and offset near a square's edge. Runtime was about 0.4 s CPU in one process.

FULL REPORT TEXT (as in REPORT.txt):
A-20260925-020 rev. 1 -- non-author scope audit of CORE-BUDGET-SCOPE (Team A run 20260925-06, worker budget-audit, queue rev 32, main 7250a76).
Object: research/master/chord-admission-20260925/ at 7250a76: CHORD_BUDGET_SCOPE.tex; check_budget_scope.py (read, NOT imported or run); SCOPE_INPUTS.json; BUDGET_SCOPE_CHECKS.json (only its stored maxima compared); REPORT.md (RR-074). No SAT replay, tree, LP, census or densification.

DEPENDENCIES (status from control/claims.json at 7250a76):
- CORE-BUDGET-SCOPE: master-proof-audit-pending. This is the object under audit.
- COREBAR-CEILING: accepted-master-audited. Inherited, not replayed.
- ATC: accepted-master-audited. Also re-derived here.
- THREE-CORE-BUDGET: accepted-master-audited. Team B's theorem; attribution kept; not re-audited.
- JOINT-CEILING: accepted-master-audited. Relevant only as the witness that must NOT be used.
- EXT461: accepted-master-audited. Bounds: 461300/99853 < s_17 <= U. E1 is not excluded.

CONVENTIONS: L<=V=11689/2500. Interiors are disjoint and contacts are allowed. Chords are OPEN interior chords. s=3937/4000; eps=1/64 rad; d=3693/5000. A generic phase is a in (d,s) minus finitely many values.

REPLAY: /opt/homebrew/bin/python3 teams/team-a/runs/20260925-06/budget-audit/audit_budget_scope.py
Expected output: event counts x 61, y 53; sups ~4.649579221 and ~4.661081167; the tilt-aware lines; then PASS.
sha256(py)=f6e77b5f...d509; sha256(json)=e93e3471...f8cd.

S1. Generic-phase budget. SOUND (PROVED; used only as a necessary condition).
- Each core projection of length s lies in (0,L), because x_j is in [1/2, L-1/2].
- At a generic phase that projection contains exactly one line X_m with 0<=m<=3, since X_-1<0 and X_4>V. Hence sum r_i = A; core disjointness is not needed.
- A core owner has open chord sec t >= 1 because cos t - sin t >= 8063/8192 > s. This is ATC.
- The chords are disjoint open intervals, so r_i + S_i <= L <= V. Since r_i is an integer, H_i >= ceil(4-V+S_i). Also H_i >= 0 and sum H_i = k-1.
- Checked: empty chords (the summand is 0); contacts (the open convention is required); k=7 (sum <= 6, no full column used).
- Repair: add ATC to the registry dependencies.

S2. Inherited lemma. SOUND.
- The input is byte-identical to the ORIGINAL witness, not the JOINT one.
- The near frames are exactly (1,0), and containment was checked exactly.
- Zero tilt makes every owner chord lie inside its bar V_j. The bars are strictly separated from all other full squares (inherited margin 337/125000000).
- Independent confirmation: the S3 supremum dominates r(X)+S(X).
- Repair: attribute L0<U to the E1 enclosure 2337/500 < 9351/2000 < U.

S3. Hybrid budget and all-line certificate. SOUND.
- Own proof: chord = min(1/c, (p-2u)/(p^2-1)). The second term decreases in p because its numerator satisfies -p^2+4up-1 <= -(p-1)^2. Hence chord >= g(u).
- Envelope: b-bar >= b. The (q-1)/2 events are superfluous but harmless.
- The event set is complete. All seven exceptional squares have z>0. Endpoint domination holds.
- Exact supremum with the true b in Q(sqrt2):
  - x: 315038957401695974330951516852277892831094298452078741/67756444700788541503517220711027962978092020000000000, a left limit at X=248031587/250000000.
  - y: 71984940233548626275282084556343/15443828943866861513415000000000.
  - Both equal the author's maxima; q=99/70 gives the same values.
- Latent issue: the author's checker is wrong for an exceptional square with z=0. That case is outside the tex scope and absent from this witness.

S4. Capped implication. SOUND.
- [original COREBAR rows at the k=7 designation] AND [phase budget] AND [hybrid budget on every line] => L>=U is false at L0=2337/500<U.
- Supplement: the tilt-aware band b_eps still gives sups ~4.649594 (x) and ~4.661089 (y), both < L0.

S5. Full-chord controls. SOUND.
- Both controls use interior chords; no offset equals 1/2.
- The excesses (~0.0080343 and ~0.0080370) exceed 1/125.
- All of the loss comes from near squares whose cores miss the line: squares 1,2,6,15 at X=1 and 1,10,14 at Y=1837/500. Each has chord 1 against a band value of ~0.414.
- The information that escapes is the angle-specific chord near a square's edge.
- No ceiling is claimed for all chord methods, for arbitrary near-square owner chords, or for the union of accepted conditions.

OBJECTIONS: none load-bearing.

RELEVANCE:
- Validity stage: independently audited candidate. Not master-accepted.
- Gain against ACCEPTED scopes: none in coverage. This is a method_obstruction/verification result extending COREBAR-CEILING. No new k=7 exclusion; bounds unchanged.
- Gap: coupling between near-square angle and offset, placement and common angles, applied to a named domain outside admitted exclusions.
- Decision: admit CORE-BUDGET-SCOPE with the two repairs and stop densifying these budgets.
