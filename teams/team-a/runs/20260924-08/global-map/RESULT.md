<!-- Materialized by the Team A spawner from the worker's structured final output (wf_0c3b2d97-ce7). -->

# Result: global-map

Status: **partial**

## Relevance (spawner, per control/RESULT_REVIEW.md; master assigns the final category)

- **Validity stage:** independently checked bookkeeping (global-map-check: SOUND except three text fixes, plus one non-load-bearing MOM statement marked UNVERIFIED).
- **Exact gain against the ACCEPTED scopes:** none (no new covered set). It maps the accepted state exactly:
  A = union over k = 3..17 of (K_k n RANK), minus C14[const si20].
  - K_0, K_1 and K_2 are empty.
  - The rank cuts constrain only ranks 1-3 in every class k >= 3.
  - C14 statements are vacuous on K_7, the class of E1.
- **Proposed contribution category (conditional):** verification/bookkeeping (P0 baseline).
- **Remaining gap:** every class k >= 3 minus RANK and the listed items. E1 lies in K_7 n RANK.
- **Proposed decision:** reuse as the P0 baseline. Update section 4 now that c14-cut3 has been delivered (see the erratum below). No further work.

## Report

global-map: global k-partition coverage map GM-v1 (A-20260924-014 rev 1, part 1)
(The harness refused REPORT.md, so the report is in REPORT.txt. GLOBAL_MAP.md was written.)

- Claim ID: none new. GM-v1 is a bookkeeping addendum to the frozen ledger teams/team-a/runs/20260924-06/c14-residual-ledger/. That ledger was not edited; its ledger.json has sha256 627ee0d1.
- Producer: Team A worker global-map, run 20260924-08, branch codex/team-a, HEAD 156abe70.
- Status: DONE (bookkeeping only). The exact bookkeeping and controls are COMPUTED_RIGOROUS. Every proposed exclusion quoted here is CONDITIONAL on its own admission. Nothing is promoted.
- Deliverables: GLOBAL_MAP.md (102 lines, sha256 0ab902db), global_map.json (b16527ae), global_map_build.py (f3fa3f0e), REPORT.txt.
- Pinned inputs (sha256 recorded in global_map.json):
  - d17ef22:control/claims.json
  - d17ef22:research/master/status-review-20260924-r10/inputs/zb-spec.json
  - 49d4f23 E1V (e1_rational_at_V.json)
  - archive/legacy_workspace/candidate_data.json (E1)
  - the frozen ledger.json
  - the T12-RC claim file claim_c13r2_t12rc.json

Domain and notation
- A = {(L,P) : 461300/99853 < L <= V = 11689/2500, P admissible in [0,L]^2}. Squares are closed, interiors are disjoint and boundary contact is allowed.
- eps = 1/64 rad and k = #{tau_i > eps}. A tilt equal to eps counts as near-axis. The classes K_k (k = 0..17) are disjoint and exhaustive.
- RANK = {tau_(1) > t_{2289/2000}} n {tau_(2) > t_{5479/5000}} n {tau_(3) > t_{21/20}}, where t_a = w^{-1}(a) and w = cos + sin.
- D_k(e) = {tau_(i) <= e_i degrees for i <= k} inside K_k (closed).

## Bounds
- The bounds are unchanged: 461300/99853 < s_17 <= U.
- EXT461 enters the map only as the lower end of the L range. It is not a class exclusion. WP147 is implied by it.

## New covered sets or proof ingredients
No new covered set.

1. GM-ACC (accepted claims only):
   - A = union over k = 3..17 of (K_k n RANK), minus C14[const si20] in k = 3. That orbit is excluded by C14-SI20-FULL, and C14-O20-POINT lies inside it.
   - K_0, K_1 and K_2 are empty. F15 gives this, and so does H16W105 on its own, because w(eps) <= 1 + eps < 21/20.
   - Exact enclosures: t_{2289/2000} is in (9.02, 9.03) degrees, t_{5479/5000} in (5.79, 5.80) and t_{21/20} in (2.94, 2.95).
   - In every class k >= 3 the rank cuts constrain only ranks 1 to 3. Ranks 4 to k are only known to exceed eps.
2. GM-PROP (candidates, CONDITIONAL on admission):
   - RDZB's 60 orthants reduce, class by class, to maximal generators: 9, 8, 8, 7, 5, 5 and 3 generators for k = 3 to 9.
   - For every k = 10..17 there are 3 generators: (21/2, 9^(k-1)), (99/10, (19/2)^(k-1)) and (39/4, 39/4, 9^(k-2)).
   - Every generator has e_1 > 9.03, e_2 > 5.80 and e_3 > 2.95. So each D_k(e) meets the accepted remainder as a set of tilt profiles.
   - In k = 4, T12-RC is K_4 n {tau_(1) <= 12}. Three of RDZB's 8 class-4 generators lie inside it. The other five do not: (19,9,9,9), (18,(19/2)^3), (16,10^3), (13,13,19/2,19/2) and (25/2,(21/2)^3).
   - ER6's five neighbourhoods lie inside K_6. This is exact: every frame within 1/128 of an E1V tilted frame keeps tilt > eps, and ER6 has 11 near-axis squares.
   - MOM's neighbourhood lies in the si20 orbit, which is already closed at the accepted level.
3. GM-K3 (bookkeeping):
   - After the proposed L2 merge and the accepted SI20, the C14 remainder is:
     - constant si12: 28 multisets, 137 sign classes;
     - moving si4: 2 multisets, 7 sign classes;
     - moving si138: 11 multisets, 67 sign classes.
   - These are producer counts. They are CONDITIONAL on C14-TOK/C14X, including exhaustiveness of the 21 + 190 orbit list, and on the coupled rows and triple semantics.
   - The c14-cut3 comparison is PENDING. Its report is still in progress; an unreported cut3_result.json exists and was not used.
4. Proof ingredient (PROVED): in K_3, CM9 also forces at least one exceptional half-angle m > r1 = 339002070/2^32.
   - r1 is exact and tight: w(r1) < 2289/2000 <= w(r1 + 2^-32).
   - With the master's r3 (all three m) and r2 (at least two), reproduced exactly here, the triple domain is: all three m >= r3, at least two >= r2, at least one >= r1.
   - The c14-cut3 brief does not list the r1 cut; this is flagged for the spawner. It must not be applied to pairs or triples when k >= 4.

## Obstructions
- E1 has k = 7 and is an actual packing at U < V. So no universal exclusion of K_7 at L <= V is possible; the obligation there is K_7 n {L < U}.
- The C14 counts (19/21, 188/190, SI20) say nothing about K_7:
  - K_3 and K_7 do not intersect.
  - E1 has only 10 near-axis squares, so it has no fourteen-core and no hole orbit.
  - Even a complete C14 closure would leave K_4 to K_17 open, including E1's class.
- For k >= 10, only four RDZB orthants reach the class, all with tau_(1) <= 21/2.
- For k = 5 and every k >= 7, RDZB is the only candidate that touches K_k n RANK.

## Verification / infrastructure
- Replay: /opt/homebrew/bin/python3 teams/team-a/runs/20260924-08/global-map/global_map_build.py
  - Expected output: GLOBAL MAP BUILD PASS, with problems [], in under 2 seconds.
  - Two runs give identical JSON. The c14_cut3 field snapshots an external in-progress file.
- Method: own code, exact Fractions. Degree comparisons use pi in [3.14159265358979, 3.14159265358980] and alternating Taylor enclosures. Widths are tested by (1+r)^2 > a^2(1+r^2). Floats appear only in a labelled display.
- Checks in the builder:
  - The claim statuses at d17ef22 are as listed.
  - The master's r2 and r3 are reproduced.
  - The ledger hash and L2 residual match the frozen ledger.
  - E1 and E1V both have k = 7, tilted labels {0,3,4,5,7,8,13}, and 7 widths > 2289/2000. This is consistent with CM9, H16-R3, H16W105 and F15.
  - E1 and E1V lie outside all 60 RDZB orthants.
- Every decision margin is above 1e-3, so the 60-digit E1 decimals decide the same way as the exact E1.
- Not done: no re-audit of any quoted claim, no kernel replay, no new tiling.

## Remaining gap
- Master admission of the round-2 merge, RDZB, T12-RC, ER6 and MOM.
- The C14 residual orbits si12, si4 and si138.
- The c14-cut3 result.
- The accepted remainders K_k n RANK for k = 4..17, in particular K_7 n {L < U}.
- G and OPT are unresolved.

## Exact statements

- **GM-ACC** [COMPUTED_RIGOROUS] (All admissible 17-square packings, closed squares, boundary contact allowed; k = #{tau > 1/64 rad}, with a tilt equal to 1/64 rad counted as near-axis): Using only accepted claims (d17ef22): at 461300/99853 < L <= V, every admissible packing lies in the union over k = 3..17 of (K_k n RANK), minus the constant si20 orbit of K_3. K_0, K_1 and K_2 are empty. Exact enclosures: t_{2289/2000} in (9.02, 9.03) degrees, t_{5479/5000} in (5.79, 5.80) and t_{21/20} in (2.94, 2.95).
  Replay: /opt/homebrew/bin/python3 teams/team-a/runs/20260924-08/global-map/global_map_build.py
- **GM-PROP** [CONDITIONAL] (Candidate exclusions at L <= V; the bookkeeping is exact, the exclusions depend on master admission): Per-class maximal generators of RDZB's 60 orthants: 9, 8, 8, 7, 5, 5 and 3 for k = 3..9, and 3 for each k = 10..17. Every generator has e1 > 9.03, e2 > 5.80 and e3 > 2.95. T12-RC is K_4 n {tau_(1) <= 12}; 5 of the 8 class-4 RDZB generators lie outside it. ER6's neighbourhoods lie inside K_6. MOM's neighbourhood lies inside the accepted si20 orbit.
  Replay: /opt/homebrew/bin/python3 teams/team-a/runs/20260924-08/global-map/global_map_build.py
- **GM-K3** [CONDITIONAL] (The exactly-three class K_3 at L <= V): After the L2 round-2 merge and SI20, the remaining C14 complement is constant si12 (28 multisets, 137 sign classes), moving si4 (2, 7) and moving si138 (11, 67). These are producer counts from the frozen ledger. The c14-cut3 comparison is pending.
  Replay: /opt/homebrew/bin/python3 teams/team-a/runs/20260924-08/global-map/global_map_build.py
- **GM-R1** [PROVED] (K_3 only, at L <= V; not transferable to pairs or triples when k >= 4): In K_3, CM9 implies at least one exceptional half-angle m = tan(tau/2) > r1 = 339002070/2^32, where w(r1) < 2289/2000 <= w(r1 + 2^-32). Combined with the master's cuts: all three m >= r3, at least two >= r2, at least one >= r1 (closed cut boundaries).
  Replay: /opt/homebrew/bin/python3 teams/team-a/runs/20260924-08/global-map/global_map_build.py
- **GM-E1** [COMPUTED_RIGOROUS] (Exact rational data; E1 decimals read as exact rationals, with decision margins above 1e-3): E1 at U and E1V at V both have k = 7 (tilted labels 0,3,4,5,7,8,13), seven widths > 2289/2000, and lie outside all 60 RDZB orthants, T12-RC and ER6. Hence no C14 statement applies to them, and no universal exclusion of K_7 at L <= V is possible.
  Replay: /opt/homebrew/bin/python3 teams/team-a/runs/20260924-08/global-map/global_map_build.py

## Remaining gap

- Master admission of the round-2 merge, RDZB, T12-RC, ER6 and MOM.
- The C14 residual orbits si12, si4 and si138.
- The c14-cut3 result, which is still pending.
- The accepted remainders K_k n RANK for k = 4..17, in particular K_7 n {L < U}.
- G and OPT are unresolved; the bounds 461300/99853 < s_17 <= U are unchanged.
