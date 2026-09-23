<!-- Materialized by the Team A spawner from this worker's structured final output (workflow run wf_04ce973d-921). The harness refused some workers' own report-file writes; the text below is the worker's, verbatim. -->

# Objection resolution — resolve/verify-manuscript-repairs-f5

- resolution: **repair**
- severity_if_defect: proof-gap
- files: /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/resolve/verify-manuscript-repairs-f5/REPORT.txt, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/resolve/verify-manuscript-repairs-f5/RESULT.json, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/resolve/verify-manuscript-repairs-f5/REPLACEMENT_M10.tex, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/resolve/verify-manuscript-repairs-f5/m10_check.py, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/resolve/verify-manuscript-repairs-f5/m10_check.out, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/resolve/verify-manuscript-repairs-f5/tex_check.out

## Derivation

RESOLUTION M10 (lem:pinnedcols, SOLUTION.tex 1350-1352; sha256 prefix abaf43c9a5badce7). Verdict: REPAIR. The auditor's objection is correct and the auditor's change is a sufficient repair. The lemma statement is true and unchanged. Labels: PROVED (repaired step); COMPUTED_RIGOROUS (Fraction checks).

Definitions and standing assumptions
- L0=11689/2500, s=3937/4000, d=L0-4s, gamma=L0-4, D=s+d, I=(d,s), C_k=(ks+d,(k+1)s), B=U_j (j+gamma, j+1).
- w_j=|cos|+|sin| lies in [1,sqrt2]. The closed x-projection of Q_j is [x_j-w_j/2, x_j+w_j/2].
- f_j=w_j-gamma(w_j^2-1) and A_j=(x_j-f_j/2, x_j+f_j/2).
- Genericity refers only to the endpoints of the 15 core x-intervals.
- Standing assumptions: Hypothesis fifteen, lambda==r, f_1+f_2>D, and A_j lies in [ks,(k+1)s+d].

T and inf T
A_1 and A_2 lie in an interval of length D, which is less than f_1+f_2, so they overlap and their union is an open interval meeting C_k. So T=((A_1 u A_2) n C_k)-ks=(inf T, sup T) lies in I, and inf T = max(min_i(x_i-f_i/2), ks+d) - ks >= d.

The defect
The written proof covers generic a>inf T and generic a<inf T, then claims the result "for every generic a in I".
- If inf T>d, then inf T lies in I. No hypothesis makes it non-generic, because inf T is set by the remaining squares and not by the cores. So the phase a=inf T is not covered: this is a proof gap.
- Changing only "<" to "<=" in the phase condition breaks the next line. At a=inf T we get (inf T+k's)-(inf T+ks-s)=(k'-k+1)s<=0, with equality iff k-k'=1. So the displayed strict bound is false there.
- Exact interval model B (not a packing): k=1, w_1=w_2=21/20, left ends of A_1, A_2 at s+d+1/1000 and s+d+2/1000. It satisfies all the standing interval assumptions. It gives inf T=d+1/1000 and, at k'=0, probe = min_i(x_i-f_i/2) - s exactly.
- Mirror model C (A_j starting at s+2/1000 and s+3/1000): sup T<s, and the mirrored strict bound also fails, at a=sup T with k'-k=1.

Repaired text (auditor's text)
"a generic $a\le\inf T$ has $a+k's\le\inf T+ks-s=\min_i(x_i-f_i/2)-s$".

Proof of the repaired step, case k'<k
- Case A (generic a>inf T). The interval (inf T, min(a, sup T)) is open and nonempty, so it contains a generic a'. Then a'+ks lies in A_1 u A_2, so kappa(a')=k by the forced column. Since kappa is nondecreasing, kappa(a)>=k>k'. So column k' is full, and cor:pin gives int Q_j n ({a+k's} x B) = empty.
- Case B (generic a<=inf T). Then d<a<=inf T, so inf T>d and inf T+ks=min_i(x_i-f_i/2). Hence a+k's = a+ks-(k-k')s <= inf T+ks-s = min_i(x_i-f_i/2) - s. For each i, w_i^2<=2 gives x_i-w_i/2 = (x_i-f_i/2) - gamma(w_i^2-1)/2 >= min_i(x_i-f_i/2) - gamma/2. Since s-gamma/2 = 12929/20000 > 0, the probe lies strictly left of the closed projection. It therefore misses Q_j, and so misses int Q_j.
- Cases A and B cover every generic a in I.
- Density step: if int Q_j n (C_{k'} x B) is nonempty, it contains an open box. That box contains a probe column with a generic phase, a contradiction.

Case k'>k
The reflection x -> L0-x maps phases a -> s+d-a (I to I), columns k -> 3-k and C_k -> C_{3-k}. It preserves B, f_j, lambda==r, the band condition and core genericity, and kappa stays nondecreasing. So this case follows from the case k'<k. Written out directly, it uses a>=sup T (when sup T<s) and a+k's >= max_i(x_i+f_i/2) + s > x_i+w_i/2. Here ">=" is also needed, as model C shows.

Alternative repair (not preferred)
Keep the strict text and conclude only for generic a in I minus {inf T}.

Recommended text
REPLACEMENT_M10.tex: the auditor's change plus two clauses, "so that inf T+ks=min_i(x_i-f_i/2)" and "If inf T=d every a in I exceeds inf T".

Dependencies
lem:chord, lem:hole, thm:twoangle, lem:gaps and cor:pin, all from the SC1 section. It does not use RP3, RP4, MP6, MP7, STRUCT or RP4O1.

Replay
From the worktree root: /opt/homebrew/bin/python3 teams/team-a/runs/20260923-01/resolve/verify-manuscript-repairs-f5/m10_check.py
Expected: 27 PASS, 0 FAIL, OVERALL: PASS. No producer code was imported. The LaTeX was checked only for structure (no TeX engine is available).

E1 control
E1 has 7 tilts >1/64, so Hypothesis fifteen does not apply to it. The repair changes no statement and excludes nothing.

Remaining gap
None for M10. Master still has to integrate the text.
