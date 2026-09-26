#!/usr/bin/env python3
"""Builds pocket_theorem_v2.tex from the phase-1 original (copied to ../orig/pocket_theorem.tex) by explicit,
asserted replacements (each old text must occur exactly once).  Repairs of review rev-b3-pocket, plan item S3.2."""
import sys, hashlib
SRC = '../orig/pocket_theorem.tex'; DST = 'pocket_theorem_v2.tex'
s = open(SRC).read()
R = []
def rep(old, new):
    n = s.count(old)
    assert n == 1, (n, old[:80])
    R.append((old, new))

# ---- preamble (cosmetic: fewer overfull boxes) ----
rep("\\usepackage{booktabs}\n", "\\usepackage{booktabs}\n\\emergencystretch=3em\n")
# ---- title, abstract ----
rep(r"""\large DRAFT (b3-max-tilt, 25.09.2026) --- status labels as in the project rules}""",
    r"""\large Version 2 (26.09.2026; phase2 S3.2 repairs of review rev-b3-pocket to the draft b3-max-tilt of 25.09.2026)\\
\large status labels as in the project rules}""")
rep(r"""We prove (Theorem~\ref{thm:main}; computer-assisted, with exact algebra, ball arithmetic, an independent
checker and negative controls) that for every configuration of E1's chain-tight combinatorial type
(hypotheses (F),(B),(C),(S),(P) below, all frame squares exactly axis-parallel) one has $L\ge U$,""",
    r"""We prove (Theorem~\ref{thm:main}; computer-assisted, with exact algebra, ball arithmetic, two independent
checkers and negative controls) that for every configuration of E1's chain-tight combinatorial type
(hypotheses (F),(B),(C),(S),(P) below, all frame squares exactly axis-parallel, and \emph{every strut square at the
block angle}; the latter is load-bearing, Section~\ref{sec:scope}) one has $L\ge U$,""")
rep(r"""\end{abstract}
""", r"""\end{abstract}

\paragraph{Changes in version 2 (review rev-b3-pocket).}
(1) Hypothesis (B) is now stated explicitly as ``every strut square $S_{13},S_4,S_5$ has the block angle'' and is
marked load-bearing for $S_5$; the false Scope remark that the strut bounds generalise by a width argument is
replaced by the reviewer's analysis (Section~\ref{sec:scope}).
(2) The Scope bullets on (C) and on the angle range were stale (the non-tight theorem is proved outside
$(0.45,0.65)$~rad; the clamped slider bound is used on $[0.24\text{ rad},32^\circ]$, not ``below $30.2^\circ$'').
(3) The independent checker is replaced by \texttt{check\_tree\_v2.py}: mode-correct $W$ test, domain, $R_{loc}$,
mode flags and file hashes hard-coded from this text, rigorous endpoint trigonometry (no libm assumption);
all seven trees re-verified leaf by leaf, with negative controls (Section~\ref{sec:global}). The reviewer's code is
listed as a third implementation.
(4) The description of the negative controls NC1--NC3 is corrected: the float-feasible poses quoted there lie at the
same block angle but \emph{outside} the reported unclosable boxes (Section~\ref{sec:global}).
No statement of a theorem changed except that (B) is spelled out; no status label was raised.
""")
# ---- Definition (B) ----
rep(r"""\item[(B)] \emph{Block}: $S_3,S_8,S_0,S_{13},S_4,S_5$ have angle $\theta$.""",
    r"""\item[(B)] \emph{Block}: $S_3,S_8,S_0,S_{13},S_4,S_5$ have angle $\theta$. In particular \emph{every strut square
$S_{13},S_4,S_5$ has the block angle}; this is an explicit, load-bearing hypothesis (for $S_5$ it cannot be
dropped without enlarging the model, Section~\ref{sec:scope}).""")
# ---- Lemma struts proof: say where (B) enters ----
rep(r"""For $S_5$ (angle $\theta$, centre $(x_5,y_5)$) the vertex offsets have $x$-maximum $\frac{c+s}2$ and
$y$-minimum $-\frac{c+s}2$, so $x_5\le L-\frac{c+s}2$ and $y_5\ge2+\frac{c+s}2$; as $s,c>0$,
$p_5=-sx_5+cy_5\ge -s(L-\frac{c+s}2)+c(2+\frac{c+s}2)$ and $p_0\ge p_5+1\ge P_0$.
\end{proof}""",
    r"""For $S_5$ (angle $\theta$ by (B), centre $(x_5,y_5)$) the vertex offsets have $x$-maximum $\frac{c+s}2$ and
$y$-minimum $-\frac{c+s}2$, so $x_5\le L-\frac{c+s}2$ and $y_5\ge2+\frac{c+s}2$; as $s,c>0$,
$p_5=-sx_5+cy_5\ge -s(L-\frac{c+s}2)+c(2+\frac{c+s}2)$ and $p_0\ge p_5+1\ge P_0$.
\end{proof}
\noindent\emph{Where (B) enters.} For $S_5$ the bound $P_0$ uses that $S_5$ has the block angle: with $S_5$
axis-parallel the same argument ($x_5\le L-\frac12$, $y_5\ge\frac52$, and $p_0-p_5\ge\frac12(1+c+s)$ for the
separation of $S_0$ and $S_5$ along $\vv$) gives only $P_0-(1-c)(1-s)$ (elementary: $P_0-P_0^{\rm axis}=
\frac12(c+s-1)^2=(1-c)(1-s)$), i.e.\ $0.0834$ less at E1; see Section~\ref{sec:scope}.""")
# ---- Lemma global: label + checker description + negative controls ----
rep(r"""\section{Global exclusion (computer-assisted)}""", r"""\section{Global exclusion (computer-assisted)}\label{sec:global}""")
rep(r"""\emph{Independent check.} \texttt{code/check\_tree.py} (no python-flint) replays the token list,
rebuilds every leaf (the leaves tile $D$ by construction) and re-verifies every certificate with numpy
interval arithmetic, outward rounding (\texttt{nextafter}) after every operation and an additional
$10^{-12}$ allowance on every $\sin,\cos,\tan$ value; leaves it cannot verify directly are subdivided
and re-certified by any certificate type. Tree sizes and hashes: Section~\ref{sec:repro}.
\emph{Negative controls} (all behave as required): boxes of radius $10^{-12},10^{-9},10^{-6}$ around E1
are never certified; without $R_{loc}$ the tree cannot close near E1 (NC1) or for
$\theta\in[\theta_0+10^{-3},\theta_0+2\cdot10^{-3}]$ (NC3); with all strut bounds lowered by $0.01$
it cannot close for $\theta\in[\theta_0-0.006,\theta_0-0.002]$ (NC2); in each case the reported
unclosable box contains a float-feasible pose (slack $+7.6\cdot10^{-4}$, $+1.2\cdot10^{-3}$, $+6.9\cdot10^{-3}$).
The checker itself, run on tree B3 with all strut bounds lowered by $0.01$, rejects 853 H8-leaves and
377 W-leaves (exit code 1), as it must.""",
    r"""\emph{Independent check, version 2} (\texttt{phase2/S3/s3-repairs/b3/check\_tree\_v2.py}; it replaces
b3's \texttt{check\_tree.py}, whose two defects were found by the review rev-b3-pocket: its $W$ test used the
chain-tight closed forms of $g_2,g_3$ in every mode, and it read the domain, $R_{loc}$ and the mode flags from the
tree file). The v2 checker
(i) hard-codes, for each of the seven trees, the $\theta$-domain, the domain $[-0.001,1.5708]\times[0.5,4.2]^2$ of
$(\varphi,C)$, $R_{loc}$ of Lemma~\ref{lem:local}, the mode flags, the admissible certificate types and the SHA-256
of the file; the file header is only \emph{compared} (any mismatch is a failure), and the leaves are rebuilt from
the pinned domain;
(ii) evaluates $W_1=(X_r-1)\cos\varphi+(L-1-Y_q)\sin\varphi-1$ \emph{per mode}: chain-tight with the closed forms
of Proposition~\ref{prop:exact}(i) (identities there) intersected with the direct formula, the clamped bound
$X_r^{cl}=\max(X_r,x(V_1)-1)$ of Remark~\ref{rem:clamp} under EXT, $L=U$ with the chain-slack intervals under
NONTIGHT, and $Y_q^{gen}$ of Remark~\ref{rem:yqgen} under YQGEN;
(iii) uses numpy interval arithmetic with outward rounding after every operation and encloses $\sin,\cos$ at every
float endpoint rigorously with \texttt{mpmath.iv} (no libm error assumption), $\sin,\cos(\varphi-\theta)$ by the
addition theorem;
(iv) re-checks the validity conditions (VQ), (VR), (VR$'$) on the $\theta$-range of each tree and the identities of
Proposition~\ref{prop:exact}(i) (sympy);
(v) subdivides leaves it cannot verify directly and re-certifies the pieces (claimed type first, then any
admissible type). Result: all seven trees A, B3, C, D, NT\_A, NT\_B, NT\_C re-verified leaf by leaf,
$3\,175\,940$ leaves, $6\,351\,873$ nodes, exit code 0 each (per-type counts in
\texttt{phase2/S3/s3-repairs/b3/runs/v2\_*.log}).
\emph{Third implementation}: the reviewer's \texttt{rev\_satcheck.py} and \texttt{rev\_wcheck.py}
(\texttt{phase1/B/rev-b3/code}; python-flint \texttt{arb}, own obstacle derivation and own separating-axis test,
$R_{loc}$ and domains pinned) re-verified every leaf of all seven trees (exit code 0) and every $W$ leaf with the
mode-correct $W_1$.
\emph{Negative controls} (all behave as required): boxes of radius $10^{-12},10^{-9},10^{-6}$ around E1
are never certified (chain-tight and non-tight mode; v2, also after subdivision); without $R_{loc}$ the tree cannot
close near E1 (NC1) or for $\theta\in[\theta_0+10^{-3},\theta_0+2\cdot10^{-3}]$ (NC3), and with all strut bounds
lowered by $0.01$ it cannot close for $\theta\in[\theta_0-0.006,\theta_0-0.002]$ (NC2). \emph{Correction (v2):}
version 1 said that the reported unclosable boxes contain float-feasible poses; in fact the three runs stopped at
their node budgets ($10^5$, $3\cdot10^5$, $10^5$ nodes; they were produced by an earlier \texttt{pocket\_bnb.py}
without the $W$ certificate: no $W$ leaves, no \texttt{use\_w} field) and the reported boxes
are infeasible (FLOAT maximal slack inside them $-1.2\cdot10^{-3}$, $-1.7\cdot10^{-3}$, $-3.6\cdot10^{-4}$; two
float codes agree to $10^{-15}$); the float-feasible poses with slack $+7.6\cdot10^{-4}$, $+1.2\cdot10^{-3}$,
$+6.9\cdot10^{-3}$ exist at the same block angle but outside the boxes. v2 is run on boxes of radius $10^{-7}$ and
$10^{-4}$ around these feasible poses and never certifies them; neither does it certify boxes of radius $10^{-7}$
around 48 further float-feasible poses (slack $>10^{-5}$; 12 each in the chain-tight, chain-tight+EXT, NONTIGHT and
NONTIGHT+EXT+YQGEN modes, block angles in $(\theta_0,0.95]$) with any infeasibility certificate (the certificates
\textbf{F}, \textbf{G}, which only use $L\ge f(\theta)>U$, and \textbf{R} are not infeasibility certificates and are
excluded from this control).
Checker controls: with all strut bounds lowered by $0.01$, v2 rejects tree B3 ($25\,164$ leaves fail; the reviewer's
third implementation: $25\,223$) and tree NT\_B ($152\,252$ leaves fail), exit code 1. (b3's v1 checker reported
853 H8- and 377 W-leaves for B3; its $W$ test used the closed forms $g_2,g_3$ also under the perturbation, where they
are no longer identities --- they hold only for the unperturbed strut bounds --- so that control was weaker than
intended. A first draft of v2 had the same flaw; it was caught because it certified a box around a float-feasible
pose of the perturbed relaxation. v2 uses the direct formula whenever the strut bounds are perturbed.) The reviewer's tamper
tree T3 (one leaf \textbf{R} with $R_{loc}$ equal to the domain), which v1 accepted, is rejected by v2 by the
pinned hash, by the pinned header, and with both comparisons switched off by the leaf test alone; with $W_2$
disabled, the $W$ leaves of the non-tight trees whose $W_1<0$ holds only with the chain-tight closed form are
rejected, and synthetic non-tight leaves with chain-tight $W_1<0<$ true $W_1$ are rejected.""")
# ---- Lemma small: re-verification ----
rep(r"""($[0.40,\theta_{lo}]$, 360\,507 nodes), \texttt{EXT=1 pocket\_bnb.py}; both closed with infeasibility
certificates only and re-verified by \texttt{check\_tree.py} (exit code 0).""",
    r"""($[0.40,\theta_{lo}]$, 360\,507 nodes), \texttt{EXT=1 pocket\_bnb.py}; both closed with infeasibility
certificates only and re-verified by \texttt{check\_tree\_v2.py} with the clamped $X_r^{cl}$ in its $W$ test and by the
reviewer's third implementation (exit code 0 each). (v1's re-check of their 825 resp.\ 954 $W$ leaves used the
unclamped chain-tight $g_3$; with the correct $W_1$ all of them verify directly.)""")
# ---- Theorem main: (B) explicit ----
rep(r"""Let a configuration be of chain-tight E1 type (Definition~\ref{def:type}), block angle
$\theta\in(0,\frac\pi2)$ arbitrary. Then $L=f(\theta)\ge U$.""",
    r"""Let a configuration be of chain-tight E1 type (Definition~\ref{def:type}; in particular every strut square
$S_{13},S_4,S_5$ has the block angle, hypothesis (B)), block angle
$\theta\in(0,\frac\pi2)$ arbitrary. Then $L=f(\theta)\ge U$.""")
rep(r"""two libraries (VERIFIZIERT-EXAKT). Lemmas~\ref{lem:global},~\ref{lem:small}: computer-assisted, VERIFIZIERT-EXAKT by two
implementations (arb; numpy with outward rounding --- the latter assumes libm $\sin,\cos,\tan$ errors
$<10^{-12}$). Theorem~\ref{thm:main}: proved modulo these certified computations.""",
    r"""two libraries (VERIFIZIERT-EXAKT). Lemmas~\ref{lem:global},~\ref{lem:small}: computer-assisted, VERIFIZIERT-EXAKT by three
implementations (the generator, python-flint \texttt{arb}; the reviewer's third implementation, \texttt{arb} with an own
derivation; \texttt{check\_tree\_v2.py}, numpy with outward rounding and \texttt{mpmath.iv} endpoint trigonometry,
no libm assumption). Theorem~\ref{thm:main}: proved modulo these certified computations, within the class of
Definition~\ref{def:type}.""")
# ---- Theorem nontight: (B) explicit + re-verification ----
rep(r"""Let a configuration satisfy (F),(B),(C$'$),(S),(P), block angle $\theta\in(0,\frac\pi2)$ arbitrary with $\theta\notin(0.45,0.65)$ rad.""",
    r"""Let a configuration satisfy (F),(B),(C$'$),(S),(P) (in particular every strut square has the block angle),
block angle $\theta\in(0,\frac\pi2)$ arbitrary with $\theta\notin(0.45,0.65)$ rad.""")
rep(r"""\texttt{treeNT\_C.json} ($[0.24,0.45]$, 1\,363\,363 nodes, chain slacks as intervals; re-verified by the checker,
exit code 0), run with""",
    r"""\texttt{treeNT\_C.json} ($[0.24,0.45]$, 1\,363\,363 nodes, chain slacks as intervals; re-verified by
\texttt{check\_tree\_v2.py} in its mode-correct NONTIGHT+EXT+YQGEN mode and by the reviewer's third implementation,
exit code 0 each), run with""")
rep(r"""(W 184\,734; R 10\,836; F 364; the rest SAT/container). Both re-verified by \texttt{check\_tree.py} in its
non-tight mode ($U$ enclosed from the exact rational isolating interval of $t_0$; exit code 0).""",
    r"""(W 184\,734; R 10\,836; F 364; the rest SAT/container). Both re-verified by \texttt{check\_tree\_v2.py} in its
non-tight mode with the mode-correct $W_1$ at $L=U$ ($U$ enclosed from an exact rational isolating interval of $t_0$;
exit code 0) and by the reviewer's third implementation. (v1's re-check used the chain-tight $W_1$ for these $W$ leaves;
with the correct $W_1$ at $L=U$, 1\,350 resp.\ 3\,817 $W$ leaves are not certified on the whole leaf by the v2
enclosures and are verified after checker-side subdivision; the reviewer's tighter \texttt{arb} enclosures verify
them directly through $W_2<0$. No leaf is invalid.)""")
# ---- Scope section ----
rep(r"""\section{Scope, and what removing each hypothesis needs}""",
    r"""\section{Scope, and what removing each hypothesis needs}\label{sec:scope}""")
rep(r"""\item \emph{Chain-tightness (C).} Used for $L=f(\theta)$ and for the strip positions $u_k$. In the E1
branch $W_1,W_2$ do not depend on the $u_k$ and are increasing in $L$, and the whole relaxation is
monotone in $L$; a non-tight version needs the global cover at $L=U$ with three chain slacks as extra
parameters and a hypothesis replacing (P7b) where gaps open between $S_3,S_8,S_0$ (OFFEN). For Burns
the non-tight statement is Theorem~\ref{thm:burns}.""",
    r"""\item \emph{Chain-tightness (C).} Used in Theorem~\ref{thm:main} for $L=f(\theta)$ and for the strip positions
$u_k$. Theorem~\ref{thm:nontight} removes it: only the chain order (C$'$) is kept, and $L\ge U$ (equality only for the
E1 family) is proved for every block angle outside the window $(0.45,0.65)$~rad (VERIFIZIERT-EXAKT, computer-assisted).
There (P) is kept unchanged: gaps opening between $S_3,S_8,S_0$ carry no obstacle, the relaxation is evaluated at
$L=U$ (Lemma~\ref{lem:monoL}) and the strip positions range over the slack intervals. Open: the window
$(0.45,0.65)$~rad ($25.8^\circ$--$37.2^\circ$), VERMUTUNG, supported by two independent FLOAT searches (b3: maximal
slack $\le-0.057$; rev-b3: best margin $-0.154$ at $0.45$ to $-0.054$ at $0.65$). For Burns the non-tight statement is
Theorem~\ref{thm:burns}.""")
rep(r"""\item \emph{Common block angle (B).} Forced in E1 by the E-E contacts $3|8$, $8|0$, $0|5$, $4|8$, $3|13$;
dropping it means separate angles for $S_{13},S_4,S_5$: the strut bounds generalise because a unit square
has width $\ge1$ in every direction, but the corner-on-face hypotheses must then be restated. OFFEN.""",
    r"""\item \emph{Common block angle (B) --- load-bearing; stated as the explicit hypothesis ``every strut square
$S_{13},S_4,S_5$ has the block angle''.} In E1 it is realised by the E-E contacts $3|8$, $8|0$, $0|5$, $4|8$, $3|13$.
Version~1 claimed that the strut bounds generalise to other strut angles ``because a unit square has width $\ge1$ in
every direction''. This is \emph{false for $S_5$} (review rev-b3-pocket): $P_0$ uses that $S_5$ sits at the block angle in
the corner formed by the top face of $S_{16}$ and the right wall. The width argument alone gives only $P_0-cs$
($0.49$ less at E1). Over all angles of $S_5$ the bound is smallest for $S_5$ axis-parallel, where it equals
$P_0-(1-c)(1-s)$, i.e.\ $0.0834$ less at E1 (FLOAT scan of the reviewer, \texttt{phase1/B/rev-b3/runs/s5\_psi\_scan.log};
the value at angle $0$ is elementary, see the remark after Lemma~\ref{lem:struts}). With this weaker bound the relaxed
pocket becomes feasible far below $\theta_0$: margin $+0.0169$ at $\theta_0$, $+0.0061$ at $48.5^\circ$ (where
$f=4.6559<U$), $-0.0014$ at $48.0^\circ$, i.e.\ feasible down to about $48.1^\circ$ (FLOAT, \texttt{rev\_s5axis.py},
\texttt{runs/s5axis\_relax.log}). In the full packing the axis-parallel $S_5$ then overlaps $S_4$ (separating-axis gap
$-0.133$), and the full 17-square NLP started from this configuration converges to Burns's basin
$L_B=4.6776482950$, not below $U$ (FLOAT, \texttt{rev\_full\_nlp.py}). Hence (B) for $S_5$ carries real weight:
dropping it requires $S_4$ (and possibly further squares) in the relaxation, and any future definition of a type
(``ring word $+$ contact graph'') must fix the angle class of each strut square. For $S_{13}$ and $S_4$ the bounds
$P_3,P_8$ use only a corner of an axis square ($K_{12}$, $K_{16}$) and the $\vv$-width of the strut, which is $\ge1$
for every angle; they survive a change of the strut's angle once the separation hypotheses (S) are restated for
unequal angles (not done here). OFFEN.""")
rep(r"""\item \emph{Angle range.} Chain-tight: all $\theta$ are covered (Theorem~\ref{thm:main}, with the clamped
slider bound of Remark~\ref{rem:clamp} below $30.2^\circ$). Non-tight: all $\theta$ except the window $(0.45,0.65)$ rad (VERMUTUNG there)
(Theorem~\ref{thm:nontight}; below $0.65$ rad with the general bounds, which allow $S_3$ to leave the left
column and $S_{15}$ to drop onto $S_6$).""",
    r"""\item \emph{Angle range.} Chain-tight: all $\theta$ are covered (Theorem~\ref{thm:main}; the clamped
slider bound of Remark~\ref{rem:clamp} is used on $[0.24\text{ rad},32^\circ]$ (Lemma~\ref{lem:small}, trees C and D),
below $0.24$~rad $f>U$). Non-tight: all $\theta$ except the window $(0.45,0.65)$ rad (VERMUTUNG there)
(Theorem~\ref{thm:nontight}; below $0.65$ rad with the general bounds, which allow $S_3$ to leave the left
column and $S_{15}$ to drop onto $S_6$).""")
# ---- Reproducibility ----
rep(r"""\texttt{runs/treeNT\_B.json}, \texttt{runs/treeNT\_C.json}; negative controls \texttt{runs/nc*.json}, \texttt{runs/check\_*\_nc.log}.""",
    r"""\texttt{runs/treeNT\_B.json}, \texttt{runs/treeNT\_C.json}; negative controls \texttt{runs/nc*.json}, \texttt{runs/check\_*\_nc.log}.
Version 2: \texttt{phase2/S3/s3-repairs/b3/check\_tree\_v2.py} (checker), \texttt{neg\_controls\_v2.py} (negative
controls), logs and summaries \texttt{b3/runs/v2\_*.\{log,json\}}, \texttt{b3/runs/nc\_*}, SHA-256 in
\texttt{phase2/S3/s3-repairs/MANIFEST.json}. Third implementation: \texttt{phase1/B/rev-b3/code/rev\_satcheck.py},
\texttt{rev\_wcheck.py}, \texttt{rev\_common.py} (logs \texttt{phase1/B/rev-b3/runs/satcheck\_*}, \texttt{wcheck\_*}).""")
rep(r"""H0 5\,329; BL 957; C 2\,427; W 34\,587; R 5\,120). Both re-verified by \texttt{check\_tree.py}
(exit code 0; 3\,172 resp.\ 4\,526 leaves needed checker-side subdivision).""",
    r"""H0 5\,329; BL 957; C 2\,427; W 34\,587; R 5\,120). Both re-verified by b3's v1 \texttt{check\_tree.py}
(exit code 0; 3\,172 resp.\ 4\,526 leaves needed checker-side subdivision) and by \texttt{check\_tree\_v2.py}
(exit code 0; 10 resp.\ 226 leaves needed checker-side subdivision).""")

for old, new in R:
    s = s.replace(old, new)
open(DST, 'w').write(s)
print(f"{len(R)} replacements applied -> {DST}; sha256 {hashlib.sha256(s.encode()).hexdigest()}")
