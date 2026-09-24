# New master comparison: the whole core-line model still misses SAC17

**Complete author derivation and exact arithmetic; independent audit pending.**
This strengthens the relevance test for SHARED-ANGLE; it does not retract ATC.

Use exactly the SAC17 centres and seven fixed frames in the standalone
`SHARED_ANGLE.tex` at `8043812be442270c5ccf5eedb0604ee1cb41f6eb`.
The data are copied and hash-pinned here. Set all ten near-axis angles to zero,
and write their proposed full unit squares as Q_i. They are not a packing:
the full-square pairs (3,15) and (7,15) overlap. All other pairs are separated.
For each near-axis square put

```
V_i = centre_i + [-s/2,s/2] x [-1/2,1/2],
H_i = centre_i + [-1/2,1/2] x [-s/2,s/2],   s=3937/4000.
```

These two rectangles cover every full unit-square chord on every vertical or
horizontal line that meets its open core. Their union omits four small corner
regions of the unit square.

## Exact comparison theorem

For every near i, each of V_i and H_i has interior disjoint from every other
**full** reference square Q_j, including the seven tilted squares. This is
verified by 320 explicit rational separating-normal inequalities in
`CROSS_MODEL_CHECKS.json`; `check_cross_model.py` constructs every normal and
computes its exact support margin without importing either team's or the
original master's geometric kernel. The minimum is exactly

```
299/20000000 = 0.00001495.
```

The four relevant margins for i=15 are:

| bar versus neighbour | exact margin |
|---|---|
| V_15 versus Q_3 | 3031772398957607/501219115393000000 |
| V_15 versus Q_7 | 148173429068723/23447990583250000 |
| H_15 versus Q_3 | 1263169285848241/250609557696500000 |
| H_15 versus Q_7 | 440531012646467/93791962333000000 |

For example, each follows directly from the defining deficit eta=1e-6 in
SAC17: shortening a support width from 1 to s increases the directed
separation margin by `(1-s)|n_x|/2` for V or `(1-s)|n_y|/2` for H. The original
full-square support margin was `-eta`. The strict positive values localize
the full-square overlaps to the omitted corner regions.

Consequently the following constraints all hold simultaneously on **every**
strictly core-intersecting axis line, not merely a sample:

1. The proposed near-square chord is its actual Q_i chord, has length one,
   contains the full closed core chord and lies within the container.
2. That chord is disjoint from every other proposed full square's chord on
   the line. The chord points lie in the interior of V_i or H_i, so the
   separating inequalities prove this for all such lines.
3. All vertical and horizontal chord endpoint functions have slope zero.
   Thus one consistent angle tau_i=0 works for both line directions and
   every cross-line rigidity equality, not just the absolute TS2 bound.
4. The tilted squares are pairwise disjoint, and all proposed squares are
   individually contained. S1/S2 also pass by the earlier exact proof.

All ATC(a), ATC(b) and TS2 consequences formed from these actual core anchors
and those lines therefore hold. Their proofs use precisely these satisfied
constraints. A proposed application with additional typing/range hypotheses
must separately verify those hypotheses; C14 typing is not asserted for k=7.

## Uniform scope

The same conclusion holds when all 17 centres vary by rho=1e-8 per coordinate
and all seven tilted cosine/sine pairs vary by rho, with genuine unit frames.
Retain zero as the near-square angle assignment in this core-line model.
Keep each reference separating normal fixed. Each full tilted-square vertex
moves at most 2 rho per coordinate, and the axis rectangles move at most rho.
Since a unit normal has coordinate absolute sum at most sqrt(2)<3/2,
using the conservative bound 6 rho for loss of a pair margin is valid.
The uniform residual margin is

```
299/20000000 - 6/100000000 = 1489/100000000 > 0.
```

Containment survives because the reference wall margin is 187/25000000 and
its loss is at most 2 rho. Thus this entire pose neighbourhood satisfies the
whole stated core-line model, with perfectly consistent zero chord slopes.
The earlier shared-angle proof nevertheless excludes every actual simultaneous
unit-square realization in the same neighbourhood, even when the ten allowed
angles are free in [-1/64,1/64].

## What follows, and what does not

This is a strict model separation: retaining all exact full chord information
on lines through the guaranteed cores still misses some full-square corner
constraints. Merely making this family of line samples dense, retaining its
exact slopes, or imposing more consequences of those same satisfied constraints
cannot remove this example. The shared-normal support tests use the omitted
corner information and do remove it.

It is **not** a ceiling on all chord methods: lines outside the core strips,
additional full-square corner/edge constraints, or other hypotheses may add
information. It does not show ATC is useless: ATC's existing si12 pilot is a
different, useful centre-elimination test and must continue to its declared gate.
Nor is it a global dominance theorem between ATC and SHARED-ANGLE, a new
packing, an improved bound, or a complete k=7 exclusion.

Next: have the already assigned non-author SAC audit/decision examine this
comparison at its next boundary. The 320 bars replace an infinite line-grid
experiment. Do not commission a separate dense-line search or repeat the
currently running ATC pilot under a new name.
