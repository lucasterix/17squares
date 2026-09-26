# LOCAL-E1: assembled statement (26 Sep 2026, after reviews A3 and A5)

This file is the single place requested by reviewer A5 (repair 1). It states the assembled theorem and the exact
source of every ingredient. The LaTeX draft `A/a4-lemmas/local_e1.tex` is **out of date** on these points:

- Thm 8.2 is still marked OFFEN with rho_s = 0.005;
- step (4) uses the crude radius;
- Lemmas 6.2 and 7.1 are marked FLOAT.

It must be rewritten from this file; that is a task for the next round.

## Setting

- E1 is Bidwell's packing with side U = 4.675530093604550951634...; exact data in `phase1/shared/e1_exact.json`
  (K = Q[t]/(P_t), degree 18).
- The core is the 13 squares C = {0,1,3,5,6,7,8,10,11,12,14,15,16}.
- For a packing P of 17 closed unit squares (disjoint interiors, contact allowed) in [0,L]^2:
  - delta(P) = min over g in D4 and injective labellings pi of the core of the anchored sup-norm distance of the core's (x_i, y_i, theta_i mod pi/2) from g(E1);
  - positions are in length units, angles in radians.
  - The minimum exists because it is taken over a finite set.
- The E1 family Fam is the set of packings whose core coincides exactly with E1. Squares 2, 4, 9 and 13 then range
  over the coupled slide/rattler set described in `local_e1.tex` Prop 3.2(d); that description is FLOAT and is not used.

## Theorem (LOCAL-E1)

1. **Fixed side.** If P lies in [0,U]^2 and delta(P) <= 1/100, then P is in g^{-1}(Fam) for the minimising g.
   In particular no packing in a square of side L < U has delta <= 1/100.
2. **Side growth.** If P lies in [0,L]^2, then:
   - L - U > 0.006741 * delta(P) whenever 0 < delta(P) <= 1/125;
   - L - U > 0.006 * delta(P) whenever 0 < delta(P) <= 1/100.

   The constant 0.006741 is just below c/2 = 0.0067410172.... The literal form "L - U >= (c/2) delta" is still VERMUTUNG.

## Proof chain (checked step by step by A5, no gap)

1. **Labelling.** Choose a minimising (g, pi). Only existence is needed. The uniqueness radius 1/(2 sqrt2) claimed in
   Lemma 2.3 is **not** proved; the repaired proof by a4b gives only rho <= 1/30, and nothing depends on it.
2. **SAT branch validity.** This is Lemma 6.1 at r = 17/1000 >= 1/100: every core contact pair is separated only by an
   E1-tight line. That fixes a raw branch b of chart B', and the wall and pair rows hold.
   Status: VERIFIZIERT-EXAKT (A4 arb, A4 mpmath, A3).
3. **SLOT-CONFINEMENT.** Applied at rho = 1/100 (level-5 cells, L <= U + 1e-4). It shows that:
   - the non-core squares are 2, 4, 9, 13;
   - the designated lines are valid;
   - the STRUT and SHELF hypotheses hold.
   Status: VERIFIZIERT-EXAKT (a4b check_exact, a4b check2_vertex, A3 slotcheck). Sources: `A/a4b-slot-exact/`, `A/a3-checker/`.
4. **STRUT (Lemma 4.1).** Gives S4 >= 0 and S13 >= 0. Status: BEWIESEN (A4, re-read by A5).
5. **SHELF, midpoint form (Lemma 5.1).** Gives y6 - cos(th6)/2 - 1 >= 0. Status: BEWIESEN (A4, re-read by A5).
6. **Chart solution.** Hence (z, dL = 0) solves the system Sigma_b of chart B' (`A/a1b-chartBprime/CHART_Bprime.md`) with |z|_inf <= 1/100.
7. **Bootstrap.** a2's Thm boot (eps = 0, delta_max = 1/100) gives z = 0.
   Status of the certificate: VERIFIZIERT-EXAKT; a2's own checker, A3's Node replay, and a re-run by A5.
   Supporting facts in chart B', all VERIFIZIERT-EXAKT (a1b + A3):
   - zero first-order cones on all 128 branches;
   - kappa >= 0.002767491;
   - c >= 0.013482034521.
8. **Growth.**
   - If L > U + 1e-4 the claim is trivial.
   - Otherwise SLOT applies as in step 3, and a2's two-sided bootstrap (eps = 0.006741, delta_max = 1/125) and the eps = 0.006 certificate (delta_max = 1/100) give the growth bounds.
   - Status: VERIFIZIERT-EXAKT (a2 + A3).

## Independence and remaining caveats (A5)

- Cross-agent numerical verification of each input rests on **one** agent, A3 (Node.js, BigInt). The other checkers
  were written by the producing agents.
- The human lemmas have had exactly one second reader, A5.
- A5 did not re-run the 1 GB SLOT replays. It checked their SHA-256 against A3's MANIFEST.
- Some certificates are near-critical:
  - the fixed-side certificate at 1/100 tolerates about 10% Hessian inflation;
  - two one-sided certificates tolerate only about 0.3%.

  Robust replacements exist: 0.0055 up to 1/125 and 0.003 up to 1/100, both with Hessian bounds x1.01.
- Format caveat: the member rows in certs_Bprime.json are not position-aligned for pair (11,16) option 1. Match them by exact
  gradient, as a2 and A3 do.
- A5's FLOAT falsification found nothing.
  - 795 genuine-packing break runs: min L - U = -4.9e-13, at the family.
  - Growth over 78 directions: min ratio 0.0137, about twice the certified constant.
  - Power controls: removing square 2, 4 or 13 lets L drop below U, removing 9 does not.

## Comparison

| Local optimality result | Radius |
|---|---|
| Legacy LOC certificate (archive) | 6e-6 |
| jlevy BC-240, n = 11 | about 0.004 |
| **LOCAL-E1, n = 17** | **0.01** (sup-norm chart; 0.01 rad is about 0.57 deg) |

As far as we know this is the first rigorous local optimality and isolation theorem for n = 17.
