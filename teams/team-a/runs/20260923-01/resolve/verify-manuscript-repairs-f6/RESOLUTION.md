<!-- Materialized by the Team A spawner from this worker's structured final output (workflow run wf_04ce973d-921). The harness refused some workers' own report-file writes; the text below is the worker's, verbatim. -->

# Objection resolution — resolve/verify-manuscript-repairs-f6

- resolution: **repair**
- severity_if_defect: statement
- files: /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/resolve/verify-manuscript-repairs-f6/REPORT.txt, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/resolve/verify-manuscript-repairs-f6/check_m12.py, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/resolve/verify-manuscript-repairs-f6/check_m12.out, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/resolve/verify-manuscript-repairs-f6/REPLACEMENT_M12.tex, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/resolve/verify-manuscript-repairs-f6/RESULT.json

## Derivation

Resolver report: verify-manuscript-repairs, finding M12. RESOLUTION: REPAIR

Claim or experiment
- Item: edit M12 in archive/legacy_workspace/SOLUTION.tex (sha256 abaf43c9...e25e17916, read-only).
  - Line 1065, in the statement of cor:onesixtyfour: "tilt greater than $1/64$ radian $=0.89525^\circ$".
  - Lines 1082-1083, in a remark: "at $L_0$ the second hypothesis forces $\ell(\delta)>0.98424661\ldots$, i.e. $\delta<0.8958548^\circ$, so the theorem cannot be pushed above $0.896^\circ$".
- Objection (verify-manuscript-repairs, APPROVE-WITH-CHANGE): line 1082's "delta < 0.8958548 deg" rounds the wrong way. Proposed repair: "delta < delta*, 0.8958548 deg < delta* < 0.8958549 deg" (f0's text).
- I did not write the manuscript, M12, f0's addition or the audit. No producer, auditor or resolver code was imported or run.
- Status: PROVED / COMPUTED_RIGOROUS, using exact Fraction enclosures. The objection is upheld, and the repair below is proved sufficient.
- Severity: statement. There is a false printed equality inside a corollary statement, and a false forced consequence in a remark. Neither is load-bearing. By grep, the decimals occur only at lines 1065, 1082 and 1083. Downstream text uses either 1/64 exactly or 0.895 deg, which is safe.
- Domain: thm:twotilts at L = L0 = 11689/2500, with delta in [0, pi/4). Definitions from the manuscript:
  - w(t) = cos t + sin t;
  - ell(t) = w(t) - sin 2t = 1 + w - w^2;
  - c0 := (2 L0 - 4 - sqrt2)/4;
  - H(delta): ell(delta) > max(L0/5, c0);
  - tilts are unsigned, in [0, pi/4].
- Dependencies: Lemma chord (the formula for ell') and the statement of thm:twotilts. Nothing from RP3/RP4, MP6/MP7, TEAM-A-R01-STRUCT or TEAM-A-R01-RP4O1 is used.

Proof
1. The binding term. L0/5 = 11689/12500 = 0.93512 < c0 (check T3), so H(delta) is ell(delta) > c0. Also 9/2 <= L0 < 4 + 1/sqrt2 (T1, T2), so thm:twotilts applies at L0.

2. delta* exists and is unique, and H(delta) holds iff delta < delta*.
   - ell'(t) = -sin t + cos t - 2 cos 2t = (cos t - sin t)(1 - 2w(t)).
   - For 0 <= t < pi/4, cos t - sin t = sqrt2 cos(t + pi/4) > 0 and w(t) >= 1. So ell' < 0 there, and ell is strictly decreasing on [0, pi/4].
   - ell(0) = 1 > c0 (U1), and ell(pi/4) = sqrt2 - 1 < c0 (U2; exactly, 5 sqrt2 < 2 L0).
   - Hence there is a unique delta* in (0, pi/4) with ell(delta*) = c0, and for delta in [0, pi/4), ell(delta) > c0 iff delta < delta*.

3. Enclosures.
   - D1: ell(0.8958548 deg) > c0, with margin >= 2.77e-10. So delta* > 0.8958548 deg.
   - D2: ell(0.8958549 deg) < c0, with margin >= 1.49e-9. So delta* < 0.8958549 deg.
   - B1: a certified bisection gives delta* = 0.8958548156883... deg.
   - D3: ell(0.896 deg) < c0, with margin >= 2.57e-6. So the sentence "cannot be pushed above 0.896 deg" is true at L0, as the remark says.
   - C1: c0 lies in (0.9842466094, 0.9842466095), so "0.9842466094..." is a correct truncation.
   - C2: c0 < 0.98424661, so the printed "0.98424661..." is a round-up.

4. The step as written is false. These counterexamples are certified.
   - delta0 := 0.8958548 deg lies in [0, pi/4) (X1) and satisfies H(delta0) at L0 (X2). But "delta0 < 0.8958548 deg" is false (X3). So "forces delta < 0.8958548 deg" fails. Only the converse is true.
   - delta1 := 0.8958548156883 deg satisfies c0 < ell(delta1) < 0.98424661 (X4). So "forces ell > 0.98424661" also fails when the decimal is read as a number.
   - Line 1065: 1/64 rad = 45/(16 pi) deg = 0.895246554891... deg, which is < 0.89525 deg (R1-R3). So the printed equality is false. Read as the decimal, it overclaims the corollary for tilts in (0.8952466, 0.89525] deg.

5. The repair (REPLACEMENT_M12.tex) is sufficient. Lines 1081-1083 become: "forces $\ell(\delta)>c_0:=(2L_0-4-\sqrt2)/4=0.9842466094\ldots$, i.e. $\delta<\delta^*$, where $\delta^*$ is the unique solution of $\ell(\delta^*)=c_0$ in $[0,\pi/4]$ (by the formula for $\ell'$ in Lemma chord, $\ell'<0$ on $[0,\pi/4)$ because $\cos t>\sin t$ and $w\ge1$; and $\ell(0)=1>c_0>\sqrt2-1=\ell(\pi/4)$), and $0.8958548^\circ<\delta^*<0.8958549^\circ$".
   - Every clause is proved in steps 1-3: C1, step 2, D1, D2 and D3.
   - The paragraph's closing phrase "two tilts above 0.895 deg" is safe, because 1/64 rad > 0.895 deg (R5).
   - Amendment (a): the uniqueness clause. The auditor's text is true, but Lemma chord states only ell' <= 0, so the text does not show why delta* is well defined or why "i.e." is an equivalence. The clause is recommended.
   - Amendment (b): line 1065. The auditor's "approx 0.8952466 deg" rounds a lower bound up (R4). Correction 8 therefore gives "$1/64$ radian $=0.8952465\ldots^\circ$", which is a correct truncation (R3).
   - Consistency: the corollary's chain ell(1/64) >= 1548095/1572864 > 3937/4000 > c0 is confirmed (K1, K2, K4), and 1/64 rad < delta* (K3).

Reproduction
- Command: /opt/homebrew/bin/python3 teams/team-a/runs/20260923-01/resolve/verify-manuscript-repairs-f6/check_m12.py
- Expected output: "SUMMARY: 26 checks, 0 FAIL", with runtime under 1 s.
- Enclosures:
  - pi by the Machin formula with alternating atan series, rounded outward;
  - sin and cos by alternating Taylor series at x <= 1/30;
  - sqrt2 by isqrt;
  - ell on [a, b] by bounds from monotone terms;
  - degrees converted to radians with outward rounding.
- A labelled float cross-check gave delta* = 0.8958548156883734 deg, which is consistent with the certified values.

Adversarial checks
- E1 control: E1 (U < V) has 7 tilts > 1/64 rad, consistent with the corollary. No exclusion is claimed here.
- All of the auditor's enclosures were re-derived with my own kernel.
- c_0 and delta^* do not clash with any notation in SOLUTION.tex.
- The LaTeX was checked structurally only, since no TeX engine is available.

Coverage gained and remaining gap
- No mathematical coverage is gained. This is a manuscript fix, and cor:onesixtyfour with 1/64 rad exact is unaffected.
- The master still has to apply REPLACEMENT_M12.tex. G remains unresolved.
- The harness refused REPORT.md, so this text is in REPORT.txt.
