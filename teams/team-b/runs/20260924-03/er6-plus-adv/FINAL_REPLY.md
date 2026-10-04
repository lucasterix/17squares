# er6-plus-adv — final reply

Provenance: transcribed by the Team B spawner from the final reply of `er6-plus-adv` (wave-8 workflow `wf_d3ec02fa-87e` (queue revision 8, 2026-09-24)); report `.md` writes are blocked for subagents. The full audit is `AUDIT.md`.

# ER6PLUS-ADV: final reply to the spawner

## Summary (`er6-plus-adv`, audit of TEAM-B-R03-ER6PLUS)

ER6PLUS holds as stated. I found no load-bearing objection; the only repairs are four wording nits (W1–W4) about scope. My own exact checker reproduces all 13 cases. `python adv_check.py all` ends with `ER6PLUS-ADV ALL PASS` (about 65 s), and `python adv_check.py explore` takes about 145 s. No git mutations, no external sources, and none of the producer's, master's or er6-audit's code was imported.

**Per-item verdicts:**
1. **Counting: SOUND.** Only the eleven near-axis squares contribute cores; the designated squares only contribute the fixed inner squares K_i.
   - A square in N_i has sin τ ≥ 35340548118447/60026855893120 ≈ 0.5887 > 1/64, so it can never be one of the eleven. This point is load-bearing.
   - The neighbourhoods are pairwise disjoint: reference centres differ by at least 35851237/50000000 ≈ 0.717 > 2ρ.
   - Ignoring the sixth obstacle and the seventeenth square is legitimate: the argument uses only the |T|+11 named squares, and extra squares only add constraints.
2. **Uniform hypotheses: SOUND,** all recomputed exactly.
   - 15/16 inner square: the worst corner bound is 0.490253 (label 7), below 1/2. 2100 exact random samples gave no failures.
   - 64/65 core: the constant is tight, b(1+1/64) = 1, which is allowed.
   - Forbidden octagons: I built them as hulls of the 16 vertex sums. Their support values match the producer's formula, and a 3024-point separating-axis test agrees with the open-octagon rule.
   - Strips and projections: strip coverage, closed-strip projections, point and segment pieces, greedy counts and phases all check out.
   - Lemma 8: I checked the proof, and it is no longer load-bearing.
   - Horizontal row {5,7,8,13}: I computed it directly with horizontal strips, without the reflection, and it agrees.
3. **Sets and capacities: SOUND.** The seven Theorem A sets are exactly the er6-audit observation, with the same phases. All 13 bounds are 10 with the claimed capacity vectors. My projections and greedy points equal the producer's exactly on all 53 strips, and the master's ER6 data exactly on all 22 strips.
4. **Controls and mutations: SOUND.**
   - The ten E1V axis centres lie inside every projection, so no phase or direction can give less than 10.
   - The ρ thresholds match the producer's in all 13 cases. The four low-slack sets still give 10 at ρ = 1/124.
   - Dropping a label only raises bounds; the open-strip and contact-forbidden variants still give 10.
   - The discovery scan finds the same 25 subsets as the producer.
5. **Scope wording: SOUND-WITH-REPAIR (wording only).**
   - W1: the sentence "a packing in D_T has 11–14 near-axis squares" is empty, because D_T has been proved empty.
   - W2: "every bound is sharp" means sharp for the strip-capacity method, not for packings.
   - W3: "three or four obstacles suffice" means the six listed sets only.
   - W4: "first exceeds 10 at ρ = 1/120" is a grid statement; the true threshold is in (1/124, 1/120].
   - Provenance: the producer's directory is uncommitted, so I pinned it by sha256; cite the commit once it exists.

**How the checker is independent:** it has three independent paths.
- **Method C:** writes the free centre set exactly as a union of closed convex pieces.
- **Method S:** a critical-height sweep.
- **Probe:** a separating-axis test against the actual inner squares, on 67,873 centres plus 196 heights inside projection gaps.

**Not covered:** there is still no reduction from all packings to these neighbourhoods, and no global quantity changes. E1 and E1V are not excluded: each has exactly ten near-axis squares, checked on the 60-digit E1 data.

**Recommendation:** Theorem B has the same proof status as Theorem A. Promoting it is the master's decision.

**Files** (in `C:\Users\Lucas\Documents\Programmieren\17squares-team-b\teams\team-b\runs\20260924-03\er6-plus-adv\`):
- AUDIT.md
- adv_geom.py, adv_check.py
- adv_out_main.json, adv_out_lemma.json, adv_out_probe.json, adv_out_mutations.json, adv_out_explore.json
- adv_mutations_log.txt, adv_explore_log.txt
- checkpoint.json

---

# AUDIT: TEAM-B-R03-ER6PLUS (non-author adversary `er6-plus-adv`)

- **Audited claim:** TEAM-B-R03-ER6PLUS. Family: centre-capacity / robust obstacle erosion, strengthening master ER6.
- **Producer:** Team B `er6-plus`, queue task B-20260924-006 rev 2.
- **Audit object:** the files in `teams/team-b/runs/20260924-03/er6-plus/`. The directory is uncommitted (`producer_commit: null`), so it is pinned by the sha256 of the working copies (all LF):
  - `ER6PLUS.tex` 1197718f1d2d9eec17a9d6777f859eca039f30b5fa848eead326cfd87864fe94
  - `erp_kernel.py` cca7f1d030e2e59612bbb383d92ce7ec571d01b940728a0ef5be5893d72ea7fb
  - `erp_check.py` 0eb290264c5eecc4aac6b77ffb67e0b310fc1346409c40e9b4ed23dd8484d23e
  - `claim.json` 10181e4402603fdf915caa69f16ca999b72097d6e169b5112a8bc059980d6288
  - `out_main.json` e29a6fab3a500d6643947e3c58c00d8b788e81621a738d09f724f992c154d373
  - Branch head at audit time: d7cda02. The spawner should cite the commit that adds these bytes.
- **Input:** `research/master/new-routes-20260924/inputs/e1v.json`. Its sha256 is 80517f41…ddbddc70, equal to `git show 1184c11:…` and to `lp-branch/e1_rational_at_V.json`.
- **Auditor independence:** I did not author ER6PLUS, ER6 or the ER6 audit. My checker (`adv_geom.py`, `adv_check.py`) was written from scratch for this audit. It imports no producer, master or er6-audit code. Producer and master JSON files are read only as data, for equality comparison. I read `erp_kernel.py` for review before writing my own code.
  - My method C (a convex-piece decomposition) differs from the producer's W and H. It belongs to the same class as the master's "polygon subtraction".
  - My method S (a critical-height sweep) belongs to the same class as the producer's H.
  - The horizontal row is recomputed directly with horizontal strips, with no reflection.
  - Independence is of authorship. It is not a claim that an arithmetic kernel replaces the analytic audit below.

## Verdicts

| # | Item | Verdict |
|---|------|---------|
| 1a | Eleven ADDED near-axis cores; designated obstacles not counted as cores | SOUND |
| 1b | No double counting (designated squares not near-axis; N_i pairwise disjoint) | SOUND |
| 1c | Ignoring the sixth reference obstacle and the seventeenth square | SOUND |
| 2a | Inner-obstacle lemma (15/16), per obstacle | SOUND |
| 2b | Core lemma (64/65 for tilt <= 1/64) | SOUND (the constant is tight: b(1+1/64) = 1) |
| 2c | Open Minkowski forbidden octagons (Lemma 5) | SOUND |
| 2d | Half-open strips, closed-strip projections, points/segments kept (Lemma 6) | SOUND |
| 2e | Greedy capacity (Lemma 7) | SOUND |
| 2f | Boundary-witness projection (Lemma 8) and its implementation | SOUND. Not load-bearing after this audit, because two independent mechanisms reproduce every projection. |
| 2g | Horizontal row {5,7,8,13} via diagonal reflection | SOUND (recomputed without reflection) |
| 2h | Phases and strip coverage | SOUND |
| 3 | The exact seven Theorem A sets and their capacities; six Theorem B rows | SOUND (all 13 bound = 10, capacity vectors as claimed) |
| 4 | Controls and mutations | SOUND (reproduced, expected directions) |
| 5 | Scope wording (no universal reduction; E1 not excluded) | SOUND-WITH-REPAIR (wording nits W1–W4 only; no load-bearing change) |

No FALSE, OVERSTATED or INCOMPLETE item was found. No load-bearing objection remains.

## 1. Counting

**Setting.** D_T(L) is the set of admissible 17-square packings in [0,L]², L <= V, that have a square in N_i for every i in T and at least eleven squares with unsigned tilt <= 1/64. N_i is the ρ = 1/128 componentwise box, around the E1V reference, of the centre and of some frame representative.

**1a. Added cores.** Theorem A and Theorem B use exactly these squares:
- one square Q_i in N_i for each i in T (|T| squares);
- eleven near-axis squares P_1, …, P_11.

Only the eleven P_j contribute cores. Each C(P_j) is an axis-parallel square of side 64/65 inside P_j. The Q_i contribute only the fixed inner squares K_i, which lie inside Q_i. The capacity bound counts core centres in E_T and nothing else. So the count 11 > 10 compares eleven added cores with a capacity of 10, and the designated obstacles are never counted. Correct.

**1b. No double counting.** Let Q be in N_i with representative (c,t). Then c >= c_i − ρ > 0 and t >= t_i − ρ > 0, so sin τ(Q) = min(|c|,|t|) >= min(c_i,t_i) − ρ.
- Recomputed exactly, the minimum over S is attained at label 7: 35340548118447/60026855893120 ≈ 0.58875. This is > 1/64 >= sin τ for every near-axis square.
- The identity sin τ = min(|c|,|t|) holds because the four representatives share the pair {|c|,|t|} = {cos φ, sin φ}, where φ = θ mod π/2. I checked this.
- Hence no P_j equals any Q_i. This point is load-bearing: if a P_j were some Q_i, its core would meet K_i.
- N_i and N_j are disjoint. The minimum sup-distance between reference centres is 35851237/50000000 ≈ 0.717 (pair 4, 8), which is > 2ρ. Recomputed.
- Remark: disjointness of the N_i is needed only for the statement that the |T| designated squares are distinct. The exclusion itself would survive Q_i = Q_j, since the cores would then avoid K_i ∪ K_j inside one square.

**1c. Freed squares.** The contradiction uses only the |T| + 11 named squares. They form a sub-family with pairwise disjoint interiors inside [0,L]² ⊆ [0,V]². Every further square, including the sixth reference obstacle of ER6, the seventeenth square and any extra near-axis square, only adds constraints. So dropping it can only enlarge the set of configurations to which the argument applies. The exclusion of the sub-family therefore excludes every packing containing it. The inclusions D_{T'} ⊆ D_T for T ⊆ T', and ER6(r) ⊆ D_T for T ⊆ S∖{r}, follow directly from the definitions (ER6's "eleven additional squares" are at least eleven near-axis squares).

## 2. Uniform hypotheses, recomputed with my own code

**2a. Inner obstacle (Lemma 2).** The decomposition n·(p−z) = n0·(p−z_i) + (n−n0)·(p−z_i) + n·(z_i−z) is correct for all four normal pairs. For n = ±u⊥ the difference n − n0 has components ∓(t−t_i), ±(c−c_i). The bounds are:
- |(n−n0)·d| <= ρ‖d‖₁ <= ρa;
- |n·(z_i−z)| <= (|c|+|t|)ρ <= √2ρ < 2ρ.

This gives a/2 + ρa + 2ρ = 1/2 − (17/16)ρ < 1/2.

Per obstacle, I evaluated n0·d + ρ‖d‖₁ + 2ρ exactly at the corners of K_i. Corners suffice because the expression is convex in p.
- Worst value: 94170745697645/192085938857984 ≈ 0.490253 (label 7). The other labels give ≈ 0.490002.
- Using ‖n‖₁ <= 99/70 instead of 2 makes the bound smaller still.

Exact random test: 2100 rational unit frames within the ρ-box, via the tan-half parametrisation, with centres including the four box corners. There were 0 failures. As a sensitivity check, side 1 fails 2100/2100 and side 97/100 fails 11/2100.

**2b. Core (Lemma 3).** |u·w| <= (b/2)(|cos θ| + |sin θ|) <= (b/2)(1+τ) <= (64/130)(65/64) = 1/2. Equality of the constant is allowed, since the core is closed. An exact random test with 2000 frames (|θ| < 1/64) gave 0 failures.

**2c. Forbidden octagons (Lemma 5).** The identity int A + int P = int(A+P) and the Minkowski/support argument are correct. My octagon is the convex hull of the 16 vertex sums, not built from the producer's rows. For all 7 obstacles:
- it has 8 vertices;
- its support values along ±e_x, ±e_y, ±u and ±u⊥ equal the producer's H(n) exactly;
- every edge normal lies in those 4 directions.

SAT test: for 3024 points (all octagon vertices, three points per edge, and 2800 random points), "interiors of K_i and w+B_b meet" holds exactly when w is in the open octagon. Boundary points of the octagon are therefore allowed, which is the contact-allowed convention.

**2d. Strips and projections (Lemma 6).** The proof is correct: the half-open assignment is unique; |Δx| < b inside a strip forces |Δy| >= b; projecting over the closed strip only enlarges Y_k.
- My `strips()` proves coverage of [32/65, 135957/32500] for every phase: the first strip contains the left end and the last strip ends beyond the right end.
- Strip counts: 4 for 1/4, 144/325 and 16/65; 5 for 0. At 16/65 the last strip ends at 272/65 ≈ 4.18462 > 4.18329, a small margin that I checked exactly.
- Both of my methods keep point and segment pieces. None of the 13 cases has a degenerate component. All Y_k are unions of 1 or 2 nondegenerate closed intervals.

**2e. Greedy (Lemma 7).** The exchange proof is correct. My certificate checks four things:
- the first point is min Y;
- every later point is the least point of Y that is >= the previous point + b;
- no point of Y is >= the last point + b;
- every greedy value has an explicit free centre, and the core square at that centre is SAT-disjoint from the actual K_i and inside [0,V]².

**2f. Lemma 8.** The proof is correct. The least point x* of the closed slice is either x_l or, by finiteness, the right end r_j of an open slice of some F_j. Then x* = r_j because x* is uncovered, so (x*, y) lies on the boundary of cl F_j. The producer's implementation (`project_witness`, `_seg_open`, `closed_minus_open`) was reviewed. Its own edge is correctly not subtracted (the `a0 < h` test fails). The lemma is not load-bearing after this audit, for two reasons:
- my methods C and S give exactly the producer's projections on all 53 strips;
- a SAT probe finds no free centre outside them.

**2g. Horizontal row.** The algebra of σ(x,y) = (y,x) is correct: σ(u_i) = (t_i, c_i) and σ(u_i⊥) = −(t_i,c_i)⊥. I checked the case in two ways:
- my method C computes horizontal strips and x-projections directly in the original frame, without any reflection;
- my method S uses octagons of the transposed squares.

The two agree. The transposed octagons equal the transposes of the original octagons exactly. Capacities are 4,2,1,3. The ten E1V centres lie in the correct horizontal strips, with abscissae inside the projections.

**2h. Phases.** 144/325 = 9b/20 and 16/65 = b/4 were checked. The phase for Theorem A is 1/4 (absolute, not a multiple of b), or 0 for {0,3,4,7,13}, as in ER6.

## 3. The exact sets and capacities (`python adv_check.py main`)

All 13 bounds equal 10, with the claimed capacity vectors. Methods C and S agree, the greedy counts are certified, and each case has 10 realised greedy centres and 10 E1V centres inside the projections.

| Thm | T | dir | α | capacities |
|---|---|---|---|---|
| A | {3,5,7,8,13} | V | 1/4 | 4,1,2,3 |
| A | {3,4,5,7,13} | V | 1/4 | 4,1,2,3 |
| A | {3,4,5,7,8} | V | 1/4 | 4,1,2,3 |
| A | {0,3,5,7,13} | V | 1/4 | 4,1,2,3 |
| A | {0,3,4,5,7} | V | 1/4 | 4,1,2,3 |
| A | {0,3,4,7,8} | V | 1/4 | 4,1,2,3 |
| A | {0,3,4,7,13} | V | 0 | 4,1,1,1,3 |
| B | {0,3,4} | V | 144/325 | 4,2,1,3 |
| B | {0,3,5,13} | V | 144/325 | 4,2,1,3 |
| B | {0,4,8,13} | V | 144/325 | 4,2,1,3 |
| B | {0,5,8,13} | V | 144/325 | 4,2,1,3 |
| B | {3,4,5,7} | V | 16/65 | 4,1,2,3 |
| B | {5,7,8,13} | H | 16/65 | 4,2,1,3 |

- **The seven Theorem A sets.** They are exactly the er6-audit observation (AUDIT.md lines 191–196), with the same phases. Each is S∖{r,r'} with r, r' in {0,4,5,8,13}, and each contains 3 and 7.
- **Implications.**
  - Every A set contains a B set.
  - Every ER6 label is omitted by at least two A sets and by at least one B set.
  - The up-closure of the six B sets within sizes 2–5 has 25 members, 15 of them five-sets.
- **Comparison with other computations (`compare`).** My projections and greedy points equal the producer's `out_main.json` exactly on all 53 strips. They also equal the master's `robust_erosion_result.json` exactly on all 22 strips of the five ER6 cases.
- **Soundness probe (`probe`).**
  - 67,873 rational centres (grid plus random) were tested. The 14,175 that are free by SAT against the actual K_i all have heights inside Y_k for every closed strip containing them.
  - At 196 heights inside the gaps of the projections (midpoints, near both ends, and at one third), I SAT-tested the complete candidate set for least free points: the strip's left edge and the right ends of all open slices. All of them are blocked.
  - Sensitivity: the probe grid detects a deliberately truncated projection (`selftest`).

## 4. Controls and mutations (`mutations`, `selftest`, `lemma`)

- **E1V positive control.** For every case, the ten axis-parallel E1V centres are admissible (SAT) and lie in the projections. This proves bound >= 10 for every phase and direction. The phase scans (20 phases, both directions) never go below 10.
  - In the stated direction the minimum is 10.
  - In the other direction the minimum is 10, except for {5,7,8,13}, whose vertical minimum is 11. This matches the producer.
- **Enlarging ρ** (tested at 1/128, 1/124, 1/120, 1/112, 1/104, 1/96, 1/80, 1/64 and 1/48). The bound is monotone in every case. The first tested ρ with bound > 10 equals the producer's list in all 13 cases:
  - 1/120 for {0,3,4}, {0,4,8,13}, {0,3,4,7,8} and {0,3,4,7,13}; all still give 10 at ρ = 1/124;
  - 1/104 for {0,5,8,13};
  - 1/80 for {0,3,5,13};
  - 1/64 for {3,4,5,7} and {3,4,5,7,13};
  - 1/48 for the rest.
  - ρ = 0 (full unit obstacles) gives exactly 10 in all cases.
- **Dropping one label.** Every projection only grows, strip by strip, and the bound is >= 10. The bound stays exactly 10 in these cases: {3,4,5,7,13}∖13, {3,4,5,7,8}∖8, {0,3,4,5,7}∖0, {0,3,4,5,7}∖5 and {0,3,4,7,8}∖8. These reduce to {3,4,5,7} or {0,3,4,7}, as the producer states.
- **Conventions.** Strips shrunk by 10⁻⁹ (a bound for the unsafe open-strip convention) give 10. Obstacles grown by 10⁻⁹ (contact forbidden) give 10. No count depends on a contact or on a strip line.
- **Toy controls.** Free segments, isolated free points and a segment on a strip line (lost when the strip is shrunk) are all handled correctly. The slanted corridor gives the exact projection [0,2].
- **E1 negative control.** On the 60-digit E1 data, exactly ten squares have min(|cos|,|sin|) <= 1/64 (all exactly 0). The other seven have min >= 0.5966. E1V has the same 10/7 split. Every domain requires eleven near-axis squares, and tilt is isometry-invariant. So E1, E1V and their isometric images lie in no domain.
- **Explore consistency (discovery only, `explore`).** This scan covers all 112 subsets of sizes 2–5, at phases jb/20 (a sub-grid of the producer's jb/40 grid that contains both stated phases), in both directions. Exactly 25 subsets reach 10. They are identical to the producer's 25 sets and to the up-closure of the six B sets. Every pair gives at least 12. The six remaining five-sets ({0,3,5,7,8}, {0,3,7,8,13}, {0,4,5,7,8}, {0,4,5,7,13}, {3,4,5,8,13}, {3,4,7,8,13}) give a minimum of 11. This is consistent with the producer and is not a claim.

## 5. Scope wording

The exclusions are restricted domains, with fixed radius 1/128 around one construction. The producer does not claim a universal reduction, a scalar bound or an exhaustive cover, and says so correctly. The isometry corollary is correct: signed coordinate permutations preserve the componentwise boxes. It is correctly limited to isometries of [0,V]². Wording repairs, none load-bearing:

- **W1.** In "What is and is not covered", the sentence "a packing in D_T(L) has between 11 and 14 near-axis squares (by the accepted F15 …)" is vacuous, since D_T(L) = ∅ has been proved. It should describe the hypothesis region: "the hypotheses allow 11–17 near-axis squares; the part with >= 15 is already excluded by F15, within F15's own stated domain."
- **W2.** "Every bound is sharp" should say: "each strip-capacity value 10 is attained by the E1V centres, so this method cannot exclude fewer than eleven near-axis cores for any phase." It is sharpness of the relaxation, not of any packing statement.
- **W3.** "Sets of three or four obstacles are already enough" should be read as "the six listed sets". Among the 3-sets, only {0,3,4} reaches 10 in the scans. Other subsets are not claimed.
- **W4.** "First exceeds 10 at ρ = 1/120" is a grid statement. For those four sets the threshold lies in (1/124, 1/120].
- **Provenance.** The producer's directory is uncommitted. The claim should cite the producer commit and hashes once the spawner commits it (AGENTS.md: immutable producer commits).

## Reproduction

Run from `teams/team-b/runs/20260924-03/er6-plus-adv/` with Python 3.12, standard library only, never `-O`:

| Command | Output | Time |
|---|---|---|
| `python adv_check.py main` | `MAIN PASS: 13 cases bound 10 with claimed capacities; methods C==S; greedy certified; all greedy values realised; E1V 10 centres inside; ER6 5 cases = 10; up-closure size 25` | ~9 s |
| `python adv_check.py compare` (needs main) | `COMPARE PASS: 53 producer strips and 22 master ER6 strips exactly equal` | <1 s |
| `python adv_check.py lemma` | `LEMMA PASS: Lemma 2 2100 samples 0 failures (side 1 fails 2100, 97/100 fails 11); Lemma 5 3024 points; core 2000; E1 near-axis 10 / far 7; E1V 10` | ~2 s |
| `python adv_check.py probe` (needs main) | `PROBE PASS: 67873 points (14175 free, all inside projections); 196 gap heights … all blocked` | ~21 s |
| `python adv_check.py mutations` | `MUTATIONS PASS` (log `adv_mutations_log.txt`) | ~30 s |
| `python adv_check.py selftest` | `SELFTEST PASS` | ~2 s |
| `python adv_check.py all` | all of the above, then `ER6PLUS-ADV ALL PASS` | ~65 s |
| `python adv_check.py explore` | `EXPLORE DONE: 25 subsets reach 10 on the b/20 grid (= up-closure of the six B sets); pairs >= 12; other five-sets min [11]` (discovery only) | ~145 s |

Outputs: `adv_out_main.json`, `adv_out_lemma.json`, `adv_out_probe.json`, `adv_out_mutations.json`, `adv_out_explore.json`. All are exact rationals and deterministic (fixed RNG seeds).

## Remaining gap

This audit confirms ER6PLUS as stated. It changes no global quantity. There is still no reduction from all packings, or all packings with >= 11 near-axis squares, to these neighbourhoods, and the universal lower bound is unchanged. Master decides whether to promote Theorem B, which goes beyond the queue text. In my assessment it has the same proof status as Theorem A.
