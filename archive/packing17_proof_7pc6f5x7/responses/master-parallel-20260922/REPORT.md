# Master working in parallel — 22 September 2026

This directory is owned by the master. Other running agents' files are not
modified. No public web or outside mathematical sources are used.

**Current handoff:** `SPAWNER_PROMPT_AFTER_RESET_20260922.md` at the project
coordination root. It is for resumption after the usage reset, not a
three-hour research deadline. Read the final updates below: some early
prospective targets in this working log were subsequently exactly refuted.

**Newest positive result:** the last section proves that fifteen tilts
<=1/64 force another tilt >13.82599556 degrees at L<=4.6756. Its exact
two-angle inequality and rational margins are recorded at the end of this
report and in the standalone LaTeX. Independent adversarial audit is pending.

## New proved structural lemma: the hole moves in at most one direction

Under the hypotheses of `reviews/master_20260922/RESEARCH_LEMMAS.tex`,
Theorem `thm:hole`, **at least one of kappa and lambda is constant**.
This uses the identities of the fifteen fixed cores, which were discarded
by the earlier relaxation. It is not an extra symmetry assumption.

Here is the entire combinatorial argument. A fixed core's column index
k_i(a) is nonincreasing as a increases, and its row index l_i(b) is
nonincreasing as b increases. The missing column kappa(a) and row lambda(b)
are nondecreasing. If kappa changes between a_1<a_2, some core i has
k_i(a_2)<k_i(a_1). Fix any generic b. Every row other than lambda(b) is full
at both a_1 and a_2; its four column indices sum to 6 at both phases.
Because all indices only decrease, core i cannot be in a full row.
Thus l_i(b)=lambda(b) for every generic b. The left side is nonincreasing
and the right side nondecreasing, so both are constant.

Consequently, after possibly interchanging the coordinates, lambda=r is
constant. All fifteen row indices are then constant (their sum is 24-r
and every summand is nonincreasing). In each of the three full rows all four
column indices are constant for the same reason. **Twelve cores therefore
occupy fixed cells, one in each column of three full rows. Only the three
cores in the exceptional row can move between columns.**

A core of fixed row r has its bottom coordinate in [rs,rs+d], d=L-4s.
A core with fixed column k has its left coordinate in [ks,ks+d].
Thus the twelve fixed-cell cores' positions are confined to explicitly
labelled d-by-d boxes. See `TOKEN_STRUCTURE.tex` for a standalone proof.

## Immediate audit consequence

The missing-cell worker's exact witness 2 (centres in gap crosses (1,1)
and (3,3)) requires BOTH kappa and lambda to change from 1 to 2 under M+.
It violates the new lemma. This is a valid improvement over that relaxation.
It does **not** by itself prove the fifteen-near-axis class impossible.

In fact I have independently constructed another rational two-square
witness with kappa=lambda=1 constant, satisfying the grid condition and
M+ in both directions. It will be supplied with an exact independent
checker. This prevents mistaking the new compatibility lemma for a proof
of exclusion. The actual placements of the twelve fixed-cell squares and
the three exceptional-row squares must be used in the next step.

## Current scope

This is parallel original mathematical work, not a final optimality proof.
The global endpoint gap remains. More results and exact checks follow in
this directory; the spawner may audit the structural lemma immediately.

## A second proved strengthening: pinned gaps

The worker's proposed pinned-window statement can be made rigorous without
guessing the individual positions. Four disjoint intervals of length at
least one inside [0,L] leave their j-th gap inside **[j,j+gamma]**, gamma=L-4:
there are j units to its left and 4-j to its right. Thus any additional
connected chord avoids **B = union (j+gamma,j+1), j=0,1,2,3**.

On a full probe column x=a+ks, this proves that neither remaining square
has an interior point in {x} x B. On a full probe row y=b+ls, neither
has an interior point in B x {y}. This strengthens the old probe-grid
condition from J x J to the two sets J x B and B x J, retaining the same
missing indices. Since C_j is a proper subinterval of B_j when s<1,
this is strictly more information. With lambda=r constant, both squares
must avoid **B x union_{l != r} C_l**.

The exact constant-hole replacement witness now appears in
`check_witness.py` and `witness_certificate.json`. It passes the previous
grid condition, both continuous M+ budgets, and kappa=lambda=1. Its centres
are (679981/500000,679981/500000) and
(582847/250000,582847/250000), with rotation frame (4/5,3/5).
The NEW pinned-gap condition rejects it: Q1 contains the rational point
(42/25,49/50) in B_1 x C_0. Its two local signed coordinates are
70133/2500000 and -1239981/2500000, both strictly between -1/2 and 1/2.
All 32 empty grid rectangles and the full continuum of chord budgets were
checked with independent standard-library Fraction arithmetic.

**Do not declare the enhanced relaxation infeasible yet.** Its proper
next form has one constant missing index, the other monotone, the pinned
windows above, and M+ using the SAME indices. A new feasible witness would
still only disprove that relaxation. The strongest prospective target is
a positive hitting statement at a common phase, so that both remaining
squares would be forced to contain the same missing probe.

## Further work: one positive lemma, and an exact rejection of that last target

The common-probe target in the preceding paragraph was tested adversarially
and is **false as a single-square claim**, even with the new pinning.
Do not assign a worker to prove it.

I proved a different positive result: **every unit square in the container
meets B x J and also J x B**. If it avoided B x J, its chord superlevel
intervals would give f_d <= gamma and f_gamma <= d. Writing
w=cos(t)+sin(t) and adding yields gamma+d >= 2/w >= sqrt(2), contradicting
the exact inequality gamma+d=7071/5000<sqrt(2). This proof is included in
`TOKEN_STRUCTURE.tex`.

However, the rational square with centre (67/50,67/50) and frame
(21/29,-20/29),(20/29,21/29) satisfies the pinned conditions and M+ with
constant missing indices (0,0), and misses **every** J x J probe. The
standalone LaTeX now gives a direct analytic proof; a second Fraction-only
SAT verifier checks all 16 grid rectangles and all 24 full-line pinned
rectangles in `check_single_pinned.py` / `single_pinned_certificate.json`.
Thus the anisotropic hitting theorem cannot be silently strengthened to
an ordinary grid-hitting assertion.

## Pair search and the precisely unproved next target

The enhanced TWO-square relaxation has not been proved feasible or
infeasible. A heuristic rational-angle position search gave 11,294
individually feasible squares (two representative missing rows), and
400,000 sampled pairs. Of these 192,379 were strictly separated, and none
passed the common monotone pinned-column condition. These counts are
discovery evidence only; they imply NO exclusion or lower bound.
See `search_pairs.py`, `pair_search.json`, and `geometric_hypotheses.json`.

The sampled feasible squares each forced exactly one column. Columns
0 and 1 forced phases arbitrarily near sup(I); columns 2 and 3 forced
phases arbitrarily near inf(I). These endpoint patterns would forbid two
different forced columns under one nondecreasing kappa. For a fixed
column and row, the sampled squares had a common intersection. Neither
pattern has a continuum proof; both are explicit next conjectures to
challenge, not assertions available to the main proof.

The short, proved results are the token identity theorem, pinned-gap
theorem, and anisotropic hitting theorem. The remaining work is a
six-continuous-variable pair geometry problem with exact finite polygon
tests; its gap is still real. Even closing it would exclude only the
fifteen-near-axis class, not settle all unrestricted packings.

## A further analytic step: the unique forced column IS now proved

The first numerical pattern above now has a general proof, not a search
certificate. See `lem:overlap`, `cor:connected`, and `cor:unique` in the
LaTeX. If two horizontal lines at distance h<1 both cross a unit square,
their open chords have overlapping horizontal projections. Proof:
erode the square by the centred vertical segment of length h. In the
square's orthonormal coordinates the resulting rectangle has side
lengths 1-h|u_y| and 1-h|v_y|, and vertical projection length exactly
|u_y|+|v_y|-h. Thus every eligible midpoint height has an open interval
of admissible horizontal coordinates.

Successive B-bands are separated by gaps gamma<1. It follows that
**F_x(Q)=proj_x(int(Q) intersect (R x B)) is one open interval**;
likewise F_y(Q). The anisotropic hitting theorem makes F_x meet J.
If F_x met two C-bands, the first would force a smaller kappa arbitrarily
near sup(I), and the next a larger kappa arbitrarily near inf(I), contrary
to monotonicity. Therefore **each remaining square forces exactly one
column and one row**. This part no longer depends on computation.

Still unproved: exclusion of different forced columns for TWO squares;
and capacity at most one for the same forced column and row. The sampled
endpoint and common-intersection patterns remain conjectural. The exact
single-square counterexample remains valid and excludes a universal
J x J probe-hitting lemma.

## A separate global family: independent typed-cell proof and sharper bounds

The current coupled-lp worker supplied four type-dependent gap-band cell
certificates. I independently reconstructed their geometry, including
mixed boundary/interior cells and strict inequalities under L<the bound,
in `TYPED_CELL_AUDIT.tex`. This is a genuine way around the older cell cap:
tilted squares have stronger wall insets, so the common-centre-domain
assumption used by that cap no longer applies.

I also derived the exact mixed-band minimum analytically. For all four
domains the derivative of (1+w(t-delta))/(2w(t)) has the sign of
2 sin(delta)-(cos(t)-sin(t)) and is strictly negative. Its minimum is
therefore attained at t=b. This improves the worker's 64-subinterval
bound and removes its interval partition from this calculation.

`replay_typed_cells.py` uses its own rational Machin/Taylor kernel and
imports nothing from the producer. All four certificates passed; an
overlarge interior width was correctly rejected. The strengthened bounds
are A=4.685136, B=4.678204, C=4.677880, D=4.682206. Each is conditional
on its stated orientation domain; NONE is an unrestricted lower bound.
In A, for example, every orientation lies in [-0.5,0.5] union +-[6,7]
degrees, with no limit on how many squares occupy the tilted bands.

This is a second mathematically distinct active route alongside the
fifteen-core structural results. It should now target new occupancy/assignment
coupling and large-angle coverage, not merely smaller improvements to
the same band endpoints. It remains a cell proof, not an LP dual certificate.

## Completed exclusion: a stronger tilt is forced in the fifteen-core class

The last theorem in `TOKEN_STRUCTURE.tex` supplies a genuine continuous
exclusion. With D=s+d and f_i=w(t_i)-gamma*(w(t_i)^2-1), every packing in
the fifteen-core class must satisfy

    f_1+f_2 <= D  OR  f_1+f_2+2*p(theta_1,theta_2) <= 2*D.

If the first alternative fails, each square's fat-chord interval meets
one C-band and forces a phase interval of length at least
min(s-d,f_i-d). Distinct forced columns would need disjoint phase
intervals whose combined lengths exceed s-d. Thus they share a column.
The missing row is already constant by the token theorem. Both centre
coordinate differences are then bounded by D-(f_1+f_2)/2; disjointness
requires their infinity-norm distance to be at least the pair bound p.
This proves the second alternative.

Taking W=121/100, f0=22411351/25000000 gives the exact positive margins
2*f0-D=437863/6250000 and 1/W-(D-f0)=152221/3025000000. Therefore fifteen
tilts <=1/64 force one of the other two to have cos(t)+sin(t)>121/100,
equivalently tilt >13.825995567... degrees. The proof is analytic;
`check_tilt_exclusion.py` independently checks the constants with Fractions.

This closes a previously undecided continuous subdomain. It does not
exclude the whole fifteen-core class and does not improve the unrestricted
global lower bound. The proof is MASTER_PROVED with independent audit
pending. The updated spawner prompt makes that audit the first priority.
