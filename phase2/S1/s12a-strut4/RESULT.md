# RESULT p2-s12a-strut4 (plan item S1.2, STRUT-4 pilot, gate G1)

Dir: /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S1/s12a-strut4
No packing below U was found or computed (no ALERT).

## Gate report

strut4: certified radius = 0 unconditionally (the square-4 slot hypothesis "SLIDE-4" is OFFEN). Conditional on SLIDE-4:
radius 0.03 (D03u18: slide u4 >= -9/50 plus angle window of about +-20.3 deg; D03: u4 >= -4/25) and 0.02
(D02u18: u4 >= -9/50, all angles; D02: u4 >= -4/25).
leaves = 3,218,308 (D03u18), 578,403 (D03), 4,956,076 (D02u18), 167,908 (D02).
2nd checker = N/N on every certificate (check1 and check2 exit 0; check2 needed 0 bisections).
neg controls: both checkers reject (exit 1) all 9 tampered certificates. These are TA (false overlap code), TB (false h>=3/2 code), TC (deleted leaf), TD (delta tamper), TE (u_min tamper) and TF (weakened enclosures), plus D02 presented as D03, D03u18 presented as D03u20 and D02u18 presented as D02u20. The exact witness (delta 0.03, u -0.18, phi 27.8 deg, h = 1.49513 < 3/2) is rejected under all codes at radii 0 to 1e-4 by both checkers. E1 and 3 family slides (true packings) are never excluded, and code 3 is accepted at E1 by both checkers.
slack min: every leaf is certified >= 0 by an exact test. FLOAT geometric margin (min h - 3/2 over configurations that
violate the STRUT inequality) = 0.0457 (D03), 0.0229 (D03u18).
cpu = about 1.4 (cap 3) CPU-h in total.
scaling to 0.05 = not possible with the square-4-alone interface. FLOAT: under (H3) and (H4) the minimum of h is
1.4918 < 3/2 at delta = 0.05. Layer 1 closes at 0.035 (2.02M leaves) but not at 0.04 (not closed within 1e7 nodes).
At 0.05 square 13 must be carried in the branch and bound; the chain-model STRUT margin there is 0.023 (FLOAT).

## What was proved

Theorem (tex/strut4_lemma.tex, Thm 1), VERIFIZIERT-EXAKT. Setting and hypotheses:

- (H1) The seven core squares 0, 3, 5, 8, 11, 12, 16 are within delta of E1 (max norm on centre and angle). Nothing else
  is assumed about them.
- (H2) Q is a closed unit square whose interior is disjoint from each of those seven squares.
- (H3) Q's centre lies in [5/2, 39/10] x [27/20, 57/20], and u_B.(a_Q - a_8^E1) >= u_min.
- (H4) At delta = 3/100 only: theta_Q has a representative in [13/25, 123/100], i.e. theta_B + about +-20.3 deg.

Conclusion: the strut row of chart B' holds, h_4 = -v_8.(P_{16,1} - a_8) >= 3/2 (S_4 >= 0).

This is proved by a branch and bound over 9 dimensions: the poses of 8 and 16 in their delta-boxes, and the pose of Q.
Squares 5, 0, 12, 3 and 11 enter as uncertain obstacles. Each leaf closes by one of four exact tests:

- T0: the hypothesis is violated;
- T1: h >= 3/2 holds directly;
- T2: Q certainly overlaps one of the 7 obstacles;
- T3: on the leaf, the SAT branch is forced to case A or case B of the STRUT lemma, together with the STRUT inequality
  of that case.

Two independent interval checkers verify every leaf and the tiling:

- check1: python-flint arb, support-form first-order enclosures, top-down tiling;
- check2: its own exact Fraction E1 loader, vertex-form natural interval extension with bisection, tiling by exact
  volume plus a breadth-first reconstruction.

The domain constants are hard-coded in both checkers.

Corollary (BEWIESEN given the theorem): for every packing whose core is within delta of E1 (g = id) and whose square
labelled 4 satisfies (H3) and (H4), S_4 >= 0. No container and no side bound are used. This replaces Theorem slot(b)
plus Cor. strut rows of local_e1_v2.tex for square 4, provided the localisation (H3), (H4) is supplied.

## What is NOT proved (why the radius is 0)

The hypotheses (H3) and (H4) are the localisation of square 4. In a packing they come from square 13 and the chain
wall-2-9-13-4. Without square 13 they are genuinely needed:

- Witness (VERIFIZIERT-EXAKT, data/witness_d03u18.json): delta = 0.03, u = -0.18, phi = 27.8 deg, h = 1.49513 < 3/2.
- slot_exact.tex (union over bins) certifies only u4 >= -0.1847 at rho <= 0.01. That is too weak even for D03u18.

The target lemma SLIDE-4 is stated in tex section 5. It is OFFEN.

## FLOAT evidence for the interface

| quantity (FLOAT) | delta = 0.02 | 0.03 | 0.04 | 0.05 |
|---|---|---|---|---|
| chain model, min u4 | -0.1350 | -0.1361 | -0.1374 | -0.1387 |
| chain model, theta4 - theta_B (deg) | [-5.0, 7.7] | [-7.7, 9.0] | [-10.3, 10.2] | [-12.9, 11.2] |

- Margins to D03u18 at 0.03: 0.044 in the slide bound and 11 deg in the angle.
- With square 13 present and its slide bound u13 >= c13 (fl_slide4.py): min u4 = c13 - 0.0102, and theta4 - theta_B lies
  in [-7.7, 12.7] deg.
  - So D03u18 needs c13 >= -0.1698. The chain model gives u13 >= -0.1326, a margin of 0.037.
- min h over configurations that violate the STRUT inequality, under (H3) with u_min = -0.16 and the window:
  1.5457 / 1.5182 / 1.4918 at 0.03 / 0.04 / 0.05. It fails at 0.05.
  - At 0.05 it also fails with a 15 deg window (1.4965) and with (-0.15, 13 deg) (1.49993).
  - It holds only for u_min = -0.14 (1.5133), which leaves 0.0013 of margin to the chain extent.

## Files

- Certificates:
  - cert/cert_D02.npz, cert/cert_D03.npz, cert/cert_D03u18.npz, cert/cert_D02u18.npz
  - SHA-256 hashes in MANIFEST.json
- Checkers: code/check1.py, code/check2.py
- Layer 1 search: code/search.py
- Negative controls: code/negctl.py, code/tamper.py, cert/tamper_T[A-F].npz
- Logs:
  - logs/check{1,2}_*.json
  - logs/exit_codes.txt, logs/exit_codes_neg.txt
  - logs/neg_*.json
  - logs/negctl.json
- Lemma: tex/strut4_lemma.tex, tex/strut4_lemma.pdf (tectonic, 0 warnings)
- FLOAT scripts: code/fl_*.py, with logs/fl_*.log

## Next steps

1. SLIDE-4 per configuration at delta = 0.03, targeting the D03u18 hypotheses, in two stages:
   - (i) a joint branch and bound over squares 9 and 13 (with 2 and the walls) giving u13 >= -0.165;
   - (ii) a joint branch and bound over squares 13 and 4 (core boxes of 3, 12, 8, 16, 5, 0 as obstacles) giving
     (H3) with -9/50 plus the window.
   - The same checker architecture carries over. Estimated 1-3 CPU-h.
   - The centre box in (H3) and the labelling come from s12b's capacity step.
2. Then S1.3 can use the Corollary with D03u18.
3. For 0.05: carry square 13 in the strut branch and bound.
