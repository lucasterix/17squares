# Approved edit list: SC1/FF1 write-up in archive/legacy_workspace/SOLUTION.tex (lines 708-1491)

Worker: `verify-manuscript-repairs` (Team A, run 20260923-01, wave 3). I am not the author of any of the
edits or resolutions checked here.
Objects at `f505750`:
- `ff1-manuscript-audit/PROPOSED_MANUSCRIPT_EDITS.md` (M1-M15);
- `resolve/ff1-manuscript-audit-f0/RESOLUTION.md` (finding T2);
- `resolve/ff1-manuscript-audit-f1/RESOLUTION.md` and `REPLACEMENT_sec_complement.tex` (finding T3).

Target file: SOLUTION.tex, sha256 `abaf43c9…e25e17916`. It is identical in the worktree and at `f505750`.
Every line number cited below was checked against it. The manuscript was not edited.

Evidence, all written by me:
- `verify_geometry.py`: exact Fractions. 22 checks, 0 FAIL.
- `verify_constants.py`: outward-rounded rational enclosures of pi, sin and cos. 27 checks, 0 FAIL.
- My own derivations, given with each item below.

No producer, auditor or resolver code was imported or run. For information only, I read the lines of the
SC1 certificate code `exact_core.py` that assign `eps_n`.

Verdict key:
- APPROVE: apply the text as proposed.
- APPROVE-WITH-CHANGE: apply the exact text given here instead.
- REJECT: do not apply.

## Summary table

| Edit | Lines | Class | Defect real? | Verdict |
|---|---|---|---|---|
| M1 | 1443-1445 | false sentence | yes. Exact in-class configuration with SAT deficit 0.010582 < 0.0115, reconstructed independently | APPROVE (optional sentence O1 may be appended) |
| M2 | 1441-1443 | overclaim | yes. A sample of 19607 pairs is stated as universal. An exact in-class pair has area 0.000112 < 1.6e-4 | APPROVE |
| M3 | 1299-1303 | overclaim | yes. Only `f1+f2>D` is excluded | APPROVE-WITH-CHANGE (the "Hence" sentence is a non sequitur; the regime is now defined) |
| M4 | 1466-1477 | omission, wrong citation, underclaim | yes | APPROVE-WITH-CHANGE (consolidated with f1's text, thresholds kept at 8.031/8.141/8.289, two wording fixes) |
| M5 | 1481-1488 | proof gap (why row 2 is full) | yes | APPROVE-WITH-CHANGE (use f1's paragraph, which derives r = 3; replayed exactly) |
| M6 | 777-782 | omission | yes | APPROVE |
| M7 | 899-903 | citation of a proof | yes | APPROVE-WITH-CHANGE (add `L <= L0`; exact text below) |
| M8 | 939-941 | missing justification | yes | APPROVE (optional 8 deg -> 8.03 deg also approved; window 5.8e-5) |
| M9 | 1367-1378 | proof gap | yes: (i), (ii), (iii) all real | APPROVE-WITH-CHANGE (also cite the standing assumption; full text below) |
| M10 | 1351-1352 | proof gap (a = inf T) | yes, trivial | APPROVE-WITH-CHANGE (the displayed `<` must also become `<=`) |
| M11 | 1431-1435 | undefined symbol | yes | APPROVE |
| M12 | 1065, 1082-1083 | decimals rounded up | yes | APPROVE-WITH-CHANGE (add f0's delta* correction, verified) |
| M13 | 110 | cosmetic | yes (four results are listed) | APPROVE |
| M14 | 713-715 | provenance (optional) | not a defect | APPROVE (optional) |
| M15 | 912 | sign | yes (`z'(pi/4)=0`) | APPROVE |
| N1 (new) | 1336 | citation of a proof | yes, same kind as M6 | APPROVE-WITH-CHANGE (text below) |

Resolutions:
- f0 (REPAIR of T2): SOUND. I reconstructed its M1 counter-configuration and M2 area exactly, and confirmed its
  M12 addition (`0.8958548 < delta* < 0.8958549` deg) with my own enclosures.
- f1 (REPAIR of T3): SOUND WITH CHANGES.
  - I confirmed its exactness claim: (a)/(b)/(c) is equivalent to (i)-(iv).
  - I replayed its pair-witness text exactly.
  - Its `(1 deg, 7.8 deg)` instance is confirmed (window >= 6.98e-3).
  - Its `0.924 deg` bound is confirmed (margin 1.83e-5).
  - It uses 8.0317/8.1416/8.2892, which the manuscript's `cor:threetilted` does not state. These values are certified (windows >= 2.7e-7, 2.4e-6, 2.7e-6), but for consistency I use 8.031/8.141/8.289.
  - One sentence on "instances for L<L0" misdescribes `thm:threetilted`.

---

## M1: APPROVE. Line 1443 is false.

Reconstruction with my own Fractions (`verify_geometry.py`):
- Cell `(k,r)=(0,1)`, `theta1=0`, frame of square 2 `(21107271/28892729, 19730000/28892729)`, which is about 43.068 deg.
  The frame is exact: its norm is 1.
- `f1+f2-D = 0.016495 > 0`, so the pair is in the regime.
- Both centres lie in the exact regions `R_j` of `thm:samecell`. I checked each condition directly: containment;
  the band box `[ks+f/2,(k+1)s+d-f/2] x [rs+f/2,(r+1)s+d-f/2]`; and each of the 24 open rectangles `C_k' x B_i`
  (k' != 0) and `B_i x C_l` (l != 1). Every rectangle test is by exact SAT against the closed rectangle.
- SAT deficit `g = min_n (1/2 + W/2 - |n.(a1-a2)|) = 6115003153/577854580000 = 0.0105822…`.
- Moving centre 2 along the minimising normal by `g` separates the interiors. The sup-norm displacement is 0.00773.

So the infimum over the excluded class is `<= 0.01059`, whether "slack" means the SAT deficit or the sup-norm
separating displacement. That contradicts "about 0.0115".

The replacement text is accurate:
- 13336 is the number of leaves with status `OK` in `cert_k*r*.jsonl` (13336 OK + 2784 `F<=D` = 16120).
- The SC1 cross-audit record, `xaudit-family-B/REPORT.md` line 65, describes 0.01151 as the "scan of the true
  margin at all 13336 OK leaf centres", labelled COMPUTED.
- The smallest float `margin` field is 1.33e-5. The certificate calls these fields "for the eye only".

Nothing in the proof of `thm:samecell` uses 0.0115, so deleting it is sufficient.

Optional sentence O1, which may be appended after the auditor's text:
> In fact the continuum infimum is smaller: an exact configuration of the excluded class (cell $(0,1)$,
> $\theta_1=0$, $\theta_2\approx43.07^\circ$, centres in $\mathcal R_1,\mathcal R_2$) has separating-axis deficit
> $6115003153/577854580000\approx0.01058$.

## M2: APPROVE.

The source is the SC1 cross-audit record: "1536 region points admissible, 19607 pairs all overlap with positive
area (min 1.6e-4)", at random exact orientations inside 30 leaves. That is a sample.

The universal reading is false. The exact M1 pair is admissible and in the class, and its exact intersection
area (Sutherland-Hodgman clipping in Fractions) is `0.000112239 < 1.6e-4`. The validation is used in no proof.
The auditor's replacement text is correct as written.

## M3: APPROVE-WITH-CHANGE

The defect is real. `thm:samecell` and its certificate treat only `f1+f2>D`: leaves with
`f1^max+f2^max <= D` are recorded "outside the regime". Configurations with a common band and
`f1+f2 <= D` are neither proved impossible nor refuted. f0's grid found none, and that grid is heuristic.

The auditor's text says "Hence f1+f2<=D always" directly after describing the regime, which does not follow
from the preceding sentence. Use instead:

Title (keep the label): `\subsection{The branch $f_1+f_2>D$ is empty}\label{sec:samecell}`

Replace lines 1301-1303 ("Theorem~\ref{thm:twoangle} leaves two alternatives. … rows.") by:
> Theorem~\ref{thm:twoangle} leaves two alternatives. We now show that the regime $f_1+f_2>D$, which we call
> the \emph{same-cell regime}, is empty. Hence $f_1+f_2\le D$ always, and the second alternative is never needed.
> In that regime, by the proof of Theorem~\ref{thm:twoangle}, both fat intervals meet one common band and both
> centres are confined to one cell. This section does not exclude configurations whose fat intervals meet a
> common band while $f_1+f_2\le D$. The argument uses one more consequence of full columns and rows.

With this definition, the names "pinned columns in the same-cell regime" (`lem:pinnedcols`) and "the same-cell
regime is empty" (`thm:samecell`) are correct and may stay.

## M4 (with M5): APPROVE-WITH-CHANGE

**Defect.** The current lines 1466-1474:
- cite the superseded `cor:thirteen`, and do not cite `cor:threetilted`, `thm:samecell` or `cor:samecell`,
  although they use them;
- use 0.895 deg, 8 deg and `L<LB` where 1/64 rad, 8.031 deg and `L<=L0` are proved.

Every statement they make is still true:
- `1/64 rad > 0.895 deg` (checked);
- `N_{0.895 deg} = 2` forces `N = 2` with the same two squares, by M1;
- `L<LB` implies `L<L0`.

**Exactness.** Let (i) FIVE-chain, (ii) `N>=2`, (iii) the three FF1 instances, (iv) `N=2` implies `f1+f2<=D`.
The disjunction (a) `N=2` with `f1+f2<=D`, (b) `N=3` with the stated maxima, (c) `N>=4`, each together with (i),
is equivalent to (i)-(iv):
- `N<=1` violates (ii).
- `N>=4` makes (iii) and (iv) vacuous, because `N_0 >= N_{pi/360} >= N`.
- `N=3`: (iv) is vacuous, and `N_d<=3` is equivalent to `N_d=3`, which gives the refinements.
- `N=2`: (iv) gives one `w > 6311/5000`, so one tilt is `> 18.19 deg > 8.289 deg`, and (iii) holds
  (`2f(6311/5000) > D`, f decreasing).

The FF1 thresholds were replayed with my own kernel, in the form (delta, b): window lower bound:

| (delta, b) | window lower bound |
|---|---|
| (1/64 rad, 8.031 deg) | 2.41e-5 |
| (1/2 deg, 8.141 deg) | 2.24e-5 |
| (0, 8.289 deg) | 9.2e-6 |
| (1/64 rad, 8.03 deg) | 5.8e-5 |
| (1/64 rad, 8 deg) | 1.08e-3 |

**E1** (float, eye only):
- tilts: ten 0, one 36.624 deg, six 39.805 deg;
- `N=7`, so class (c);
- the cheapest actual five-chain of its inscribed boxes has pattern (0, 39.8, 39.8, 39.8, 0) and cost 4.13007.

E1 satisfies (i)-(iv) and is not excluded.

**Changes to f1's `REPLACEMENT_sec_complement.tex`:**
- Use 8.031/8.141/8.289, which `cor:threetilted` states, instead of 8.0317/8.1416/8.2892. The latter are also
  certified, and may be used only if `cor:threetilted` is updated at the same time.
- Write `(\pi/360,1/64]` instead of the mixed-unit `(\tfrac12{}^\circ,1/64]`.
- "excludes packings in class (c)" becomes "excludes some packings in class (c)".
- "Theorems twotilts and threetilted also have instances for L<L0" is inaccurate, because `thm:threetilted` has
  `L0` built in. It is reworded below.

Replace lines 1466-1477, from "Collecting …" through "… without approaching it.", by:
```latex
Collecting Theorem~\ref{thm:fivechain}, Corollaries~\ref{cor:sevenfortyfive},
\ref{cor:onesixtyfour} and~\ref{cor:threetilted}, Theorem~\ref{thm:samecell} and
Corollary~\ref{cor:samecell} gives the following for every admissible packing of seventeen
unit squares in $[0,L]^2$ with $L\le L_0$, in particular for every packing with $L<\LB$.
Write $N_\delta$ for the number of its squares of tilt greater than $\delta$, and
$N=N_{1/64}$ (tilts in radians).
\begin{enumerate}
\item[(i)] Some five of its tilts satisfy
$\sum_k1/w(\tau_{i_k})+\mu(\tau_{i_1})+\mu(\tau_{i_5})\le L$; hence some tilt exceeds
$7.45^\circ$.
\item[(ii)] $N\ge2$.
\item[(iii)] If $N\le3$, some tilt exceeds $8.031^\circ$; if $N_{\pi/360}\le3$, some tilt
exceeds $8.141^\circ$; if $N_0\le3$, some tilt exceeds $8.289^\circ$.
\item[(iv)] If $N=2$, the two squares of tilt greater than $1/64$ satisfy $f_1+f_2\le D$;
hence both are tilted by more than $2.40^\circ$ and one by more than $18.19^\circ$.
\end{enumerate}
Equivalently, relative to exactly these statements, each used with the constants of $L_0$,
the packings with $L\le L_0$ that are not excluded are those that satisfy (i) and one of
the following:
(a) $N=2$, and the two squares of tilt greater than $1/64$ satisfy $f_1+f_2\le D$;
(b) $N=3$, and the largest tilt exceeds $8.031^\circ$; it exceeds $8.141^\circ$ if moreover
no tilt lies in $(\pi/360,1/64]$, and $8.289^\circ$ if moreover the other fourteen
squares are axis-parallel;
(c) $N\ge4$.
In class (a), condition (iii) follows from $f_1+f_2\le D$; in class (c), (i) already forces
a tilt above $7.45^\circ$. Condition (ii) also follows from (i): if at most one tilt exceeded
$0.924^\circ$, then for every choice of five of the tilts at least two of the three interior
ones would be at most $0.924^\circ$, so the cost would be at least
$2+2/w(0.924^\circ)+1/\sqrt2>L_0$. The three instances of Theorem~\ref{thm:threetilted} do
not exhaust it: its hypotheses also hold, for example, for $\delta=1^\circ$ and
$b=7.8^\circ$, which excludes some packings in class (c). Theorem~\ref{thm:twotilts} also has
instances with $L<L_0$, the proof of Theorem~\ref{thm:threetilted} applies verbatim with
$L_0$ replaced by a smaller side length, and the structural conclusions of
Sections~\ref{sec:fifteen} and~\ref{sec:samecell} (token rigidity, pinned gaps) constrain
positions in class (a) beyond $f_1+f_2\le D$. None of these, and none of the
restricted-domain theorems recorded later and still pending audit, are included above.

The packing of Theorem~\ref{thm:upper} has ten axis-parallel squares, six tilted by about
$39.8^\circ$ and one by about $36.6^\circ$. It lies in class (c), and the smallest cost of
five of its tilts, $2+3/w(39.8^\circ)\approx4.130$, is far below $\LB$; so these facts
constrain the shape of a hypothetical counterexample without approaching it.
```
The sentence "Condition (ii) also follows from (i) …" is optional. It is f1's candidate TEAM-A-R02-FC1TWO:

- **Logic, re-derived here.** Suppose at most one tilt exceeds d. The three interior positions of any five then
  contain at least two tilts `<= d`. The ends cost `>= 1` each, the two small interior tilts cost `>= 1/w(d)`
  each, and the remaining interior tilt costs `>= 1/sqrt2`.
- **Arithmetic, checked with my own rigorous enclosure.** `2+2/w(0.924 deg)+1/sqrt2 >= 4.6756182 > L0`, a margin
  of 1.83e-5. Also `0.924 deg > 1/64 rad`.

The paragraph on the inscribed-box obstruction (lines 1477-1481, "Two precise obstructions … can raise
$7.45^\circ$; and") stays unchanged.

Then (M5) replace everything from "the fifteen-core mechanism of Section~\ref{sec:fifteen}" through "…which no
full row permits." (lines 1481-1488) by f1's final paragraph, verbatim:
```latex
the fifteen-core mechanism of Section~\ref{sec:fifteen}, which now confines its class to
$f_1+f_2\le D$ with both remaining squares strongly tilted, cannot decide that remaining part
by ``phase order'' alone. There is an exact pair of unit squares with disjoint interiors in
$[0,L_0]^2$, with rational centres and the frames $(21/29,\pm20/29)$, such that $A_1$ meets
only $C_1$, $A_2$ meets only $C_2$, the phase intervals satisfy $T_1<T_2$ (so they are
compatible with a common nondecreasing $\kappa$), $A_1'$ and $A_2'$ meet only $C_3$, and each
square avoids the $24$ open rectangles $C_{k'}\times B$ ($k'\ne k_j$) and $B\times C_l$
($l\ne3$). It is not the pair of remaining squares of any packing satisfying
Hypothesis~\ref{hyp:fifteen}. Indeed, $\kappa$ would take the values $1$ and $2$, so by
Theorem~\ref{thm:tokens} $\lambda$ would be constant, and it would equal $3$ because $A_1'$
meets $C_3$. Row $2$ would then be full. But the two horizontal chords at $y=59/20\in C_2$,
which is interior to both $y$-projections, sum to $511433/400000>\gamma$, and this persists
on a neighbourhood of $59/20$ that contains a generic row line.
```
Keep the final sentence, "The mechanisms that could go further must couple …".

**M5 check.** Exact replay from `phase_witness_certificate.json`, using centres and frames only:

| Property | Result |
|---|---|
| frames | `(21/29, 20/29)` and `(21/29, -20/29)`, as stated |
| containment and disjoint interiors | hold |
| bands met by `A_1`, `A_2`, `A'_1`, `A'_2` | exactly `C_1`, `C_2`, `C_3`, `C_3` |
| phase intervals | `T_1 = (d, 0.73980) < T_2 = (0.98305, s)` |
| 24 open rectangles | each square avoids them |
| `f1+f2 <= D` | holds, so the pair is outside SC1's regime |
| `y = 59/20` | in `C_2` and strictly inside both y-projections |
| horizontal chords at `y = 59/20` | sum to exactly `511433/400000 > gamma` |

Logic, re-derived:
- `T_1` and `T_2` are nonempty and open. The forced column gives `kappa = 1` at generic points of `T_1` and
  `kappa = 2` at generic points of `T_2`.
- So `kappa` is not constant. `thm:tokens` then makes `lambda` constant.
- The forced row at `A'_1 ∩ C_3` gives `lambda = 3`, so row 2 is full at every generic phase.
- Chord lengths are continuous on the open projections, so the strict excess persists at nearby generic
  row lines. That gives a total length `> 4 + gamma = L0`.

The auditor's M5 text is not wrong, but it assumes r = 3 without saying why. f1's text supplies the reason.

## M6: APPROVE

The proof (lines 797-800) constructs a chain and applies `lem:chain` in coordinate order. Within a chain the open
intervals are pairwise disjoint, so the centres are distinct and the order is strict. `thm:threetilted` (line 890
onward) uses the chain and its ends. The added clause is exactly what the proof establishes.

## M7: APPROVE-WITH-CHANGE (precision only)

Re-derivation:
- Lower bounds: `p2 >= w1/2 + (b1+b2)/2 = (w1+1/w1)/2 + b2/2 >= 1 + b_min/2`, then `p3 >= 1 + 3b_min/2` and
  `p4 >= 1 + 5b_min/2`.
- Upper bounds: `p4 <= L - (w5+b5)/2 - b4/2 <= L0 - 1 - b_min/2`, and so on.

Replace lines 900-901 ("The chain inequality applied to sub-chains gives") by:
> The inequalities in the proof of Lemma~\ref{lem:chain} give $p_1\ge w_1/2$,
> $p_{k+1}-p_k\ge\tfrac12(b_k+b_{k+1})$ and $p_5\le L-w_5/2\le L_0-w_5/2$, where $b_k,w_k$ belong to the $k$-th
> member of the chain. Combined with $\tfrac12(w+1/w)\ge1$ for the end squares and $b_k\ge b_{\min}$ for every
> member, they give

and keep the rest of the sentence ("$p_2\ge1+b_{\min}/2$, … for $k=1,2,3$.").

## M8: APPROVE

Two reasons, and both are valid:
1. A packing with all tilts `<= b <= b*` and at most three tilts in `(delta, b]` has all tilts `<= b*` and the same
   tilted set.
2. The same rationals satisfy (C1)-(C3) at b:
   - (C1) and (C2) do not depend on b;
   - `b_min <= 1/w(b*) <= 1/w(b)`;
   - `z(b) >= z(b*)`, because `z' <= 0` when `rho > 1/2`;
   - so the (C3) window only widens.

The historical certificate's bracket end is 8.03171 deg (`certificate_F1_three_tilted.out`), so "one rational
b* > 8.031°" is accurate. I also certified 8.031 and 8.0317 directly.

Optional strengthening at line 942, `[-8°,8°]` to `[-8.03°,8.03°]`: approved. The window lower bound at 8.03 deg
is 5.8e-5.

## M9: APPROVE-WITH-CHANGE

The three gaps are real:
- **(i)** The chord at `u=X` lies at abscissa `(k+1)s+d`, which is not in `C_{k+1}`. The conclusion is true
  (the closure of a set disjoint from the open set B is disjoint from B), but the stated reason is not a proof.
- **(ii)** When `X > s-d` (possible, since `X <= gamma/2 = 0.338 > s-d = 0.246`), the chords at small u lie
  beyond `C_{k+1}`.
- **(iii)** The case `t=0` is omitted.
- In addition, `X <= gamma sin t cos t` and `y <= (r+1)s+d-f/2` use this subsection's standing assumption, which
  the lemma does not cite.

I re-derived the rest of the proof:
- `y_R = Y+(r+1)s+d-c` and `x_T = X+(k+1)s+d-sigma`;
- `(r+1)s+d-1-(r+gamma) = (3-r)(1-s)`;
- combining the two inequalities gives `a1 + a2 tan t <= 0`, hence `w(d-2+2s) >= 1`;
- `d-2+2s = 7071/10000`, and `2*7071^2 < 10^8`.

Replace lines 1367-1377, from "Take the first pair" to "whence $y_R-X\tan t\ge r+1$.", by:
```latex
By the standing assumption of this subsection, $x\le(k+1)s+d-f/2$ and $y\le(r+1)s+d-f/2$, so
for the first pair $0<X,Y\le\tfrac12(w-f)=\tfrac\gamma2(w^2-1)$, where
$X=x+w/2-(k+1)s-d$ and $Y=y+w/2-(r+1)s-d$. For tilt $0$ one has $w=f=1$ and $X\le0$; so the
orientation is $\pm t$ with $t\in(0,\pi/4]$. Take orientation $+t$, $c=\cos t$,
$\sigma=\sin t$; then $X,Y\le\gamma\sigma c$. The rightmost vertex is
$R=(x+w/2,\,y-(c-\sigma)/2)$ and the top vertex $T=(x+(c-\sigma)/2,\,y+w/2)$. At horizontal
distance $u\in(0,X]$ to the left of $R$ the vertical chord is $[y_R-u\tan t,\ y_R+u\cot t]$
(both ends on the edges issuing from $R$, since $X\le\gamma\sigma c<\sigma\le c$). For
$u\in(\max(0,X-(s-d)),X)$ the abscissa $x_R-u$ lies in $C_{k+1}$ and strictly inside the
projection of $Q$, so by Lemma~\ref{lem:pinnedcols} the open interval
$(y_R-u\tan t,\,y_R+u\cot t)$, which lies in $\intr Q$, avoids $B$. These open intervals
increase with $u$ and all contain $y_R$; their union $J=(y_R-X\tan t,\,y_R+X\cot t)$ is a
connected subset of $[0,L_0]\setminus B$, so $J\subseteq[m,m+\gamma]$ for some
$m\in\{0,\dots,4\}$. From $Y>0$ and $y\le(r+1)s+d-f/2$ one has
$y_R\in((r+1)s+d-c,\ (r+1)s+d-c+\gamma\sigma c]\subseteq(r+\gamma,\,r+2)$ (using
$(r+1)s+d-1-(r+\gamma)=(3-r)(1-s)>0$ and $(r+1)s+d-(r+2)<0$). As $y_R\in J\subseteq[m,m+\gamma]$,
this forces $m=r+1$, whence $y_R-X\tan t\ge r+1$.
```
Then the next sentence becomes:
> Symmetrically, using the row statement of Corollary~\ref{cor:pin} in place of Lemma~\ref{lem:pinnedcols},
> $x_T-Y\cot t\ge k+1$.

The rest is unchanged.

This text contains all three of the auditor's fixes and f0's citation of the standing assumption.

## M10: APPROVE-WITH-CHANGE

The case `a = inf T` is covered by neither branch: the first branch needs `a > inf T` to find a generic
`a' in T` with `a' < a`.

Changing only `a<inf T` to `a<=inf T` would leave the displayed strict bound false at `a = inf T` when
`k - k' = 1`. So replace lines 1351-1352, "a generic $a<\inf T$ has $a+k's<\min_i(x_i-f_i/2)-s$", by:
> a generic $a\le\inf T$ has $a+k's\le\inf T+ks-s=\min_i(x_i-f_i/2)-s$

This is valid for the following reasons:
- If `inf T > d`, then `inf(A1 ∪ A2) = inf T + ks`.
- The next inequality, `x_i-w_i/2 >= min_i(x_i-f_i/2) - gamma/2 > min_i(...) - s`, is strict, so the probe
  column is still strictly left of both squares.

## M11: APPROVE

Re-derivation:
- `|n(theta_o) - n(theta_o^c)|_2 = 2|sin((theta_o - theta_o^c)/2)| <= eps_o`, so
  `eps n.(a1-a2) <= eps n^c.(a1-a2) + eps_o D_g`.
- `W` is sqrt2-Lipschitz and `sqrt2/2 < 3/4`, which justifies the `3/4(eps1+eps2)` term.
- The code uses the owner's `eps` (information only).

Optional: rename the sign `\varepsilon` (for example to `\varsigma`), because it clashes with `\varepsilon_j`.

## M12: APPROVE-WITH-CHANGE

Checks with my own enclosures:
- `1/64 rad` lies in `(0.8952465, 0.8952466)` deg, with value 0.89524655. So "= 0.89525°" rounds up.
- `c0 = (2L0-4-sqrt2)/4` lies in `(0.9842466094, 0.9842466095)`.
- `L0/5 < c0`, so `c0` is the binding hypothesis.
- `ell(0.8958548°) > c0 > ell(0.8958549°)`, so `0.8958548 < delta* < 0.8958549` deg. Line 1082's "i.e.
  δ < 0.8958548°" is therefore slightly stronger than what is forced, because it rounds the upper bound down.
- `ell(0.896°) < c0` is certified, so the ceiling sentence stays.

Text:
- line 1065: "$1/64$ radian $=0.89525^\circ$" becomes "$1/64$ radian $\approx0.8952466^\circ$";
- lines 1082-1083: "hypothesis forces $\ell(\delta)>0.98424661\ldots$, i.e.\ $\delta<0.8958548^\circ$, so the"
  becomes
  > hypothesis forces $\ell(\delta)>c_0:=(2L_0-4-\sqrt2)/4=0.9842466094\ldots$, i.e.\ $\delta<\delta^*$, where
  > $\ell(\delta^*)=c_0$ and $0.8958548^\circ<\delta^*<0.8958549^\circ$, so the

## M13: APPROVE

Line 110, "three ways" becomes "four ways". Four results follow: fivechain/7.45, onesixtyfour, samecell,
threetilted.

Optional: 8° becomes 8.03° at lines 48 and 117. Both are safe.

## M14: APPROVE (optional)

This is a provenance note, not a mathematical defect.

## M15: APPROVE

`z'(t) = (cos t - sin t)(1/2 - rho w(t))`. The first factor is `>= 0` (zero only at pi/4). The second is `< 0`,
because `rho > 1/2` and `w >= 1`. So `z' <= 0`, which is all the monotonicity needs. `rho` is 0.7367, 0.7101
and 0.6756 in the three instances.

## N1 (new, found in this check): APPROVE-WITH-CHANGE

Line 1336, "by that theorem $A_1,A_2$ meet one common band $C_k$", cites the statement of `thm:twoangle`.
The statement gives only the disjunction. The facts used here come from its proof, as in M6.

Replace "by that theorem" with:
> by the proof of that theorem (steps \emph{One band}, \emph{Distinct columns} and \emph{Centre box})

## Not changed, noted

These are safe underclaims (1/64 rad > 0.895 deg; 8 deg < 8.031 deg), and need no edit:
- abstract lines 45-50 (8°, 18°);
- line 667 (0.895°);
- line 1829 (0.895°).

I found no further defect in lines 708-1491. I re-read in particular:
- the four-line cover and the counting in `thm:threetilted`;
- `lem:gaps`, `cor:pin`, `thm:samecell` and the certificate paragraph (apart from M11);
- `cor:samecell`: `w(2.40°) < 1041/1000` and `w(18.19°) < 6311/5000`, both checked.
