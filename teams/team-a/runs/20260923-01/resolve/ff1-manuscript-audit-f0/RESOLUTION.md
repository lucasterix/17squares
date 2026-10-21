# Resolution of finding T2 (ff1-manuscript-audit): SOLUTION.tex lines 708-1491

Resolver: `resolve/ff1-manuscript-audit-f0` (Team A, run 20260923-01). Worktree HEAD `479b329`.
Inputs, read-only: `archive/legacy_workspace/SOLUTION.tex` (sha256 `abaf43c9…e25e17916`),
`ff1-manuscript-audit/PROPOSED_MANUSCRIPT_EDITS.md` (sha256 `4f9d6199…`), and the sources SAME_CELL.tex
(`d935da0b…`), F1_THEOREM.md, FIVE_CHAIN/RESEARCH_LEMMAS/TOKEN_STRUCTURE as cited in the manuscript.
No producer or auditor code is used as evidence. I read one line of `family-B/exact_core.py` for
information only (to see how `eps_n` is assigned), and I ran none of it.

**Resolution: REPAIR.** Every theorem statement in lines 708-1491 that later text relies on is valid.
Its hypotheses match the audited sources, and `thm:threetilted` includes `sigma >= b_min`. Every
threshold is certified and rounded in the safe direction. The finding is still correct, and the
manuscript cannot be promoted as written, for three reasons:
- one sentence is false (M1, now refuted by an exact configuration);
- two sentences claim more than was proved (M2, M3);
- two written proofs have gaps (M6, M9). The mathematics is right, but the text does not prove the step.

The repairs below fix every item, and I prove that each is sufficient. No theorem, threshold or
dependency changes.

Severity: proof-gap (written-proof gaps in `lem:corner`, and a citation of `thm:fivechain` that uses
its proof rather than its statement), plus false or unproved statements outside the proof chain
(M1-M3). None is fatal.

## Conventions

These follow the manuscript. `L0 = 11689/2500`, `s = 3937/4000`, `d = L0-4s`, `gamma = L0-4`, `D = s+d`,
`C_k = (ks+d,(k+1)s)` and `B = U_i (i+gamma, i+1)`. `f = w - gamma(w^2-1)`. Squares are closed, interiors are
disjoint, and boundary contact is allowed. The SAT deficit of two unit squares is
`g(a1,a2) = min_{n in {u1,v1,u2,v2}} (h - |n.(a1-a2)|)`, with `h = 1/2 + (|cos(th1-th2)|+|sin(th1-th2)|)/2`.
The interiors meet iff `g > 0` (this is the separating-axis theorem for two convex polygons, using the
edge normals of both). The "excluded class" is the set of orientation pairs with `f1+f2 > D`, a cell `(k,r)`,
and centres in the individual-condition regions `R_j` of `thm:samecell`.

## M1: line 1443 is FALSE, refuted by an exact counterexample. Repair required.

The manuscript says: "The true separation slack of the excluded class is about 0.0115 in the supremum norm".
Its source (xaudit-family-B [5]) is the minimum over the 13336 leaf centres, `0.01151`. That minimum is a
sample; it is COMPUTED, and it is not an infimum over the continuum.

*Counterexample* (`sat_slack.py`, `certify_m1_m3.py`, Fraction only). Take cell `(0,1)`, `theta1 = 0`, and
the frame `(21107271/28892729, 19730000/28892729)`, which is `2 atan(3946/10000)`, about 43.068 degrees.
Then `f1+f2-D = 0.01649… > 0`.
- I enumerated the vertices of the exact regions `R_j`: the closed box, minus the 24 open octagons
  `Rect + int Q`, each written as 8 strict support inequalities. The exact infimum of `g` over
  `R1 x R2` is `m* = 6115003153/577854580000 = 0.0105822…`.
- It is attained at `a1 = (1/2, 22071/10000)` and at a rational vertex `a2`.
- I re-verified directly, without octagons, that both squares satisfy every individual condition:
  containment, the fat-interval box, SAT against each of the 24 open rectangles, and the band conditions.
  They overlap (`g = m* > 0`), which is consistent with SC1.
- Moving `a2` by `g·n*` (a sup-norm displacement of at most `g`) makes the pair interior-disjoint.

So the infimum over the class is `<= 0.01059`. That is below `0.01151`, and below "about 0.0115" at its
printed precision. This holds whether "slack" means the directional SAT deficit or the smallest
sup-norm displacement that separates the pair.

The same calculation reproduces the independent float values in the cross-audit: 0.010582 at
(0, 43.07 degrees) and about 0.0112 in the corner cells. A labelled grid scan (`scan_discovery.out`)
gives the same value in all eight boundary cells, as the reflection symmetry requires.

The sentence "the 1.3e-5 margins are artefacts, not geometry" has no proof either.

**Repair.** Use the auditor's M1 text, which labels 0.0115 as a sampled leaf-centre SAT gap and says that
strict positivity is proved per leaf. Optionally add: "the continuum infimum is smaller; an exact
admissible configuration in cell (0,1) has deficit 0.01058…". *Sufficiency:* the proof of
`thm:samecell` uses only the certificate's per-leaf strict inequalities. No argument uses 0.0115, so
removing it changes nothing downstream.

## M2: line 1442 claims more than was proved. Repair required.

"every pair of admissible centres gave … area at least 1.6e-4" rests on 19607 sampled pairs (xaudit [6]).
It is not a statement about the continuum.

The exact M1 pair is admissible and lies in the class, and its intersection area is `0.000112… < 1.6e-4`
(an exact rational convex clip). It lies outside the thirty random leaves, so it does not contradict the
sampled statement as literally written. It does show that the universal reading is false.

**Repair.** Use the auditor's M2 text ("all 19607 sampled pairs … positive area; smallest sampled about
1.6e-4 … not part of the proof"). This is sufficient because the validation is not used in any proof.

## M3: lines 1299-1303 and the subsection title claim more than was proved. Repair required.

Re-derivation.
- The "one band" step of `thm:twoangle` holds for each `j` separately, so `A_j ⊆ [k_j s,(k_j+1)s+d]`.
- The "centre box" step with `lambda ≡ r` puts both `A'_j` in row `r`.
- "Distinct columns" shows only this: `f1+f2 > D` implies `k1 = k2`.
- `thm:samecell` proves only that `f1+f2 > D` is impossible. Its certificate labels orientation boxes
  with `f1^max+f2^max <= D` "outside the regime" and does not examine them.

So the proved results say nothing about configurations with `k1 = k2` and `f1+f2 <= D`. The sentence "the
second one (both fat intervals in one band, centres confined to one cell) is never realised" asserts that
this whole case is excluded, which is not proved. (The second alternative read as an inequality,
`f1+f2+2p12 <= 2D`, is compatible with `f1+f2 <= D`, for example when `p12` is about `1/sqrt2`.)

I found no counterexample. In the same-cell model with `f1+f2 <= D`, 4 exact trials and a labelled
83-pair grid in each of the cells (0,0), (0,1), (1,1) all give `m* > 0.033`; the minimum over the grid
is `0.0338`, in cell (0,1). So the stronger sentence is UNPROVED, not refuted.

**Repair.** Use the auditor's M3 text: the title "The branch f1+f2>D is empty", with the explicit caveat.
This is sufficient because every later use (`cor:samecell`, sec:complement, SC1 in STATUS) needs only
`f1+f2 <= D`.

*Remark (PROVED here; it opens a well-posed extension).* The proof of `lem:pinnedcols` does not need
`f1+f2 > D`. It needs only `k1 = k2 = k`. Put `T_j = (A_j ∩ C_k) - ks`, which is nonempty and open, and
`T = (inf ∪T_j, sup ∪T_j)`.
- A generic `a` in some `T_j` has `kappa(a) = k` (forced column).
- For generic `a > inf T`, there is a generic `a'` in `(inf T, a)` inside the `T_j` that attains the
  infimum. Hence `kappa(a) >= k > k'`, column `k'` is full, and `cor:pin` applies.
- For generic `a <= inf T` with `inf T > d`, `inf T + ks = min_j(x_j - f_j/2)`. So
  `a + k's <= min_j(x_j - f_j/2) - s < x_i - w_i/2`, because `w_i - f_i <= gamma < 2s`.
- Density of generic phases finishes the argument, and `k' > k` is symmetric.

`lem:corner` then also holds, because it uses only the band boxes, `cor:pin` rows and `lem:pinnedcols`.
So all of SC1's individual conditions hold throughout the same-cell case. Extending the certificate to
boxes with `f1+f2 <= D` could therefore make the manuscript's stronger sentence true. That would be new
work, not a repair.

## M6: the statement of `thm:fivechain` lacks the chain property that line 890 uses. Repair.

Lines 797-800 of the proof prove that "some five squares form a chain", and that Lemma `lem:chain` is
applied in coordinate order. The statement asserts only that the cost is at most `L`. `thm:threetilted`
uses the chain and its order. The chain property is needed to identify the ends; distinct centres follow
because each open interval contains its centre.

**Repair.** Use the auditor's M6 text. It is sufficient because the added clause is exactly what the
existing proof establishes.

## M7: the pinning step (lines 899-903). Repair confirmed.

The bounds come from inequalities inside the proof of `lem:chain`:
- `p2 >= w1/2 + (b1+b2)/2 = (w1+1/w1)/2 + b2/2 >= 1 + b_min/2`;
- similarly `p3 >= 1 + 3b_min/2` and `p4 >= 1 + 5b_min/2`;
- from the other end, `p4 <= L - (w5+b5)/2 - b4/2 <= L0 - 1 - b_min/2`, and so on.

The auditor's text states exactly this.

## M9: the proof of `lem:corner`. The written proof has gaps; the lemma is valid. Repair.

There are three gaps.
- (i) The chord at `u = X` lies at abscissa `(k+1)s+d`, which is not in the open band `C_{k+1}`.
  "Contains all the others" does not show that it avoids `B`.
- (ii) "Chords at small u contain it" is wrong when `X > s-d`: the chords at small `u` then lie beyond
  `C_{k+1}` and are unconstrained.
- (iii) The case `t = 0` is omitted.

The correct argument goes as follows.
- For `u ∈ U' = (max(0, X-(s-d)), X)`, the abscissa `x_R - u` lies in `C_{k+1}`, and the open chord
  `(y_R - u tan t, y_R + u cot t)` avoids `B` by `lem:pinnedcols`.
- These chords are nested, and their union is `(y_R - X tan t, y_R + X cot t)`.
- That union is connected, lies inside `[0,L0]`, and avoids `B`, so it lies in one window `[m,m+gamma]`.
- `y_R` lies in every one of these chords and in `(r+gamma, r+2)`, so `m = r+1` and `y_R - X tan t >= r+1`.
  I checked the identities `(r+1)s+d-1-(r+gamma) = (3-r)(1-s) > 0` and `(r+1)s+d < r+2` for `r = 1, 2`.
- The rest of the proof, through `w(d-2+2s) >= 1` against `2·7071^2 < 10^8`, re-derives correctly.
- When `t = 0`, `X <= (w-f)/2 = 0`.
- `X <= gamma·sin t·cos t` uses the standing assumption `A_j ⊆ [ks,(k+1)s+d]`. The lemma should cite that
  assumption.

**Repair.** Use the auditor's M9 text, and add the cited standing assumption. With these changes the
proof is complete.

## M11: `eps_n` is undefined. Repair.

The bound needed is `|n(th_o) - n(th_o^c)|_2 <= |th_o - th_o^c| <= eps_o` (a chord is no longer than
its arc). Hence `eps n.(a1-a2) <= eps n^c.(a1-a2) + eps_o·D_g`. Also `W` is `sqrt2`-Lipschitz, and
`sqrt2/2 < 3/4`, so the term `3/4(eps1+eps2)` is safe.

**Repair.** Define `eps_n = eps_o`, the error of the owner's box. This matches the code (information
only). Any larger bound, such as `max(eps1,eps2)`, is also sound.

## M12: decimals. The printed values are round-ups (Correction 8). Repair, with one addition.

`check_constants.py` (own Machin and Taylor enclosures) gives the following.
- `1/64` rad lies in `(0.8952465, 0.8952466)` degrees, so "= 0.89525°" rounds up. Use "≈ 0.8952466°"; the
  safe lower rounding is 0.89524°.
- `c0 = (2L0-4-sqrt2)/4` lies in `(0.9842466094, 0.9842466095)`, so "0.98424661…" is rounded up.
- The threshold `delta*` defined by `ell(delta*) = c0` satisfies `0.8958548° < delta* < 0.8958549°`. So
  line 1083's "i.e. δ < 0.8958548°" is also slightly stronger than what is forced. Use
  "δ < δ*, 0.8958548° < δ* < 0.8958549°".

The ceiling claim, `ell(0.896°) < c0`, is certified. These are remarks, and nothing depends on them.

## Other checks (own kernel, 49 checks, 0 FAIL)

- FC1 7.45 degrees: `2+3/w(7.45°) >= 4.675658464`, with margin `>= 5.8e-5`; at 7.46° the bound is below `L0`.
  (The certified lower bound is 4.67565846499…, so "4.675658465" would be a round-up.)
- FF1: (C1)-(C3) hold with `sigma >= b_min` at (1/64 rad, 8.031°), (1/2°, 8.141°) and (0, 8.289°). The
  windows are `2.4e-5`, `2.2e-5` and `9.2e-6`. At 8.032°, 8.142° and 8.290° the method fails. The window
  at 8° is `1.08e-3`.
- Safe roundings: `w(13.8259°) < 121/100 < w(13.826°)`, `w(2.40°) < 1041/1000` and `w(18.19°) < 6311/5000`.
- All exact identities in `cor:onesixtyfour`, `cor:thirteen`, `cor:samecell` and `lem:corner` hold.
- M8: the theorem at `b* = 8.031°` covers every `b <= b*`, because the set of tilted squares is the same.
- M4: given M1, FC1, FF1 and SC1, the complement proposed by the auditor is exactly right. In class (b) I
  would state the refinements precisely: "no tilt in (1/2°, 1/64 rad]", and "the other fourteen squares
  axis-parallel".
- M5: my own replay confirms the chord sum `511433/400000 > gamma` at `y = 59/20 ∈ C2` (row 2 full,
  `r = 3`), and that the pair is contained and interior-disjoint.
- E1 control: E1 has seven tilts above `1/64` (36.624° once, 39.805° six times), so it lies in class (c),
  and it has a five-chain of cost 4.13 `<= L`. The repaired text excludes nothing that E1 occupies.

## Remaining gap

The mathematics of this item is closed. Promoting the manuscript requires that master apply M1-M3, M6,
M9, M11 and M12, plus the M12 addition and the M3 caveat above. G remains unresolved.
