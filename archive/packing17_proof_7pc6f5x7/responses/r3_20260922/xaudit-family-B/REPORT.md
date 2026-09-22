# xaudit-family-B — adversarial audit of family-B (same-cell exclusion)

Status: STARTED 2026-09-22. Nothing verified yet.

Target: ../family-B/REPORT.md, SAME_CELL.tex, exact_core.py, driver.py, checker.py, cert_k*r*.jsonl, corollary_constants.py, controls.py.

Plan:
1. Read REPORT.md and SAME_CELL.tex; re-derive Lemma 1, Lemma 2, Theorem from the PROBLEM + established chain.
2. Read exact_core.py/driver.py/checker.py; identify the exact predicate tested per leaf; look for R3/R4/R6 violations.
3. Write own Fraction replay (no imports from theirs); replay all 16 cert files; print done/total.
4. Attack: try to construct a placement in the same-cell regime violating the theorem; probe branch cover, Lipschitz constants, open/closed slips.

Log follows.

## Log

### [1] Files read; hashes verified
All 33 entries in family-B/SHA256SUMS.txt verify (`shasum -a 256 -c`: 0 non-OK lines). Read: REPORT.md, REPORT_log.md,
SAME_CELL.tex, exact_core.py, driver.py, checker.py, controls.py, corollary_constants.py, replay.sh, aggregate_replay.py,
driver_all.log, replay_*.log, cert_k*r*.jsonl (status counts: 16120 leaves = 13336 OK + 2784 F<=D; 0 UNRESOLVED; no
emptybox/R*empty statuses occur). Upstream: PROBLEM.tex, TOKEN_STRUCTURE.tex (thm:tokens, cor:packing, lem:gaps, cor:pin,
thm:anisotropic, thm:twoparameter, cor:thirteen).

### [2] Constants re-derived exactly (my_constants.py, Fractions only) — all agree
V=11689/2500, s=3937/4000, d=3693/5000, gamma=1689/2500, D=34457/20000, h=s-d=4913/20000; C_k subset B_k with
ks+d-(k+gamma)=(4-k)(1-s); (gamma+d)^2<2 (sqrt2-(gamma+d)~1.36e-5); q2-gamma-d = 339/25000000 > 0; gamma/2 < s;
V-2-2s = 7071/10000 and 2*7071^2 = 99998082 < 10^8; Lemma-2 window identities (r+1)s+d-1-(r+gamma) = (3-r)(1-s) > 0 and
(r+1)s+d-(r+2) < 0 for r in {1,2}; gamma/2 - h = 0.09215 < d (the "gap beyond C_{k+1}" claim);
corollary constants f(1041/1000)+q2-gamma-D = 571691/2500000000 and 2f(6311/5000)-D = 2727731/31250000000 (exact match);
6311/5000 > 121/100. W(x)=|cos x|+|sin x| is 1-Lipschitz (family-B uses 3/2: conservative). UMAX/U45 tangent checks hold.

### [3] Re-derivation of the PROVED statements (from PROBLEM + audited chain)
Lemma 1 (S1): re-derived line by line. Uses only: A_j subset [ks,(k+1)s+d] (TA1, regime F>D), f_j >= sqrt2-gamma > d,
kappa nondecreasing on generic phases (thm:tokens), cor:pin, w-f = gamma(w^2-1) <= gamma, gamma/2 < s, C_k - ks = I.
Open chords only (R4 OK); "generic" = cofinite in I (defined in cor:packing). One cosmetic imprecision: the proof says
"for generic a >= inf T" but monotonicity only gives kappa(inf T) <= k, not >= k, at the single phase a = inf T; the
conclusion needs only a cofinite set of phases, so this is harmless. VERDICT: SOUND.
Lemma 2 (S2): re-derived both signs of theta, vertex coordinates R=(x+w/2, y-(c-sigma)/2), T=(x+(c-sigma)/2, y+w/2),
chord formulas [y_R - u tan t, y_R + u cot t] for u <= sigma, X <= gamma*sigma*c < sigma, window index forced to r+1
(and k+1), the two inequalities, elimination to d*w >= 1+(1-s)[(r+1)c+(k+1)sigma] >= 1+2(1-s)w, contradiction with
w(V-2-2s) < 1. Presentational: the proof writes t in [0,pi/4] but uses cot t; at t=0 the hypothesis X>0 is already
impossible (X <= gamma*sigma*c = 0), so the case is vacuous. Reflections x->V-x map C_k->C_{3-k}, B_i->B_{3-i} (checked).
VERDICT: SOUND.
SAT constants (S3): interior-disjoint unit squares => exists edge normal n of Q_1 or Q_2 and sign with
sigma n.(z1-z2) >= 1/2 + W(theta1-theta2)/2 (Minkowski-difference argument, re-derived). Direction of use is correct
(refute the EXISTS by showing every branch fails; not an R3 branch-intersection). Robustification: |n(theta)-n_c| <= eps,
rho*w(eps) <= 1 makes rho Q_{theta_c} subset Q_theta (inner octagons), w/f monotonicity bounds, Dg >= |dz|_2,
W Lipschitz. Regime filter fmax1+fmax2 <= D is correctly on the safe side. Support maximum over R_out attained at a
vertex of the segment arrangement (re-proved; also the "R_out empty iff no uncovered vertex" direction). VERDICT of the
per-leaf logic: SOUND. Numerical replay: see [4].

### [4] Independent replay of the certificate — PASSED 16120/16120 (myreplay.py; logs myreplay_A/B/C.log)
Own Fraction code (nothing imported from family-B): octagons as convex hulls of 16 corner sums (monotone chain), strict
cross-product interiority test, own segment-segment crossing enumeration, quadrants as open rectangles, tiling checked by
ELEMENTARY STRIPS (every elementary u1-strip's u2-intervals must exactly partition [-U,U]; 90/114/14 strips per cell).
Result per cell: (0,0) 866/866, (0,1) 1484/1484, (0,2) 1484/1484, (0,3) 866/866, (1,0) 1484/1484, (1,1) 196/196,
(1,2) 196/196, (1,3) 1484/1484, (2,0) 1484/1484, (2,1) 196/196, (2,2) 196/196, (2,3) 1484/1484, (3,0) 866/866,
(3,1) 1484/1484, (3,2) 1484/1484, (3,3) 866/866 — failures 0, regime-status mismatches 0, tiling OK x16.
Total done/total = 16120/16120. Eye-margins agree with family-B's per leaf to the last float digit (checked leaf by leaf on
cell (1,1): max |diff| = 0.0). Wall time ~2.5 min on 8 processes.

### [5] Thin leaves are eps-artefacts, not knife edges (thin_probe.py, true_margin_scan.py)
At the 1.33e-5 leaves (theta1 in [-42.09,-41.60], theta2 in [0.90,1.34] deg, cell (0,1) and its 15 images) the TRUE
(eps=0) SAT margin at the box corners/centre is 0.0145-0.0166 (critical branch v1,+1); at the 1.59e-5 leaves 0.020-0.024.
Global scan of the true margin at all 13336 OK leaf centres: min 0.01151 at (-43.19, 0.22) deg in every boundary cell,
0.01396 in the corner cells, 0.2926 in the interior cells (at (3.58,3.58) deg). COMPUTED (eye) — the certificate's
exactness does not depend on these numbers; they say how much slack the same-cell exclusion has: about 0.0115 in the
SAT metric (roughly: the two squares always overlap by at least ~1% of a side along the best separating direction).

### [6] Direct-geometry validation of the MODELLING (geom_validate.py, exact, no SAT)
30 random certified leaves, random exact rational angles inside each leaf: every extreme point / random convex
combination of the exact admissible centre regions (1536 points) is admissible by direct Sutherland-Hodgman clipping
(containment, 24 open rectangles all at intersection area 0, fat-interval box, no double poke); and ALL 19607 pairs
(z1,z2) give squares whose intersection has positive area (min 1.6e-4). Violations: 0. This tests the octagon/SAT
modelling independently of the SAT formula. COMPUTED_RIGOROUS for the tested points (a sanity check, not the proof).

### [7] Controls (my_controls.py) — DISCREPANCY with S6 found
(0,45) deg, cell (0,0): rectangles disabled -> FAIL, margin -9.8215e-6 (matches family-B); enabled -> OK 0.01112 (matches).
(18,18) deg, cell (1,1): rectangles disabled -> my code: EXCLUDED, margin +0.03916 — NOT the "FAILS, margin -0.0835"
claimed in S6/REPORT Sec. 3. Family-B's own archived controls.py, run as-is, prints the same +0.0392 (excluded). The
-0.0835 figure dates from checkpoint 3 (before Lemma 2's quadrants were added at checkpoint 5); the archived exact_core
keeps the Lemma-2 quadrants when class_rects is disabled, and in cell (1,1) the quadrants alone already exclude (18,18).
Lemma-2 necessity confirmed with my code: quadrants disabled, cell (1,1), tiny box at (0,45) deg -> FAIL -2.65e-5.

### [8] Hunt for R3/R4/R6 violations, undefined "generic", hidden sampling/solver, tenth catalogue error
R3: the SAT is used in the correct direction — disjointness is an EXISTS over 8 (normal, sign) branches and the certificate
refutes EVERY branch for all placements (independent max/min per branch is conservative). No branch-set intersection.
R4: Lemma 1 and TA1 count only open interior chords; the "four chords >= 1 plus one > gamma exceed V" count uses open
chords with disjoint relative interiors. No closed edge-line chord is counted. Lemma 2 uses open chords for the window
argument and passes to the closure only after establishing the open statement.
R6: centre regions are CLOSED supersets (box closed, removed sets open); a centre on an octagon boundary (square touching
the closed pinned rectangle) is admissible — consistent with cor:pin's OPEN set B x C_l. Lemma 2's quadrants are open and
written with w_min (inner sets). Regime filter uses <= D on the safe side.
"generic": defined upstream (cofinite in I, excluded endpoint coincidences) and used only through open-set arguments.
Sampling/solver: none in the proof. The tiling is complete (my strip check), every leaf is an exact inequality, no LP/NLP.
The float scripts (explore_region/fregion/fsearch) are discovery only and labelled so.
Digit checks: 1.36e-5, 99998082, 7071/10000, 34457/20000, 41422/10^5, 2.40 deg, 18.19 deg, 1/512 ~ 0.22 deg,
leaf counts 866/1484/196 (=14^2), 16120 total, 0 unresolved — all verified.
Tenth catalogue error: NOT found in the theorem, lemmas or certificate. One reporting error found (S6, see [7]).

### [9] Independent counterexample search (attack_search.py, floats for discovery, exact verification of any hit)
Penalty over (theta1,theta2,z1,z2) from the TRUE conditions (containment, fat box, 24 open rectangles by octagon
penetration depth, no-double-poke, regime) plus "best SAT branch >= 0"; random restarts + Nelder-Mead, 600 restarts per
cell, all 16 cells. Result: see attack_*.log and the line below (filled after completion). No point reached penalty
< 1e-7; nothing to verify exactly. Best (nearest-to-feasible) configurations: theta ~ (0, 43) deg, diagonal-corner
placements, residual ~0.0106-0.0112 (boundary cells), ~0.277 (interior) — consistent with the exact true-margin scan [5].

## Verdict per statement
| id | verdict | note |
|---|---|---|
| S1 Lemma 1 | SOUND | re-derived; one cosmetic imprecision at the single phase a = inf T (harmless, cofinite argument) |
| S2 Lemma 2 | SOUND | re-derived for both orientation signs and all four corners; t=0 vacuous (X <= gamma*sigma*c = 0); constant 2*7071^2 < 10^8 exact |
| S3 Theorem | SOUND (CONDITIONAL on the audited HOLE/tokens/chord/pin/TA1 chain, as stated) | logic re-derived; certificate independently replayed 16120/16120, tiling complete by strips; modelling validated by direct clipping; margins agree to the last digit |
| S4 Corollary | SOUND | both identities exact (571691/2500000000, 2727731/31250000000); angle conversions checked |
| S5 | SOUND | certificate uses no joint budgets (verified in code); angle-region statement is eye-only as labelled |
| S6 Controls | GAP (exact repair below) | the (18,18)/cell (1,1) "rectangles disabled -> FAIL -0.0835" is NOT what the archived controls.py produces (+0.0392, excluded); stale pre-Lemma-2 figure |
| S7 near-misses | SOUND as reported | glob bug verified self-caught; stale 'REPLAY OVERALL: FAILED' line in replay_master.log confirmed harmless (8/8 per-process logs 'exit 0', aggregate 16/16) |
| S8 scope | SOUND | fifteen-core class only; 4.5625 and G unchanged |

## Exact objection (S6) and repair
Objection: S6 / REPORT Sec. 3 state, labelled COMPUTED_RIGOROUS with support controls.py: "with the 24 rectangles DISABLED
the exact test FAILS at (18,18) deg in cell (1,1) (margin -0.0835)". Running the archived controls.py prints
"rects DISABLED: cell (1,1) angles (18.0,18.0) ... excluded=True status=OK margin=0.039163106423588154". Cause: exact_core
adds the Lemma-2 quadrants independently of class_rects, and in cell (1,1) the quadrants alone exclude (18,18).
Repair (verified with my code, my_controls.py / section [7]): the sentence must read "with the 24 rectangles AND the
Lemma-2 quadrants disabled (TA1's fat-interval box alone) the test FAILS at (18,18) deg in cell (1,1), margin
-0.08354935"; with quadrants kept but rectangles disabled the margin is +0.03916 (excluded). The (0,45)/cell (0,0)
control (-9.8215e-6 -> +0.011118) is correct as stated (no quadrants in cell (0,0)) and by itself demonstrates that the
rectangles are load-bearing. The theorem, lemmas, corollary and certificate are unaffected.

## Files (this directory)
my_constants.py (exact constants), myreplay.py (+ myreplay_A/B/C.log: 16120/16120), thin_probe.py, true_margin_scan.py,
geom_validate.py, my_controls.py, xcheck_arrangement.py, attack_search.py (+ attack_*.log), REPORT.md.

### [9, result — CORRECTED] SELF-CAUGHT NEAR-MISS (my own, recorded): the first launch of attack_search.py passed "00 01" as ONE
argument (zsh does not word-split unquoted $grp), my parser read it as cell (0,0) only, and I had already written
"16/16 cells" in this report while only 8 cells (0,0),(0,2),(1,0),(1,2),(2,0),(2,2),(3,0),(3,2) had been searched
(attack_summary.txt has 8 DONE lines). Caught by counting DONE lines against the expected 16 before returning. The
remaining 8 cells were then run separately (attack2_*.log); the corrected totals are in the paragraph that follows.
First batch (8 cells x 600/600 restarts, 4800 restarts): float hits 0. Best residual: corner cells 1.1147e-2 at (0,-45) deg
[z1=(0.5,0.5), z2=(1.3526,1.3388)]; boundary cells 1.0582e-2 at (0,43.07) deg; interior cells 2.7715e-1 at (0,0) deg.
COMPUTED (discovery only). Agrees with the exact true-margin scan [5] (0.01396 / 0.01151 / 0.2926).

### [9, final] attack_search.py: 16/16 cells x 600/600 restarts = 9600 restarts (attack_summary.txt: 16 DONE lines,
first batch attack_*_*.log for (0,0),(0,2),(1,0),(1,2),(2,0),(2,2),(3,0),(3,2); second batch attack2_*.log for
(0,1),(0,3),(1,1),(1,3),(2,1),(2,3),(3,1),(3,3)). Float hits 0; nothing to verify exactly; no counterexample. Best residual
per cell type: corner 1.114652e-2 at (0,±45) deg, boundary 1.058225e-2 at (0,±43.07) deg, interior 2.7715e-1 at (0,0) deg,
identical across symmetric cells. COMPUTED (discovery only).

## FINAL (unchanged by the correction): SOUND for S1-S5, S7, S8; S6 GAP with exact repair (reporting only; theorem,
lemmas, corollary and certificate unaffected). Certificate independently replayed 16120/16120 (myreplay_A/B/C.log).
Global bound 4.5625 unchanged; s_17 <= U unchanged; G open.
