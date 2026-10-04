# Claim or experiment

- Claim ID / approach family: TEAM-B-R01-FRAME, family B-LARGE (wall/strip
  frame waste for large folded tilts).
- Producer and immutable base commit: Team B worker `large-band`, base
  `c91f22d`. The worker's write of this file was blocked by the harness; the
  spawner transcribed it from the worker's final reply, replayed the
  certificate (ALL CHECKS PASS, 0.3 s) and compiled the proof (4 pages).
- Status: candidate; internal adversary pending.
- Dependencies: none (no FC1, RP3/RP4, MP6/MP7; independent of HALFVOID,
  although it uses the same wall-triangle mechanism with sharper corners).

## Statement

General form: let 0 < h <= 1/sqrt2 and L > 2h + sqrt2. If every square not
contained in [h, L-h]^2 has sin(fold tilt) >= h, then
L^2 - N >= 2h(L - h) - 4 gamma(h),
gamma(h) = (h/2)(1 - h sqrt2)(sqrt2 - sqrt(1 - h^2)).

At L <= V = 11689/2500 with h = 49/80: in every admissible 17-packing some
square meeting the frame F_h = [0,L]^2 minus (h, L-h)^2 in positive area has
sin(tilt) < 49/80, i.e. tilt < 37.8 deg. The inner square [h, L-h]^2 is
unrestricted (any tilt, including 0). In particular no packing at L <= V has
all 17 tilts >= 37.8 deg. Equivalently, if all squares meeting the frame have
tilt >= 37.8 deg then L >= h + sqrt(17 - h^2 - 4 gamma) ~ 4.677 > V.

E1 control: E1 lies outside the domain (its axis-parallel wall squares meet the
frame with tilt 0); checked from the 60-digit data (squares 1, 2, 6, 7, 9, 10,
11, 12, 14, 15, 16 meet the frame with sin(tilt) < h).

## Proof mechanism (`FRAME_THEOREM.tex` + `FRAME_THEOREM_part2.tex`)

1. Wall strips: a square with sin(tilt) >= h meets the width-h strip in a
   triangle below its lowest vertex, of area <= (h/2) x its chord on the strip's
   inner line; chords of different squares on one line are disjoint, so each
   wall strip is at least about half empty.
2. Corners: each corner square [0,h]^2 is assigned to the horizontal or the
   vertical strip; the bound can only fail for the one square containing the
   corner point (h, h); the assignment follows that square's orientation; its
   excess is a convex quadratic maximised when pushed into the corner, giving
   gamma(h). No square reaches two corners (sqrt17 > 2h + sqrt2).
3. Total: frame void >= 2h(L - h) - 4 gamma exceeds V^2 - 17 at h = 49/80 with
   margin 0.0138.

## Reproduction

`python teams/team-b/runs/20260922-01/large-band/certify_frame.py` -> last line
`ALL CHECKS PASS` (< 1 s). Part A: main inequality in Fractions with rational
bounds on sqrt2 and sqrt3999; sqrt17 > 2h + sqrt2; sin 37.8 deg >= 49/80.
Part B: exact polygon clipping at 7 rational-rotation angles (864 cases)
matches the corner closed form and never exceeds its pushed-into-corner value
(a spot check; the continuum argument is the convexity proof). Part C: E1
control. `discover_*.py`: float exploration only.

## Adversarial checks

Attack first: the corner lemma (Lemma 6) — single exceptional square per
corner, the orientation-based assignment, the convexity step; then the
endpoint argument of the strip lemma (Lemma 5). Margin is only 0.0138.

## Coverage gained and exact remaining gap

Coverage row: TEAM-B-R01-FRAME | candidate | at L <= V every square meeting the
width-49/80 frame has tilt >= 37.8 deg (interior arbitrary); includes all tilts
>= 37.8 deg | any packing with a square of tilt < 37.8 deg meeting the frame
(includes E1).

Relation to HALFVOID (same mechanism, found independently by `struct-extremal`):
FRAME's corner accounting is sharper (37.8 deg vs ~41.96 deg; frame width
0.6125 vs ~0.6686).

What fails (exact obstructions):
- Accounting limit: any frame bound of this kind is <= 2h(L - h) with h at most
  the sine of the smallest frame tilt, so even perfect corners stop near
  36.56 deg; the per-unit-wall rate is attained by a floor row of equal-tilt
  squares spaced 1/cos a.
- Counts are out of reach from walls alone: one axis-parallel wall square lowers
  the bound by ~0.31 (up to 0.42 in a corner) against slack 0.0138 (0.75 even
  with all frame squares at 45 deg). E1's frame waste is ~2.50 of 4.86 (float);
  the rest is at interfaces between the tilted cluster and flat edges of
  axis-parallel squares. E1-like domains and "at most k large tilts" need
  interface waste along flat edges (sketched in the proof file, not proved).
