<!-- Materialized by the Team A spawner from the worker's structured final output (wf_0c3b2d97-ce7). -->

# Result: interaction

Status: **theorem**

## Relevance (spawner, per control/RESULT_REVIEW.md; master assigns the final category)

- **Validity stage:** independently audited candidate (xaudit-interaction: all 3 claimed statements SOUND, with wording/labelling notes N1-N5). Not master-reviewed.
- **The named missing interaction (P2):** Lemma ATC, "anchored token chord", is PROVED and count-independent. A near-axis square is one physical unit square. On every axis line through its core it occupies an open chord of length >= 1 that contains the core chord, moves rigidly between parallel lines (slope < 1/63), and is disjoint from every other chord on that line.
  - The R14^X14 relaxation (C14) keeps only cores of side s and chains, and R2M (C13) keeps line floors without anchoring. Both drop this identity of the token as one rigid physical square across lines.
- **Exact gain against the ACCEPTED scopes:** no new excluded set of positive measure. Its value is as a proof ingredient.
  - ATC(a) exactly cuts all 23 committed C14 relaxation witnesses and the C13 HOME witness W-H. Coupled deficits are 0.0069-0.0129, against relaxation slacks of about 1e-4.
  - The T-only ATC model is exactly empty at the si12 same-cell 0102 tilt point, where the old coupled relaxation had a witness. This is new at the point level.
  - It also re-derives the accepted C14-O20-POINT instances by a different mechanism.
  - All tilt-point exclusions are measure-zero. They are conditional only on Lemma ATC plus accepted C14-FOUND typing.
- **Controls:** the nine actual 16-square cross-pair packings satisfy ATC in every form (O1; cross pairs need the 17th square). E1 (k = 7) satisfies ATC, where it is ACTIVE and nearly tight: 24 TS2 instances, minimum margin 0.0062. ATC therefore cannot exclude E1's class, and whether anchoring helps K_7 below U is open.
- **Applicability:** k = 3 (C14 si12, si4, si138 same-cell pairs), k = 4 (C13 HOME core-free, and C13 moving as a p3fold test), and k >= 5 verbatim, as a necessary condition only.

**Comparison with SI20FD (A-014 rev 3 request).**
- SI20FD (runs/20260924-01) excludes the si20 cross multisets. It uses a free open half-unit disk (the third T square's inscribed disk) against 16 bodies, with exact Farkas trees over disk-centre boxes. Its information is the THIRD exceptional square's interior as an obstacle-free region.
- ATC's information is different: each near-axis TOKEN is one rigid chord across all lines through its core. SI20FD's rows use cores and clearance rows, but not rigid token chords.
- They are complementary. SI20FD needs a 17th body (a disk). ATC acts inside the 16 plus the T squares and is satisfied by 16-square packings.
- Neither alone gives k = 7 coverage. A combined consumer (ATC anchoring inside the free-disk rows) is a possible later step, but it is NOT proposed now. The F1 repair-or-reject gate for fd code stays in force.

- **Proposed contribution category (conditional):** proof ingredient in task P2 (Fortschritt in Aufgabe P2). Candidate, independently audited.
- **Remaining gap:** no class, box or bound is closed. si12, si138, C13 HOME and K_7 below U all remain.
- **Proposed decision:** one gated pilot, the one the worker proposed.
  - Target: the T-only ATC model on tilt BOXES for the si12 same-cell pair (0102,0102; -,-).
  - Region: a strip of width 1/16 in m around the witness tilt.
  - Budget: boxes >= 1/256, <= 2 CPU-h, 2 processes.
  - Stop condition: failure at width 1/256, with no escalation.
  - Scale to the six same-cell types only after the strip is covered.

## Report

REPORT (the harness refused report-file writes, so this is the full REPORT text for the spawner to materialize). Worker: interaction, Team A run 20260924-08, A-20260924-014 part 2. Dir: teams/team-a/runs/20260924-08/interaction/.

Domain: admissible packings of 17 closed unit squares with disjoint interiors in [0,L]^2, L<=V=11689/2500 (treated in [0,V]^2); contact allowed; open chords. Near-axis means unsigned tilt <=1/64; the core is the centred open axis-parallel square of side s=3937/4000.

## Bounds
No change: 461300/99853 < s_17 <= U. G is unresolved. No class, tilt box or job is excluded.

## New covered sets or proof ingredients
**Named missing interaction.** A near-axis square (token) is ONE physical unit square. On every axis line through its core it occupies a chord of length >=1 that contains its (guaranteed) core interval. That chord moves rigidly between parallel lines (slope <1/63). It is stacked against the walls, the other tokens and the T chords on the same line. The current models drop this:
- R14^X14 keeps cores of side s, W2 chains with sigma0=1-d/64, windows only on 4-covered lines, and pokes at component ends.
- R2M (C13) keeps line floors without anchoring.

1. **Lemma ATC (PROVED, count-independent, LEMMA_ATC.md s1).** Let A be near-axis with signed tilt tau and l_t a vertical line meeting its open core. The chord of A on l_t is (y_B(t), y_B(t)+1/cos tau). It contains the closed core chord, has length >=1, has closure in [0,V] and is disjoint from all other chords. y_B is affine with |slope| = |tan tau| <= 128/8191 < 1/63. Exact facts used: F1 flat zone 8063/8192 > s; F2; F3 s(1+1/64) < 1.
   Corollaries:
   - ATC(a): anchored line packing, T-only range form with Fix / slider ranges. Exact counting certificate: B+r <= e and B+r-1 <= g_r on one free component.
   - ATC(b): probe form, any number of near-axis squares; the anchors are the probe points.
   - TS2: rigid token sandwich, inf(T' at t') - sup(T at t) >= 1 - |t-t'|/63.
2. **Witness cuts (COMPUTED_RIGOROUS; each certificate re-checked by an independent vertex chord routine and counting check).**
   - ATC(a) cuts all 23 committed C14 witnesses (the c14r2-merge witness controls) and the C13 HOME witness W-H, each on at least one band line (out/apl_certs.json).
   - Deficits: coupled witnesses 0.0069-0.0129, against relaxation slacks of about 1.5e-4-6.3e-4; decoupled 0.52-0.70; W-H 0.148.
   - TS2 alone cuts 7 of the 23 (si111 x2, si120 tri_01, si155 x4) and W-H (margin -0.2413).
3. **Task 1 anatomy (exact).**
   - si12 coupled 0102-0102 mm: on x=245469/125000 in C_1, the tokens (1,0),(1,1) must fit under T0's chord bottom 1.98913...; that needs 2 (deficit 0.010869). The relaxation needs only iota+sigma0+s=633787/320000=1.98058, which the witness meets. Mutation M1 (chords of length s) makes the line feasible. At its own cores: open cores 00/11 overlap by 0.717x0.723; the junction pair 02/11 overlaps by 0.0079x0.0158; S1 fails on 16 pairs.
   - si111 tri_01: on x=432493/250000, tokens (1,1),(1,2) must fit between T0 and T1 in a component of length 1.311 (deficit 0.689). TS2: the column-0 row slider (one square serving two cells) lies between T0 and T1 with gap 0.99589 at x->s.
   - C13 W-H: token (0,1) must fit in a component of length 0.852 on x=245469/250000 (deficit 0.148).
4. **T-only tilt-point exclusions (COMPUTED_RIGOROUS, CONDITIONAL on C14X typing rows and Fix; LEMMA_ATC s5b, claim_tp.json).** The model {typing box, single-square ATC(a) on 41 rational lines per band and axis, exact T-T separation} has 4 centre variables and no cores. It is empty at:
   - the si12 same-cell 0102 tilt point m=497689/1280000 (both squares), all sign classes. This is new: the committed coupled witness is a point of the coupled R14^X14 there.
   - all eight C14-O20-POINT si20 instances (cells 0101 and 0202). This re-derives an accepted result with a different mechanism, without S1 or W+ boxes; ORBIT20 had W+ failing on pm/mp.

   Checks: tp_check PASS (per-point greedy and exact separating-axis check); tp_negcontrol PASS (the actual T centres of the nine cross-pair packings are never refuted); w14_check PASS (own recomputation of the live components).

## Obstructions
- **O1.** The nine actual 16-square cross-pair packings satisfy ATC in every form (packings verified exactly by my own SAT check). No ATC consequence closes cross pairs; the 17th square is needed there. The control exact_pp_rplus has a 'T' with m=1/128, i.e. tilt <1/64.
- **O2 (E1, k=7).** E1 at V (Team B exact, sha256 80517f41...) satisfies all forms: 0/598 lines violated, 968 probe lines feasible. ATC is ACTIVE there: 24 TS2 instances, including tokens between tilted squares (E10 between E7 and E0), with minimum margin 0.0062. It cannot exclude E1's class. Whether anchoring turns the known tight line counts at E1 into a k=7 exclusion is OPEN.
- **O3.** TS2 is inapplicable on the grid to the 11 constant witnesses (no token between two T chords). Their defect is wall stacking, which ATC(a) sees.
- **Retraction.** A sparse (88-line) float suggestion that the si12 T-only model is feasible was wrong; exact dense re-checks refuted it, and item 4 now proves emptiness at the point. HOME: sparse zero-residual points were also refuted; a bounded ranked dense search found best residual 0.064 (HEURISTIC only).

## Verification / infrastructure
- Replay from the directory with /opt/homebrew/bin/python3:

  | command | expected |
  |---|---|
  | ts_proofcheck.py | TS PROOFCHECK PASS |
  | w14_check.py | W14 CHECK PASS |
  | apl_cert.py | 24 of 24 cut |
  | ts_witnesses.py | 7 of 23 |
  | atc_controls.py | ATC CONTROLS PASS |
  | anatomy_w1.py | the si12 junction/S1 facts |
  | tp_point.py -1 -1 / 1 1 / 1 -1 | TP POINT EXCLUDED |
  | zsh out/run_tp_general.sh | 7 x TP GENERAL EXCLUDED |
  | tp_check.py 300 | PASS |
  | tp_negcontrol.py | PASS, about 10 min |

- Hashes: out/SHA256SUMS.txt. Own code, standard library, Fractions. No producer checker was imported. Discovery code is under disc/ (README: never evidence). At most 2 processes were used.
- A harness bug (a sub-1/64 control square counted as both token and obstacle) was found and fixed; there was no lemma failure.

**Parent obligations.**
- C14 si12 L2 residual: Route A (c14r3-si12 singles) reduces si12 to six same-cell pair types. si4 {a,h,h}/{c,h,h} and si138 (E-E) are also same-cell pairs in a fixed hole. The T-only ATC point method is the direct tool for these.
- C13 HOME: R2M is silent there; ATC(a) with Fix is core-free.
- C13 moving: ATC(b) as a p3fold test.

**Extension to k>=5.** ATC and ATC(b) hold verbatim. They are active and near-tight at E1, so they are a necessary ingredient, not an E1-class exclusion.

**Pilot (proposed only; experiment gate).**
- Target: (0102,0102;-,-) of si12 over tilt boxes, T-only.
- Added information: ATC(a).
- Cheap rejection: done.
- Limit: a strip of 1/16 in m around the witness tilt, tilt boxes >= 1/256, <= 2 CPU-h, 2 processes. Chord enclosures use K2 inner squares; T-T uses interval normals.
- Success: the strip is covered.
- Scale: only then, to the six same-cell types.
- Stop: failure at width 1/256.

## Exact statements

- **TEAM-A-R08-ATC (Lemma ATC)** [PROVED] (All admissible packings at L<=V=11689/2500, any number of near-axis squares; closed squares, disjoint interiors, contact allowed, open chords. The range forms use the Fix and slider ranges of C14-FOUND, or Fix for constant patterns of any k.): Let A be a square with unsigned tilt <=1/64 (signed representative tau) in an admissible packing at L<=V, and l_t={x=t} with |t-C_x|<s/2. The chord of A on l_t is (y_B(t), y_B(t)+1/cos tau). It contains the closed core chord [C_y-s/2, C_y+s/2], has closure in [0,V] and is disjoint from every other square's chord. y_B(t)=C_y+(t-C_x)tan tau-1/(2cos tau), with |tan tau|<=128/8191<1/63. The transposed statement also holds. Corollaries: ATC(a) (anchored line packing, T-only range form, counting certificate), ATC(b) (probe form), TS2 (inf(T' on l_t') - sup(T on l_t) >= 1-|t-t'|/63 when T is below and T' above the core).
  Replay: /opt/homebrew/bin/python3 ts_proofcheck.py
- **ATC-CUTS** [COMPUTED_RIGOROUS] (The T data of the committed witness files (centres, m, signs). Token ranges: Fix, or w14_patterns token kinds for moving orbits.): Each of the 23 committed C14 relaxation witnesses (c14r2-merge witness controls: si12 coupled, si20 x10, si111 x2, si120 x6, si155 x4) and the C13 HOME witness W-H violates ATC(a) (T-only range form) on an explicit rational band line. Each has an exact counting certificate (deficits 0.0069-0.70), re-checked by an independent vertex chord routine and counting check. TS2 alone cuts 7 of the 23 and W-H.
  Replay: /opt/homebrew/bin/python3 apl_cert.py; /opt/homebrew/bin/python3 ts_witnesses.py
- **TEAM-A-R08-ATC-TP (tilt points)** [CONDITIONAL] (C14^c(H) for H={(0,1),(1,2)} and H={(1,1),(2,2)}, at pinned tilt points only (measure zero), L<=V.): The T-only model {C14X typing box, single-square ATC(a) on 41 rational lines per band and axis, exact T-T separation} is empty at: (i) si12, both T in cell 0102, m=497689/1280000 twice, all sign classes; (ii) si20, both T in cell 0101 or 0202, at the eight C14-O20-POINT instances (m=(8490713/25600000,1828193/5120000) with ++/--; m=2163319/6400000 twice with +-/-+). Hence no admissible packing in C14^c(H) has such a T pair.
  Replay: /opt/homebrew/bin/python3 tp_point.py -1 -1; zsh out/run_tp_general.sh; /opt/homebrew/bin/python3 tp_check.py 300; /opt/homebrew/bin/python3 tp_negcontrol.py
- **ATC-CONTROLS** [COMPUTED] (Finite line and phase grids: a consistency check of the implementation, not a proof.): E1 at V (Team B exact rational, verified as a packing) and the nine actual 16-square cross-pair packings (verified exactly) satisfy ATC(a) with actual anchors, the range form (cross pairs), ATC(b) (E1, 968 probe lines) and TS2 on the tested line grids. ATC is active in E1 (24 TS2 instances, minimum margin 0.0062). Mutations M1-M3 are detected.
  Replay: /opt/homebrew/bin/python3 atc_controls.py
- **HOME-TONLY-HEURISTIC** [HEURISTIC] (Float discovery only.): For the C13 HOME class with the accepted rank restrictions (t1>=28, t2>5.79, t3>2.94 deg), a bounded dense-line float search of the T-only ATC(a) model found no feasible point (best residual 0.064). Earlier sparse-line zero points were refuted by exact re-checks.
  Replay: cd disc; /opt/homebrew/bin/python3 flt_home_dense.py 11 900

## Remaining gap

- No class, tilt box, job or bound is closed. The tilt-point exclusions are measure-zero.
- Closing si12 (via Route A, six same-cell pair types), si4 {a,h,h}/{c,h,h} and si138 (E-E) needs the T-only ATC method on tilt boxes. That requires chord enclosures over tilt intervals and interval normals; this is the proposed pilot. It also depends on C14X typing and, for moving orbits, on slider ranges.
- The C13 HOME class needs an exact T-only (or core) certificate; only heuristic evidence exists.
- Cross pairs need the 17th square.
- E1's class (k=7) is untouched: ATC is satisfied and active at E1, and whether anchoring helps below U is open.

## Adversary should attack

1. Flat zone (F1) and rigidity (F2): every vertical line meeting the open core crosses only the two near-horizontal edges for all |tau|<=1/64, and the chord is exactly the open segment between them.
2. Range-form anchors: G=[Q1,Q0+s] lies in the closed core chord for every admissible q. The closed-band slider ranges. Lines strictly inside the guaranteed strips.
3. Counting certificate: component containment of J (a closed interval whose interior misses the open chords); order of the J's; the bound B=max(f,h_1-1).
4. Tilt-point method:
   - convexity of the lower chord boundary and concavity of the upper, so extremes lie at the offset ends;
   - boxes skipped when the chord may be empty;
   - slot characterisation E_i/S_i (tokens under the chord form an initial segment);
   - dropping the other T square;
   - SAT thresholds 1/2+h_other(n) for different orientations (pm);
   - closure of the conflict-driven refinement.
5. The typing box from C14X B2/B3 and the live components (recomputed in w14_check.py). Whether typing is inside the accepted C14-FOUND scope.
6. Witness data conventions: sign gives orientation sigma*t with frame (c, sigma*a); the coupled witness lists T centres first.
7. The si20 instance data match C14-O20-POINT exactly (cells, tilts, signs; pm covers mp only by label exchange at equal tilts).
8. No heuristic is used as evidence. The sparse-line float claims were retracted.
