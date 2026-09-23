<!-- Materialized by the Team A spawner from this worker's structured final output (workflow run wf_6460ae73-908). The harness refused some workers' own report-file writes; the text below is the worker's, verbatim. -->

# Result — sc1-audit

## Summary

sc1-audit REPORT (full text; the harness refused REPORT.md, so the spawner should materialize this. REPORT.txt in the directory is only a replay index, and the existing REPORT.md is only the early progress log.)

OBJECT
- SC1: in the fifteen-near-axis class, the two remaining squares satisfy F = f1 + f2 <= D = 34457/20000.
  - Class: at least 15 unsigned tilts <= 1/64 rad; packing in [0,L]^2 with L <= V = 11689/2500 (container enlarged to V); s = 3937/4000.
- Corollary: both remaining tilts are > 2.40 deg (w > 1041/1000) and at least one is > 18.19 deg (w > 6311/5000).
- Sources:
  - archive/packing17_proof_7pc6f5x7/responses/r3_20260922/family-B/ (SAME_CELL.tex; 16 cert_k*r*.jsonl files with 16120 leaves). Unchanged since c317736; no diff to 8a8f82d.
  - Old audit: xaudit-family-B/REPORT.md.
  - Master check: reviews/master_update_check_20260922_r3/.
- Conventions: interiors disjoint, boundary contact allowed. Open chords, open bands C_k = (ks+d,(k+1)s) and open windows B_i = (i+gamma,i+1). Generic phases are cofinite in I = (d,s).

OVERALL VERDICT: SOUND, conditional on TKPG (thm:tokens, cor:packing, lem:gaps, cor:pin) and the TA1-proof steps (k1 = k2, eq:box).
- I re-derived exactly the steps SC1 uses and found no gap. The TKPG/TA1 audit as a whole belongs to chain-audit-tkpg-ta1.
- There are presentational repairs, one evidence gap (closed by this audit) and two reporting notes. No mathematical objection remains open.
- New candidate: TEAM-A-R02-SC1U (claim.json).

1. ANALYTIC LEMMAS (own derivations)

TA1 steps used by SC1:
- A_j is the open set of abscissae where the vertical chord is > gamma. It has length f_j = w - gamma sin 2t (trapezoidal chord profile).
- At a generic phase a, a probe in A_j forces kappa(a) = its column: a full column would carry chords of total length > 4 + gamma = V.
- A_j lies in (0,V) and is longer than d, so it meets J. Monotone kappa forbids meeting two bands, so A_j lies in [k_j s, (k_j+1)s + d].
- If F > D and k1 != k2, the phase sets T_i are disjoint in I, each of length >= min(h, f_i - d), with sum > h because D - 2d = h. Contradiction, so k1 = k2.
- Rows: lambda ≡ r gives A'_j in [rs, (r+1)s + d]. eq:rows is cor:pin via lem:gaps.
- SOUND given TKPG.

Lemma 1 (pinned columns for all k' != k): SOUND.
- T = ((A1 ∪ A2) ∩ C_k) - ks is nonempty, and kappa >= k for every generic a > inf T.
- For a < inf T (only possible if inf T > d), the probe lies left of both squares, because w - f <= gamma and gamma/2 < s.
- Only imprecision: the single phase a = inf T. It is harmless because the argument needs only cofinitely many phases.

Lemma 2 (no double poke, interior cells): SOUND, re-derived for theta = +t and -t and all four corners.
- X, Y <= gamma sigma c < sigma.
- The chords over C_{k+1} are those with u in (max(0, X-h), X). They are nested, and their union is the open chord at u -> X^-. That chord avoids B, so it lies in one window.
- The vertex y_R lies in (r+gamma, r+2), because (r+1)s + d - 1 - (r+gamma) = (3-r)(1-s) > 0 and (r+1)s + d - (r+2) < 0. This forces the window index r+1.
- Eliminating X and Y gives w(V - 2 - 2s) >= 1. But V - 2 - 2s = 7071/10000 and 2 * 7071^2 = 99998082 < 10^8. Contradiction.
- Presentational repairs:
  - (i) The proof uses eq:box, which the statement does not list. The statement is nonetheless correct as written: eq:box follows from its hypotheses (Lemma-1 conclusion + eq:rows + containment). On C_{k'} with k' != k, the chords avoid B, so they have length <= gamma and are not in A. A has length > d, so it meets only C_k. Add this line.
  - (ii) Restate the "deepest chord ... whichever comes first" sentence as above.
- Exact probe: at 420 exact orientations in the interior cells, the admissible set never meets an open double-poke quadrant (it touches the closed ones).

SAT reduction: SOUND.
- Interior-disjoint convex polygons are weakly separated by a line parallel to one of their edges.
- The half-widths along an edge normal are 1/2 and W(theta1 - theta2)/2.
- The certificate refutes all 8 branches (no branch-set intersection).

2. CERTIFICATE LOGIC AND COVERAGE: SOUND. Each enclosure is proved and points the safe way.
- Normals: eps >= |Delta theta| via atan x <= x, and |n - n_c| <= |Delta theta|.
- W correction: W is 1-Lipschitz, so the producer's 3/4 factor is conservative.
- Inner squares: rho = 1/(1+eps) is valid because w(phi) <= 1 + |phi|, so rho Q_c ⊂ Q_theta.
- Width and f bounds: w is quasi-concave, so its extremes are at endpoints, 1 or sqrt2. f is decreasing, which gives f_min and f_max.
- Lemma-2 quadrants are written with w_min, so they are inner sets.
- Dropping rectangles only enlarges the outer region.
- The support maximum is attained at an uncovered arrangement vertex, because R_out is a closed union of arrangement faces.
- The regime filter is safe.
- Domain: theta(UMAX) > pi/4.
- Coverage (own method, an exact elementary-cell multiplicity count, different from the producer's area+pairwise and the old strips):
  - 16/16 cells: every elementary cell is covered exactly once.
  - 16120 leaves = 13336 OK + 2784 F<=D.
  - sha256 of every cert file equals the master's update_certificate.json and SHA256SUMS.

3. REPLAY: COMPUTED_RIGOROUS, 16120/16120 (every leaf, not a sample).
- My verifier sc1_exact.py imports nothing from the producer or the old auditor. It uses tighter, independent enclosures:
  - exact chord to the farther endpoint frame for the normals;
  - exact rho = 1/max_e w(theta_e - theta_c);
  - exact min of W over the difference interval (exact sign detection of multiples of pi/2);
  - exact 45-degree test.
- Geometry: the outer region is an exact union of closed convex pieces (P \ O = ∪_i P ∩ {n_i.z >= b_i} ∩ {n_l.z <= b_l, l < i}).
- Result: all 13336 OK leaves are certified directly (0 refinements) and all 2784 F<=D leaves are confirmed. Exact minimum margin 0.0047427... >= 47/10000, at cell (0,1), u1 in [0, 1/512], u2 in [-3/8, -95/256].
- Per cell type, the minimum margin is 0.00474 (boundary), 0.00605 (corner) and 0.129 (interior).
- Second pass: my own re-implementation of the producer's enclosures also passes 16120/16120, with minimum 1.3319e-5, equal to the producer's recorded value. On 72 leaves it reproduces the producer's float margins to relative 1.6e-16.
- Region soundness (direct geometry: contact lines from extreme vertices, admissibility by exact intersection AREA): 25665 admissible extreme points at 456 exact orientations in 57 adversarial leaves. None lies outside my outer regions. The exact true SAT margin at 912 orientation pairs is >= 0.010617.
- Load-bearing:
  - Without the 24 rectangles, OK leaves fail: 142/714 in cell (0,0), 580/1264 in cell (0,1), 16/92 in cell (1,1).
  - Without Lemma 2, 128/368 interior OK leaves fail (minimum -0.110).
- Disclosure: I read the producer's exact_core.py, checker.py and driver.py. I ran no producer or old-auditor code.

4. COROLLARY: SOUND.
- Exact margins: f(1041/1000) + q2 - gamma - D = 571691/2500000000 and 2 f(6311/5000) - D = 2727731/31250000000.
- Angles, via a Machin enclosure of pi and alternating-Taylor enclosures: angle(1041/1000) = 2.400091 deg and angle(6311/5000) = 18.190390 deg. So 2.40 and 18.19 are rounded DOWN; 2.41 or 18.20 would overclaim.
- Optimal widths: w* = 1.04156189 (2.434 deg) and w** = 1.26226186 (18.196 deg).
- Cosmetic: a comment in the producer's corollary_constants.py says "about 2.41 deg".

5. NEGATIVE CONTROLS: PASS.
- E1 at U (60-digit decimals read as exact rationals): 10 tilts <= 1/64 and 7 above, so it is OUTSIDE the class.
- Team B's exact rational packing at V (git show 49d4f23): 10 and 7, also outside.
- Relaxation witnesses, F exactly: PAIR-WITNESS 1.477993, N1 1.509881, the s' witness 1.509880 (D(s') = 1.72288), NCORE_r1 1.720381. All have F <= D, so SC1 excludes none of them.
- Eps near-miss: the diamond centred at (V/2, V/2), found by a run-01 float search, violates eq:box for k = 1, 2 by only (f - d)/2 = 6.786e-6.
  - So the boundary of the excluded regime (TA1's same-band step) is eps-sensitive, while the overlap inside the regime is macroscopic.

EVIDENCE GAP (closed)
- The 9 logs listed in family-B SHA256SUMS (driver_all.log, replay_*.log) are absent from the archive, as are the old auditor's replay logs.
- My out/aggregate_own.json and out/aggregate_prod.json are now the surviving replay record.

REPORTING NOTES
- The old S6 objection is confirmed: at (18,18) deg in cell (1,1), rectangles off gives +0.0392, and rectangles plus Lemma 2 off gives -0.0835.
- The producer's control "(0,45) deg in cell (0,0), rectangles disabled => FAIL -9.8e-6" is an enclosure artefact. With exact W the test passes (+4.1e-6): TA1 alone excludes exactly (0,45) deg by about eps. The non-vacuity of the rectangles is shown by the cell-wide counts instead.

NEW CANDIDATE TEAM-A-R02-SC1U (COMPUTED_RIGOROUS; needs a non-author adversary)
- Statement: for every cell and all orientations with F > D, and all centres in the individual-condition sets, every SAT branch satisfies c_n - sigma n.(z1 - z2) >= 47/10000. Equivalently, the penetration depth is >= 0.0047.
- This replaces the retracted sampled 0.0115 figure (STATUS Correction 5) with a uniform certified bound. It adds robustness, not coverage.

OPTIONAL EXPERIMENT (not completed; no result claimed)
- Certifying the interior cells without Lemma 2 by refinement toward 45 deg. It was stopped under machine load (about 57 on 10 CPUs).
- It is feasible in principle: a u-box of half-width 1e-6 at (0,45) deg passes without Lemma 2.

REPLAY (run in teams/team-a/runs/20260923-01/sc1-audit with /opt/homebrew/bin/python3; stdlib Fractions only)
- coverage_check.py -> "COVERAGE: PASS (16/16 cells exact cover)"
- leaf_replay.py own <cells> (sharded) then aggregate.py own -> "cells passed 16/16 ... failures 0; min margin 0.00474274785221842 / exact min margin >= 47/10000: True / PASS"
- leaf_replay.py prod <cells> then aggregate.py prod -> PASS
- region_soundness.py -> "REGION SOUNDNESS: PASS"
- lemma_constants.py -> "31 items PASS"
- controls_e1_witnesses.py -> "NEGATIVE CONTROLS: PASS"
- lemma2_probe.py
- rects_loadbearing.py

REMAINING GAP
- The branch F <= D of the fifteen-core class is untouched.
- Classes with fewer than 15 near-axis tilts are outside SC1.
- SC1 stays conditional on the re-audit of TKPG/TA1.
- G and the Lean objective are unresolved.

## Overall

SC1 is SOUND, conditional on TKPG and the TA1-proof steps (re-derived, no gap found). Lemmas 1 and 2 are re-derived; they need only presentational repairs. The certificate logic is sound. Coverage is an exact cover 16/16 by my own method. My own independent verifier replays all 16120 leaves with 0 failures, and a re-implementation of the producer's enclosures also passes. The corollary thresholds 2.40 and 18.19 deg are rounded down. E1 and all witnesses are unaffected. Evidence gap (missing logs) closed. New candidate TEAM-A-R02-SC1U: a certified uniform SAT overlap >= 47/10000 on F>D. The F<=D branch and G remain open.

### SAME_CELL Lemma 1 (lem:cols: in the regime F>D each remaining square avoids C_k' x B for all k' != k) — SOUND

Re-derived. A1 and A2 lie in an interval of length D with total length > D, so they intersect; the union meets C_k. T is a nonempty open subinterval of I. kappa >= k for every generic a > inf T. For a < inf T (only when inf T > d), the probe lies left of both squares since w - f <= gamma and gamma/2 < s; k' > k is symmetric. An open intersection would contain a generic probe segment.

Repair / gap: Presentational: the proof claims kappa >= k at the single phase a = inf T, which is not shown. Harmless, because the argument uses only cofinitely many phases.

Evidence: /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/archive/packing17_proof_7pc6f5x7/responses/r3_20260922/family-B/SAME_CELL.tex, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/sc1-audit/lemma_constants.py

### SAME_CELL Lemma 2 (lem:corner: no double poke in interior cells k,r in {1,2}) — SOUND

Re-derived for theta = +t and -t and all four corners (reflections map C_k to C_{3-k} and B_i to B_{3-i}). X, Y <= gamma sigma c < sigma. The chords over C_{k+1} are those with u in (max(0,X-h), X); their union is the open chord at u -> X^-, which lies in the window [r+1, r+1+gamma] because y_R lies in (r+gamma, r+2). Elimination gives w(V-2-2s) >= 1, contradicting 2*7071^2 < 10^8. Exact probe: 420 exact orientations, 0 double-poke hits. The lemma is load-bearing: without it, 128 of 368 interior OK leaves fail.

Repair / gap: Presentational. (i) The proof uses eq:box, which the statement does not list. The statement is still correct: eq:box follows from its hypotheses, because chords over C_{k'} (k' != k) avoid B, so they are <= gamma and not in A; A has length > d, so it meets only C_k. Add this line. (ii) Rewrite the 'deepest chord ... whichever comes first' sentence as the nested-union argument above.

Evidence: /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/sc1-audit/lemma2_probe.py, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/sc1-audit/out/lemma2_probe.json

### Theorem reduction: regime split F>D, use of TA1 steps (k1=k2, eq:box, rows) and TKPG (cor:pin), SAT branches — SOUND

TA1 steps re-derived: A_j length f_j; a probe in A_j forces kappa; A_j meets exactly one band (monotone kappa), so it lies in [k_j s, (k_j+1)s+d]; the same-band step works via min(h, f_i - d) sums > h = D - 2d; row analogue; eq:rows from cor:pin and lem:gaps. SAT with constant 1/2 + W(Delta)/2 is exact, and all 8 branches are refuted. Open chords only; generic phases are cofinite.

Repair / gap: CONDITIONAL on TKPG and the TA1 proof, which are inherited-audited and re-audited by chain-audit-tkpg-ta1. I found no gap in the steps SC1 uses.

Evidence: /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/archive/packing17_proof_7pc6f5x7/responses/master-parallel-20260922/TOKEN_STRUCTURE.tex

### Certificate logic: per-leaf assertion and enclosure directions (eps, normals, W, rho, w/f bounds, quadrants, dropped rectangles, support via arrangement vertices, Dg, regime filter, domain UMAX) — SOUND

Each bound is proved to point the safe way. W is 1-Lipschitz, so the 3/4 factor is conservative. rho = 1/(1+eps) is valid by w(phi) <= 1+|phi|. The support maximum lies at an uncovered arrangement vertex because R_out is a closed union of faces. theta(UMAX) > pi/4. My own region code with the producer's enclosures reproduces the producer's margins to relative 1.6e-16 on 72 leaves.

Repair / gap: none

Evidence: /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/sc1-audit/sc1_exact.py

### Coverage: the 16120 leaves tile [-UMAX,UMAX]^2 in each of the 16 cells — SOUND

Own exact elementary-cell multiplicity check (a different method from the producer's area+pairwise and the old auditor's strips). 16/16 cells: every elementary cell is covered exactly once. 13336 OK + 2784 F<=D. Hashes equal the master's update_certificate.json and SHA256SUMS. COMPUTED_RIGOROUS.

Repair / gap: none

Evidence: /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/sc1-audit/coverage_check.py, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/sc1-audit/coverage_summary.json

### Independent leaf replay (all 16120 leaves) — SOUND

Own verifier with independent, tighter enclosures. 16120/16120, 0 failures, 0 refinements. Exact minimum margin 0.0047427 >= 47/10000. My re-implementation of the producer's enclosures also gives 16120/16120, with minimum 1.3319e-5 (equal to the producer's). Region soundness: 25665 exactly admissible extreme points, none outside my outer regions; exact true SAT margin >= 0.0106 at 912 orientation pairs. The rectangles are load-bearing (142, 580 and 16 failures without them). Full coverage, not a sample.

Repair / gap: none

Evidence: /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/sc1-audit/leaf_replay.py, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/sc1-audit/aggregate.py, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/sc1-audit/out/aggregate_own.json, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/sc1-audit/out/aggregate_prod.json, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/sc1-audit/region_soundness.py, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/sc1-audit/out/region_soundness.json

### Corollary thresholds (2.40 deg with w > 1041/1000; 18.19 deg with w > 6311/5000) — SOUND

Exact margins 571691/2500000000 and 2727731/31250000000. Rigorous angle enclosures (Machin pi, alternating Taylor): 2.400091 deg and 18.190390 deg, so both are rounded DOWN. Optimal widths are w* = 1.04156189 (2.434 deg) and w** = 1.26226186 (18.196 deg).

Repair / gap: Cosmetic only: the producer's corollary_constants.py comment 'about 2.41 deg' overstates the angle; the theorem text is correct.

Evidence: /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/sc1-audit/lemma_constants.py, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/sc1-audit/out/lemma_constants.json

### Negative controls: E1, Team B rational packing at V, PAIR-WITNESS, N1, s' witness, NCORE_r1 — SOUND

E1 at U and Team B's packing at V each have 10 tilts <= 1/64 and 7 above, so both are outside the class. The witnesses' exact F values are 1.477993, 1.509881, 1.509880 (s') and 1.720381, all <= D. SC1 excludes none. The eps near-miss (diamond centred at (V/2,V/2)) violates eq:box by only 6.786e-6, so the regime boundary is eps-sensitive.

Repair / gap: none

Evidence: /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/sc1-audit/controls_e1_witnesses.py, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/sc1-audit/out/controls_e1_witnesses.json

### Evidence integrity: replay logs of the producer and the old auditor — REPAIRABLE

All 25 present family-B files hash-verify. The 9 logs listed in SHA256SUMS (driver_all.log, replay_*.log) and the old auditor's replay logs are absent from the archive, so no replay log survived.

Repair / gap: Closed by this audit: out/aggregate_own.json and out/aggregate_prod.json plus the per-cell replay JSONs are the surviving record.

Evidence: /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/archive/packing17_proof_7pc6f5x7/responses/r3_20260922/family-B/SHA256SUMS.txt

### Producer control statements (REPORT Sec. 3: rectangles-disabled controls) — REPAIRABLE

The old S6 finding is confirmed: at (18,18) deg in cell (1,1), +0.0392 with the rectangles off, and -0.0835 with the rectangles and Lemma 2 both off. New: the (0,45) deg control in cell (0,0) ('rectangles disabled => FAIL -9.8e-6') is an enclosure artefact. With exact W it passes (+4.1e-6), because TA1 alone excludes it by about eps.

Repair / gap: Reporting only: use the cell-wide load-bearing counts (rects_loadbearing.py) as the non-vacuity control.

Evidence: /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/sc1-audit/out/controls_mechanism.json, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/sc1-audit/out/rects_loadbearing.json

### New candidate TEAM-A-R02-SC1U: uniform certified SAT overlap >= 47/10000 on the regime F>D — SOUND

Every OK leaf has an exact own margin >= 0.0047427, and every (theta1,theta2) with F > D lies in an OK leaf. Hence c_n - sigma n.dz >= 47/10000 for all branches and all centres in the individual-condition sets, i.e. penetration depth >= 0.0047. This replaces the retracted sampled 0.0115 figure (Correction 5).

Repair / gap: Candidate authored by this worker; it needs a non-author adversary. It adds robustness only, not coverage.

Evidence: /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/sc1-audit/claim.json

## excluded_domains_if_sound

Fifteen-near-axis class (at least 15 unsigned tilts <= 1/64 rad) at L <= V = 11689/2500, s = 3937/4000.
- The branch F = f1 + f2 > D = 34457/20000 is empty.
- Hence in this class both remaining tilts are > 2.40 deg (w > 1041/1000) and at least one is > 18.19 deg (w > 6311/5000).
- Relaxation level: every pair satisfying the SC1 individual conditions with F > D overlaps with SAT penetration depth >= 47/10000.
NOT excluded:
- the F <= D branch;
- every class with fewer than 15 near-axis tilts (E1 has 10).

## adversary_should_attack

Attack TEAM-A-R02-SC1U and my verifier.
(1) The enclosures in sc1_exact.angle_data and wmin_difference:
  - that |theta - theta_c| and w(theta - theta_c) are maximal at the box endpoints;
  - the exact detection of multiples of pi/2 in the difference interval (for Delta beyond ±pi/2 it returns W_min = 1, which is conservative);
  - rho = 1/max_e w(theta_e - theta_c).
(2) The piece decomposition in subtract_open/clip, including degenerate pieces, the closed versus strict half-plane choices and the octagon skip test.
(3) The interpretation of the margin as penetration depth.
(4) The TA1 steps and the 'eq:box follows from the Lemma-2 hypotheses' remark.
(5) Whether the cell set and the transposition cover every fifteen-core configuration.

## Files written

- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/sc1-audit/REPORT.md
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/sc1-audit/REPORT.txt
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/sc1-audit/claim.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/sc1-audit/sc1_exact.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/sc1-audit/coverage_check.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/sc1-audit/coverage_summary.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/sc1-audit/leaf_replay.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/sc1-audit/aggregate.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/sc1-audit/region_soundness.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/sc1-audit/lemma_constants.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/sc1-audit/controls_e1_witnesses.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/sc1-audit/lemma2_probe.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/sc1-audit/rects_loadbearing.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/sc1-audit/interior_without_lemma2.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/sc1-audit/out/aggregate_own.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/sc1-audit/out/aggregate_prod.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/sc1-audit/out/replay_own_k{0..3}r{0..3}.json (16 files)
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/sc1-audit/out/replay_prod_k{0..3}r{0..3}.json (16 files)
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/sc1-audit/out/region_soundness.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/sc1-audit/out/lemma_constants.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/sc1-audit/out/controls_e1_witnesses.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/sc1-audit/out/controls_mechanism.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/sc1-audit/out/lemma2_probe.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/sc1-audit/out/rects_loadbearing.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/sc1-audit/logs/
