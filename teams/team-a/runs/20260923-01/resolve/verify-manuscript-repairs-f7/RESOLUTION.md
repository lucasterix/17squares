<!-- Materialized by the Team A spawner from this worker's structured final output (workflow run wf_04ce973d-921). The harness refused some workers' own report-file writes; the text below is the worker's, verbatim. -->

# Objection resolution — resolve/verify-manuscript-repairs-f7

- resolution: **repair**
- severity_if_defect: cosmetic
- files: /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/resolve/verify-manuscript-repairs-f7/REPORT.txt, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/resolve/verify-manuscript-repairs-f7/check_n1.py, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/resolve/verify-manuscript-repairs-f7/check_n1.out

## Derivation

RESOLUTION of N1: SOLUTION.tex line 1336, "by that theorem". Worktree HEAD f7a2bc1; SOLUTION.tex sha256 abaf43c9...e25e17916.

Verdict: REPAIR. This is a citation defect. The facts are true, and the proof of thm:twoangle proves them in full under the section's standing assumptions. Severity: cosmetic. Label: PROVED, plus exact checks in check_n1.py (34 checks, 0 FAIL).

SETTING
Lines 1333-1337 assume: hyp:fifteen; lambda==r at all y-generic phases; and f1+f2>D. From these they assert:
- (F1) A_1 and A_2 each meet exactly one band, and it is the same band C_k.
- (F2) A_j is contained in [ks,(k+1)s+d].
- (F3) A_j' is contained in [rs,(r+1)s+d].

1. NOT VALID AS WRITTEN
- The statement of thm:twoangle (lines 1208-1214) says: hyp:fifteen implies f1+f2<=D or f1+f2+2p12<=2D.
- f_j depends only on tau_j, and p12 only on the orientations. So under f1+f2>D the statement yields only f1+f2+2p12<=2D, which says nothing about positions. Check E2 confirms the statement mentions no C_k, A_j or A_j'.
- Exact illustration (checks C1-C10): two unit squares with frame (24/25,7/25), so w=31/25, and centres (1,1) and (29/10,29/10). They lie in [0,L0]^2 with disjoint interiors.
- The pair satisfies f1+f2-D=384311/12500000>0 and 2D-f1-f2-2p12=15345367/193750000>=0.
- Yet A_1 meets only C_0 and A_2 only C_2; likewise A_1' meets only C_0 and A_2' only C_2.
- This pair is not a hyp:fifteen packing and refutes nothing. It shows only that F1-F3 do not follow from the theorem's conclusion; they need the Hypothesis, through the proof.

2. RE-DERIVATION: THE PROOF STEPS SUFFICE
Exact constants: d=L0-4s=3693/5000<s; 4+gamma=L0; D-2d=h=s-d; (gamma+d)^2<2, so f_j>=min(1,sqrt2-gamma)>d by lem:chord.

(a) Forced column.
- Take a x-generic and k!=kappa(a). Column k is full: lem:hole gives four squares, and lem:cores gives each a chord of length >=1 there, with relative interior inside that square.
- If a+ks is in A_j, the chord of Q_j there has length >gamma, and its relative interior is disjoint from the other four.
- The total length would exceed 4+gamma=L0, a contradiction. So a+ks in A_j implies k=kappa(a).

(b) One band.
- A_j lies in (0,L0), because f_j<=w_j.
- The complement of J in (0,L0) is five closed pieces of length d: (0,d], [s,s+d], [2s,2s+d], [3s,3s+d], [4s,L0). The nonempty bands separate them. So a connected A_j of length >d meets J.
- Suppose A_j met two bands. Then it meets C_k and C_{k+1} and contains [(k+1)s,(k+1)s+d] with open margins on both sides.
- Generic a just below s then give kappa=k, while generic a just above d give kappa=k+1. Since d<s, this contradicts monotonicity.
- If A_j had a point below k_j*s, openness would put points of C_{k_j-1}, or points outside (0,L0), into A_j. The right end is symmetric, using (k_j+1)s+d, which equals L0 when k_j=3.
- Hence F2 holds with k_j. This step uses neither lambda nor f1+f2>D.

(c) Phase intervals and Distinct columns.
- T_j=(A_j cap C_{k_j})-k_j*s is a nonempty open subinterval of I, with kappa=k_j at its generic points, and |T_j|>=min(h,f_j-d).
- If k_1<k_2, then sup T_1<=inf T_2, so |T_1|+|T_2|<=h.
- But min(h,f_1-d)+min(h,f_2-d)>h: either one term is h and the other is positive, or the sum is f1+f2-2d>h.
- So k_1=k_2=k, which gives F1.

(d) Centre box, vertical part.
- Rows l!=r are full. If A_j' met C_l, an open set of b values would contain a y-generic b with b+ls in A_j', forcing l=r.
- A_j' meets J as in (b), so it meets only C_r, and the containment argument of (b) gives F3.

Steps (a)-(d) use only hyp:fifteen, lem:cores, lem:hole, lem:chord, lambda==r (only in d) and f1+f2>D (only in c). These are exactly the section's assumptions.

3. REPAIR TEXT
Endorsed, the auditor's text: replace "by that theorem" with "by the proof of that theorem (steps \emph{One band}, \emph{Distinct columns} and \emph{Centre box})". All six step names are verified present (E3). The named steps use Forced column and Phase intervals from the same proof.

Optional additions:
- Append ", which use only Hypothesis~\ref{hyp:fifteen}, $\lambda\equiv r$ and $f_1+f_2>D$".
- At line 1335, write "(after the transposition step in the proof of Theorem~\ref{thm:twoangle})". This WLOG is legitimate: reflection in x=y preserves hyp:fifteen, tilts and f_j; it swaps kappa and lambda; thm:tokens makes one of them constant; and f1+f2<=D is invariant under the reflection.

4. CONTROLS
- E1 has 7 of 17 tilts >1/64 (exact test), so it lies outside hyp:fifteen. No exclusion is claimed.
- The grid sample D1/D2 covers 668619 intervals and is labelled COMPUTED. It is consistent with (b) but is not a proof.

Dependencies: SOLUTION.tex lemmas only. There is no dependency on RP3, RP4, MP6, MP7, STRUCT or RP4O1, and no producer code was imported.

Replay: /opt/homebrew/bin/python3 teams/team-a/runs/20260923-01/resolve/verify-manuscript-repairs-f7/check_n1.py. Expected last line: SUMMARY: 34 checks, 0 FAIL.

Remaining gap: none for N1.
