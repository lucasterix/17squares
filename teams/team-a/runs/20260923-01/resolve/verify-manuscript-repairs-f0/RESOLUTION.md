<!-- Materialized by the Team A spawner from this worker's structured final output (workflow run wf_04ce973d-921). The harness refused some workers' own report-file writes; the text below is the worker's, verbatim. -->

# Objection resolution — resolve/verify-manuscript-repairs-f0

- resolution: **repair**
- severity_if_defect: statement
- files: /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/resolve/verify-manuscript-repairs-f0/REPORT.txt, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/resolve/verify-manuscript-repairs-f0/REPLACEMENT_M3.tex, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/resolve/verify-manuscript-repairs-f0/m3_check.py, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/resolve/verify-manuscript-repairs-f0/m3_check.out, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/resolve/verify-manuscript-repairs-f0/RESULT.json

## Derivation

Resolver report: verify-manuscript-repairs, finding M3. RESOLUTION: REPAIR

Claim or experiment
- Item: M3 in archive/legacy_workspace/SOLUTION.tex (sha256 abaf43c9...e25e17916).
  - Line 1299, the title: "The same-cell alternative never occurs".
  - Lines 1301-1303: "the second one---both fat intervals in one band, centres confined to one cell---is never realised, so that in fact f1+f2<=D always".
- Auditor: verify-manuscript-repairs, verdict APPROVE-WITH-CHANGE. I did not write the manuscript, M3, or any audit of it.
- Status of this resolution: PROVED. The defect is an unproved overclaim, and the repair below is sufficient. Severity: statement. No theorem, threshold or dependency changes.
- Domain and conventions, as in the manuscript:
  - squares are closed, interiors are disjoint, and boundary contact is allowed;
  - A_j and A'_j are open centred intervals of length f_j;
  - C_k=(ks+d,(k+1)s) is open;
  - generic phases avoid every core endpoint;
  - L0=11689/2500, s=3937/4000, d=3693/5000, gamma=1689/2500, D=34457/20000.
- Dependencies: thm:twoangle (TA1) and thm:samecell (SC1, with its 16120-leaf certificate). Both are inherited-audited. Nothing here uses RP3/RP4, MP6/MP7, TEAM-A-R01-STRUCT or RP4O1.

1. What the text asserts and what is proved

Three statements, all under Hypothesis fifteen:
- P: no packing has A1 and A2 meeting one common band with both centres in one cell. This is the literal reading of lines 1301-1302.
- P': the second alternative f1+f2+2p12<=2D never holds.
- Q: f1+f2<=D. This is thm:samecell.

(a) Both P and P' imply Q.
- P implies Q because "Distinct columns" and "Centre box" show that f1+f2>D forces a common cell.
- P' implies Q by the disjunction in thm:twoangle.

(b) Only Q is proved. Every step for the rest assumes f1+f2>D: the proof of thm:samecell, the standing assumption at line 1336, lem:pinnedcols, and the certificate. Check D1 confirms the scope. Of the 16120 leaves, 2784 are labelled "F<=D" and carry no margin, and my exact recomputation gives f1max+f2max<=D on each one. So nothing is certified there. The other 13336 leaves have f1max+f2max>D.

(c) Neither P nor P' follows from what is proved.
- P' does not follow, because the two alternatives can hold at once:
  - frames (21/29,20/29) twice give f1+f2=155374/105125<=D and f1+f2+2p12<=2D, with slack 0.5531;
  - frames (21/29,+-20/29) also give both, with slack 0.5194.
- P does not follow, for two reasons.
  - Interval level. Let f1=f2=f(41/29). Then A1=(s,s+f1) and A2=(2s+d-f2,2s+d) both lie in [s,2s+d] and meet exactly C_1, with f1+f2<=D. So "Distinct columns" has no converse.
  - Structure. Suppose kappa and lambda are both constant. If A_j met C_k with k!=kappa, the open set (A_j cap C_k)-ks would contain a generic a, and a+ks in A_j would force k=kappa(a). So A1 and A2 meet only C_kappa, and likewise A'1 and A'2 meet only C_lambda. Hence P implies that kappa and lambda are never both constant. thm:tokens proves only that at least one of them is constant.

(d) P is not refuted. A counterexample would be an actual admissible packing in [0,L0]^2 satisfying Hypothesis fifteen, with f1+f2<=D and a common cell. That is a point of the open F<=D branch, and none is known. E1 has N=7, so it is outside the class. P may even be vacuously true.

So the text claims to show something it does not prove, but the sentence is not shown to be false. This agrees with STATUS Correction 5. Resolution: REPAIR.

2. Repair (REPLACEMENT_M3.tex)

Replace the title line 1299 and lines 1301-1303 by:
\subsection{The branch $f_1+f_2>D$ is empty}\label{sec:samecell}
Theorem~\ref{thm:twoangle} leaves two alternatives. We now show that, under Hypothesis~\ref{hyp:fifteen}, the regime $f_1+f_2>D$, which we call the \emph{same-cell regime}, is empty. Hence $f_1+f_2\le D$ always, so the first alternative of Theorem~\ref{thm:twoangle} holds and the second is never needed. In the same-cell regime, by the proof of Theorem~\ref{thm:twoangle}, $A_1$ and $A_2$ meet one common band, so do $A_1'$ and $A_2'$, and both centres are confined to one cell. This section does not exclude configurations with $f_1+f_2\le D$ in which $A_1,A_2$ meet a common band and $A_1',A_2'$ meet a common band. The argument uses one more consequence of full columns and rows.

The auditor's text, as written, is also correct and sufficient. My three changes are optional precision: Hypothesis fifteen is stated, the undefined "fat intervals" are named, and "never needed" is explained.

3. Proof that the repair is sufficient

S1. Every sentence is proved.
- "The regime is empty" is thm:samecell, and "Hence" is immediate from it.
- The regime sentence comes from the proof of thm:twoangle. With lambda identically r, "Distinct columns" gives k1=k2. "Centre box" gives A'_j within [rs,(r+1)s+d], which needs only lambda identically r, and places both centres in the (k,r) box. The statement is symmetric under x<->y, so it also holds in the original coordinates.
- "Does not exclude" is true. The section's only exclusion is thm:samecell. lem:gaps and cor:pin are necessary conditions. lem:pinnedcols, lem:corner and the certificate assume the regime. cor:samecell follows from f1+f2<=D.

S2. Once the regime is defined as f1+f2>D, the titles of lem:pinnedcols and thm:samecell and the assumption at line 1336 become exact. This matches the audited source SAME_CELL.tex.

S3. No text depends on the removed claim.
- The phrases occur only at lines 1299 and 1302.
- Line 115, cor:samecell, sec:complement and the approved M4, M5 and N1 texts use only f1+f2<=D, cor:pin, or a pair with k1!=k2.

S4. "Hence" now follows the emptiness sentence, which removes the non sequitur in the original proposal.

S5. LaTeX, checked structurally only (there is no TeX engine): braces and $ signs are balanced, the refs exist, and the label is kept.

4. Replay

/opt/homebrew/bin/python3 teams/team-a/runs/20260923-01/resolve/verify-manuscript-repairs-f0/m3_check.py
Expected output: "ALL 35 CHECKS PASS". All arithmetic is exact, with Fraction. No producer code was imported; the certificate files were read as data only.

5. Negative control and remaining gap

E1 is not in Hypothesis fifteen, and the repair excludes nothing. G is unresolved, and P remains open.

A possible route to P, re-derived as a remark and not load-bearing: lem:pinnedcols, the cell box and lem:corner need only k1=k2. Certifying the SC1 pair inequality on the 2784 "F<=D" leaves under that hypothesis would therefore prove P. The f0 grid, which is HEURISTIC, found a deficit of at least 0.0338 there. This is new work, not part of this repair.
