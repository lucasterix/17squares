<!-- Materialized by the Team A spawner from this worker's structured final output (workflow run wf_04ce973d-921). The harness refused some workers' own report-file writes; the text below is the worker's, verbatim. -->

# Objection resolution — resolve/verify-manuscript-repairs-f4

- resolution: **repair**
- severity_if_defect: proof-gap
- files: /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/resolve/verify-manuscript-repairs-f4/REPORT.txt, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/resolve/verify-manuscript-repairs-f4/REPLACEMENT_M9.tex, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/resolve/verify-manuscript-repairs-f4/check_m9.py, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/resolve/verify-manuscript-repairs-f4/check_m9.out

## Derivation

RESOLUTION (f4), M9, the proof of lem:corner in SOLUTION.tex (lines 1367-1378). Verdict: REPAIR. The proof as written has real gaps, but the lemma is true. The auditor's replacement text is correct and sufficient. A consolidated full proof is in REPLACEMENT_M9.tex.

Setting and conventions. Hypothesis hyp:fifteen holds at L0 = 11689/2500, with s = 3937/4000, d = 3693/5000 and gamma = 1689/2500. The standing assumption of sec:samecell also holds: lambda == r, f1+f2 > D, A_j lies in [ks,(k+1)s+d] and A'_j lies in [rs,(r+1)s+d], with k,r in {1,2}. Squares are closed and boundary contact is allowed. Chords are open, the sets C_k and B are open, and the windows [m,m+gamma] are closed.

Gaps as written. Each is confirmed by an exact Fraction check.
(i) The chord at u=X sits at abscissa (k+1)s+d. That is the excluded endpoint of the open band C_{k+1}, so lem:pinnedcols does not apply to it, and "contains all the others" does not show that it avoids B.
(ii) X <= gamma*sigma*c can exceed s-d = 0.24565. For example, at (c,sigma) = (4/5,3/5) the bound is X = 0.3243. For u < X-(s-d) the chord lies right of (k+2)s, so it is unconstrained, and "(chords at small u contain it)" fails.
(iii) The case t=0 is never treated.
(iv) The bound X,Y <= gamma*sigma*c uses the standing assumption, which the proof does not cite.

Proof of the repaired lemma. Suppose X = x+w/2-(k+1)s-d > 0 and Y = y+w/2-(r+1)s-d > 0.
1. The standing assumption gives x <= (k+1)s+d-f/2 and y <= (r+1)s+d-f/2. Hence X,Y <= (w-f)/2 = gamma*sigma*c.
2. At tilt 0 we have w = f = 1, so X <= 0. The orientation is therefore +t or -t with t in (0,pi/4].
3. Take orientation +t. The vertices are R = (x+w/2, y-(c-sigma)/2) and T = (x+(c-sigma)/2, y+w/2). The two edges at R have horizontal extents sigma and c. Since X < sigma <= c, the vertical chord at x_R-u, for u in (0,X], is [y_R-u tan t, y_R+u cot t]. Its ends lie inside two different edges, so the open chord lies in int Q.
4. For u in (max(0,X-(s-d)),X), the abscissa lies in C_{k+1}. lem:pinnedcols with k' = k+1 then gives J_u ∩ B = ∅.
5. The J_u are nested, increase with u and contain y_R. Their union J = (y_R-X tan t, y_R+X cot t) is a connected subset of (0,L0) minus B. So J lies in a single window [m,m+gamma], m in {0,...,4}.
6. We have y_R = Y+(r+1)s+d-c, which lies in ((r+1)s+d-c, (r+1)s+d-c(1-gamma*sigma)]. This interval is inside (r+gamma, r+2), because (r+1)s+d-1-(r+gamma) = (3-r)(1-s) > 0 and (r+1)s+d < r+2.
7. Only the window with m = r+1 meets (r+gamma, r+2). Hence y_R - X tan t >= r+1.
8. Symmetrically, the row statement of cor:pin (the square avoids B x C_{r+1}) and x_T = X+(k+1)s+d-sigma in (k+gamma, k+2) give x_T - Y cot t >= k+1.
9. Put a1 = (r+1)(1-s)+c-d and a2 = (k+1)(1-s)+sigma-d. Add c times the first inequality to sigma times the second. This gives 0 >= a1c + a2sigma = 1 - dw + (1-s)[(r+1)c + (k+1)sigma] >= 1 - dw + 2(1-s)w. So w(d-2+2s) >= 1.
10. But d-2+2s = 7071/10000 and w <= sqrt2, while 2*7071^2 = 99998082 < 10^8. Contradiction.

Remaining orientation and corners.
- Orientation -t is the mirror of +t in the diagonal x=y (S R_theta S = R_{-theta}). The mirror swaps (k, pinnedcols, x-bound) with (r, cor:pin rows, y-bound). The direct computation gives the same inequality with c and sigma exchanged.
- The other corners follow from x -> L0-x and y -> L0-y. These map C_k to C_{3-k} and B to B, preserve {1,2}, and turn x >= ks+f/2 into x' <= (k'+1)s+d-f/2.
- Alternative repair for (i) and (ii): int Q and B are open, so int Q also avoids {(k+1)s+d} x B. The open chord at u=X therefore avoids B directly.

The auditor's text. APPROVED_EDITS.md M9 contains every step above, and each sentence was re-derived. REPLACEMENT_M9.tex makes some implicit steps explicit: why the chord lies in int Q, the facts c <= 1 and gamma*sigma < 1, the weights c and sigma, the -t mirror, and the reflection map. Either text may be used. An optional change to the statement: tie k and r to the standing assumption. Outside M9: at line 1388, "approx 1.4e-5" is a round-up of a value in (1.35e-5, 1.36e-5), and it is only a descriptive remark.

Checks. check_m9.py, run as /opt/homebrew/bin/python3 check_m9.py (about 8 s), gives checks=24275 FAIL=0.
- Exact: all constants; the gap witnesses; the reflections; the vertex and chord formulas at 27 Pythagorean angles, both orientations; the combination identities on a 4^8 grid, which proves the identity as a polynomial identity.
- 31104-point grid: corroboration only.
- Negative control: E1 has 7 tilts above 1/64, so hyp:fifteen fails for E1 and the lemma is vacuous on it.
- No producer code was imported.

Remaining gap. thm:samecell still depends on M10, N1 and the 16120-leaf certificate. G is unresolved.
