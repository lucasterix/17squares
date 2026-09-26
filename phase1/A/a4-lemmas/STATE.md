# STATE a4-lemmas (LOCAL-E1 human part)

Started 2026-09-25 22:32 CEST, budget 150 min; this state was written at 23:37, and the deliverable is complete.

## Deliverable

- `local_e1.tex` is the English LaTeX draft, 10 pages.
- `build/local_e1.pdf` is compiled from it with tectonic.

## Status of each lemma

| Lemma | Statement | Status | Evidence |
|---|---|---|---|
| 2.1 SAT | Separating-axis criterion for closed unit squares | BEWIESEN | |
| 2.3 unique labelling | The D4 element and the matching are unique for rho < 1/(2 sqrt2) | BEWIESEN modulo a float table (margin 0.29) | d4_unique.log: min_g d(g) = 1.000 |
| Prop 3.2 family | 4 and 13 are flush; 2 is axis-parallel with y = 1/2; F-hat is semialgebraic | BEWIESEN given SLOT(0) | see family numbers below |
| 4.1 STRUT | Case A: h >= 1/2 + cos phi + (1/2 - \|beta\|)\|sin phi\|, so h >= 3/2 iff tan(\|phi\|/2) <= mu. Case B: h >= 3/2 exact if \|f\| <= 1/2. Equality forces flush. | BEWIESEN | strut_shelf_check.log: sampling finds 0 violations; negative controls fire |
| 5.1 SHELF, midpoint form | If \|x(M6) - x2\| <= (cos phi2 - \|sin phi2\|)/2, then y(M6) >= 1/cos phi2 (exact, both branches) | BEWIESEN | |
| Remark 5.3 vertex shelf rows | shelf:6:2 and shelf:6:3 as implied constraints | WIDERLEGT | vertexshelf_counterexample.log |
| 6.1 SAT validity (core) | r = 17/1000 | BEWIESEN, numeric input VERIFIZIERT-EXAKT | see SAT validity below |
| 6.2 SAT validity (slot pairs) | per surviving cell, plus one arb box check | FLOAT | |
| 7.1 SLOT-CONFINEMENT | rho_s = 0.005, also run at 0.008 | FLOAT | B&B with rigorous first-order enclosures in double precision; see SLOT below |
| Prop 8.1 chart B' | 128 raw / 32 distinct branches, all cones zero, c = 0.013482034522 (theta7+), kappa_b = 0.002767491 | FLOAT | stress_Bprime.log: max-min stress 1.485e-3, rank 39 |
| Thm 8.2 LOCAL-E1, fixed side | | OFFEN | conditional on A1 (exact stresses with the midpoint row), A2 (radius rho_B ~ 6e-4 to 1e-3) and an interval replay of SLOT |
| Thm 8.3 LOCAL-E1, side growth | kappa = c/2, r_boot = 8e-3 | VERMUTUNG | float bootstrap from probe-local-e1 |

### Family numbers (Prop 3.2)

- u4 := uB.(a4 - a8) = -0.08 at E1, and u13 := uB.(a13 - a3) = -0.104 at E1.
- Constraints: u13 <= u4 <= u4+ = -0.0568387.
- With 9 at its E1 pose: u13 >= -0.1280519.
- Coupled slide ranges: Du4 in [-0.048052, +0.023161] and Du13 in [-0.024052, +0.047161].
- s2max = (gamma913 + Du13)/cos(thetaB). This gives 0.0375708 with 13 frozen and **0.1112400 coupled**.
- Rattler 9 rotation, from pocket9.log (FLOAT): with 2, 4 and 13 frozen, [-2.2, +1.85] deg; coupled, [-7.6, +5.9] deg.

### SAT validity (Lemma 6.1)

- sat_validity_mv.py uses arb enclosures and the rigorous E1 enclosures from e1_arb.py. sat_validity_lip.py is an independent mpmath Taylor bound.
- At r = 0.017, both codes exclude 97/97 non-tight lines of the core pairs and 139/139 over all pairs.
- r = 0.0175 fails in the arb check. The weakest case is pair (7,8), line 7-edge-3.
- Negative control: no E1-tight line is ever excluded (37/37).

### SLOT-CONFINEMENT (Lemma 7.1)

The chain has four stages:
- slot_bb (single-square exclusion and capacity);
- slot_step3 (3 clusters);
- slot_step3b (arc consistency along the path 4-13-9-2);
- slot_step3c (SAT validity per cell).

Every stage exits 0 at rho = 0.005 and at rho = 0.008. At rho = 0.03 slot_bb fails.

Enclosures at rho = 0.005:

| Square | Enclosure |
|---|---|
| 2 | x2 <= 0.7375, \|theta2\| <= 1.06 deg |
| 13 | u13 in [-0.1672, -0.0086], \|phi13\| <= 5.49 deg, mu13 >= 0.295 |
| 4 | u4 in [-0.1957, -0.0347], \|phi4\| <= 10.21 deg, beta4 in [0.229, 0.433], STRUT-A checked per cell (mu4 >= 0.068) |

The SHELF-mid margin is 0.246.

Controls:
- Negative control for slot_bb: dropping core square 5 makes it FAIL.
- slot_mc_check.py (independent Monte Carlo):
  - 3e6 random poses give 33809 feasible ones, and none lies outside the kept cells;
  - all 300 sampled family members survive step 3b;
  - with a tampered certificate the check exits 1, as it should.

## Corrections to earlier work

1. Replace A1's SHELF rows shelf:6:2 and shelf:6:3 (CHART.md) by the single row y6 - cos(th6)/2 - 1 >= 0.
   - The vertex rows are violated by a genuine packing at side U+0.003 with delta = 0.003, where y(P62) = 0.9998.
   - The first-order data are unchanged in float.
   - A1 must recompute its exact stresses.
2. In the coupled family, square 2 slides up to 0.11124. The value 0.0376 holds only with square 13 frozen.
3. The certified SAT radius is 0.017 (interval). The value 0.0179 was a first-order float estimate.
4. The strut rows are exact with no remainder under the stated hypotheses. The "-psi^2/2 remainder" claim was only the weak form.
5. Arc consistency, not the family boxes, is what is needed for SLOT. Its outputs are larger than the family ranges but satisfy the STRUT and SHELF hypotheses.

## Files

- Everything is listed in MANIFEST.json, with sha256 hashes.
- e1.py, geom.py and contacts.json are copies from work/probe-local-e1; geom.py has its path patched to this directory.

## Next

1. Interval replay of the SLOT chain by separate code, to reach VERIFIZIERT-EXAKT.
2. A1: exact stresses in K for chart B' with the midpoint shelf row.
3. A2: Hessian bounds and rho_B; bootstrap in chart B'.
4. Exact values of the family constants in K; an exact description of the pocket of 9.
