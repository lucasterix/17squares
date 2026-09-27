"""Generate tex/le4_atlas_exact.tex (English) from runs/level_table.json, runs/polish_0_235.json, runs/member_iv.json,
runs/nc.json."""
import json
ME = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/E/le4-atlas-exact'
rows = json.load(open(ME + '/runs/level_table.json'))
po = json.load(open(ME + '/runs/polish_0_235.json'))['records']
iv = json.load(open(ME + '/runs/member_iv.json'))
nc = json.load(open(ME + '/runs/nc.json'))
nconv = sum(r['converged'] for r in po)
nm = json.load(open(ME + '/runs/near_miss_summary.json'))['counts']
fi = json.load(open(ME + '/runs/feas_iv.json'))
feas = 'stored variants %d/%d, polished %d/%d, squeezed controls rejected %d/%d' % (fi['rep_ok'], fi['n'], fi['pol_ok'], fi['n_converged'], fi['squeezed_rejected'], fi['n'])
kp = json.load(open(ME + '/runs/krawczyk.json'))
try:
    ki = json.load(open(ME + '/runs/krawczyk_iv.json'))
    kr = 'primary arb %d/%d; independent mpmath.iv checker %d/%d, its own active-set detection agreeing %d/%d, %d/%d controls rejected' % (
        kp['n_ok'], kp['n_conv'], ki['n_ok'], ki['n_claims'], ki['active_set_agree'], ki['n_claims'], ki['nc_rejected'], ki['nc'])
except Exception:
    kr = 'primary arb %d/%d' % (kp['n_ok'], kp['n_conv'])


def esc(s):
    return s.replace('_', r'\_').replace('%', r'\%').replace('&', r'\&').replace('<=', r'$\le$').replace('>=', r'$\ge$')


tab = []
for r in rows:
    th = r['theorems_all_variants'] + ['%s (%d/%d)' % (k, v, r['nvar']) for k, v in r['theorems_some_variants'].items()]
    th = [t for t in th if not t.startswith('SEMI-E1 ext') and not t.startswith('LOCAL-E1')] if r['level'] != '4.675530' else th
    best = None
    for k in r['theorems_all_variants']:
        d = r['detail'][k]
        if 'T1_min' in d and (best is None or d['r_cert_min'] > best[1]['r_cert_min']):
            best = (k, d)
    sl = ''
    if best:
        d = best[1]
        sl = '%.3f / %.3f / %.3f / %.4f' % (d['T1_min'], d['T2_min'], d['T3_min'], d['cell_min'])
    st = r['status'].replace('VERIFIZIERT-EXAKT', 'V-E').replace('PARTIAL', 'part.')
    tab.append('%s & %s & %d & %s & %s & %s & %s \\\\' % (
        r['level'], esc(r['name'] if r['name'] != r['level'] else ''), r['nvar'], st,
        esc('; '.join(th)) if th else '--', sl if sl else '--', ('%.1e' % r['r_level']) if r['r_level'] else '--'))
none = [r['level'] for r in rows if r['status'] == 'none']
tex = r"""\documentclass[10pt]{article}
\usepackage[margin=1.6cm,landscape]{geometry}
\usepackage{amsmath,amssymb,amsthm,longtable,booktabs}
\newtheorem{lemma}{Lemma}\newtheorem{definition}{Definition}
\title{le4-atlas-exact: exact basin membership of the $U+0.02$ atlas}
\author{17squares-solo, wave E (item h4)}\date{27 September 2026}
\begin{document}\maketitle
\noindent\textbf{Conventions.} Closed unit squares $Q(z,\phi)$, pairwise disjoint interiors, boundary contact allowed, in
$[0,L]^2$; the dihedral group $D_4$ of $[0,L]^2$ acts on whole packings only; signed angles are real representatives in the
one fixed frame of each theorem (no per-square folding). $U=4.675530093604550951634\ldots$.
The certified open types used (all EXTERN, status there: BEWIESEN modulo VERIFIZIERT-EXAKT):
S4.2 Burns type $\mathcal T_B(W)$ (Def.~def:type of burns\_s42.tex; $I_b=[45,58]$ and $[10,80]$, $w=0.1^\circ$);
the h-word = S4.2 pocket type (links L1, L6--L11; Burns hub $\phi_4\in[10,50.5]$ at $w=0.1^\circ$ and $0.15^\circ$,
$[57,80]$ at $0.1^\circ$; = g4a M2-frame hub $[39.5,80]$, $[10,33]$);
g4b arch type $\mathcal T_A$ (Thm A $[35,39]^2$, A-ext $[35,39]\times[40.5,41.25]$, A-far/A-far-bis listed one-degree cells);
g4b L3 pocket type (Thm B, B-bis, B-far/B-far-bis cells); S1.6 $\mathcal T_{E1}(W^*)$ (16 non-rattler squares, 19 cells,
$W^*$ from the certified cells); LOCAL-E1 / SEMI-E1 (chart distance $\delta\le 1/100$, $3/100$, $17/500$).

\begin{definition}[chart box]
For a word embedding (D4 element $g$, labelling of the word's squares) of stored basin data $x^0=(x^0_q,y^0_q,\theta^0_q)$ and
$r\ge0$, $B(x^0,r)$ is the set of configurations of the word's squares with $|x_q-x_q^0|,|y_q-y_q^0|\le r$ (length) and
$|\theta_q-\theta_q^0|\le r$ (radians) for every word square $q$.
\end{definition}
\begin{lemma}[membership transfer]\label{lem:tr} If every configuration in $B(x^0,r)$ satisfies (T1)--(T4) of a certified type
$\mathcal T(W)$ with the representatives $\phi_q=\theta_q+k_q\pi/2$ ($k_q$ fixed), then every packing (any number of squares, any
$L$) whose word squares lie in $B(x^0,r)$ belongs to $\mathcal T(W)$, and the type theorem applies to it.
\end{lemma}
\begin{proof} (T1)--(T4) only involve the word squares; the representatives are exhibited explicitly.\end{proof}
\begin{lemma}[octagon criterion {[B4, Lemma 3.1], [S4.2, Lemma oct]}]\label{lem:oct}
$\mathrm{int}\,Q(z_A,\alpha)\cap\mathrm{int}\,Q(z_B,\beta)=\emptyset$ iff $\max_k|n_k\cdot(z_B-z_A)|\ge\rho=\frac12(1+|\cos(\alpha-\beta)|+|\sin(\alpha-\beta)|)$,
$n_k$ the four axes of the two squares.\end{lemma}
\begin{lemma}[scaled polish]\label{lem:sc} If the centres of a configuration are multiplied by $s>1$ (angles kept) and the
resulting squares lie in $[0,sL]^2$ with every close pair satisfying the strict octagon inequality, the result is a packing in
$[0,sL]^2$. (Direct from Lemma~\ref{lem:oct}; the computation checks the scaled configuration itself.)\end{lemma}
\begin{lemma}[chart radius]\label{lem:ch} Let $\delta_{g,\pi}(P)\le d$ for one pair $(g,\pi)$. Every $P'$ whose core squares lie within
chart distance $\varepsilon$ of those of $P$ (same $g,\pi$, sup norm, angles modulo $\pi/2$) has $\delta(P')\le d+\varepsilon$.\end{lemma}
\begin{proof} Triangle inequality for $|\cdot|_\infty$ and for the distance modulo $\pi/2$; $\delta$ is a minimum over $(g,\pi)$.\end{proof}

\noindent\textbf{Computation} (all files in the strand directory; SHA-256 in MANIFEST.json).
(1) \emph{Interval polish}: active contact systems of all 235 stored variants; simplified Newton with 60-digit residuals:
""" + str(nconv) + r"""/235 converge to residual $<10^{-45}$ (E1: $L=U$ to 40 digits); VERIFIZIERT-EXAKT (python-flint arb, 256 bit):
every polished configuration scaled by $1+10^{-30}$ and every stored float representative scaled by $1+10^{-9}$ is a packing
(Lemma~\ref{lem:sc}); negative control: all 235 representatives squeezed by $1-10^{-6}$ are rejected.
Interval Newton: for each converged polish, $r$ linearly independent active contact equations ($r$ = rank, 29--52) with the
other $52-r$ coordinates pinned at the polished rationals pass the Krawczyk test on the box of radius $10^{-40}$
(""" + kr + r"""): a unique exact configuration with these contacts exactly active lies within $10^{-40}$ of each polished
point; the dependent contact equations are at most $5\cdot10^{-40}$ in absolute value on that box (their exact vanishing is
\textsc{float}).
(2) \emph{Embedding search} (FLOAT, all 8 $D_4$ images, all five types). (3) \emph{Primary} (arb): (T1)--(T4) on
$B(x^0,r_0)$, $r_0=\max(10^{-9},1.01\,|x_{pol}-x_{rep}|)$ (contains the polished point, the stored representative and the exactly
feasible scaled packing) and on $B(x^0,r_{cert})$ (bisection, floored). (4) \emph{Independent checker} (mpmath.iv; link tables
parsed from the certified source files; own $D_4$, representatives and cell formula; the h-word additionally in g4a's M2 frame
with links K1--K7; S1.6 windows from the certified cell list): """ + '%d/%d' % (iv['n_ok'], iv['n_claims']) + r""" claims verified.
(5) Chart distance to $E_1$ (exact $E_1$ in $K=\mathbb Q[t]/(P_t)$), upper bound by an injective labelling, lower bound
$\min_g\max_i\min_j$; both codes agree. (6) """ + str(nc['n']) + r""" negative controls, all rejected as required.

\begin{longtable}{p{1.4cm}p{1.6cm}p{0.5cm}p{1.6cm}p{8.8cm}p{3.6cm}p{1.3cm}}\toprule
level & name & var & status & certified theorems containing the basin (all variants unless $k/n$) & slack T1/T2/T3 [deg] / cell & $r_{cert}$\\\midrule
""" + '\n'.join(tab) + r"""
\bottomrule\end{longtable}
\noindent Slack columns: best theorem by $r_{cert}$; T1 = distance of the hub/tilt coordinates to the boundary of the certified
domain, T2/T3 = window minus relative angle / frame tilt, cell = smallest cell margin (length). $r_{cert}$ = chart radius
(rad and length units) of the ball around every stored variant that lies in a certified type (minimum over variants).
Levels in no certified type (""" + str(len(none)) + r"""): """ + ', '.join(none) + r""".

\noindent\textbf{Near misses} (\textsc{float}; runs/near\_miss\_summary.txt, runs/degen\_axes.json). Of the 42 uncovered
variants (one per uncovered level plus the second variant of X000), """ + str(nm['DEGEN']) + r""" contain the word of an existing
certified type (h-word, S4.2 word or arch) with the hub/tilt domain and all angle windows satisfied, but with one or more forcing
cells degenerate: at the 60-digit polished data the margin is $0$ to $10^{-58}$ (mostly a transverse axis with
$|m\cdot\Delta|=\rho$, i.e.\ a corner contact across the link). These basins lie on the boundary of the open types; covering
them needs a disjunctive (boundary-branch) extension of the link-forcing lemma. """ + str(nm.get('WINDOW', 0)) + r""" variants
violate an angle window (4.683014: kinked block, relative angle $0.97^\circ$; 4.694819) and """ + str(nm.get('CELL', 0)) + r"""
violate an arch cell by $0.006$--$0.035$.
Independent feasibility checker (explicit vertices, separating-axis projections, mpmath.iv): """ + feas + r""".
\end{document}
"""
open(ME + '/tex/le4_atlas_exact.tex', 'w').write(tex)
print('written', len(tab), 'rows')
