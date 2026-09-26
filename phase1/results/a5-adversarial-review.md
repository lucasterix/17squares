# Result: a5-adversarial-review

## label
a5-adversarial-review

## verdict
accepted-with-repairs

## issues
- {"severity": "minor", "location": "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/A/a4-lemmas/local_e1.tex: status table, Thm 8.2 (thm:main), Lemma 7.1, Lemma 6.2, Prop 3.2", "description": "The written chain is out of date and no single document states the assembled theorem with all its hypotheses. Thm 8.2 is still labelled OFFEN with rho_s = 0.005, and step (4) still uses the crude radius 2 kappa/K ~ 6e-4. Lemmas 7.1 and 6.2 are still labelled FLOAT. The assembled statement exists only in a2 Cor 7.1 (conditional on SLOT, which a2 did not check) and in a3's STATE assembly remark. Repair: write one theorem at rho* = min(17/1000, 1/100, 1/100) = 1/100. Cite Lemma 6.1 (r = 17/1000), a4b's SLOT theorem at rho = 1/100 (level 5), Lemmas 4.1 and 5.1, and a2's Thm boot with eps = 0 and delta_max = r = 1/100 as the replacement for step (4).", "counterexample_or_test": "Documentation gap, not a mathematical error. I re-derived the assembly step by step and it closes; see what_holds."}
- {"severity": "minor", "location": "local_e1.tex Lemma 2.3 (lem:label); task text 'unique D4/matching for chart radius < 1/(2 sqrt2)'", "description": "The claimed uniqueness radius 1/(2 sqrt2) is NOT established. a4b found the proof gap: the two labellings may use different 13-subsets. The repair (at least 9 shared squares, plus the certified table N(g,1/10) <= 7 in arb, <= 8 exactly by a3) only gives rho <= 1/30. Nothing depends on the larger radius: Thm 8.2 step (1) only needs SOME (g,pi) with delta_{g,pi}(P) <= rho*, and delta is a minimum over a finite set, so one exists. Repair: reword step (1), and never cite the 1/(2 sqrt2) radius.", "counterexample_or_test": "Logical reading of Lemma 2.3's proof, following a4b's Remark 5. No counterexample to uniqueness at radii <= 1/30 was sought or needed."}
- {"severity": "minor", "location": "local_e1.tex Thm 8.3 (thm:growth); a2 summary 'A4's conjectured form (kappa = c/2, r_boot = 8e-3) is certified'", "description": "The side-growth constant is certified as 0.006741, which is BELOW c/2 = 0.0067410172609 (c_B' LP value 0.0134820345218). What is established for genuine packings is L - U > 0.006741 delta for 0 < delta <= 1/125, and L - U > 0.006 delta for 0 < delta <= 1/100. The literal statement L - U >= (c/2) delta remains VERMUTUNG, with overwhelming FLOAT evidence. a3's 'c/2 up to 1/100' is single-code and near-critical (it fails with 1% widening), so it also stays VERMUTUNG.", "counterexample_or_test": "Constant comparison: 0.006741 < 0.00674101726. FLOAT (a5, genuine packings, 78 coordinate directions): min (L-U)/delta = 0.013788 at delta = 0.002, 0.014703 at 0.008 and 0.015007 at 0.01, all on face th7+. The chart minima are identical (0.014703 and 0.015007)."}
- {"severity": "minor", "location": "Independence of checkers (a1b, a2, a4b, a3)", "description": "The a1b checker descends from A1's checker. The a2 checker and both a4b checkers were written by the producing agents. The only cross-agent verification of each numerical input is a3 (Node), a single agent, which takes a2's multipliers and a4b's npz cell decisions as certificate data. The human lemmas had no second reader before this review; I checked them line by line (see what_holds). I did NOT re-run the SLOT replays (1 GB of npz). I relied on the logs of three codes and verified that the npz files on disk match the SHA-256 recorded in a3's MANIFEST (cert_bb_rho0.01_L5 940348db..., cert_slot_rho0.01_L5 cc40b454...).", "counterexample_or_test": "I re-ran a3's bootreplay (copied into a5-review/a3copy/; hash-identical to a3's bootreplay.mjs and klib.mjs) on the current a2 files. eps0 at delta = 1/100: 32/32 classes, max beta 2.93e-10, exit 0. Two-sided 0.006741 at delta = 1/125: 32/32, max beta 0.67485, exit 0. Negative control with S4 dropped: 0/32, exit 1."}
- {"severity": "minor", "location": "local_e1.tex Prop 3.2(d) (family description)", "description": "The explicit description of the family (slide ranges Delta u4, Delta u13, s2 <= 0.11124, rattler angles, and the converse 'every point of hat-F is a member') is FLOAT. The implication does not use it: Fam is DEFINED by 'core exactly at E1', and the chart proves z = 0. Parts (a)-(c) no longer depend on FLOAT input: SLOT(0) is the rho -> 0, L = U case of a4b's certified theorem.", "counterexample_or_test": "The FLOAT extremes I found (x2 <= 0.61189; u4 and u13 in [-0.1283, -0.0555] with core within 0.01) agree with A4's family ranges plus the core perturbation, and with a3's break4 numbers."}
- {"severity": "minor", "location": "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/A/a1b-chartBprime/certs_Bprime.json (member row lists, pair (11,16) option 1)", "description": "This is a format caveat, not a math error. Member row lists are not position-aligned with lam, so they are valid only after exact gradient matching. a2common.align() matches members to the representative by exact-gradient signature, which is a per-member bijection. build_classes then takes Hessian maxima over the aligned rows, so the bootstrap's class-level Hessian bounds are valid for every raw branch.", "counterexample_or_test": "Code reading of a2common.py lines 206-252; a3 re-aligned independently."}
- {"severity": "minor", "location": "Rule-5 negative control for the fixed-side radius certificate", "description": "The control 'a genuine near-E1 17-square configuration at side U-1e-9 inside the claimed region must not be excluded' is vacuous if the theorem is true. a2 and a3 substitute relaxed-chart configurations; I added genuine 16-square packings instead.", "counterexample_or_test": "a5_power_chart.py. Genuine packings at L < U with square 2, 4 or 13 removed satisfy all wall and pair rows of chart B' (min -4e-15). Each violates exactly the row that cannot be derived without the removed square: shelfmid -0.010, S4 -0.0075, S13 -0.0112. Removing 9 gives no L < U (min L-U -1e-14)."}

## what_holds
- Logical completeness, fixed side (rho* = 1/100). Take P in [0,U]^2 with delta(P) <= 1/100, and a minimising (g,pi), which exists because delta is a finite minimum. Then:
- Lemma 6.1 (r = 17/1000 >= 1/100): each core contact pair is separated by an E1-tight line. This fixes a raw branch b; the wall and pair rows hold.
- a4b SLOT (rho = 1/100, level 5, L <= U+1e-4): labels 2, 4, 9, 13, designated-line validity (a), STRUT hypotheses (b), SHELF hypotheses (c).
- Lemma 4.1 (case A with tan(|phi|/2) <= 1/2-|beta|, or case B with |f| <= 1/2, h >= 1/2) gives S4, S13 >= 0.
- Lemma 5.1 (with Q2 in {y >= 0}, |psi| < pi/4) gives shelfmid >= 0.
- So (z, d_L = 0) solves Sigma_b with |z|_inf <= 1/100, and a2's Thm boot (eps = 0, delta_max = r = 1/100) gives z = 0, i.e. P is in g^{-1}Fam.
- Walls 1, 6, 15 at x = 0 and 5, 11, 14, 16 at x = U: no packing in a square of side L < U has delta <= 1/100.
No step is missing.
- Side growth for GENUINE packings (a3's upgrade of a2's OFFEN) is valid: L-U > 0.006741 delta for 0 < delta <= 1/125, and > 0.006 delta for delta <= 1/100.
- If L > U+1e-4 the claim is trivial.
- Otherwise a4b's SLOT applies: walls use L_max = U_hi + 1e-4, and the stage-1 centre domain [1/2,17/4]^2 contains [1/2, L-1/2]^2 because L - 1/2 <= 4.1756 < 4.25. The angle domain [-1,5/8) has length > pi/2.
- Human lemmas checked line by line by a5, no error found:
- SAT, Lemma 2.1;
- STRUT, Lemma 4.1 (i)-(iii) and Cor 4.2;
- SHELF midpoint, Lemma 5.1, both cases, including the projection of edge 1 of Q2 and M6 on the line of edge 3 of Q6;
- the statement and use of Lemma 6.1;
- a4b Lemma 1 (support-form SAT) and Lemma 2 (enclosures), and the stage 1-5 soundness arguments (capacity, triangle clusters, octree coverage, per-bin stage-5 formulas);
- a2's Thm boot and Thm boot2: the Taylor remainder sign with lam >= 0, corner bounds for the bilinear and Hessian terms, monotonicity in delta that covers all delta <= delta_max, and the induction.
- Hidden assumptions: all consistent.
- Labelling: existence suffices.
- Rattler 9: dropped, used only for SLOT counting; the power control shows removing 9 does not allow L < U.
- Coupled 4-13 slides and the square-2 slide (up to 0.111): outside the chart; the certified SLOT margins cover them.
- SAT branch changes: all 128 raw branches are certified.
- Sup norm mixing lengths and radians: used identically in delta, Lemma 6.1, SLOT's rho-box and a2's B(r).
- Anchoring: container [0,U]^2 for the fixed side; [0,L]^2 with D4 on [0,L]^2 and L <= U+1e-4 for side growth.
- Edge and vertex labels: the representative within pi/4 of the E1 angle everywhere.
- Exactness: every numerical input is VERIFIZIERT-EXAKT by at least 2 codes, one of them cross-agent (a3):
- E1: A1 and a3;
- chart B' zero cones and moduli: a1b and a3;
- Hessian box bounds: a2 and a3;
- bootstrap certificates: a2 checker and a3, and re-run by a5;
- SAT validity at 17/1000: a4 arb, a4 mpmath, a3 interval;
- SLOT at 1/100 level 5: a4b check_exact, a4b check2_vertex, a3 slotcheck.
The certificate files on disk have the SHA-256 reported by a1b and a2 and recorded in a3's MANIFEST. No float is used as a bound in the chain.
- a5 FLOAT falsification found no counterexample:
- fixed-side genuine break search, 795 runs (rho 0.01 and 0.017): min L-U = -4.9e-13, at the family;
- chart isolation at d_L <= 0, all 128 branches (384 runs): |z| <= 9.5e-11;
- growth over all 78 coordinate directions (genuine packings) and all 128 branches (chart): min ratio 0.0137-0.0150, 0 violations of 0.006741 or 0.006;
- SLOT quantities over genuine packings at rho 0.005 and 0.01: all well inside a4b Table 1 (strut-4 slack >= 0.156 against certified 0.0048);
- 9 forced-pose scenarios (4 or 13 axis-parallel or tilted by 15-20 deg, 2 by 12 deg, 9 by 45 deg): all infeasible;
- Lemma 6.1 box maximisation: worst non-tight line (7,8)/(7,3) at -0.00308, below the certified -0.00219.
- Power controls behave as claimed:
- Genuine packings: removing 4, 13 or 2 gives L-U = -1.19e-4, -2.73e-3 or -6.53e-4 at delta = 0.01, matching A4's chart slopes -0.01348, -0.2733 and -0.0672.
- Chart: without S4, S13 or shelfmid, |z| = 0.01 is feasible at d_L <= 0 in 16/16 sampled branches.

## summary
**Verdict: accepted-with-repairs.** I did not find anything that refutes the chain, and none of the problems I found affects the mathematics.

**What is established.**
- **Fixed side.** Take any packing of 17 unit squares in [0,U]^2 whose 13 core squares are within anchored sup-norm chart distance 1/100 of E1 or of a D4 image (positions and angles mod pi/2, in radians). Then the core is exactly E1, so the packing is in the E1 family. It follows that no packing in a square of side L < U lies within 1/100 of E1. Here rho* = min(0.017, rho_SLOT = 1/100 at level 5, rho_B' = 1/100) = 1/100.
- **Side growth for genuine packings.** L-U > 0.006741 delta for 0 < delta <= 1/125, and L-U > 0.006 delta for delta <= 1/100.

**What I checked.**
- **Implication, step by step:**
  - Lemma 6.1 gives the pair rows and the branch.
  - SLOT gives the labels, designated-line validity and the STRUT and SHELF hypotheses.
  - Lemmas 4.1 and 5.1 then give the strut and midpoint-shelf rows.
  - a2's bootstrap gives z = 0.
- **Human lemmas, line by line:** SAT, STRUT, SHELF, a4b Lemmas 1-2 and stages 1-5, and a2's one-sided and two-sided bootstrap theorems. I found no error.
- **Certificates:** the files on disk have the same hashes as the files a3 checked. I re-ran a3's replay code:
  - fixed-side certificate at 1/100: 32/32 classes, exit 0;
  - two-sided certificate at 1/125: 32/32, exit 0;
  - negative control with S4 dropped: 0/32, exit 1, as required.

**Break attempts (own code, FLOAT).**
- genuine packings minimising L;
- side growth along all 78 coordinate directions;
- chart isolation and growth on all 128 branches;
- extremes of every SLOT quantity;
- non-core squares forced into poses outside the certified bins;
- maximising the Lemma 6.1 lines over the box;
- power controls: removing 2, 4 or 13 lets L drop below U, removing 9 does not.

None found a counterexample. The observed growth ratio is at least 0.0137, about twice the certified 0.006741.

**Repairs needed.**
1. **local_e1.tex is out of date.** Thm 8.2 is still labelled OFFEN with rho_s = 0.005 and the crude radius in step 4. The assembled theorem should be written in one place.
2. **Lemma 2.3's radius 1/(2 sqrt2) is unproven.** The repaired proof only gives rho <= 1/30. Nothing depends on it: step 1 only needs some minimising (g, pi), which always exists.
3. **The side-growth constant is 0.006741, not c/2.** 0.006741 is below c/2 = 0.0067410172, so "L - U >= (c/2) delta" remains VERMUTUNG. a3's "c/2 up to 1/100" is also VERMUTUNG.
4. **Independence rests on a3.** The a2, a4b and a1b checkers were written by the producing agents (a1b's descends from A1's), so a3 is the only other agent that checked each input numerically.
5. **Family ranges (Prop 3.2(d)) are FLOAT.** The implication does not use them.

**Not done.** I did not re-run the SLOT replays (they need 1 GB of extracted npz files). I did not re-derive E1 from the source tex. All my own tests are FLOAT and produce no new certificates.

Files are in /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/A/a5-review:
- STATE.md
- MANIFEST.json (SHA-256 3bca444e7230fe3664bcabbd99f04b343549913776d46d27cdc5b7b07a7b29cc; 57 own files, 20 external inputs)
- a5_model.py, a5_break.py, a5_target.py, a5_chart.py, a5_chart_growth.py, a5_chart_negctl.py, a5_power_chart.py, a5_satvalid.py, a5_swap.py
- a3copy/ (re-run replays)
- run_*.log and *.json results

## independent_checks_run
- a5_model.py (own E1 model from e1_exact.json at 50 digits): E1 is a genuine packing with 22 contact pairs; S4 = S13 = shelfmid = 0; beta4 = 0.2928, beta13 = -0.0916 (FLOAT)
- a5_break.py fixed-side break, genuine 17-square packings, SLSQP with line re-selection and an all-lines check: rho 0.01 big starts 294/300 genuine, min L-U = -4.9e-13; rho 0.017 295/300, min -2e-14; rho 0.01 200 runs, min -5e-14 (FLOAT; no break)
- a5_break.py 78-direction side growth (z_j = +-delta forced) for delta 0.002, 0.008, 0.01: min (L-U)/delta = 0.013788, 0.014703, 0.015007 (face th7+); 0 violations of 0.006741 or 0.006 (FLOAT)
- a5_break.py power controls, remove one square: 4 -> L-U = -1.19e-4; 13 -> -2.73e-3; 2 -> -6.53e-4; 9 -> -1e-14 (FLOAT; the optimiser can find descent, and 9 is a true rattler)
- a5_target.py at rho 0.005 and 0.01, L <= U+1e-4: extremes of 25 SLOT quantities over genuine packings, all inside a4b Table 1 (strut-4 slack min 0.1559, strut-13 0.3608, shelf margin 0.3881, x2 max 0.6119, |th2| <= 0.10 deg); S4, S13 and shelfmid never negative (FLOAT)
- a5_chart.py iso (own chart rows retyped from CHART_Bprime.md, all 47 rows vanish at z = 0 in all 128 branches): max sigma*z_j at d_L <= 0, |z| <= 0.01, 384 runs, all |z| <= 9.5e-11 (FLOAT)
- a5_chart_negctl.py: with S4, S13 or shelfmid dropped, |z| = 0.01 is feasible at d_L <= 0 in 16/16 branches (power control, FLOAT)
- a5_chart_growth.py (all 128 branches, th7+ plus a random target): delta 0.008 min d_L/delta = 0.014703; delta 0.01 min 0.015007; 0 violations (FLOAT)
- a5_power_chart.py: genuine 16-square packings at L < U satisfy all wall and pair rows of chart B' and violate exactly the row that needs the removed square (FLOAT)
- a5_satvalid.py: maximisation over the r = 17/1000 box for the 97 non-tight lines of the core contact pairs; worst is (7,8) line (7,3) at -0.00308, and no line separates; 23/23 tight lines reach >= 0 (FLOAT)
- a5_swap.py: 9 forced-pose scenarios (4 or 13 axis-parallel or tilted, 2 tilted, 9 at 45 deg), core within 0.01, L <= U+1e-4: none yields a genuine packing (FLOAT)
- Re-run of a3's bootreplay.mjs (copied into a3copy/, hash-identical) on the current a2 certificates: eps0 delta = 1/100 32/32, exit 0; two-sided 0.006741 delta = 1/125 32/32, exit 0; NEG drop S4 0/32, exit 1 (VERIFIZIERT-EXAKT replay, a3's code)
- SHA-256 cross-check: certs_Bprime, the bootstrap certificates and the a4b rho = 0.01 level-5 npz files on disk equal the hashes reported by a1b and a2 and recorded in a3's MANIFEST
- Code reading: a2common.align/build_classes (class Hessian maxima valid per member); the a4b stage-1 domain [1/2,17/4]^2 x [-1,5/8) with L_max = U_hi + 1e-4; a3's slotcheck takes rho from the npz and reports 1/100 for the level-5 run
