<!-- Materialized by the Team A spawner from the worker's structured final output (workflow run wf_406d50ae-e6b). -->

# Result — xaudit-b-h16

## Summary

Team A cross-audit of Team B's TEAM-B-R02-H16-R3, Theorem R3 and Corollary M (producer 370fcae, audit record 15ace68). Verdict: SOUND, with no load-bearing objection.

**Task 1.** I re-derived every lemma from PROBLEM.tex. The four points Team B asked to have attacked first all hold:
- Lemma C's endpoints: the right end is at least A(w) and at least A(w0), because the square's centre satisfies c_x >= w/2 and A is non-increasing. The length is at least l(w0) because l is decreasing.
- Lemma D's connectedness step: correct. An open rectangle covered by disjoint open interiors lies in one of them; the two rectangles share T_k x T_j, which is nonempty.
- The q - Z formula is an exact identity. s^2 is monotone and sc is increasing on each tilt interval, and the box enclosure of this affine expression is valid.
- h0 = 8101/160159 is valid: width(2 arctan h0) - w0 = 61/64291328705000 > 0.

**Task 2.** Corollary M follows from R3. The seventeenth square is arbitrary. Its inscribed open disk lies inside its interior, hence in the container and disjoint from the other interiors. I bracketed t0 rigorously in (5.7912, 5.7913) degrees, so "tilt > 5.79" is rounded safely.

**Task 3.** My own exact certificate (`own_r3_cover.py`) uses a different enclosure from the producer's and the adversary's. For each tilt, the distance from Lemma E's point to a cell corner is multiplied out into a quartic in tan(theta/2), and its sign is certified with exact Bernstein coefficients. Result: PASS, all 25 junctions covered by 88 cells, one vertex pair per cell over the whole tilt range, 352 exact checks. It re-verifies its own tiling and passes a selftest. Controls behave as required, including failure at the cross at L = 4 + 985/1393.

**Task 4.** Everything is consistent:
- E1 at U and E1V at V each have 7 squares of width > w0; I checked E1V as an admissible packing with my own exact test.
- The FCUB packing P_h at 4 + 1/sqrt2 > V has exactly one wide square, so the hypothesis L <= V is essential.
- In 24 of my own exact configurations at V, Lemmas C, D and E and R3's conclusion hold; a mutation test was detected 8 times out of 8.
- A float counterexample search (117 starts) found nothing: the best penalty was 1.87e-3, near the tilt-0 cross.

**Task 5.** Corollary M (tau_2 > 5.7912 deg) implies M1, M1+ and all T16 rows. It is incomparable with FIFTEEN, FC1, BGA-COUNT, CM9, RD-EXT and Z95, and changes nothing in the (theta_max, k) threshold table. It raises the R-B' and R-C' tau_2 staircases to 5.79 for T1 >= 20. It also excludes 3 of the 19 C14 level-A+L relaxation witnesses (COVER tilts are 5.4527 deg, width 241/221 < w0). The orbits {(0,0),(2,3)} and {(0,1),(2,3)} lose their only witness. This is recorded as the conditional candidate TEAM-A-R02-XH16-MAP.

## Overall

SOUND: Theorem R3 and Corollary M hold. Every admissible packing with L <= V has at least two squares of width > 5479/5000 (tilt > 5.7912 deg). The result is unconditional and has no load-bearing objection. There are three minor notes: N1 (the producer's checker relies on assert), N2 (state the exact h0 margin) and N3 ('weaker than CM9' should read 'incomparable with CM9'). Master review is still required. No lower bound on s_17 changes, E1 is untouched, and G stays unresolved.

FULL REPORT TEXT (identical to teams/team-a/runs/20260923-03/xaudit-b-h16/REPORT.txt):

# xaudit-b-h16: Team A cross-audit of TEAM-B-R02-H16-R3 (Theorem R3, Corollary M)

The harness refused a REPORT.md write, so the report is REPORT.txt.

**Object.**
- Producer 370fcae2fe3293c676aca305052481c7cf7ddf37; audit record 15ace68. Between them only claim.json changed.
- H16.tex sha256 2bcce605...b0b99d and r3_certificate.py sha256 24c29954...b40b167 equal the hashes Team B's internal adversary audited.
- This is an independent cross-team audit, not master acceptance.
- Dependencies: none. RP3/RP4, MP6/MP7, CM9, WP147, RC1, STRUCT, RP4O1 and the fifteen-core closure are not used.

**Verdicts.**
- Lemmas A (chord), B (interval hitting), C (grid covering), T_k/A_k characterisation, D (structure), E (combined point), F (junctions): SOUND.
- q-Z formula, monotonicity and box enclosure: SOUND.
- h0: SOUND, exact margin 61/64291328705000.
- Theorem R3: SOUND. Corollary M: SOUND.
- Own certificate: PASS (88 cells). Controls: CONSISTENT. Relation to Team A results: tabulated.
- Load-bearing objections: none.

**1. Re-derivation.**
- Chord (Lemma A): for 0 < theta < pi/4 the chord is 1/c for |v| <= (c-s)/2, and (w/2-|v|)/(sc) beyond that. It is >= 1 iff |v| <= l(w)/2, using 2sc = w^2 - 1; also l(w)/2 >= (c-s)/2 iff s(1-c) >= 0.
- Lemma C endpoints: w/2 <= c_x <= L - w/2, so the right end of J is >= A(w) >= A(w0) and the left end is <= L - A(w0). The length is l(w) >= l(w0), since A' = 1 - w <= 0 and l' = 1 - 2w < 0. The chord lies in (0,L), so f' >= 1 and e' <= L - 1. The map from squares to points is a bijection. A point in int Q_j lies in no other closed Q_i.
- Lemma D: T_k x A_j and A_k x T_j are connected open rectangles covered by disjoint open interiors. They share T_k x T_j, which is nonempty because T_k lies in A_k (A <= 1, l <= 1).
- Lemma F: an open interval of length 1 cannot lie in a closed T-gap shorter than 1. Exact T-gaps: 49756087/50000000 and 22368323/25000000. Also 2A+3l-V = 1809/6250000.
- q-Z: exact identity (300 random rational tests). s^2 is monotone on each side of 0, and sc = sin(2 theta)/2 is increasing since |2 theta| < pi/2. The expression is affine in (s^2, sc), so box arithmetic is valid. The cell_ok bound is exact.
- h0: width is increasing on [0, sqrt2-1], and h0 < 2/5 < tan(pi/8).
- R3: reduce to L = V; Lemma F places the centre in a junction; each cell gives a point of Q_kj within distance < 1/2; the open disk D then meets int Q_kj.

**2. Corollary M.** Take the at most one wide square, or any square, as the 17th. Its inscribed open disk lies in its interior, hence in (0,L)^2, and is disjoint from the other interiors. Rigorous bracket: t0 in (5.7912, 5.7913) deg. SOUND.

**3. Own certificate (own_r3_cover.py).**
- The Lemma E point q(theta) satisfies |q - v|^2 = ((P-v).u)^2 + ((P'-v).u')^2. So G_v(h) = (1+h^2)^2/4 - (a1(1-h^2)+2a2h)^2 - (b2(1-h^2)-2b1h)^2 = (1+h^2)^2 (1/4 - |q-v|^2).
- Positivity on each h-interval is certified by exact Bernstein coefficients. By convexity, the four corners of each cell suffice.
- Result: 25 junctions, 88 cells, one vertex pair per cell over all of [-h0, h0], 352 exact checks. The tiling is re-verified (containment, pairwise disjointness, area sum). The float diagnostic worst distance is 0.494425.
- Controls: fails at 4+985/1393 with w0 = 1; passes at 4.707 with w0 = 1; the hypotheses fail for w0 = 1.0959 and for h0 = 8100/160159.
- Disclosure: I ran the producer's checker on a scratch copy for information only; it printed PASS.

**4. Controls (own_controls.py).**
- E1 (legacy, L = U < V): 7 of 17 squares have width > w0; the minimum |width - w0| is 0.0958.
- E1V: exactly admissible by my own SAT test; 7 wide.
- best_forced (L - V = 0.0315): 2 wide.
- P_h at 4+1/sqrt2 > V (since 2(V-4)^2 = 2852721/3125000 < 1): 1 wide. So L <= V is essential.
- CM9X m=1 relaxation witnesses (not packings): >= 6 widths > w0 each.
- C14 witnesses b_0_3_3_0, b_1_3_3_0 and b_1_3_3_1: T tilts (36.87, 5.4527, 5.4527); COVER width 241/221 < w0; excluded by M as actual packings.
- 24 own exact configurations at V (columns, rows, jammed): Lemmas C, D, E and the R3 conclusion (61x61 centres) hold. The mutation test was detected 8 of 8 times.
- Float search (DISCOVERY): 117 starts, best penalty 1.870e-3 (cross), no candidate; calibration penalty 0 at L = 4.7072.

**5. Relation to Team A results.** M is the orthant rule {tau_2 <= t0}.
- M1 and M1+: implied by M. All 45 T16 rows are implied.
- FIFTEEN (tau_3): incomparable. T15, T15NU and NUFF1: complementary.
- FC1, BGA-COUNT, AREA-U and AREA-W: stronger on tau_1; the (theta_max, k) table is unchanged.
- CM9, RD-EXT and Z95 (tau_1): incomparable. H16 would imply M.
- SC1 at level A0: 2.40 becomes 5.79.
- Profile consequences, PROVED given M (COVERAGE_A2 tables read, not replayed):
  - R-B' staircase: 5.75, 5.25, 5.0, 2.0, 1.6, 1.35, 1.28 at T1 = 20..45 all become 5.7912.
  - R-C' staircase: 5.5, 5.0, 5.0, 2.0, 1.28 all become 5.7912.
  - n(5) and n(5.25) >= 2 for every T.
  - The R-E' slice with tau_2 <= t0 is removed.
  - C14: t_mid > t0. Three witnesses are invalid, and orbits {(0,0),(2,3)} and {(0,1),(2,3)} lose their only witness (17 witnessed orbits become 15). This is not an exclusion. Recorded as candidate TEAM-A-R02-XH16-MAP, conditional on M.

**Notes.**
- N1: the producer's checker uses assert, so it would print PASS on failure under python -O, which the rules forbid. Repair: explicit raises.
- N2: state the exact h0 margin.
- N3: 'weaker than CM9' should read 'incomparable with CM9'.

**Replay (worktree root, no -O).**
- `own_r3_cover.py` prints OWN R3 COVER PASS. With `selftest` it prints OWN SELFTEST PASS; with `control`, OWN CONTROLS PASS.
- `own_controls.py` prints OWN CONTROLS (TASK 4) PASS in about 2 minutes.
- `float_search.py 480 17` is discovery only.
- sha256: own_r3_cover.py b32b51fc...9d51; own_controls.py 1f371bdc...9280; float_search.py 15de794d...affc.

**Gap.**
- H16 for tilts in (5.79, 9.03] deg. The method limit is w0 = 1.0958768, where T_k becomes empty.
- The two C14 orbits that lose their witness need a new witness or an exclusion.
- G is unresolved; the recorded lower bound stays 73/16.

### 1a-1g Lemmas A-F (chord, interval hitting, grid covering incl. endpoint claims, T_k/A_k characterisation, structure/connectedness, combined point, junctions) — SOUND

Every lemma re-derived by hand from PROBLEM.tex. The chord length is (w/2-|v|)/(sc), so it is >= 1 iff |v| <= l(w)/2. The right end of J is >= A(w) >= A(w0) and its length is l(w) >= l(w0). In Lemma D, the connected open rectangles lie in single interiors and share T_k x T_j, which is nonempty. The T-gaps are 49756087/50000000 and 22368323/25000000, both < 1, and 2A+3l-V = 1809/6250000 > 0, all exact.

Repair / gap: none

### 1h-1i q-Z enclosure, monotonicity of s^2 and sc, h0 = 8101/160159 — SOUND

The formula is an exact identity, checked on 300 random rational instances. The producer splits the tilt range at 0, so s^2 is monotone on each piece, and sc = sin(2 theta)/2 is increasing. Box arithmetic is valid because the expression is affine in (s^2, sc). For h0: width(2 arctan h0) - w0 = 61/64291328705000 > 0 and h0 < 2/5 < tan(pi/8).

Repair / gap: Note N2: H16.tex should state the exact h0 margin, which is only about 9.5e-13.

### 1j Theorem R3 — SOUND

The reduction to L = V is by inclusion. Lemma F places a free disk centre in one of the 25 junctions. Each certified cell gives a point of Q_kj within distance < 1/2 of the centre, so the open disk meets int Q_kj. The covering is now certified by three independent enclosures: the producer's, the Team B adversary's and mine.

Repair / gap: Note N1 (non-load-bearing): the producer's checker relies on assert, so it would print PASS on failure under python -O, which the replay rules forbid. Repair: explicit raises.

### 2 Corollary M — SOUND

Unconditional. Choose the at most one wide square as the 17th, or any square if none is wide. Its inscribed open disk lies inside its interior, hence in the container and disjoint from the other interiors. Width is invariant under quarter turns and matches Team A's folded tilt. t0 lies in (5.7912, 5.7913) degrees by a rigorous bracket, so '> 5.79 deg' is rounded safely.

Repair / gap: Note N3: the text should call M 'incomparable with' CM9, not 'weaker'.

### 3 Own exact covering certificate — SOUND

own_r3_cover.py uses its own enclosure: a quartic in tan(theta/2), certified with exact Bernstein coefficients. PASS: 25 junctions, 88 cells, 352 exact checks, with a tiling re-verification (containment, disjointness, area). Selftest PASS. Controls PASS: fails at the cross at 4+985/1393 with w0 = 1, passes at 4.707 with w0 = 1, and the hypotheses fail for w0 = 1.0959 and for h0 = 8100/160159. For information only, I also ran the producer's checker on a scratch copy; it passed and is not used as evidence.

Repair / gap: none

### 4 Controls and counterexample attempt — SOUND

E1 at U: 7 wide squares. E1V at V: 7 wide, and admissible by my own exact test. best_forced (L > V): 2 wide. P_h at 4 + 1/sqrt2 > V: 1 wide, so L <= V is essential. The CM9X m=1 relaxation witnesses are not packings and all have >= 6 widths > w0. On 24 own exact configurations, Lemmas C, D and E and the R3 conclusion (61x61 centre grid) all hold, and the mutation test was detected 8 of 8 times. The float search (DISCOVERY) ran 117 starts with best penalty 1.87e-3 and found no counterexample.

Repair / gap: The float search is evidence only.

### 5 Relation to Team A results (coverage map) — SOUND

M implies M1, M1+ and all 45 T16 rows. It is incomparable with FIFTEEN (tau_3), and with FC1, BGA-COUNT, CM9, RD-EXT and Z95 (tau_1). The (theta_max, k) thresholds are unchanged. The R-B' and R-C' tau_2 staircases rise to 5.79 for T1 >= 20. In the requirement table, n(5) and n(5.25) become >= 2 for every T. At level A0, SC1's bound of 2.40 deg becomes 5.79. Three C14 level-A+L witness files are excluded, and orbits {(0,0),(2,3)} and {(0,1),(2,3)} lose their only witness. These consequences are PROVED given M; the COVERAGE_A2 tables were read, not replayed.

Repair / gap: Candidate TEAM-A-R02-XH16-MAP, conditional on M. It needs a non-author adversary. Open: whether the two orbits admit new witnesses with COVER tilts > t0.

