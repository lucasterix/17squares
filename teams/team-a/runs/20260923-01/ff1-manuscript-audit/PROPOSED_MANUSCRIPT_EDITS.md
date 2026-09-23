# Proposed edits to archive/legacy_workspace/SOLUTION.tex (sections 708-1491)

Worker: ff1-manuscript-audit (Team A, run 20260923-01, wave 2). Input: commit `8a8f82d`.
File hash audited: `abaf43c9…17916` (sha256 of SOLUTION.tex; unchanged since `8a8f82d`).
The manuscript was not edited. `archive/` is read-only for workers, so these are proposals
for master. Line numbers refer to that file. Each item gives its class: OVERCLAIM, OMISSION,
UNDERCLAIM (safe, but weaker than what is proved), PRECISION (a proof-text gap that the
audited source closes), or COSMETIC.

Priority: M1-M3 are load-bearing wording fixes, because they contradict STATUS Correction 5.
M4-M5 are about the stated complement (Task 3). The rest are precision or cosmetic fixes.

---

## M1: OVERCLAIM (Correction 5; master check U1 was not incorporated). Lines 1443-1445

Current:
> The true separation slack of the excluded class is about $0.0115$ in the supremum norm;
> the smallest per-leaf margins ($1.3\cdot10^{-5}$) are artefacts of the box enclosures,
> not of the geometry.

Why: 0.0115 is the smallest *directional SAT gap at the centres of the 13336 OK leaves*.
It is a floating-point scan, labelled COMPUTED by the SC1 cross-auditor. It is not a
uniform continuum bound and not a sup-norm quantity. The sentence also asserts, without
proof, that the 1.3e-5 margins are artefacts.

Replace with:
> At the centres of the $13336$ excluded leaves, the smallest directional separating-axis
> gap found by a floating-point scan was about $0.0115$. This is a sampled observation,
> not a uniform bound over the continuum. The exact certificate proves strict positivity
> separately on every leaf; its smallest recorded per-leaf margin is about
> $1.3\cdot10^{-5}$. Neither number is used to enlarge the excluded domain.

## M2: OVERCLAIM (sampling stated as universal). Lines 1441-1443

Current: "... where every pair of admissible centres gave squares of intersection area at
least $1.6\cdot10^{-4}$."

Replace with:
> ... where all $19607$ sampled pairs of admissible centres gave squares whose
> intersection has positive area (smallest sampled area about $1.6\cdot10^{-4}$). This
> sampling validates the modelling. It is not part of the proof.

## M3: OVERCLAIM (Correction 5: SC1 excludes $F>D$, not every same-column pair). Lines 1299-1303

Current title: `\subsection{The same-cell alternative never occurs}`. Current text:
> ... We now show that the second one---both fat intervals in one band, centres confined
> to one cell---is never realised, so that in fact $f_1+f_2\le D$ always.

Why: what is proved (Theorem `thm:samecell`) is that $f_1+f_2>D$ is impossible. The second
alternative of Theorem `thm:twoangle` can hold together with $f_1+f_2\le D$. Configurations
whose two fat intervals meet one common band with $f_1+f_2\le D$ are **not** excluded. As
written, the text says that every same-band configuration is excluded, which is false.

Replace the title with `\subsection{The branch $f_1+f_2>D$ is empty}` and keep the label.
Replace the sentence with:
> We now show that the regime $f_1+f_2>D$ is empty. In that regime, by the proof of
> Theorem~\ref{thm:twoangle}, both fat intervals meet one band and both centres are
> confined to one cell. Hence $f_1+f_2\le D$ always. This does not exclude configurations
> whose two fat intervals meet a common band while $f_1+f_2\le D$.

Keep the theorem name "the same-cell regime is empty" only if "same-cell regime" is
defined as $f_1+f_2>D$ (as lines 1334-1337 do).

## M4: sec:complement. Wrong citations, and looser than proved (UNDERCLAIM/OMISSION). Lines 1466-1474

Why:
- (a) The paragraph cites the superseded Corollary `cor:thirteen`. It does not cite
  `cor:threetilted`, `thm:samecell` or `cor:samecell`, although it states their
  content. The structural check confirms that `cor:threetilted` is referenced nowhere
  in the file.
- (b) It omits SC1's actual surviving condition $f_1+f_2\le D$ and states only the
  corollary's tilt bounds.
- (c) It uses "$0.895^\circ$" in place of $1/64$ radian, both in the SC1 hypothesis (a
  stronger hypothesis, so a weaker statement) and in the FF1 conclusion.
- (d) It uses $8^\circ$, where FF1 is certified to $8.031^\circ$ (and to $8.141^\circ$ /
  $8.289^\circ$ for $\delta=\tfrac12^\circ$ / $0$).
- (e) It uses $L<\LB$ where $L\le L_0$ is proved.

Replace lines 1466-1474, up to "...by more than $18.19^\circ$.", with:
> Collecting Theorem~\ref{thm:fivechain}, Corollaries~\ref{cor:sevenfortyfive},
> \ref{cor:onesixtyfour} and~\ref{cor:threetilted}, Theorem~\ref{thm:samecell} and
> Corollary~\ref{cor:samecell} gives the following for any admissible packing of
> seventeen unit squares in $[0,L]^2$ with $L\le L_0$, in particular with $L<\LB$.
> Some five of its tilts satisfy
> $\sum_k1/w(\tau_{i_k})+\mu(\tau_{i_1})+\mu(\tau_{i_5})\le L$, so some tilt exceeds
> $7.45^\circ$. At least two squares are tilted by more than $1/64$ radian. If at most
> three squares are tilted by more than $1/64$ radian, some tilt exceeds $8.031^\circ$.
> Likewise, if at most three are tilted by more than $\tfrac12^\circ$, some tilt exceeds
> $8.141^\circ$; if at most three are not axis-parallel, some tilt exceeds $8.289^\circ$.
> If exactly two squares are tilted by more than $1/64$ radian, then those two satisfy
> $f_1+f_2\le D$, so both are tilted by more than $2.40^\circ$ and one by more than
> $18.19^\circ$.
>
> Equivalently, among packings with $L\le L_0$ these statements leave open exactly the
> following, each subject to the five-chain inequality:
> (a) exactly two tilts above $1/64$ radian, with $f_1+f_2\le D$;
> (b) exactly three tilts above $1/64$ radian, with largest tilt above $8.031^\circ$
> (and above $8.141^\circ$ or $8.289^\circ$ under the two refinements above);
> (c) four or more tilts above $1/64$ radian, with largest tilt above $7.45^\circ$.
> Restricted-domain theorems that were recorded later and are still pending audit are
> not included.

Also replace the next sentence ("The packing of Theorem~\ref{thm:upper} has ten axis-parallel
squares and seven tilted by $36.6^\circ$ and $39.8^\circ$, and satisfies all of these ...")
with:
> The packing of Theorem~\ref{thm:upper} has ten axis-parallel squares, six tilted by
> about $39.8^\circ$ and one by about $36.6^\circ$. It lies in class (c) and satisfies
> all of these conditions.

(E1 replay: 10 zero tilts, 36.624 deg once, 39.805 deg six times; float, eye only.)

## M5: sec:complement, pair witness (PRECISION). Lines 1483-1488

Current: "... and which satisfies every necessary condition on a single remaining square known
to us; it is not a packing witness, since its two horizontal chords at $y=59/20$ sum to
$511433/400000>\gamma$, which no full row permits."

Why: "every necessary condition known to us" is vague, and it is not what the certificate
checks. The line $y=59/20$ lies in $C_2$, and it is a full row only because the witness's
missing row is $r=3$. This reviewer's exact replay confirms: sum $=511433/400000>\gamma$,
$y\in C_2$, the squares are contained and have disjoint interiors.

Replace with:
> ... each square of which satisfies containment, the one-band conditions and the
> pinned-gap conditions of Corollary~\ref{cor:pin} for the missing row $r=3$. It is not a
> packing witness: row $2$ is full, and the two squares' horizontal chords at
> $y=59/20\in C_2$ sum to $511433/400000>\gamma$, which no full row permits.

## M6: Theorem `thm:fivechain`: statement omits a conclusion that later proofs use (OMISSION). Lines 777-782

Why: the proof of Theorem `thm:threetilted` (line 890-892) uses that the five squares form an
$x$- or $y$-chain, and it uses their order for the pinning. The statement of `thm:fivechain`
only asserts cost $\le L$. The chain property is in its proof (lines 795-800), so the
mathematics is fine, but the citation relies on the proof.

Replace "Then there are five distinct indices $i_1,\dots,i_5$ with" by:
> Then there are five distinct indices $i_1,\dots,i_5$ such that $Q_{i_1},\dots,Q_{i_5}$
> form an $x$-chain or a $y$-chain, listed in the order of the corresponding coordinate,
> and

## M7: Theorem `thm:threetilted`, pinning step (PRECISION). Lines 899-903

Current: "The chain inequality applied to sub-chains gives $p_2\ge1+b_{\min}/2$, ..."

Why: Lemma `lem:chain` bounds $L$. It does not bound positions. The position bounds come
from the inequalities inside its proof.

Replace with:
> The inequalities in the proof of Lemma~\ref{lem:chain} give the following:
> $p_1\ge w_1/2$, $p_{k+1}-p_k\ge\tfrac12(b_k+b_{k+1})$ and $p_5\le L-w_5/2$. Combined
> with $\tfrac12(w+1/w)\ge1$ for the end squares and box sides $\ge b_{\min}$, they give
> $p_2\ge1+b_{\min}/2$, ...

## M8: Corollary `cor:threetilted`, "for every $b$ up to $8.031^\circ$" (PRECISION). Lines 939-941

Why: bisection certifies one rational $b^*\approx8.031708^\circ$. Every smaller $b$ follows
because a packing with all tilts $\le b\le b^*$ also has all tilts $\le b^*$, and the set of
tilted squares is the same. The (C1)-(C3) conditions are also monotone in $b$ (see
REPORT.md, Task 1), but the text gives neither reason.

Append after "for every $b$ up to $8.031^\circ$":
> (the certificate is checked at one rational $b^*>8.031^\circ$; for $b\le b^*$ every
> packing covered by the theorem at $b$ is also covered at $b^*$, and the same rationals
> $\sigma$, $b_{\min}$ satisfy (C1)--(C3) at $b$, because $b_{\min}\le1/w(b^*)\le1/w(b)$
> and $z(b)\ge z(b^*)$)

Optionally, strengthen the final sentence of the corollary from $[-8^\circ,8^\circ]$ to
$[-8.03^\circ,8.03^\circ]$. The window at $8.03^\circ$ exactly has width $5.8\cdot10^{-5}$
in this reviewer's own replay.

## M9: Lemma `lem:corner`, proof (PRECISION; the source SAME_CELL.tex has the careful version). Lines 1367-1378

- Line 1373: "the chord at $u=X$ contains all the others, so it lies in one window". The
  chord at $u=X$ sits at abscissa $(k+1)s+d$, which is not in the open band $C_{k+1}$. So
  Lemma `lem:pinnedcols` does not apply to it directly, and "contains all the others" does
  not by itself give avoidance of $B$. Replace with:
  > the chords at abscissae $x_R-u\in C_{k+1}$ all contain $y_R$, they increase with $u$,
  > and their relative interiors avoid $B$. Their union is the open interval
  > $(y_R-X\tan t,\,y_R+X\cot t)$; if $X>s-d$, only the chords with $u>X-(s-d)$ lie in
  > $C_{k+1}$, and their union is the same interval. So this interval avoids $B$ and lies
  > in one window $[m,m+\gamma]$.
- Line 1377: "(chords at small $u$ contain it)". When $X>s-d$, the chords at small $u$ lie
  beyond $C_{k+1}$ and are unconstrained. Replace with "(every chord in $C_{k+1}$
  contains it)".
- Line 1367: the case $t=0$ is not treated. Add:
  > (for $t=0$, $X\le\tfrac12(w-f)=0$, so the pair of inequalities cannot hold)

## M10: Lemma `lem:pinnedcols` (PRECISION, trivial). Line 1351

"a generic $a<\inf T$" -> "a generic $a\le\inf T$". The displayed bound holds with
$\le$. As written, the phase $a=\inf T$ is covered by neither case, although the final
density step is unaffected.

## M11: certificate paragraph: undefined symbol (PRECISION). Line 1431-1435

$\varepsilon_n$ is not defined. Add:
> where $\varepsilon_n=\varepsilon_o$ is the angle-error bound of the box of the square
> $Q_o$ that owns the normal $n$, so that $|n-n^c|_2\le\varepsilon_n$

## M12: rounding of decimals (Correction 8). Lines 1065, 1082

- Line 1065: "$1/64$ radian $=0.89525^\circ$". The true value is $0.8952465\ldots^\circ$, so
  $0.89525$ is a round-up, printed as an equality inside a theorem statement. Replace with
  "$1/64$ radian $\approx0.8952466^\circ$".
- Line 1082: "$\ell(\delta)>0.98424661\ldots$". The true value is
  $(2L_0-4-\sqrt2)/4=0.9842466094\ldots$; the printed last digit is rounded up while
  "$\ldots$" suggests truncation. Replace with "$0.9842466094\ldots$". This is harmless,
  because it is a ceiling statement, and $\delta<0.8958548^\circ$ is correct to all
  printed digits.

## M13: Results list (COSMETIC). Lines 109-118

Line 110: "sharpens this in three ways" -> "in four ways" (four results are listed).
Optionally, lines 48 and 117: "$8^\circ$" -> "$8.03^\circ$" (underclaim).

## M14: section preamble (OPTIONAL, provenance). Lines 713-715

Consider appending:
> The audit statuses are those recorded in `control/claims.json`; later corrections are
> listed in `control/STATUS.md`.

This keeps the historical wording honest about inherited versus fresh audits.

## M15: z-monotonicity sign (COSMETIC). Line 912

"$z'(t)=\dots<0$" -> "$z'(t)=\dots\le0$ (with equality only at $t=\pi/4$)".

---

### Checked and left unchanged (faithful to the audited sources)

- **sec:fivechain.** Lemmas `lem:box` and `lem:chain`, Theorem `thm:fivechain` (apart from
  M6), Corollaries `cor:sevenfortyfive` and `cor:count`, and all constants: 4.675658464,
  margin $5.8\cdot10^{-5}$, 4.676767, 4.675666. The $[\alpha,\beta]$ form is an addition
  that is not in FIVE_CHAIN.tex, and it is correct.
- **sec:threetilted.** Theorem `thm:threetilted` with the repaired hypothesis
  $\sigma\ge b_{\min}$, the proof (apart from M7 and M15), Corollary `cor:threetilted`
  (apart from M8), the window width $1.1\cdot10^{-3}$, and the thresholds
  8.031/8.141/8.289, all rounded in the safe direction.
- **sec:twotilts.** Faithful to RESEARCH_LEMMAS.tex: Lemmas `lem:chord` and
  `lem:intervals`, Theorem `thm:twotilts`, Corollary `cor:onesixtyfour`, and the constants
  1548095/1572864 and 451/196608000.
- **sec:fifteen.** Faithful to TOKEN_STRUCTURE.tex: `thm:tokens`, `lem:cores`, `lem:hole`,
  `lem:pair`, `thm:twoangle` (= thm:twoparameter) and `cor:thirteen`. The corollary's
  "at least one" respects Correction 4. $13.8259^\circ$ is a safe rounding
  ($13.826^\circ$ would not be). The remark at lines 1293-1297 takes the minimum over
  sign choices; this is not an equivalence claim, and its $2\cdot10^{-5}$ margin replays.
- **sec:samecell.** `lem:gaps`, `cor:pin`, `lem:pinnedcols` (apart from M10), `lem:corner`
  (apart from M9), `thm:samecell`, the certificate description (16120 leaves; minimum leaf
  width $2^{-9}$, recomputed from the leaf files) and `cor:samecell` (both exact
  identities; $2.40^\circ$ and $18.19^\circ$ are safe roundings) are faithful to
  SAME_CELL.tex, apart from M1-M3 and M11.
