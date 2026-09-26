"""Apply the LaTeX changes for the non-tight small-angle extension (only if treeNT_C/D closed and verified)."""
import sys
MODE = sys.argv[1] if len(sys.argv) > 1 else "FULL"
s = open('pocket_theorem.tex').read()
old = r"""$S_{15}=[0,1]\times[y_{15}-\frac12,y_{15}+\frac12]$, $S_{10}=[x_{10}-\frac12,x_{10}+\frac12]\times[L-1,L]$."""
new = r"""$S_{15}=[0,1]\times[y_{15}-\frac12,y_{15}+\frac12]$ with $y_{15}\ge\frac52$ ($S_{15}$ above $S_6$; used only in
Remark~\ref{rem:yqgen}), $S_{10}=[x_{10}-\frac12,x_{10}+\frac12]\times[L-1,L]$."""
assert old in s; s = s.replace(old, new, 1)
old = r"""\begin{lemma}[relaxed pocket; BEWIESEN]\label{lem:relax}"""
new = r"""\begin{remark}[general $Y_q$, used for non-tight chains at small angles]\label{rem:yqgen}
Let $\mathrm{off}_Q=\uu\cdot(1,Y_q-1)-u_3$. If $\mathrm{off}_Q+\frac12>0$ let
$m_Q=V_1(S_3(P_3))+\min(1,\mathrm{off}_Q+\frac12)\,\uu$ and $Y_q^{gen}=\max(3,1+y(m_Q))$; otherwise $Y_q^{gen}=3$.
Then $y_{15}+\frac12\ge Y_q^{gen}$, with no validity condition: $m_Q$ is a point of $S_3(P_3)$ with
$x(m_Q)\le1$, so $m_Q+\delta\vv\in S_3$ lies in the column ($x\ge0$ by $S_3\subset Q_L$) and (P15) applies;
the bound $3$ is $S_{15}$ above $S_6$. (If $S_3$ leaves the column, $S_{15}$ may drop onto $S_6$.)
\end{remark}
\begin{lemma}[relaxed pocket; BEWIESEN]\label{lem:relax}"""
assert old in s; s = s.replace(old, new, 1)
old = r"""\begin{theorem}[E1's type without chain-tightness; computer-assisted]\label{thm:nontight}
Let a configuration satisfy (F),(B),(C$'$),(S),(P) with block angle $\theta\ge0.65$ rad ($37.24^\circ$).
Then $L\ge U$, with equality only for the E1 family.
\end{theorem}"""
new = r"""\begin{theorem}[E1's type without chain-tightness; computer-assisted]\label{thm:nontight}
Let a configuration satisfy (F),(B),(C$'$),(S),(P), block angle $\theta\in(0,\frac\pi2)$ arbitrary""" + (
"" if MODE == "FULL" else r""" with $\theta\notin(0.45,0.65)$ rad""") + r""".
Then $L\ge U$, with equality only for the E1 family.
\end{theorem}"""
assert old in s; s = s.replace(old, new, 1)
old = r"""\begin{proof}[Proof (modulo the certified computations listed below)]
Suppose $L\le U$. Then $f(\theta)\le U$, so $\theta\le\theta_0$, and the chain slacks satisfy"""
new = r"""\begin{proof}[Proof (modulo the certified computations listed below)]
Suppose $L\le U$. Then $f(\theta)\le U$, so $\theta\in[0.24292,\theta_0]$ (unimodality of $f$).
\emph{Case $\theta<0.65$.} The tree \texttt{treeNT\_C.json} ($[0.24,0.45]$, 1\,363\,363 nodes, chain slacks as
intervals)""" + ("" if MODE != "FULL" else r""" and the trees \texttt{treeNT\_D7a.json}, \texttt{treeNT\_D7b.json} ($[0.45,0.55]$, $[0.55,0.65]$;
the chain slacks $\sigma_i=\tau_i\Sigma(\theta)$ are extra tree dimensions $\tau\in[0,1]^3$, certificate \textbf{S}:
$\tau_1+\tau_2+\tau_3>1$)""") + r""", run with \texttt{YQGEN=1 EXT=1 NONTIGHT=1} (general $Y_q$ of Remark~\ref{rem:yqgen},
clamped $X_r$ of Remark~\ref{rem:clamp}, unimodal $f$, $L=U$; validity
$\mathrm{off}_R\le\frac12$ checked by \texttt{YQGEN=1 EXT=1 NONTIGHT=1 TH\_LO=0.24 TH\_HI=0.65 validity\_lemma.py}),
contain no relaxed-feasible pose; by Lemma~\ref{lem:monoL} this contradicts $L\le U$.
\emph{Case $\theta\ge0.65$.} The chain slacks satisfy"""
assert old in s; s = s.replace(old, new, 1)
old = r"""The validity conditions fail below $\approx37.1^\circ$ in the non-tight setting (large admissible slack),
which is why the range is smaller than in Theorem~\ref{thm:main}."""
new = (r"""(With the face-point formulas the validity conditions fail below $\approx37.1^\circ$ in the non-tight
setting --- the admissible slack can move $S_3$ out of the left column --- which is why the range
$\theta<0.65$ uses the general bounds of Remarks~\ref{rem:clamp},~\ref{rem:yqgen}.)""" + ("" if MODE == "FULL" else r"""
\textbf{Open window.} For $\theta\in(0.45,0.65)$ rad ($25.8^\circ$--$37.2^\circ$) the interval tree with the chain slacks as
non-split intervals did not close within $6\cdot10^6$ nodes (the slack intervals make the obstacles
``fuzzy''); FLOAT optimisation over pose and explicit slacks gives max-slack $\le-0.057$ there
(\texttt{runs}: \texttt{treeNT\_D.log}); VERMUTUNG: the window closes with the slacks as tree dimensions."""))
assert old in s; s = s.replace(old, new, 1)
old = r"""$\theta_0=50.1950410202^\circ$; without chain-tightness (only the chain order) the same holds for
$\theta\ge37.24^\circ$: $L\ge U$ (Theorem~\ref{thm:nontight})."""
new = r"""$\theta_0=50.1950410202^\circ$; and even without chain-tightness (only the chain order) $L\ge U$
holds for every block angle""" + ("" if MODE == "FULL" else r""" outside the window $(0.45,0.65)$ rad""") + r""" (Theorem~\ref{thm:nontight})."""
assert old in s; s = s.replace(old, new, 1)
old = r"""Non-tight: only $\theta\ge37.24^\circ$
(Theorem~\ref{thm:nontight}); below $\approx37.1^\circ$ the admissible chain slack can move $S_3$ out of the
left column, so that $S_{15}$ may drop onto $S_6$ and the pocket becomes genuinely larger --- a different
separation type, OFFEN."""
new = (r"""Non-tight: all $\theta$ as well""" if MODE == "FULL" else r"""Non-tight: all $\theta$ except the window $(0.45,0.65)$ rad (VERMUTUNG there)""") + r"""
(Theorem~\ref{thm:nontight}; below $0.65$ rad with the general bounds, which allow $S_3$ to leave the left
column and $S_{15}$ to drop onto $S_6$)."""
assert old in s; s = s.replace(old, new, 1)
s = s.replace(r"""non-tight trees \texttt{runs/treeNT\_A.json},
\texttt{runs/treeNT\_B.json};""", r"""non-tight trees \texttt{runs/treeNT\_A.json},
\texttt{runs/treeNT\_B.json}, \texttt{runs/treeNT\_C.json}""" + (r""", \texttt{runs/treeNT\_D7a.json}, \texttt{runs/treeNT\_D7b.json}""" if MODE == "FULL" else "") + r""";""")
open('pocket_theorem.tex', 'w').write(s)
print("applied")
