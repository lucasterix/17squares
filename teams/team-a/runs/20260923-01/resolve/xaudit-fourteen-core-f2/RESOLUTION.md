<!-- Materialized by the Team A spawner from this worker's structured final output (workflow run wf_04ce973d-921). The harness refused some workers' own report-file writes; the text below is the worker's, verbatim. -->

# Objection resolution — resolve/xaudit-fourteen-core-f2

- resolution: **repair**
- severity_if_defect: proof-gap
- files: /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/resolve/xaudit-fourteen-core-f2/REPORT.txt, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/resolve/xaudit-fourteen-core-f2/vb_c14_check.py, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/resolve/xaudit-fourteen-core-f2/vb_c14_check.out, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/resolve/xaudit-fourteen-core-f2/VBC14.tex, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/resolve/xaudit-fourteen-core-f2/claim.json

## Derivation

RESOLUTION: repair. The auditor is right that the step fails as written. The conclusion is true, and I prove it below with a repaired argument that uses none of VOIDBUDGET's lemmas or theorems. The auditor's weaker restatement ("the sub-domain is open") is superseded, because that sub-domain is empty.

Full report: teams/team-a/runs/20260923-01/resolve/xaudit-fourteen-core-f2/REPORT.txt. The harness refused REPORT.md, so the same content is in REPORT.txt.

## Setup
Definitions and constants are quoted from VOID_BUDGET.tex @ 49d4f23. The hypotheses of Corollary 5 are:
- (i) k walls are all-apex at h*=6686/10000: every square meeting the open strip Sigma_w(h*) has sin t >= h*.
- (ii) There are m1+m2 pairwise interior-disjoint triangles Delta^-(X,e). Each has an owner of tilt >= t0=arctan(3/4) and is interior-disjoint from the k trapezoids T_w(h*).
- (iii) k psi* + m1 v0 + m2 ve > V^2-17, where psi*=1.2154422, v0=0.1071894, ve=0.2321894 and V^2-17=4.8612354.

P14 is the class of admissible 17-packings in [0,L]^2 with L<=V and at most three tilts > 1/64. It contains C14.

## 1. The step as written fails
The thresholds 23, 35, 46 are the m2=0 table. With m1+m2<=12, the exact Fraction enumeration shows:
- For k=2, (iii) holds exactly at (m1,m2) in {(0,11),(0,12),(1,11),(2,10)}.
- For k<=1, it holds nowhere.

So the auditor's gap is real. It is not a counterexample to the conclusion.

## 2. Repair: Lemma VBC14 (PROVED; arithmetic exact)
Statement: no P14 packing satisfies (i), (ii) and (iii) for any k.

The proof uses only definitions, containment and area. From (ii) it uses only three facts: owner tilt > 1/64, pairwise disjointness, and disjointness from the trapezoids. It does not use "clean" or "untouched".

**Step 0.**
- L^2>=17, so L>2h*.
- At least 14 squares have sin t <= 1/64 < h*. By (i), none of them meets an all-apex strip.
- Owners have tilt >= t0 > 1/64. So the owner set O lies in the set Tau of squares with tilt > 1/64, and |Tau|<=3.
- The triangles are distinct and nondegenerate, so there are at most 4 per owner and m1+m2<=12.

**Step 1 (k<=1).** The left side of (iii) is at most psi*+12ve = 4.0017, which is <= V^2-17.

**Step 2 (k>=3).** The near-axis squares lie in a closed rectangle of sides L-2h* and L-h*. So 14 <= (V-2h*)(V-h*) = 13.377, a contradiction.

**Step 3 (Lemma W).** Suppose X is in [0,L]^2, sin t(X) >= h, 5h^2 > 1, h < L/2, and X meets Sigma_b(h). Then both triangles Delta^-(X,e) at the lowest vertex p meet int T_b(h). The same holds for every wall, by symmetry.

Proof of Lemma W:
- The edges at p go to p+(cos a, sin a) and p+(-sin a, cos a).
- Containment gives h <= sin a <= p_x <= L-cos a <= L-h. Meeting the strip gives 0 <= p_y < h.
- Near p, int Delta^- is the open wedge of directions (tau, a), and (tau, pi/2-a) mirrored.
- tan min(a, pi/2-a) >= h/sqrt(1-h^2) > 1/2 > 1/64. So the directions (±2,1) lie inside both wedges.
- For small r, the point z = p + r(±2,1) satisfies 0<z_y<h and z_y<z_x<L-z_y. That is, z is in int T_b(h).

The hypothesis sin t >= h is needed. Exact counterexample without it: (cos, sin)=(4/5, 3/5) with p=(3/5, 13/20).

**Step 4 (k=2).**
- Since 2psi*+10ve = 4.7528 <= V^2-17, (iii) forces m1+m2 >= 11.
- Suppose a square Y meets one of the two strips. By (i), Y is in Tau.
  - If Y is in O, Lemma W removes two of its triangles, so m1+m2 <= 2+4+4 = 10.
  - Otherwise |O|<=2, so m1+m2 <= 8.
  - Either way this contradicts m1+m2 >= 11.
- So both open strips are empty. Their union has area at least 2Lh*-h*^2.
- Then 17 <= (L-h*)^2 <= (V-h*)^2 = 16.056, a contradiction.

## Consequence
The producer's statement "VOIDBUDGET Corollary 5 excludes nothing of C14" is correct, with the repaired proof. The same holds for the fifteen-core class. The corrected coverage line reads:
- k>=3: impossible by area.
- k<=1: (iii) fails, since there are at most 12 triangles.
- k=2: impossible by Lemma W together with the two-strip area bound.

No exclusion changes.

## Scope, dependencies and remaining gap
- Label: PROVED, with arithmetic COMPUTED_RIGOROUS.
- Dependencies: none. RP3/RP4, MP6/MP7, STRUCT and RP4O1 are not used. VOIDBUDGET's validity is not used; only its definitions are quoted.
- Scope: only Corollary 5 with its fixed constants. Other instantiations of Theorem 4 are not addressed. FRAME and HALFVOID were not re-examined.
- Remaining gap for this item: none.

## Replay
Run from the directory:
/opt/homebrew/bin/python3 vb_c14_check.py
The last line is VB_C14 PASS (Fraction only; about 1 s). The checker covers:
- **A.** Corollary 5 arithmetic and the full hit list.
- **B.** The area facts.
- **C.** 576 exact point tests of Lemma W plus the negative case. These are tests; Step 3 is the proof.
- **D.** E1 controls.

## Controls and disclosure
E1 at U and Team B's rational E1 at V each have 10 tilts <= 1/64, so they lie outside P14. Each has k=0, and every strip is met by 4-5 squares. The lemma asserts nothing about E1.

For information only, I read lines 200-224 of the auditor's xa_controls.py. No code of theirs is imported or run.

The LaTeX version is VBC14.tex. It was checked structurally only (no TeX engine). The candidate claim is claim.json (TEAM-A-R02-VBC14).
