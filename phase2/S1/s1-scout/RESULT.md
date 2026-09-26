# p2-s1-scout — RESULT (plan item S1.1, SEMI-E1 scouting; data for gate G1)

Dir: /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S1/s1-scout (code/, data/, logs/, STATE.md, MANIFEST.json).
Everything in this file is **FLOAT** unless it says otherwise. No packing with side < U was found (no ALERT).
This is the second restart of the task. Attempt 1 ran 13:00–13:51; this attempt ran 15:10–17:19 CEST.

## Gate report (G1)

`delta_star_pred=0.03 (0.05 = stretch; conditional on a new per-configuration STRUT-4 certificate), g_pred=5.4e-4 at 0.03 (1.05e-3 at 0.05), P=(phi0,phi3,phi8,phi7) [4-dim], route=hybrid: central fibre bootstrap (|p|<=0.009) into LOCAL-E1 + 4-dim P-box B&B (node = closure LP + fibre bootstrap sweeps, fibre D=delta*, 32 classes + 3 alternative-line branches), cost_S12=4-10 CPU-h + STRUT-4 pilot <=3 CPU-h (method open), cost_S13=10-25 CPU-h at 0.03 (~1.0e3 nodes) / >100 CPU-h at 0.05 (1.4e4-5.2e4 nodes)`

- **The G1 numbers pass** at the planning radius: δ* = 0.03 ≥ 0.02 and g(0.03) = 5.4e−4 ≥ 3e−4.
- **Condition: STRUT-4.** A4 Lemma 4.1 needs the STRUT hypothesis for square 4.
  - a4b certifies it with a union-over-cells enclosure. The slack falls from 0.0347 to 0.0107 to 0.0048 at
    ρ = 0.005, 0.008, 0.01 and extrapolates to zero at about 0.011.
  - Over genuine packings the margin is still 0.095 at 0.03 and 0.081 at 0.05.
  - So S1.2 needs a new per-configuration STRUT-4 argument. With a4b's method alone, δ* would be about 0.011, which
    is below 0.02, and G1 would fail.
  - **Recommendation:** start S1.2 with a STRUT-4 pilot at δ = 0.03 (≤ 3 CPU-h). Start S1.3 only if it certifies.
- **Why not δ* = 0.05.** The S1.3 node test does work at D = 0.05:
  - the fibre bootstrap radius is 0.106;
  - the central box closes with h_c = 0.009.
  - But the closable box ratio α falls to 0.10 in the soft φ7+ direction at |p| = 0.05. That means 1.4e4–5.2e4 nodes,
    far above the 25 CPU-h budget of S1.3.
  - At D = 0.03, α is ≥ 0.40 in every scanned direction, which gives about 1.0e3 nodes.
- A second point in favour of 0.03: it lies inside the range where the minimising D4 labelling is proved unique
  (ρ ≤ 1/30 ≈ 0.0333). δ* = 0.05 would also need that lemma extended.

## (1) Modulus spectrum at E1, chart B′ (39 coordinates × 2 signs)

Source: code/spectrum.py → data/spectrum.json, data/spectrum_sorted.txt, logs/spectrum.log (14 s CPU).
- Definition, as in the task: m(±e_i) = min over first-order feasible v with v_i = ±1 and |v|_∞ ≤ 1 of the first-order
  side increase, taking the worst of the 32 first-order classes (the 128 raw branches).
- The same code also computes the unboxed value (no |v|_∞ bound) and κ.
- The boxed values reproduce a1b's C-faces (moduli_Bprime.json).

Sorted boxed moduli, with the unboxed value after the slash:
t7+ 0.0135/0.0135; t5− t8− t0− 0.0210 (one joint mode: 0, 5 and 8 rotate together); t6− 0.0224; t6+ 0.0336;
t1+ 0.0347/0.0144; x1+ 0.0347/0.0144; x6+ 0.0504; t3− 0.0540; t14− 0.0560; x14− 0.0593; y6+ 0.0672; t14+ 0.0672;
y14− 0.0720; t5+ 0.0937; y8+ 0.1219/0.0390; t16+ 0.1390; t16− 0.1442; t1− 0.1456/0.0194; t10+ 0.1788;
x8− 0.1797/0.0339; y12+ 0.1822; t12− 0.1822; t10− 0.2004; y5+ 0.2042; y16+ 0.2069; y11+ 0.2163; t15+ 0.2187;
t12+ 0.2187; t0+ 0.2266; y15+ 0.2413; x16− 0.2421/0.0195; t15− 0.2452; y1− 0.2565/0.0198; t7− 0.2867;
t11+ 0.3099; t11− 0.3265; x5− 0.3287; x3+ 0.3313; x11− 0.3488; x12− 0.3488; y0+ 0.3532; x7+ 0.3922/0.0526;
y3+ 0.3954; x0− 0.4237; y7+ 0.4351; x15+ 0.4506; x10− 0.4615; x10+ 0.4917; y7− 0.5078/0.0473; y15− 0.5711;
x8+ 0.5965; t8+ 0.6191; t3+ 0.6191; x0+ 0.6227; y10− 0.6361; y0− 0.7773; x5+ 0.9360; x7− 0.9654.
The rest:
- 7 faces equal 1: x11+, x12+, x14+, x16+, y1+, y10+, y14+ (a pure wall push).
- 7 faces are wall-blocked, i.e. first-order infeasible: x1−, x6−, y6−, y11−, y12−, x15−, y16−.
- 4 faces are box-infeasible: x3−, y3−, y5−, y8− (unboxed 0.518, 0.112, 1.35, 0.170).

**Reconciliation.**
- The quoted values (θ7+ 0.0135, θ1+ and x1+ 0.0144, θ1− 0.0194, y1− 0.0198, block angle ≈ 0.029) are the
  UNBOXED per-coordinate moduli γ* of sharp.py. Source:
  /Users/lucas/Documents/ChatGPT/maths/17squares-solo/work/probe-local-e1/PROGRESS-a7356c5cb46397564.md, l. 481–486.
- This code reproduces them to the digit:
  - t7+ 0.013482;
  - t1+ = x1+ = 0.014434;
  - t1− 0.019418;
  - y1− 0.019803;
  - mean(φ0, φ3, φ5, φ8) decreasing: 0.028868. This is the "block angle 0.029".
- The unboxed optima for square 1 use φ7 with |v_t7| = 1.07–1.47 > 1. Square 1's pose is soft only through φ7.
- With the box |v|_∞ ≤ 1 of the task definition, the values are t1+ = x1+ = 0.0347, t1− = 0.1456 and y1− = 0.2565.

## (2) Fibre moduli c′(P) and the choice of P

Source: code/fibre.py → data/fibre_moduli.json, data/fibre_moduli_extra.json, logs/fibre.log, logs/fibre_extra.log.
- c′(P) = min first-order growth over |v|_∞ = 1 with v_P = 0, worst class.
- For P0a, P0b and P12 (mean-type pose coordinates) "v_P = 0" means the mean stays fixed.
- κ′ is the κ analogue.

| P | dim | c′ | weakest fibre face | κ′ | K′(0.01) |
|---|---|---|---|---|---|
| none | 0 | 0.01348 | t7+ | 0.00277 | 7.85 |
| φ7 | 1 | 0.0217 | t5− (block rotation) | 0.00445 | 7.85 |
| P0a = (θ_B, φ7) | 2 | 0.1080 | t5+ | 0.0222 | 7.85 |
| P0b = (mean φ0,3,5,8, φ7) | 2 | 0.0921 | t6− | 0.0190 | 7.85 |
| P1a = P0a + (x1, y1, φ1) | 5 | 0.1080 (unchanged) | t5+ | 0.0222 | 7.85 |
| P1b = P0b + (x1, y1, φ1) | 5 | 0.0921 (unchanged) | t6− | 0.0190 | 7.85 |
| P15 = (φ0, φ7) | 2 | 0.0421 | t8− | 0.0086 | 7.85 |
| P14 = (φ0, φ8, φ7) | 3 | 0.0727 | t3− | 0.0149 | 7.85 |
| P12 = (θ_B, φ7, φ0) | 3 | 0.1441 | t5+ | 0.0296 | 7.85 |
| **P13 = (φ0, φ3, φ8, φ7)** | 4 | **0.1538** | t5+ | 0.0315 | 6.18 |
| P8 = (θ_B, φ7, φ5) | 3 | 0.1818 | t6− | 0.0376 | 7.85 |
| P3 = (φ0, φ3, φ5, φ8, φ7) | 5 | 0.1818 | t6− | 0.0376 | 5.57 |
| P4 = P3 + φ6 | 6 | 0.2143 | t12− | 0.0439 | 5.57 |

**Block angle, defined in chart coordinates.**
- φ_i = θ_i − θ_i^{E1} are the signed chart angle coordinates, in the one fixed D4 normal form of the labelled E1
  frame (no folding).
- The block angle is θ_B := (φ0 + φ3 + φ8)/3, the mean over the three rigid core block squares.
  - These three squares carry the tight chain 6-corner|3|8|0|14-corner of the pocket theorem.
  - Squares 4 and 13 are non-core sliders.
  - Square 5 is a strut, and its angle is load-bearing (B3).
- The deviations φ0 − θ_B and φ8 − θ_B (φ3 − θ_B follows from them), φ5 and all positions are fibre coordinates.
- Why square 5 stays out of the mean:
  - Including 5 in the mean (P0b) is worse, 0.092 against 0.108, because the soft t6− mode couples to φ5.
  - After (θ_B, φ7) is pinned, the weakest fibre face is t5+.
- **The recommended pose set is the coordinate set P13 = (φ0, φ3, φ8, φ7).**
  - It contains θ_B and the two differential block modes.
  - It is the smallest coordinate set whose fibre bootstrap radius exceeds 0.1; see (3).
- The pose of square 1 is NOT needed. Adding (x1, y1, φ1) changes nothing at first order (P1a = P0a, P1b = P0b),
  because square 1 is soft only through φ7.

## (3) Hessian scales and fibre-bootstrap radii ρ′(P)

- **Hessian bounds.** code/hessbox_scout.py is a copy of a2's hessbox.py with r_cap allowed up to 1/5.
  - It computes arb enclosures of all 63 row Hessians over |z|_∞ ≤ r at 18 radii from 0.01 to 0.15:
    data/hess_bounds_*.json, logs/hessbox_*.log.
  - At r = 1/100 the recomputation equals a2's file row by row.
  - K_max over the full chart: 7.845 (0.01), 8.044 (0.03), 8.244 (0.05), 8.446 (0.07), 8.752 (0.1).
  - Restricted to the P13 fibre (code/hess_scales.py → data/hess_scales.json): 6.18, 6.30, 6.43, 6.56, 6.76.
  - The earlier linear extrapolation from a2's 1/100 and 17/1000 bounds was within 0.6 % up to 0.07.
- **Crude radius ρ = 2κ′/K′.** 7.1e−4 (none), 5.7e−3 (P0a), 7.5e−3 (P12), 1.02e−2 (P13), 1.35e−2 (P3).
- **Bootstrap radius.**
  - Method: a2's per-coordinate Thm boot restricted to the P-fibre at p = 0, with fixed side (ε = 0), all 32 classes,
    and the actual arb Hessian bounds of that radius × 1.05. The factor is PLAN's 5 % Hessian reserve.
  - Files: code/fbootstrap.py, code/bisect_all.py → data/bisect_all.jsonl, logs/batch_bisect_all.log (798 s CPU).

| P | ρ′ (all classes, 5 % reserve) | class-0-only estimate (attempt 1) |
|---|---|---|
| none (full chart) | [0.0100, 0.01175] | 0.0148–0.0153 |
| P0a (θ_B, φ7) | [0.0450, 0.04875] | 0.0488–0.050 |
| P14 (φ0, φ8, φ7) | [0.0550, 0.0600] | 0.060–0.0675 |
| P12 (θ_B, φ7, φ0) | [0.0875, 0.09375] | 0.090–0.0975 |
| **P13 (φ0, φ3, φ8, φ7)** | **[0.10625, 0.1125]** | 0.1275–0.135 |

  - Calibration: "none" agrees with a2's certified 1/100 (VERIFIZIERT-EXAKT in Phase 1).
  - Class-0-only estimates are too optimistic by up to about 40 %. Only all-class numbers count.
  - P13 at 0.1 also fails with a 30 % reserve (HINF 1.3, class 1).
  - Compared with 0.01, the P13 fibre radius is about 10 times larger.

## (4) Growth curve g(δ) over genuine packings

Source: code/growth.py (SLSQP with separating-line variables, from a5_break), data/growth_dir.jsonl,
data/growth_dir_summary.json, logs/growth_dir.log (774 s CPU).
- For each δ: 78 faces × 3 starts = 234 runs (191–201 genuine per δ).
- Each run minimises L subject to one chart coordinate = ±δ, |z|_∞ ≤ δ, identity labelling, and all 17 squares
  genuinely disjoint (final all-lines support check).
- The values are local minima, so they are upper bounds of the true g.

| δ | 0.01 | 0.015 | 0.02 | 0.03 | 0.04 | 0.05 | 0.07 | 0.1 |
|---|---|---|---|---|---|---|---|---|
| min L − U | 1.50e−4 | 2.37e−4 | 3.31e−4 | 5.41e−4 | 7.82e−4 | 1.05e−3 | 1.68e−3 | 2.85e−3 |
| ratio | 0.0150 | 0.0158 | 0.0165 | 0.0180 | 0.0195 | 0.0210 | 0.0240 | 0.0285 |

- **Extremal direction.**
  - At every δ the minimum lies on the face φ7 = +δ (square 7 rotates; the contact 7|8 is lost from about 0.02).
  - Fit: g ≈ 0.0135 δ + 0.15 δ². The linear term is the first-order modulus of t7+.
  - The second-best face is the joint rotation t0−/t5−/t8−, with ratio 0.0229 at 0.01 and 0.0399 at 0.1.
  - Moving square 1's pose alone (faces x1+ and t1+, which drag φ7 along) costs more: ratio 0.0359 and 0.0397 at 0.01.
- **Does any path leave E1's type?** Check: code/growth_types.py → data/growth_types.json, logs/growth_types.log.
  - Up to δ = 0.03: no run violates any of the 28 type conditions.
  - At 0.04–0.1: violations occur only in runs with L − U ≥ 0.013.
  - Among near-minimisers (L − U ≤ g + 1e−3), only nt:7:3:8 at δ = 0.1 fails (−0.0043). There the line of square 7's
    edge 3 starts to separate 7 from 8 along the t7+ path; branch completion handles this, see (5c).
- Caveat on labelling: the minimising D4 labelling is proved unique only for δ ≤ 1/30. The identity labelling is used
  throughout; the D4 images of E1 are at chart distance > 0.99 (a4b's d4_arb).

## (5) Type-condition margins: the type-forcing radius

(a) **Margins over genuine packings** with L ≤ U + 0.01 and |z|_∞ ≤ δ (minimised margin, 10 starts per target and δ).
Source: code/typemargins.py, data/typemargins.jsonl, data/typemargins_summary.json, logs/typemargins.log (429 s CPU).
Targets:
- vf = vertex-in-face of an E1 contact row ((VQ), (VR), (BV) of B3);
- nt = only E1-tight lines separate (A4 Lemma 6.1);
- strut4 and strut13 (A4 Lemma 4.1, case A);
- shelf, x2hi and th2 (A4 Lemma 5.1 and Cor 5.2);
- band P7a, lower and upper;
- P15.

Results:
- **Failures:**
  - nt:7:3:8 fails at about 0.048.
  - th2 (|φ2| ≤ 0.1) fails at about 0.063. This is only a sufficient condition; the shelf margin itself is 0.327 at 0.1.
- **All other 26 targets stay positive at δ = 0.1.**
- Tightest margins at δ = 0.05, with the value at 0.1 in brackets:

| target | at 0.05 | at 0.1 |
|---|---|---|
| nt:6:0:3 | 0.0165 | 0.0023 |
| nt:15:0:3 | 0.0202 | — |
| p15 | 0.0224 | — |
| vf:3:2:6:0 | 0.0294 | 0.0081 |
| vf:3:1:15:3 | 0.0303 | — |
| strut4 | 0.0814 | 0.068 |
| strut13 | 0.322 | — |
| band lo / hi | 0.654 / 0.963 | — |
| shelf | 0.327 | — |

- Not applicable to this route:
  - The pocket theorem's (F) (exactly axis-parallel frame) holds at no δ > 0.
  - (F), (B) and (C) are replaced by the chart B′ rows with free frame and strut angles.

(b) **Pure-pair radii.** Only the two squares are kept within δ, with no packing constraint. This is what a pairwise
Taylor or interval check such as A4's Lemma 6.1 can certify.
Source: code/pairmargins.py → data/pairmargins.json, logs/pairmargins.log (21 s).
- nt:7:3:8 fails at 0.0178. A4's certified 0.017 agrees.
- vf:3:2:6:0 at 0.0181.
- nt:15:0:3 at 0.0207.
- nt:6:0:3 at 0.0211.
- vf:3:1:15:3 at 0.0217.
- All other contact lines last to ≥ 0.077.
- **Pairwise type forcing therefore stops at about 0.018.** The positive margins in (a) come from the packing constraints.

(c) **Branch completion replaces pairwise SAT forcing.**
- Three contact pairs, (3,6), (3,15) and (7,8), have one E1-tight line each. Their non-tight alternative lines are
  6:0|3, 15:0|3 and 7:3|8.
- Test: add each alternative as an extra branch (its 4 vertex rows replace the tight row) and run the P13 node test.
  Source: code/alttest.py → data/alttest.jsonl (~2 min CPU).
- Result: all alternative branches CLOSE in all 32 classes, at the central box (D = 0.05, h = 0.009) and at 9 nodes
  with |p|_∞ = 0.05, h = 0.02 (8 axis directions and one diagonal).
  - Almost all close at the first LP.
  - 7:3|8 on the t7+ side needs 11–12 bootstrap sweeps.
- So SAT-branch validity beyond 0.018 costs extra branches in S1.3 rather than a separate forcing proof. The other
  pairs only need the pairwise check (radii ≥ 0.077 > δ*).

(d) **Slot confinement: capacity of the non-core pockets** (a4b Stage 2 analogue).
Source: code/capacity.py and code/capacity2.py → data/capacity_*.json, data/capacity2_union4*.json, logs/capacity_config.log.
- Union model (all core squares shrunk by 2.1213 δ, as in a cell enclosure).
  - The diameter of the 4-region centre set:

| δ | 0.005 | 0.01 | 0.02 | 0.03 | 0.05 |
|---|---|---|---|---|---|
| 4-region diameter | 0.763 | 0.912 | 0.977 | 1.025 | 1.090 |

  - **So a4b's diameter test cannot pass beyond about 0.025.** This matches a4b: "fails at 0.03".
  - A two-square test instead of the diameter test: no two disjoint squares fit up to δ = 0.03; they fit at 0.035.
  - With only square 12 held at its exact pose (all other core squares shrunk), no two squares fit up to δ = 0.07. So a
    union-type certificate needs to split only square 12's 3 pose coordinates.
- Per configuration (the core of the genuine growth minimisers):

| δ | 0.01 | 0.02 | 0.03 | 0.05 | 0.07 | 0.1 |
|---|---|---|---|---|---|---|
| 4-region diameter | 0.741 | 0.735 | 0.738 | 0.755 | 0.758 | 0.729 |

  - Capacity is therefore not at risk physically. Only the enclosure method fails.

(e) **STRUT-4, the S1.2 bottleneck.**
- Over genuine packings the strut4 slack is 0.117 (0.01), 0.106 (0.02), 0.095 (0.03), 0.081 (0.05), 0.075 (0.07), 0.068 (0.1).
- a4b's certified union-over-bins slack is 0.0347, 0.0107, 0.0048 at ρ = 0.005, 0.008, 0.01, which extrapolates to zero
  at about 0.011. The slack is taken over all bins of square 4 that survive arc consistency.
- **A union-over-cells slot certificate cannot carry STRUT-4 past about 0.011.** S1.2 needs a per-configuration
  treatment of square 4. Options:
  - split the core poses of 8, 16 and 5 together with 4's bins;
  - or carry square 4's pose, with its contact rows, as extra fibre coordinates in the S1.3 nodes instead of the strut row.
- A test of square 4 alone in its pocket was inconclusive: with the other non-core squares absent, square 4 can
  move into 13's slot. It was discarded.

**Type-forcing radius (FLOAT summary).** It depends on the method:
- genuine packings: ≥ 0.048; ≥ 0.1 with branch completion;
- cheap pairwise SAT checks: 0.018;
- a4b-style union slot method: about 0.011 (STRUT-4) and about 0.025–0.03 (capacity).

## (6) Route simulation and prediction

**Route simulated for S1.3: central bootstrap plus a pocket B&B in P13.**

1. **Central box.** |p|_∞ ≤ h_c and fibre |w|_∞ ≤ D = δ*. The per-coordinate bootstrap with the pose box
   (β_P = h/D) must push the core-fibre bound to ≤ 0.01; then LOCAL-E1 applies and the packing is in the E1 family.
   Source: code/central.py → data/central.jsonl.
   - D = 0.05, h = 0.009: bound 0.00914, all 32 classes, 5 % reserve, 287 s CPU. **Closes.**
   - D = 0.05, h = 0.010: 0.01056. Does not close.
   - D = 0.03, h = 0.010: 0.01127. Does not close.
   - D = 0.03, h = 0.009: bound 0.00907, 279 s CPU. **Closes.** (logs/central_D03_h009.log)
   - The fibre bound is about 1.0–1.13 h because the fibre follows the pose at first order. So h_c ≈ 0.009 for both radii.
2. **Annulus h_c ≤ |p|_∞ ≤ δ*.** The node test (code/hybrid2.py, code/hscan_all.py) works as follows:
   - rows are evaluated at the box centre, and the P-box deviation enters as a bounded linear variable;
   - arb Hessian bounds of radius max(D, |p| + h) × 1.05 bound the remainder;
   - a closure LP runs with fibre bootstrap sweeps, fibre radius D = δ*, all 32 classes;
   - the node is closed when this proves that no packing with side ≤ U lies in the node.
3. **Type side (S1.2).**
   - Pairwise SAT check for every line with pure-pair radius ≥ 0.077.
   - Branch completion for the pairs (3,6), (3,15) and (7,8); see (5c).
   - Slot capacity by a two-square test with square 12's pose split; see (5d).
   - **STRUT-4: open**; see (5e).

**Measured closure ratio α = h*/|p|_∞.** All classes, fibre D = δ*, actual Hessian × 1.05.
Files: data/hscan_all_P13_D05.jsonl, data/hscan_all_P13_D03.jsonl, logs/batch2.log, logs/batch3.log.

| D = δ* | \|p\|_∞ | α |
|---|---|---|
| 0.05 | 0.012 | ≥ 0.45 in all 10 directions |
| 0.05 | 0.025 | 0.45 in 8 of 10; −φ0 0.40; **φ7+ 0.25** |
| 0.05 | 0.05 | 0.45 in 6 of 10 (+φ0, +φ3, +φ8, −φ7, two random); −φ3 and −φ8 0.30; −φ0 0.25; **φ7+ 0.10** (class 17 binding) |
| 0.03 | 0.012 | ≥ 0.45 in all 8 directions |
| 0.03 | 0.03 | ≥ 0.45 in 7 of 8; φ7+ 0.40 |

**Cost per node.**
- Float, all 32 classes, Python + HiGHS: median 7–9 s, mean 12–16 s, max 49–73 s.
- The 3 alternative-line branches add about 10–20 %; they mostly close at the first LP.
- P14 (3-dim) is worse per node: α = 0.25 already at |p| = 0.012, 89 s per point. That scan was stopped after 1 point.

**Node counts.** Longest-side bisection model, central cube h_c = 0.009.
Files: code/boxcount2.py, code/boxcount4.py, logs/boxcount2.log, logs/boxcount4.log.
- **δ* = 0.03: 991 nodes (496 leaves) with the measured α.**
- δ* = 0.05: 13.5k nodes (COS 0.6) to 52k nodes (COS 0.8) with the measured α(r, direction). With an isotropic α ≥ 0.35
  it would be 1.5k.
- COS is how strictly a box is matched to a scanned direction. Boxes with no scanned direction within that angle get the
  smallest measured α at their radius, so the higher COS value is the more conservative count.

**Soundness and growth probes.** Source: code/negctl_growth.py → data/negctl_growth.json, logs/batch4.log.
- The test nodes sit at the P13 pose of a genuine growth minimiser X (δ = 0.03 and 0.05; faces t7+, t0−, y1−), with h = 0
  and D = |w_X|_∞.
- With DL = 1.2 g_X the node must stay OPEN, because X itself fits in side U + DL. It does: **6 of 6 controls pass.**
- With DL = 0.5 g_X the node CLOSES in 6 of 6 cases, i.e. it certifies L − U > 0.5 g_X at that pose.
- Attempt 1 checked that boxes containing E1 stay OPEN.
- **So a certified growth bound of about 0.5 g_float looks reachable:** about 2.7e−4 at 0.03 and 5.3e−4 at 0.05.

**Prediction for G1.**
- δ*_pred = 0.03 is the planning value; 0.05 is the stretch goal.
- g_pred = g(0.03) = 5.4e−4. For reference g(0.05) = 1.05e−3, and the certified value is likely about 0.5 of the float value.
- P = (φ0, φ3, φ8, φ7).
- Method for S1.3: the hybrid route. A pure fibre bootstrap fails at p ≠ 0. A pure pocket B&B without the fibre
  bootstrap cannot handle the 35 fibre directions.
- **Cost of S1.3 at 0.03:**
  - about 1.0e3 nodes × (16 s float + about 30 s exact replay, as in a2 at about 3.5 s per class for bootstrap nodes)
    ≈ 13 CPU-h;
  - plus a second checker and the alternative branches: **10–25 CPU-h**;
  - at most about 1.3e3 nodes in any box, far below the 5·10⁷ abort limit.
- **Cost of S1.2:**
  - pairwise SAT lines: under 0.1 CPU-h;
  - capacity with square 12 split into about 20–30 sub-boxes, an a4b-type pipeline: 3–8 CPU-h;
  - shelf / STRUT-13: STRUT-13's union slack reaches zero only at about 0.034, which suffices at 0.03 (union method);
  - STRUT-4: the method is open; a pilot costs ≤ 3 CPU-h;
  - **total 4–10 CPU-h plus the STRUT-4 pilot.**
- **Carrying square 4 as chart variables does not fix STRUT-4 cheaply.** Test: code/node4.py → data/node4.jsonl.
  - Replacing the strut row by square 4's own contact rows (a-priori slot range 0.05) lowers α at |p| = 0.05 from 0.45
    to 0.2.
  - The central box then no longer closes: the core-fibre bound is 0.030, because the slide of square 4 couples back at
    second order.
  - With slot range 0.2–0.25, every tested node is OPEN. The bilinear θ8 × slide4 remainder is about 0.01.

## Files, CPU, unfinished

**Code** (code/). All code is FLOAT, apart from the arb Hessian enclosures of hessbox_scout.py.
- Spectrum and fibres: spectrum.py, fibre.py.
- Bootstrap and Hessians: fbootstrap.py, bisect_all.py, hessbox_scout.py, hess_scales.py, central.py.
- Node tests and scans: hybrid2.py, hscan_all.py, alttest.py, node4.py, negctl_growth.py.
- Node-count models: boxcount2.py, boxcount3.py, boxcount4.py.
- Growth and types: growth.py, analyze_growth.py, growth_types.py, typemargins.py, analyze_types.py, pairmargins.py.
- Capacity: capacity.py, capacity2.py.
- Batch scripts: batch_*.sh.
- Copies of the Phase-1 sources: chart.py, kfield.py, a2common.py, a5_model.py, a5_break.py, rows_exact_Bprime.json,
  e1_exact.json.

**Data** (data/).
- Spectrum and fibres: spectrum.json, spectrum_sorted.txt, fibre_moduli*.json, hess_bounds_*.json (18 radii), hess_scales.json.
- Bootstrap: bisect_all.jsonl, bisect_boot.jsonl, fbootstrap.jsonl, central.jsonl.
- Node tests: hscan_all_P13_D05.jsonl, hscan_all_P13_D03.jsonl, hscan_all_P14_D05.jsonl, hybrid2_scan_*.jsonl,
  alttest.jsonl, node4.jsonl, negctl_growth.json.
- Growth and types: growth_dir.jsonl, growth_dir_summary.json, growth_types.json, typemargins.jsonl,
  typemargins_summary.json, pairmargins.json.
- Capacity: capacity_union.json, capacity_config.json, capacity2_union4*.json.
- The SHA-256 of every file, and of the read-only Phase-1 inputs, is in MANIFEST.json.

**CPU** (single process at a time, 2 threads). About 0.65 CPU-h in attempt 1 and about 0.8 CPU-h in this attempt,
**about 1.45 CPU-h in total** (cap 3). The per-run numbers are in STATE.md and in the logs (/usr/bin/time).

**Unfinished or open.**
1. STRUT-4 beyond ρ ≈ 0.011 has no certificate method yet. This is the S1.2 risk behind the G1 condition.
2. Measured α values rest on 10 directions per ring at D = 0.05 and 8 at D = 0.03. The node counts are model estimates.
   The φ7+ cone at D = 0.05 is the costly part.
3. The g(δ) values are local NLP minima, i.e. upper bounds of the true minimum. 234 runs were made per δ.
4. The type-condition margins over genuine packings used 10 starts per (target, δ).
5. Nothing in this directory is certified.

## Structured answer (mirror of the returned object)

**Summary.**
- **Spectrum.**
  - The softest chart directions at E1 are t7+ 0.0135, then the joint rotation t0−/t5−/t8− at 0.0210, then t6− 0.0224
    and t6+ 0.0336.
  - The quoted square-1 moduli (0.0144, 0.0194, 0.0198) are unboxed values that borrow φ7.
  - The best pose set is P13 = (φ0, φ3, φ8, φ7).
- **Fibre.** With P13 pinned, the fibre modulus is 0.1538. The fibre bootstrap radius is 0.106–0.1125 with all classes
  and a 5 % Hessian reserve; the full chart has 0.0100–0.0118.
- **Growth.** g(δ) = 1.5e−4, 3.3e−4, 5.4e−4, 1.05e−3, 2.85e−3 at δ = 0.01, 0.02, 0.03, 0.05, 0.1. The minimum is always
  on the face φ7+. No growth path leaves E1's type below U + 0.013.
- **Type forcing.**
  - Pairwise methods stop at 0.018.
  - Branch completion with three alternative lines closes at every tested node.
  - The a4b union-type slot certificates stop at about 0.025–0.03 (capacity) and about 0.011 (STRUT-4).
  - Per configuration there is ample margin (capacity diameter ≤ 0.76; strut4 margin ≥ 0.081 at 0.05).
- **Node test.**
  - Central box h_c = 0.009 at D = 0.03 and 0.05.
  - Closure ratio α ≥ 0.40 at D = 0.03, about 1.0e3 nodes.
  - At D = 0.05, α falls to 0.10 on φ7+, i.e. 1.4e4–5.2e4 nodes.
  - Negative controls: 6 of 6 pass. Growth probes: 6 of 6 close at DL = 0.5 g.
- **Gate.** δ*_pred = 0.03 and g_pred = 5.4e−4. The numbers pass, provided the S1.2 STRUT-4 pilot certifies.

**Claims** (status in brackets):
1. [FLOAT] Boxed spectrum as listed in (1). The quoted moduli are the unboxed sharp.py values and are reproduced exactly.
2. [FLOAT] Fibre moduli as in the table in (2). Square 1's pose adds nothing at first order.
3. [FLOAT] All-class fibre bootstrap radii with 5 % reserve: none [0.0100, 0.01175]; P0a [0.045, 0.04875];
   P14 [0.055, 0.060]; P12 [0.0875, 0.094]; P13 [0.106, 0.1125].
4. [FLOAT] The g(δ) table in (4). These are upper bounds from local NLP minima.
5. [FLOAT] No growth path of side ≤ U + 0.01 leaves E1's type up to 0.03. At 0.1 only nt:7:3:8 fails.
6. [FLOAT] Type margins over genuine packings (a). Pure-pair radii 0.018–0.022 for 5 conditions (b).
7. [FLOAT] Branch completion closes at the central box and at 9 ring nodes.
8. [FLOAT] Union capacity fails between 0.025 and 0.035; per-configuration capacity is fine. Splitting square 12 suffices.
9. [VERMUTUNG] STRUT-4 union slack reaches zero at about 0.011. This extrapolates a4b's certified values.
10. [FLOAT] Central box h_c = 0.009 at D = 0.03 and 0.05.
11. [FLOAT] Node closure ratios α as in the table in (6).
12. [FLOAT] Negative controls 6 of 6 pass. Growth probes 6 of 6 close at DL = 0.5 g.
13. [VERMUTUNG] Node counts: about 1.0e3 at 0.03 and 1.4e4–5.2e4 at 0.05. S1.3 costs 10–25 CPU-h at 0.03.
14. [OFFEN] A per-configuration STRUT-4 certificate beyond ρ ≈ 0.011.
