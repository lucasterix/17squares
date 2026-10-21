<!-- Materialized by the Team A spawner from the worker's structured final output (wf_23f6c87d-2d9). -->

# Result: c14-si20-freedisk

Status: **theorem**

## Relevance (spawner, per control/RESULT_REVIEW.md; master assigns the final category)

- **Validity stage:** independently audited candidate. The non-author xaudit-c14-si20-freedisk is SOUND and replayed every tree with its own code. The result is CONDITIONAL on C14X typing; the audit notes (O1) that for si 20 the accepted Fix, W1 and chord formula suffice.
  - **Latent defect F1:** fd_core.phi_rel_low overstates the T-T bound for opposite signs near 45 deg. There is an exact counterexample. SI20FD does not depend on it (it has no pair-tilt job), but fd_verify would accept such jobs. It MUST be repaired before any reuse with pair-tilt jobs; the repair is to return 1 when cos D changes sign over the corners.
- **Exact gain against the ACCEPTED scopes:** none. The accepted C14-SI20-FULL already excludes the entire si-20 orbit, including the 9 multisets with both 0101 and 0202 that SI20FD covers.
- **What is new:** an ALTERNATIVE, independently audited route with a genuinely different mechanism. It is a 17-square-level free-disk covering that uses the third exceptional square's inscribed disk as the free disk, with exact Farkas trees over 469 disk-centre boxes. This is a concrete shared-square interaction of the kind P2 asks for (queue A-014), and it is potentially reusable on other residual orbits.
- **Proposed contribution category (conditional):** proof ingredient / reusable mechanism, with no demonstrated added coverage. The alternative proof also adds verification value for the accepted SI20.
- **Remaining gap:** within k = 3, the C14 residual (si 12, si 4, si 138). k >= 4 is untouched.
- **Proposed decision:** stop this worker. si 20 is accepted, so it is not continued there. Candidate for at most ONE gated pilot on one named residual (for example an si-12 multiset with an exact pair-relaxation witness). The gate's cheap rejection comes first: test the existing exact si-12 relaxation witnesses against the free-disk condition before any tiling. F1 must be repaired first. The choice is made together with the P2 `interaction` result (run 20260924-08).

## Report

FULL REPORT (teams/team-a/runs/20260924-01/c14-si20-freedisk/REPORT.txt; the harness refused REPORT.md, which is now only a pointer)

# c14-si20-freedisk: si 20 at the 17-square level via a mixed-width free-disk covering argument
- Claim: TEAM-A-R02-SI20FD, family A-14, orbit si 20, holes H = {(1,1),(2,2)}.
- Worker c14-si20-freedisk, run 20260924-01 (queue rev 6, task A-20260923-007 rev 2). Base commit 950e8d9.
- Status: candidate. The certificate is complete and exactly verified. It is CONDITIONAL on the C14X typing. No non-author audit yet.

## 0. Statement
**Class K** (PROOF.md s.0): configurations in [0,V]^2, V = 11689/2500, made of:
- 14 closed unit A squares with tilt <= 1/64 and cores satisfying Fix for H;
- T1, tilt in (1/64, pi/4], satisfying B1 and the C14X typing rows of cell 0101 (x - f/2 >= 7937/8000 and x + f/2 <= 2s+d, same in y);
- T2, satisfying B1 and the rows of cell 0202 (x - f/2 >= 2s and x + f/2 <= 147339/40000, same in y);
- an open disk D of radius 1/2 inside [0,V]^2 that meets no interior of the 16 squares.

The squares have pairwise disjoint interiors; boundary contact is allowed.

**THEOREM SI20FD** (COMPUTED_RIGOROUS; CONDITIONAL on C14X typing): K is empty.

**COROLLARY** (take D = inscribed disk of the third T square): no C14^c(H) packing at L <= V has T squares of both cells 0101 and 0202.

**Dependencies:**
- Master-ACCEPTED: H16-R3 (Lemma RC); the scoped foundations MASTER_LEMMAS f2ed548 (Fix, W1, W2, W+, S1, core chords).
- CONDITIONAL: C14X typing (candidate).
- Lemma S2 of ORBIT20 is re-derived in PROOF.md.
- Not used: CM9, RP3/RP4, MP6/MP7, the master pair rank cut, the reduced S1, orbit20 certificates.

## 1. Results
**R1 (COMPUTED_RIGOROUS): stress test.** At the nine exact 16-square (0101,0202) packings of c14-rev5-lemmas and adversary-rks1, no disk of radius 1/2 is free. Certified bounds on the largest free radius: 3/25 for four files, 3/10 for four, 1/5 for pm_wide_b. Replay: cert/fd_stress.py -> FD STRESS PASS.

**R2 (PROVED, PROOF.md): reductions.**
- SL: p in [Lam, V-Lam]^2, Lam = 7937/8000 + 1843/5000.
- SYM: reduces to F' = {Lam <= x <= y, x+y <= V}.
- RC: from H16-R3, max(m1, m2) > R = 54310919/2^30.
- CL: exact clearance cases.
- SAT: S2 support bound.
- ROT: correlated rotation slack.
- W+ boxes and chains.

**R3 (COMPUTED_RIGOROUS, CONDITIONAL on C14X): the certificate.**
- 469 closed p-boxes cover F': 45 of side 1/8, 32 of 1/16, 289 of 1/32, 103 of 1/64. fd_verify --cover-only -> FD COVER PASS.
- Radius per box: rho = 1/2 - (rational bound on the half-diagonal).
- Tilt coverage, per box and sign pair: rank-cut box [MMIN,R]^2, plus T1 strips, T2 strips and all-tilt jobs.
- 17,321 jobs: A-only, tilt-free, single-T clusters, and the rank-cut combination at the centre.
- Exact verifier: 2,413,019 Farkas leaves and 15,279,793 dead-option leaves; 32/32 runs PASS (r0+r1 one run; r2 9 chunks; r3 22 chunks).
- Centre box [93179/40000, 23451/10000]^2: 460 jobs.

**R4: independent checks.**
- fd_indep.py (a second implementation of the rows) matched exactly:
  - 621,682 rows on a sample;
  - all 4,970,520 rows of the centre box.
- Re-checks with the final code PASS.
- fd_selftest PASS; fd_mutations: 9 of 9 corruptions rejected.
- W+ boxes equal adversary-rks1's DAG sweep (run on a copy, for information only).
- E1 has 7 tilts > 1/64, so it is not in C14 (E1 CONTROL PASS).

**R5 (HEURISTIC).** Float free-radius maxima over K are at most about 0.46 (0.4618 is excluded by RC; 0.4572 and 0.4553 otherwise). No free disk >= 1/2 was found, so brief task 4 was not triggered and there is no candidate below U.

## 2. Mechanism
Each p-box gets an exact cluster system: the squares nearest the disk plus clearance rows. It is refuted by branch and bound with exact Farkas leaves.
- Wide T squares cannot retreat far inside their holes: T1 is held by A01 and A10 at the walls and by A20 and A21.
- At the centre, T1 blocks for m1 >= R and T2 blocks for m2 >= R. The case with both narrow is H16-R3.

## 3. Reproduction
From the worker directory:
- fd_selftest, fd_stress, e1_control, fd_mutations: each prints PASS.
- fd_verify --cover-only run/r*/certs_*.jsonl.gz -> FD COVER PASS.
- sh run/verify_all.sh -> ALL CHUNKS PASS (several CPU-hours).
- fd_indep -> FD INDEP PASS.

The certificates are in run/r*/certs_*.jsonl.gz (22 MB).

## 4. Attack points
- Lemma ROT: the box-dependent realisation and the chord of |Y|.
- CL cone rows and kappa.
- Tilt._wlow.
- The symmetry and the typing rows under the half-turn.
- The strip/rank-cut coverage logic.
- The slab constant.
- The exact accepted scope of Fix.

## 5. Gap
- Gained: every si-20 multiset containing both 0101 and 0202 (9 multisets). The cross pair is closed at the triple level.
- Remaining: with c14-orbit20-2's single closures (candidate), si 20 still needs (0101,0101,0101) and (0202,0202,0202), i.e. the same-cell pair (0101,0101).
- Everything is CONDITIONAL on C14X; a non-author audit is pending.
- G is unresolved: 147/32 <= s_17 <= U.

## Exact statements

- **SI20FD** [CONDITIONAL] (C14^c({(1,1),(2,2)}), L <= V treated in [0,V]^2; closed squares, disjoint interiors, boundary contact allowed; all tilts and signs of T1 and T2.): The class K is empty. K consists of configurations in [0,V]^2: 14 closed near-axis A squares (tilt <= 1/64, Fix cores for the constant hole set {(1,1),(2,2)}); T1 with tilt in (1/64, pi/4] satisfying B1 and the C14X cell-0101 rows; T2 satisfying B1 and the cell-0202 rows; pairwise disjoint interiors; and an open radius-1/2 disk in [0,V]^2 that meets no interior. Corollary: no C14^c({(1,1),(2,2)}) packing at L <= V has T squares of both cells 0101 and 0202.
  Replay: cd teams/team-a/runs/20260924-01/c14-si20-freedisk && /opt/homebrew/bin/python3 cert/fd_verify.py --cover-only run/r*/certs_*.jsonl.gz && sh run/verify_all.sh
- **SI20FD-CERT** [COMPUTED_RIGOROUS] (Disk centres in F' = {Lam <= x <= y, x+y <= V}, Lam = 7937/8000 + 1843/5000.): Exact certificate: 469 closed p-boxes cover F'. Every box's radius condition and per-sign tilt coverage hold (rank-cut box from H16-R3, T1/T2 strips, all-tilt jobs). All 17,321 job trees are exact: 2,413,019 Farkas leaves and 15,279,793 dead-option leaves. Verification: 32/32 runs PASS.
  Replay: sh run/verify_all.sh
- **SL/SYM/RC/CL/SAT/ROT** [PROVED] (Class K): SL: p in [Lam, V-Lam]^2. SYM: K is invariant under the diagonal reflection and the half-turn (T1<->T2). RC: max(m1,m2) > R = 54310919/2^30, via H16-R3. CL: exact clearance cases. SAT with the S2 bound. ROT: exact box realisation of rotated rows.
  Replay: -
- **STRESS9** [COMPUTED_RIGOROUS] (Nine fixed exact configurations): No free radius-1/2 disk at the nine exact 16-square (0101,0202) packings. Largest free radius < 3/25, 3/10 or 1/5, depending on the file.
  Replay: python3 cert/fd_stress.py ../c14-rev5-lemmas/obstruction/exact_*.json ../adversary-rks1/pack16/*.json
- **FREE-RADIUS-FLOAT** [HEURISTIC] (Actual configurations of K (discovery)): Local float optimisation over K found free radii of at most about 0.46. No free disk >= 1/2 was found.
  Replay: -

## Remaining gap

- The theorem is CONDITIONAL on C14X typing (candidate).
- With c14-orbit20-2's single-type closures (candidate), si 20 still needs the multisets (0101,0101,0101) and (0202,0202,0202), i.e. the same-cell pair (0101,0101) and its half-turn image.
- A non-author audit is pending.
- G is unresolved: 147/32 <= s_17 <= U.
