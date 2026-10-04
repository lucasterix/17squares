# Internal adversarial audit: TEAM-B-R01-FRAME

- Auditor: Team B worker `large-band-adv` (not the author). Producer
  `large-band`, evidence at Team B commit `f20a049` (base `c91f22d`).
  sha256: `FRAME_THEOREM.tex` e0b7e28c…a13f, `FRAME_THEOREM_part2.tex`
  b4f9a549…702e, `certify_frame.py` f2343b3e…dad2.
- Auditor code: `adv_frame_check.py` (stdlib; Fraction plus an exact field
  Q(sqrt2) for 45-degree cases; imports no producer code) and
  `discovery_corner_float.py` (FLOAT DISCOVERY ONLY, labelled).
- Result: **no counterexample to any item. The theorem and the corollary are SOUND.**
  Four cosmetic repairs (none changes a statement or the margin). The certified
  margin is Phi(V) = -0.0138319847... (enclosure width < 1e-10). One optional
  sharpening (gamma -> gamma*, margin 0.0181) is proposed but NOT proved.

| Item | Verdict |
|---|---|
| 1. Corner lemma (Lemma 6), uniqueness, assignment rule, convexity, gamma | SOUND |
| 2. Strip lemma (Lemma 5), caps (Lemma 3), chords (Lemma 4) | SOUND |
| 3. Accounting / decomposition / comparison with L^2 - 17 | SOUND |
| 4. Exact arithmetic (Phi(V) < 0, sqrt17 > 2h+sqrt2, sin 37.8 deg > 49/80) | SOUND (re-certified independently) |
| 5. Counterexample search / E1 controls | none found; E1, E1V, E1-rational-at-V all OUTSIDE the domain |
| 6. Consistency with HALFVOID | consistent; FRAME domain strictly contains HALFVOID domain at L <= V |
| Presentation | SOUND-WITH-REPAIR (cosmetic, R1-R4) |

## 1. Corner lemma (Lemma 6)

Recomputed from scratch in the notation v_B, v_L = v_B + f, e = (c,s),
f = (-s,c), s >= c = sin a >= h, u = h - y_B, t = h - x_L.

- *At most one exceptional square per corner.* Interiors are disjoint, so at most
  one square has P_BL in its interior. A square with P_BL on its boundary (vertex
  or edge point), or two squares sharing P_BL on their boundaries, are *not*
  exceptional: Lemma 5 only needs the endpoints of Lambda outside the open
  squares. Tested exactly (Part C: 420 placements with a vertex or edge point
  snapped exactly onto a corner point, all 16 assignments). A square cannot hold
  two corner points (diameter sqrt2 < L - 2h); tested.
- *Assignment rule.* Well defined for every phi in (0, pi/2) (phi = 0 is
  excluded by sin a >= h > 0). At phi = pi/4 exactly both assignments are
  valid (diagonal reflection); checked exactly in Q(sqrt2) (600 trials, both
  assignments, max excess 0.0244981 = G(A) at 45 deg). The rule is *necessary*:
  with the wrong assignment the excess reaches 0.04223 > gamma = 0.02556 (exact
  witness in Part C; float max 0.042232 at phi = 52.23 deg, u = t = h). My
  encoding of sigma_k (BL: H, BR: V, TR: H, TL: V for phi >= pi/4) matches the
  text; tested at all four corners.
- *Geometry.* y_L = h - u + c >= h always (u <= h <= c), and x_B = h - t + s > h
  always (s >= 1/sqrt2 > h >= t): for phi >= pi/4 the lowest vertex is *always*
  outside the corner square and the leftmost vertex always above y = h, so the
  "lowest vertex outside the corner square" case is the generic case and is
  covered. Touching the other wall is u = h or t = h, included.
- *Closed form.* Re-derived: Q cap S_b = bottom cap (area u^2/(2sc), chord u/(sc)),
  Q cap R_l = left cap minus its part below y = h (area (c/s)(t-t1)^2/2,
  t1 = (c-u)s/c), chord (c-u) + ts/c; expansion gives exactly the producer's
  G(r,t); quadratic part (c/(2s)) r^2 + t r + (s/(2c)) t^2 = PSD square. Triangle
  P = conv{A,B,C}; nonemptiness (c-h)s/c <= h is *equivalent* to u(C) <= h, so
  G(B), G(C) <= 0 via formula (i). G(A) = ((c-h)/(2c)) D, D = h(c+s) - sc,
  verified symbolically and by clipping.
- *Exact tests.* Part B: 16,779 admissible placements (194 Pythagorean angles
  with h <= c <= s, 14x14 grid in (0,h]^2 including u = h, t = h, u,t = h/97):
  clipping == closed form in every case; E <= max(0, G(A)) always; max E =
  0.0244786 at u = t = h, c = 0.70702. 45 deg exactly in Q(sqrt2): 89 placements,
  clipping == closed form, max = G(A) = 0.02449811.
- *gamma.* Recomputed: gamma(49/80) = 0.0255575388147060...; bound G(A) <= gamma
  correct (both factor bounds nonnegative, (c-h)/(2c) <= (1-h sqrt2)/2 since
  c <= 1/sqrt2, sc >= h sqrt(1-h^2) since c sqrt(1-c^2) increases on [h, 1/sqrt2]).

## 2. Strip lemma (Lemma 5), caps, chords

- Lemma 3: the constraints p, q <= 1 are inactive for tau <= min(s,c); sections
  [x_v - tau's/c, x_v + tau'c/s] are homothetic about v, hence nested. SOUND.
- Lemma 4 (chords) and STATUS Correction 9: the summed chords are closed chords
  of squares with positive tilt only; a horizontal/vertical line misses the
  interior of such a square iff it touches it in one vertex (length 0). Axis
  squares (which can have an edge on y = h) are inside [h,L-h]^2 by hypothesis
  and are not in the sum. No open/closed issue.
- Lemma 5: line y = h meets int Q when y_v < h (h < y_v + s + c since
  s + c >= 1 > h); endpoint case analysis complete (p < q, p, q not in
  (alpha-, alpha+) leaves only containment or disjoint interiors); nesting puts
  the whole cap on one side. Squares whose cap would cross a strip end below the
  line must contain that end (a corner point) in their interior, i.e. are the
  corner square. Squares meeting the frame only in the corner square: their cap
  lies in the corner square and is charged to the strip owning it (with its
  chord on that strip's inner line), via the left cap if the corner square is
  given to the vertical strip. Exact random test (Part C): 1,236 squares with no
  corner point in the interior (random position, near corners, degenerate
  snaps, pushed into two walls), two random assignments each, all four
  regions: excess <= 0 every time.

## 3. Accounting

For all 16 assignments the four rectangles tile F_h (area 4h(L-h)) and the
inner sides total 4L - 4h (checked exactly). Every endpoint of every Lambda is on
the outer boundary or a corner point. Every square with positive frame area is
either corner-free (Lemma 5, four regions) or the unique corner square of one
corner (Lemma 6 with the rule; it meets no other region: checked, other regions
have exactly 0 excess). This is exhaustive; with chord disjointness it gives
frame coverage <= (h/2)(4L-4h) + 4 gamma, uncovered frame >= 2h(L-h) - 4 gamma,
and uncovered frame <= L^2 - N. Q not in [h,L-h]^2 <=> area(Q cap F_h) > 0
(Q is the closure of its interior). Phi'(L) = 2(L-h) > 0, L >= sqrt17 > 2h+sqrt2.
No double counting.

## 4. Arithmetic (independent)

isqrt enclosures at 10^-40 (a^2 <= nD^2 < (a+1)^2): gamma in
[0.025557538815, 0.025557538815], Phi(V) = V^2 - 17 - 2h(V-h) + 4 gamma in
[-0.0138319847, -0.0138319847]; certified -0.0139 < Phi(V) < -0.0138.
Upper bound uses gamma's upper enclosure (factor 1 with sqrt2 lower, factor 2
with sqrt2 upper and sqrt3999 lower; both factors certified > 0). Explicit form
h + sqrt(17 - h^2 - 4 gamma) = 4.67730... > V certified. sin 37.8 deg: pi lower
bound from Machin with alternating atan bounds (width < 1e-30); x_lo = 0.21 pi_lo;
sin x >= T7(x) for all x >= 0 (seven integrations of cos <= 1) and sin increasing
on [0, pi/2] give sin 37.8 deg >= 0.612906989 > 0.6125. (arcsin(49/80) =
37.7705 deg.) The producer's rational bounds are looser (margin 0.013796) but in
the correct directions.

## 5. Counterexample attempts and negative controls

No counterexample can exist unless one of the two per-square inequalities fails;
both are proved and survived the exact stress tests above. Structured attempts
(Part F, exact): F1, h = 3/5, eight squares of fold tilt arcsin(3/5) in
[0,39/10]^2 forming C4-symmetric staircase rows with corner squares pushed into
the corners, admissible (SAT exact): frame void = 99/25 = 2h(L-h) *exactly*, so
the main term 2h(L-h) of the frame-void inequality is attained by an actual
admissible frame, i.e. that inequality is sharp up to the corner term 4 gamma
(0.112 at h = 3/5). F2, 18 squares at
45 deg in [0, 7/sqrt2]^2 (exact in Q(sqrt2)): L^2 - N = 6.5 >= 2h(L-h) = 6
(h = 1/sqrt2, gamma = 0) and frame void at h = 49/80 >= bound.
Negative controls (exact): E1 (60-digit), E1V, E1-rational-at-V: squares
meeting F_{49/80} are 0,1,2,5,6,7,9,10,11,12,14,15,16; those with
sin(fold tilt) < 49/80 are 1,2,6,7,9,10,11,12,14,15,16 (10 near-axis squares and
square 7 at 36.62 deg). All three are outside the domain (the domain is
invariant under the symmetries of the square). All three violate the general
inequality (L^2 - 17 = 4.8612 < 4.8751), as they must.

## 6. HALFVOID comparison

HALFVOID's hypothesis at h1 in (h0, 1/sqrt2], h0 = 0.66851 > 49/80: squares
meeting the open frame {dist < h1} (equivalently Q not in [h1, L-h1]^2) have
sin >= h1. Since F_{49/80} is inside F_{h1} and h1 > 49/80, HALFVOID's domain is
contained in FRAME's; strictly (a frame square of fold tilt 38 deg is allowed by
FRAME only). Both assert emptiness at L <= V: consistent. At L = V, h = 49/80
FRAME's bound 4.8751 exceeds HALFVOID's 4.5385 (both lower bounds for L^2 - N;
no conflict). HALFVOID's remark that the corner loss "is not obviously
improvable" was explicitly heuristic; FRAME improves it via assignment-based
rectangles instead of 45-degree trapezoids. No red flag.

## Repairs (cosmetic)

- R1. `FRAME_THEOREM_part2.tex` line 132 contains a literal CR byte (0x0D) where
  `\r` of `\ref{lem:ratio}` should be; write `Lemma~\ref{lem:ratio}`.
- R2. `certify_frame.py` checks p'(x) > 0 only at x_lo, which does not prove
  monotonicity; not needed (sin x >= sin x_lo >= T7(x_lo)); or note
  p'(x) >= 1 - x^2/2 > 0 on [0,1].
- R3. Corollary proof says margin 0.0137; certified value is 0.01383 (0.01379
  with the producer's bounds).
- R4. `certify_frame.py` docstring calls the corner closed form "Lemma 4's"; it is
  Lemma 6.

## Optional sharpening (not proved)

Float discovery: G(A)(c) is increasing on [h, 1/sqrt2] at h = 49/80, so the corner
constant could be gamma* = (1 - h sqrt2)(h sqrt2 - 1/2)/2 = 0.0244981 (attained,
45 deg pushed into the corner), giving margin 0.01807. Needs a proof of the
monotonicity; the theorem as stated does not depend on it.

## Replay

    python teams/team-b/runs/20260922-01/large-band-adv/adv_frame_check.py
    # about 60 s; last line: ADV VERDICT: PASS
    python teams/team-b/runs/20260922-01/large-band-adv/discovery_corner_float.py
    # float discovery only

## Remaining gap (unchanged)

FRAME says nothing about packings with a frame square of fold tilt < 37.8 deg
(contains E1 and every E1-like multiset). The main term is attained at h = 3/5
(F1); if the analogous staircase exists at h = 49/80, frame accounting alone can
gain at most the corner term 4 gamma (about 0.10) over the present bound.
