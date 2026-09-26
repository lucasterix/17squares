

# AREA: History and prior claimed proofs: archive/ (packing17_proof_7pc6f5x7, legacy_workspace), the parent /Users/lucas/Documents/ChatGPT/maths (SOLUTION.tex, Square17 Lean, scripts), git history, retractions

## Detailed summary
No complete proof that s_17 equals some value was ever claimed in the historical record. The record has three phases, which I reconstructed from file dates and prompts.

Phase 0, about 17-19 Sep (parent folder maths/, Lean project, OpenAI-usage notes in RESEARCH.md). This phase produced Square17/*.lean. Geometry.lean models the problem faithfully: an arbitrary orthonormal frame, the closed body, a container, and pairwise-disjoint topological interiors. Bounds.lean proves `certified_point_bounds: (∀L, Feasible 17 L → 223/50 ≤ L) ∧ Feasible 17 (233777/50000)`. I grepped every file and found no sorry, axiom or native_decide. reports/stage5-verification.log shows all 35 audited theorems depend only on propext, Classical.choice and Quot.sound. The build is not reproducible today, though. A later master audit ran a lake command that deleted .lake/packages/mathlib, and mathlib is still missing. The formal lower bound 4.46 comes from 16 points of an external "mira" certificate, rescaled. It is weaker than bounds already known publicly at the time and listed in RESEARCH.md (jlevy 4.59, anabology 4.5705, MacIver about 4.4502). The formal upper bound is a perturbed Bidwell packing at U + 9.9e-6, not U itself.

Phase 1, 19-22 Sep (archive/packing17_proof_7pc6f5x7). A "clean-room" spawner/coordinator ran worker subagents; the scratch paths are claude-501, so these were Claude Code sessions. A separate "master" wrote German-language audits. The spawner prompt forbade web search and told agents to "assume a complete affirmative proof exists". The main output is SOLUTION.tex (117 KB, identical copy in archive/legacy_workspace). Its abstract and §8 say explicitly "We do not prove s_17 = L_B".

What SOLUTION.tex does contain:
- E1: an exact degree-18 algebraic realisation of Bidwell's packing. I recomputed t0 and U = 4.67553009360455095163... to 40 digits.
- L1: 4.5625 from 436 weighted points and an interval branch-and-bound (myverify.c). I compiled and replayed it: VERIFIED in 0.5 s, and a negative control with W0 raised to 1.02e8 correctly failed.
- C1: a correct LP-duality "ceiling" implication. If ν*(L0) ≥ 17, no weighted point set proves any bound above L0.
- C2: the numerical input ν*(4.64) > 17. This was never replayed on the continuum. The 2096-square witness lived in an ephemeral /private/tmp scratchpad (scratchpad/r4/ceiling). I checked: the directory is now empty, so the witness is lost.
- A stress/KKT analysis at E1.
- Structural theorems on near-axis-parallel packings (§6).

What was retracted or downgraded in this phase, and why:
1. "All 17 rotations frozen" (h2_milp.py). The comment says grad·d ≥ −M(1−z), but the code encodes grad·d + Mz ≥ M. Unselected branches were therefore infeasible, and failed solves were recorded as objective 0 (best=0 updated only if res.success). I confirmed both in the source. Square 9 has an explicit rotational motion (a rattler).
2. The 44-multiplier stress. 155 of 276 "active" rows were vertices lying on non-separating edge lines (an OR-as-AND error). The contact count was also wrong: 30 pairs and more than 10^6 branch selections, versus the correct 22 and 8192.
3. The exact sign routine took the sign of N(t0) from the signs at the interval endpoints. The counterexample (t−2/5)(t−49/100) breaks it. This routine was used for hundreds of inequalities behind E1; the results survived re-computation "by luck".
4. A search driver tested whether the string "VERIFIED" occurred in the verifier output, and "NOT VERIFIED" contains it. The result was a sequence of worthless lower bounds rising to 4.668, caught by a monotonicity check.
5. "Positive ambient Hessian trace rules out second-order sufficiency": an overclaim, since sufficiency only concerns the critical cone.
6. The bnb-scope "Theorem ENGINE". An auditor exhibited an exactly admissible 9-square packing that the binary declared INFEASIBLE. The unresolved-volume accumulator 2^-depth underflowed to 0.0 beyond depth 1075. Its excluded-measure numbers were also off by a factor of 3762.
7. The region-exclusion worker's PSLQ "quartic" for the corner constant rho_2. The residual 3.4e-46 was read as confirmation; the true minimal polynomial has degree 12. I confirmed this: the quartic's root differs from rho_2 by 4.55e-58. That worker also stated a false sharpness witness (two overlapping squares) and labelled Monte Carlo output COMPUTED_RIGOROUS. Its headline "capacity cuts give EXACTLY ZERO improvement" rested on 4 values of L, one grid and disc regions only (GAP).
8. Coordinator inference slips: "both tilts ≥ 13.83°" when the result gives at least one; "sufficient" treated as "iff"; "generic" left undefined; closed-chord endpoint errors (#6, #9); certified lower bounds printed rounded upward (#10: 13.826°, 4.675658465, later 2.9416°).

In every case the adversarial audits caught the error before it reached a claimed theorem.

The accepted §6 structural results are:
- FC1 five-chain: all tilts ≤ b implies L ≥ 2 + 3/w(b), which forces a tilt above 7.45°. I re-derived the proof and the threshold 7.45358°.
- M1: at least two tilts above 1/64 rad.
- ST1: at most 15 axis-parallel squares when L < 4+1/√2.
- TA1/SC1: the fifteen-core class (15 squares within 1/64 rad of axis-parallel).
- FF1: count-restricted exclusion up to 8.03°.

These are valid by several audits but concern near-axis classes far from E1, which has 7 squares tilted 36-40°. The registry itself says "The complement is ... essentially the whole problem."

The local certificate LOC shows local minimality of E1 in an l∞ box of radius 6e-6 over 48 coordinates, with square 9 free. The master replayed it, but its closure chain was never written, and the task was retired. SOLUTION.tex also reports 36,905 local minima, a second-best minimum at 4.67765 and a symmetric-family floor at 4+1/√2. The master found no raw data for these.

Phase 2, 22-25 Sep (the 17squares repo, with codex/team-a and team-b): outside my area except for provenance. The scalar lower bound moved as follows:
- L1 4.5625, from Phase 1;
- WP147 = 4.59375 (Team B weighted points, 23 Sep);
- EXT461 = 461300/99853 = 4.6197911 (external Kleddamag release, imported 24 Sep after the source restriction was lifted);
- EXT46198 = 4.6198, a re-centring of that external certificate with gain 8.9e-6.

Gap accounting (my computation), taking U − 4.5625 = 0.11303 as 100%:
- WP147 closed 27.6%;
- the external import closed 23.0%;
- the in-house re-centring closed 0.008%.

Against the public 4.59 known on 18 Sep, the project's own scalar gain is about 0.0038, which is 4.4% of the 0.0855 gap then. The remaining gap is 0.0557, and the unverified point-weight ceiling of 4.64 sits 0.0355 below U.

The clean-room restriction appears to have delayed the external import. Kleddamag's 4.6198 was already public: the external jlevy review of it is dated 21 Sep, and it was adopted only on 24 Sep.

## Results
- **H-NOCLAIM** [other] No agent or round in archive/, the parent maths/ folder or the git history ever claimed a complete optimality proof. SOLUTION.tex (all snapshots in archive/.../reviews/coord_snapshot_20260922_r2/) states 'We do not prove s_17 = L_B'. Obligation G is OPEN throughout control/REGISTRY.md. The only 'near-complete' false outputs were the harness-generated lower bounds up to 4.668, caught before publication.
  - validity: Verified by grepping all SOLUTION.tex versions, registries, round reports and events.jsonl for optimality claims.
  - novelty: n/a
  - importance: Nothing to salvage from a failed complete proof. The history consists of partial results and caught errors.
- **H-LEAN446** [infrastructure] Lean 4 / mathlib (parent maths/Square17): certified_point_bounds proves ∀L, Feasible 17 L → 223/50 ≤ L, and Feasible 17 (233777/50000). The model uses free orthonormal frames, closed bodies and disjoint interiors. Also proved: the area bound √17 and the weighted interior-hitting exclusion principle with a dilation bridge from closed to interior hits.
  - validity: No sorry/axiom/native_decide found. The axiom log whitelists only propext, Classical.choice and Quot.sound for 35 theorems, and the definitions are faithful. Currently NOT rebuildable: the mathlib package was deleted by an audit's lake call and is still missing from .lake/packages.
  - novelty: Possibly the first fully kernel-checked s17 lower bound; external projects formalised only algebra or used native_decide. The bound 4.46 itself is below published bounds, and the 16 points are rescaled from an external 'mira' certificate.
  - importance: Reusable, trustworthy formal geometric model and counting lemmas (Geometry.lean, Hitting.lean, WeightedScaling.lean). The numerical bounds are weak.
- **H-E1** [global-bound] E1: Bidwell's packing is realised exactly in K = Q[t]/(P_t), deg 18. U = (t+1)(t+5)/(1+2t−t^2) at the root t0 of P_t in [3/8,1/2]; U = 4.675530093604550951634...
  - validity: I recomputed t0 and U with 130-digit Decimal bisection; they agree with the manuscript to 40+ digits. The original sign routine was unsound; the verdicts were re-derived with interval Horner, and the master confirmed the key algebraic identity independently.
  - novelty: The configuration and its degree-18 polynomial are known (Bidwell 1997/98; Ellsworth and Friedman catalogues). The exact number-field verification is an engineering contribution.
  - importance: The exact upper endpoint is needed for any s17 = U proof.
- **H-L1** [global-bound] L1: s17 ≥ 73/16 = 4.5625, from 436 D4-invariant weighted points (W0=1e8, total 1699900220 < 17e8) and an outward-rounded interval branch-and-bound over (x,y,tan(θ/2)).
  - validity: I read myverify.c for soundness and compiled it with an explicit SDK path; the replay prints VERIFIED (128004 nodes, 0.5 s). A negative control with W0=1.02e8 correctly prints NOT VERIFIED. The dn(L−r) upper clip is irrelevant because centres are restricted to [0,L/2].
  - novelty: Below the public 4.59 (jlevy) and 4.5705 (anabology) bounds known on 18 Sep.
  - importance: Superseded numerically (WP147, EXT46198). Shows that the point-weight family is easy to certify.
- **H-C1C2** [method-limit] C1: if ν*(L0) ≥ 17 then no weighted unavoidable point set proves s17 ≥ L' for any L' > L0. ν* is the fractional packing number with interior-depth ≤ 1; the proof is LP duality plus a dilation that handles closed vs open squares. C2: ν*(4.64) > 17, via a 2096-square rational family with claimed depth max 4999999/5000000.
  - validity: C1 is sound; I checked the proof and it is short. C2 is unverified: only containment, mass and sampled depth were replayed. The continuum depth maximum was never replayed, and the witness file (scratchpad/r4/ceiling/cert_h464.json) no longer exists; I checked and the directory is empty. An audit's finite-grid LP at L=4.6 gave values 16.8-18.2 depending on the grid, which suggests the point-weight ceiling is around 4.6-4.64.
  - novelty: A standard duality observation applied to this problem; the numerical cap would be new if verified.
  - importance: High conceptual value. One-square-at-a-time point charging almost certainly cannot reach U, so any proof needs constraints that are valid for integral but not fractional packings (k-of-m capacities, odd cycles, pair or triple geometry).
- **H-RETRACT-FROZEN** [other] Retracted: 'all 17 rotations frozen at E1' (h2_milp.py).
  - validity: I confirmed in the source: line 48 encodes grad·d + M z ≥ M, the opposite of the documented −M(1−z), and line 64 keeps best=0 when res.success is false. Square 9 has an exact rotating path (reviews/master_live_audit_20260920/check_square9.py).
  - novelty: n/a
  - importance: Local theory must allow for rattlers (square 9) and sliders (squares 4 and 13).
- **H-LOCAL** [structural-lemma] Corrected local picture at E1: 22 contact pairs, 29 wall contacts, 8192 separating-branch selections (1024 with square 9 omitted); an exact stress with 43 positive multipliers on 62 genuine rows; min dL = 0 over the union of cones. LOC: local minimality in an l∞ box of radius 6e-6 over the 48 non-rattler coordinates (and its 8 images).
  - validity: The stress is exact for one selection. Union-of-cones rigidity is floating-point MILP in SOLUTION.tex, but LOC was replayed by the master with exact identities (132 identities, 44 shared-cone expansions). The closure chain (audit objection 5c) was never written out. The abstract's 'admits no infinitesimal improvement' leans on this.
  - novelty: New and careful; the disjunctive (union-of-cones) treatment is the correct lesson.
  - importance: A local theorem is a necessary half of any s17 = U proof, but radius 6e-6 is far too small for a global complement argument to reach. Insight: flat contacts create first-order 'cusp' costs |ψ|/2, so local rigidity is non-smooth and first-order. The positive trace of the weighted Hessian shows naive negative-semidefiniteness certificates fail.
- **H-HARNESS** [method-limit] Harness and verdict-predicate failures:
(i) The string 'VERIFIED' was found inside 'NOT VERIFIED', producing fake lower bounds up to 4.668.
(ii) The bnb engine's accumulator 2^-depth underflowed to 0.0, so a partial search printed INFEASIBLE for an exactly admissible 9-square packing.
(iii) corner_bnb.c prints PROVED with up to 20 unresolved leaves.
(iv) drop9.py printed success after a timeout with done<total.
(v) A sentinel best=1e9 was printed as a passing adversarial control.
(vi) In Phase 2 (WP-2), wp_adv_check --resume accepts a fabricated DONE summary.
  - validity: Documented with reproductions in SOLUTION.tex §9, audits/a-bnb/AUDIT.md §2.3, audits/a-region/AUDIT.md §1c/§8 and research/master/wp-master-audit-20260923. I spot-checked the h2_milp analogue in the source.
  - novelty: n/a (lesson)
  - importance: Any computer-assisted exclusion needs integer or exact accounting of unresolved leaves, exit-code discipline, negative controls, and a monotonicity-in-tolerance test.
- **H-BNB-SCOPE** [method-limit] Measured scale of naive global interval branch-and-bound at n=17: about 7.9e45 leaves at L=4.65 and about 3e45 at U−1e-6 (tail-dominated underestimates), i.e. at least 1e34 years at the measured throughput. Excluded measure is a worthless progress metric: the trivial region 'centres <1 apart' already excludes 1−3e-6 of the domain.
  - validity: The extrapolation is heuristic (Monte Carlo). The reduction lemmas SEP/ALG/CONT/R1-R3 were audited SOUND. The engine's success predicate was refuted, but its pruning logic is sound.
  - novelty: Useful honest negative; not a theorem.
  - importance: Confirms that brute-force B&B over the 51-dimensional space is hopeless; the proof must use structure.
- **H-CORNER** [structural-lemma] Local capacity lemmas:
- L0': interior-disjoint unit squares at relative angle d have |c−c'| ≥ (1+cos d+sin d)/2. Equivalently, the exact test is max over the 4 edge normals of |⟨Δc,n⟩| ≥ (1+|cos d|+|sin d|)/2, because the Minkowski octagon has 8 equal facet offsets.
- T1'': at most one square meets D(corner, 0.86); the exact threshold rho_2 = 0.87292460691... is algebraic of degree 12, not the claimed quartic.
- Edge capacity: 2 for r < 1−√2/2.
- Interior capacity: 4 for r < 1/(2 sin 36°) − √2/2.
  - validity: T1'' was proved independently at r=0.86 by an auditor with different code (147M boxes, 0 leaves). I confirmed with 220-digit arithmetic that the quartic's root differs from the degree-12 root by 4.55e-58. The 'radius 1/2 is optimal' witness was false (the squares overlap). The strict-endpoint use of T2/T3 in the LP had gaps.
  - novelty: L0' and the octagon test are elementary and probably folklore. T1'' and rho_2 are probably new but minor.
  - importance: The octagon oracle is the cleanest exact disjointness test for any algorithm. The corner and edge capacities are candidate ingredients for capacity cuts.
- **H-NEARAXIS** [partial-class-exclusion] Structural theorems proved for all packings with L ≤ 11689/2500:
- FC1: all tilts ≤ b implies L ≥ 2+3/w(b), so some tilt exceeds 7.45°.
- M1: two tilts exceed 1/64 rad.
- ST1: at most 15 axis-parallel squares.
- TA1/SC1: in the fifteen-core class, both exceptional tilts exceed 2.40° and one exceeds 18.19°.
- FF1: count-restricted exclusion up to 8.03°.
  - validity: Multiple independent cross-audits, all SOUND after statement repairs. I re-derived FC1 (inscribed 1/w box, interval-graph perfection, AM-GM end terms) and its thresholds 7.4536° and 5.3116°.
  - novelty: Probably new but narrow; the five-chain argument is an elegant, reusable counting device.
  - importance: Low. They exclude near-axis-parallel regimes of negligible tilt-space measure (the registry itself cites about 1e-27 for M1), far from E1 (7 squares at 36-40°). No scalar bound gain. Useful only as early case splits.
- **H-CAPCUT** [method-limit] Master proposal (reviews/master_20260920/NEXT_MATHEMATICS.md): capacity cuts beyond fractional depth. It includes a robust five-cycle of placements whose disjoint selection has size ≤ 2 while fractional mass is 5/2; the general lemma n ≤ Σ y_r κ_r; and sound finite conflict graphs with α(G) ≤ 16.
  - validity: I verified the five-cycle exactly: adjacent max coordinate difference 4/5, non-adjacent ≥ 6/5, all inside [0,13/5]^2. The general lemma is correct.
  - novelty: Standard idea from integer programming (odd-cycle/clique inequalities) applied here. The archive abandoned it after the region-exclusion worker's overgeneralised 'EXACTLY ZERO improvement' headline, which an audit rated a GAP (4 L-values, one grid, discs only).
  - importance: High. This is exactly the escape route from the point-weight ceiling. Kleddamag's external 2-of-3 threshold charging, now the accepted 4.6198, belongs to this family.
- **H-GAPACCOUNT** [global-bound] Scalar lower-bound history: 4.1231 (area) → 4.46 (Lean, 19 Sep) → 4.5625 (L1, 20 Sep) → 4.59375 (WP147, internal, 23 Sep) → 4.6197911 (EXT461, external Kleddamag, 24 Sep) → 4.6198 (EXT46198, re-centring, +8.9e-6, 25 Sep). Upper bound U unchanged.
  - validity: The arithmetic is mine (checks.py). Relative to U−4.5625 = 0.11303: WP147 closed 27.6%, the external import 23.0%, the re-centring 0.008%. The remaining gap is 0.05573, 49% of that baseline.
  - novelty: n/a
  - importance: The in-house net scalar gain over the public 4.59 is about 0.0038. Most real progress in the lower bound was imported.

## Strengths
- There was a strong adversarial-audit culture. Every major error I traced (big-M sign, OR-as-AND stress, unsound sign test, the 'VERIFIED' substring, f64 underflow, PSLQ misreading, quantifier slips, upward rounding) was caught internally before being promoted to a theorem.
- SOLUTION.tex is honest: it never claims optimality, separates exact, interval and floating-point results, and documents its own errors (§9 'A caution about implementations').
- The Lean model is faithful and axiom-clean (no sorry/axiom/native_decide; only the standard 3 axioms), including the correct closed-vs-interior dilation bridge.
- The exact algebraic E1 realisation is correct; I recomputed U to 40 digits. The L1 certificate replays: I compiled and ran it, and a negative control fails as it should.
- The fractional-ceiling theorem C1 and the capacity-cut/conflict-graph framework (NEXT_MATHEMATICS.md) correctly diagnose why point-weight methods cannot reach U.
- The local analysis at E1 was put on the correct disjunctive footing: 22 contacts, 8192 branch unions, the rattler and sliders identified, the cusp mechanism explained.

## Weaknesses
- No global mechanism capable of reaching U was ever developed. Most accepted structural theorems address near-axis-parallel classes far from the E1 regime (7 squares tilted 36-40°), with zero scalar-bound gain.
- The clean-room policy ('do not search', 'assume a complete affirmative proof exists') caused days of re-deriving or under-performing public results. Examples: the Lean 4.46 was built on external mira points while public bounds were 4.59; Kleddamag's 4.6198 was public by about 21 Sep but imported only on 24 Sep.
- Evidence handling was fragile. The ν*(4.64) witness was kept in an ephemeral /tmp scratchpad and is now lost. The search statistics (36,905 minima, second-best 4.67765) have no raw data. lp460.log is not reproducible from the delivered code. The Lean build is broken because the mathlib package was deleted.
- Verdict predicates in computational tools were repeatedly unsound: string matching, float-underflow completeness, tolerated unresolved leaves, timeouts reported as success, sentinel values printed as a pass, forgeable resume records.
- Method-level impossibility claims were overstated repeatedly: second-order routes 'closed' by ambient trace; 'EXACTLY ZERO' capacity-cut gain; the 4.64 ceiling used to block families while unverified; 'no sharpening can ever feed the relaxation'.
- Many agents were lost to usage and output limits (r2: 7 of 10 agents died; r3: families E and G exceeded the 64k output limit), wasting rounds.
- The formal (Lean) side stopped at 4.46; 4.5625, WP147, EXT46198 and all structural theorems are unformalised.
- Minor manuscript overclaim: the abstract says E1 'admits no infinitesimal improvement', while the body labels the union-of-cones result floating-point. Exact support exists only through the separate LOC certificate, whose closure chain is unwritten.

## Claims needing check
- ν*(4.64) > 17 (C2): witness lost; the continuum depth maximum was never replayed
- The numerical-search statistics in SOLUTION.tex §8 (36,905 minima; second-best 4.67764829; symmetric floor 4+1/√2; violation law 0.286δ): no raw data
- LOC closure chain (audit objection 5c) and whether the 6e-6 box statement really yields L ≥ U, including the slider directions of squares 4 and 13
- SOLUTION.tex abstract's 'admits no infinitesimal improvement': the body gives only floating-point MILP over 8192 cones
- The Lean 4.46 build should be re-run after restoring mathlib v4.34.0 (commit 5ed2965...) from a local cache without network refetch
- EXT461/EXT46198 continuum sweeps (external provenance; outside my area but load-bearing for the current bound)
- Whether WP147 (4.59375) is independent of jlevy's public 4.59 point set (provenance says Team B produced it; RESEARCH.md shows 4.59 was known)

# AREA: Classification by k (the number of unsigned tilts above 1/64 rad) and the related class exclusions (FC1, FC1-RANK, M1, F15, TKPG/TA1/SC1, FF1, RP3/RP4, MP6/MP7, CM9, H16-R3, H16W105, C14-FOUND, C14-O20-POINT, C14-SI20-FULL, ATCBOX77, S1J-78, C13-PIN17, C13-T135, RDZB, ER6, GRID-DEFICIT, AREA-M1X-S, S2)

## Detailed summary
Scope and method. I read control/claims.json (all 74 claims), STATUS.md, APPROACHES.md, and these reports: research/master/progress-assessment-20260925, proof-strategy-20260924, fifteen-review-20260923, h16-c14-review-20260923 (including H16_v2.tex and MASTER_LEMMAS.tex), h16w-admission-20260924 (REPORT and MASTER_ANALYSIS), si20-admission-20260924, c13-foundation-20260924, c13-admission-20260925 (C13_T135.tex), chain-chord-mass-20260922/NINE_DEGREE_THEOREM.tex, watchdog-review-20260924-03 (FC1_RANK.tex, M1X_SCOPE.md), the GLOBAL_MAP_V2 input, the RDZB zb-spec, and new-routes-20260924 (ER6). I also ran my own checks with the stdlib Python 3.14 (numpy, mpmath and sympy are not installed); the scripts are in scratchpad/kclass/.

The underlying setup. V = 11689/2500 = 4.6756 is just above U ≈ 4.675530 (V−U ≈ 7e-5). A near-axis square (tilt at most 1/64) contains an axis core of side s = 3937/4000. Because 4s < V < 5s, the lattice s·Z² at 'band' phases in (d,s)², with d = V−4s = 0.7386, puts exactly one probe point of a 4x4 grid into every core. From this come the 'token' structure (C14-FOUND: token indices are monotone in the phase and drop at most once, no token slides in both directions, at most two slider chains) and the hole patterns (21 D4-orbits of hole pairs when k=3; I verified the count 21). Near-axis squares number at most 16, so k>=1 holds trivially.

Proofs I checked myself.
(1) FC1-RANK. Each square contains a concentric axis square of side 1/w. The open projections form an interval graph, which is perfect. With 17 = 4·4+1 squares there are five boxes with pairwise disjoint projections on one axis. Summing gaps and the two wall insets, and using (w+1/w)/2 >= 1, gives L >= 2 + 1/w(1) + 1/w(2) + 1/w(3). The proof is correct and elementary. At V it forces a tilt above 7.4516° (I recomputed this). For E1 it only gives 4.1301.
(2) CM9. I checked the whole proof. Chord profile: the chord is 1/cos t on the flat part and (w−2d)/(w²−1) on the slopes. Four-line lemma: every square of width at most W has total chord length at least 1 over the four probe lines. The three interior squares of the five-chain are forced to width at least w0 = 1/G > 1. The concave lower profile h(d) = (W−2d)/(W²−1) then gives these three squares a total chord of at least B on the probes, and 14 + B > 4V contradicts the per-line capacity V. All rational margins reproduce exactly, e.g. B−(4V−14) = 42136531/774700625 ≈ 0.0544, and (4W²−3)² > 5 gives the 9° corollary. A Monte Carlo test of the four-line lemma (3·10^5 samples) gave a minimum chord sum of 1.0000000000. The proof is sound.
(3) The H16 grid chain, at the level of the proof idea. Unit-chord windows have length ℓ(w) = 1+w−w². Tight/loose quadruples, the interval-hitting lemma, a bijective 4x4 labelling, octagons O_kj inside Q_kj, the combined-point lemma q = (P·u)u + (P'·u')u' ∈ Q, and junction confinement of a free disk form a correct chain. The method needs L < 4+5w−4w², which caps it at w < 1.09588 (5.796°); I reproduced this. H16W105 (15 narrow squares, one arbitrary square Z, and a free disk; 113,923 leaves in a 5-dimensional tree, two kernels) is plausible. I did not re-derive the leaf predicates.
(4) C13-PIN17 zero-count lemma. For tilt t between about 0.91° and 17°, the phases at which a square contains no lattice point form a rotated square of half-side r = (s·w−1)/2. A 2·10^5-sample Monte Carlo test gave 0 mismatches. The corner-pinning step is also sound: each zero-count set can contain at most one corner of the phase square, since the horizontal chord 2r/cos t is less than s−d, and so on.

Coverage map for L <= V. Write τ(1) >= τ(2) >= ... for the sorted tilts.
Accepted conditions that hold for every k: τ(1) > 9° (CM9); τ(2) > 5.79° (H16-R3); τ(3) > 2.9415° (H16W105); and 1/w(1)+1/w(2)+1/w(3) <= V−2 (FC1-RANK). FC1-RANK removes extra profiles only where τ(1) < 15.73°, τ(2) < 10.16° and τ(3) < 6.71° (figures from GM-v2).
- k = 0, 1, 2: fully excluded. k <= 1 is trivial; k = 2 follows from H16W105 and also from F15.
- k = 3 (C14): master-admitted exclusions are all of si20 (every angle), twelve O20 point-tilt instances, one of 120 strip boxes in si12 (ATCBOX77), and one centre neighbourhood of radius 1/1000 (S1J-78). The teams report 19/21 constant orbits and 188 (or 189)/190 moving cases closed, but these counts are not admitted. Reported residuals are si12, moving si4 (only root-partition verification so far) and si138. Status: partially excluded.
- k = 4 (C13): excluded when all four tilts are at most 13.5° (C13-T135). The pinned normal form holds up to 17°. Open when τ(1) > 13.5°, and no structure exists above 17°.
- k = 5..17: only the universal cuts. The pending RDZB candidate adds 60 low-angle orthants, e.g. all tilts <= 9.5°, (17, 9^4) for k=5, (14, 9^6) and (41/4^3, 9^4) for k=7. Everything with τ(1) above roughly 16–17° is open.
- E1 has k = 7: tilts 39.805° (six squares) and 36.624° (one), with ten squares exactly axis-parallel (I computed these from control_packing_at_V.json). No result touches its region. By construction the k=7 class cannot be excluded at L <= V. The real target is k=7 with L < U, including the exact equality case, and no machinery addresses it. The only E1-local items are ER6 (1/128 neighbourhoods of E1 with one tilted square made near-axis, a pending candidate) and the ISC stress candidate.

Why the engines stop. Each tool has a hard limit: the H16 grids stop at w = 1.0959; corner pinning stops at 17°; C13 needs at least 13 cores; FULL-COLUMN-FENCE needs A >= 13; AREA-M1X-S shows that a 45° square misses every band probe, so fixed-period separable counting cannot exclude profiles (45°, x^n, 0^(16−n)). My own computation adds a sharper threshold. The zero-count set of a square contains the whole band exactly when w >= 1/d, i.e. tilt >= 28.21°. Such a square can be placed so that it has no lattice point at any band phase, and every tilted square of E1 is above this threshold. At E1V the band-phase counts leave slack: the axis squares use 10–11 lattice points and the seven tilted squares 4–6 in total, and in most phases 3–4 of the tilted squares contain none. The 4x4 lattice budget therefore has little tension near E1.

Contribution to the bound gap: zero. None of these results moves the universal lower bound. It went L1 4.5625 → WP147 4.59375 → EXT461 4.619791 (external) → EXT46198 4.6198 (+8.9e-6). The remaining gap is about 0.05573.

## Results
- **FC1-RANK (and FC1)** [global-bound] For N>=17 unit squares in [0,L]^2: L >= 2 + 1/w(1)+1/w(2)+1/w(3), where w = cos t + sin t. FC1 is the uniform-angle corollary: at L<=V some tilt exceeds 7.45°.
  - validity: Correct; I checked the full proof. It uses interval-graph perfectness, 17 = 4·4+1, inscribed axis squares of side 1/w, and wall insets (w+1/w)/2 >= 1. I recomputed the threshold at 7.4516°.
  - novelty: The chain and inscribed-square idea is classical in spirit (Erdős–Szekeres / Dilworth-type chain). The joint-rank form is probably new but modest.
  - importance: A cheap, universally valid screen. Very weak for large tilts: at E1 it gives 4.1301. Useful as a lemma (the five-chain), not as a closure tool.
- **CM9** [partial-class-exclusion] At L<=V some square has width > 2289/2000, so some tilt exceeds 9°.
  - validity: Sound. I checked every step: chord profile, the four-line mass lemma, pinned-width forcing w >= 1/G, the concave lower profile, and the counting 14 + B > 4V. All rational margins reproduce exactly, and a Monte Carlo test of the mass lemma found no violation.
  - novelty: New as a statement, as far as I know. The probe/line-mass technique has the flavour of Stromquist/Nagamochi-style arguments.
  - importance: It removes the 'all tilts small' corner. The pinned-square mechanism (chain interior squares forced to be wide) is reusable. It says nothing about the E1 regime.
- **H16-R3 / H16W105** [partial-class-exclusion] At least two widths exceed 5479/5000 (5.79°). Fifteen squares of width <=21/20 plus one arbitrary square leave no free disk of radius 1/2, so at least three widths exceed 21/20 (third tilt > 2.9415°), which gives k >= 3.
  - validity: The analytic chain (tight/loose grids, octagon labelling, combined-point lemma, junctions) is correct at the level of the proof idea. The computer parts (88 cells; 113,923 leaves with two kernels) are plausible but not re-derived by me. I reproduced the method ceiling w < 1.09588.
  - novelty: A variant of the unavoidable-points method (Stromquist, Nagamochi). The specific grid/octagon lemma and free-disk exclusion appear new.
  - importance: The most elegant reusable structural tool in this area ('each narrow square contains a point of every tight×loose grid'). It is hard-capped at 5.8° per square and needs at least 15 narrow squares, so it cannot reach E1, which has only 10.
- **F15 + TKPG/TA1/SC1/M1** [complete-class-exclusion] At least three tilts exceed 1/64 rad at L<=V; that is, the fifteen-near-axis class is excluded (755,924 Farkas leaves).
  - validity: Plausibly valid (independent checker, 36 classes). Logically superseded by H16W105, which implies it.
  - novelty: New but redundant in hindsight.
  - importance: None beyond H16W105. The token foundations (TKPG) remain inputs to C13 and C14.
- **FF1, RP3, RP4, MP6, MP7** [partial-class-exclusion] Exclusions and count statements under the hypothesis that all tilts are at most about 8.0–8.2°.
  - validity: Audits delivered. Since CM9, all of these are vacuously true: no packing at L<=V has all tilts <= 9°.
  - novelty: Superseded.
  - importance: None.
- **C14-FOUND (token structure)** [structural-lemma] For 14 near-axis cores at generic band phases: each core holds exactly one probe of a 4x4 grid; token indices are nonincreasing and drop at most once; sorted missing multisets are monotone; full rows are pinned; no token slides in both directions; at most two slider chains; plus the W14/X14, S1 and W+ row inequalities.
  - validity: The token and monotonicity parts are correct; I checked the no-double-slider hand proof in MASTER_LEMMAS.tex. The window/coupled rows (W14/X14/W+) are complex and were checked only by AI auditors.
  - novelty: New, and clever.
  - importance: A good combinatorial skeleton for near-axis-rich packings. It could give a finite hole-pattern enumeration for A = 10 (the E1 case), but the token lemmas give little rigidity there.
- **C14-SI20-FULL, C14-O20-POINT, ATCBOX77, S1J-78** [partial-class-exclusion] k=3: the constant hole orbit si20 is excluded for every angle (7.7M leaves). Also point-tilt instances, one si12 angle box (1 of 120), and one centre neighbourhood of radius 1/1000.
  - validity: SI20 is plausibly valid (independent kernel, fresh replay). The other three are valid but of negligible measure.
  - novelty: New, computational.
  - importance: Low. Even a complete C14 closure leaves E1's class untouched, as the repo itself states.
- **C13-PIN17** [structural-lemma] For exactly four exceptional squares, all at most 17°: the zero-count phase set of each is a rotated square of half-side (s·w−1)/2 (periodic); the four sets are bijectively pinned to the four phase corners; every exceptional tilt exceeds 0.9°.
  - validity: Correct. The zero-count lemma passed a 2·10^5-sample Monte Carlo test with 0 mismatches. The 17° cap comes from the chord bound 2r/cos t < s−d.
  - novelty: New, and elegant.
  - importance: A reusable exact description of lattice avoidance by tilted squares. It shows exactly where lattice counting stops working.
- **C13-T135** [partial-class-exclusion] No packing at L<=V has exactly four tilts above 1/64 with all four at most 13.5°.
  - validity: Plausible. However, the admission rests on a fresh execution of one audited kernel (1,466,316 nodes) rather than on a stored leaf certificate. Floats nominate witnesses and Fractions confirm them.
  - novelty: New, computational.
  - importance: Closes only the low-angle part of k=4. Above 17° there is no structure.
- **RDZB** [partial-class-exclusion] 60 downward-closed tilt-profile orthants are excluded, including all tilts <= 9.5° and restricted profiles up to 21° (k=3), 17° (k=5) and 14° (k=7).
  - validity: Independent audit delivered; foundations not yet master-integrated.
  - novelty: New.
  - importance: Small extension of the low-tilt corner. The band-support obstruction blocks extension to large tilts.
- **AREA-M1X-S (plus my 28.2° threshold)** [method-limit] Fixed-period (s) separable phase-count certificates can never exclude profiles (45°, x^n, 0^(16−n)). My addition: a square is blind to all band phases iff w >= 1/d, i.e. tilt >= 28.21°.
  - validity: The AREA-M1X-S proof is correct as scoped. I derived the 28.21° threshold analytically (r >= (s−d)w/2 iff d·w >= 1), and at E1V the band lattice budget has slack.
  - novelty: New obstruction.
  - importance: High as a stop sign: near-axis-lattice counting cannot handle the E1 regime.
- **ER6 / GRID-DEFICIT / S2** [partial-class-exclusion] ER6: 1/128 neighbourhoods of E1 in which one tilted square is made near-axis cannot hold 11 near-axis squares. GRID-DEFICIT: generalisation of the grid argument to r missing grid points (draft). S2: a necessary separating-axis inequality for a near-axis/tilted pair.
  - validity: ER6 was audited SOUND but is local. GRID-DEFICIT is unaudited, and its r=2 version requires 14 narrow squares. S2 is standard and correct.
  - novelty: S2 is not novel. ER6 and GRID-DEFICIT are new but narrow.
  - importance: Low. ER6 is the only statement near E1 and it is local. S2 is a useful building block.

## Strengths
- The mathematics I checked is correct and carefully quantified: exact rational constants, closed and open boundaries, contacts. FC1-RANK and CM9 are complete elementary proofs; I re-verified every margin.
- It produced several genuinely reusable structural lemmas: the H16 tight/loose grid lemma with octagon labelling and the combined-point lemma; token monotonicity and the no-double-slider lemma; the exact zero-count phase-set description and corner pinning (C13-PIN17); the four-line mass lemma with pinned-width forcing.
- The repo is honest about method ceilings and documents them explicitly: the H16 limit 1.0959, AREA-M1X-S, the COREBAR/JOINT/CENTRE-STAR non-packing witnesses at 4.674 < U showing that core relaxations are too weak.
- The repo's own self-assessment is largely accurate. It states that k<=4 work does not touch E1, that leaf counts are not progress, and that the scalar bound is unchanged.
- Continuum certificates were independently replayed, often with two kernels (H16W105) and mutation tests.

## Weaknesses
- Zero contribution to the universal lower bound. The whole k-programme only excludes regions at L<=V, above U.
- Only k<=2 is fully closed, and k<=1 is trivial. k=3 is admitted only for si20 plus negligible boxes. k=4 is closed only up to 13.5°. k>=5 is covered only in the low-tilt corner (τ(1) below about 9–16°).
- E1's class (k=7, tilts about 37–40°, ten axis squares) is completely untouched. There is no mechanism for its sharp equality case at U.
- The engines have hard ceilings well below E1's tilts: H16 at 5.8° per narrow square; pinning at 17°; band lattice counting blind from 28.2°; fence and core lemmas need A >= 13.
- The partition by k at ε = 1/64 does not match where the tools actually work (5.8°, 17°, 28.2°, number of wide squares), so it is bookkeeping rather than a structural reduction.
- A large share of the effort is redundant: F15/TKPG/TA1/SC1/M1 are superseded by H16W105; FC1/FF1/RP3/RP4/MP6/MP7 are made vacuous by CM9 yet still carry pending reviews.
- More than 10M certified leaves (F15 about 0.76M, SI20 7.7M, C13 1.47M, SI4 1.73M) were spent in the easy small-k corner.
- Heavy process overhead (receipts, pins, watchdogs, budget caps) relative to mathematical content. Many 'admitted theorems' are local slivers (one box of 120; a neighbourhood of radius 1/1000; point instances).

## Claims needing check
- The C14 round-2 merge (19/21 constant orbits, 188–189/190 moving cases) and the si4 closure beyond root-partition verification.
- The C13-T135 kernel logic (FOLD/HM count assembly, SIDE predicate, inherited tuple deletion), which is admitted by execution rather than by a certificate. Also its TKPG dependency.
- The C14-FOUND W14/X14/W+/S1 row derivations that feed SI20's 7.7M leaves.
- The H16W105 leaf predicates G, V1, V2 and E (CL/FLL rectangle lemmas) in the 5-dimensional tree.
- RDZB's RD_AREA / phase-count foundations and the 41 band-integral bins.
- ER6's support-function inclusion (side 15/16) and the capacity sweeps.

# AREA: External state of the art and literature (web): the parallel 2026 AI-assisted s(17) projects (Kleddamag, Guzhou0806/N17, Mira-acc, jlevy/squares, MacIver, Burns/Massaccesi, anabologyco), classical exact-value literature, proof techniques, and how the lucasterix/17squares repo compares

## Detailed summary
What I did: I read the repo's literature review (research/master/literature-review-20260924/{REPORT.md,SOURCES.json,EXTERNAL_TRIAGE.json}), the claim registry (control/claims.json: L1, WP147, EXT461, EXT46198, TRIANGLE-AREA and others), and the admission reports for 4.6198 (research/master/global-geometry-20260925, global-candidate-audit-20260925, collective-charge-20260925). I then checked every external source through the GitHub API, raw files and the web: the READMEs and commit histories of Guzhou0806/n17-square-packing, Kleddamag/17- and 11-squares-certified-bound, Mira-acc/17squares, jlevy/squares (README, packing/frontier/n-017.md, CERTIFICATE-REACH.md, SYNOPSIS.md, reviews) and DRMacIver/square-packing-research (including its Lean files). I also checked Burns's blog, the Kingbird/Friedman tables, Manifold, the EJC and arXiv papers, and ran web searches for any claimed proof or better packing.

1. The current external frontier (25 Sep 2026). The strongest public claimed lower bound is Guzhou0806 R052, s(17) > 231001/50000 = 4.62002, published 2026-09-25 05:07 UTC (https://github.com/Guzhou0806/n17-square-packing). It has 15,721 angle intervals, 18,585 points, 4,504 threshold groups (2-of-3 and 3-of-5), and a counting surplus of just 2 units at a 1e-12 scale. I recomputed 17×999426274093 − 16990246659579 = 2 and L = 231001/50000 × 230650/231001 = 4613/1000. Guzhou reports that Kleddamag has an unpublished bound of 4.62001; that is hearsay only. The strongest bound that another project has independently replayed and reviewed is Kleddamag v1.0.0, 461300/99853 = 4.6197911. jlevy/squares registers it at V4/C3, meaning both checkers use one sweep method. The ladder, all dated 2026:
- Before 2026, the published record (Green, via Friedman DS7) was (40√2+19)/17 = 4.4452.
- July–August: Brandwijk 4.45 (18 Jul), Burns 4.4811, MacIver 4.4502 (8 Aug), Mira 4.4683, Fort 4.4566, anabologyco 4.5705 (16 Aug), Massaccesi 4.5058 (21 Aug).
- Early September: Levy T-019 4.59 (4 Sep); Mira 4.613 (7–8 Sep).
- 19–21 September: Guzhou R012 461300/99999 = 4.61305; Mira and Guzhou R038 4.6141535; Kleddamag 4.6197911 (21 Sep).
- 23–25 September: Guzhou R042 4.6198374 and R043 4.6198836 (23 Sep), R050 4.6198883 (24 Sep), R052 4.62002 (25 Sep).
No one claims a better packing than Bidwell's (Kingbird still lists Bidwell 1998, 4.67553009360455) or a proof that s17 = U. Burns (5 Aug) found a distinct second basin at 4.677648294965 with 11 axis-parallel squares and 6 at a common 39.63° tilt. The repo's Team B rediscovered it as CA-04.

2. How the repo compares on the scalar bound. The repo started 22 Sep, inheriting 73/16 = 4.5625 from legacy work. Until the user authorised web research on 24 Sep, it worked with "No public research ... fetched" (archive/SNAPSHOT_MANIFEST.json). Its own method reached WP147 = 147/32 = 4.59375 on 23 Sep, when public external bounds were already 4.6130 to 4.6198. It then imported Kleddamag's bound as EXT461. Its only scalar result at the frontier is EXT46198 = 23099/5000. That is Kleddamag's frozen weights, triples and 7,853 rows, translated to the centre of a slightly larger container and swept again. The gain is 4447/499265000 ≈ 8.9e-6, about 0.016% of the remaining gap. The candidate was produced 25 Sep 01:19 UTC, 1.6 days after Guzhou R042 (4.6198374) had already exceeded it, and it was admitted without the repo knowing. R042, R043, R050 and R052 appear nowhere in the repo. The literature review of 24 Sep called 461300/99853 the strongest external bound, although R042 and R043 were public the day before. So the repo lagged on the scalar bound throughout, and its own frontier contribution is effectively zero.

3. Priority problems for claimed new structure.
- TRIANGLE-AREA (admitted 25 Sep): three interior-disjoint unit squares with all pairwise centre distances at most √2 have centre-triangle area at least 1/2. This is a special case of MacIver's Center-Area Lemma (non-obtuse centre triangle ⇒ area ≥ 1/2, sharp). That lemma has a public sorry-free Lean proof in DRMacIver/square-packing-research (pushed 10 Aug 2026; CenterAreaLemma/Reciprocal/Proof.lean). The reduction is one line: centre distances of disjoint unit squares are at least 1, so all sides lie in [1, √2], giving c² ≤ 2 ≤ a²+b², so the triangle is non-obtuse. MacIver's notes even call the distances-in-[1, √2) range "the hard content". The repo never cites MacIver.
- The separating threshold (1+cos δ+sin δ)/2 used in ORIENTATION-PATH is MacIver's H(t) and is elementary.
- CLEARANCE-TRANSFER (moving cores within their parents to use clearance) is Mira's "analytic recentering corollary" of 20 Sep.
- Threshold atoms (k-of-m, capacity floor(m/k)) come from Levy T-025 and Kleddamag; the repo imported them with attribution.
- The quantitative extensions (ALIGNMENT-RIGIDITY, CLIPPED-ETA, ANGLE-COST) and the Delaunay transfer may be new. I could not confirm.
- The repo's n=17 tilt-profile theorems (F15, H16-R3, H16W105, CM9, C13-T135, C14-SI20-FULL, which close k≤2 and parts of k=3 and k=4 at L≤V) have no external n=17 counterpart that I found. These are the repo's most distinctive contribution in kind. Their analogue elsewhere is Stromquist's 0°/45° theorem for n=11 and jlevy T-036.

4. Method limits established externally. A counting certificate can never exclude side U, because a packing exists there. jlevy's CERTIFICATE-REACH gives the cap for a fixed 181-direction net as U·B·max(cos δ+sin δ)/(1+D) = 4.6710 for n=17. Parent-core catalogues are less limited, but the binding limit is the covering value (the fractional or threshold-relaxation value), which is unknown. Returns are sharply diminishing: from R042 to R052 the bound rose about 1.8e-4, while the intervals doubled and the surplus shrank to 2e-12. For n=11 the jlevy record says every counting family it holds is capped at or below 3.875 and "counting cannot exclude the feasible side U". MacIver's claimed "witness-measure LP barrier" (no witness-measure argument can prove s(17) > 4.5) is contradicted by the certificates at 4.59 and above, so either its scope is narrower or it is wrong. Treat barrier claims in this area with care.

5. Classical literature and techniques. Proven values (Kingbird):
- Göbel: s(2)=s(3)=2 and s(5)=2+1/√2.
- Kearney–Shiu 2001/02: s(6)=3.
- Friedman: s(7)=s(8)=3, s(14)=s(15)=4, s(24)=5, s(35)=6.
- Stromquist 2003 (EJC 10 #R8): s(10)=3+1/√2; s(11) ≥ 2+4/√5 ≈ 3.7889; packings of 11 squares using only 0° and 45° need side at least 2+2√(8/9) ≈ 3.8856.
- Nagamochi 2005 (EJC 12 #R37): s(n²−1)=s(n²−2)=n, and in general s(N) ≥ min{⌈√N⌉, 1+√(N−2⌊√N⌋+1)}, which gives only 1+√10 = 4.1623 for N=17.
- Bentz 2010 (EJC 17 #R126): s(13)=4, s(46)=7. Bentz 2016 (arXiv 1606.03746): s(22)=5, s(33)=6, using continuously varying families of unavoidable sets.

Every proven case either has an integer side (the m²−k families) or is a 45° structure (s(5), s(10)). No case with a generic algebraic side has ever been settled. n=11 (Trump, degree 8) is still open even with the jlevy apparatus: gap 0.0021, "optimal at its own angle" (T-036), and an isolation radius of about 0.004 (BC-240). The asymptotic waste results (Erdős–Graham, Roth–Vaughan, Bui arXiv 2508.04603, McClenagan arXiv 2602.01484) do not bear on n=17.

## Results
- **EXT-FRONTIER-R052** [imported-external] The strongest public claimed lower bound is s(17) > 231001/50000 = 4.62002 (Guzhou0806/N17 R052, 2026-09-25 05:07 UTC; 15,721 intervals, 18,585 points, 4,504 threshold groups including 3-of-5; surplus 2 units at 1e-12). Kleddamag reportedly has an unpublished 4.62001.
  - validity: Plausible. Same audited architecture as Kleddamag, with Python and Node/BigInt checkers. I recomputed the budget arithmetic (17×999426274093−16990246659579=2) and the scaling (A·231001/50000 = 4613/1000). No third party has replayed or reviewed it yet. The 4.62001 figure is hearsay.
  - novelty: External; incremental over Kleddamag (+2.3e-4) through larger resource dictionaries and 3-of-5 groups.
  - importance: Sets the current universal lower bound (gap to U 0.05551). It is the best starting point for any global exclusion step, but it is a counting certificate and cannot approach U.
- **KLEDDAMAG-461300-99853** [imported-external] s(17) > 461300/99853 = 4.6197911 (Kleddamag v1.0.0, commit a499e2c, 21 Sep 2026): points plus 2-of-3 threshold atoms, 7,853 parent-angle rows, strict inner cores, surplus 1,921,433 at 1e-9.
  - validity: High. jlevy/squares did a full replay and adversarial review and found no error (V4/C3; the two checkers are one sweep method). The repo did its own full replay (EXT461).
  - novelty: External, from the Levy (T-019, T-025), Mira and Guzhou R012/R038 lineage.
  - importance: The best independently verified universal bound. Its ledger of per-row minima is reusable for angle-profile inequalities (see proof ideas).
- **REPO-EXT46198-LAG** [global-bound] The repo's 23099/5000 = 4.6198 is Kleddamag's frozen certificate translated to the centre of a container of side 2306504447/500000000 and swept again; the gain is 8.9e-6.
  - validity: Plausibly correct: full primary sweep plus an independent sweep over all 7,853 rows. Trivially small.
  - novelty: A variant of the recentering/parent-side scans already used by Mira (20 Sep) and Guzhou (R038 onwards). Not frontier-moving.
  - importance: Negligible. It closes 0.016% of the gap, and Guzhou R042 (4.6198374, 23 Sep 10:46 UTC) had already superseded it before the candidate existed (25 Sep 01:19 UTC).
- **COUNTING-CAP** [method-limit] Counting (unavoidable-set, weighted or threshold) certificates can only exclude sides below U. For the fixed 181-direction net with shrink B, jlevy's cap for n=17 is U·B·max(cos δ+sin δ)/(1+D) = 4.6710; the binding limit is the unknown covering value of the relaxation.
  - validity: The cap argument is elementary and correct: scale Bidwell's packing so every square holds its own net-direction core. The 4.6710 figure is specific to jlevy's fixed-net instrument.
  - novelty: External (jlevy CERTIFICATE-REACH.md; X-014). The repo has analogous scoped obstructions for its own frozen functions (EXT-462-FIXED-CHARGE-CEILING, COREBAR-CEILING, JOINT-CEILING).
  - importance: Decisive. An optimality proof needs a non-counting local part near Bidwell (isolation plus local optimality) together with class- or profile-conditioned exclusion elsewhere. Observed returns are diminishing: R042→R052 gained 1.8e-4 while intervals doubled and the surplus fell to 2e-12.
- **MACIVER-CAL-PRIORITY** [structural-lemma] MacIver's Center-Area Lemma: three pairwise interior-disjoint unit squares, arbitrarily rotated, with a non-obtuse centre triangle, have triangle area ≥ 1/2 (sharp). A sorry-free Lean proof is public in DRMacIver/square-packing-research (Aug 2026). The repo's TRIANGLE-AREA is a direct corollary: centre distances in [1,√2] imply non-obtuse.
  - validity: I checked the corollary analytically (c² ≤ 2 ≤ a²+b²; collinearity is impossible). The Lean statement center_area_lemma_reciprocal was inspected at source level; I did not rebuild it.
  - novelty: The repo's TRIANGLE-AREA is not novel: public statement and machine proof predate it by about 7 weeks. The repo's quantitative extensions (ALIGNMENT-RIGIDITY, CLIPPED-ETA, ANGLE-COST) may still be new; unverified.
  - importance: A useful local three-body area inequality. Its global use (n ≤ (L−1)²+b/2+1) excludes only hull-boundary counts b ≤ 4 at L ≤ V, which is weak.
- **BURNS-SECOND-BASIN** [structural-lemma] A distinct competitive n=17 packing exists at side 4.677648294965 (Burns, 5 Aug 2026): 11 axis-parallel squares and 6 at a common tilt of about 39.63°, 0.0021 above U.
  - validity: Numerical construction; jlevy retains the coordinates and says the side is the root of a known quintic.
  - novelty: External; the repo's Team B rediscovered it independently (research/master/state-review-20260923/inputs/b/cons-assembly/REPORT.md, CA-04).
  - importance: Sets the sharpness any global exclusion must achieve: the k=6 common-tilt class has to be closed at L ≤ U with a margin of only about 0.002 in side.
- **NO-BETTER-PACKING-NO-PROOF** [other] As of 25 Sep 2026 no better packing than Bidwell's (U ≈ 4.67553009360455, degree-18 algebraic) and no claimed proof of s17 = U exists publicly.
  - validity: Based on the Kingbird table (2025–26 updates touch other n only), the jlevy frontier, web searches, and a Manifold market at 41% YES for a better packing.
  - novelty: n/a
  - importance: Confirms the problem is open and that U remains the target conjecture.
- **CLASSICAL-EXACT-VALUES** [imported-external] Proven: s(n)=⌈√n⌉ for perfect squares and for n=2,3,6,7,8,13,14,15,22,23,24,33,34,35,46,47,48; s(5)=2+1/√2 (Göbel); s(10)=3+1/√2 (Stromquist 2003). No case with a generic (non-45°) algebraic optimum has been proved.
  - validity: Published results (EJC and arXiv); Kingbird attributions checked.
  - novelty: Classical.
  - importance: Shows s(17) would be a qualitatively new kind of result: three orientation classes and degree 18. Even n=11 (degree 8) is open.
- **NAGAMOCHI-STROMQUIST-PROFILE** [partial-class-exclusion] Nagamochi 2005: s(N) ≥ min{⌈√N⌉, 1+√(N−2⌊√N⌋+1)}, giving 4.1623 for N=17. Stromquist 2003, Theorem 3: packings of 11 squares with orientations only 0°/45° need side ≥ 2+2√(8/9) ≈ 3.8856, the first restricted-orientation ('profile') theorem.
  - validity: Published.
  - novelty: Classical.
  - importance: Nagamochi is numerically useless at 17. Stromquist's Theorem 3 is the model for the tilt-profile exclusions the repo pursues (C13-T135 and others).
- **JLEVY-N11-TEMPLATE** [method-limit] For n=11: counting reached 31/8 (Kleddamag), leaving a gap of 0.0021. Trump's pose is certified strictly locally optimal with sup-norm isolation radius ρ ≈ 0.0040 (BC-240). T-035/T-036 prove Trump optimal within the family '6 axis-parallel + 5 at Trump's common tilt' via an exact cell tree of 139,441,005 records (7.8 GB). The far region is unpriced.
  - validity: External, machine-verified with an independent reader; I did not replay it.
  - novelty: External, Sep 2026.
  - importance: This is the only concrete worked architecture for proving a generic optimum (lower bound + isolation + restricted-family trees + far-region profile theorems). It also calibrates cost: one fixed-angle family at n=11 needed about 1e8 cells, about 1000 times the estimate.
- **THRESHOLD-ATOM-CAPACITY** [infrastructure] k-of-m threshold atoms: disjoint cores activate an m-point group at most ⌊m/k⌋ times (2-of-3 → 1, 2-of-5 → 2, 3-of-5 → 1). The k-of-m indicator expands by inclusion–exclusion with coefficients (−1)^(j−k)·C(j−1,k−1), so it is exactly sweepable.
  - validity: Correct and elementary; the 2-of-5 capacity 2 correction is documented in the jlevy n=11 review.
  - novelty: External (Levy T-025, Kleddamag, Guzhou).
  - importance: The mechanism that took counting past the one-body point ceiling (n=11: point-only cap 3.8288 versus 3.875 with thresholds).
- **MIRA-RECENTERING** [infrastructure] Mira's analytic recentering corollary (20 Sep 2026): cores may be translated inside their parents to use strict clearance, excluding slightly larger containers (4.614153538384596 → 4.614153538416645).
  - validity: Correct in principle; gains are tiny (1e-11 to 1e-5).
  - novelty: External. The repo's CLEARANCE-TRANSFER is a rediscovery of the same idea.
  - importance: Negligible.
- **MACIVER-BARRIER-CLAIM** [method-limit] MacIver's audit (8 Aug 2026) claims LP bounds prove no witness-measure argument can show s(17) > 4.5. Certificates at 4.59 to 4.62 exist, so the claim is either narrowly scoped or wrong (it was based on floating-point scipy).
  - validity: Doubtful as stated; I did not audit it.
  - novelty: External.
  - importance: A warning that method-ceiling claims in this problem have failed before; the repo's own ceiling results are rightly scoped to frozen functions.

## Strengths
- The repo is unusually candid about scope. It labels EXT461 as imported, states the size of the EXT46198 gain, and separates 'accepted', 'candidate' and 'method obstruction' consistently.
- Replaying the Kleddamag certificate and repairing the scanner interface (the unsafe --A default found in RR-087) was solid verification work that the Kleddamag release itself lacked.
- The n=17 tilt-profile exclusions at L ≤ V (k ≤ 2 closed; C13-T135; C14-SI20) have no public n=17 counterpart that I found. In kind they are what jlevy's n=11 program identifies as the missing 'far-region' ingredient.
- Team B independently found the second basin at 4.6776483, a sign that its construction search was competent.
- The literature review correctly identified the right external lineage (Levy, Guzhou, Mira, Kleddamag) and the relevant theory (de Laat–Vallentin hierarchy, Bennell–Song no-fit polygons, Dostert–de Laat–Moustrou exact rounding).

## Weaknesses
- The repo worked without literature access from 22 to 24 Sep and spent effort on weighted point bounds (WP147 = 4.59375) that were already 0.02 to 0.026 below public certificates.
- The literature review (24 Sep 01:22 CEST) missed Guzhou R042/R043, public on 23 Sep, so it wrongly named 461300/99853 as the strongest external bound. The repo then admitted 4.6198 on 25 Sep, below R042/R043/R050 and now R052.
- TRIANGLE-AREA was admitted as a new master theorem although MacIver's Center-Area Lemma, public with a Lean proof since August, implies it. The review also missed Burns's second basin, jlevy's cap analysis and the jlevy n=11 local-optimality program.
- The effort spent was out of proportion to the gain: EXT46198 took several full audits and sweeps for +8.9e-6 (0.016% of the gap).
- No scalar lower-bound progress of the repo's own reached the external frontier; the frontier-level bounds were all imported (EXT461) or trivially shifted.
- Several admitted 'new' mechanisms are rediscoveries: CLEARANCE-TRANSFER (Mira recentering), the ORIENTATION-PATH threshold (MacIver's H(t), elementary SAT), and Delaunay/area counting (MacIver's Nmax and convex-centre-count program).

## Claims needing check
- Guzhou R052: s(17) > 231001/50000 (full replay of all 15,721 rows; surplus is only 2e-12).
- Kleddamag's reported unpublished 4.62001.
- Whether MacIver's CAL paper or Lean development already contains the equality case (the repo's ALIGNMENT-RIGIDITY) or quantitative spread bounds (CLIPPED-ETA, ANGLE-COST).
- Scope and validity of MacIver's 'witness-measure barrier at 4.5'.
- That no external work proves n=17 tilt-count or profile theorems comparable to the repo's F15, H16W105, CM9, C13-T135 and C14-SI20. I found none, but the search was not exhaustive.
- The covering value (true counting ceiling) for 2-of-3 and 3-of-5 threshold relaxations at n=17; jlevy's 4.6710 is only a fixed-net cap.

# AREA: Method obstructions, ceilings and model witnesses: COREBAR-CEILING, JOINT-CEILING, CENTRE-STAR-CEILING, ATC-CROSS, CORE-BUDGET-SCOPE, PAIR-WITNESS, S1J-WIT78, CAP-LINEAR-OBSTRUCTION, EXT-462-FIXED-CHARGE-CEILING, WALL-SHADOW-462-CEILING, and the orientation-path ceiling attempt, plus their reports.

## Detailed summary
Scope and method. I read the claim entries in control/claims.json and the reports and TeX in research/master/{coreline-ceiling,joint-model,centre-stars,centre-stars-followup,orientation-path-ceiling,quartic-complexity}-20260924, {core-budget-admission,chord-admission,global-candidate-audit,global-geometry,wall-shadow-admission,alignment-admission,boundary-transfer-admission,progress-assessment}-20260925, watchdog-review-20260924-05/CROSS_COMPARISON.md, cross-admission-20260924, the archived PAIR-WITNESS audit and Team A's consumer-design-v2 (S1J-WIT78) on origin/codex/team-a. I ran my own exact-arithmetic (Fraction) checks on copies in scratch. Nothing in the repo was modified.

1. The core-bar family is one phenomenon, rediscovered four times. COREBAR-CEILING, JOINT-CEILING, CENTRE-STAR-CEILING and ATC-CROSS all use nonpacking configurations with exactly the E1V frames: 10 axis squares and 7 tilted squares (six at frame F, about 50.2 degrees, and one at frame H, about 36.6 degrees). The relaxation keeps each near-axis square only as a cross of two sigma-bars, sigma = 3937/4000, so each loses four corner squares of side 63/8000, about 0.0079. I replayed the COREBAR and JOINT checkers on scratch copies and both passed. My own overlap computation gives 10 overlapping pairs, all between a tilted and an axis square. The penetration depths are at most 0.0017, the overlap areas at most 3e-6, and the total overlap area is 1.7e-5 (COREBAR), 1.5e-5 (JOINT) and 1.1e-5 (CENTRE-STAR). All centres lie within 0.037 of E1V, most within 0.003. The discovery LP optimum is 4.673987 for both COREBAR and JOINT, so the 136 orientation-distance rows changed the LP optimum by zero. With incircle rows it is 4.674254. The corner deletion is therefore worth at least U - 4.674 ≈ 0.0015 near E1.

I computed E1V's contact inventory. Of its 10 axis–tilted contacts, 9 lie in the deleted corner regions: the full-square gap is about 1.8e-5 while both bar gaps are 4.7e-3 to 6.3e-3. The tenth (A16–T5) is an edge contact. So the ceilings follow in a few minutes from E1's contact list: E1's rigidity uses tilted-square edges pressed against corners of the axis wall squares. Any relaxation that loosens those corners cannot prove L >= U.

The results are valid, but they are not independent. Each new necessary condition (distance rows, then square-versus-incircle rows) left the corner information untouched, so a new LP from E1 produced essentially the same witness. The rows that actually reject the witnesses are the wall-adaptive core, NOTCH (a three-body condition where each pair is separately feasible) and SHARED-ANGLE. These use either corner geometry or multi-body angle coupling. ATC-CROSS (SAC17) sits at V > U, so it is not a ceiling for proving L >= U. It only says the model cannot perform a local residual exclusion at V; the repo states this correctly.

2. CORE-BUDGET-SCOPE is essentially a tautology. The phase and hybrid line budgets are consequences of the core-bar model: owner bars of length 1, other near-axis H-bars of chord sigma >= the band bound, and exact tilted chords, all pairwise disjoint. A witness of the model therefore satisfies them automatically; the proof's own lemma is called 'an inherited consequence'. The one informative part, that full chord sums reject the witness at x=1, just restates that the corner strips overlap. It still received a complete non-author Q(sqrt 2) audit and master admission.

3. The charging ceilings are trivial and apply only to frozen weights. EXT-462 uses the imported Kleddamag weight/triple function, translated to a container of side A*4.62. One axis parent that is flush in the corner, at (4.113894, 0.499266), has charge 589,901,223. The threshold needed is M/17 ≈ 999,907,492, so the parent has 59% of it. This is a statement about one fixed weight function, whose inherited 'minimum' field was already false. It is not a method ceiling. WALL-SHADOW-462 adds almost nothing: since P is flush against the bottom and right walls, E \ P is a sliver about 5e-5 wide and 1e-6 high, so shadows cannot add charge. The underlying WALL-SHADOW chord lemma, with horizontal loss at most h/(A-h) times the height increment, is a pleasant reusable lemma. The relevant computation, a method-level ceiling for site plus two-of-three charging with optimized weights (via LP duality or fractional packing), was never done. A Team B pure point-weight ceiling at 4.65625 exists but is unreviewed.

4. CAP-LINEAR-OBSTRUCTION is the most substantive result in this area. Status: master-proof-audit-pending. It gives an explicit rational three-square family whose parallel-cap compensation deficit is (1-x_t)(x_t-3/4), and deficit divided by orientation spread tends to 1/32. I verified exact SAT contact (gaps exactly 0), the long edge |pr|^2 > 2, and the ratio: 0.0212, 0.0300 and 0.0311 at t = 1/10, 1/100 and 1/1000. So area-accounting proofs must pay linear-in-spread angular costs.

5. The ORIENTATION-PATH ceiling: the repo's gate reported an inconclusive null (four SLSQP starts, 0.12 s) and explicitly banned external circle-packing data. With a common frame the pair-distance condition reduces to centre distance >= 1, so the model is just 17-point spreading. The known optimum m_17 ≈ 0.306154 (Nurmela–Östergård) needs side 3.2663 < 3.27. I built exact rational witnesses in scratch:
- wit_467.json: L = 467/100, frame (3/5,4/5).
- wit_449.json: L = 449/100, frame (63/65,16/65), width 79/65, tilt 14.25 degrees.

Both satisfy containment, all squared distances >= 1, and the rank screen 2+3/w <= L; the 4.49 witness also passes CM9 and the H16 width screens. The continuous optimum is about 4.4773. So orientation-distance, wall, path and rank information together cannot prove even the accepted 4.6198. The repo's 'JOINT-CEILING already obstructs distance-only scaling' greatly understates this.

6. PAIR-WITNESS (legacy) refutes a phase-order shortcut in the fifteen-core class, which F15 has since closed, so it is obsolete. S1J-WIT78 is a local model point inside a C14 si12 residual box. It is only reported (candidate-master-integration-pending) and matters only for one sub-box of the k=3 program.

Gap accounting: none of these results moves any bound. The gap U - 4.6198 ≈ 0.05573 is unchanged by this area. Across the whole project, the only unrestricted lower-bound gain over the imported EXT461 is 8.9e-6, about 0.016% of the gap. 12 of the 74 registry claims are obstructions or witnesses.

## Results
- **COREBAR-CEILING** [method-limit] Exact rational nonpacking at L=2337/500=4.674<U satisfies 320 owned sigma-bar vs full-square separations, containment, all tilted–tilted pairs, 45 S1, 70 S2 and the width/rank screens; 10 full-square pairs overlap.
  - validity: Valid. Replayed coreline-ceiling-20260924/check.py on a scratch copy: PASS. My independent SAT/clipping code: overlaps only at axis-square corners, depth <=0.0017, area <=3e-6 (total 1.7e-5). Frames are identical to E1V; centres within 0.037 of E1V.
  - novelty: Standard sensitivity fact (dropping active constraints of the optimum breaks tightness); new only as an explicit certificate.
  - importance: Moderate as a principle: uniform near-axis cores (tilt <=1/64) cannot give an exact proof in the E1 class. Predictable directly from E1's contacts, 9 of 10 axis–tilted contacts being at axis-square corners. Says nothing against using the model to raise the lower bound below 4.674.
- **JOINT-CEILING** [method-limit] A different 4.674 witness also satisfies all 136 orientation-distance inequalities r >= (1+cos d+sin d)/2.
  - validity: Valid; replayed joint-model check.py in a scratch layout: PASS (minimum squared margin 84250113569/15625000000000000). The LP optimum is unchanged from COREBAR (4.673987), so the distance rows add zero near E1.
  - novelty: Incremental repeat of COREBAR.
  - importance: Low incremental value: the same corner phenomenon. A much stronger ceiling for the distance part exists (see OWN-DIST-CEILING).
- **CENTRE-STAR-CEILING** [method-limit] A witness at L=46743/10000 additionally satisfies all 272 directed square-vs-incircle conditions; it is excluded by the three-body NOTCH although every pair is separately feasible.
  - validity: Overlap check reproduced by my code (10 corner overlaps, total area 1.1e-5). Plausible; NOTCH exclusion not re-derived by me.
  - novelty: The incircle relaxation is weak by construction, since incircle ⊂ sigma-cross.
  - importance: Its one genuine lesson: pairwise feasibility, even with free angles, is insufficient; a common orientation against several obstacles (multi-body coupling) is required.
- **ATC-CROSS** [method-limit] SAC17 pose neighbourhood at V=4.6756 satisfies all exact chord constraints on all core-intersecting lines with zero slopes, yet no packing exists there (SHARED-ANGLE).
  - validity: Valid in scope (320 bar margins, minimum 299/20000000).
  - novelty: Low.
  - importance: At V>U, so not a ceiling for proving L>=U; only a local residual-exclusion limit. The same corner phenomenon.
- **CORE-BUDGET-SCOPE** [method-limit] The COREBAR witness satisfies all generic-phase owner-count budgets and hybrid all-line budgets (slack >1/100); full 17-chord sums exceed L0+1/125.
  - validity: True but tautological. The budgets are logical consequences of the core-bar model (owner bars of length 1, other near-axis H-bars of chord sigma >= band bound, disjoint exact tilted chords), so any model witness satisfies them. The Q(sqrt 2) event-envelope certificate is unnecessary.
  - novelty: None beyond COREBAR.
  - importance: Only as a one-line remark: 1D chord budgets that count near-axis squares only through their sigma-strips inherit the corner loss. The escape (full chords) is the corner information again.
- **EXT-462-FIXED-CHARGE-CEILING** [method-limit] For the frozen imported site/triple weights translated to side A*4.62, a corner-flush axis parent has charge 589,901,223 < M/17 ≈ 999,907,492, so no contained-core refinement can certify 4.62 with these weights.
  - validity: Valid (monotonicity of nonnegative charge). Near-trivial.
  - novelty: Routine.
  - importance: Very low. It concerns one fixed, externally found weight function whose stored minimum field was already false. It does not cap weighted charging with re-optimized weights; the relevant LP-dual/fractional-packing ceiling was never computed.
- **WALL-SHADOW-462-CEILING** [method-limit] Every wall-shadow augmentation of that parent lies in E=[l,L]x[0,t] with C(E)=C(P).
  - validity: Valid, and trivially so: the parent is flush against the bottom and right walls, so E\P is a sliver about 5e-5 by 1e-6. Admitted after two full non-author analytic lenses.
  - novelty: Lemma: modest new; ceiling: trivial.
  - importance: Negligible. The companion WALL-SHADOW lemma (low-chord loss <= h/(A-h) per height increment, disjoint D4-equivariant shadows) is a mildly useful tool for parents near but not touching walls.
- **CAP-LINEAR-OBSTRUCTION** [method-limit] Explicit rational three-square family (axis square at 0, squares at (x_t,-3/4) and (-3/4,x_t) with frames -/+2atan t) forms a deficient cap with 1/2-Delta-A_o=(1-x_t)(x_t-3/4)>0; deficit/spread -> 1/32.
  - validity: Verified exactly by me at t=1/10,1/100,1/1000: SAT gaps exactly 0 (contacts), |op|^2<2, |pr|^2>2, ratio 0.0212/0.0300/0.0311 -> 0.03125.
  - novelty: New within this in-house framework; small.
  - importance: Genuinely informative for the Delaunay/centre-triangle area route: angular costs enter linearly, so no O(eps^2) error repair works; any accounting must carry linear spread terms with coefficient >= 1/32.
- **S1J-WIT78** [method-limit] Exact model point in C14 si12 box I7xI8 (14 tokens + 2 tilted) satisfying typing, containment, T-T separation and all S1J joint token-distance rows for L in [4.675,V], violating XR.
  - validity: Plausible, not re-verified by me; evidence only a Team A script (teams/team-a/runs/20260924-18/consumer-design-v2/s1j_wit.py on origin/codex/team-a) plus the master report review.
  - novelty: Local.
  - importance: Very narrow: one sub-box of the k=3 case analysis. The 'below U' aspect is incidental, since the class must be excluded at V anyway.
- **PAIR-WITNESS** [method-limit] Pinned geometry plus phase order admits exact distinct-column pair witnesses (legacy), which fail joint chord budgets.
  - validity: Plausible (exact archive certificate).
  - novelty: Refutes an internal conjecture only.
  - importance: Obsolete: its class (at most 2 tilted) is closed by F15.
- **OWN-DIST-CEILING** [method-limit] My computation: with a common frame, the orientation-distance inequalities reduce to centre distance >=1. Using 17-point spreading (m_17 ≈ 0.306154), exact rational witnesses satisfy containment, all 136 distance rows, all path/lens consequences, FC1/ORIENTATION-PATH rank (2+3/w) and CM9/H16 width screens at L=467/100 (frame 3/5,4/5) and at L=449/100 (frame 63/65,16/65). The continuous optimum is ≈4.4773.
  - validity: Exact Fraction checks of containment, squared distances (margins 2.7e-6 and 1.3e-4) and rank. Data in scratchpad/ceilings/wit_467.json and wit_449.json.
  - novelty: Direct application of the classical circle-packing value; not in the repo.
  - importance: High as a stop sign. Distance/orientation-graph information plus width-rank is weaker than the already proved 4.6198; the repo's orientation-path-ceiling gate reported a false 'inconclusive'.
- **OWN-E1-CONTACTS** [structural-lemma] E1V contact census (gap < 2e-5): 10 axis–tilted contacts, of which 9 are vertex-in-corner contacts (full gap about 1.8e-5, bar gaps 4.7e-3 to 6.3e-3) and 1 is an edge contact (A16–T5); 6 tilted–tilted contacts; 6 axis–axis contacts (corner triples 2-6-9, 11-12-16); 15 wall contacts. Squares 4 and 13 have only 2 contacts each.
  - validity: Computed on the rational scaled approximant E1V (research/master/open-search-20260923/control_packing_at_V.json), not on exact E1.
  - novelty: Elementary; not explicitly in the repo.
  - importance: Explains all core-bar ceilings at once and identifies the constraints any local-optimality (stress/KKT) certificate at E1 must contain exactly. Squares 4 and 13 may be loose, which matters for strictness and uniqueness.

## Strengths
- All witnesses are exact rational certificates with standalone, stdlib-only checkers; I reproduced COREBAR and JOINT PASS on scratch copies and confirmed the overlaps independently.
- Scope discipline is good: each ceiling states which stronger models it does NOT cap (all-chord, full-corner, notch, joint+adaptive), and ATC-CROSS is correctly labelled as V>U information separation, not a below-U ceiling.
- The ceilings correctly steered effort toward the mechanisms that actually reject the witnesses: WALL-ADAPTIVE-CORE (square within H of a wall contains an axis square of side 1/(2H)), NOTCH (three-body, all-angle), SHARED-ANGLE (common near-angle assignment).
- Discovery (LP) is cleanly separated from proof, with predeclared one-shot gates, avoiding numerical campaigns.
- CAP-LINEAR-OBSTRUCTION is a sharp, correct and useful negative result for the area-accounting route (linear 1/32 cost).
- The WALL-SHADOW low-chord lemma and the rank theorem's 'concentric axis square of side 1/w' idea are clean reusable tools.

## Weaknesses
- COREBAR, JOINT, CENTRE-STAR, CORE-BUDGET-SCOPE and ATC-CROSS are one phenomenon, the deleted 63/8000-corners of the E1 wall squares, admitted as five claims with separate non-author audits. A one-time inspection of E1's contact inventory (9 of 10 axis–tilted contacts are corner contacts) predicts all of them.
- Whack-a-mole pattern: each new necessary condition that does not touch corners was followed by a new LP from E1 and a new 'ceiling' at the same L. The LP optimum did not move with the 136 distance rows (4.673987 both times).
- All ceilings are local near E1 (same frames, centres within 0.037). None computes the global minimum of a relaxation, so none says whether these models could raise the lower bound from 4.62 to, say, 4.67, which is the actually relevant question for progress.
- Ceilings at 4.674 were used as reasons to stop developing models, conflating 'cannot prove L=U exactly' with 'useless for bounds'. The standard two-phase architecture (global relaxed exclusion outside a neighbourhood of the optimum, then exact local analysis) is never articulated.
- CORE-BUDGET-SCOPE is tautological (model consequences hold at model witnesses) yet received a complete Q(sqrt 2) audit and admission; WALL-SHADOW-462-CEILING is near-trivial (flush parent) yet received two audit lenses.
- The charging ceilings concern one frozen, imported weight function, and the relevant method-level ceiling (LP dual / fractional packing for site+triple charging) was never computed.
- The orientation-path ceiling gate banned external circle-packing data and reported a false 'inconclusive'. The model is capped at about 4.48, below the proved 4.6198.
- PAIR-WITNESS is obsolete (F15 closes its class); S1J-WIT78 is a sub-box artefact still not master-integrated.
- Zero contribution from this area to any bound; the registry is inflated with 12 of 74 claims being obstructions or witnesses.

## Claims needing check
- My distance-model witnesses (scratchpad/ceilings/wit_467.json, wit_449.json): recheck that they satisfy every ORIENTATION-PATH consequence (path, lens, rank with k=5) and the CM9/H16-R3/H16W105/FC1-RANK screens exactly, and that m_17 = 0.306153985 is the proven 17-point spreading optimum (Nurmela–Östergård).
- E1 contact census: redo on the exact algebraic E1 at U (not the scaled rational E1V) to confirm the 9 corner contacts, the edge contact A16–T5 and whether squares 4 and 13 are loose or rattlers.
- Whether the NOTCH exclusion of the CENTRE-STAR witness (integer comparison 159^2+121^2=39922<40000) is correct; not re-derived here.
- S1J-WIT78: exactness and the typing premises of the witness in teams/team-a/runs/20260924-18/consumer-design-v2/s1j_wit.py; not master-integrated.
- Whether the core-bar/budget relaxations have a global minimum far below 4.674 (non-local witnesses); unknown and never computed.
- The unreviewed Team B pure point-weight ceiling 4.65625 (research/master/state-review-20260923/inputs/b/FAMILIES.md): if valid, weighted-point methods cannot reach U.

# AREA: Research process and methodology critique: master/two-team architecture, governance (control/, prompts/, templates/, dispatch queues, receipts, watchdog, result reviews), strategy documents (decision-plan-20260924, proof-strategy-20260924, progress-assessment-20260925), git history on main and team branches (22–25 Sep 2026)

## Detailed summary
Scope and method. I read the governance layer (AGENTS.md, control/PROTOCOL.md, WATCHDOG.md, RESULT_REVIEW.md, RESEARCH_PROGRAM.md, SOURCE_POLICY.md, dispatch/*.json, both spawner prompts, templates), the strategy reports, the literature review, the global-geometry, collective-charge and state-review reports, and the claim and review registries. I analysed git history on main and on origin/codex/team-a and team-b. I classified every tracked file by name/extension with a script, which is a heuristic. I ran three small computations of my own: gap arithmetic, a Delaunay analysis of E1's centres, and a numerical stress test of TRIANGLE-AREA. Scratch scripts are in /private/tmp/claude-501/-Users-lucas-Documents-famora-QPR/2738d2bd-fe5d-4145-8fbd-47cb8c86561e/scratchpad/process/.

Timeline and scale. Main has 102 commits over about 58.6 h (22 Sep 20:52 to 25 Sep 07:30). Team A has 150 commits not on main and Team B 196. The archive shows an earlier "clean-room" phase from 20 Sep with web search forbidden. The no-web rule lasted until the literature review at 24 Sep 01:22 (ed0775d). Before that, Team B produced WP147 = 147/32 = 4.59375. That bound was already weaker than the public Kleddamag certificate 461300/99853 ≈ 4.619791, which jlevy/squares had already reviewed on 21 Sep. After the rule was lifted, the external bound was audited and admitted as EXT461 (24 Sep 12:53). The project's own global-bound increment is EXT46198 = 23099/5000. It keeps the same external weights and triples, re-centres the site pattern in a slightly larger container and re-sweeps all 7853 rows. The gain is 4447/499265000 ≈ 8.9e-6. That is 0.016% of the gap U − 461300/99853 ≈ 0.055739 that existed publicly when the project started. Measured from the repo baseline 73/16 (gap 0.11303), 50.7% of the gap was closed: 27.6% by WP147, which was superseded on arrival; 23.0% by the imported EXT461; and 0.016% by EXT46198. The upper bound did not change. About 20 CPU-h of construction search across nine formulations, with 49 exact exports, found nothing below U. By 25 Sep the construction track sat behind STOP gates ("No mesh or construction solver call"), which contradicts RESEARCH_PROGRAM.md's rule that it "cannot be indefinitely deferred".

Claim ledger. control/claims.json has 74 claims:
- 48 accepted-master-audited.
- 9 inherited (from before the project).
- 15 pending in four different pending states.
- 2 unresolved: G and OPT.

My classification of the 48 accepted claims:
- 3 unrestricted scalar bounds: WP147, EXT461 (imported), EXT46198 (tiny extension of the import).
- 5 global necessary conditions at L ≤ V = 4.6756: CM9, F15, H16-R3, H16W105, FC1-RANK. These are genuine and useful: every packing at L ≤ V has at least three widths > 21/20, a largest tilt > 9°, and a second-largest tilt > 5.79°.
- 7 restricted class exclusions, all with k ≤ 4 (k = number of tilts > 1/64 rad): C14-FOUND, C14-O20-POINT, C14-SI20-FULL, ATCBOX77, C13-T135, C13-PIN17, S1J-78.
- 24 general lemmas: ATC, NOTCH, MULTI-NOTCH, fences, ORIENTATION-PATH, ROTATION-ARC, TRIANGLE-AREA, BOUNDARY-TRANSFER, ALIGNMENT-RIGIDITY, and others.
- 9 "ceilings" about non-packing relaxation witnesses.

The master's own 108 result reviews in RESULT_REVIEWS.json break down as 1 global_bound, 8 partial_theorem, 35 proof_ingredient, 15 method_obstruction, 27 verification, 16 no_demonstrated_gain and 6 infrastructure.

Coverage. k ≤ 2 is closed at L ≤ V. In k = 3 (C14), only one orbit, some point instances and one box are closed; si4, si12 and si138 remain open after three days. In k = 4, only the part with all four tilts ≤ 13.5° is closed. Nothing is closed for k ≥ 5. E1 is k = 7: six tilts at 39.805°, one at 36.624°, ten at 0° (my computation from archive/legacy_workspace/candidate_data.json). The heavy certified class work therefore sits far from the only known near-optimal structure.

Process overhead. Queue revisions reached A44 and B35 in about 59 h, one every 1.3–1.7 h. There were 44 tasks with 179 task revisions in total; SI4 task A-007 alone had 18. Of the 78 main commits since the watchdog started (24 Sep 16:00), 33 are pure dispatch, publish or record commits, so a main commit landed about every 12 minutes. Of the 102 main commits overall, 47 are dispatch/publish/record; 91 of Team A's 150 and 74 of Team B's 196 commit subjects mention receipts, intake, handoff, briefs or launches.

Text volume. Among human-readable md/tex on main (excluding archive), 33% by bytes is proof text, 47% report/audit prose and 20% governance/process. On Team A's branch proof text is 15.5%, report/audit prose 68% and process 16%. Master-side governance and report prose totals about 107k words, against about 102k words of LaTeX.

Role drift. Team A became essentially an audit service: about 24 of its 29 tasks were audits, mostly of master-authored proofs. From 24 Sep evening on, the master authored most new mathematics and also admitted it, with independence resting on same-model auditors.

Compute and effort limits:
- Late tasks were capped at 45 elapsed min / 3 CPU-min / 2 processes (earlier caps: 40/3, 30/2, 20/2, 60/10).
- The largest single verified run was 73 CPU-min.
- Non-author audits of multi-page analytic proofs took under 5 to 15 minutes: A-025, A-026 about 7.5 min, A-028 about 14 min, A-029 about 15 min for three proofs.
- The real binding constraint was LLM usage limits, with at least five usage-limit stops across the teams. Governance text consumed the same scarce resource as the mathematics.

Did the governance help? Partly. It caught real defects:
- the WP-2 resume bug;
- an unsafe scanner default in the 4.6198 run;
- the refuted NX converse;
- a false CM9X scope sentence;
- a false three-line example;
- a rounding error in H16W (2.9416 → 2.9415).

The self-assessments (proof-strategy-20260924, progress-assessment-20260925, the global-geometry REPORT) are unusually candid. They attribute EXT461 externally, call the 4.6198 gain "small", refuse completion percentages, and state that no path to OPT exists. I found no significant overclaiming in those texts. Residual issues are presentation-level: README headlines put the bold "accepted 4.6198" first; "accepted" counts include ceilings on non-packings; and some documentation is stale (verification/README.md still gives 461300/99853 as the current bound, and manuscript/README.md points to an old draft).

Main methodological failures:
(1) The no-web clean-room phase caused about 3.5 days of rediscovery.
(2) Early direction was driven by what the machinery could certify: near-axis token/hole interval enumeration for k = 3/4, which cannot touch E1.
(3) The strategy is a proliferation of local lemmas, each tested against one witness and stopped. There is no integrating architecture for k ≥ 5, which the decision plan itself concedes.
(4) Policy rules ("no automatic target ladder", "one bounded pilot per mechanism", minute-level CPU caps) blocked the one obvious quantitative route. Nobody re-optimised the Kleddamag-type weights and threshold constraints by LP or column generation at targets above 4.62. APPROACHES.md itself says new weights are outside the frozen-function obstruction.
(5) E1's local optimality was never carried to accepted status. The pre-project local certificate (archive reviews/master_20260922) "lacks its written final closure chain".
(6) There is no consolidated manuscript.

The most promising late development is the master's global centre-triangulation family: TRIANGLE-AREA, BOUNDARY-TRANSFER, ALIGNMENT-RIGIDITY, CLIPPED-ETA. My E1 computation gives a hull of centres equal to the full centre square (area 13.5095), b = 10, 22 Delaunay triangles, and n − b/2 − 1 = 11. The required excess is therefore exactly 2.5095 at E1, about 0.114 per triangle. The proved constants (q − 1/2 > 1/52 at spread ≥ π/8; ε/164) are far too weak for that.

## Results
- **PROC-GAP-LEDGER** [global-bound] Attribution of lower-bound progress. Public state of the art at project start was 461300/99853 ≈ 4.6197911 (Kleddamag, reviewed by jlevy/squares on 21 Sep 2026). The repo baseline was 73/16. Own WP147 = 4.59375 was superseded on arrival. Imported EXT461 was admitted 24 Sep. Own EXT46198 = 23099/5000 adds 4447/499265000 ≈ 8.907e-6, i.e. 0.016% of the public gap 0.055739 (my exact Fraction computation).
  - validity: The arithmetic is mine and exact. EXT46198's validity rests on a re-centred re-sweep of the external certificate: a primary run plus an independent kernel replay with 0 row mismatches, minimum 1000020517, surplus 1921433. I did not re-run it.
  - novelty: Method and weights are external (Joshua Levy / Guzhou / Mira / Kleddamag). The only own element is the enlarged-domain certificate.
  - importance: Low. The weighting family's frozen function is proved saturated at about 4.62 (EXT-462-FIXED-CHARGE-CEILING). A new weight optimisation, not recentring, is needed to go further.
- **PROC-CLAIM-CLASSIFICATION** [other] The 48 accepted claims split as follows: 3 unrestricted scalar bounds (1 own and superseded, 1 imported, 1 tiny extension); 5 global necessary conditions at L ≤ V (CM9, F15, H16-R3, H16W105, FC1-RANK); 7 restricted class exclusions, all in k ≤ 4; 24 general lemmas; 9 model ceilings about non-packing witnesses. The 108 master result reviews contain 1 global_bound and 8 partial_theorem.
  - validity: My own classification from claims.json statements and domains; boundaries between lemma and exclusion are somewhat subjective. The review-category tallies are read directly from RESULT_REVIEWS.json.
  - novelty: n/a (meta-result)
  - importance: Shows the accepted mass is mostly local ingredients and negative results. The only complete class closures are k ≤ 2 at L ≤ V and narrow slices of k = 3 and 4.
- **PROC-COVERAGE-MAP** [partial-class-exclusion] Accepted coverage at L ≤ V = 11689/2500. k ≤ 2 is fully excluded (H16W105/F15). In k = 3 (C14), only the si20 orbit, point instances and the ATCBOX77 box are closed; si4 is conditional and si12/si138 are open. In k = 4, only C13-T135 (all four tilts ≤ 13.5°) is closed. Nothing is closed for k ≥ 5. E1 is k = 7 (tilts 39.805°×6, 36.624°, 0°×10).
  - validity: Consistent with the repo's own proof-strategy and progress-assessment reports. E1 tilts are my computation from archive/legacy_workspace/candidate_data.json.
  - novelty: The k ≤ 4 restricted exclusions appear new; no prior literature treats s_17 structure. They were produced with machinery designed for near-grid configurations.
  - importance: The certified class work sits far from the only known near-optimal structure. The hard core (k = 5..10, large tilts) is untouched.
- **PROC-GLOBAL-NECESSARY** [structural-lemma] Global structural facts at L ≤ V = 4.6756: at least three squares have width > 21/20 (third tilt > 2.9415°); at least two have tilt > 5.79°; some tilt exceeds 9°; and L ≥ 2 + 1/w(1) + 1/w(2) + 1/w(3) for any N ≥ 17. The last gives L ≥ 5 in the axis-parallel case.
  - validity: Plausible. These were master-accepted after cross-team audits and exact replays. I checked FC1-RANK against the axis-parallel case (gives 5) and against E1 (requires top-3 widths ≥ about 1.12); both are consistent.
  - novelty: Likely new for n = 17. FC1 generalises the classical axis-parallel counting argument.
  - importance: Moderate. These are the only accepted universal statements beyond the scalar bound. H16W105's incircle idea (15 narrow squares plus 1 arbitrary square leave no free radius-1/2 disk) is a reusable exclusion mechanism.
- **PROC-RELAXATION-CEILINGS** [method-limit] Exact non-packing witnesses at L = 2337/500 = 4.674 and 46743/10000 = 4.6743, both < U = 4.67553, satisfy every core-bar, S1/S2, rank, 136 orientation-distance and 272 incircle constraint, and the hybrid chord budgets. So these relaxations cannot prove U; each needs full-square information near specific phantom configurations.
  - validity: Exact rational witnesses, accepted after non-author audit. I did not recheck them.
  - novelty: New to this project.
  - importance: High as a negative guide: any proof must use full square geometry and shared orientation near E1-like phantoms. Positively, the ceilings sit only 0.0015 below U, so these relaxations are nearly tight in their classes. The project read them only as stop signals, which I consider an under-used insight.
- **PROC-WEIGHT-CEILING** [method-limit] The frozen external site/triple weight function cannot certify 4.62. An axis-parallel parent square contained in the container has charge 589,901,223, and the counting deficit is M − 17·C(P) = 6,970,106,565 > 0. The wall-shadow augmentation also fails uniformly for that frozen function.
  - validity: The repo reports an exact membership enumeration by two checkers; accepted. I did not recheck it.
  - novelty: New.
  - importance: It limits only the frozen weights. Re-optimising sites, weights and k-of-m threshold constraints via LP/column generation was never attempted. That is the most direct untested route to a better universal bound, and its LP dual would give the true method ceiling.
- **PROC-DELAUNAY-ROUTE** [structural-lemma] TRIANGLE-AREA states that three interior-disjoint unit squares with all centre distances ≤ √2 have centre-triangle area ≥ 1/2, with equality iff they share a frame at (0,0),(1,0),(u,1). BOUNDARY-TRANSFER gives area(K) = n − b/2 − 1 + E + I + B. My E1 computation: hull = full centre square, area (U−1)² = 13.5095; b = 10; 22 triangles; one triangle of area 0.273; 3 interior and 5 boundary edges > √2; required total excess exactly 2.5095 (about 0.114 per triangle). Proved per-triangle excess constants are 1/52 (spread ≥ π/8) and ε/164.
  - validity: TRIANGLE-AREA is master-accepted. My pure-Python random-restart hill-climb over 300 starts found a minimum feasible area of 0.50018 at a common orientation, consistent with the lemma and with ALIGNMENT-RIGIDITY. The Euler-count consequence n ≤ (L−1)² + b/2 + 1 is correct but gives zero gain as stated. The repo says so too.
  - novelty: Novelty is unknown. Area/Euler (Oler/Groemer-type) counting and Delaunay scoring are classical; the square-specific sharp constant 1/2 with its equality classification may be new.
  - importance: The only genuinely global and E1-compatible architecture in the repo, in the style of Hales-type local scoring plus an Euler/area identity. It needs sharp local inequalities that are tight on E1's 22 triangles and boundary edges. Current constants fall short by roughly an order of magnitude.
- **PROC-E1-LOCAL** [other] E1's local optimality (strict local minimality or rigidity certificate) is not an accepted result. The pre-project local certificate (132 certificates, radius η = 6e-6, archive reviews/master_20260922/ASSESSMENT.md) was later flagged as lacking its written final closure chain and was deprioritised.
  - validity: This is a status observation from STATUS.md item 10 and the archive, not a mathematical claim.
  - novelty: n/a
  - importance: A cheap and informative missing piece. Any sharp global inequality must be tight exactly on E1's active contacts, so a stress certificate would show which local inequalities must be sharp.
- **PROC-OVERHEAD** [infrastructure] Measured process footprint:
- Commit cadence: 102 main commits in 58.6 h, 47 of them dispatch/publish/record. Since the watchdog started, 78 commits in about 15.5 h, one every ~12 min.
- Dispatch churn: queue revisions A44 and B35; 44 tasks with 179 revisions in total.
- Team roles: about 24 of 29 Team A tasks were audits.
- Text split on main md/tex: governance/process 20%, report/audit prose 47%, proof text 33%. Team A's branch: proof text 15.5%.
- Limits: CPU caps of 3 CPU-min per task late on; at least five LLM usage-limit stops.
  - validity: Counts come from git log, dispatch JSON and a heuristic filename classifier I wrote. Byte shares for all files are dominated by certificate data (80–90%), so I report text-only shares.
  - novelty: n/a
  - importance: Shows that the binding resource (LLM usage) was heavily spent on coordination, and that compute was too constrained for computer-assisted exploration.

## Strengths
- Exceptional epistemic hygiene. Relaxation witnesses are never confused with packings, failed searches are never counted as exclusions, and validity is kept separate from relevance. Restricted results carry explicit quantifiers, closed/open boundary conventions and complements.
- The self-assessments are honest. EXT461 is attributed externally, the 4.6198 gain is called 'small', completion percentages are refused, and 'no demonstrated complete path' is stated plainly (progress-assessment-20260925, proof-strategy-20260924).
- Adversarial audits caught real defects: the WP-2 resume bug, an unsafe --A scanner default, a refuted NX converse, a false CM9X scope sentence, a false three-line example in A-021, and the H16W rounding 2.9416→2.9415.
- Exact rational certificates and exact comparison against the algebraic U, not a decimal. Pinned immutable commits and hashes make results reproducible.
- Negative results (model ceilings, frozen-weight ceiling, C5 counterexample, residual-connectivity counterexample) are recorded precisely. They save a future researcher from repeating dead ends.
- From 24 Sep afternoon the master explicitly re-oriented toward mechanisms for the k≥5 region containing E1, with an experiment gate against uninformative compute. The late centre-triangulation family is the most globally meaningful idea in the repo.

## Weaknesses
- Almost no net global progress beyond public literature. The own universal-bound gain is 8.9e-6, about 0.016% of the gap. The upper bound is unchanged.
- The clean-room/no-web rule (20 Sep to 24 Sep 01:22) led to re-deriving a weaker bound (147/32) while a stronger public certificate (461300/99853, reviewed 21 Sep) existed. Classic sources were only read on day 3: Stromquist s(10), Nagamochi, Bentz, Friedman's survey.
- Early direction was machinery-driven. Near-axis token/hole interval enumeration handles k=3,4, where certification is easy but E1 (k=7) does not live. Even k=3 (C14) was not closed after three days.
- There is no coherent closing architecture. The repo holds 24 accepted local lemmas, each tested against one witness and then stopped. Neither completion architecture in decision-plan PLAN.md has a concrete plan for k≥5.
- The obvious quantitative route was never pursued: re-optimising site/threshold weights via LP or column generation at targets above 4.62, and computing the method's dual ceiling. Policy rules ('no automatic target ladder', one pilot per mechanism, 3-CPU-min caps) effectively blocked it.
- Compute starvation. The late caps (45 min / 3 CPU-min / 2 processes) rule out any serious computer-assisted proof or construction search. The construction track was STOP-gated despite RESEARCH_PROGRAM.md forbidding indefinite deferral.
- Governance overhead was very high:
- Queue revisions A44/B35 in about 59 h; 179 task revisions.
- About half of main's commits are dispatch/record.
- Report/audit prose outweighs proof text on main (47% vs 33% of md/tex) and far outweighs it on Team A's branch (68% vs 15.5%).
- Each checkpoint repeats boilerplate ('unchanged' appears 213 times in control and report prose).
- LLM usage was the binding limit (at least five usage-limit stops), so this overhead competed directly with mathematics.
- Role drift. Team A became mainly the master's audit service, and the master became both main author and acceptor. Independence rests on same-model agents doing audits of 5–15 minutes.
- E1's local optimality was never finished. There is no consolidated manuscript (manuscript/README.md is 54 words and stale), and results are scattered across about 70 research/master folders.
- Documentation drift despite the heavy process. verification/README.md still says the current strict lower bound is 461300/99853, and manuscript/README.md points to an outdated draft.

## Claims needing check
- EXT46198: that the enlarged-domain re-sweep (154 changed row minima; minimum 1000020517; surplus 1921433) is a valid continuum certificate, including the closed-boundary and D4 arguments. It relies on external weights whose interpretation both kernels share.
- H16W105 and C13-T135: heavy computer-assisted interval certificates (113,923 leaves; eight-root closure) and their packing-to-certificate implications.
- EXT-462-FIXED-CHARGE-CEILING and WALL-SHADOW-462-CEILING: the exact parent charge 589,901,223 < M/17.
- COREBAR/JOINT/CENTRE-STAR ceiling witnesses at 4.674/4.6743: that they satisfy exactly the stated model rows.
- BOUNDARY-TRANSFER identity, especially the sign conventions of the boundary term B and the treatment of collinear hull centres. Also ALIGNMENT-RIGIDITY's equality classification.
- The author-only master proofs Z-STRIP-CAPACITY, ANGLE-COST, PARALLEL-CAP and CAP-LINEAR-OBSTRUCTION, which are not yet audited.
- Novelty of TRIANGLE-AREA, ORIENTATION-PATH (SAT distance bound), ROTATION-ARC and NOTCH relative to classical packing/no-fit-polygon literature and Stromquist's s(10) methods.
- The C14 round-2 counts (19/21 constant, 188/190 moving) and si4 closure, which are not master-admitted.
- Whether E1's pre-project local-optimality certificate (archive reviews/master_20260922) can be completed. It was dropped from the ledger.

# AREA: The newest "global geometry" route (24–25 Sep 2026): TRIANGLE-AREA, the clipped-cotangent Delaunay identity (BOUNDARY-TRANSFER) with wall-frame and BOUNDARY-APEX accounting, ALIGNMENT-RIGIDITY, CLIPPED-ETA, ANGLE-COST, effective quadratic rigidity, PARALLEL-CAP, CAP-LINEAR-OBSTRUCTION, RESIDUAL-Z-CUT, Z-STRIP-CAPACITY, SHORT-NEIGHBOUR, SHORT-C5, SPATIAL-ELIM and WALL-SHADOW

## Detailed summary
How I checked this. I read research/master/{triangle-ports,delaunay-transfer,boundary-transfer-admission,alignment-admission,quantitative-rigidity,global-geometry,short-neighbour(-v2),spatial-structure}-2026092x, the TeX proofs (TRIANGLE_PORTS.tex, BOUNDARY_TRANSFER.tex, NEW_GEOMETRY_SECTION.tex, QUADRATIC_SECTION.tex, SHORT_NEIGHBOURS.tex) and the claims.json records. I then ran my own stdlib-Python checks in the scratchpad.

The intended global argument. Every centre lies in C=[1/2,L-1/2]^2, a square of side L-1. Take a Delaunay triangulation of the centre set P, with K=conv P and b = all boundary centres, including collinear ones. Per triangle, set q(T)=(1/4)·Σ_e min(l_e^2,2)·cot(opposite angle). This is the cotangent area formula with squared edge lengths clipped at 2. The local lemmas give q(T)>=1/2: TRIANGLE-AREA covers all-short triangles and the metric clipping lemma covers triangles with an edge >= sqrt2. For Delaunay triangulations cot α + cot β >= 0, which is the classical nonnegativity of cotangent-Laplacian weights. Together these give the exact identity |K| = n - b/2 - 1 + E + I + B with E,I>=0 and a signed boundary term B. This is Pick's formula with an error term. Adding |C\K| gives (L-1)^2 = n-1-b/2 + X, where X = E+I+B+|C\K|. Written this way it is an identity, not an inequality. All the proof content lies in lower-bounding X.

Arithmetic with E=I=B=0 (my computation). The pure identity gives L >= 1+sqrt(16-b/2):
- b=5: 4.67423, only 0.0013 below U, but this is a coincidence;
- b=6: 4.6056;
- b=8: 4.4641;
- b=10: 4.3166;
- b=12: 4.1623;
- b=14: 4.0.

However, b<=5 is impossible at every L. The repo's own A027 correction shows that short-edge hulls with b=3,4,5 have area <=1,2,4, so the triangle-ports "conditional exclusion for b<=4" was vacuous. At L<=V, P(K)<=4(L-1)<15 gives b<=14. The only universal consequence is b<=floor(4(L-1)), which gives L >= 1+sqrt10 ≈ 4.162, and that only if B is controlled. An Oler-type version with P(K)/2 in place of b/2 gives exactly L^2>=17 (sqrt17=4.1231). Oler's disk inequality gives 3.956. The reason is that the "bulk" lemma (triangle area >= 1/2) is the local form of density <= 1, which is trivial for squares, and the Pick boundary term reproduces the trivial perimeter/area trade-off. Everything nontrivial must come from X.

Excess needed. To reach U, X >= b/2 - 2.4905: 0.51 at b=6, 1.51 at b=8, 2.51 at b=10, 3.51 at b=12, 4.51 at b=14. Merely to match the already accepted 4.6198, X >= b/2 - 2.897, which is 2.10 at b=10.

E1 decomposition (my computation from candidate_data.json). b=10 and K=C, because all four corners are occupied, so |C\K|=0. There are 22 Delaunay faces, and the identity reproduces |K|=13.50952 to 1e-15. The terms are E=6.271, I=0.391, B=-4.152, with E+I+B=2.5095. B is dominated by one right-wall boundary edge (14,16) of length 2.6755, with tilted apex square 5 at 162.5°. Its B_e=-4.084 cancels q(5,14,16)=4.052, so the E/B split is numerically ill-conditioned exactly where it matters. That cap has two long edges and non-parallel frames, so it lies outside BOUNDARY-APEX's set S and outside PARALLEL-CAP. Sixteen mixed-orientation triangles carry 2.455 of the 2.510 total area excess (98%), with per-face excess 0.08–0.38.

Size of the proven local costs:
- ANGLE-COST gives at most 0.049 per triangle even at maximal spread π/4 (0.079 in the clipped case), and 1/52 at π/8.
- CLIPPED-ETA gives ε/164 <= 0.0048.
- The new uncommitted effective rigidity (quantitative-rigidity-20260925, untracked in git) gives ε^2/32768 <= 1.9e-5, and its path bound gives <= 1.2e-6 in total.

Even if all 22 faces had maximal spread, 22×0.079 = 1.75 < 2.10. So no admitted or pending local constant can improve even 4.6198 without a new non-local mechanism.

My numerical minimisation of q-1/2 at fixed spread (annealing; these are upper bounds on the true minimum) gives about 0.0027, 0.0066 and 0.0127 at ε = 0.02, 0.05 and 0.1, 0.046 at π/8, 0.069 at 0.695 and 0.073 at π/4. The true cost looks linear, roughly 0.13ε. The quadratic theorem is therefore about four orders of magnitude weak at ε=0.1. Even a sharp local cost would certify only about 1.0–1.1 of E1's 2.51 excess (about 40%). The rest is non-local frustration forced by the container.

Validity of TRIANGLE-AREA. I checked the sharp configuration (0,0),(1,0),(1/2,1) and the whole family (u,1), 0<=u<=1. I re-derived the Heron step, the port lemma, the 3/10 angle bound, the half-angle support formula (1+|q|)/(1+q^2), and the sign reductions. An adversarial search found no counterexample. It used about 12,000 local optimisations: random-start hill climbing, plus penalty annealing in the rotated staircase branch. Every run converged to area 0.50000 on the axis-parallel sliding family. A random check of the clipping lemma (2e6 samples) gave minimum q=0.5056. The E1 identity check confirms the transfer algebra. CAP-LINEAR-OBSTRUCTION also checks out: the family packs with zero SAT penetration and the shortfall/ε ratio tends to 1/32.

Verdict on correctness: high confidence that the admitted statements are true.

Novelty. TRIANGLE-AREA appears new as stated; I know of no published analogue for freely rotated squares. The Delaunay/cotangent machinery is classical: the Pick/Oler/Folkman–Graham line, Graham–Witsenhausen–Zassenhaus 1972 for Minkowski norms, and Rippa / Bobenko–Springborn for cotangent weights. As far as I can tell, the combination is a new Oler/Pick-type identity for rotated congruent squares. The repo never cites Oler, Groemer, Folkman–Graham, Wegner or Pick (a grep finds nothing). That literature would have shown at once that the coarse application can give nothing beyond the trivial bound.

Relevance. Zero contribution to the scalar bound. Gap arithmetic: from sqrt17=4.1231 to U the gap is 0.5524. The external Kleddamag weighting bound (EXT461) closed 89.9% of it, the repo's own rescaling added 8.9e-6, and the triangle/Delaunay route added 0. It closes no complete class. Its only in-interval exclusion so far is Z-STRIP-CAPACITY (γ ∈ [0,1/22] for a residual cut structure, audit pending). That is a sub-sub-case of a decomposition with no demonstrated path to a bound. The route is sound infrastructure with plausible value as a pruning cut or for low-b regimes, but reaching U would need local inequalities that are simultaneously tight at E1's irregular mixed triangles. That is Hales-scale, configuration-tailored work, not a refinement of the present lemmas.

## Results
- **TRIANGLE-AREA** [structural-lemma] Three interior-disjoint unit squares (any orientations) with all centre distances <= sqrt2 have centre-triangle area >= 1/2; sharp on the axis-parallel sliding family (0,0),(1,0),(u,1), 0<=u<=1.
  - validity: Very likely correct. I re-derived the Heron reduction (two edges < sqrt5/2), the port lemma, the 3/10 angle bound and the half-angle support formulas. My adversarial search (~12k local optimisations: random-start hill climbing, plus penalty annealing in the rotated staircase branch) never went below 0.5000 and always converged to the equality family. Three non-author audits are recorded.
  - novelty: Plausibly new as stated; I know of no published three-square area lemma. It is the natural analogue of the sqrt3/4 Delaunay-triangle lemma for disks. Moderate difficulty (eight-branch elementary case analysis).
  - importance: Medium-low. It is the local 'density <= 1' statement, which for squares is globally trivial. It only matters when combined with boundary and excess accounting. Useful as a sharp local cut in branch-and-bound.
- **BOUNDARY-TRANSFER** [infrastructure] For a Delaunay triangulation of packed centres: |K| = n - b/2 - 1 + E + I + B, with q(T) = (1/4)Σ min(l^2,2)cot α, E = Σ(q-1/2) >= 0, I >= 0 on interior edges, and B a signed boundary sum. If all boundary edges are <= sqrt2, then n <= |K| + b/2 + 1.
  - validity: Correct. The algebra is the cotangent area formula regrouped by edges. I >= 0 is the classical Delaunay cot α + cot β >= 0. The metric clipping lemma survived my 2e6-sample random check (min 0.5056). The identity reproduces E1's hull area to 1e-15.
  - novelty: The ingredients are classical: Pick/Oler/Folkman–Graham triangulation counting, Graham–Witsenhausen–Zassenhaus 1972 for Minkowski norms, and cotangent weights / Delaunay (Rippa, Bobenko–Springborn). The clipping at l^2=2 and the application to freely rotated squares look new. The repo cites none of this literature.
  - importance: It is an exact reformulation: (L-1)^2 = n - 1 - b/2 + X, X = E+I+B+|C\K|. With X=0 it yields at most L >= 1+sqrt10 ≈ 4.162 (Oler-type P/2 version: exactly sqrt17). All content is in lower-bounding X, which must be about 2.1 at b=10 just to match 4.6198 and 2.51 to reach U. Useful as a global budget constraint or pruning cut.
- **COARSE-APPLICATION-VACUITY** [method-limit] With short hull edges, b<=5 is impossible for 17 squares at every L. Hence n <= (L-1)^2 + b/2 + 1 with |K| <= (L-1)^2 excludes nothing in [4.6198, U]. The earlier triangle-ports 'conditional exclusion b<=4 at L<=11689/2500' was vacuous.
  - validity: Correct (fan-triangulation area bounds 1,2,4 for b=3,4,5). I confirmed the threshold arithmetic: rejection needs b < 32 - 2(L-1)^2 < 6.
  - novelty: An internal correction (Team A auditor A027 R1). It is immediate from the Oler-type viewpoint.
  - importance: High as a negative result: the pure identity is powerless and only quantitative excess helps.
- **WALL-FRAME + BOUNDARY-APEX (S2-i/S2-ii)** [structural-lemma] n <= (L-1)^2 + 1 + Σ_boundary min(1/2,f_p) - I - B. For long boundary edges with two short sides, E_T + B_e = Δ(T) - 1/2. Distinct interior apex squares give extra area credit (1/2 - m h - f_q)_+.
  - validity: Correct as bookkeeping (half-square beyond a supporting line; Fubini chord bound).
  - novelty: Elementary; new only as packaging.
  - importance: Low-medium. In E1 the set S is empty. The decisive wall-gap cap (5,14,16) has two long edges and non-parallel frames, so none of these credits apply to the extremal configuration.
- **ALIGNMENT-RIGIDITY** [structural-lemma] q(T)=1/2 iff the three squares share a frame with centres (0,0),(1,0),(u,1). E=0 forces global alignment. Fixed spread and bounded diameter give an unevaluated positive margin. Interior centres survive deficient-cap deletion for n>=5. Residual connectivity fails (exact six-square example).
  - validity: Plausible and audited. The equality classification matches my numerics: all minimisers found were aligned sliding triples.
  - novelty: New in this setting; standard type of equality analysis.
  - importance: Qualitative only. Stability is what matters, and the stability constants are far too weak.
- **CLIPPED-ETA** [structural-lemma] On the clipped domain (some edge >= sqrt2), q-1/2 >= (3(a+b-2)+(c-2)^2)/(8(8+c)), with sqrt7/4 or sqrt3/2 in the other cases. For packed triples of spread ε, q-1/2 >= ε/164.
  - validity: Plausible, audited.
  - novelty: New, routine.
  - importance: Quantitatively negligible: at most 0.0048 per triangle.
- **ANGLE-COST** [structural-lemma] q >= sqrt(4f(ε)-1)/4, where f(ε) = ((1+cos ε+sin ε)/2)^2; clipped triples satisfy q >= sqrt(1+3f)/4. Spread >= π/8 gives q-1/2 > 1/52.
  - validity: The proof sketch (Heron monotonicity plus concavity of f) looks right. Author proof, audit pending.
  - novelty: New, elementary.
  - importance: Too weak. At most 0.049 (all-short) or 0.079 (clipped) per triangle even at π/4, versus my numerical true minima of about 0.073 at π/4. With 22 faces the best case is 1.75 < 2.10, which would be needed just to match 4.6198 at b=10. It gives 0 below π/8 on all-short faces.
- **EFFECTIVE-QUADRATIC-RIGIDITY** [structural-lemma] q(T)-1/2 >= ε^2/32768 for every packed triple. On a residual component, Σ(q-1/2) >= Θ^2/(32768(v-1)).
  - validity: Not independently checked in detail. My numerics show the true minimal cost is linear (≈0.13ε), so the bound is qualitatively the wrong order.
  - novelty: New but practically useless as stated.
  - importance: Negligible: at most 1.9e-5 per face, and the path bound gives at most 1.2e-6 in total, versus ~2.5 needed. About four orders of magnitude weak at ε=0.1.
- **PARALLEL-CAP** [structural-lemma] A deficient cap of three parallel squares satisfies Δ + A_o >= 1/2 (A_o = actual apex-square area beyond the opposite line); sharp.
  - validity: Proof is a clean concavity-of-sections argument; looks correct. Audit pending.
  - novelty: New, elementary.
  - importance: Limited: the extremal E1 wall-gap cap is non-parallel.
- **CAP-LINEAR-OBSTRUCTION** [method-limit] An exact rational family of non-parallel deficient caps has shortfall 1/2 - Δ - A_o = (1-x_t)(x_t-v) > 0, with shortfall/ε → 1/32. Unrestricted cap compensation and any uniform O(ε^2) repair are false.
  - validity: Verified by me: SAT penetration 0 at t = 0.1, 0.05, 0.01; shortfall positive; ratio 0.021 → 0.030 → 1/32.
  - novelty: New, small.
  - importance: Useful negative result: cap accounting needs linear-in-ε terms, not quadratic ones.
- **RESIDUAL-Z-CUT / Z-STRIP-CAPACITY** [partial-class-exclusion] Two residual components force a short boundary-to-boundary chord between two supporting lines at angle γ < π/4. For n=17, L<=V, γ ∈ [0,1/22] is impossible (a strip capacity bound, (n-1)sqrt(1-w^2) <= diameter).
  - validity: Plausible, elementary. Z-STRIP is pending audit.
  - novelty: Trivial strip-capacity argument.
  - importance: Very low: it excludes a sub-sub-case of a decomposition not shown to lead to any bound.
- **SHORT-NEIGHBOUR / SHORT-C5 / SPATIAL-ELIM** [structural-lemma] The < sqrt5/2 centre graph has four injective ports, degree <= 4, is triangle-free and planar (<= 2N-4 edges), with orientation changes < 0.3 per edge and a winding cost. An exact C5 shows it need not be bipartite. At fixed centres the < sqrt2 graph is planar, degree <= 8 and 5-degenerate.
  - validity: Correct and elementary; audited.
  - novelty: Likely folklore-level facts, cleanly written.
  - importance: Infrastructure. The port lemma is the key input to TRIANGLE-AREA. The component-only obstruction (E1V vs 4.674 joint witness) usefully shows that component-wise constraints cannot suffice.
- **WALL-SHADOW(-462-CEILING)** [method-limit] Wall-conditioned outer shadows of strict cores remain disjoint and chargeable. For the frozen 4.62 weights, a contained axis-parallel parent caps every augmentation below M/17.
  - validity: Plausible, audited.
  - novelty: Incremental on the imported Kleddamag/Levy method.
  - importance: Belongs to the weighting family rather than the Delaunay route. The ceiling is a useful obstruction for frozen weights.
- **MY-E1-ACCOUNTING (own computation)** [method-limit] For Bidwell's E1: b=10, K=C, |C\K|=0, 22 faces, E=6.271, I=0.391, B=-4.152, E+I+B=2.5095=(U-1)^2-11. One wall edge (14,16), length 2.6755, apex 5 at 162.5°, contributes B_e=-4.084 against q=4.052. Sixteen mixed triangles carry 2.455 of the 2.510 area excess.
  - validity: Computed from 60-digit decimal data with floats; the identity holds to 1e-15.
  - novelty: Not in the repo in this form (the repo reports b=10 and 22 faces only).
  - importance: Shows where a sharp proof must find its excess: mixed-interface triangles and wall gaps, both outside the current lemmas.

## Strengths
- TRIANGLE-AREA is a correct, sharp, rotation-general local lemma, proved analytically (no solver premise) within about a day of the numerical conjecture. My adversarial search supports it.
- The clipped-cotangent Delaunay transfer is an elegant exact identity that handles arbitrary interior edge lengths. Its algebra reproduces E1's hull area to machine precision.
- Honest self-correction: an auditor (A027 R1) showed the first global application vacuous (b<=5 impossible at every L), and the master adopted this explicitly instead of hiding it.
- Good negative results: CAP-LINEAR-OBSTRUCTION (verified), the six-square residual-disconnection example, SHORT-C5, and the component-only obstruction (E1V vs the 4.674 joint witness), which shows interface coupling is essential.
- Scopes are stated carefully. The repo repeatedly says 'no scalar gain, no k7 closure', and double counting of consumed excess (E_T vs E_rem) is guarded against explicitly.
- Exact rational controls and independent audits catch real slips (e.g., the audit example's distance error, the 'closed set' wording).

## Weaknesses
- Zero contribution to either scalar bound and zero complete configuration classes. The only in-interval exclusion (Z-STRIP γ ≤ 1/22) is a sub-sub-case of an unfinished decomposition.
- The route is an exact reformulation: (L-1)^2 = n-1-b/2+X. The bulk lemma is local density ≤ 1, which is trivial for squares, and the Pick/Oler boundary term reproduces the trivial perimeter/area trade-off (n ≤ L^2). All difficulty is moved into lower-bounding X, and no quantitative mechanism for that exists.
- The proven local excess constants are orders of magnitude too small: ANGLE-COST ≤ 0.049–0.079 per face, CLIPPED-ETA ≤ 0.0048, quadratic rigidity ≤ 1.9e-5, path bound ≤ 1.2e-6. X ≈ 2.1 is needed just to match 4.6198 at b=10, and 2.51 to reach U.
- E1's excess is about 98% in mixed-interface triangles, whose excess (0.08–0.38) far exceeds the true local minima (≈0.07). Even sharp local rotation costs would capture only ≈40%. The rest is container-induced frustration, which no lemma in this family addresses.
- The E/B split is ill-conditioned at the extremal configuration (E=6.27, B=-4.15, net 2.51). The decisive wall-gap cap (5,14,16) lies outside S (BOUNDARY-APEX) and outside PARALLEL-CAP.
- No literature placement: Oler (1961), Groemer, Folkman–Graham (1969), Graham–Witsenhausen–Zassenhaus (1972), Wegner and Pick are never cited. That literature would have predicted the vacuity of the coarse application immediately.
- The route was never benchmarked on the translate case. 17 axis-parallel squares need L ≥ 5 by the classical open-square/grid-point argument. There, all rotational excess vanishes and I see no mechanism in the admitted statements that recovers even this.
- Heavy process overhead (hashes, pins, replays, dispatch caps) relative to mathematical content for elementary lemmas.

## Claims needing check
- ANGLE-COST (audit pending): the Heron-monotonicity replacement by f-values and the clipped-domain inequality H0 ≥ 1+3f(ε).
- The effective quadratic rigidity (untracked QUADRATIC_SECTION.tex): Lemma nearunit-effective (Hausdorff/vertex-push argument) and Lemma port-effective constants (140δ). Also whether a linear bound is provable.
- Z-STRIP-CAPACITY: the strip width bound w < 1/sqrt2 + D sin γ and the rational comparison 16·sqrt(1-w^2) > 26/5 (margin is thin: 5.23 vs 5.2).
- PARALLEL-CAP: concavity of the section function and the claim that the obtuse-apex foot lies inside int(2Q).
- The eight-branch closure of TRIANGLE-AREA in the B1–Cr branch (constant 125/168) and the C_q y > 21/50 subcase. Numerically supported, but a formal (e.g. Lean) check would be valuable.
- Whether a clean Oler-type inequality n ≤ |K| + P(K)/2 + 1 holds for freely rotated unit squares (not proved in repo), and literature priority for TRIANGLE-AREA.
- My claim that the Delaunay identity route cannot recover the translate bound (L ≥ 5 for 17 axis-parallel squares) without additional container-coupling lemmas.

# AREA: Upper-bound / construction track: E1 (Bidwell 1997/98), RC1, the construction search campaign (open-search-20260923, construction-gate-20260925, Team B cons-* runs, RETRO, SN-REDOCK), and whether E1 is known to be a local optimum

## Detailed summary
WHAT E1 IS (checked independently). E1 comes from the legacy workspace (archive/legacy_workspace/SOLUTION.tex, root_exact2.py, root_exact3.py). The 22–25 Sep effort inherited it and did not produce it. I rebuilt it from the published formulas in my own 120-digit mpmath code, with my own separating-axis test (scratch: .../scratchpad/ub/work/e1.py, check1.py).
- Parameters: t0 = 0.46838145952353194203…, w0 = 0.33094867472273991043…, L = 4.675530093604550951634111270483…
- Containment: all 68 vertices lie in [0,L]^2. The 29 wall contacts are exact zeros; the smallest positive wall margin is 0.58328.
- Disjointness: all 136 pairs are separated. Exactly 22 pairs touch. The smallest non-touching gap is 0.023161 (squares 4,5).
- The degree-18 polynomial P_L vanishes at L to 1e-104.
- I also replayed the exact number-field certificate (root_exact2.py and root_exact3.py, copied to scratch, run with a local sympy). Both passed: 243 strict and 29 zero wall margins, all 136 pairs certified, P_L(L) = 0 exactly in K, P_t and P_L irreducible, one root in [4.6755, 4.6756].
- The "24 versus 22 contacts" discrepancy flagged in the repo is resolved. The certificate counts pairs (1,9) and (12,14) because their first-found separating line has a zero vertex quantity. Another line separates both pairs with gap at least 1.1, so they are not contacts.

STRUCTURE.
- 10 axis-parallel squares form a boundary frame:
  - corners 2, 1, 14, 11;
  - left column 2-6-15-1, with gaps 0.1135 and 0.562;
  - bottom row 2-9 | 12-11, with a gap of 0.676;
  - right side 11-16 and 14;
  - top row 1-10-14.
- 6 squares share angle θ = 50.1950410202°, i.e. an unsigned tilt of 39.805°. In their own frame they form a sheared 2×3 block:
  - the upper row 3-8-0 is a face-to-face contact chain;
  - 13, 4, 5 sit directly below 3, 8, 0 (face contacts), with gaps of about 0.024 inside the lower row.
- Square 7 sits alone at 36.6237863834°, i.e. 13.57° away from the block orientation. It is wedged in the upper-left pocket against 1, 15, 10 and 8.
- So k = 7 tilts exceed 1/64 rad. This holds along the whole free family: the rattler 9 can tilt by at most about 1e-3 rad.
- L is fixed by a diagonal width chain in the block direction u = (cos θ, sin θ): the corner (0,0), squares 2 and 6 (corner (1,2)), squares 3, 8, 0, then corner (L−1, L−1) of square 14. This gives L(c+s) = 3 + 2c + 3s. The contacts of square 7 then pin θ.
- The chain alone would allow about 4.56 at θ ≈ 27°. The value is therefore set by the interplay of the chain and the pocket, not by the chain alone. dL/dθ ≈ 0.70 per rad, matching Team B's C1 slope of 0.708.

FIRST ORDER AND RIGIDITY (checked independently, in floats, with scipy HiGHS).
- There are 22 contact pairs. Nine face-face pairs have two tight separating lines, and two corner contacts have four. That gives 8192 branch selections, which collapse to 512 distinct linearisations, matching Team B.
- In all 512, min dL = 0, so the container cannot shrink to first order.
- A minimum-sum stress has multiplier sum 5.2363655 and smallest positive multiplier 0.00498. Both match the legacy exact stress exactly.
- With dL = 0, only these can move to first order: square 2 (+x only), sliders 4 and 13, and rattler 9 (translation and rotation).
- Stress can be carried by every square except 9. In particular, sliders 4 and 13 bear load: deleting them creates a first-order descent of 0.30.

My new observation (strut elimination):
- Squares 4 and 13 are struts:
  - square 4 sits between the corner (L−1, 2) of 16 and a face of 8;
  - square 13 sits between the corner (L−2, 1) of 12 and a face of 3.
- Replace each by the implied point-to-face-segment distance ≥ 1. This is valid locally because the perpendicular feet lie inside the faces, at offsets 0.213 and −0.196 from the face centres (half-length 0.5).
- After dropping 9, the reduced 13-square system has 32 branches. In every one, the only first-order L-preserving motion is the one-sided slide of square 2.
- The sharpness constant is dL ≥ 0.0135·max|d_j| (j ≠ x2). The weakest mode is rotating square 7, consistent with Team B's scan slope of 0.0148 per rad.
- Hence E1 should be a sharp (first-order) local minimum modulo its free motions, with no second-order analysis needed.

WHAT THE REPO ACTUALLY ESTABLISHED ABOUT LOCAL OPTIMALITY.
- Current ledger: the legacy exact stress for one branch (Corollary cor:firstorder) and Team B's float first-order data (cons-e1local; it says "Second order: OPEN").
- The master told workers not to infer local optimality.
- The pre-effort archive has an exact local certificate, LOC (archive/packing17_proof_7pc6f5x7/control/REGISTRY.md §E; reviews/master_20260922/replay_local.py):
  - 132 identities in K cover 1024 reduced branch assignments;
  - scope: an l∞ box of radius 6e-6 in the 48 coordinates other than square 9's;
  - it proves L ≥ U there;
  - I replayed it in scratch: PASS in 3 s.
- But its closure chain was never written (audit objection 5c accepted), it was "retired", and it is not in control/claims.json. The repo therefore has an almost-finished but unused local-optimality proof, with a useless radius.

RC1. The lemma is correct but standard (uniform dilation of centres gives strict margins; rational points on the unit circle are dense). It is admission infrastructure only and guarantees nothing about finite search.

CONSTRUCTION SEARCH.
Legacy phase (before the effort):
- 36,905 local minima and 255,694 fixed-side relaxations;
- a fixed-side falsification probe at L = U − δ (δ from 1e-3 to 1e-9): minimum violation ≈ 0.286δ.

During the effort, about ten Team B formulations ran, roughly 35 CPU-hours in total:

| Run | Scale | Budget / note |
|---|---|---|
| cons-free | 1259 starts, 1.82M minimisations | 3.5 CPU-h |
| cons-assembly | about 50,100 starts, 27,428 of them directly at L = 4.674 (0 feasible) | 7.3 CPU-h |
| cons-sym | 231,500 symmetric-subspace starts | about 4.9 CPU-h |
| cons-e1local | 3621 E1-local branches | — |
| cons-pt (parallel tempering) | — | 3.1 CPU-h |
| cons-infl (Gensane–Ryckelynck comparator) | 9000 starts, 2 U hits; about 25–30× less efficient than the free route | — |
| cons-class, cons-lpx, cons-frame | — | restricted and/or E1-seeded |
| cons-obst | 1.5e9 evaluations | — |
| RETRO (calibration) | rediscovered Ellsworth's Dec-2025 n = 28 record in 1/300 starts; 0 hits at n = 29 | 2.1 CPU-h |
| SN-REDOCK pilot | failed its own scramble gate, 0/100; the track was then closed | — |

Outcome of the search:
- Every result was ≥ U. Hundreds of exact decisions (dilation, rational form, Sturm comparison) agree.
- The near-U catalogue is: U; 4.6776482950 (already public, Burns 2026); 4.678575; 4.678926; 4.680125 (Cantrell's 2023 symmetric packing); 4.681690; and a new 4.69656, which is above U.
- No new structure below 4.70 beyond what was already known.

Defects:
- small budgets and 30-minute batch caps;
- a kernel shared across formulations;
- runner bugs:
  - GR comparator v1–v3: angles grew to 1e18;
  - an RNG seed defect;
  - freeze gates set at U − 1e-9;
  - logging of only the first L key;
  - wall-clock schedules;
- SLP polishing with a single separating face per pair;
- a false legacy claim that every symmetric family bottoms out at 4 + 1/√2. Cantrell's 4.680125 and cons-sym's 4.68039 refute it.

The upper bound did not move: 0% of the gap U − 23099/5000 = 0.05573 was closed by construction.

## Results
- **E1** [imported-external] 17 unit squares fit in [0,U]^2, U = unique root in (4.6755,4.6756) of an irreducible degree-18 integer polynomial P_L. Data lie in K = Q[t]/(P_t), t0 ≈ 0.46838. Ten squares are axis-parallel, six are at 50.195° (unsigned tilt 39.805°), square 7 is at 36.624°. There are 22 contact pairs and 29 wall vertex contacts.
  - validity: Correct. I verified it independently with 120-digit mpmath and my own SAT code: all margins ≥ 0 and P_L(L) ≈ 1e-104. I replayed the exact K-certificate (root_exact2.py and root_exact3.py) in scratch: PASS, irreducibility confirmed, a single root in the interval. The 24-versus-22 contact discrepancy is explained by (1,9) and (12,14): each has a zero vertex quantity on a non-maximal separating line but gap ≥ 1.1.
  - novelty: The packing is Bidwell's (1997/98), based on Hämäläinen's 1980 packing. Ellsworth's public list already shows 4.67553009360455 with a degree-18 lock icon. The exact number-field certificate is a good independent verification, not new mathematics. It was also produced before the 22–25 Sep effort (legacy workspace).
  - importance: Essential as the matching construction. U is irrational of degree 18 and the optimum is asymmetric, so any proof must end in an exact algebraic local argument; no rational slack is available at U.
- **E1-FIRST-ORDER** [structural-lemma] In all 8192 separating-line selections (512 distinct linearisations), min dL = 0: E1 is a KKT point. With dL = 0, only square 2 (+x only), squares 4 and 13 (slides) and square 9 (rattler) move to first order. An exact stress exists (sum 5.2363655, smallest multiplier 0.004984).
  - validity: Confirmed independently (scipy HiGHS, floats): 512 distinct systems, min dL = 0 in every one, the same movable set, and stress sum and smallest multiplier matching the legacy exact values to all printed digits. The legacy remark lists only 11 rigid squares and omits 5 and 14, which are also rigid; this is a harmless slip.
  - novelty: The legacy exact stress is from before the effort. Team B's cons-e1local (23 Sep) re-derived the branchwise first-order data.
  - importance: Needed as the local endgame. On its own it is not local optimality.
- **LOC (archive)** [structural-lemma] Exact local minimality: with the 48 coordinates other than square 9's within an l∞ radius of 6e-6 of E1 (plus its 8 dihedral images), every packing has L ≥ U. Evidence: 132 exact identities in K covering 1024 reduced branch assignments, plus constants D=7, C=8, Lip=12.
  - validity: Plausibly correct. I replayed archive/packing17_proof_7pc6f5x7/reviews/master_20260922/replay_local.py in scratch: PASS, 132/132 identities. However, the closure/bootstrap inequality was never written out (audit objection 5c accepted), so it is not a complete proof. The radius of 6e-6 is far too small to hand off to any global method.
  - novelty: New. It predates the 22–25 Sep effort and was dropped from the current ledger ('retired').
  - importance: High in principle: a global branch-and-bound cannot close the E1 neighbourhood without such a lemma. It needs a written closure and a much larger radius.
- **STRUT-REDUCTION (my computation)** [structural-lemma] The sliders are struts: 4 lies between corner (L−1,2) of square 16 and a face of square 8; 13 lies between corner (L−2,1) of square 12 and a face of square 3. Near E1 they can be replaced by the implied constraints dist(corner, face segment) ≥ 1, which are valid because the perpendicular feet are interior (offsets 0.213 and −0.196 from face centres of half-length 0.5). After also removing rattler 9, the reduced 13-square system has 32 branches. In each, the only L-preserving first-order motion is the one-sided +x slide of square 2, and dL ≥ 0.0135·max_j|d_j| over all other coordinates. The weakest mode is rotating square 7.
  - validity: Numerical (floats, LP), done by me in scratch scripts strut.py and sharp.py. It agrees with Team B's measured scan slopes: θ7 at 0.0148 per rad and the cluster angle at 0.708 per rad. The implied-strut derivation is elementary: separation by the strut's two parallel edge lines gives a width ≥ 1, and max-min over directions equals the point-to-segment distance.
  - novelty: Not found in the repo. Legacy and Team B both treat 4 and 13 only as free sliders. The idea is standard in rigidity theory (eliminating two-contact struts).
  - importance: It turns local optimality into a first-order, exact-arithmetic-certifiable statement (sharp minimum modulo explicit free motions), with an explicit modulus. This is the natural way to get a quantitative neighbourhood radius.
- **RC1** [infrastructure] If a packing exists at some L < U, one exists at a rational L' < U with rational centres, rational rotation data and strict margins.
  - validity: Correct. Uniform dilation of the centres makes all wall and pair margins strictly positive; rational points on the unit circle are dense.
  - novelty: A standard observation; not novel.
  - importance: None for the lower bound. It only justifies rational admission of improved packings.
- **CONSTRUCTION-NULL** [other] About ten search formulations (free basin hopping, assemblies, symmetric subspaces plus release, parallel tempering, Gensane–Ryckelynck inflation, obstacle-first, frame census, class/LP-restricted, E1-local, component re-docking), about 35 CPU-h, found no admissible packing with L < U. Every near-U record was decided exactly as greater than U.
  - validity: The exact decisions are sound; the pipeline is dilation, rational form, and Sturm comparison with two checkers. As evidence the null is weak to moderate: small budgets, a shared kernel, several E1-seeded or restricted formulations, and runner defects fixed after the fact. RETRO calibration shows the free route can find a 2025 n=28 record at 1/300 starts but got 0 hits at n=29.
  - novelty: Every structure found below 4.70 was already public or is a minor new local minimum: U, 4.6776483 (Burns 2026), 4.680125 (Cantrell 2023), plus 4.678575, 4.678926, 4.681690 and the new 4.69656 above U.
  - importance: None as proof. It only mildly strengthens the prior that U is optimal.
- **NEAR-U-CATALOGUE** [infrastructure] Distinct local minima below 4.70 are U, 4.6776482950, 4.6785748, 4.6789264, 4.6801253, 4.6816895, …: about 73 values in cons-sym, with dozens of exact rational exports. The next-best is U + 0.00212, reached by flipping the tilted cluster's sign so that square 7 joins it.
  - validity: Values were replayed exactly for the exported representatives. Completeness is unknown.
  - novelty: Largely overlaps public data; a few values may be new.
  - importance: Useful as the list of 'critical configurations' that a Markót–Csendes-style branch-and-bound would have to treat with individual local certificates.
- **E1-DERIVED-CEILINGS** [method-limit] E1-derived rational nonpackings at L = 2337/500 = 4.674 and 46743/10000 = 4.6743 (COREBAR-CEILING, JOINT-CEILING, CENTRE-STAR-CEILING) satisfy all core-bar, S1/S2, orientation-distance and square-incircle necessary conditions while full squares overlap.
  - validity: The exact replays are credible (I did not rerun them). The statements are correctly scoped to the specific relaxations.
  - novelty: New and specific to this repo, but narrow.
  - importance: Important negative information: relaxations built from cores, bars, pairwise screens and incircles cannot prove L ≥ U. Coupled multi-square geometry (for example NOTCH on triples) is required.

## Strengths
- The exact verification of E1 is sound and reproducible: the K-certificate replays in about 9 s, signs are decided by rigorous interval Horner arithmetic, and roots are isolated by Sturm sequences. My independent 120-digit check agrees on every contact and margin.
- The admission pipeline for claimed improvements (rational reconstruction, a dilation lemma, Sturm comparison with U, two independent checkers, negative controls) is careful and would reliably certify a real improvement.
- The search was outcome-open, with several genuinely different formulations. E1 was rediscovered from E1-blind random starts by every free formulation, which is real evidence that its basin is large and easy to find.
- The RETRO calibration against the Dec-2025 n=28 record is a good methodological idea: it shows the main route is competitive with recent simulated-annealing record finders on at least one instance.
- First-order data are correct and consistent across legacy, Team B and my recomputation: 512 linearisations, identical stress sum and smallest multiplier, identical movable set.
- The self-assessment is honest overall: the repo never claims local or global optimality and records that U is unchanged.

## Weaknesses
- The upper bound did not move: 0% of the gap was closed on the construction side, and every structure below 4.70 found was already public (Bidwell 1998, Burns 2026, Cantrell 2023, Göbel, Hämäläinen).
- The total search budget (about 35 CPU-h in 30-minute batches) is small next to external simulated-annealing campaigns and the 28 years of attempts since 1998. The null adds little beyond the public state of the art.
- Several formulations are E1-seeded or restricted (cons-class, cons-lpx, cons-frame, cons-e1local, SN-REDOCK), and the cons-free kernel is reused across others, so 'ten formulations' overstates independence.
- Numerous runner defects were found after the fact: GR comparator angles blew up to 1e18, a B7 RNG seed defect, freeze gates at U−1e-9, logging of only the first L key per 9 decimals, and wall-clock schedules that cannot be replayed. SLP polishing selects a single separating face per pair.
- Local optimality of E1 was never closed. The archive LOC certificate (radius 6e-6) lacks its written closure and was dropped from the ledger. Team B called second order 'OPEN'. The master discouraged the topic, even though any final proof needs it as the branch-and-bound endgame.
- Process overhead dominated mathematical yield late in the effort: CRLF byte repairs, manifests, preregistered 100-start functionality pilots, and an SN-REDOCK pilot that failed its own gate.
- Legacy numerical claims contain demonstrable errors (all symmetric families bottom at 4+1/√2 — false; rigid-square list omits 5 and 14; earlier stress on non-separating lines; 'all rotations frozen' MILP retracted). Unreplayed legacy statistics such as the 36,905 minima and the 0.286δ probe law therefore deserve caution.

## Claims needing check
- The archive LOC certificate's closure/bootstrap argument (audit objection 5c): is 'L ≥ U on the η=6e-6 box' actually proved once the chain is written out?
- My strut-elimination claim: that the point-to-face-segment constraints are valid necessary conditions throughout a neighbourhood, and that the 32-branch first-order sharpness (constant ≈ 0.0135) holds exactly in K rather than only in floats.
- The exact status of Cantrell's 4.68012531 packing (symmetric or not), which bears on the cons-sym completeness claim and the refuted legacy symmetric-family claim.
- The legacy probe law (violation ≈ 0.286δ, 15–25k starts per δ) and the 36,905-minima statistic, which were never replayed during the effort.
- Whether Ellsworth/Schadt's 2025 simulated-annealing campaigns actually targeted n=17. This affects how much external evidence supports U's optimality.
- The cons-sym claim that its 16 symmetry cells cover every symmetric 17-square configuration for L < 5 (unaudited; cell D1m_k3 undersampled).

# AREA: Universal (unrestricted) lower-bound track: L1 → WP147 → EXT461 (imported) → EXT46198, and the charging "ceilings" (EXT-462-FIXED-CHARGE-CEILING, WALL-SHADOW(-462-CEILING), CLEARANCE-TRANSFER)

## Detailed summary
CHRONOLOGY AND NUMBERS. U = 4.675530093604551. Git history: initial commit Sep 22 20:52; WP147 accepted Sep 23 23:18; the first literature search (research/master/literature-review-20260924, commit ed0775d, Sep 24 01:22) found the external Kleddamag certificate; EXT461 admitted Sep 24 12:53 (b760269d); EXT46198 candidate Sep 25 03:19 (2e21b787), admitted 04:28 (7f5a8224). Measured against the gap left by L1, g0 = U - 73/16 = 0.11303:
- L1 = 73/16 = 4.5625, inherited from archive/legacy_workspace (436 weighted points; the old floating interval verifier myverify.c; Team B later replayed it in exact integer arithmetic).
- WP147 = 147/32 = 4.59375, the project's own work (Team B `wpoint`). It closed 0.03125, 27.6% of g0.
- EXT461 = 461300/99853 = 4.6197911, imported. It lies 0.026041 above WP147 and closes 50.69% of g0 on its own.
- EXT46198 = 23099/5000, the project's own work. It gains 4447/499265000 ≈ 8.907e-6 over EXT461. That is 0.0079% of g0, or 0.016% of the gap remaining at EXT461.
- Of the current lower-bound progress over L1 (0.0573), 99.984% is imported and 0.016% is the project's own. WP147 was superseded about 13 hours after its acceptance. A stronger own pure-point certificate, 1178/256 = 4.6015625 (4020 points, Team B, teams/team-b/runs/20260922-01/wpoint/certs/WP_L1178_256.txt on origin/codex/team-b), was never admitted. It was superseded too.
- A web check I made (outside the repo; summariser output, so treat with care): the jlevy/squares README lists T-019: s17 >= 459/100 and T-032: s17 >= 461300/99999 = 4.61305 (Guzhou/Mira). Kleddamag v1.0.0 still claims 461300/99853 and nothing newer. The external state of the art was therefore at least 4.6198 before the project started. The repo's own work never exceeded it except by the 8.9e-6 margin harvest.

METHODS (enough to reproduce).
(1) L1 and WP147: pure point weights. Take a finite D4-invariant set P with integer weights w and a threshold W0. Every closed unit square in [0,L']^2 must contain weight >= W0, and the total weight must be < 17 W0. Dilation lemma: a packing at L < L' gives 17 pairwise disjoint closed unit squares in [0,L']^2. They count each point at most once, which is a contradiction.
- Reduction: centre in [0,L'/2]^2 and angle theta = 2 atan(tau) with tau in [0, sqrt2 - 1]. There cos and sin are monotone and rational in tau. Containment clip: c_x, c_y >= r(tau) = (cos + sin)/2.
- Branch-and-bound over boxes in (c_x, c_y, tau). A point counts as "surely in" when four quadratics in tau are <= 0 at fixed box corners. WP147 decides this exactly in integers (research/master/state-review-20260923/inputs/b/WP147_PROOF_v2.tex). A box closes once its surely-in weight is >= W0.
- WP147 data: 1848 points and W0 = 1e9, with total weight = 17 W0 - 26,353,088.
- Weight discovery: LP column generation (min total weight such that every generated placement of a slightly shrunk square gets >= 1), with failing verifier boxes fed back in as new columns.
(2) EXT461 (Kleddamag; lineage Levy/Guzhou/Mira): sites + 2-of-3 thresholds + strict cores + angle-interval catalogue + exact centre sweep.
- Setup: parents of side A = 99853/100000 in a container of side 4613/1000. There are 8988 D4-invariant sites and 2008 triples, each of diameter < 0.39913, with total mass M = 16,998,427,356. Triples carry 13.9% of that mass.
- Charge: C(K) = the weight of the sites in K, plus the weight of every triple with >= 2 of its points in K. For pairwise disjoint closed K_i, the sum of C(K_i) is <= M, because two 2-subsets of a 3-set intersect.
- Orientation cover: 7853 half-angle rows [a,b], covering u up to 207107/500000 > sqrt2 - 1. Each row has a fixed core frame t and core side B. The rational quadratic vertex test B(|cos d| + |sin d|) < A holds on the whole interval, with margin >= 1e-12.
- Centre domain: |c| <= L/2 - (A/2) min(f(a), f(b)); this is safe by concavity.
- Sweep: each site's capture region is a B-square in core coordinates. Each triple enters by inclusion-exclusion (+w on each pair box, -2w on the triple box). An exact rational slab sweep with a segment tree gives the minimum over generic cells, and upper semicontinuity extends it to the closure.
- Result: the minimum charge is 1,000,020,517, and 17·1,000,020,517 - M = 1,921,433 > 0. Rescaling plus compact attainment gives the strict bound.
(3) EXT46198: the same weights, triples and 7853 rows. The sites are translated by (L' - L)/2 with L' = A·23099/5000, which preserves D4 invariance, and all rows were re-swept on the enlarged centre domain. 154 row minima changed; the global minimum did not. Two full, independent sweeps agree (collective-charge-20260925). This is harvesting of the existing surplus (relative margin 1.13e-4 in charge), not new weights.

CEILINGS.
- EXT-462-FIXED-CHARGE-CEILING: with the frozen, translated weights at A·4.62 (only 2.1e-4 wider physically), an axis-parallel corner parent carries charge 589,901,223, which is 0.59·M/17. Monotonicity then kills every core. This only says the frozen function is not a certificate at 4.62; it bounds nothing about re-optimised weights.
- WALL-SHADOW-462-CEILING: the same parent, extended to its walls, has the same charge. Trivial, and just as narrow.
- CLEARANCE-TRANSFER: correct, but the available clearance is 1e-12, so the gain is about 7e-13.
- WALL-SHADOW itself: a valid new low-chord lemma (horizontal loss <= [h/(A-h)](h-y)) with disjoint wall-shadow augmentations. It is a genuine small tool, never applied.
- The only real method ceilings concern pure point weights. The legacy result (archive/legacy_workspace/SOLUTION.tex) is nu*(4.64) >= 17.0048 by LP duality, but its depth bound was only sampled and its witness data (cert_h464.json) was not archived. Team B's witness gives nu*(149/32) >= 17.0869 by lattice domination (wp_results_ceiling_witness.tex on origin/codex/team-b). It was never reviewed or admitted, and APPROACHES.md says neither cap is canonically accepted.

MY OWN COMPUTATIONS (scratchpad .../scratchpad/lowerbound/).
(a) my_nu_check.py is independent code. It widens every float interval outward by 1e-9 and checks containment exactly with Fractions. Result on W1192_f3.json: 3220 squares, all contained; T = 17.086916275452; D' = 0.999999999908; T/D' = 17.0869 > 17. This confirms that no pure point-weight certificate, with or without cores, can prove s17 > 4.65625. Interpolating 17.0048 at 4.64 and 17.087 at 4.65625 puts the pure-point crossing at about 4.639.
(b) tri4.py and verify_triple.py ask whether that witness also blocks site+triple charging. The heaviest overlap triangle weighs only 0.937·D. However, hill-climbing found the rational triple (14881/5000, 29263/10000), (5469/2000, 7439/2500), (7109/2500, 1953/625). Checked exactly, its interior "at least 2 of 3" mass is 1.1869·D > D. So the witness violates a 2-of-3 dual constraint, and no ceiling is known for EXT461-type charging. The violation sits in the central region, where the fractional family smears axis-parallel and roughly 45° squares. The witness is a ring of near-axis wall squares (corner squares carry mass 0.826) around a central box of side about 2.66, filled fractionally with more than 5 squares. Compare s5 = 2 + 1/sqrt2 = 2.707.

## Results
- **L1** [global-bound] s17 >= 73/16 = 4.5625 by 436 D4-invariant weighted points (legacy myverify.c)
  - validity: Sound; Team B replayed it exactly with an integer verifier (wp_results_lower.tex). Standard weight principle plus dilation lemma.
  - novelty: Pre-project inherited work. The method is the standard weighted unavoidable set; external projects (jlevy T-019: 4.59) were in the same range.
  - importance: Historical; superseded. It demonstrates the basic point-weight infrastructure.
- **WP147** [global-bound] s17 >= 147/32 = 4.59375 by 1848 weighted points, exact integer branch-and-bound over (c_x, c_y, tau)
  - validity: High confidence: exact integer verifier, a non-author checker with a different grid, and master replays (749,512 and 738,338 nodes). The WP-1 and WP-2 acceptance-path defects were real software issues and were repaired.
  - novelty: Own certificate, but a known method. Its numerical value was not new relative to the external record.
  - importance: None today. It was superseded by EXT461 about 13 hours after acceptance and was already below the external state of the art (T-032 4.613, Kleddamag 4.6198) when produced.
- **EXT461** [imported-external] s17 > 461300/99853 = 4.6197911 via 8988 sites + 2008 2-of-3 triples, strict fixed-frame cores on 7853 half-angle intervals, and exact rational centre sweeps; surplus 1,921,433
  - validity: High confidence. The analytic chain was independently rederived by Team A (ext461-analytic) with textual repairs O-1/O-2; complete fresh two-engine replay plus an independent Python sweep on the other axis; external jlevy review. Shared input data is the only common-mode risk, and it was checked separately (D4, containment, degeneracy).
  - novelty: Entirely external (Kleddamag v1.0.0, lineage Levy/Guzhou/Mira). The repo's contribution is audit only, correctly attributed.
  - importance: Currently the best global bound; defines a window [4.6198, U) of width 0.0557 that structural arguments must close.
- **EXT46198** [global-bound] s17 > 23099/5000 = 4.6198: same weights, triples and rows; sites translated to the centre of the container A·23099/5000; all 7853 rows re-swept; minimum 1,000,020,517; surplus 1,921,433
  - validity: Valid (two complete independent sweeps agree; D4 invariance preserved by translation; the scanner's unsafe --A default was found and shown not to affect the frozen runs).
  - novelty: Own, but mechanical harvesting of the external certificate's charge margin. No new weights, sites or method.
  - importance: Negligible: +8.907e-6, which is 0.016% of the remaining gap.
- **POINT-CEILING-149/32 (Team B, not in claims.json)** [method-limit] nu*(149/32) >= 17.0869 by an explicit 3220-square fractional family, verified by lattice domination; hence pure point-weight certificates (with or without cores) cannot prove s17 > 4.65625
  - validity: I re-checked it independently with my own code (float with 1e-9 outward widening plus exact containment): T = 17.086916, D' = 0.999999999908, T/D' > 17. The lattice-domination lemma and LP-duality ceiling theorem are correct. The legacy 4.64 version is unverifiable because its data was not archived and its depth bound was only sampled.
  - novelty: LP duality for unavoidable sets is standard; the explicit exact witness is own work.
  - importance: The only rigorous method ceiling in the lower-bound track: pure point weights can never reach U, and the true crossing is probably about 4.639.
- **EXT-462-FIXED-CHARGE-CEILING** [method-limit] With the frozen, translated EXT461 weights at physical side A·4.62, one contained axis-parallel corner parent has charge 589,901,223 < M/17, so no parent-contained core can work
  - validity: Trivially valid (one exact charge evaluation plus monotonicity).
  - novelty: Own; trivial.
  - importance: Almost none. It only shows the frozen function is not a certificate at 4.62 and says nothing about re-optimised weights, sites or triples. Calling it a 'ceiling' overstates it. Useful side insight: the certificate is brittle, since a 2.1e-4 enlargement drops the corner charge to 59% of the threshold (heavy sites sit at wall-tuned positions).
- **WALL-SHADOW** [structural-lemma] Low-chord lemma: for a square of side A above a wall and 0 < h <= A/2, any point at height y <= h is within [h/(A-h)](h-y) horizontally of the chord at height h. Consequently disjoint, D4-equivariant wall-shadow augmentations of strict cores keep site/2-of-3 counting valid, and charge can be placed outside the parent.
  - validity: I checked the proof: the edge-slope argument (s/c <= h/sqrt(A^2-h^2) <= h/(A-h)) and the disjointness argument are correct.
  - novelty: Appears new (own); modest.
  - importance: A genuine, small, reusable tool for charging the wasted wall space next to tilted squares; never applied to a certificate.
- **WALL-SHADOW-462-CEILING** [method-limit] For the frozen 4.62 corner parent, every shadow augmentation lies in its wall extension E, whose charge equals the parent's charge (< M/17)
  - validity: Valid and trivial: the parent is axis-parallel and touches the walls, so shadows add nothing.
  - novelty: Own; trivial.
  - importance: None beyond EXT-462; the actual defect is site placement, not the charging rule.
- **CLEARANCE-TRANSFER** [infrastructure] If cores have uniform projection clearance g inside parents, a D4-invariant certificate at L extends to L+d whenever sqrt2·d < g
  - validity: Valid (elementary clamping argument).
  - novelty: Own; elementary.
  - importance: Nil: g = 1e-12, so d is about 7e-13. It is not used by EXT46198.
- **MY-TRIPLE-TEST** [method-limit] The 149/32 point-dual witness violates a 2-of-3 dual constraint: at the rational triple (14881/5000, 29263/10000), (5469/2000, 7439/2500), (7109/2500, 1953/625) the exact interior 'at least 2 of 3' mass is 1.1869·D > D
  - validity: Exact rational membership check (verify_triple.py). This is a negative result about transferring the ceiling, not a ceiling itself.
  - novelty: Own quick computation made for this review.
  - importance: Shows that no ceiling is known for EXT461-type (site + triple) charging. The repo's decision to stop re-weighting rests on frozen-function obstructions, not on a real ceiling.

## Strengths
- Validity discipline is high: exact rational/integer verifiers, independent second implementations, analytic rederivations, hash-pinned provenance. I found no error in L1, WP147, EXT461 or EXT46198.
- Attribution is honest: EXT461 is clearly labelled external, EXT46198's gain is stated exactly as 4447/499265000 and called small.
- A real software defect was found and repaired: the scanner's default A would shrink the centre domain, and it could be reused unsafely.
- WALL-SHADOW's low-chord lemma is a correct, clean new tool that allows disjoint charging outside the parent.
- Team B produced an exact, checkable pure point-weight ceiling witness (nu*(149/32) >= 17.087), which my independent check confirms. This is the single most informative negative result on the lower-bound track.
- The repo explicitly recognises that strict certificates cannot give s17 = U and that the near-U complement must be closed by other means.

## Weaknesses
- No literature search until day 3. WP147 and its heavy audit apparatus (WP-1, WP-2 repairs, three replays) reproduced a bound already below external results (T-032 4.613, Kleddamag 4.6198, both predating Sep 22).
- Net own contribution to the current universal bound is 8.9e-6, about 0.016% of the remaining gap; everything else is imported.
- The 'ceilings' admitted with full audit (EXT-462, WALL-SHADOW-462, CLEARANCE-TRANSFER) are trivial statements about one frozen weight function. The one meaningful ceiling (Team B's point-weight witness at 149/32) was left unreviewed and unadmitted, which inverts the priorities.
- The legacy nu*(4.64) witness data (cert_h464.json) was never archived, so that ceiling is unverifiable.
- The obvious next step for the charging track was never done: re-optimising sites, triples and cores at a larger L via column generation, or computing a dual (fractional family) ceiling for site + 2-of-3 charging. Team B's own threshold pilot at 1180/256 (below EXT461) failed. Stopping re-weighting was justified only by frozen-function obstructions.
- EXT46198 is a slack harvest: same data, a translated site pattern, a re-run sweep. Presenting it as an 'own global bound' inflates its significance, although the text does call it small.
- No attempt to add regional-capacity or k-of-m features (2-of-5, 3-of-5, known small-n packing numbers), which are exactly what the fractional dual witnesses exploit.

## Claims needing check
- Team B's nu*(149/32) >= 17.0869 witness (teams/team-b/runs/20260922-01/wpoint/witness/W1192_f3.json on origin/codex/team-b). I confirmed it with float-conservative independent code; an exact-rational second check and master admission are still missing.
- Legacy nu*(4.64) >= 17.0048: the witness data is missing and the depth bound was only sampled, so it is unverifiable as it stands.
- My finding that the 149/32 witness violates a 2-of-3 constraint (exact rational triple, mass 1.1869·D); worth a second look.
- The claim, implicit in the STOP gates, that further weight-based progress requires 'genuinely new information' has not been shown for re-optimised site + triple or k-of-m charging.
- The external bounds T-019 (459/100) and T-032 (461300/99999) and their dates come from a web summariser, not the repo, and should be confirmed from the primary jlevy/squares source.

# AREA: Adversarial red-team of the most consequential accepted claims: EXT46198, EXT461, WP147, F15, H16W105, CM9, C13-T135, C14-SI20-FULL, TRIANGLE-AREA, BOUNDARY-TRANSFER, FC1-RANK. Repo /Users/lucas/Documents/ChatGPT/maths/17squares at HEAD 8e161af9, read-only. All scratch work is in /private/tmp/claude-501/-Users-lucas-Documents-famora-QPR/2738d2bd-fe5d-4145-8fbd-47cb8c86561e/scratchpad/redteam/.

## Detailed summary
Method. For every target claim I read the statement in control/claims.json, the admission REPORT, and the proof or certificate description. Where it was cheap I re-derived the analytic proofs line by line (CM9, FC1-RANK, S2, the Delaunay/clipping part of BOUNDARY-TRANSFER, and the C13 lattice reduction). I re-ran the repo's verifiers in scratch copies, wrote my own independent checks, and confirmed afterwards with git status that the repo is unchanged.

Verification runner. `python3 verification/run_checks.py` FAILS at HEAD 8e161af9. It stops with `AssertionError: Pending master proof needs an audit dispatch: Z-STRIP-CAPACITY`, a bookkeeping assertion, before any arithmetic replay runs. So the README's green-CI claim is false at HEAD. I made a scratch copy with only that assertion turned into a warning. Everything then passes in 20.9 s: 705 hashes, 74 claims, 30 rational certificates, the CM9/chord replays, 49 construction exports above U, and the SI20 closed angle union. By its own scope statement this runner does not rerun the geometric sweeps.

Full replays I ran myself, all in scratch copies:
- F15 (xa_check.py, mode X): PASS; 36/36 classes; 755,924 exact Farkas leaves; per-class counts equal the master record; 129 s.
- H16W105 (independent own_h16w_verify.py --quartic): PASS; 113,923 leaves; 60,864 Bernstein quartic checks; 106.6 s.
- WP147 (independent wp_adv_check.py): VERIFIED; 864/864 tasks; 738,338 nodes; resumed=0; minimum closed-leaf excess 996/10^9 of W0 (very tight); 432 s.
- C13-T135, roots 1 and 2 of 8 (xc_cert.py fold/A, fresh): both CLOSED, 58,563 and 56,595 nodes, zero open leaves. Rejection statistics are identical to the archive.
- SI20 (7.7M leaves) and C13 roots 0 and 3–7: not rerun because of time and machine load.

EXT46198, independent checks:
- I wrote my own exact-integer/Fraction implementation of the per-row minimum core-charge sweep (scratchpad/redteam/mysweep.py).
- It matched the recorded minimum on 1,303 of 7,853 rows (16.6%): rows 0–453 plus a random sample across the whole range, including the argmin row 6237 (1000020517). There were zero mismatches.
- Separate structural checks: the 2,008 two-of-three triples are D4-invariant under the index map for the new container (0 violations); the budget is 16998427356 and 17·min exceeds it; the 7,853 half-angle rows are contiguous from 0 to at least √2−1; the core-in-parent containment margin, checked in floats, is at least 9.9998e-13.
- The analytic chain is sound: closed cores lie strictly inside disjoint parents; each site and each 2-of-3 triple is charged at most once; the centre domain uses the smallest half-extent, so it is conservative; charge is upper semicontinuous, so it suffices to check open cells; D4 reduction; scaling by A; compactness.
- Limitation: all three engines (primary JS, the team's Python kernel, mine) share the same reading of the external data. My implementation's slab counts equal theirs, so it is algorithmically the same sweep rather than a different method.
- Relevance: the weights, triples and 7,853 rows are unchanged from Kleddamag's external certificate. Only the container grows by about 8.9e-6. The gain 4447/499265000 ≈ 8.907e-6 is 0.016% of the remaining gap to U. The repo itself admits (EXT-462-FIXED-CHARGE-CEILING) that this function fails at 4.62: one parent against a wall has charge 0.59 of the needed threshold.

EXT461 is external. Kleddamag v1.0.0 (commit a499e2c) was public by 2026-09-21, and J. Levy's review is dated that day, one day before the project baseline of 2026-09-22. It was imported on 09-24, once the user allowed literature search. From the inherited L1 = 73/16 it closes 50.7% of the gap to U. The repo's contribution is audit and replay only. Consequence: WP147 (147/32, produced 09-23, a classical weighted-point certificate, valid by my replay plus a Monte Carlo local search whose minimum was 1.004·W0) was already weaker than public state of the art when it was produced. It now contributes nothing to the bound.

CM9: I re-derived the whole proof and rechecked every rational constant exactly. It is valid and fully analytic. Its mechanism works only for W up to about 1.14475 (tilt ≈ 9.03°), so 9° is essentially the method's limit.

FC1-RANK: the proof is correct (colour an interval graph, get a 5-chain, add wall insets). On E1 its bound is only 4.130, against U = 4.6755, so it is useless in E1's regime.

TRIANGLE-AREA: 450 random-restart penalty optimizations over three free squares found a minimum area of 0.49999997, always at aligned configurations (0,0),(1,0),(u,1). This matches the sharpness claim and ALIGNMENT-RIGIDITY; no counterexample.

BOUNDARY-TRANSFER:
- The metric-clipping lemma holds on 865k random triangles: minimum q = 0.50036, near squared sides (1,1,2).
- I evaluated the identity on E1 (rescaled to side V; 22 Delaunay triangles, b=10): E = 6.271, I = 0.391, B = −4.152, total 2.510 = |K| − (n − b/2 − 1).
- E1 has a hull edge of length 2.676. So the hull-only corollary does not apply, and the bookkeeping is dominated by one E-versus-B cancellation of about 4.
- The admitted per-triangle angle-cost bounds (1/52 for spread at least π/8, ε/164 otherwise) add up to only 0.29 over E1's 16 mixed-orientation triangles. The total waste to explain is U² − 17 = 4.86.

C13-T135: I read the lattice-hole reduction in full and found no gap. The closure is computational; my partial replay matches. C14-SI20-FULL: S2 re-derived correctly and the typing/pigeonhole closure read; the leaves were not replayed.

Coverage. The near-U exclusions are k ≤ 2 (F15); third width above 21/20 (H16W105); maximum tilt above 9° (CM9); k=4 with all four tilts at most 13.5° (C13); one constant-hole orbit of k=3 (SI20). Here k is the number of squares with unsigned tilt above 1/64 rad. E1 has k=7, with six tilts of 39.8° and one of 36.6°. No accepted class exclusion touches E1's regime or any k ≥ 5 class. RESULT_REVIEWS.json has 108 reviews: 1 global_bound (the 8.9e-6 gain), 8 partial_theorem, 35 proof_ingredient, 15 method_obstruction, 16 no_demonstrated_gain, 27 verification.

No fatal or serious validity error was found in any of the 11 claims.

## Results
- **EXT46198** [global-bound] Every packing of 17 unit squares has side > 23099/5000 = 4.6198 (strict, all rotations).
  - validity: Valid as far as I could check; no defect found. The analytic chain is sound (strict inner cores of disjoint parents, one charge per site or 2-of-3 triple, conservative centre domain, check on open cells, D4 reduction, compactness). My own exact implementation matched 1,303/7,853 row minima including the argmin row 6237 (1000020517), with 0 mismatches. Triple D4-invariance: 0 violations; budget and 17·min > M confirmed; rows contiguous over [0,√2−1]; containment margin ≥ ~1e-12. Caveat: every engine shares one reading of the external data.
  - novelty: Essentially none. External weights, triples and row catalogue (Kleddamag/Guzhou/Levy/Mira); only the container is enlarged and the sweep rerun. This harvests slack in an external certificate.
  - importance: Negligible. Gain 8.9e-6 is 0.016% of the gap. The same frozen function is provably stuck below 4.62, so this route has no future without new weights or new multi-body information.
- **EXT461** [imported-external] s17 > 461300/99853 ≈ 4.619791.
  - validity: Plausibly valid: same method as EXT46198, and the repo has complete independent replays. Not peer-reviewed; AI-assisted external work (Codex per the source). No defect found.
  - novelty: Not the project's work. Public by 2026-09-21, before the project started 09-22.
  - importance: It is the real current lower bound: 50.7% of the L1→U gap. Its method has a documented ceiling near 4.62 for the frozen function.
- **WP147** [global-bound] s17 ≥ 147/32 = 4.59375 via 1,848 weighted unavoidable points.
  - validity: Valid. My fresh independent-checker replay: VERIFIED, 864/864 tasks, 738,338 nodes, resumed=0, identical to the master record. My Monte Carlo/local search found minimum weight 1.004·W0 ≥ W0. Margin is tiny (minimum excess 996 on W0 = 1e9). The earlier WP-1/WP-2 verifier defects were real but do not touch the fresh traversals.
  - novelty: Classical Stromquist-type method; new certificate only.
  - importance: None today. It was dominated at creation by the public EXT461.
- **F15** [complete-class-exclusion] At L ≤ 11689/2500 at least three unsigned tilts exceed 1/64 rad (k ≤ 2 excluded).
  - validity: Replay reproduced: PASS, 36/36 classes, 755,924 Farkas leaves, counts identical, 129 s. The W1–W5 derivations read correctly. The risk is foundational: it rests on TKPG/TA1, audited only before migration ('not newly audited during migration'). That audit found and repaired a statement gap in lem:gaps (missing E ⊂ [0,L]). Completeness of the 36 classes is argued analytically (JX.md §3), not by the checker.
  - novelty: New as a specific computer-assisted theorem; technique is Stromquist/Bentz-style lattice/token pinning.
  - importance: Low. It closes the near-axis regime, which is far from E1 (k=7).
- **H16W105** [partial-class-exclusion] At L ≤ V, 15 squares of width ≤ 21/20 plus one arbitrary square leave no free open disk of radius 1/2; hence third tilt > 2.9415°.
  - validity: My replay of the independent verifier: PASS, 113,923 leaves, 60,864 quartics, 106.6 s. The grid-point argument (every narrow interior contains a point of every tight-by-loose grid) is sound. The reduction from 17 squares is correct. The threshold 2·atan((20−√359)/41) = 2.94157° was checked.
  - novelty: New instance of the unavoidable-grid-point method.
  - importance: Low. A weak necessary tilt condition.
- **CM9** [partial-class-exclusion] At L ≤ V some width > 2289/2000, hence some tilt > 9°.
  - validity: Fully verified by me. Every step re-derived (5-chain, chord profile, 4-line mass lemma, pinned-profile concavity) and all rational margins recomputed exactly (surplus B−(4V−14) = 0.0544). The mechanism only works for W in about [1.121, 1.1448], so 9° is at the method's edge.
  - novelty: Likely new, elegant, elementary.
  - importance: Low directly; the adaptive probe-line chord-mass technique is reusable.
- **C13-T135** [partial-class-exclusion] No packing at L ≤ V with exactly four tilts > 1/64 rad, all ≤ 13.5°.
  - validity: Analytic reduction read in full; no gap found. The lattice-hole budget of 3, zero-count phase sets, bijection to the corners of D, and the 0.9° lower bound are all correct. Two of eight roots replayed fresh by me: CLOSED with identical node and rejection counts. Floats only propose witnesses; rejections are recomputed exactly. The other six roots were not replayed by me.
  - novelty: New computer-assisted partial theorem.
  - importance: Low-moderate. The lattice-hole mechanism is the most reusable idea, but it degrades at large tilts; k=4 above 13.5° is open.
- **C14-SI20-FULL** [partial-class-exclusion] No k=3 packing at L ≤ V with constant hole set in orbit si20.
  - validity: S2 separation re-derived; correct. The typing and the 3-squares-into-2-cells pigeonhole closure are logically sound. The 7.7M-leaf certificate was NOT replayed by me.
  - novelty: New narrow computational result.
  - importance: Very low. One orbit of one k-class; si12, si4 (not admitted) and moving-hole classes of k=3 remain.
- **TRIANGLE-AREA** [structural-lemma] Three interior-disjoint unit squares with pairwise centre distances ≤ √2 have centre-triangle area ≥ 1/2 (sharp).
  - validity: Consistent with my numerics: 450 random-restart constrained optimizations reached a minimum of 0.49999997, only at aligned (0,0),(1,0),(u,1). The ports lemma and the Heron reduction were checked. The eight-branch exclusion was not re-derived in full.
  - novelty: Probably a new small lemma; in the style of Fejes Tóth/Delaunay arguments.
  - importance: A local-density ingredient only; gives nothing by itself (the counting consequence reduces to the area bound).
- **BOUNDARY-TRANSFER** [structural-lemma] Delaunay identity |K| = n − b/2 − 1 + E + I + B with E, I ≥ 0; hull-only and wall-frame corollaries.
  - validity: Correct. Clipping identity q = N/(16Δ) verified; random test gives min q = 0.50036. Empty-circumdisk argument gives I ≥ 0. Evaluated on E1: E = 6.271, I = 0.391, B = −4.152, identity holds.
  - novelty: A neat Pick/Oler-style identity; possibly new for squares.
  - importance: Framework only. On E1 it is dominated by a cancellation of about 4 between E and B from one hull edge of length 2.676. Admitted angle-cost bounds recover only about 0.29 against U²−17 = 4.86. The coarse application gives only n ≤ L².
- **FC1-RANK** [structural-lemma] For N ≥ 17 squares, L ≥ 2 + 1/w(1) + 1/w(2) + 1/w(3).
  - validity: Proof verified line by line; correct.
  - novelty: Elementary; re-integration of an existing five-chain argument.
  - importance: Low. On E1 it gives 4.130 against 4.6755; it only bites when the top three widths are below about 1.12.
- **RUN-CHECKS-HEAD** [infrastructure] verification/run_checks.py at HEAD 8e161af9.
  - validity: Fails: AssertionError 'Pending master proof needs an audit dispatch: Z-STRIP-CAPACITY' before any replay. With that assertion made non-fatal, all checks PASS in 20.9 s. Bookkeeping defect, not a mathematical one.
  - novelty: n/a
  - importance: None; process hygiene.

## Strengths
- Accepted claims appear mathematically valid. Every replay I ran matched exactly: F15, H16W105, WP147, C13 roots 1–2, and 1,303 EXT46198 rows by an independent implementation. Every analytic proof I re-derived held (CM9, FC1-RANK, S2, clipping/Delaunay identity, C13 lattice reduction).
- Careful handling of closed versus open sets, boundary contact, strict margins, D4 reduction and signed versus unsigned tilts. I found no quantifier or scope error in the eleven claims.
- Exact rational or interval arithmetic throughout. Floats only nominate witnesses, and rejections are recomputed exactly.
- Honest self-assessment in the repo. It says explicitly that EXT461 is external, that the gain is tiny, that E1 (k=7) is untouched, and it documents obstructions.
- Documented method ceilings (EXT-462, COREBAR/JOINT/CENTRE-STAR/CORE-BUDGET, AREA-M1X-S) are valuable negative information.
- Several clean, reusable mechanisms: the chord-mass probe lines of CM9, the lattice-hole budget of C13, the five-chain lemma, and the Delaunay/clipping identity.

## Weaknesses
- The global lower bound is almost entirely external. EXT461 was public before the project started; the project's own net contribution to the bound is 8.9e-6 (0.016% of the gap), obtained by rerunning the external certificate in a slightly larger container.
- WP147 was obsolete at birth, because external work was not searched until day 3.
- All class exclusions sit in small-tilt / few-tilt regimes (k ≤ 2; k=3 fragments; k=4 up to 13.5°). E1's regime (k=7, tilts near 40°) and every k ≥ 5 class are untouched by accepted exclusions. No reduction shows that the other classes shrink.
- The structural lemmas (TRIANGLE-AREA, BOUNDARY-TRANSFER) have no quantitative bite. On E1 the decomposition is dominated by a boundary cancellation of about 4, and admitted angle-cost constants are roughly 15× too small.
- There is no LP-duality or fractional-packing ceiling for weighted-point methods (APPROACHES.md says 'No audited numerical method ceiling'), even though this family produced every global bound so far.
- No rigorous local-optimality (stress/rigidity) certificate for E1 is admitted (ISC is still a candidate). Any optimality proof needs one.
- Very heavy process overhead (commit pins, receipts, queue revisions) relative to mathematical content. Of 108 reviews, only one changed the bound.
- F15 depends on pre-migration TKPG/TA1 audits that were never re-audited and already needed a statement repair.
- C14-SI20 and six of eight C13 roots were not independently replayed by me.

## Claims needing check
- C14-SI20-FULL: full 7.7M-leaf replay (sk_verify.py, both shards) and the typing completeness argument (18 types per square).
- C13-T135: the remaining six roots, especially root 6 (715,513 nodes). I replayed only roots 1 and 2.
- EXT46198 / EXT461: the remaining 6,550 rows by an algorithmically different method (e.g. explicit cell enumeration or interval subdivision), and exact rational re-verification of all 31,412 core-containment inequalities. My float check only showed margins ≥ 1e-12.
- TKPG/TA1 foundations underlying F15: fresh non-author audit, since they are marked 'not newly audited during migration'.
- TRIANGLE-AREA eight-branch analytic exclusion (sections 3–6 of TRIANGLE_PORTS.tex). I only tested it numerically.
- E1/U: independent exact reconstruction of Bidwell's configuration realizing the degree-18 root. The repo only verifies a rational packing at V > U.
- Kleddamag's external interpretation of the 2-of-3 threshold budget and site catalogue, which every replay shares.