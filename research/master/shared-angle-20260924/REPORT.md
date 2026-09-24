# Shared orientation: a concrete new P2 mechanism

Validity: **master-authored complete proof and exact replay; non-author analytic
audit pending**. This package is not an admission or an optimality proof.
Proposed claim ID: `SHARED-ANGLE`. Potential contribution: proof ingredient,
with a precisely scoped method obstruction and uniform local exclusion.

## The new information

For one near-axis square A, different neighbours must use the same angle.
Previously accepted S2 bounds minimize the required support for each pair
separately. Even replacing them with exact individual orientation existence
tests does not repair that lost identity.

The standalone `SHARED_ANGLE.tex` supplies these concrete statements:

1. If valid separation branches imply `h_A(n_i) <= g_i`, put
   `w_i=|n_ix|+|n_iy|`,
   `b_i=n_iy sign(n_ix)-n_ix sign(n_iy)`, `c*=1-epsilon^2/2`.
   For nonnegative weights, `2 sum lambda_i g_i >= c* sum lambda_i w_i
   - epsilon |sum lambda_i b_i|`. Opposite b signs cancel. A common-sine
   surrogate can be eliminated exactly using its individual and opposite-sign
   pair inequalities, without an extra angle search dimension. This assertion
   is conditional on valid chosen branches, not arbitrary selected normals.
2. If `g_i<w_i/2` and `|b_i|c*>w_i epsilon`, the square's angle must have
   the opposite sign to `b_i`. Two such requirements with opposite b signs
   contradict one another. All other SAT branches are explicitly excluded in
   the applications; no multiplier, genericity or unstated active-set assumption.
3. A complete eight-branch common-sine interval test at fixed centres and fixed
   neighbour poses, with a sound rational cosine contraction. Empty output is
   a certificate; nonempty output is inconclusive. No limit or completeness
   assertion is used. The 17-square example is excluded after two passes.
4. At most eight neighbours can constrain a square's orientation at fixed
   pairwise-admissible centres: centre distances are at least 1, and distances
   at least sqrt(2) are automatically safe for all unit-square orientations.
   An elementary polar-angle argument bounds the intermediate neighbours by
   eight. This does not bound the union of possible graphs over an interval box.

These statements apply independently of the total square count. They do not
assume that near-axis squares exist in every packing or provide global coverage.

## A full 17-square separation, not just an illustrative triple

`SAC17_POSES.json` is explicitly **not a packing**. It prescribes 17 centres,
7 fixed tilted frames and 10 near-axis angle domains in `[-1/64,1/64]`, at
`V=11689/2500`. The data are obtained from the exact rational E1V control by
changing only centre 15 using two rational equations; the derivation and all
17 coordinates are given in the standalone manuscript.

- Every one of the 136 pairs has an exact contained, interior-disjoint unit
  square realization. Near-axis angles are zero except that the pair (3,15)
  uses angle `-2 atan(1/50000)` for square 15 and the pair (7,15) uses the
  positive angle. Both choices also fit the container. Each of these two full
  pose choices has exactly the other named neighbour as its one conflict.
- A 136-entry directed-axis table certifies positive separation margins
  strictly greater than `1/1000000`. Minimum wall margin is exactly
  `187/25000000`. The checker binds the table in the .tex to its exact replay.
- Nevertheless no common angle for square 15 works. Neighbour 3 forces its
  angle negative and neighbour 7 forces it positive. All alternative separating
  axes are quantitatively ruled out.
- Both statements persist if **all 17 centres** vary by `rho=1/100000000` per
  coordinate and each of the 7 tilted cosine/sine pairs varies by that amount,
  subject to remaining a genuine rotation frame. Pair margins lose at most
  `6 rho`; walls lose at most `2 rho`. For impossibility, inner reference
  squares of side `1-6 rho` and the explicit positive margin table cover the
  same domain. The proof covers every real pose in this neighbourhood, not a
  finite grid of parameters. The exclusion only needs squares 3,7,15.
- S1, S2 and all common axis cores of side `3937/4000` pass. Indeed *every*
  mandatory piece contained in every allowed near-axis realization can be
  placed disjointly from all the other mandatory pieces and the tilted squares.
  Conditions valid for packing those pieces alone cannot remove this witness.
  This is not a ceiling on all weights, moments, grids or full-square geometry.

This is an explicit seven-tilt example of missing information. It is stronger
than demonstrating that the genuine E1 packing passes a relaxation. The E1V
packing remains an exact positive control, passed by every necessary test.
The new domain lies outside the small-exceptional-count premise of F15/C14;
its angle data retain E1V's seven tilted frames. No exhaustive comparison with
every historical local certificate is claimed. In particular, it is not a
new whole k=7 exclusion, and the known construction at U is not contradicted.

## An elementary independent fixture

The manuscript also gives a small-coefficient triple with frames `(4/5,+3/5)`
and `(4/5,-3/5)` and distance `1199/1000` from the moving centre. The shared
weighted inequality excludes the entire specified pose neighbourhood at radius
`1/8192`, with rational margin `973/1024000`. Exact individual pair tests and
the S2 lower bound pass at the reference point. This fixture tests the weighted
mechanism separately from the monotone-sign and cosine-contraction mechanisms.

## What the old witness collection did and did not show

`INPUTS.json` pins 23 A witnesses at f70406c3dcf5c611817251363d11cee0abb18b89,
plus the E1V control at the prior main checkpoint. `probe_inputs.py` does not
invent common centres for decoupled witnesses.

- Nine files contain common centres for all 14 near-axis cores. All nine are
  already rejected by at least one accepted S2 point test. The new common-sine
  point test rejects them too, but adds **zero** specifically shared-sine
  rejections beyond individual tests on this collection.
- Fourteen decoupled files do not specify shared near-axis centres and therefore
  are not inputs to this fixed-centre test. They are explicitly marked inapplicable.
- These are tests of exact fixed poses only. They neither close si12 nor replace
  the existing continuum certificates or merger checks.

The null result on old controls motivated the new complete 17-square fixture;
we do not count overlapping rejections as new progress.

## Approach registry and decision

| Mathematical family | Result of this round | Decision |
|---|---|---|
| Independent pairwise angle existence | Explicit uniform 17-square separation candidate, even with full containment | Do not spend more on this same relaxation expecting it to exclude the displayed domain |
| Fixed mandatory pieces alone | The displayed pieces are actually packable | No moment/flow/degree escalation on these same data without additional full-square information |
| Shared-angle support and sign | Written general inequalities; complete robust triple and 17-square application | Non-author audit, then one measured integration pilot |
| Common-sine branch intervals plus cosine relation | Complete fixed-pose necessary test; two-pass rejection of SAC17; E1V retained | Exact consumer candidate; no global convergence or coverage claim |
| Degree/proximity pruning | Human proof of at most 8 relevant neighbours at fixed admissible centres | Reuse as a bounded local filter; do not apply it to a union graph incorrectly |
| Existing C14 witness recheck | No additional information beyond S2 on the nine typed records | Stop that comparison; do not enlarge it automatically |
| Independent construction / TLS / deficit | Not reassessed in this master research round | Preserve existing independent team work |

Next action: Team A consumes the new audit task at its next safe planning
boundary, preserving its independently developed interaction argument and all
existing si4/C13 work. An auditor who did not author this package must verify
the geometry, quantifiers, complete branches, neighbourhood constants and the
pairwise/common quantifier distinction. Only then consider integrating a row
or interval rule in one already identified residual consumer. The exact E1V,
the full SAC17 uniform domain and the elementary fixture are required controls.
Team B keeps its independent current routes and construction search; this
result is not a reason to align both teams on one family.

Scale gate: return one new certified centre/orientation box beyond that
consumer's current accepted exclusions, or an exact same-model survivor or
precise missing placement input. No larger global cover, generic timeout
escalation, or repeated already-failing witness collection is authorized by
this result. A new bound still requires a universal coverage bridge, which is
not supplied here.

## Verification and reproducibility

From this directory, offline and with the Python standard library only:

```sh
python3 replay.py
python3 probe_inputs.py
```

`EXACT_REPLAY.json` records the rational inequalities, axis table, all-branch
contraction, legal E1V control, containment, core and S1/S2 checks, and negative
controls for wrong angle signs, unjustified larger radius and deficit sign.
`INPUT_PROBE.json` records the bounded historical comparison with its input
typing. These are author checks, not an independent analytic audit.

`SHARED_ANGLE.tex` is a single full-English standalone LaTeX file, compiled
successfully with Tectonic 0.17.0 without TeX warnings. The compiled PDF is a
reading copy; the source and exact rational constants are authoritative.

## Result card

**SHARED-ANGLE — candidate for progress in P2 and a scoped method obstruction;
non-author audit pending.** Previously, separate pair bounds lost the identity
of the near-axis angle. Now there is an explicit uniform 17-square domain
passing even exact pairwise containment/separation tests but excluded by a
complete shared-angle argument. The contribution is new shared-orientation
information and a falsifiable implementation target. Bounds remain
`461300/99853 < s17 <= U`; the unrestricted complementary space is not covered.
Decision: bounded independent audit and one relevant integration gate, while
keeping independent global routes and construction active.
