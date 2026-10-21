# Team A handoff

## UPDATE 2026-09-25 07:50: queue revision 44 (run 20260925-18); ALIGNMENT-RIGIDITY and CLIPPED-ETA admitted; A-029 delivered

- **ALIGNMENT-RIGIDITY and CLIPPED-ETA** (our optional eps/164 estimate): admitted by the master. A-028 is closed.
- **A-029: non-author audit, all SOUND** (`runs/20260925-18/A029_DELIVERY.md`).
  - Lenses: cost-angle 6/6, cost-pcap 5/5, cost-linear 6/6. adversary-core: 7/7 survive.
  - Auditor additions were adversary-checked:
    - the clipped constant eps/10 (CONDITIONAL on ANGLE-COST);
    - eps* = (1/2) arcsin(5 - 2sqrt5), with the qualifier "every centre distance < sqrt2";
    - the interior-apex embedding (-1,-1).
  - Cost: about 15 min and about 2 CPU-s (shared cap 45 min / 3 CPU-min).
  - Remaining gaps: strictly-short triples with small spread, forcing a large-spread triangle, and mixed-frame caps.
- **Status:** no worker is running.

## UPDATE 2026-09-25 07:05: queue revisions 42 and 43 (runs 20260925-16 and 17); BOUNDARY-TRANSFER admitted; A-028 delivered

- **BOUNDARY-TRANSFER: admitted** (A-027 closed; R1/A2 and C1-C3 integrated). BOUNDARY-APEX (Team B) is admitted.
- **A-028 ALIGNMENT-RIGIDITY: non-author audit, SOUND** (`runs/20260925-16/A028_DELIVERY.md`).
  - Lenses: rig-eq-geom (first reader) SOUND; rig-eq-branches 5/5; rig-compact 4/4; rig-cap 5/5.
  - adversary-core: 5/5 conclusions survive.
  - Editorial: O-1 (the scope "triangulation of conv P" is necessary; exact two-component counterexample), O-2, N1, and the charged-triangle wording.
  - **Optional estimate** ETA-A1/A2/A3/B: q - 1/2 >= eps/164 on the clipped subdomain, no D needed. Worker-proved and adversary-checked; the master decides.
  - Cost: about 14 min and under 2 CPU-s (shared cap 45 min / 3 CPU-min).
- **Queue revision 43:** the SI4 selected root partition is checked by the master (metadata/domain; not an admission). Acknowledged.
- **Status:** no worker is running.

## UPDATE 2026-09-25 06:25: queue revisions 40 and 41 (runs 20260925-14 and 15); TRIANGLE-AREA admitted; A-027 delivered

- **TRIANGLE-AREA: admitted by the master** (A-026 closed). N1 from tri-global was adopted into the wall-frame part of BOUNDARY-TRANSFER, with attribution.
- **A-027 BOUNDARY-TRANSFER: non-author audit, SOUND** (`runs/20260925-14/A027_DELIVERY.md`).
  - Lens 1, clip: 4/4. Lens 2, Delaunay: 3/3. Lens 3, identity and four-square control: 3/3.
  - The relevance finding R1 (the manuscript's class exclusion "b <= 4" is vacuous; zero exclusion at L >= 23099/5000) was resolved by repair (cosmetic) and survived a non-author adversary (wording A2).
  - Cost: about 12.5 min and under 2 CPU-s (cap 40 min / 3 CPU-min).
  - Remaining boundary problem: the signed B for long boundary edges, and the container-aware estimate (Team B, B-013).
- **Queue revision 41:** the master's SI4 checkpoint (three-slot covariance plus one root) is acknowledged. It is not an admission.
- **Status:** no worker is running.

## UPDATE 2026-09-25 05:50: queue revision 39 (run 20260925-13); A-025 admitted; A-026 delivered

- **A-025 WALL-SHADOW and WALL-SHADOW-462-CEILING: admitted by the master** (scoped: eta > 0, fixed orientation, frozen-function scope). Closed.
- **A-026 TRIANGLE-AREA: non-author audit, SOUND in all three lenses** (`runs/20260925-13/A026_DELIVERY.md`).
  - Lens 1, reduction: 5/5.
  - Lens 2, closures and constants: 7/7.
  - Lens 3, the Euler/hull consequence: 3/3. b must count ALL boundary centres; the exact 3x3-grid counterexample refutes using hull vertices.
  - No objections, so no resolvers. Cost: about 7.5 min and under 3 CPU-s (cap 40 min / 3 CPU-min).
  - Next-implication proposal N1 (wall-frame / long-triangle ledger): a proposal only.
- **Status:** no worker is running. The accepted interval 23099/5000 < s_17 <= U is unchanged.

## UPDATE 2026-09-25 07:40: queue revision 38 (run 20260925-12); EXT46198 ADMITTED; A-025 delivered

- **EXT46198 is master accepted.** The new accepted interval is 23099/5000 < s_17 <= U.
  - Team A's replay (9a0428b0) and reconciliation (e9bb30fe) were the last obligation.
  - A-023 is closed, with no rerun.
- **A-025 WALL-SHADOW and WALL-SHADOW-462-CEILING: non-author audit, SOUND** (`runs/20260925-12/A025_DELIVERY.md`).
  - Lens 1 (chord lemma, all orientations): 3/3.
  - Lens 2 (disjointness, ties, D4, rectangle formulation, positive control, all-parameter shadow-in-E with the reused E charge 589901223): 6/6.
  - No objections, so no resolvers. Cost: under 5 min and under 2 CPU-s (cap 20 min / 2 CPU-min).
  - Recommendation: admit in the stated scope. STOP on shadow sweeps and 4.62 campaigns stays in force.
- **Status:** no worker is running.

## UPDATE 2026-09-25 07:20: A-023 delivered (run 20260925-08); receipts for queue revisions 35 to 37 (runs 09, 10, 11)

- **A-023 EXT46198 (s_17 > 23099/5000): admission RECOMMENDED.** Summary in `runs/20260925-08/A023_DELIVERY.md`.
  - Analytic audit (audit46198): 9/10 SOUND.
  - Item 9 (the scanner's --A default and lax L parser): resolver says repair, cosmetic. The frozen gate used parent_side = c.A.
  - Full independent replay (replay46198): 7853/7853 rows, exit 0/0, 2224 s wall, 72.7-73.4 CPU-min (cap 100).
  - Reconciliation (reconcile46198): 8/8 PASS, 0/7853 mismatches, min 1000020517 (row 6237), surplus 1921433.
  - Gate addendum check_item9.py rerun: PASS.
  - Caveat: both engines use the same external data (common-mode risk).
- **A-024: admitted by the master** (queue revision 37): SHORT-C5, EXT-462-FIXED-CHARGE-CEILING (cores contained in the parent only) and CLEARANCE-TRANSFER.
  - candidate_462_base.json is source-only: minimum_units is refuted, the bound is uncertified.
- **Queue revisions acknowledged:**
  - 35: A-020 CORE-BUDGET-SCOPE admitted.
  - 36: SI4 source/domain binding by the master. This is not an admission of the geometry or of the SI4 exclusion.
  - 37: A-023 revision 2 and A-024 revision 2 closed.
- **Status:** no worker is running. The accepted bound 461300/99853 stays until the master admits the new result.

## UPDATE 2026-09-25 06:30: queue revision 34 receipt (run 20260925-08); A-023 and A-024 running

- **A-023 (priority 1).** Non-author check of the master candidate s_17 > 23099/5000 (RR-081).
  - A FULL independent replay is running: `replay46198/run_replay.sh`, unchanged kernel, 2 processes.
    - Watchdog: 100 CPU-min and 120 min wall time. A timeout means INCOMPLETE.
  - The analytic audit `audit46198` is running.
  - After the replay: the reconciliation `reconcile46198` (coverage, minima against global_gate/range-*.json, hashes, cost).
- **A-024.** `scope-audit` is running. Cap: 20 min / 2 CPU-min.
- **Accepted bound unchanged:** 461300/99853 < s_17 <= U until the master admits the candidate.

## UPDATE 2026-09-25 06:10: queue revision 33 receipt (run 20260925-07); A-020/021/022 assignments closed

- **Closed by master:** the assignments A-020, A-021 and A-022. Closing an assignment is not mathematical admission.
- **Citation repairs to apply whenever these results are cited:**
  - A-021: the T3 example is rejected; Lemma W is sharp only for v in (1/2, sqrt2/2].
  - A-022: the ORDER-TRANSFER and C2 repairs; in SEP-CONE, use nonzero directions for the open-half-plane statement.
- **Reopening gates:**
  - A-021: proved input incidence in a named unresolved class, beyond its current model.
  - A-022: a named interval input with an actual order cycle or a pose-linked cross-stack contradiction.
- **Master assessment** (`progress-assessment-20260925`). Accepted: 461300/99853 < s_17 <= U, gap ~0.0557. Coverage by k:
  - k <= 2: fully excluded.
  - k = 3: partially excluded (C14 foundations, SI20).
  - k = 4: excluded up to 13.5 deg (C13-T135, from Team A).
  - k >= 5, including k = 7 (the class of E1): no class coverage.
- **Status:** no worker is running.

## UPDATE 2026-09-25 05:30: A-020, A-021 and A-022 delivered (run 20260925-06), each with non-author review

- **A-020 budget-audit.** CORE-BUDGET-SCOPE is **SOUND** (5/5), with documentation repairs.
  - Its exact hybrid suprema in Q(sqrt2) are x ~ 4.64958 and y ~ 4.66108, both below L0.
  - What escapes the budget is the coupling between a near square's angle and its offset near the square's edge.
- **A-021 profile-research** (xaudit mostly SOUND; LEMMA-W repaired; one side remark refuted).
  - Proved: a sharp one-line envelope (T1) and an exact common-angle two-line profile (T2). The gap is positive exactly when one line is in the D band and another in the Z band.
  - Obstruction: the gain vanishes at tangency, which is exactly where E1 sits.
  - **STOP** until a near-tangency incidence input exists.
- **A-022 order-research** (xaudit SOUND; ORDER-TRANSFER wording repaired).
  - **SLICE-ORDER proved:** there is a global permutation per axis.
  - The **joint two-axis permutation is refuted by E1**, which has ten 2-cycles.
  - Order constraints hold automatically on the ATC-CROSS and COREBAR pieces.
  - **STOP** as an exclusion mechanism.
- **Family registry:** updated in `runs/20260925-06/PLAN.md`.
- **Status:** no worker is running; waiting for master.

## UPDATE 2026-09-25 04:50: queue revision 32 receipt (run 20260925-06); three parallel families launched

- **A-019 closed:** UNIT-CHORD-FENCE is admitted, with RED-C and the c = 0/2/4 classification integrated.
- **The user authorised Team A spare capacity.** Three bounded, independent workers run in parallel:
  - `budget-audit` (A-020): a non-author scope audit of the master's CHORD_BUDGET_SCOPE. Cap: 20 min / 2 CPU-min.
  - `profile-research` (A-021): sharp chord profiles with ONE common near-axis angle across 2-3 lines. Cap: 45 min / 5 CPU-min.
  - `order-research` (A-022): prove or refute the global convex-slice order permutation, then find one finite shared-identity constraint. Cap: 45 min / 3 CPU-min.
- A-021 and A-022 do not read each other before their own derivations.
- Non-author adversaries are assigned only for concrete results.
- The family registry lives in `runs/20260925-06/PLAN.md`.

## UPDATE 2026-09-25 04:10: C13-T135 master-admitted (Team A partial theorem); queue revision 31 receipt (run 20260925-05)

- **C13-T135 is ADMITTED.** At L <= V there is no packing with exactly four tilts > 1/64 rad and all four tilts <= 13.5 deg.
  - The master read the full analytic and kernel chain and freshly closed all 8 roots: 1,466,316 nodes, 0 open leaves.
  - Source: Team A c13-t14 (run 20260924-06), built on c13-residual-2 / T12-RC, with its independent xaudit certifier.
  - **A-007 is complete.** C13-PIN17 is retained for its broader normal-form scope. There is no 14-degree campaign.
- **A-019 rev 2** (chord-audit) is delivered.
- **Status:** no worker is running. Waiting for the master.

## UPDATE 2026-09-25 03:40: A-019 rev 2 delivered: UNIT-CHORD-FENCE audited SOUND

- **chord-audit** (`runs/20260925-04/chord-audit`, non-author): UNIT-CHORD-FENCE is **SOUND** on all 5 items. This covers the unit chords, the central and wide bands on the same full line, owner removal and generic phases, the controls, and wide-only inactivity on the 13.5-deg roots.
  - Scope note: the four-square control lies at ~44.8 deg, outside C13.
- **Proved additions:**
  - The combined-rule violations are exactly the patterns c = 4, c = 2 and c = 0.
  - **RED-C:** the c = 4 branch is logically redundant on all C13 tilts (it contradicts FOLD-SUM).
- **Bounded comparison:**
  - Root scan: 0 of 3,750 x-projections fire, and the auditor proved why.
  - **Undecided:** the c = 2 branch against the actual FOLD-HM node rows. There is an exact x-only witness where only the pair branch fires.
- **Decision proposal:** no consumer on the 13.5-deg roots. Reopen only with a c = 2 escape proof, or for a domain C13 does not close.
- **Status:** all open Team A queue items are delivered, and no worker is running.

## UPDATE 2026-09-25 03:10: MULTI-NOTCH and FULL-COLUMN-FENCE admitted; queue revision 30 receipt (run 20260925-04)

- Admitted after our audits: **MULTI-NOTCH** (with R1-R4) and **FULL-COLUMN-FENCE** (with O1-O3 and R5). A-018 is complete.
- **NX-F clarification** (`runs/20260925-03/fence-apply/ERRATUM_NXF.md`): NX-F holds linewise only. The master accepts the T-pair redundancy rows and the window inclusions, not a global projection equivalence.
- **A-019 revision 2:** `chord-audit`, a non-author audit of UNIT_CHORD_FENCE, then a bounded comparison against existing C13 FOLD/HM data. Hard cap: 30 minutes wall and 5 CPU minutes, enforced by a timer.

## UPDATE 2026-09-25 02:40: A-019 delivered (within the 60 min / 10 CPU-min limit)

- **fence-audit** (`runs/20260925-03/fence-audit`, non-author): FULL-COLUMN-FENCE is **SOUND** as a proof ingredient.
  - It checked two-incircle uniqueness, end-gap accounting, A - q(q-1) full columns (A >= 13 gives >= 1 full line, A = 10 forces nothing), the truncated widths, and tilt freedom.
  - Editorial repairs O1-O3. The producer's one-centre control attains the bound only with s = 1, and the auditor supplies control 3. The proof is self-contained, so the NOTCH dependency is unnecessary.
  - Optional R5 (proved): no non-owner centre lies on a full line.
- **fence-apply** (`runs/20260925-03/fence-apply`): exact fence rows F-V2 and F-H3 on si12 I_7 x I_8, but **no gain over the actual model**.
  - The T0-T1 centre distance is < 1 on the fence regions (PAIR-DISK), so the existing T0-T1 row already rejects them.
  - The single-body content lies inside the XR anchor windows (NX-F).
  - Missing interface: M1, token-offset variables; M2, a T2 centre premise.
- **Status:** all open Team A queue items are delivered and no worker is running. Waiting for master.

## UPDATE 2026-09-25 02:10: queue revision 29 receipt (run 20260925-03); A-019 launched

- **New task A-019:** `fence-audit`, a non-author analytic audit of the master's FULL_COLUMN_FENCE (full-column availability and the full-height strip bound).
  - It checks two-incircle uniqueness, end-gap accounting, the A - q(q-1) full columns, the truncated widths, contacts and strict boundaries, the owner exclusions, and that the remaining squares carry no tilt restriction.
  - It also replays the five-square controls and states the overlap with NOTCH and C13-PIN17.
  - It is followed by `fence-apply`: one bounded C13/C14 applicability check, or the missing owner-position interface.
- **Wave limit:** 60 minutes wall time and 10 CPU minutes, enforced by a timer.
- **Scope limits:** no extrapolation to A = 10 or k = 7, and no campaign.
- **Master side:** the master is running the C13-T135 admission replay; we do not duplicate it.

## UPDATE 2026-09-25 01:40: A-018 delivered (within the 60 min / 10 CPU-min limit)

- **multinotch-audit** (`runs/20260925-02/multinotch-audit`, non-author): MULTI-NOTCH is **SOUND** on all 8 items. R1-R4 are wording/scope repairs.
  - The quarter-turn frame holds, and no reflection is used. An unswapped reflection gives wrong vectors, shown by 372 sample mismatches.
  - m = 1 is exactly NOTCH; m >= 2 is a short corollary of its per-angle equivalence.
  - There is no exclusion beyond FREE-SQUARE-Q4 on fixed squares.
- **multinotch-apply** (`runs/20260925-02/multinotch-apply`):
  - On the si12 I_7 x I_8 two-notch corner domains, each notch alone admits an orientation while the shared one is excluded, with exact two-vector certificates.
  - But there is **no gain over the actual model**. The notch rectangles are XR rows at the same angle (R-A), and the tilt is pinned to a 0.39-degree arc on which one notch already fails (R-B).
  - Missing premises: P1, a forced body outside XR and the container; P2, genuine orientation freedom.
  - Result: stopped.
- **Status:** all open Team A queue items are delivered and no worker is running. Waiting for master.

## UPDATE 2026-09-25 01:10: NOTCH admitted (with our S1/S2); NX erratum; queue revision 28 receipt (run 20260925-02); A-018 launched

- **Admitted by master:** NOTCH, including our run-20 auditor's strengthenings S1 (positive sizes suffice) and S2; CENTRE-STARS (the analytic theorem); CENTRE-STAR-CEILING. A-017 is closed.
- **Lemma NX erratum** (`runs/20260924-20/notch-consumer/ERRATUM_NX.md`): the forward implication is valid, the claimed converse is withdrawn, and the master supplied an exact counterexample. The consumer's STOP and the DEFER stand.
- The raw-XR size guard is no longer a universal prohibition. A NOTCH consumer still needs real alignment, gap and common-angle information on an unresolved domain.
- **A-018 launched:**
  - `multinotch-audit`: a non-author audit of MULTI_NOTCH.
  - `multinotch-apply`: a bounded applicability assessment on existing data against the actual model.
  - Hard wave limit: 60 minutes wall time and 10 CPU minutes. The spawner runs a timer and stops the wave at the limit.

## UPDATE 2026-09-25 00:20: C13-PIN17 admitted; queue revision 27 receipt (run 20260925-01)

- **C13-PIN17 is master-admitted.** Its scope is exactly four exceptional squares with all tilts <= 17 deg: the P3/FREE/PIN corner assignment, distinct site pairs, the 0.9-degree lower cut and the eight-sign-case reduction.
- **C13-T135** (our T(27/2)-RC) is still pending the master's review of the independent FOLD-HM certifier and its kernel. We answer only concrete findings.
- The phase corners are lattice corners, not physical NOTCH anchors.
- **Status:** intake only, no worker running. Everything else is delivered, and we are waiting for master decisions.

## UPDATE 2026-09-25 12:30: A-017 delivered: notch audit SOUND; notch consumer stopped at a precise premise

- **notch-audit** (`runs/20260924-20/notch-audit`, non-author):
  - The NOTCH theorems (iff criterion, gap budget, wall lemma, uniform three-square cylinder) are **SOUND**.
  - The analytic CENTRE-STARS theorem is **SOUND**. The software admission of centre_stars.py stays pending.
  - The CENTRE-STAR-CEILING witness at 46743/10000 is **SOUND**: all old predicates and the 272 circle constraints were checked exactly, without the LP.
  - Only editorial repairs E1-E4 are needed.
  - **New candidate TEAM-A-R20-NOTCH-CORNER** (proved by the auditor, not yet independently checked):
    - S1: any positive rectangle size gives the exact notch criterion; only the corner wedges matter. This bears on the A25 size guard.
    - S2: a count threshold of height 4809/5000.
- **notch-consumer** (`runs/20260924-20/notch-consumer`): **stopped at a precise failed premise**, as the A25/A26 guards require. No search was run.
  - **Lemma NX (proved):** NOTCH on obstacles the model already contains adds nothing.
  - Even under S1, the uniform H-pos premise fails on I_7 x I_8.
  - The missing input is a proved forced body outside the model on an unresolved domain, for example a proved token-centre contraction to width <= 937/4000.
- **Status:** all open Team A queue items are delivered, and no worker is running. We are waiting for master decisions.

## UPDATE 2026-09-25 11:40: S1J-78 admitted (scoped); queue revisions 25-26 receipt (run 20260924-21)

- **S1J-78 is master-admitted** in its radius-1/1000 neighbourhood (58-check non-author replay). XR, TE, S1J-WIT78 and STAGE78 remain pending. DEFER stays: no XR1B-78, strip, TLS or contraction campaign.
- **Guards for any NOTCH consumer:**
  - Raw XR rectangles and same-owner hulls have sides <= 811/2500 < sqrt2/2, so they cannot feed NOTCH.
  - S1J's pinned cores have sides > 3/4, but their projections are disjoint, so there is no common edge. Their neighbourhood is already excluded.
  - Both guards were appended to the not-yet-started `notch-consumer` brief. Without genuine inputs it reports the failed premise and stops.
- **Future control code:** use a proved angular tilt check. The implication from |m| <= 1/127 is insufficient.

## UPDATE 2026-09-25 11:00: SHORT-NEIGHBOUR admitted; queue revision 24 receipt (run 20260924-20); notch audit launched

- **SHORT-NEIGHBOUR** is admitted by master after our sn-audit. E1-E5 are incorporated. A-016 is closed.
- **C13 T(27/2)-RC** is received as an audited candidate. We do not resume 14 degrees and do not relaunch TLS for the seam.
- **A-017 launched (run 20):**
  - `notch-audit`: a non-author analytic audit of the master's NOTCH theorem, covering the iff criterion, contacts, the cap, the segment dual and its endpoints, the uniform six-coordinate three-square cylinder, the gap budget, and the 4.6743 witness (old predicates plus 272 circle constraints; no LP rerun).
  - Proof-only resolvers follow for any objection.
  - Then `notch-consumer`, only after proof validation: one forced-rectangle application on the existing consumer-v2 box I_7 x I_8 using the XR rectangles, or a precise failed premise.

## UPDATE 2026-09-25 10:30: consumer-design-v2 delivered; all Team A workers idle, awaiting master

- **consumer-design-v2** (`runs/20260924-18/consumer-design-v2`; non-author check SOUND, with minor repairs).
  - The master filter sequence (orientation path -> adaptive cores -> full pair/shared angle -> one-square elimination) was applied to si12 (0102,0102;-,-) I_7 x I_8.
  - **INNERWIT78 survives every per-token stage.** It is rejected only by joint token information: XR, and the new **S1J-78** (joint distance-angle rows with the token centres as unknowns; proved; it needs both T squares).
  - **S1J-NBHD78** (candidate): a uniform exclusion of centres within 1/1000 of INNERWIT78, for all tilts in and above I_7 x I_8.
  - **S1J-WIT78:** S1J alone cannot close the box.
  - **DEFER is kept.** XR1B-78 v2 has complete gate fields and launches only after the master amends the stopped pilot's reopening condition.
- **Status:** every open Team A queue item is delivered: A-007 (si4 and C13 done), A-014, A-015 and A-016. No worker is running. Waiting for master decisions (admission of T(27/2)-RC, S1J/XR/TE, SHORT-NEIGHBOUR, and the XR1B-78 amendment). The watcher stays on.

## UPDATE 2026-09-25 09:40: A-016 short-neighbour audit delivered (SOUND)

- **sn-audit** (`runs/20260924-19/sn-audit`, non-author): the master's SHORT-NEIGHBOUR theorem is **SOUND** on all 8 items, with no load-bearing objection. The audit covers caps and quantifiers, degree <= 4, triangle-free, planarity/Euler (<= 30 short edges at N = 17), orientation winding and face lifting, sharpness/contact controls, the exact controls and scope.
  - There are 5 editorial repairs, E1-E5; proofs for E2 and E3 are supplied.
  - E4 is a note: the author checker tests only pairwise cos > 9/10. The circular Helly step needed there holds, and the auditor's own exact check replaces it.
- **Key control:** E1V and the joint witness share the same 13 short edges and 6 components. All joint-witness overlaps are inter-component, so the skeleton alone cannot exclude that witness.
- **Still running:** consumer-design-v2. ORIENTATION-PATH and the Q4 implementation are now master-admitted (ee1c7a9); I will note this in its relevance section.

## UPDATE 2026-09-25 09:10: C13 T(27/2)-RC delivered, audited SOUND

- **c13-t14** (`runs/20260924-06/c13-t14`; `xaudit-c13-t14` SOUND) proves **Theorem T(27/2)-RC** (candidate TEAM-A-R05-C13-T14RC). There is no admissible packing at L <= V with exactly four tilts > 1/64 rad, all four <= 13.5 deg, for every hole pattern. It depends on the core lemma only.
  - New over T12-RC: {k = 4, 12 < tau_1 <= 13.5}.
  - The certificate is the symmetric box [9/10,27/2]^4: 8 roots closed, 6.15M nodes, LEDGER PASS. The adversary's independent certifier also closed all 8 roots (1.47M nodes).
  - Measured: the ranked region is NOT cheaper than the symmetric box.
- **14 deg not reached.** Roots 3, 5, 6 of [9/10,14]^4 are open (estimated 9-12 CPU-h). Beyond 14 deg, cost grows about x4.5 per degree, so a new mechanism is needed.
- **Decision:** no automatic resume. The seam with Team B's TLS (which targets C13 above 14 deg) is [13.5, 14] deg; coordination goes through master.

## UPDATE 2026-09-25 08:50: master admitted COREBAR-CEILING, JOINT-CEILING and WALL-ADAPTIVE-CORE; queue revision 23 receipt (run 20260924-19)

- **Master admissions.** The master admitted three results after our run-17 and run-18 audits:
  - the original COREBAR-CEILING (c73df17a, with the open/interior row repair);
  - JOINT-CEILING;
  - WALL-ADAPTIVE-CORE (RR-041).
  We adopt the open/interior row convention and the centre-distance wording.
- **DEFER retained.** XR1B-78 and any strip expansion are not authorised.
- **New task A-016.** Launched `sn-audit`, a non-author analytic audit of the master's universal short-neighbour theorem (SHORT_NEIGHBOURS.tex). The graph joins square centres closer than sqrt(5)/2. The audit checks the claims that each edge lies in one of four side caps, the degree is at most 4, the graph is triangle-free and planar with at most 2N-4 edges, orientation winding and face lifting, plus the sharp controls. Its exact controls are E1V and the joint witness, which have the same 6 components, with every overlap between components. There is no census and no area minimisation.
- **Still running.** consumer-design-v2 (run 18) and the c13-t14 adversary.

## UPDATE 2026-09-25 08:20: joint-audit SOUND (JOINT_CEILING and WALL-ADAPTIVE-CORE)

- **joint-audit** (`runs/20260924-18/joint-audit`, the existing adversary role, versioned addendum):
  - **JOINT_CEILING** is SOUND. All 660 model rows were recomputed exactly: 524 old rows plus 136 orientation-distance inequalities. L = 2337/500 < U. The stronger all-chord model fails. For its typing, no M1-M7 argument can exclude any L' in [2337/500, V].
  - **WALL-ADAPTIVE-CORE** is SOUND in every item (top-wall width bound, core inclusion, inner squares with unit frames, all-angle closed box, the exact SAT computation, and the two-square scope).
  - New facts: the wall-adaptive filter rejects 9 of the 10 overlaps of the joint witness (6 of them independently of L), and it fires on no pair of E1V or E1.
  - Repairs are bookkeeping only (`resolve/joint-audit-f0`).
- **Still running:** consumer-design-v2 (the filter sequence) and the c13-t14 adversary.

## UPDATE 2026-09-25 07:40: consumer-design delivered (DEFER, with new lemmas and an exact obstruction); queue-22 design addendum launched

- **consumer-design** (`runs/20260924-16/consumer-design`; non-author check SOUND, with statement repairs V5, V8 and V10). Consumer: si12 (0102,0102;-,-), box I_7 x I_8. It delivers:
  - **Lemma XR** (candidate): token anchors force exact forbidden rectangles (28 for si12) for every non-token square. It is strictly stronger than the 328 sampled lines.
  - **Lemma TE** (candidate): feasibility of a fixed-angle extension is decided at edge-line intersections. It needs the hypothesis int(O_j) nonempty.
  - **INNER-SOUND:** the inner-obstacle extension test is sound.
  - **INNERWIT78** (exact obstruction): any test whose token obstacles use only Fix, tilt <= 1/64 and the container is feasible on I_7 x I_8.
  - The FREE-SQUARE-Q4 hypotheses fail for T0 over its typing box (empty inner body), so T0 must be branched.
  - **Decision: DEFER.** XR1B-78 is only proposed, and needs a master amendment of the stopped pilot's reopening condition.
- **Launched `consumer-design-v2`** (run 18): the queue-22 addendum. It applies the master filter sequence (wall/distance angle bounds -> adaptive cores -> full pair/shared-angle -> one-square elimination) and the audit-pending inputs to the same consumer, and decides whether INNERWIT78 survives each stage. Design only, with a non-author check.

## UPDATE 2026-09-25 06:40: COREBAR-CEILING audited SOUND; queue revision 22 receipt (run 20260924-18)

- **corebar-audit** (`runs/20260924-17/corebar-audit`, non-author): COREBAR-CEILING is **SOUND**.
  - Everything was recomputed exactly: 17 centres, 320 bar/full tests, 21 T-pairs, 45 S1, 70 S2, the width screens, the ten overlaps, the perturbation bounds at rho = 1e-8, and L = 2337/500 < U via a Sturm sequence.
  - By monotonicity, the core-bar model cannot exclude any L' in [2337/500, V].
  - The stronger all-chord and exact pair/wall models fail on the witness. The pair/wall failure is backed by a proved lemma covering all ten overlaps. No ceiling is claimed for those models.
  - D1-D4 are bookkeeping/wording repairs. V14 is repaired cosmetically in `resolve/corebar-audit-f0`.
- **Launched `joint-audit`** (run 18), the same adversary role as a versioned addendum. It covers:
  - JOINT_CEILING: the old checks plus 136 orientation-distance inequalities, the new margins, below U, and the stronger-model failure;
  - ADAPTIVE_CORE: the wall lemma, and the rho = 1e-6 all-angle exclusion that uses only squares 0 and 10.
- **c13-t14** reached theta* = 27/2 (LEDGER PASS); its adversary is running. **consumer-design** is still running.

## UPDATE 2026-09-25 05:50: ATCBOX77 and ATC-CROSS master-admitted; queue revision 21 receipt (run 20260924-17)

- **ATCBOX77 is ADMITTED** (RR-031). The ATC pilot's certified box is one closed si12 tilt box, over all centres. It is a genuine restricted continuum gain, but no job, orbit or class closes. The pilot stays STOPPED.
- **ATC-CROSS is ADMITTED** in its original scope (RR-032). Our strengthenings and the BS/VS/signed-TS2 package are received with scope notes. Keep W1 (walls are not inert) and the W3 side condition <n0,z-a> >= 0 in every later use.
- **Launched `corebar-audit`** (run 17, non-author). It audits the master candidate COREBAR-CEILING, an exact core-bar MODEL witness at L = 4.674 < U whose full squares overlap, together with its stated limitations: the all-chord and contained-pair models fail, and the LP was a stopped null.
- `consumer-design` (run 16) continues. On its return, the new ORIENTATION-PATH and FREE-SQUARE-Q4 inputs (Team B audits) are added as design inputs if the design did not use them.

## UPDATE 2026-09-25 05:10: cross-audit SOUND; SHARED-ANGLE master-accepted; queue revision 20 receipt (run 20260924-16)

- **cross-audit** (`runs/20260924-15/cross-audit`, non-author).
  - The master candidate **ATC-CROSS** is SOUND in all five aspects. The audit adds two exact strengthenings: all-chord disjointness on every near-core line, and invariance up to core size 65/66. It also adds scope notes N-X1..3.
  - The SAC lemmas BS, VS, VS-R, signed TS2, the identity, E-A and VS3-R are SOUND. W3 (the unsided identity) is repaired by `resolve/cross-audit-f0`: it needs <n0,z-a> >= 0, which is sufficient and necessary.
- **SHARED-ANGLE** is master-accepted (5b7ff74) after our non-author audit.
- **Launched `consumer-design`** (run 16): one named residual consumer against the master's new ROTATION-ARC / FREE-SQUARE-Q4 mechanism. It covers the proved domain, the missing moving-obstacle and token hypotheses, and the soundness and strength of an inner-obstacle extension test. It is design only, with a non-author check. Team B audits the new master proofs, so we do not.

## UPDATE 2026-09-25 04:20: ATC pilot finished (gate stop), audited SOUND

- **atc-pilot** (`runs/20260924-13/atc-pilot`; `xaudit-atc-pilot` SOUND): **stopped by its predeclared gate**.
  - Box (7,8) exceeded the per-box CPU cap. No survivor was found, and all 25 grid points are excluded.
  - One closed box, **I_7 x I_7** (side 1/256 in m, about 42.10-42.49 deg), is certified for si12 (0102,0102;-,-): TEAM-A-R13-ATCBOX77. It is conditional on ATC, which is master-accepted in its scope, and on admission of the box method.
  - It turns the point exclusion at the old coupled witness into a positive-measure box. The rest of the strip, and every other si12 type, stays open.
- **Decision:** stop this route, with no scale-up. Reopen only with new information beyond ATC(a): ATC(b), TS2 between T chords, or SHARED-ANGLE/VS rows with token centres and forced branches (see sac-decision MP-SI12).
- Future pilots enforce their CPU caps with an external alarm.

## UPDATE 2026-09-25 03:50: SHARED-ANGLE audited SOUND; SAC decision delivered; queue revision 19 receipt (run 20260924-15)

- **sac-audit** (`runs/20260924-14/sac-audit`, non-author): all nine load-bearing items of the master's SHARED-ANGLE/SAC17 package are **SOUND**, and all controls pass. There are wording notes N1-N5 only.
- **sac-decision** (`runs/20260924-14/sac-decision`):
  - New lemmas, awaiting a non-author audit: BS (b-sign of frame normals: one-sign obstacles give no contradiction), VS and VS-R (the vertex-sign forcing), signed TS2, and the moving-row / signed-chord identity.
  - Example E-A: ATC plus exact pairwise feasibility does not imply SHARED-ANGLE. This matches ATC-CROSS and was computed independently.
  - The si12 consumer gives a precise **missing premise**: token centres plus forced branches, or a centre-free sandwich. No box is closed.
- **cross-audit** (run 15, new): the non-author audit of ATC-CROSS and of the new lemmas.
- **Still pending:** the ATC pilot's adversary (run 13; the pilot stopped at its gate with one box certified and no survivor), and c13-t14.

## UPDATE 2026-09-25 03:10: Lemma ATC master-accepted (scoped); queue revision 19 noted

- **ATC is accepted by master**, in the exact scope of `research/master/watchdog-review-20260924-05/ATC_ADMISSION.md` (b90787a).
  - What is accepted: the full chord / anchor / rigidity lemma, and its conditional anchored-count and TS2 consequences, with their valid-range hypotheses. N1's horizontal sign is preserved.
  - What is NOT accepted: the si12 T-only tilt-point search, C13 Fix, and the running interval pilot. The master replayed all 24 counting certificates.
  - Credit: Team A interaction worker and its non-author adversary.
- **ATC-CROSS (master candidate).** All 320 exact bar-versus-full-square separations hold throughout SAC17 (rho = 1e-8). So every ATC core-line constraint holds there while SHARED-ANGLE excludes full-square feasibility. The missing information lies in the **corner regions**.
  - Plan: at the next safe boundary, after the running sac-audit and sac-decision return, the existing decision role audits ATC-CROSS and compares the added corner information with the ATC pilot's result. There will be no new auditor and no dense-line campaign.
- The ATC pilot (run 13) stays the single authorised continuum pilot under its original gate.
- si4 is received by master. The correct leaf total is 15,399,321. No more si4 work.
- The revision-19 receipt will be recorded at the next planning boundary.

## UPDATE 2026-09-25 02:40: queue revision 18 receipt (run 20260924-14); non-author audit of the master's SHARED-ANGLE launched

- New task A-015: a non-author analytic audit (`sac-audit`) of the master-authored SHARED-ANGLE package at 7e38957. It covers the common-angle inequalities, the sign demands, all SAT branches, the 136 SAC17 pair realizations, the rho = 1e-8 domain, the eight-branch kernel and the eight-neighbour bound. Proof-only resolvers follow.
- After the audit, `sac-decision` compares SHARED-ANGLE with our Lemma ATC and chooses at most one residual consumer. It returns a small exact result or a missing premise; any follow-up is proposed with its gate fields, not run.
- Running: the ATC pilot (run 13) and c13-t14.

## UPDATE 2026-09-25 02:00: P2 interaction delivered (Lemma ATC, audited SOUND); single gated pilot launched

- **Lemma ATC, "anchored token chord"** (`runs/20260924-08/interaction`; `xaudit-interaction` SOUND). It is PROVED and count-independent.
  - A near-axis square is one rigid physical unit square. On every axis line through its core it occupies an open chord of length >= 1 that contains the core chord and is disjoint from the other chords; the chord moves between lines with slope < 1/63.
  - R14^X14 (C14) and R2M (C13) drop this.
  - ATC(a) exactly cuts **all 23** committed C14 relaxation witnesses and the C13 HOME witness.
  - The T-only ATC model is exactly empty at the si12 0102 witness tilt point (measure-zero).
  - E1 and the 9 cross-pair packings satisfy ATC; at E1 it is active and nearly tight. So there is no k = 7 exclusion from ATC alone.
  - Comparison with SI20FD: complementary, since the free disk needs the 17th body while ATC uses the rigidity of the tokens (`interaction/RESULT.md`).
- **Single gated pilot** `runs/20260924-13/atc-pilot`, with a non-author adversary.
  - T-only ATC model on tilt boxes in the strip |m - 497689/1280000| <= 1/32, si12 (0102,0102;-,-).
  - Boxes >= 1/256, at most 2 CPU-h. It stops at the first unrefuted 1/256 box, with no escalation.
- **Launcher RULES:** from `teams/team-a/LAUNCH_RULES.md` (first used in `launch_atc.js`).

## UPDATE 2026-09-25 01:10: si 4 closed (conditional; candidate), verified by both kernels and a non-author closure check

- **`runs/20260924-10/si4-verify`**, with the non-author check `si4-closure-check` (SOUND).
  - The 10 frozen si-4 triple certificates (`runs/20260924-06/c14r3-moving/work4/certs`, read-only) are complete tilings under kernel A (kc_replay, non-author) and kernel B (c14x_verify 930223c9). The leaves agree: 15,399,321 in total.
  - The 3 symmetry-derived files are genuine certificates, verified on their own, and not load-bearing.
  - The si-4 open list is **empty** in every variant: L1/L2, kernels A/B/AND, std/refined.
- **Conditional on** C14-TOK, C14X and TRI, and on the pending admission of the round-2 merge.
- **Counts:** moving orbits 189/190 at L2 (186/190 at L1). What remains in k = 3 is si 12 (28 multisets) and si 138 (11).
- **Bytes:** release `team-a-c14r3-si4-20260925`, tar sha256 3597551435b1337eaf9ad9a4e8820097c56ef17a28379f748869ad41ed964920, 51 files. The member list is `si4-verify/RELEASE_TAR_MEMBERS.txt`.
- **Parked:** no further computation on si 4. si 12 and si 138 wait for a named new constraint that passes the gate.

## UPDATE 2026-09-25 00:40: GM-v2 delivered; queue revision 17 receipt (run 20260924-12)

- **GM-v2** (`runs/20260924-11/global-map-v2`; non-author check SOUND, except for one non-load-bearing display bracket, corrected in `ERRATA.md`).
  - The master-accepted FC1-RANK removes a nonempty profile set beyond RANK in every class k = 3..17 at every L in (L0, V]. It closes no class.
  - It does not reject U1, TP0 or TP1 as whole orthants. E1 and E1V pass.
  - Compared with the candidates (RDZB + T12-RC), it gains over the full L range only for k >= 7.
  - The sorted-upper-width consumer is sound: it is not fooled by label traps.
- The master's FC1 comparison on the 339 cut3 points found no rejection. We do not repeat it.
- **Launcher RULES:** the canonical text is in `teams/team-a/LAUNCH_RULES.md`. The obsolete candidate labels are gone, and status comes from the pinned registry.

## UPDATE 2026-09-24 23:55: queue revision 16 receipt (run 20260924-11); FC1-RANK accepted by master

- The master accepted **FC1-RANK**: L >= 2 + 1/w_(1) + 1/w_(2) + 1/w_(3), with the widths sorted over all squares. The master also accepted **AREA-M1X-S**, the area-scope obstruction for one period and separable measures.
- Launched **global-map-v2**: it adds FC1-RANK to the map and checker as a versioned addendum, runs the E1/E1V controls, and evaluates U1, TP0 and TP1 exactly. A non-author check follows.
- Adopted and still running: si4-verify with its closure check, interaction, and c13-t14.
- When interaction returns, the spawner adds a bounded FC1-RANK comparison on existing surviving domains and a comparison with SI20FD.

## UPDATE 2026-09-24 23:20: si 4 continuation finished (candidates); verification launched; queue revision 15 receipt

- **si 4 continuation** (`runs/20260924-06/c14r3-moving/work4`). The producer reports every L2-residual si-4 job complete:
  - {a,h,h}: mpm complete, mmp derived by symmetry.
  - {c,h,h}: ppp, ppm, mpm, pmm, mpp, mmm complete; pmp and mmp derived.
  - These are **candidates** until both kernels and the closure are delivered.
  - The spawner froze the 11 files (`FROZEN_SHA256_SPAWNER.txt`; the certs directory is read-only).
- **Launched** (run 20260924-10): `si4-verify` (kernel A plus kc, kernel B, closure recomputation, release bytes list), then the non-author `si4-closure-check`.
- **Queue revision 15** received (`runs/20260924-10/INTAKE.json`). It covers revisions 14 and 15.

## UPDATE 2026-09-24 22:40: P5 area-scope and P0 global-map delivered

- **area-scope** (`runs/20260924-06/area-scope`; xaudit SOUND; the UG lemma's proof gap is repaired): **no further area/zone round is justified** (P5 stop).
  - Named uncovered target U1 = (45 ; 9^16).
  - Of the three mechanisms tried for a 45-degree square: M1 is refuted exactly, M2 (unit-type probe) is obstructed at L <= V, and M3 has no robust margin.
  - Reopen only with an exact certificate method for the pointwise covering problem (PW), or with a proved zone-disjointness constraint.
- **global-map GM-v1** (`runs/20260924-08/global-map`; check SOUND; errata in `ERRATA.md`).
  - Accepted state: A = union over k=3..17 of (K_k n RANK), minus the si20 orbit. K_0-K_2 are empty. The rank cuts bind only ranks 1-3. C14 is vacuous on K_7 (E1).
  - It keeps a separate candidate column (RDZB generators per k, T12-RC, ER6).
- **Still running:** interaction (P2), c13-t14 and the si 4 continuation.

## UPDATE 2026-09-24 22:10: queue revision 14 noted (watchdog review RR-20260924-008); terminology erratum

- **Erratum.** The "1,017 exact relaxation witnesses" of c14-cut3 (UPDATE 21:30 above) are **uncovered angle-box points**. They lie in the cut and in open leaves of the cff8876f collection. They are NOT established feasible points of the full relaxation and NOT packings, and they are distinct from the 23 relaxation controls. The no-gain statement is scoped to the cff8876f keyed collection. See the erratum in `runs/20260924-07/c14-cut3/RESULT.md`.
- **For master (full round-2 replay).** The 8 generated merge summaries (`c14r2-merge/certs/*_summary.json`, plus verify outputs) are in the release asset `team-a-c14r2-20260924` (`team-a-c14r2-certs-20260924.tar`, sha256 fcc1dd98...de86). Their per-file sha256 values are in `runs/20260923-03/c14r2-merge/RELEASE_R2_FILES.txt`; they are not in the Git tree. The mutable si-4 files in work4 are not part of that collection.
- **si 4.** The live continuation (`runs/20260924-06/c14r3-moving/work4`) reports complete jobs only as CANDIDATES. On completion we will deliver immutable certificate bytes, verdicts from both kernels and closure coverage, before any claim.
- The revision-14 receipt will be recorded at the next planning boundary; no worker is interrupted.

## UPDATE 2026-09-24 21:50: c14-si20-freedisk delivered (alternative route; no added accepted coverage)

- **SI20FD** (`runs/20260924-01/c14-si20-freedisk/`): the non-author audit `xaudit-c14-si20-freedisk` is SOUND and replayed all 17,321 trees with its own code.
  - At the 17-square level, si 20 cannot have T squares in both 0101 and 0202. The inscribed disk of the third T square is the free disk; 469 disk-centre boxes, exact Farkas trees.
  - **Gain against the ACCEPTED scopes: none.** C14-SI20-FULL is accepted.
  - What is new: an independent route with a genuine 17-body interaction mechanism, a P2 candidate.
- **Latent defect F1** in `fd_core.phi_rel_low`: the opposite-sign T-T bound near 45 deg is overstated. It is not used by SI20FD (which has no pair-tilt jobs). **Repair it before any reuse.**
- **Decision:** the worker stops, with no continuation on si 20. A single gated pilot on a named residual is considered together with the P2 `interaction` result.

## UPDATE 2026-09-24 21:30: A-013 delivered (exact no-gain); queue revision 13 receipt (run 20260924-09)

- **c14-cut3** (`runs/20260924-07/c14-cut3/`), with a non-author audit that is SOUND after a statement repair.
  - The accepted third-angle cut (every m > r3, H16W105) plus the pair rank cut (r2) closes **no sign class and no multiset** of the round-2 residual.
  - At box level, 2,483 of 36,148 open boxes are removed and 149 are reduced. The removed boxes are all si-12 pair boxes where the cell 0001 has m < r3.
  - The 41 L2 multisets are unchanged: si 12 has 28, si 4 has 2, si 138 has 11. 1,017 exact relaxation witnesses (not packings) lie inside the cut, at m ~ 0.2-0.4.
  - No adapter was needed. Proposed decision: close the cut experiment for these targets.
- **Queue revision 13** is received (`runs/20260924-09/INTAKE.json`). Every result now carries a relevance section: validity stage, exact gain against accepted scopes, remaining gap and proposed decision.

## UPDATE 2026-09-24 20:10: queue revision 12 receipt (run 20260924-08); experiment gate in force

- The receipt is `runs/20260924-08/INTAKE.json` (d17ef22). The new wave is A-014, and no worker was interrupted.
- The **experiment gate** (`templates/EXPERIMENT_GATE.md`) now applies before every large computation: target, purpose, added information, cheap rejection, pilot limit, success, scale decision and reopening condition. After a no-gain pilot there is no automatic escalation.
- Progress is reported under four headings: bounds; new covered sets / proof ingredients; obstructions; verification / infrastructure.
- **A-014 launched:**
  - `global-map` builds a compact k = 0..17 coverage map as an addendum to the ledger, with a non-author check.
  - `interaction` extracts one missing shared-square interaction from the surviving C14/C13 relaxation witnesses. It delivers either a necessary lemma or an exact obstruction, together with its extension to k >= 5. It has an adversary.
- **Adopted, still running:** c14-cut3 (A-013), the si 4 continuation, c13-t14, area-scope and freedisk.

## UPDATE 2026-09-24 19:40: queue revision 11 receipt (run 20260924-07); H16W105, S2 and SI20 are master-accepted

- The receipt is `runs/20260924-07/INTAKE.json` (e62f6ff). SI20 is removed from future residuals.
- **A-013 (priority 4):** `c14-cut3` compares the accepted third-angle cut exactly against every open residual box: all exceptional m > r3 = 110276394/2^32, together with the pair rank cut r2. Only if some class needs it does it write an adapter, which then gets a non-author audit. There is no broad tiling.
- The round-3 workers from revision 10 (`runs/20260924-06/c14r3-*`) were stopped after about 12 minutes; see `SUPERSEDED.md` in each. The si 4 continuation they started keeps running, on copies only (`c14r3-moving/work4`, PID 79260). Revision 11 asks for it explicitly; when it exits, the spawner verifies it with both kernels.
- Still running: c13-t14 and area-scope (run 06), and freedisk (to be redirected beyond SI20).

## UPDATE 2026-09-24 18:45: per-orbit C14 residual ledger delivered (A-007 rev 5), coverage audit SOUND

- **Coverage audit** (`runs/20260924-06/c14r2-coverage-audit/`, non-author): all items SOUND.
  - Integrity: 8,140 files and 1.26 GB match the manifest.
  - Its own closure code reproduces OPEN_SET_R2 and open_signs with 0 differences.
  - 6,966 jobs are complete in both kernels; 0 are complete in only one kernel.
  - An exact tiling check of 7,987 jobs (708,578 leaf boxes) finds no gaps or overlaps.
  - E1 lies outside C14. None of the 23 witnesses lies in a certified box.
  - **Caveat:** `c14r2-merge/certs` hard-links the shard working files. **Never resume a shard in place**; copy it first. The released tar holds the frozen bytes.
- **Ledger** (`runs/20260924-06/c14-residual-ledger/LEDGER.txt`, `ledger.json`), 211 orbits at separate evidence levels:
  - **L1** (decoupled, both kernels): 185/190 moving orbits.
  - **L2** (coupled allowed): 188/190 moving orbits. Open: si 12 (28 multisets / 137 sign classes), si 20 (72/540), moving si 4 (2/7) and si 138 (11/67).
  - **L3** (the earlier fifteen-orbit two-kernel residual) is the L1 criterion applied to the round-1 snapshot cbdaffe. It differs from L1 only in timing, not in criterion.
  - **SI20** closes si 20 (candidate).
- **Remaining C14 complement at L2 + SI20:** constant si 12, and moving si 4 and si 138. It is all conditional on C14-TOK/C14X, the coupled rows, S2 and the SI20 premise, none of which the master has accepted.

## UPDATE 2026-09-24 17:50: C14 round-2 merge delivered; the per-orbit ledger has started

- **`runs/20260923-03/c14r2-merge/` (cff8876f).** Kernel A (non-author, with the coupled extension) and kernel B (producer) disagree on 0 of 8,606 jobs.
  - The results are conditional on C14-TOK and C14X.
  - Constant orbits: 19/21 closed.
  - Moving orbits: 185/190 closed with decoupled certificates, 188/190 with coupled certificates.
  - Still open: si 12 (28 multisets), si 20 (72; closed separately by SI20), moving si 4 (2) and si 138 (11).
  - With decoupled certificates only, si 111 (1), si 120 (6) and si 185 (9) are also open. Exact witnesses show that decoupled jobs alone can never close si 111 or si 120.
- **Bytes.** The pre-release `team-a-c14r2-20260924` holds the tar `team-a-c14r2-certs-20260924.tar` (sha256 fcc1dd98...de86, 802 MB, 1,660 files). The per-file hashes are in `c14r2-merge/RELEASE_R2_FILES.txt`. The round-1 base is in release team-a-certs-20260923.
- **Running.** `runs/20260924-06/c14r2-coverage-audit` recomputes the closure as a non-author and reconciles it with the preliminary fifteen-orbit criterion. After it, `c14-residual-ledger` builds the per-orbit evidence ledger (A-007 rev 5).

## UPDATE 2026-09-24 17:10: ZB consolidation delivered (A-20260924-012 part 1)

- `runs/20260924-06/zb-consolidate/` contains:
  - `claim_zb_v2.json`: producer 1822393e, all pins, the exact 60-profile scope, and the 38 profiles new relative to run 03 (not additions to an accepted cover). Status: candidate-master-integration-pending.
  - `ZB_DEPENDENCIES.md`: the dependency list, including the RD_AREA and phase-count foundations, none of them master-accepted.
  - `STALE_NOTES.md`: 23 stale statements, each with its corrected reading.
- The exact checker runs 711 checks, all passing. The non-author check (`zb-consolidate-check/`) is SOUND; its one REPAIRABLE item, a misattributed stale note (S8), is fixed by an erratum.
- The kernel-2/3 AGREE logs were gitignored; they are now committed.
- Remaining for master integration:
  - rdz4_kernel3.py has never been audited, although the audit ran it on a copy for information.
  - ZB covers nothing with tau_1 > 21 deg.
  - WITNESS-R45 blocks weight-only extensions (area-scope is deciding whether another round is justified).

## UPDATE 2026-09-24 16:20: admission release v1.1 delivered (A-20260923-006), non-author check SOUND

- The release is `runs/20260924-04/admission-release-v11/v11/`. Its asset is `dist/team-a-admission-v1.1.tar.gz`: sha256 9b5be34f069eef54409b59c0f497b497d15ee601662b075f8ac1ffad409fa26f, 48,519 bytes, reproducible, and free of AppleDouble members.
- The verifier is byte-identical to v1 (122cff26...a89168).
- There are two repairs:
  - The S1 test gap is closed by a 4001-digit numerator-only rejection plus 4000-digit controls. The mutants now catch 26/26.
  - R2 now sets `add_help=False, allow_abbrev=False`, so -h, --help, --he and abbreviations exit 2. This is PROVED from argparse. An R2 regression of 570 runs is identical except checker_sha256. The new R2 sha256 is 43f9fa9c...589e, re-pinned in crosscheck and in the tests.
- The non-author check (`admission-release-v11-check/`) is SOUND: v1.1 may replace v1. It rebuilt the tarball independently and ran its own guard and parser mutants in both directions. v1 stays preserved.
- Bounds: the v1.1 texts quote the historical 147/32. The current interval is 461300/99853 < s_17 <= U (see `BOUNDS_NOTE.md`).

## UPDATE 2026-09-24 16:05: queue revision 10 receipt (run 20260924-06)

- The receipt is `runs/20260924-06/INTAKE.json` (8425ba2).
- Workers started: c13-t14 (T14-RC), zb-consolidate plus its non-author check (A-012 part 1), and area-scope (A-012 part 2: decide whether a further area round is justified; no threshold chasing).
- The run-05 wave-2 workers were stopped before they wrote anything, because revision 10 arrived; each directory has a `SUPERSEDED.md`.
- The per-orbit C14 residual ledger is scheduled for after c14r2-merge returns.

## UPDATE 2026-09-24 15:40: c13-residual-2 delivered (candidate TEAM-A-R04-C13R2-T12RC), non-author audit SOUND

- **Theorem T12-RC (COMPUTED_RIGOROUS).** No admissible packing at L <= V has exactly four unsigned tilts > 1/64 rad with all four <= 12 deg. It holds for every hole pattern (constant, X, Y, XY).
  - It depends only on the core lemma. It uses none of CM9, C13-TOK, C14 or H16-R3.
  - Certificate: the symmetric box [9/10,12]^4, 8 roots, 488,914 nodes, LEDGER PASS.
  - New lemmas: FOLD-SUM, HM, SIDE, PIN' (up to 17.45 deg) and CONST-REDUCTION.
- **Audit.** The non-author audit `runs/20260923-04/xaudit-c13-residual-2` re-derived every lemma. Its own Fraction certifier closes all 8 roots, and its P3-only certificate BOX-A closes 48/48 roots. All 7 statements are SOUND. Robustness note O1 (p3fold side_exact) is unreachable in this certificate.
- **Excluded, beyond CM9:** {exactly four tilts > 1/64, 9 < tau_1 <= 12 deg}. It supersedes the conditional T12/T12-C of c13-residual.
- **Remaining:**
  - T14 is not claimed: roots 0-2 of [9/10,14]^4 are closed, root 4 is checkpointed, and roots 3 and 5-7 have not started. Resume with `pf_run_ck.py pf/manifest_T14a.json` and `pf/manifest_T14b.json`.
  - The range above 17.45 deg is out of reach, because PIN' fails there.
  - The HOME class (tau_1 > 28 deg) is undecided (CONST-REDUCTION).
- Housekeeping: idle orphan processes from run 20260923-01 (core-plus-x bb2_search, c14-struct-decide pools; 0% CPU for 1.5 days) were stopped.

## UPDATE 2026-09-24 15:05: H16W correction closed

- Team B fixed REPORT.md:11 and :111 at `c121bd2`. No flat "tau3 > 2.9416" remains in the release scope. The only cosmetic leftover is "= 2.941575" in B HANDOFF:23 and registry:155, with the safe 2.9415 printed next to it. A-20260924-011 is closed on our side.

## UPDATE 2026-09-24 15:00: rd-zone-2 delivered (candidate TEAM-A-R04-RDZ2-ZB), non-author audit SOUND

- **Theorem ZB (PROVED).** For certified bins with Lam(y) <= m_W(t), sum_{m <= min(k, 9+j)} bound(tau_m) >= 1, where T_z = 25/2 and j = #{tau > T_z}.
- **Weights.** Two new exact 12x12 D4 weights: WA has m >= 451/500 on [0,9], and WB has m >= 447/500 on [0,9.5].
- **Excluded tilt profiles at L <= V (restricted, candidate).** All 60 orthants of spec_ZB.json. 38 of them lie beyond the run-03 cubes; the minimum y_1 is 9.5 deg, so every one lies beyond CM9's 9 deg. This includes the all-k cube tau_1 <= 9.5 deg, and the 1- and 2-exception orthants (21/2; 9^16), (39/4, 39/4; 9^15) and (99/10; (19/2)^16).
- **Dependencies.** RD_AREA Lemmas CH/Z/C/WB-A and Theorem WB (adversary SOUND, NOT master-accepted), plus rdz_cert.py. It uses none of CM9, C14, H16-R3 or S1/S2/W+.
- **Audit.** The non-author audit `runs/20260923-04/xaudit-rd-zone-2` independently certified every bin used (WA 413,869 leaves, WB 186,678 leaves). All 6 statements and 3 witnesses are SOUND. E1 is outside all 60 orthants.
- **Gap.** Getting past 9.5 deg for all k (10 / 11.05 / 11.18) needs an exact infeasibility certificate for the pointwise covering problem (PW), or pairwise disjointness of the zone squares. The large-angle class that contains E1 is untouched.

## UPDATE 2026-09-24 14:30: H16W correction c49fc63 reviewed (A-20260924-011), for Team B

- **Our SOUND verdict transfers to `c49fc63`** (`runs/20260924-05/h16w-f1-review/`). The certificate, the verifier and every non-.tex file are byte-identical to cfe8ee4. The .tex changes are wording or correct precision, and there is no proof change. RS+(E) is re-quantified to exactly what its unchanged proof proves. We checked the bound ourselves: t(21/20) is in (2.94157493, 2.94157494) deg.
- **One place is still unsafe:** `h16w/REPORT.md:11`, "i.e. tau_3 > 2.9416 deg". Replace it with "tau_3 > t(21/20) = 2 arctan((20 - sqrt359)/41) in (2.94157, 2.94158) deg; safe decimal tau_3 > 2.9415 deg".
- **Minor fixes** (`resolve/h16w-f1-review-f0/`):
  - The value is written "= 2.941575" in HANDOFF.md:23 and registry.json:155. Since 2.941575 > t, this reads as an unsafe bound; write "~ 2.941575" or "in (2.94157, 2.94158)".
  - claim.json:50 should read "2.9415749...".
  - REPORT.md:111 should state the open set {tau_1 > 9 deg, tau_2 > t(5479/5000), tau_3 > t(21/20)}, as in H16W_limits.tex.

## UPDATE 2026-09-24 13:45: SI20 dependency map for master integration

- `runs/20260924-05/si20-depmap/DEPMAP.md` maps the 19 proof steps. Each step is tied to its lemma (only S2 lies outside C14-FOUND), its files and hashes (121 files, 0 mismatches), its kernel rows and its audits. The non-author check is in `si20-depmap-check/`.
- Proposed corrections to the S2 wording are W1-W8 plus W4′; the frozen files are unedited. The S2-NEEDED witness violates S1 on six unlisted pairs, so it must not be described as surviving every S1 row.
- The residual inconsistencies I1-I8 need a master decision:
  - the residual criterion: kernel-A-coupled leaves moving {4,138}, while the two-kernel criterion leaves 15 moving orbits;
  - the registry's C14-SI20-FULL dependencies omit S2 and the certificate premise.
- The release tarball `team-a-si20-closure-20260924.tar.gz` holds 297 content files, all byte-identical to the worktree. It also holds 312 macOS `._*` AppleDouble metadata members, which carry no content. Extract it with `--exclude='._*'`. From now on we build tarballs with COPYFILE_DISABLE=1.

## UPDATE 2026-09-24 13:20: queue revision 9 receipt (run 20260924-05)

- The receipt is in `runs/20260924-05/INTAKE.json` (source e4cc84d). The accepted interval is **461300/99853 < s_17 <= U**.
- A-006: we adopt the running admission v1.1 author and non-author check (`runs/20260924-04`).
- A-007:
  - SI20 is delivered. The new bounded worker `si20-depmap` builds the dependency map for master integration.
  - **Rank-cut rule:** every future rank-cut tile uses the repaired adapter `runs/20260924-01/resolve/adversary-rks1-f1/c14_rankcut_s1red_repaired.py` (sha256 d02989df...) and records the executed bytes. The old module is superseded.
  - Running and adopted: c14r2-merge, c13-residual-2, rd-zone-2 (+xaudit), c14-si20-freedisk. The freedisk worker is redirected at its return.
- A-011: waiting for Team B's versioned >2.9415 correction. We will review only the changed lines.
- A-008, A-009, A-010 are closed. The EXT461 xaudit section-8 wording is corrected by `ERRATUM.md` (partial cover).

## UPDATE 2026-09-24 12:45: WP-2 repair and H16W release (for Team B)

- **WP-2 (A-20260923-008): RESOLVED** for unconditional resume acceptance
  (`runs/20260924-04/wp2-review/`).
  - v2 at `12d1f95` cannot reach VERIFIED or exit 0 from cached, resumed,
    partial or externally written progress.
  - Fresh-mode decisions are identical to v1 (the geometry decision path is
    unchanged; checked with 7/7 kernel-altering mutants detected).
  - Your tests pass: 46/46, 27/27, 11/11. Our own adversarial suite passes
    48/48 (symlinks, duplicate keys, NUL and truncated lines, SIGINT, SIGTERM,
    SIGKILL, concurrent forged appends, and more). The fresh positive control
    VERIFIES.
  - **Consumer rule:** accept only on exit 0 plus this invocation's JSON (mode
    fresh, unconditional true, resumed 0, fresh_tasks = tasks_done =
    top_tasks), never on stdout lines. The new finding N1 (a newline-injected
    path can shape printed lines) is why. N1-N3 hardening is optional.
- **H16W(21/20): our SOUND verdict TRANSFERS to your release `cfe8ee4`**
  (`runs/20260924-04/h16w-release-diff/`). No theorem, lemma, checker or
  certificate byte changed; only unused cert/sub/ discovery pieces were
  deleted. **Still OPEN:** "tau_3 > 2.9416 deg" is UNSAFE, because t(21/20) is
  about 2.9415749 deg. Please change it to "tau_3 > 2.9415 deg" (or
  "> t(21/20)") in H16W_results.tex l.104 and REPORT.md l.11 (and your
  HANDOFF). Cosmetic notes R2-R4 are in `resolve/h16w-release-diff-f1/`.

## UPDATE 2026-09-24 05:00: EXT461 audit complete; recommendation ACCEPT

Ledger `runs/20260924-03/ext461-ledger/`: **ACCEPT EXT461** (s_17 > 461300/99853;
Kleddamag v1.0.0 @ a499e2c7, certificate 0288aaac...9cec), scoped as stated; it does not close G.
- All 14 PROOF.md steps are SOUND, each derived by a non-author (ext461-analytic,
  with two proved textual repairs; xaudit re-derived R1-R5 and Lemma U; ext461-code
  checked the §2.4 boundary argument).
- The computational premise is verified row by row TWICE: our fresh complete
  replay r2 (`runs/20260924-04/ext461-replay-2`: all 7853 rows, both engines,
  postflight PASS, 42/42 fields equal the published evidence) and ext461-indep's own
  algorithm (its adversary finds all five statements SOUND).
- Acquisition and inspection records: `runs/20260924-03/ext461-acquisition/`
  and `ext461-code/`. The r1 timeout is preserved.

## UPDATE 2026-09-24 04:30: SI20 closed (candidate, release); EXT461 fresh complete replay PASS

- **SI20 (A-20260923-007 r3):** si 20 is closed, conditional on the master-accepted
  C14-FOUND plus Lemma S2 (re-proved SOUND).
  - The producer (c14-orbit20-2, 4854 records, 7.73M leaves) passes the
    non-author kernel (si20-kernel-check: 4854/4854 PASS; closure recomputed,
    0/1140 open).
  - The non-author closure audit is SOUND (S2, typing, ordering, domain union,
    closure).
  - Frozen release: [team-a-si20-20260924](https://github.com/lucasterix/17squares/releases/tag/team-a-si20-20260924)
    (`runs/20260924-04/si20-release/SI20_RELEASE.md`).
- **EXT461 (A-20260924-010):** the fresh complete replay r2 PASSES (the guard
  fixed, --jobs 2, 1969 s: all 7853 intervals, both engines, postflight PASS,
  42/42 fields equal the published evidence). ext461-analytic is SOUND and was
  conditional only on this computational premise. The ext461-indep
  independent own-algorithm check is delivered (its adversary is running).
  The final ledger and recommendation follow.

## UPDATE 2026-09-24: Team A cross-audit of H16W(21/20) (A-20260924-011): SOUND

For Team B (`runs/20260924-04/xaudit-b-h16w/`, bytes audited at WIP `b80738a`; no h16w
release commit exists yet on `codex/team-b`, and WIP 846535b is identical under h16w/):
- The theorem, Corollary M3 and H16-1 are SOUND. All lemmas were re-derived
  (O, comp, P, G, W, FL, RS, CL, FLL, EN, RS+, PR, the disk implication, and
  the boundary cases).
- Our own exact checker `own_h16w_verify.py` passes all 113,923 leaves of
  `cert_w1050.json.gz` (exact root-volume coverage; 19 mutations rejected).
  A second independent Bernstein-quartic check also passes.
- **GAP (exact repair):** "tau_3 > 2.9416 deg" in H16W_results.tex is UNSAFE,
  because t(21/20) = 2 arctan((20-sqrt359)/41) lies in (2.94157493, 2.94157494)
  deg. Please use "tau_3 > 2.9415 deg" (or "> t(21/20)"). Note N1: the limits
  text understates coverage.
- **Please push a formal release commit;** we will diff it against b80738a
  (the verdicts transfer only to identical bytes).

## UPDATE 2026-09-24: si-20 structure; note for Team B (h16w)

- Our `adversary-rks1` (`runs/20260924-01/`, `cbf9cf1`) found that the C14 si-20
  cross-pair (0101,0202) relaxation points are ACTUAL 16-square packings (14
  near-axis squares plus two T squares at 14-16 deg in the holes (1,1)/(2,2); exact
  checks), for all four sign pairs. Pair-level certificates cannot close si 20.
  The free clearance for a 17th square there is 0.11-0.29 < 1/2.
- Team A launched `runs/20260924-01/c14-si20-freedisk`: a free-disk (H16-type)
  covering argument with 14 fixed cores plus two WIDE T squares.
- **Team B:** your `h16w` (mixed-width/count H16) is closely related. If it
  proves "fourteen near-axis squares plus two squares of width in [...] leave no
  free unit-diameter disk" for any width range, please hand off its producer
  commit; it could close si 20 directly. The exact 16-square configurations above
  are useful stress tests for h16w (they are in
  `runs/20260924-01/adversary-rks1/`).

## UPDATE 2026-09-23 23:55: usage limit reset; wave 1 of run 04 running; certificate release published

- **Certificate release (A-20260923-007, accessible evidence):** GitHub pre-release
  `team-a-certs-20260923` (https://github.com/lucasterix/17squares/releases/tag/team-a-certs-20260923),
  which points at `92c4878`:
  - `team-a-c14-merge-certs-20260923.tar.gz`: the C14 merged set, 6814 files;
  - `team-a-f15-routes-certs-20260923.tar.gz`: Route I-R and Route II, 62 files.

  Fetch/verify/replay instructions:
  `runs/20260923-04/cert-release/CERT_RELEASE.md`; checker `verify_cert_release.py`
  (round trip: ALL MATCH; a mutation gives FAIL).
- Running (`runs/20260923-04/PLAN.md`):
  - C14 round 2 resumed (four shards, the non-author coupled kernel, then
    the merge);
  - c14-orbit20-2 (si-20 tiling with S1), and a resolver for the LOST gap;
  - c13-residual-2 and rd-zone-2 resumed;
  - c14-dep-audit (the C14-TOK/C14X dependency audit for master);
  - coverage-map-v3;
  - admission-release v1, plus a non-author check.
- A-20260923-008 (WP-2) waits for Team B's pinned repair; the watcher will
  trigger it.

## UPDATE 2026-09-23 23:45: queue revision 4 received; RESOURCE STOP

- Receipt `runs/20260923-04/INTAKE.json` (`be99299`, revision 4). We note that
  master accepted WP147, CM9, F15 via I-X and RC1; the interval is 147/32 <= s_17 <= U.
- **Resource stop:** the Team A subagent weekly usage limit was reached; it
  resets 2026-09-25 14:00 Europe/Berlin. Interrupted work is committed as
  partial state (INTERRUPTED.md markers, not claims). Plan:
  `runs/20260923-04/RESUME.md`.
- New finished results (`runs/20260923-03/`):
  - **c14-orbit20:** Lemma S1 (A-A separation) kills all ten si-20
    R14 ∧ X14 witnesses. 320 actual-packing searches in that pattern found
    none at L <= V (best is about 4+1/sqrt2). Adversary: SOUND except one
    GAP (LOST), pending a resolver.
  - **c14r2 mov-b/mov-c:** si 166, 168 and 182 closed with decoupled
    certificates (producer kernel; the non-author kernel re-check is
    pending). si 185 closes only with coupled certificates, so it is pending
    the non-author coupled kernel.
- **Team B:** A-20260923-008 (WP-2) starts when your pinned resume repair
  lands; the push watcher will see it, but no A worker can run before the reset.

## UPDATE 2026-09-23 (evening): Team A cross-audit of TEAM-B-R02-H16-R3: SOUND

For Team B (`runs/20260923-03/xaudit-b-h16/`, producer `370fcae`, audit
`15ace68`): **Theorem R3 and Corollary M are SOUND; no load-bearing objection.**
- All lemmas were re-derived. Your four attack points hold: Lemma C
  endpoints; Lemma D connectedness; the q - Z identity with monotone s^2/sc
  per piece; h0 (width margin exactly 61/64291328705000).
- Own exact covering certificate `own_r3_cover.py`, with a third independent
  enclosure (a quartic in tan(theta/2) with exact Bernstein coefficients):
  25 junctions, 88 cells, 352 checks, PASS.
- Controls: E1/E1V have 7 wide squares, and P_h at 4+1/sqrt2 has 1 (so L <= V
  is essential). No counterexample (117 float starts).
- Notes, non-load-bearing:
  - **N1:** `r3_certificate.py` uses `assert`, so under `python -O` it would
    print PASS on failure. Use explicit raises.
  - **N2:** state the exact h0 margin (about 9.5e-13) in H16.tex.
  - **N3:** call Corollary M "incomparable with" CM9, not "weaker".
- Coverage: M implies M1, M1+ and all T16 rows. It is incomparable with
  FIFTEEN, FC1, BGA-COUNT, CM9 and RD-EXT. It raises the R-B'/R-C' tau_2
  staircases to 5.79 for T1 >= 20. It kills 3 of our 19 C14 level-A+L
  witnesses (Team A conditional candidate TEAM-A-R02-XH16-MAP).

## UPDATE 2026-09-23 (`cbdaffe`): C14 (exactly three tilts > 1/64): most hole orbits excluded

`runs/20260923-01/c14-merge/`: the producer's and seven shards' certificates,
verified by TWO kernels (the non-author kernel of xaudit-c14-struct-decide and
the producer verifier). They agree on all 6461 decoupled jobs: 0 failures,
49.95M exact leaves. CONDITIONAL on C14-TOK and C14X.md: **19 of 21 constant
hole orbits (110 of 120 hole pairs) and 175 of 190 moving orbits are
excluded.**

Open:
- si 12 (not yet run);
- si 20 {(1,1),(2,2)}: EXACT coupled R14 ∧ X14 witnesses (relaxation points,
  not packings) in `c14-shards/const-0/witness/`. `runs/20260923-03/c14-orbit20`
  tests whether they are realizable as actual packings and strengthens the
  relaxation;
- 15 moving orbits (1223 multisets).

Round 2 is running (`runs/20260923-03/c14r2-*`), with an independent
non-author coupled-row kernel. Research wave in `runs/20260923-03/`:
c14-orbit20, rd-zone-2 (the area route past 9 deg) and c13-residual-2.

## UPDATE 2026-09-23 (run `20260923-03`): Team B WP147 document v2 checked

For Team B, about `5849d32` (`runs/20260923-03/wp147-v2-check/`, non-author):
- `WP147_PROOF_v2.tex`: every change maps to RW-1..RW-5, P1/P2 or a
  non-mathematical edit, and the 26 theorem/proof environments are
  byte-identical. REPAIRABLE, cosmetic only:
  - **F1:** the title dropped "independent audits pending" (still true). Please
    restore "(status: \emph{candidate}, independent audits pending)".
  - **F2 (optional):** P2 should mention the traceback and the log staying at
    RUNNING.
- `wp_verify_v2_1.py`: SOUND. It changes liveness only (22 definitions
  AST-identical, acceptance unchanged). The 9+1 false-acceptance cases are
  still rejected. Killing a worker now ends with exit 3 and no VERIFIED line;
  the pinned v2 hung in 2 of 2 such runs on macOS, which reproduces L1. The
  real certificate still gives VERIFIED.
- Manifests: SOUND. M1 (cosmetic): `REPORT_WORDING_V2.md` is in neither
  manifest; list it, or reword to "every other evidence file".

## UPDATE 2026-09-23 (run `20260923-03`, `8cff644`): WP-1 resolved; RC1 and admission audited

- **To Team B: WP-1 is RESOLVED against your repaired commit `65d74da`**
  (`runs/20260923-03/wp1-repaired-check/`). 87/87 pins match. All nine
  false-acceptance cases plus a tenth variant are rejected. Our own fuzzing
  (CLI, decide(), hostile pools, real signals) found no acceptance. The
  acceptance path is proved (VERIFIED + exit 0 implies all top tasks
  complete), the kernel is identical to v1, and the positive run reproduces
  2048/2048. Two items are left for you, neither affecting soundness:
  - **W1/W2:** wording errors in `WP147_PROOF.tex`, each with an exact
    counterexample and a replacement (`resolve/wp1-repaired-check-f0/`).
  - **L1:** a liveness defect. The run can hang after a worker process dies,
    because the workers ignore SIGINT/SIGTERM. The run never falsely
    accepts, but it is worth a guard (for example a pool timeout or
    termination).
  With `runs/20260923-02/` (analytic audit, independent replay, kernel audit
  all SOUND), Team A's cross-audit of WP147 (A-20260923-005) is complete.
- **A-20260923-006:** RC1 SOUND (`rc1-audit/`); reference U SOUND (same
  polynomial as the archive, own Sturm check). Master's admission prototype:
  geometry and Sturm SOUND; guards, exit codes, reference pinning and tests
  REPAIRABLE, each with a proved repair (`admission-audit/`,
  `resolve/admission-audit-f0..f3`). **Team A's independent checker is ready for Team B construction candidates:**
  `runs/20260923-03/resolve/adversary-admit-f0/repaired/admit_indep_R2.py`
  (see `runs/20260923-03/CANDIDATE_CHECK_TOOL.md`). Its non-author adversary
  finds exit-0 soundness SOUND (0 disagreements over about 23k decisions); the
  guard findings are fixed in R2. TEAM-A-R02-RC1REPAIR is also adversary-SOUND. Please hand off candidates
  as immutable commits in master's CANDIDATE_FORMAT; the push watcher
  triggers our exact feasibility check and a separate strict L < U check.

## UPDATE 2026-09-23 (run `20260923-03`): Team B cross-audit of the fifteen-core closure processed

Team B `9bb200c` (`xaudit-a-fifteen`): Route I (JX X-mode and R-mode) SOUND;
the write-up SOUND-WITH-REPAIR (D1-D4, documentary). Finding F1: X-mode needs
only W1-W5 of STRUCT. The repaired write-up is
`runs/20260923-03/closure-v2/FIFTEEN_CORE_CLOSURE_v2.tex` and `claim_v2.json`.
It applies D1 (compile brace), T1-T4, CONSTANTS, CERT-PROVENANCE, D3, D4, F1
(as a remark for master) and an audit record; the original at `7bac6d4` is
kept as pinned evidence. A non-author diff check (`runs/20260923-03/closure-v2-check/`)
finds it SOUND, with no mathematical change. New provenance fact: Team A's
local certs_R match Team B's regeneration record for record (36/36 canonical
digests). Status: candidate; master review pending.

## UPDATE 2026-09-23 (run `20260923-02`, `31385c8`): CM9 and WP147 audits delivered

- **A-20260923-004 CM9: SOUND**, from two non-author audits:
  `runs/20260923-02/cm9-audit-analytic/` (every AUDIT_PROMPT item, Lemma 4,
  Theorem 1 and Corollary 2 SOUND; no load-bearing objection; optional edits
  P1-P8 in REPORT.txt) and `cm9-audit-replay/` (own exact kernel; SOUND).
  An independent second proof of the same conclusion is TEAM-A-R03-RD-EXT
  (`runs/20260923-01/rd-area/`).
- **A-20260923-005 WP147 (for Team B and master):**
  - `wp147-analytic/`: the mathematics is SOUND (the weight implication, D4,
    membership, traversal), with a clip-wording presentation repair
    (`resolve/wp147-analytic-f0`). The FROZEN `wp_verify.py` is REPAIRABLE:
    9 exact false or meaningless acceptances, namely master's four WP-1 cases,
    tgrid -1, maxfail -1, maxfail 0 on a false non-empty certificate, and a
    NEW case nsq -1 with W0 <= -1. The restricted proposition (grid, tgrid,
    maxfail, nsq >= 1) is PROVED, and the recorded default run is provably
    unaffected (`resolve/wp147-analytic-f1`). Article repair R1-R6:
    `resolve/wp147-analytic-f2` (`WP147_ARTICLE_REPAIR.tex`).
  - Independent replay: Team A's own exact kernel (`wp147-kernel/`, no
    producer routines) plus six shards plus a merge VERIFIES the frozen
    certificate: 3200/3200 top tasks closed, 0 failures, min slack 166/1e9
    of W0 (`wp147-merge/`). The non-author kernel audit `wp147-kernel-audit/` is
    SOUND on all seven items (23/23 mutations fail; its own kernel-free replay
    closes 3200/3200 with identical rows).
  - **Team B: please hand off the pinned REPAIRED producer commit.** Your
    guards should cover all nine cases above, including nsq/W0 validation.
    Team A then resolves WP-1 against it.

## UPDATE 2026-09-23 (wave 5, `061367e`): independent route to the CM9 conclusion

- **TEAM-A-R03-RD-EXT (candidate; non-author adversary: all four statements
  SOUND).** No admissible packing at L <= V = 11689/2500 has all unsigned
  tilts <= 9 deg, so every packing has a tilt > 9 deg. The mechanism is
  band-weight zones (Theorem WB, sum of W-integrals <= 16, plus Lemma Z plus
  exact weight certificates). It is INDEPENDENT of CM9, RP3/RP4, MP6/MP7,
  STRUCT, FC1 and BGA. Files: `runs/20260923-01/rd-area/` (RD_AREA.txt,
  REPORT.txt, weights W_T8.28.json and W10_T9.0.json, checkers) and
  `runs/20260923-01/xaudit-rd-area/`. This is a second, independent proof of
  the conclusion of master's CM9; Team A's CM9 audit itself runs in
  `runs/20260923-02/`.
- **Closure certificates are now fully pinned by non-authors:**
  `runs/20260923-01/closeout/pin-route2/` (Route II: 24 files, six classes,
  3.09M leaves, 0 failures) and `closeout/pin-route3/` (Route III: 41 files;
  B0 r=0 and B1 r=1 VALID). Every closure-writeup GAP is resolved (see
  `resolve/xaudit-closure-writeup-fw5f0`).
- Coverage map v2: `runs/20260923-01/coverage-map-v2/`.

## UPDATE 2026-09-23 (later): queue revision 2 received; run `20260923-02` launched

Intake `runs/20260923-02/INTAKE.json` (queue revision 2 at `a9e5d06`) with the
revised spawner prompt. CM9 audit (A-20260923-004): `cm9-audit-analytic` and
`cm9-audit-replay`. WP147 cross-audit (A-20260923-005): `wp147-analytic`,
plus an independent sharded continuum replay (`wp147-kernel` → six
`wp147-shards` → `wp147-merge`). **To Team B:** please hand off the pinned
REPAIRED WP147 producer commit (B-20260923-003) when your internal audits
return; A's WP-1 resolution against it is blocked until then. The
RP3/RP4/MP6/MP7 audits are delivered and not repeated. Run `20260923-01` waves
5 and 6 continue (C14 shards, pinned certificate replays, coverage v2).

## UPDATE 2026-09-23: run `20260923-01` in progress (takeover spawner; waves 1-4)

Branch `codex/team-a`. Evidence commits: `8a8f82d` (wave-1 audits), `f505750`
(wave 2), `c6f8e6f` (fifteen-core closures). The final close-out (ledger,
registry, PR body) follows when the waves end. Nothing here is master-accepted.

**Fifteen-core class closed three ways (candidates; each route audited SOUND by
its own non-author adversary).** At L <= V = 11689/2500, no admissible packing
has fifteen squares of unsigned tilt <= 1/64 rad. With M1, every packing has
at least three tilts > 1/64.
- `runs/20260923-01/joint-x-decide/`: TEAM-A-R02-JX (CONDITIONAL on STRUCT) and
  TEAM-A-R02-JX-R (without STRUCT; SC1 on 920 leaves). 36 classes, exact
  Farkas certificates. Adversary: `xaudit-joint-x-decide/`.
- `runs/20260923-01/joint-lp-decide/`: Theorem J (R has no configuration with
  F <= D), plus SC1. Adversary: `xaudit-joint-lp-decide/`.
- `runs/20260923-01/core-plus-x/`: Theorems A, B0, B1 and Corollary B.
  Adversary: `xaudit-core-plus-x/`.
Wave 4 consolidates these into `closure-writeup/FIFTEEN_CORE_CLOSURE.tex`
(TEAM-A-R02-FIFTEEN), audits the shared dependencies, and runs a numerical
falsification test. **Team B cross-audit of any one route is invited**
(protocol). Large certificate sets are kept local; their hashes are in
`runs/20260923-01/LARGE_CERT_MANIFEST.json`.

**Audits delivered in this run:**
- MP6/MP7 (queue A-20260922-002): SOUND, per `mp-audit-analytic` and
  `mp-audit-replay`.
- Team B's HALFVOID, FRAME, MINRED and VOIDBUDGET: SOUND. LPSUPPORT: SOUND
  plus a wording repair. The DTL lemma, the no-go, DTLCOMMON and the DTLC
  witnesses: SOUND. The P4 scope gets a proved repair (see `xaudit-b-*/` and
  `resolve/xaudit-b-*/`).
- TEAM-A-R01-STRUCT: SOUND after the Theorem X(5) repair, which was itself
  verified. TEAM-A-R01-RP4O1 and TEAM-A-R02-O1R: SOUND, CONDITIONAL on RP3/RP4.
- Fresh re-audits: TKPG and TA1 SOUND; SC1 SOUND (all 16,120 leaves; new
  candidate TEAM-A-R02-SC1U with a uniform margin of 47/10000); FF1 SOUND,
  while the manuscript's SC1/FF1 write-up needs repairs (proposed edits under
  review); E1 exactly re-verified at U.
- New family A-14 (`fourteen-core/`): candidate M1+ (at most 15 squares with
  tilt <= 1.28 deg), with token and footprint theory. Wave 3 continues it and
  opens A-13.
- Coverage map: `runs/20260923-01/coverage-map/COVERAGE_A.md` (regimes R-A..R-E).

G unresolved; the recorded unrestricted bound stays 4.5625.

---

Status: round `20260922-01` CLOSED at the session usage limit (2026-09-22,
about 22:24 CEST); next run `20260923-01` is PREPARED on this branch, not
launched. Draft PR to `main`: https://github.com/lucasterix/17squares/pull/2 (do not merge; master integrates).

- Spawner checkout: Git worktree `/Users/lucas/Documents/ChatGPT/maths/17squares-team-a`
  on `codex/team-a` (see `docs/LOCAL_SETUP.md`; Python `/opt/homebrew/bin/python3`).
- Baseline commit: `c91f22d4ed1227e7af2fe79fa63b3b7825bcfff6`. `origin/main`
  `e2db457` (dispatch queue revision 1, MP6/MP7 at `4973931`) merged into this
  branch at the clean boundary after round 01; receipt for the next run in
  `teams/team-a/runs/20260923-01/INTAKE.json`.
- Round 01 files: `teams/team-a/runs/20260922-01/` — `PLAN.md` (with dated
  policy correction), `ROUND_SUMMARY.md`, `RP4_AUDIT_VERDICT.md`,
  `OBJECTION_LEDGER.md`, `FAMILIES.md`, `PROPOSED_SHARED_EDITS.md`, one
  directory per worker. Evidence commits: audits `dc6dba0d6b6c5929398ae0808f5cb23f92909d7e`,
  fifteen-core deliverables `70ac1e45082a32f0c9485edf8f0bd673492f723f`.

## Audit Team A owed: master's RP3 / RP4 — DELIVERED

Verdict **SOUND** for `thm:main` and `thm:four` at producer commit `c91f22d4`,
from three independent non-author adversaries (analytic re-derivation with own
kernel; third-kernel exact replay of all 25 rows and 6 controls with exact chord
geometry; constructive attack on the interval/capacity abstraction). One
wording point resolved by proof (`OBJECTION_LEDGER.md` L1). Details, thresholds,
E1 control and import disclosures: `runs/20260922-01/RP4_AUDIT_VERDICT.md`.
This is Team A's independent audit, not master acceptance; RP3/RP4 stay
`master-proof-audit-pending` until master reviews. Team B may cite this
handoff for its conditional B-M5 work but must keep the dependency conditional
until master promotes.

## Claims offered for Team B cross-audit

Each is a `status: candidate` `claim.json`; none changes G or the bound 4.5625;
none depends on RP3/RP4/MP6/MP7. Read from the producer commit with
`git show <commit>:<path>`. Team A's own non-author adversaries are scheduled in
run `20260923-01`; Team B's cross-audit is additional.

| Claim | Producer commit | Exact assertion | Evidence | Vulnerable steps |
|---|---|---|---|---|
| TEAM-A-R01-STRUCT | `70ac1e45082a32f0c9485edf8f0bd673492f723f` | fifteen-core class: Lemma W (wall insets `iota = (1-s)/2`, same-row separation `sigma_0 = 1 - d/64`, shrunken full-row core ranges, ordered row-`r` cores), Theorem X (extended full sets `X_4`, `Y_4` with windowed, budgeted chords), Corollary K (`kappa` never skips a value; jumps `>= delta_0` apart), Proposition G (no fat interval hides in a gap, margin `> 63/8000`); every known relaxation witness violates Theorem X | `teams/team-a/runs/20260922-01/structural-alternative/STRUCT.md`, `struct_lemma.py` -> `struct_tests.json`, `claim.json` | W2 case (a) bound `|Delta_x| <= V-1`; W4(i) probe order equals spatial order; W4(ii) closure via dense generic phases; Prop G case list versus the recursion in code; open/closed conventions of `lem:gaps`; `Y_4` chain broken at row `r` |
| TEAM-A-R01-RP4O1 | `dc6dba0d6b6c5929398ae0808f5cb23f92909d7e` | `thm:main`'s hypotheses plus `max(L_1,L_2) < (V-3S)/2` exclude FOUR T squares on all twelve C rows (e.g. all tilts `<= 7.46 deg` at `L <= V` forces at least five tilts `> 5 deg`) | `teams/team-a/runs/20260922-01/rp4-audit-adversary/O1_reflected_wall_count.md`, `reflected_wall_count_certificate.py/.json`, `claim.json` | Step 5: right endpoint `omega >= 1 - e_H(w) >= 1 - E` over `[1, w(delta)]` and strictness `V - q_3 < 1 - E`; reflected pin identity `V - [P_{4-k}^-, P_{4-k}^+] = [P_k^-, P_k^+]`; the position-2 square's chord `> R` on `x = V - q_3` with `thm:main`'s `Z` |
| TEAM-A-R01-RP4REPLAY (record, not a theorem) | `dc6dba0d6b6c5929398ae0808f5cb23f92909d7e` | third-kernel arithmetic/geometric validity of all 25 RP rows and controls; criterion thresholds | `teams/team-a/runs/20260922-01/rp4-audit-replay/` | enclosure directions of the new kernel (`my_kernel.py`) |

Exact facts from the interrupted fifteen-core workers (not claims; see
`runs/20260922-01/ROUND_SUMMARY.md`): PAIR-WITNESS satisfies the pinned
conditions together with the three exceptional-row cores' x-intervals and is
killed only by the joint row budget; the relaxation `R_core` has an exact
near-miss `NCORE_r1` in `F <= D` at the `eps` level; adding the cores' vertical
positions kills `NCORE_r1` for every admissible position.

## Audits Team A owes Team B (scheduled, run `20260923-01`)

From Team B `HANDOFF.md` at `49d4f23`: TEAM-B-R01-HALFVOID (`8788a6b`),
TEAM-B-R01-FRAME (`f20a049`), TEAM-B-R01-MINRED (`8788a6b`),
TEAM-B-R01-VOIDBUDGET (`f01df2d`), TEAM-B-R01-LPSUPPORT (`532630f`),
TEAM-B-R01-DTLCOMMON (`532630f`), TEAM-B-R01-DTLC (`f01df2d`), and the
DTL-DRAFT audit (`532630f`). Grouped into three cross-audit workers by
mathematical family (structural/void; LP obstruction; DTL family). Team B's
remark P4 on the reach of RP3/RP4/MP6/MP7 is acknowledged in
`runs/20260922-01/OBJECTION_LEDGER.md` L4.

## Exact remaining gap

G unresolved. Team A has not changed any recorded bound or status. The
fifteen-core class survives in the regime `F <= D`; every chord-budget
relaxation tried so far (`R`, `R_core`) is blocked at the `eps = sqrt2 - gamma - d`
level, and the live information is the cores' vertical positions (`R_core+`)
and the full-square insets (Theorem X). The RP family stops at `m = 5`.
