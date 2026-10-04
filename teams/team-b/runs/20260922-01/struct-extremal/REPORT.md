# Claim or experiment

- Claim ID / approach family: TEAM-B-R01-HALFVOID (`claim.json`) and
  TEAM-B-R01-MINRED (`claim_minred.json`); family B-STRUCT.
- Producer and immutable base commit: Team B worker `struct-extremal`, base
  `c91f22d`. The worker's write of this file was blocked by the tool harness;
  the spawner transcribed it from the worker's final reply (full detail is in
  `FRAME_VOID_AND_MINIMIZERS.tex` sections 3-5) and replayed both checkers.
- Status: both candidate; adversary pending. G open; recorded bound 4.5625 unchanged.
- Proof file: `FRAME_VOID_AND_MINIMIZERS.tex` (compiles with pdflatex).

## 1. TEAM-B-R01-HALFVOID (new excluded domain, thin)

Statement: for any admissible packing of n unit squares in [0,L]^2 and any
h <= 1/sqrt2: if every square meeting the open frame of width h has
sin(tilt) >= h, then the uncovered area is >= 2L^2 h/(L + 2h), equivalently
L(L^2 - n) >= 2nh.

Mechanism: in that regime a square's part inside a wall strip is a triangle
with apex towards the wall, whose horizontal slices grow linearly from zero, so
at most half of each strip is covered (line-slice bound at the strip height).
Cutting the frame into four trapezoids at the corner diagonals gives the bound.

Consequence (n = 17, L <= V): h0 = V(V^2 - 17)/34 = 355143625769/531250000000
~ 0.66851. Every packing with L <= V has a square within distance 0.6686 of the
boundary whose tilt is below arcsin(0.6686) ~ 41.96 deg.

Negative controls: E1, E1V (below), the FC1 20-box witness and PAIR-WITNESS
all lie outside the domain; on E1V exact polygon clipping shows the conclusion
fails in all four trapezoids, as it must when the hypothesis fails.

## 2. TEAM-B-R01-MINRED (reduction; removes nothing)

- s_17 is attained; the set of packings at L = s_17 is compact.
- Every minimizer has a wall-to-wall chain of touching squares (left-right or
  bottom-top).
- A global rotation of the whole packing never fits it in a smaller square; if
  a minimizer has vertical slack, its left- and right-wall contact heights overlap.
- There is a minimizer of least total tilt; in it no unit square of smaller tilt
  can replace an existing square, every tilted square touches >= 2 squares or
  walls, and a tilted square with exactly two contacts is pinned between two
  opposite supporting lines (E1's two-contact tilted squares 4 and 13 are
  pinned this way — float check only).

## 3. Exact rational packings at L = V (`exact_e1v.py`, Fraction only)

- E1V: E1 scaled to side V with exact rational rotations; certified admissible,
  no contacts, no exactly axis-parallel square; min pair gap ~1.5e-5, min wall
  margin ~7.4e-6. Purely rational negative control (`e1v_certificate.json`).
- E1V-5: square 5 (tilt ~39.8 deg) moved to touch the right wall.
- E1V-78: squares 7 and 8 moved into contact (relative angle ~13.57 deg).

## 4. Lemma verdicts

| Lemma | Verdict |
|---|---|
| Every packing with L <= V has a wall-to-wall contact chain | killed by E1V (needs a minimizer) |
| Every minimizer has such a chain | proved |
| No square of tilt >= 7.45 deg touches the boundary at L <= V | killed by E1V-5 |
| Touching squares are parallel or at relative angle >= 15 deg | killed by E1V-78 |
| Every packing at L <= V has an exactly axis-parallel square | killed by E1V |
| Tilt-normalized minimizers are saturated | proved |
| Frame half-void | proved |

## 5. Error found in archived evidence

Lemma 1 of `archive/packing17_proof_7pc6f5x7/responses/structural/REPORT.md`
states the line-slice inequality for every horizontal line with closed chords.
It is false on edge lines of axis-parallel squares: in E1 the line y = 1 has six
unit closed chords, 6 > U. Theorem W there is unaffected (it uses only y = 1/2).
Proposed for master's STATUS corrections (see `../PROPOSED_SHARED_EDITS.md`).

## 6. What failed

- Half-void only works when the whole frame is strongly tilted. A wall holding
  near-axis squares only gets void >= h(L - R - T/2) (R, T: total slice lengths
  at height h of near-axis and tilted squares); for E1's bottom wall ~0.45 vs
  ~1.22 per wall needed.
- Corner cuts are probably near-optimal locally (equality realizable at a
  corner, heuristic); lowering h0 substantially needs interior void.
- Chain-length budgets are too weak: E1's shortest chains have five squares
  with ample slack.

## Reproduction

Spawner replay, both `VERDICT: PASS`:

    python teams/team-b/runs/20260922-01/struct-extremal/exact_e1v.py
    python teams/team-b/runs/20260922-01/struct-extremal/check_halfvoid.py

`discovery/`: float exploration only, not evidence.

## Adversarial checks

Attack first: (1) in the per-wall lemma, the use of h <= sin(tilt) to conclude
the strip section is a triangle with linearly growing slices from zero; (2) the
line-slice bound F(h) <= L at the strip height; (3) disjoint interiors of the
four trapezoids and the corner accounting; (4) in the reduction, the barrier
proof's definition of a chain (walls only as endpoints, never intermediate).

## Coverage gained and exact remaining gap

HALFVOID removes packings with L <= V in which every square within distance h
of the boundary (some h in (h0, 1/sqrt2]) has sin(tilt) >= h — thin but
genuinely large-tilt. MINRED removes nothing. Remaining: everything else; a
useful structural route needs interior void or coupling to near-axis walls.
