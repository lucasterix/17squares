<!-- Materialized by the Team A spawner from this worker's structured final output (workflow run wf_04ce973d-921). The harness refused some workers' own report-file writes; the text below is the worker's, verbatim. -->

# Result — thirteen-core

## Summary

FULL REPORT (identical in content to teams/team-a/runs/20260923-01/thirteen-core/REPORT.txt. The harness refused REPORT.md, so the report is in REPORT.txt. Proofs are in THIRTEEN.txt, plain text, checked only structurally. No TeX, no Lean.)

# thirteen-core: family A-13 (regime R-C)

- Candidates: TEAM-A-R03-C13-TOK, -C13-AREA, -C13-AREA-RC, -C13-NUFF1, -C13-T15NU, -C13-NURP and -C13-FOOT (claim_c13_*.json). None of them has been audited yet.
- Inputs: f505750.
- Status: partial. Nothing here proves G, changes 73/16, or excludes all of R-C.
- Domain R-C: L <= V = 11689/2500, exactly four tilts > 1/64 rad (t1 >= t2 >= t3 >= t4, in degrees), and 13 A squares of tilt <= 1/64 rad. Squares are closed with disjoint interiors, boundary contact is allowed, chords are open, and generic phases avoid core endpoints.
- Dependencies:
  - FC1 and TKPG (inherited-audited).
  - The FF1 argument, re-derived.
  - C14-M1PLUS (audited SOUND), only for the T16 rows.
  - The RP4 thm:four argument (Team-A SOUND, NOT master-accepted), only for C13-NURP, which is labelled CONDITIONAL.

## Headline

1. **New unconditional mechanism (L0): a band-area budget.**
   - Setup: J is the union of the bands C_k = (ks+d, (k+1)s), with s = 3937/4000, d = V-4s and h = s-d. mu(t) is the minimum over centres of |Q_t n J_per^2|/h^2.
   - Every packing at L <= V has sum_{i=1}^{17} mu(t_i) <= 16, and mu >= 1 when the tilt is <= 1/64 rad.
   - In R-C, mu(t1)+mu(t2)+mu(t3)+mu(t4) <= 3. This is PROVED: the 13 A cores cover exactly 13h^2 of the 16h^2 of J^2. It is the integral over phases of C14's hole certificates.
   - The same holds for product weights phi(x)phi(y) with phi supported in the bands and band integral h.
   - mu is certified exactly (branch and bound, Fractions) on 177 intervals covering [1/64 rad, 20 deg].
   - The edge weight (13/10, 2/5, 13/10) on the band thirds is certified >= 7501/10000 on 99 intervals up to 11.18 deg.
   - **Consequence: every R-C packing has t1 > 11.18 deg.** Before this, the bound was 7.4516 at L0 and 8.28 at L1.
   - Further consequences:
     - t1 <= 12 forces t2 > 8.7 and t3 > 6.2.
     - t2,t3,t4 <= 7 forces t1 > 14.9.
     - t2 <= 5 forces t1 > 18.6.
     - There are 460 orthant rows in total.
2. **Token structure for 13 cores (Task 1):**
   - (a) Sorted kappa_1 <= kappa_2 <= kappa_3 are nondecreasing.
   - (b) Full-row constancy.
   - (c) At most ONE token changes both indices. There is a hand proof, and the enumeration agrees (18389 patterns, max 1).
   - (d) Column movers are never in full rows.
   - (e) Fixed criterion.
   - (f) At most 9 movers per direction.
   - (g) Constant K or Lambda gives fixed indices.
   - (h) The K and Lambda support intersections are never both empty.
   - REFUTED with exact 13-square witnesses:
     - "no token changes both indices" (W13-DIAG);
     - "some column is always full" and "K(a1), K(a2) intersect" (W13-SWEEP: K sweeps {0,0,0} -> {3,3,3});
     - the K-part of C14-TOK (h) (W13-XK).
3. **Per-rank criteria:**
   - NU-FF1 (L0), 499 rows. By-product for R-B: t_mid, t_min <= 7 gives t_max > 10.16.
   - T15-NU (L0), 86 rows.
   - NU-RP (L1, CONDITIONAL), 192 rows. It prunes interior triples that the chain inequality rules out. It reproduces RP4 F1 (width 0.00018271) and fails at 8.29.
   - In R-C these are mostly superseded by item 1.
4. **Footprints (Task 3):**
   - Label capacities are 2, 3 or 4.
   - Wall lemma: sup A_i >= 1.
   - The 1-D demand budget is vacuous for 4 squares against 3 holes (explicit assignment). The demand has to be counted in 2-D, which is item 1.
   - Chain lemma and wall-chain insets.

## Reproduction

Run from the worker directory with /opt/homebrew/bin/python3:

| Command | Expected result | Time |
|---|---|---|
| tok13_witness.py | TOK13_WITNESS PASS | |
| tok13_enum.py | TOK13_ENUM PASS | |
| c13_tables.py | C13_TABLES PASS | 2 min |
| area_run.py run | AREA_RUN PASS | 5 min CPU |
| area_cert_w.py | AREA_CERT_W PASS | 3 min CPU |
| c13_map.py | theta_star 559/50, C13_MAP PASS | |
| controls13.py | CONTROLS13 PASS | |

- Outputs are deterministic. area_cert.json and area_cert_w.json were regenerated from scratch and are identical.
- The float curve flt_mu_curve.json is HEURISTIC and only chooses the targets.

## Controls

- E1 and Team B's exact E1 at V (49d4f23) have 7 tilts > 1/64 rad, so they are not in R-C. Their exact band-area sums are 15.06 h^2 <= 16 h^2.
- The 4x4 grid attains exactly 16 h^2.
- 1500 random exact samples lie above the certified table.
- A second exact area algorithm agrees with the first on 200 squares.
- No producer code was imported.

## Remarks outside the brief (not claimed)

These are offered for audit:
- R-A: t1 > 12.6.
- R-B: t_max > 11.18.
- If all tilts are <= 8.28, then k >= 7. If all tilts are <= 7.82, then k >= 8.

## Remaining (exact)

- What survives: R-C with t1 > 11.18, sum_i M(t_i) <= 3 and b1+b2+b3 <= V-2 (the FC1 condition), outside the T16, T15NU and NUFF1 orthants (and at L1, outside the NURP orthants).
- This set of tilt profiles is nonempty; for example, all four tilts at 12 deg.
- It is open whether any actual packing at L < U lies there.

## Status: partial

### C13-TOK (a,b,d,e,f,g,h) — PROVED

For thirteen open cores of side s=3937/4000 (squares of tilt <=1/64 rad, disjoint interiors in [0,V]^2) at generic phases: 1<=n_k<=4, sum 13; sorted missing indices kappa1<=kappa2<=kappa3 nondecreasing, sum k_i=24-sum kappa; tokens of a row full at some b have constant columns; column movers never lie in full rows; a both mover's core corner lies in C_{k-1}xC_{l-1}; fixed criterion p in [ks,ks+d]; some column and row are full at every generic phase; at most 9 column and 9 row movers; constant K (Lambda) implies constant columns (rows); supp K(a1)nsupp K(a2) and supp Lambda(b1)nsupp Lambda(b2) are never both empty.

Domain: Any 13 squares of tilt <=1/64 rad in [0,V]^2, V=11689/2500; generic phases exclude probes at core endpoints.

Evidence: teams/team-a/runs/20260923-01/thirteen-core/THIRTEEN.txt

### C13-TOK (c) at most one both mover — PROVED

At most one token changes both its column and its row index (hand proof via run fact, hole motion and three cases); exhaustive two-phase enumeration: 18389 patterns, maximum 1.

Domain: Thirteen cores as above.

Replay: `/opt/homebrew/bin/python3 teams/team-a/runs/20260923-01/thirteen-core/tok13_enum.py`

Evidence: teams/team-a/runs/20260923-01/thirteen-core/THIRTEEN.txt, teams/team-a/runs/20260923-01/thirteen-core/tok13_enum.py, teams/team-a/runs/20260923-01/thirteen-core/tok13_enum.json

### C13-TOK negatives — REFUTED

'No token changes both indices' is false (W13-DIAG); 'some column is full at every generic phase' and 'K(a1) and K(a2) share an element' are false (W13-SWEEP, K sweeps {0,0,0}->{1,1,1}->{2,2,2}->{3,3,3}); the K-part of C14-TOK(h) fails (W13-XK: K {0,0,2}->{1,3,3}, Lambda {0,0,1}->{0,1,1}).

Domain: Exact 13-square axis-parallel configurations in [0,4]^2; not 17-packings.

Replay: `/opt/homebrew/bin/python3 teams/team-a/runs/20260923-01/thirteen-core/tok13_witness.py`

Evidence: teams/team-a/runs/20260923-01/thirteen-core/tok13_witness.py, teams/team-a/runs/20260923-01/thirteen-core/tok13_witness.json

### C13-AREA budget (Thm 3.2, 3.6) — PROVED

For every s-periodic phi>=0 supported in the bands J_per with band integral h and W=phi(x)phi(y): every admissible packing at L<=V satisfies sum_{i=1}^{17} m_W(t_i) <= 16h^2, m_W(t)=min over centres of the W-integral over a unit square of unsigned tilt t; squares with ell(t)>=s (in particular tilt<=1/64 rad) have W-integral >= h^2 (cores get exactly h^2). In R-C: sum over the four T squares of m_W(t_i) <= 3h^2 (also cell-resolved: sum_i |T_i n (C_k x C_l)| <= measure of phases where (k,l) is a hole).

Domain: All admissible 17-packings in [0,L]^2, L<=V; closed squares, disjoint interiors, boundary contact allowed.

Evidence: teams/team-a/runs/20260923-01/thirteen-core/THIRTEEN.txt

### C13-AREA certificates (Thm 3.4, 3.6) — COMPUTED_RIGOROUS

Uniform weight: mu=m/h^2 >= mu_cert on 177 contiguous closed tilt intervals covering [1/64 rad, 20 deg] (e.g. 0.97 on [1/64 rad,5.2], 0.841 on [8.2,8.3], 0.756 on [9.75,9.8], 0.279 on [14.9,15.0], 0.051 on [19.9,20.0]). Edge weight phi=(13/10,2/5,13/10) on band thirds: mu_W >= 7501/10000 on 99 contiguous closed intervals covering [1/64 rad, 11.18 deg].

Domain: Every tilt in the listed closed intervals and every centre (continuum, branch and bound with exact inner-square containment and exact clipping).

Replay: `/opt/homebrew/bin/python3 teams/team-a/runs/20260923-01/thirteen-core/area_run.py run && /opt/homebrew/bin/python3 teams/team-a/runs/20260923-01/thirteen-core/area_cert_w.py`

Evidence: teams/team-a/runs/20260923-01/thirteen-core/area_cert.py, teams/team-a/runs/20260923-01/thirteen-core/area_run.py, teams/team-a/runs/20260923-01/thirteen-core/area_plan.json, teams/team-a/runs/20260923-01/thirteen-core/area_cert.json, teams/team-a/runs/20260923-01/thirteen-core/area_cert_w.py, teams/team-a/runs/20260923-01/thirteen-core/area_cert_w.json

### C13-AREA-RC — COMPUTED_RIGOROUS

Every R-C packing at L<=V has t1 > 11.18 deg. Also (uniform weight) t1<=11.5 forces t2>9.0,t3>7.3; t1<=12 forces t2>8.7,t3>6.2; t1<=13 forces t2>8.2; t1<=14 forces t2>7.6; t1<=18 forces t2>5.6; t2,t3,t4<=7 forces t1>14.9; t2<=5 forces t1>18.6; 460 orthant rows; pointwise: sum_i M(t_i)<=3.

Domain: Regime R-C (exactly four tilts >1/64 rad) at L<=V.

Replay: `/opt/homebrew/bin/python3 teams/team-a/runs/20260923-01/thirteen-core/c13_map.py`

Evidence: teams/team-a/runs/20260923-01/thirteen-core/c13_map.py, teams/team-a/runs/20260923-01/thirteen-core/c13_map.json

### C13-T15NU (Thm 2.2) — PROVED

If V/5<s'<=s, W2<=W1, f(W1)>d', f(W1)+f(W2)>D', (f(W1)+f(W2))/2+1/W1>D', no packing at L<=V has fifteen squares with ell>=s' and two more of widths <=W1,<=W2. In R-C: 86 certified rows (t3<=tau, t2<=T2 -> t1>T1), e.g. tau=2, t2<=6 -> t1>11.71.

Domain: All packings at L<=V.

Replay: `/opt/homebrew/bin/python3 teams/team-a/runs/20260923-01/thirteen-core/c13_tables.py`

Evidence: teams/team-a/runs/20260923-01/thirteen-core/THIRTEEN.txt, teams/team-a/runs/20260923-01/thirteen-core/c13_tables.json

### C13-NUFF1 (Thm 2.3) — PROVED

FF1 with per-rank bounds and free spacing S<=sigma: at most three tilts >delta with t_(i)<=b_i is impossible when (C1),(C4),(C5) hold for all six slot assignments. 499 R-C rows with t4<=tau (e.g. tau=1.5, t2=t3<=7 -> t1>9.70); R-B by-product at delta=1/64 rad: t_mid,t_min<=7 -> t_max>10.16, <=7.5 -> 9.09.

Domain: All packings at L<=V with at most three tilts >delta.

Replay: `/opt/homebrew/bin/python3 teams/team-a/runs/20260923-01/thirteen-core/c13_tables.py`

Evidence: teams/team-a/runs/20260923-01/thirteen-core/THIRTEEN.txt, teams/team-a/runs/20260923-01/thirteen-core/c13_cert.py, teams/team-a/runs/20260923-01/thirteen-core/c13_tables.json

### C13-NURP (Thm 2.4) — CONDITIONAL

Per-rank reflected probes with admissibility pruning of interior triples exclude orthants of packings with at most four tilts >1/64 rad: 192 rows, e.g. t2,t3<=7 -> t1>10.85; t2<=8.28,t3<=7 -> t1>9.42; t2<=4,t3<=1 -> t1>24.34; reproduces RP4 F1 (width 0.00018271) and fails at 8.29.

Domain: All packings at L<=V with at most four tilts >1/64 rad (R-C and R-B).

Replay: `/opt/homebrew/bin/python3 teams/team-a/runs/20260923-01/thirteen-core/c13_tables.py`

Evidence: teams/team-a/runs/20260923-01/thirteen-core/THIRTEEN.txt, teams/team-a/runs/20260923-01/thirteen-core/c13_cert.py, teams/team-a/runs/20260923-01/thirteen-core/c13_tables.json

### C13-FOOT — PROVED

In R-C: label capacities 2/3/4 on lines with 3/2/1 cores; at most one chord >(1+gamma)/2 on a 3-core line; footprints meet one or two consecutive bands; wall lemma sup A_i>=1, inf A_i<=V-1; the 1-D demand budget is vacuous (capacity>=4 at every phase, explicit demand assignment); chain lemma (>=2 interior T squares, all three if tilts<=11.7); wall-chain insets for thirteen cores.

Domain: R-C at L<=V; open chords, generic phases.

Evidence: teams/team-a/runs/20260923-01/thirteen-core/THIRTEEN.txt

### Budget by-products outside R-C (not claimed) — COMPUTED_RIGOROUS

Same budget with the certified tables: R-A needs t1>12.6; R-B needs t_max>11.18; all tilts <=8.28 (8.17, 7.82) force k=n(1/64 rad)>=7 (7, 8).

Domain: Other regimes of the coverage map; offered for audit, not in claim files.

Replay: `/opt/homebrew/bin/python3 teams/team-a/runs/20260923-01/thirteen-core/c13_map.py`

Evidence: teams/team-a/runs/20260923-01/thirteen-core/c13_map.json

### mu float curve — HEURISTIC

Float discovery: mu=1.0 up to 5.2 deg, 0.864 at 8.3, 0.754 at 10.0, 0.586 at 12.0, 0.302 at 15.0, 0.073 at 20.0; edge weight about 0.751 at 11.2. Used only to choose certificate targets.

Domain: Floating point discovery only.

Evidence: teams/team-a/runs/20260923-01/thirteen-core/flt_mu_curve.py, teams/team-a/runs/20260923-01/thirteen-core/flt_mu_curve.json

### Witness W13-DIAG

Exact 13 axis-parallel squares (grid minus {0,1}^2 plus [3/4,7/4]^2): one token changes both indices; refutes the C14-TOK(c) analogue for thirteen cores.

### Witness W13-SWEEP

Row 0 full plus three sliding rows: K sweeps {0,0,0}->{3,3,3}; no column is always full, K(a1), K(a2) disjoint, nine column movers (bound attained).

### Witness W13-XK

K {0,0,2}->{1,3,3} with disjoint supports while Lambda changes: the K-part of the C14-TOK(h) analogue fails; only the weaker two-sided (h) survives.

### Witness Demand-level assignment (Prop 4.3)

K={1,1,2}, two W-type footprints on C_1 and two on C_2 satisfy all 1-D label/capacity/wall conditions: the one-dimensional demand budget excludes nothing in R-C.

### Witness E1 and E1-at-V controls

Both have 7 tilts >1/64 rad (not in R-C); exact band-area sums 15.06 h^2 <= 16 h^2, so the budget is not contradicted; the 4x4 grid attains equality.

## Remaining gap

R-C profiles with t1 > 11.18 that obey both certified budgets (sum_i M(t_i) <= 3 for the uniform weight), FC1 (b1+b2+b3 <= V-2) and t2 > 1.28, lying outside the T16, T15NU and NUFF1 orthants (and at L1 outside the NURP orthants), are not excluded. This set is nonempty as a set of tilt profiles (e.g. four tilts of 12 deg), and it is unknown whether any actual packing at L < U lies in it. Its shape: t1 <= 12 forces t2 > 8.7 and t3 > 6.2; t2 <= 7 forces t1 > 14.9. Above 20 deg the certified budgets say nothing more. Weighted-area arguments are fractional and cannot reach G alone (SOLUTION.tex ceiling theorem). Possible next steps:
- better weights (graded certificate for the edge weight; non-product weights);
- line- and cell-resolved budgets coupled to the token structure;
- chain pinning in the corner where all four tilts are near 12 deg.
All claims await a non-author audit. NURP stays conditional on RP4.

## Adversary should attack

1. Theorems 3.2 and 3.6 and Lemma 3.1:
   - J_per = J on [0,V].
   - Every core meets J^2 in exactly h^2, for every core position.
   - Only the unsigned tilt matters (mirror symmetry).
   - The product-weight version.
2. area_cert.py and area_cert_w.py:
   - The inner square really is contained in every square of the family. Check the rotation erosion rho >= eps*sqrt2/2 and the translation erosion eta*(cos+sin) with cos, sin >= 0.
   - The enclosure of the rational-rotation angle (2*atan tau).
   - The half-domain reduction by point reflection through (d+h/2, d+h/2).
   - Clipping and floor_div.
   - Contiguity and coverage of the 177 intervals and of the 99 intervals (checked in c13_map.py).
3. The use of prefix minima Mbar in c13_map.py.
4. The hand proof of Theorem 1.1(c): RUN FACT, HOLE MOTION, and case C with k > k' at (a1,b2).
5. Theorem 2.4: the admissibility pruning, and the separate parameters used in the reflected packing. It stays CONDITIONAL on RP4.
6. Theorem 2.3: the free spacing S <= sigma.
7. Orthant monotonicity of the per-rank criteria.

## Files written

- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/thirteen-core/REPORT.txt
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/thirteen-core/THIRTEEN.txt
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/thirteen-core/k13.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/thirteen-core/tok13_witness.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/thirteen-core/tok13_witness.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/thirteen-core/tok13_enum.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/thirteen-core/tok13_enum.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/thirteen-core/c13_cert.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/thirteen-core/c13_tables.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/thirteen-core/c13_tables.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/thirteen-core/area_cert.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/thirteen-core/area_run.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/thirteen-core/area_plan.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/thirteen-core/area_cert.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/thirteen-core/area_cert_partial.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/thirteen-core/area_run.log
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/thirteen-core/area_cert_w.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/thirteen-core/area_cert_w.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/thirteen-core/area_cert_w_partial.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/thirteen-core/area_cert_w.log
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/thirteen-core/c13_map.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/thirteen-core/c13_map.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/thirteen-core/controls13.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/thirteen-core/controls13.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/thirteen-core/flt_mu_curve.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/thirteen-core/flt_mu_curve.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/thirteen-core/claim_c13_tok.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/thirteen-core/claim_c13_area.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/thirteen-core/claim_c13_area_rc.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/thirteen-core/claim_c13_nuff1.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/thirteen-core/claim_c13_t15nu.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/thirteen-core/claim_c13_nurp.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/thirteen-core/claim_c13_foot.json
