<!-- Materialized by the Team A spawner from this worker's structured final output (workflow run wf_ada48bba-bae). The harness refused some workers' own report-file writes; the text below is the worker's, verbatim. -->

# Result — c13-residual

## Summary

c13-residual (Team A, run 20260923-01, wave 5, family A-13, regime R-C). Inputs at 7bac6d4. The full report is REPORT.txt (the harness refused REPORT.md). Proofs are in C13_RESIDUAL.md. Claims: claim_c13r_{rs,area,t12,wit}.json.

DOMAIN. Seventeen closed unit squares with disjoint interiors in [0,L]^2, L <= V = 11689/2500. Boundary contact is allowed. R-C means exactly four unsigned tilts exceed 1/64 rad; these T squares are labelled by tilt rank. The thirteen A squares have open cores of side s. Chords and bands are open. Pattern types follow C13-TOK: C (K and Lambda constant), X (Lambda constant), Y (K constant), XY (both vary).

DEPENDENCIES. RS, RS-CONST, RS-CERT, BARRIER, C2D and C2D-B12 use only the core lemma (TKPG, inherited-audited). C13-TOK (e),(g) is re-derived as Lemma TOK-eg. NO-ORTH, AH-CONST, T12, T12-C and DIAG also use candidates that an adversary judged SOUND but master has not accepted: the C14P lemmas (BGA, BGA-CURVE, HOME, LINE) and C13-AREA-RC. So they are CONDITIONAL on those. RP3/RP4, MP6/MP7, STRUCT, RP4O1 and NURP are not used.

RESULTS.
(1) Lemma RS: on every axis line the T chords sum to at most V - N(c), where N(c) counts the cores crossing the line. This is the length-sum form of LP. RS-CONST: if Lambda is constant, the cap on band C_l is gamma + m_l, where m is the row profile. Columns work the same way.
(2) RS-CERT: RS(m; B12) is empty for the 8 non-hard profile classes. Here B12 = [11.18,12]x[8.7,12]x[6.2,12]x[0.89,12]. The certificate has 46 boxes and 5,621,760 exact leaves, and coverage is checked exactly. The hard profiles 0111, 1110, 0120, 0210 have exact RS witnesses (slack > 0.1013).
(3) NO-ORTH: if no T square meets two orthogonally adjacent band boxes, then t1 > 28. BARRIER: an orthogonal pair in row l forces at most 2 row-constant tokens in that row.
(4) AH-CONST, the area-Hall relaxation over 77 D4-orbits:
 - HOME class (40 orbits): needs t1 > 28.
 - Types c and d: excluded on the tabulated orthants, including all tilts <= 12.5.
 - Types a and b: not reduced.
(5) T12: if t1 <= 12, a constant Lambda has a hard row profile and a constant K has a hard column profile. A constant pattern must be the central L-tromino.
(6) C2D is a 2D relaxation: RS rows, RS columns, and exact inner bodies tested against occupied band boxes and pairwise. It is empty on [11.18,12]^4, [12,12.25]^4 and [12.25,12.5]^4. It is also empty on all of B12: 11400x11400 leaves, 22.4M checks, 5952 tuples refined, PASS.
(7) T12-C: NO R-C PACKING WITH t1 <= 12 HAS A CONSTANT HOLE PATTERN.
(8) Witnesses: W-RS (above) and W-H. W-H is an exact level-A cover+hide configuration for the HOME class. Its tilts (40.21, 13.91, 3.67, 1.72) pass every certified R-C criterion checked. It violates the footprint labels by 0.0199.
(9) The pattern-free forms PW and MRS are proved but exclude nothing on the tested boxes.

CONTROLS. E1 at U and Team B's E1 at V satisfy RS and the general PW (tight: need 6 = 16-N). E1 is outside R-C. Self-tests pass.

REMAINING. XY patterns; X/Y patterns with hard profiles; t1 > 12 apart from the pattern-specific and diagonal results; the HOME class at the 2D level, where the question is eps-tight (float residual 1.7e-5).

## Status: partial

### C13R-RS — PROVED

In every packing at L <= V, on every horizontal (vertical) line y=c the open chords of the squares with tilt > 1/64 rad sum to at most V - N(c), N(c) = number of near-axis cores whose open projection contains c.

Domain: All packings at L <= V; closed squares, disjoint interiors, boundary contact allowed; open chords.

Replay: `python3 controls_c13r.py (E1 negative control)`

### C13R-RS-CONST — PROVED

In R-C, if Lambda is constant with row profile m then every line in band C_l has T-chord sum <= gamma + m_l; if K is constant, the same for columns with the column profile.

Domain: R-C, types C/X (rows) and C/Y (columns); open bands.

Replay: `n/a (proof; uses Lemma TOK-eg re-derived there)`

### C13R-RS-CERT — COMPUTED_RIGOROUS

For B12 = [559/50,12]x[87/10,12]x[31/5,12]x[89/100,12] (tilt ranks) and each row-profile class 0003,0012,0021,0030,0102,0201,1002,1011 (and reversals), the relaxation RS(m;B12) is empty.

Domain: Relaxation RS(m;B): heights in [w/2,V-w/2], chord sums <= gamma+m_l on every line inside C_l.

Replay: `python3 replay_rs.py rs_T12.json [--rerun 3]`

### C13R-NO-ORTH — CONDITIONAL

In R-C at most three T squares of tilt <= 28 deg have band-box sets without two orthogonally adjacent boxes; hence if no T square meets two orthogonally adjacent band boxes then t1 > 28 deg.

Domain: R-C at L <= V (pattern-free).

Replay: `n/a; conditional on candidates Theorem BGA and Lemma HOME (TEAM-A-R03-C14P-BGA/-PAT, adversary SOUND)`

### C13R-BARRIER — PROVED

If a T square meets C_k x C_l and C_{k+1} x C_l in positive area then at most two tokens have constant row index l (transposed for columns).

Domain: R-C, all hole patterns.

Replay: `n/a (proof)`

### C13R-AH-CONST — CONDITIONAL

Area-Hall relaxation of constant three-hole patterns: HOME class (40/77 orbits) excluded whenever all tilts <= 28; types c (6) and d (23) excluded on the orthants of ah_tables.json (all tilts <= 12.5; (t2,t3,t4)<=(12,12,7) => t1>13.5); types a, b: uniform orthants 11.18..13 not excluded.

Domain: R-C with constant hole pattern (all tokens fixed); orthants with lower ends 0.89 deg.

Replay: `python3 hall_const.py; python3 ah_tables.py (exact; conditional on candidate lemmas BGA-CURVE, HOME, LINE)`

### C13R-T12 — CONDITIONAL

Every R-C packing with t1 <= 12 deg: constant Lambda => hard row profile (0111,1110,0120,0210); constant K => hard column profile; constant pattern => central L-tromino.

Domain: R-C, L <= V, t1 <= 12 deg.

Replay: `replays of RS-CERT and AH-CONST; conditional on C13-AREA-RC and the C14P lemmas`

### C13R-C2D-B12 — COMPUTED_RIGOROUS

The two-dimensional relaxation R2D of the constant central L-tromino (holes (1,1),(1,2),(2,2)) is empty on B12 (tilt ranks) and on [11.18,12]^4, [12,12.25]^4, [12.25,12.5]^4.

Domain: R2D: pairwise disjoint T interiors, occupied band boxes avoided, RS rows (0120) and columns (0210), container.

Replay: `python3 c2d_gen.py '[[1,1],[1,2],[2,2]]' 559/50:12,87/10:12,31/5:12,89/100:12 4 11 OUT.json (~40 min); python3 c2d_prod.py '[[1,1],[1,2],[2,2]]' 559/50:12 4 11`

### C13R-T12-C — CONDITIONAL

No R-C packing with t1 <= 12 deg has a constant hole pattern; no R-C packing with a constant pattern has all four tilts in [11.18,12]^4, [12,12.25]^4 or [12.25,12.5]^4.

Domain: R-C, L <= V.

Replay: `T12 + C2D-B12 replays; conditional on C13-AREA-RC and C14P lemmas (AH-CONST)`

### C13R-PW-MRS — PROVED

Pattern-free phase-wise sums: for every phase b, sum_l ceil(sum_T ch(b+ls)-gamma)^+ <= 3 (PW); with monotone multisets (MRS). No exclusion obtained on the tested residual boxes.

Domain: R-C, all patterns.

Replay: `python3 mrs_cert.py 11:11.25,11:11.25,11:11.25,11:11.25 48 12 100000 (FAIL = unrefuted cell; no claim)`

### C13R-HOME-2D — HEURISTIC

Whether R2D (labels + RS) excludes the HOME class with t1 > 28 is eps-tight: float search residual 1.7e-5, not 0.

Domain: Constant HOME-class patterns, t1 > 28.

Replay: `python3 flt_r2d_margin.py (float only)`

### Witness W-RS (hard row profiles)

Exact rational heights and tilt 2atan(1/10)=11.42 deg satisfy RS(m) on closed bands for m = 0111, 1110, 0120, 0210 (slack > 0.1013): the RS classification T12 is sharp; lost information = pairing of x and y, cores, LP floors.

### Witness W-H (HOME class, level A)

Holes (0,0),(1,1),(2,2): four exact squares (tilts 40.21, 13.91, 3.67, 1.72) disjoint, inside [0,V]^2, avoiding all 13 occupied band boxes, tilt profile in the certified R-C residual: area tools cannot go beyond t1 > 28; it fails labels by 0.0199 (lost: labels, RS, cores). A relaxation witness, not a packing.

## Remaining gap

At t1 <= 12, R-C still has XY patterns (both multisets vary) and X/Y patterns with a hard profile in the constant direction. Above 12, only the pattern-specific results (AH tables, HOME t1 > 28) and the diagonal boxes up to 12.5 are covered. The HOME class with t1 > 28 is undecided at the 2D level (eps-tight). The 1D pattern-free forms cannot separate a varying Lambda from a constant one. Closing these needs a relaxation that couples both coordinate directions for moving patterns, such as row/column-mover barriers inside R2D.

## Adversary should attack

1. RS-CONST: that a constant Lambda makes every token row-constant (the Lemma TOK-eg re-derivation), and that N(c) = 4 - m_l holds on the whole open band.
2. Lemma CHORD: the enclosure directions (tau_lo <= tan(a/2), tau_hi >= tan(b/2)), monotonicity on [0,45] deg, the clamp at 45 deg, and the TiltSet lower-envelope loop.
3. RS certificates: the U_i distances, the strict inequality, interior lines only, the vacuous-order rule, labelling by tilt rank, and the coverage of B12.
4. C2D/C2D-B12:
   - completeness of rs_collect (only refuted or vacuous cells are dropped);
   - the permutation and sign enumeration, and the joint trie search;
   - Lemma INNER: TD computed from rational tan bounds, and the erosion by the centre box;
   - exact clipping, and re-checking RS on refined cells;
   - wide intervals such as t4 in [0.89,12].
5. AH-CONST:
   - a fixed core meets only its own band box;
   - the empty-set case of HOME;
   - LINE applied to an exact orthogonal pair;
   - Hall's condition as the feasibility criterion;
   - orthant monotonicity.
6. BARRIER: the count of cores to the left and right of the free component.
7. T12: that C13-AREA-RC really yields B12, and that the type-a and type-b patterns are disposed of through their profiles.

## Files written

- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/c13-residual/C13_RESIDUAL.md
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/c13-residual/REPORT.txt
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/c13-residual/claim_c13r_rs.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/c13-residual/claim_c13r_area.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/c13-residual/claim_c13r_t12.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/c13-residual/claim_c13r_wit.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/c13-residual/c13r_kernel.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/c13-residual/rslp_cert.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/c13-residual/batch_rs.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/c13-residual/rs_T12.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/c13-residual/rs_T12.log
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/c13-residual/replay_rs.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/c13-residual/rs_collect.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/c13-residual/rs_uniform_12.log
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/c13-residual/rs_uniform_1225.log
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/c13-residual/hall_const.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/c13-residual/ah_tables.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/c13-residual/ah_tables.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/c13-residual/ah_tables.log
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/c13-residual/c2d_cert.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/c13-residual/c2d_dfs.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/c13-residual/c2d_prod.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/c13-residual/c2d_prod_centralL.log
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/c13-residual/c2d_prod_diag_extra.log
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/c13-residual/c2d_gen.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/c13-residual/c2d_gen_centralL_B12.log
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/c13-residual/c2d_gen_centralL_B12.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/c13-residual/pwrs_cert.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/c13-residual/mrs_cert.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/c13-residual/rs_witness.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/c13-residual/rs_witnesses.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/c13-residual/w2d_check.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/c13-residual/witness_H_levelA.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/c13-residual/controls_c13r.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/c13-residual/selftest_c13r.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/c13-residual/rationalize_w2d.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/c13-residual/flt_rslp_dfs.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/c13-residual/flt_witness_W.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/c13-residual/flt_r2d_margin.py
