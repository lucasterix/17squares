#!/usr/bin/env python3
"""Builds chain_lemma_v2.tex from the phase-1 original (../orig/chain_lemma.tex) by asserted replacements.
Repairs of review rev-b1-b4-chain-forcing (B1 part), plan item S3.2.
Numbering note: the review cites 'Theorem 5.4', 'Remark 5.6', 'Theorem 5.2'; in the compiled original these are
Theorem 4.5 (thm:equality), Remark 4.7 (relation to the fixed-angle LP), Theorem 4.2 (thm:chain)."""
import hashlib
SRC = '../orig/chain_lemma.tex'; DST = 'chain_lemma_v2.tex'
s = open(SRC).read()
R = []
def rep(old, new):
    n = s.count(old)
    assert n == 1, (n, old[:90])
    R.append((old, new))

rep(r"""\usepackage{amsmath,amssymb,amsthm}
""", r"""\usepackage{amsmath,amssymb,amsthm}
\emergencystretch=3em
""")
rep(r"""(project 17squares-solo, strand B, milestone B-M1, label \texttt{b1-chain-lemma}; draft)\\[4pt]
Claude (solo mathematician), 25 September 2026""",
    r"""(project 17squares-solo, strand B, milestone B-M1, label \texttt{b1-chain-lemma}; \textbf{version 2})\\[4pt]
Claude (solo mathematician), 25 September 2026; version 2 (repairs after review rev-b1-b4-chain-forcing), 26 September 2026""")
rep(r"""\paragraph{Summary.}
We formulate and prove a general""",
    r"""\paragraph{Changes in version 2 (review rev-b1-b4-chain-forcing).}
(1) Theorem~\ref{thm:equality} (equality characterisation): the ``only if'' is restricted to inequalities that
enter the certificate with a \emph{positive} coefficient; for $0<\psi<\pi/2$ these are all of them. The literal
version~1 statement fails at $\psi\in\{0,\pi/2\}$ (two-square counterexample, Remark~\ref{rem:eqcounter}).
(2) The remark on the fixed-angle LP (Remark~\ref{rem:lp}) is corrected: $\mathrm{chain}(P)\le\mathrm{LP}(P)$ needs
$\tau=0$ and an LP augmented by all relations valid at $P$; the statement that L3, M2 and Cantrell have no tree-shaped
certificate holds only for the three-direction grammar of Definition~\ref{def:pot} (M2 is level-0 tight with the
direction set of b4; L3 and Cantrell have level-0 slack below their margins with one extra direction, FLOAT).
(3) The E1 numeric sentence of Corollary~\ref{cor:vshape} is restricted to its hypotheses ($|\beta|\le2\eta$).
(4) The reading of the classical proofs (Section~\ref{sec:forcing}) is labelled \lab{EXTERN}/\lab{VERMUTUNG}, not
\lab{BEWIESEN}.
(5) A scope caveat is added to Theorem~\ref{thm:local} (Remark~\ref{rem:localscope}): the uniform ball excludes E1's own
slide family; the polyhedral conditions (H1)--(H4) of b4 are the right form.
No other statement changed.

\paragraph{Summary.}
We formulate and prove a general""")
rep(r"""Finally we analyse how G\"obel's $s(5)$ proof (in the form of Friedman's survey) and Stromquist's $s(10)$ proof force the diagonal structure: by unavoidable point sets, never by an explicit chain; we explain""",
    r"""Finally we analyse how G\"obel's $s(5)$ proof (in the form of Friedman's survey) and Stromquist's $s(10)$ proof force the diagonal structure: by unavoidable point sets, never by an explicit chain (a reading of the literature, \lab{EXTERN}/\lab{VERMUTUNG}; G\"obel's original was not consulted); we explain""")
# ---- Corollary 3.4 numeric sentence ----
rep(r"""At the E1 direction $\psi=\theta_{E1}=50.195^\circ$ ($c=0.6402$, $s=0.7682$; numbers \lab{FLOAT}, for orientation only) and $\eta=15^\circ$ ($\chi=0.858$) the slopes are $0.714$ ($\beta>0$) and $0.586$ ($\beta<0$) per radian and the bound $\ge c+2s$ holds for $\beta\in[-34.9^\circ,\ 44.2^\circ]\cap[-\pi/4,\pi/4]$.""",
    r"""At the E1 direction $\psi=\theta_{E1}=50.195^\circ$ ($c=0.6402$, $s=0.7682$; numbers \lab{FLOAT}, for orientation only) and $\eta=15^\circ$ ($\chi=0.858$) the slopes are $0.714$ ($\beta>0$) and $0.586$ ($\beta<0$) per radian, and (if $\Delta\tan\delta\le0$) the bound $\ge c+2s$ holds for every $\beta$ admitted by the hypotheses, i.e.\ $|\beta|\le|\alpha|+|\alpha-\beta|\le2\eta=30^\circ$.
\emph{(Version 2.)} Version~1 stated the bound for $\beta\in[-34.9^\circ,44.2^\circ]$: these are the values up to which the sufficient condition $|\sin\beta|\le(\kappa(\beta)+\chi(\eta)s)/(2c+s)$ holds, but they lie outside the hypotheses $|\alpha|\le\eta$, $|\alpha-\beta|\le\eta$ of the corollary, which bound $|\beta|$ by $2\eta=30^\circ$. On the larger range the inequality $S\ge c+2s$ is supported only numerically (\lab{FLOAT}: $401\times401$ grid, $\alpha\in[-15^\circ,15^\circ]$, $\beta\in[-34.9^\circ,44.2^\circ]$, $\delta\in\{\alpha,\beta\}$, $\Delta=0$: minimum of $S-(c+2s)$ equal to $0.00107$ at grid resolution, true minimum $0$ at $\beta=0$; review rev-b1-b4, \texttt{runs/b1\_checks.json}, check D); it is not claimed.""")
# ---- Theorem 4.5 equality ----
rep(r"""\begin{theorem}[equality; chain-tight packings]\label{thm:equality}\lab{BEWIESEN}
$L(c+s)=p_i+p'_i$ holds iff there is a \emph{certificate tree} for $i$ (a choice, at every node, of one maximising rule of Definition~\ref{def:pot}, recursively down to wall rules) in which every inequality used is an equality, namely:
every wall rule used is a contact of the square with that wall ($x_k=\frac12\om_k$ etc.);
every link $(j,k)$ used has $g_d(Q_j,Q_k)\le0$, i.e.\ (being admitted) $-\tau\le g_d\le0$; for exact arithmetic ($\tau=0$) this means $g_d=0$: abutting projections (a link with $g_d<0$ is exact because of its correction term).""",
    r"""\begin{theorem}[equality; chain-tight packings]\label{thm:equality}\lab{BEWIESEN}
Let $\psi\in[0,\pi/2]$. In a certificate tree (a choice, at every node, of one maximising rule of Definition~\ref{def:pot}, recursively down to wall rules) every inequality enters with a \emph{coefficient}, the product of the bent-node coefficients ($c$ for the $x$-branch, $s$ for the $y$-branch) on its path to the root; all coefficients are $\ge0$, and for $0<\psi<\pi/2$ they are all positive.
$L(c+s)=p_i+p'_i$ holds iff there is a \emph{certificate tree} for $i$ in which every inequality used \emph{with positive coefficient} is an equality, namely:
every such wall rule is a contact of the square with that wall ($x_k=\frac12\om_k$ etc.);
every such link $(j,k)$ has $g_d(Q_j,Q_k)\le0$, i.e.\ (being admitted) $-\tau\le g_d\le0$; for exact arithmetic ($\tau=0$) this means $g_d=0$: abutting projections (a link with $g_d<0$ is exact because of its correction term).
For $0<\psi<\pi/2$ this reads: every inequality used is an equality. For $\psi\in\{0,\pi/2\}$ the restriction to positive coefficients is necessary (Remark~\ref{rem:eqcounter}).""")
rep(r"""\begin{proof}
Each potential is a maximum of expressions, each of which is a valid lower bound obtained by a finite chain of inequalities (proof of Theorem~\ref{thm:chain}). If $u\cdot z_i=p_i$, the maximising expression's chain of inequalities collapses, so each of its inequalities is an equality, recursively; conversely a tight tree gives $u\cdot z_i=p_i$ and $L(c+s)-u\cdot z_i=p'_i$.""",
    r"""\begin{proof}
Each potential is a maximum of expressions, each of which is a valid lower bound obtained by a finite chain of inequalities (proof of Theorem~\ref{thm:chain}); unfolding the tree, $u\cdot z_i-p_i$ is a sum of the slacks of the inequalities used, each multiplied by its coefficient. If $u\cdot z_i=p_i$, this sum of nonnegative terms vanishes, so every inequality with positive coefficient is an equality, recursively (at a bent node, $c(x_k-a_k)+s(y_k-b_k)=0$ forces $x_k=a_k$ only if $c>0$ and $y_k=b_k$ only if $s>0$); conversely a tree whose inequalities with positive coefficient are tight gives $u\cdot z_i=p_i$ and $L(c+s)-u\cdot z_i=p'_i$.""")
rep(r"""\begin{algorithm}[computing $\mathrm{chain}(P)$; input for B2]\label{alg:dp}""",
    r"""\begin{remark}[the restriction in Theorem~\ref{thm:equality} is necessary; added in version 2]\label{rem:eqcounter}
Let $L=2$, $\psi=0$ ($c=1$, $s=0$), $Q_1=[0,1]\times[\frac12,\frac32]$, $Q_2=[1,2]\times[\frac12,\frac32]$. Then $p_2+p'_2=2=L(c+s)$, but every certificate tree for $p_2$ contains, at the bent node, the $y$-wall rule $b=\frac12$ while $y_2=1$: this inequality is not tight, and it enters with coefficient $s=0$. The version~1 statement (``every inequality used is an equality'') is therefore false at $\psi\in\{0,\pi/2\}$; the corrected statement holds for all $\psi\in[0,\pi/2]$. (Counterexample from the review rev-b1-b4, \texttt{runs/b1\_checks.json}, check C.)
\end{remark}

\begin{algorithm}[computing $\mathrm{chain}(P)$; input for B2]\label{alg:dp}""")
# ---- Remark 4.7 LP ----
rep(r"""\begin{remark}[relation to the fixed-angle LP]
For fixed orientations and a fixed separation type, ``minimise $L$'' is a linear programme in $(z_1,\dots,z_n,L)$ whose constraints are exactly the wall inequalities and the gap inequalities $g\ge0$. A certificate tree of Definition~\ref{def:pot} is a nonnegative combination of these constraints in which all centre variables cancel (at each node the incoming and outgoing ``forces'' balance: $s\,e_2+c\,e_1=u$ at a bent node), i.e.\ a sparse feasible solution of the LP dual. Hence $\mathrm{chain}(P)\le\mathrm{LP}(P)\le L$, and the chain is the human-readable, path/tree-shaped part of the dual.
If $P$ is a local minimiser of $L$ among packings (e.g.\ a KKT basin of the catalogue), then $\mathrm{LP}(P)=L$: the LP's feasible points near $P$ are packings with the same orientations, so $P$ is a local and hence (convexity) a global LP minimiser. Thus \emph{every} locally optimal packing has an optimal dual certificate (a stress), and chain-tightness asks precisely whether a \emph{tree-shaped} one of the form of Definition~\ref{def:pot} exists; on the float catalogue data L3, M2 and Cantrell have none (defects $0.010$--$0.049$, Section~\ref{sec:numerics}, \lab{FLOAT}), while E1, Burns and the $(4,4,1)$ family do. The arch-structural LP (\texttt{e1lp.py}) reproduces $U$ at E1's angles; our DP reproduces it with a certificate supported on 6 of the 17 squares.
\end{remark}""",
    r"""\begin{remark}[relation to the fixed-angle LP; corrected in version 2]\label{rem:lp}
For fixed orientations and a fixed separation type, ``minimise $L$'' is a linear programme in $(z_1,\dots,z_n,L)$ whose constraints are the wall inequalities and the gap inequalities $g\ge0$ of the separating axes of the type. A certificate tree of Definition~\ref{def:pot} is a nonnegative combination of wall inequalities and link relations $d\cdot(z_i-z_j)\ge\lambda_d(j,i)$ in which all centre variables cancel (at each node the incoming and outgoing ``forces'' balance: $s\,e_2+c\,e_1=u$ at a bent node). Two of its ingredients are \emph{not} constraints of the LP of the separation type: (i) the DP admits $u$-links between squares for which $u$ is a face normal of neither square (e.g.\ two axis-parallel squares compared along the block normal); such a relation is valid at $P$ but is not a separating-axis constraint of the pair (Lemma~\ref{lem:sat}); (ii) for $\tau>0$ the link values contain the corrections $\min(0,g)$. Consequently the comparison $\mathrm{chain}(P)\le\mathrm{LP}(P)$ holds only for $\tau=0$ and for the LP \emph{augmented} by all relations admitted by the DP (they are valid at $P$); the chain is then a tree-shaped part of the dual of this augmented LP. (Version~1 claimed $\mathrm{chain}(P)\le\mathrm{LP}(P)$ for the LP of the separation type without these qualifications.)
If $P$ is a local minimiser of $L$ among packings (e.g.\ a KKT basin of the catalogue), then $\mathrm{LP}(P)=L$ for the LP of its separation type: the LP's feasible points near $P$ are packings with the same orientations, so $P$ is a local and hence (convexity) a global LP minimiser. Thus \emph{every} locally optimal packing has an optimal dual certificate (a stress), and chain-tightness asks whether a \emph{tree-shaped} one exists. The statement ``on the float catalogue data L3, M2 and Cantrell have none (defects $0.010$--$0.049$, Section~\ref{sec:numerics}, \lab{FLOAT})'' holds only for the three-direction grammar $\{e_1,e_2,u\}$ of Definition~\ref{def:pot}: with the direction set $D^+$ of b4 (axes and all exact face normals) M2 is level-0 tight, and with one further direction that is not a face normal the level-0 slack of Cantrell drops to $0.000677$ (margin $L-U=0.004595$) and that of L3 to $0.001975$ (margin $0.003045$) (\lab{FLOAT}, two code paths; review rev-b1-b4, \texttt{runs/dag\_check.json}, \texttt{tree\_B006\_27.12.txt}, \texttt{tree\_B004\_132.5.txt}). E1, Burns and the $(4,4,1)$ family are chain-tight already in the three-direction grammar. The arch-structural LP (\texttt{e1lp.py}) reproduces $U$ at E1's angles; our DP reproduces it with a certificate supported on 6 of the 17 squares.
\end{remark}""")
# ---- Preview numbers: add grammar caveat ----
rep(r"""Not chain-tight: L3 $4.678575$ (defect $0.0102$), M2/L4 $4.678926$ ($0.0117$), Cantrell $4.680125$ ($0.0486$), $4.681690$ ($3.1\cdot10^{-4}$), $4.681980$ ($7.9\cdot10^{-3}$), \dots.""",
    r"""Not chain-tight in the three-direction grammar of Definition~\ref{def:pot}: L3 $4.678575$ (defect $0.0102$), M2/L4 $4.678926$ ($0.0117$), Cantrell $4.680125$ ($0.0486$), $4.681690$ ($3.1\cdot10^{-4}$), $4.681980$ ($7.9\cdot10^{-3}$), \dots\ (with larger direction sets these defects shrink or vanish; Remark~\ref{rem:lp}).""")
# ---- Theorem 6.4 scope caveat ----
rep(r"""\begin{remark}[what the local lemma does and does not control]\label{rem:local}""",
    r"""\begin{remark}[scope of Theorem~\ref{thm:local}; added in version 2]\label{rem:localscope}
The hypotheses of Theorem~\ref{thm:local} form a \emph{uniform ball}: every one of the six squares within $\rho$ (centre) and $a$ (angle) of E1, with $\rho<0.0278$ in any case. This ball excludes most of E1's own optimal family: square~2 slides in $+x$ by up to $\approx0.0376$ at $L=U$ (Remark after Corollary~\ref{cor:vshape}), which exceeds every admissible $\rho$; and for $\rho=0$ the wall squares 2, 6 and 14 cannot rotate in place without leaving the container (a square at angle $\phi\not\equiv0$ needs distance $\frac12\om(\phi)>\frac12$ from the walls), so the admissible set is thin (review rev-b1-b4, \texttt{adv\_t64b}: of 6000 ball-constrained samples only 0, 0, 2 and 15 were valid packings for the four $(\rho,a)$ cases, \lab{FLOAT}). The theorem is correct as stated, but per-square radii, or the polyhedral open conditions (H1)--(H4) on relative positions of b4 (\texttt{forcing\_v2.tex}, Theorem~3.7), which contain the whole slide family and impose no condition on $L$, $\theta$ or absolute positions, are the right form for forcing; for the exact angle pattern b4's Theorem~3.7 supersedes part (i).
\end{remark}

\begin{remark}[what the local lemma does and does not control]\label{rem:local}""")
# ---- Section 7: classical proofs -> EXTERN/VERMUTUNG ----
rep(r"""\section{How G\"obel and Stromquist force the diagonal structure (task (f))}\label{sec:forcing}
""", r"""\section{How G\"obel and Stromquist force the diagonal structure (task (f))}\label{sec:forcing}
\noindent\emph{Status of this section (version 2): \lab{EXTERN}/\lab{VERMUTUNG}.} It is a reading of the literature (Friedman's survey for $s(5)$ --- G\"obel's original was not consulted --- and Stromquist's paper, read in full). The statement that these proofs never force a chain explicitly, and the interpretation of their structure, are readings of these sources and not proved here; version~1's result file listed this statement as \lab{BEWIESEN}, which was wrong. Only the elementary facts (distances, the tightness of the single-box lemma at the critical side) are checked computations.
""")
rep(r"""\emph{Where the chain hides} (our reading, \lab{BEWIESEN} as elementary facts, interpretation \lab{VERMUTUNG}):""",
    r"""\emph{Where the chain hides} (our reading; the elementary distance facts are checked, the reading of the proof is \lab{EXTERN}/\lab{VERMUTUNG}):""")
rep(r"""\item \emph{Single-box nonavoidance lemmas generalise verbatim} \lab{BEWIESEN in the sense that they are support-function computations}:""",
    r"""\item \emph{Single-box nonavoidance lemmas generalise verbatim} \lab{VERMUTUNG; they are support-function computations of the kind of Lemma~\ref{lem:support}, but their use at $n=17$ is a programme}:""")
# ---- What is proved ----
rep(r"""\item \lab{BEWIESEN}: Lemmas~\ref{lem:support}--\ref{lem:stack}, Corollaries~\ref{cor:sameangle}, \ref{cor:vshape}, Theorems~\ref{thm:chain}, \ref{thm:equality}, Proposition~\ref{prop:types}; the certificates for $s(5)$ and $s(10)$ (given the packings).""",
    r"""\item \lab{BEWIESEN}: Lemmas~\ref{lem:support}--\ref{lem:stack}, Corollaries~\ref{cor:sameangle}, \ref{cor:vshape} (numeric E1 sentence restricted to $|\beta|\le2\eta$ in version 2), Theorems~\ref{thm:chain}, \ref{thm:equality} (in the corrected form of version 2: coefficients positive, automatically so for $0<\psi<\pi/2$), Proposition~\ref{prop:types}; the certificates for $s(5)$ and $s(10)$ (given the packings).
\item \lab{EXTERN}/\lab{VERMUTUNG}: the reading of the classical proofs of $s(5)$ and $s(10)$ (Section~\ref{sec:forcing}).""")
rep(r"""\item \lab{BEWIESEN given the margins}: the local chain lemma at E1 (Theorem~\ref{thm:local}): in an explicit neighbourhood of E1 (e.g.\ centres within $0.005$, angles within $1.14^\circ$) the chain relations are forced by disjointness alone, and the chain inequality holds with explicit first-order loss terms.""",
    r"""\item \lab{BEWIESEN given the margins}: the local chain lemma at E1 (Theorem~\ref{thm:local}): in an explicit neighbourhood of E1 (e.g.\ centres within $0.005$, angles within $1.14^\circ$) the chain relations are forced by disjointness alone, and the chain inequality holds with explicit first-order loss terms. Scope: the uniform ball excludes E1's slide family (Remark~\ref{rem:localscope}); b4's polyhedral (H1)--(H4) is the right form.""")

rep(r"""the forcing half remains the hard part.""",
    r"""the forcing half remains the hard part. (Version 2: the statement of version~1 that the near-$U$ basins L3, M2 and Cantrell are not chain-tight holds only for the three-direction grammar of Definition~\ref{def:pot}; with larger direction sets M2 is level-0 tight and L3, Cantrell have level-0 slack below their margins, \lab{FLOAT}, Remark~\ref{rem:lp}. The corresponding ``evidence against'' point of the phase-1 route assessment is weakened accordingly.)""")

for old, new in R:
    s = s.replace(old, new)
open(DST, 'w').write(s)
print(f"{len(R)} replacements applied -> {DST}; sha256 {hashlib.sha256(s.encode()).hexdigest()}")
