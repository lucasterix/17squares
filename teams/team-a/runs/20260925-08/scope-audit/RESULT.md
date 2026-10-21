# scope-audit: materialized result (spawner)

The harness refused the worker's REPORT.md write. The worker's own REPORT.txt is the primary report. This file is the spawner's verbatim materialization of the worker's structured output from the workflow journal (run wf_67903bd6-e63).

## Summary

A-20260925-024 rev1 scope-audit (Team A run 20260925-08; non-author; pin a0672b0, queue rev 34). The harness refused REPORT.md, so REPORT.txt holds the full report; the text follows.

DEPENDENCY STATUS (control/claims.json at a0672b0):
- SHORT-C5: master-proof-audit-pending; no deps.
- EXT-462-FIXED-CHARGE-CEILING: master-proof-audit-pending; no deps.
- CLEARANCE-TRANSFER: master-proof-audit-pending; no deps; not a dependency of EXT46198.
- Context only: SHORT-NEIGHBOUR accepted-master-audited; EXT461 accepted-master-audited (461300/99853 < s_17 <= U, U = E1, optimality not assumed); EXT46198 master-proof-audit-pending, not a premise.

REPLAY: from the worktree root run /opt/homebrew/bin/python3 teams/team-a/runs/20260925-08/scope-audit/scope_audit_check.py. Expected output: PASS 589901223 6970106565 {corner_bottom_right: 1002070341, P_clamped: 1002070341, P_relative_unclamped_is_legal: 589901223}, about 0.2 CPU-s. It writes scope_audit_checks.json. The script is new. It never imports or runs check_new_geometry.py and reads inputs with git show a0672b0:. One process, 0.18 CPU-s, no search, no tree.

ITEM 1, C5: PROVED, COMPUTED_RIGOROUS. SOUND.
- Squares: closed axis-parallel unit squares inside [0,3]x[0,2].
- Disjointness: max(|dx|,|dy|) >= 1 holds for all 10 pairs.
- Edges (d^2 < 5/4): 121/100, 481/400, 1, 1, 481/400.
- Non-edges (d^2 > 5/4): 1361/400, 521/400, 521/400, 1361/400, 4.
- No distance ties the threshold; the smallest margin is 1/25. So the result holds for both the strict and non-strict threshold.
- The graph is connected and 2-regular on 5 vertices, so it is exactly C5.
- Consistent with SHORT-NEIGHBOUR: triangle-free, 5 <= 2N-4 edges, injective ports.
- No seventeen-square extension is inferred.

ITEM 2, frozen-charge ceiling: COMPUTED_RIGOROUS; monotonicity PROVED. SOUND in registry scope, REPAIRABLE.
- Data: sha256 056a8ba8...abed8 matches the producer pin. 8988 sites, 2008 triples, M = 16998427356. The triple system is exactly D4-closed.
- Index convention: confirmed against a separately written loader.
- The 462 base is the 46198 pattern translated exactly: (x-10430)*10 = x'-4447, with identical triples and entries.
- Container: L2 = A*231/50.
- Parent P is strictly inside the container (bottom slack 1e-6, right slack 31/625000).
- Closed-P membership: 156 sites; point charge 582819120, triple charge 7082103, C(P) = 589901223. The open square gives the same charge. M - 17C(P) = 6970106565 > 0. Exact match with NEW_GEOMETRY_CHECKS.json.
- Proof: for K inside P, C(K) <= C(P) because weights are nonnegative and the capture rule is monotone. The same holds for unions of such cores.
- Consequence: no parent-contained uniform certificate with 17*Gamma > M exists at L2, for any subdivision.
- Repairs: R2a (TeX wording) and R2b (candidate_462_base.json metadata); see ITEM 2 in verdicts.
- Spot check, necessary condition only (not A-023): the corner parent at L' has charge 1002070341 >= Gamma. No conflict with EXT46198.

ITEM 3, CLEARANCE-TRANSFER: PROVED. SOUND.
- Re-derived all steps: D4 reduction mod pi/2, bound H_j + d/2, clamp, projection shift below g/2 (core strictly inside the parent), transform back, disjointness, charge lemma.
- D4 invariance is used exactly once. The enlarged container keeps the same centre, so it has the same D4.
- Optional sharpening: sqrt2 can be replaced by max_{I_j} w.
- The remark that g is about 1e-12 was not checked; it is not a premise.

EXTRA, TeX section 3 refinement lemma: SOUND. The rational identity was verified exactly on 25 pairs.

E1 negative control: no exclusion at L <= V is claimed.

RELEVANCE:
- Validity stage: non-author audited candidates; none admitted.
- Exact gain against ACCEPTED scopes: no bound change. 461300/99853 < s_17 <= U stays. C5 is a method obstruction that sharpens the SHORT-NEIGHBOUR gap into an exact counterexample. The ceiling is a method obstruction for one frozen functional. Clearance is a proof ingredient with negligible gain.
- Remaining gap: EXT46198 admission (A-023); the near-U complement; no mechanism above 4.62.
- Proposed decision: admit SHORT-C5 and CLEARANCE-TRANSFER; admit the ceiling after R2a and R2b; change no global field.

## Verdicts

### 1. SHORT-C5: five-square axis-parallel C5 at strict threshold sqrt5/2: **SOUND**

Checked exactly. Containment holds in [0,3]x[0,2]. Interiors are disjoint (max(|dx|,|dy|) >= 1 for all pairs). The edge set is exactly {01,12,23,34,04}: 121/100, 481/400, 1, 1, 481/400 are all < 5/4; the non-edges 1361/400, 521/400, 521/400, 1361/400, 4 are all > 5/4. No distance ties the threshold; the smallest margin is 1/25. The graph is connected and 2-regular, so it is C5. Consistent with SHORT-NEIGHBOUR (accepted-master-audited): triangle-free, 5 <= 2N-4 edges, injective ports. Scope: refutes only unrestricted bipartiteness and C5-freeness; no seventeen-square extension is inferred.

Repair or gap: None.

Evidence: scope-audit/scope_audit_check.py, scope-audit/scope_audit_checks.json

### 2. EXT-462-FIXED-CHARGE-CEILING: frozen-functional parent obstruction and monotonicity: **REPAIRABLE**

Mathematically SOUND in registry scope.
- Hash 056a8ba8...abed8 matches the producer pin.
- 8988 sites and 2008 triples; M = 16998427356; the triple system is D4-closed.
- Pattern is identical to 46198 under the translation (x-10430)*10 = x'-4447.
- L2 = A*231/50.
- P is strictly contained.
- Fresh closed-P membership: 156 sites, point charge 582819120, triple charge 7082103, C(P) = 589901223. The open square gives the same charge.
- M - 17C = 6970106565 > 0.
- Monotonicity: for K inside P, C(K) <= C(P). Proved from nonnegative weights and the monotone two-of-three rule.
- Hence no parent-contained uniform certificate reaches 17*Gamma > M at L2, for any subdivision.
- Necessary-condition spot check: the corner parent at L' has charge 1002070341 >= Gamma = 999907492, so there is no conflict with EXT46198.

Repair or gap: R2a: in TeX section 5, qualify the sentence as 'by cores contained in their parent squares'. The charge lemma only needs disjoint closed sets, so non-contained disjoint schemes are outside the obstruction. R2b: candidate_462_base.json carries bound=231/50 and minimum_units=999907492 plus the full entries. These fields are false at L2 and undocumented in PROVENANCE, MANIFEST and REPLAY. Add a master note that the file is a site/weight source only and never a certificate.

Evidence: scope-audit/scope_audit_check.py, scope-audit/scope_audit_checks.json

### 3. CLEARANCE-TRANSFER including dihedral symmetry: **SOUND**

Every step re-derived: D4 reduction mod pi/2 into [0,pi/4] (the enlarged container has the same centre, so the same D4); |p| <= H_j + d/2; clamp with ||q-p||_inf <= d/2; |n.(q-p)| <= sqrt2 d/2 < g/2, so the core lies in the open parent; invariance used once when transforming back; disjoint closed cores; the charge lemma gives a contradiction. D4 invariance was verified exactly for the 462 base and 46198 triple systems.

Repair or gap: Optional sharpening: replace sqrt2 by max over I_j of w. The claim that g is about 1e-12 in EXT461 was not checked and is not a premise.

Evidence: scope-audit/REPORT.txt

### Extra: TeX section 3 exact refinement lemma: **SOUND**

Half-angle identities derived. f_t = cos(a-b) + |sin(a-b)| verified exactly on 25 rational pairs. Maximum at an interval endpoint for |a-b| < pi/4; the orthogonal axis gives the same value.

Repair or gap: None.

Evidence: scope-audit/scope_audit_checks.json

## Overall

SOUND with two REPAIRABLE items on the frozen-charge ceiling, both about wording and data labelling. There is no mathematical error. No bound change: 461300/99853 < s_17 <= U. Proposed: admit SHORT-C5 and CLEARANCE-TRANSFER; admit EXT-462-FIXED-CHARGE-CEILING after repair R2a (TeX wording) and note R2b (false metadata fields in candidate_462_base.json).

## Excluded domains if sound

None. This audit excludes no packings. It only confirms a method obstruction for one frozen functional at L2 = A*231/50, a C5 counterexample, and a conditional transfer lemma.

## Adversary should attack

Can a scheme crediting non-contained disjoint sets (for example wall-gap regions) escape the 4.62 ceiling? Also attack the index convention of the triple orbits if a third loader exists.

## Files written

- scope-audit/scope_audit_check.py
- scope-audit/scope_audit_checks.json
- scope-audit/REPORT.txt
