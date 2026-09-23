<!-- Materialized by the Team A spawner from this worker's structured final output (workflow run wf_04ce973d-921). The harness refused some workers' own report-file writes; the text below is the worker's, verbatim. -->

# Objection resolution — resolve/verify-manuscript-repairs-f3

- resolution: **repair**
- severity_if_defect: cosmetic
- files: /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/resolve/verify-manuscript-repairs-f3/check_pinning.py, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/resolve/verify-manuscript-repairs-f3/check_pinning.out, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/resolve/verify-manuscript-repairs-f3/REPORT.txt

## Derivation

RESOLUTION of M7 (finding of verify-manuscript-repairs; resolver f3)
Resolver: Team A, run 20260923-01, resolve/verify-manuscript-repairs-f3. Resolution: REPAIR. The auditor's change is proved sufficient. I add one optional wording refinement.
Target: archive/legacy_workspace/SOLUTION.tex (sha256 abaf43c9...e25e17916). The target is thm:threetilted, step "Pinning", lines 899-903. The manuscript was not edited.
Label: PROVED (the pinning bounds). Exact confirmations are labelled COMPUTED_RIGOROUS.

1. Disputed step
Line 900 reads: "The chain inequality applied to sub-chains gives p2>=1+bmin/2, p3>=1+3bmin/2, p4>=1+5bmin/2". It then gives p4<=L0-1-bmin/2, p3<=L0-1-3bmin/2 and p2<=L0-1-5bmin/2.

2. Is the step valid as written? No, but only at the level of the citation.
- Lemma lem:chain ("chain inequality") states only L >= cost(tau_{i1},...,tau_{im}). No position appears in its conclusion, so applying it to sub-chains gives only L >= cost(S).
- Exact witness (P5). Take the tight interval configuration of Section 4 and translate it by -1/2. The chain property still holds, the coordinate order still holds, and all 31 sub-chain inequalities L0 >= cost(S) still hold. But p2-(1+bmin/2) = -1/2.
- What is missing is containment, p1 >= w1/2. It appears only inside the proof of lem:chain (line 769).
- The conclusions themselves are true (Section 3). So this is a citation defect, not a mathematical error. No statement or constant changes.

3. Proof of the pinning bounds
Setting:
- An admissible packing in [0,L]^2 with L <= L0 = 11689/2500. All tilts are <= b <= pi/4.
- bmin is a rational with bmin <= 1/w(b).
- Five members form a chain in the chain direction.
- p_k is a member's centre coordinate in the chain direction, w_k = |cos th_k|+|sin th_k|, and b_k = 1/w_k.
- Conventions: closed squares, closed containment, open box intervals. Boundary contact is allowed, so every ">=" includes equality.

The four facts used:
(a) Containment. The chain-axis projection of Q_k is [p_k-w_k/2, p_k+w_k/2], and it lies in [0,L]. So p1 >= w1/2 and p5 <= L-w5/2 <= L0-w5/2.
(b) Gaps. The intervals I_k = (p_k-b_k/2, p_k+b_k/2) are nonempty and pairwise disjoint, so their centres are distinct. Order them p1<...<p5. Take p_k<p_{k+1}. Disjointness means either p_k+b_k/2 <= p_{k+1}-b_{k+1}/2, or p_{k+1}+b_{k+1}/2 <= p_k-b_k/2. The second would force p_{k+1}<p_k. Hence g_k := p_{k+1}-p_k-(b_k+b_{k+1})/2 >= 0 for k=1..4.
(c) Box sides. tau_k <= b, and w = sqrt2 sin(tau+pi/4) is increasing on [0,pi/4]. So b_k >= 1/w(b) >= bmin for every member. This is also the proof's first sentence (line 889).
(d) AM-GM. (w+1/w)/2 >= 1.

Telescoping, for j = 2,3,4:
  p_j - (1+(2j-3)bmin/2) = [(w1+b1)/2-1] + [p1-w1/2] + sum_{k<j} g_k + sum_{k=2}^{j-1}(b_k-bmin) + (b_j-bmin)/2 >= 0,
  (L0-1-(9-2j)bmin/2) - p_j = (L0-L) + [L-w5/2-p5] + [(w5+b5)/2-1] + sum_{k=j}^{4} g_k + sum_{k=j+1}^{4}(b_k-bmin) + (b_j-bmin)/2 >= 0.
Every bracket is nonnegative by (a)-(d). These are exactly the bounds of (C3): pl_{2,3,4} = 1+(1,3,5)bmin/2 and pu_{2,3,4} = L0-1-(5,3,1)bmin/2. QED.
- The pattern "near-axis ends" is not needed.
- Only b_2,b_3,b_4 >= bmin, AM-GM on the two ends and L <= L0 are used.
- The sign of bmin is never used, because all its coefficients are positive.

4. The auditor's text is sufficient, and each clause is needed
- It cites (a) and (b) literally from the proof of lem:chain (lines 767-769: "Disjointness of consecutive open intervals gives ...", "With x_1>=w_1/2 and x_m<=L-w_m/2").
- It uses L <= L0, which is fixed at line 868, and it uses (c) and (d).
- By Section 3, these imply the conclusions that are kept.
- P3a shows L <= L0 is needed: with L = L0+1/100, all three upper bounds fail by 1/100 in an interval instance.
- P3b shows bmin <= b_k is needed: with an interior b_2 < bmin, the lower bound fails by 1213/60000.
- P2 shows the six bounds are sharp for these inequalities. The exact interval configuration w = (1, 1/bmin, 1/bmin, 1/bmin, 1) attains all six with equality.
- These are 1-D relaxation instances, not packings.

5. Exact text
In line 900, replace the phrase "The chain inequality applied to sub-chains gives" with the text below. The phrase lies entirely on line 900, so the auditor's "lines 900-901" is an imprecise location.
  The inequalities in the proof of Lemma~\ref{lem:chain}, read in the chain direction, give $p_1\ge w_1/2$, $p_{k+1}-p_k\ge\tfrac12(b_k+b_{k+1})$ for $1\le k\le4$, and $p_5\le L-w_5/2\le L_0-w_5/2$, where $w_k$ is the projection width and $b_k=1/w_k$ the box side of the $k$-th member of the chain. Combined with $\tfrac12(w+1/w)\ge1$ for the end squares and $b_k\ge b_{\min}$ for every member, they give
Keep the rest: "$p_2\ge1+b_{\min}/2$, ... for $k=1,2,3$."
My only changes to the auditor's text:
- I spell out b_k = 1/w_k, because the theorem also uses b for the tilt bound.
- I add the range of k.
The auditor's exact text is also correct and sufficient, so the refinement is optional.
An alternative I did not adopt: apply lem:chain to Q_1..Q_j inside the truncated slab [0, p_j+w_j/2]. That route needs a rectangle version of the lemma, so it is longer than this repair.

6. Dependencies and scope
- M6 is a separate approved edit (thm:fivechain returns a chain in coordinate order). Pinning itself needs only that the five squares form a chain, since the strict order then follows from (b).
- There is no dependence on RP3/RP4 (audited, not master-accepted), MP6/MP7 (unaudited), or the candidates TEAM-A-R01-STRUCT and RP4O1.

7. Negative controls (actual packings, exact arithmetic)
- Team B's E1 at L = V (49d4f23, sha256 80517f41...):
  - cos^2+sin^2 = 1 exactly, and containment holds exactly (minimum slack 7.48e-6).
  - There are 144 five-chains (x and y). Every one satisfies all six bounds with bmin = min 1/w_i, both with L and with L0. Minimum slack 0.0755.
- Archived E1 at U (decimals read as exact rationals):
  - |cos^2+sin^2-1| <= 1.0e-60 and containment slack >= 0.
  - 144 chains, minimum slack 0.0754.
- No exclusion is claimed, and E1 is not excluded.

8. Replay
  /opt/homebrew/bin/python3 teams/team-a/runs/20260923-01/resolve/verify-manuscript-repairs-f3/check_pinning.py
- Expected: 15 PASS, "TOTAL FAIL = 0", exit 0. The script reads 49d4f23 via git show.
- Files: check_pinning.py (sha256 66f727ba...), check_pinning.out (ff21c3f4...), REPORT.txt.
- Discovery was done in Fraction only; no floats appear in assertions.
- No producer or auditor code was imported or run.

9. Remaining gap
- None for M7. Severity: cosmetic, at the level of the citation.
- The FF1 manuscript write-up still depends on its other items (M1-M15, N1).
- G is unresolved.
- Delivery note: the harness refused the REPORT.md write, so the report is REPORT.txt (identical to this text).
