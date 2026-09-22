# Claim or experiment

- Claim ID / approach family: TEAM-B-R01-VOIDBUDGET, family B-STRUCT (second
  mechanism: void budget).
- Producer and immutable base commit: Team B worker `struct-void`, base
  `c91f22d`. Transcribed by the spawner from the worker's final reply (report
  `.md` writes blocked for subagents); spawner replay of the checker: VERDICT:
  PASS (11 s). Proof `VOID_BUDGET.tex` (5 pages, compiles).
- Status: candidate; internal adversary `struct-void-adv`: SOUND (cosmetic
  repairs R1-R3 in `../struct-void-adv/AUDIT.md`). G open; 4.5625 unchanged.
- Dependencies: the per-wall lemma of TEAM-B-R01-HALFVOID (internal adversary
  SOUND), re-proved in Remark 1 and used only for the k all-tilted walls. Input
  hashes (sha256) as quoted by the worker were of Windows CRLF working copies
  (c0e039ef..., 7d50ae64...); the committed LF bytes hash to
  `struct-extremal/e1v_certificate.json` e6198777246fc43d... and
  `lp-branch/e1_rational_at_V.json` 80517f416215e07a... (identical content).
- Domain: closed unit squares, interiors disjoint, contact allowed, arbitrary
  angles; tilt = distance of theta to (pi/2)Z; corollary at n = 17, L <= V.

## Statements (`VOID_BUDGET.tex`)

- Lemma 1 (corner triangle; new interface mechanism). X a unit square, e an
  edge, Delta the right triangle on e with axis-parallel legs lying across e
  from X. Any axis-parallel unit square K not overlapping X that enters Delta has
  its far corner inside Delta; K ∩ Delta is the corner rectangle and
  |K ∩ Delta| <= |Delta|/2 (sharp: equality with K's corner at the midpoint of
  e). No two such squares can both enter Delta.
- Lemma 2 (robust). Near-axis = tan(tilt) <= 1/64. Use Delta^- with base angles
  reduced by tau. If cos t + 4 sin tau < 1, at most one near-axis square enters
  Delta^-, covering at most beta = sin(min(2t + 2tau, pi/2))/8.
- Lemma 3 (mixed walls, every packing). void(T_b(h)) >= h g + sum d_i -
  2 sum tan t_i e_i (h - e_i/2); g = uncovered length at depth h, d_i = void
  under each square's shoulders. Exact to 1e-5 on three of E1V's walls.
- Theorem 4. L^2 - n >= sum(all-apex walls) psi + sum(other walls) MW + |U\T|
  - sum min(beta, |Delta^-\T|) - c_tilt; U = union of chosen triangles Delta^-,
  T = union of wall trapezoids, c_tilt = part of U\T covered by squares of
  tilt > tau. No disjointness hypothesis needed (overlaps only shrink |U\T|).
- Corollary 5 (excluded at L <= V). With h* = 0.6686, tan tau = 1/64,
  tan t0 = 3/4, v0 = 87831/819400, ve = 23782/102425: no 17-packing has both
  k walls whose width-h* strips contain only squares tilted >= 41.96 deg, and
  m1 + m2 disjoint clean triangles (owners tilted >= 36.87 deg) outside those
  k trapezoids (m2 of them met by no other square), with
  k psi(V,h*) + m1 v0 + m2 ve > V^2 - 17. With m2 = 0: (k, m1) needs
  (3, >=12), (2, >=23), (1, >=35), (0, >=46). Other walls and the interior may
  hold near-axis squares.

## Value on E1V and exact obstruction

Per-wall heights (7/10, h*, 3/4, h*): frame 2.72321 (actual 2.75426), 11 clean
triangles 0.81114 (actual 1.12919); total certified 3.53435 of 4.86124 (72.7%).
Unexplained 1.32688:

| Part | Amount | Why it cannot be forced |
|---|---|---|
| Right-wall shift loss (square 5) | 0.03105 | slack in Lemma 3's error term |
| Clean-triangle void above the half bound | 0.31805 | the 1/2 is sharp; E1V within 1.6% of it |
| Interfaces between tilted squares | 0.35099 | flush same-tilt contact makes it zero locally |
| Elsewhere | 0.62679 | ~0.50 (float) in two inner-corner pockets of the axis frame, near (1,1) between squares 6, 9 and near (L-1,1) between 12, 16 |

Needed next: forced void at an inner corner formed by two flat near-axis
edges; an interface lemma for tilted squares of different tilt (square 7
against 3 and 8, relative 13.57 deg).

E1 negative control (exact): E1V and the lp-branch rational packing have k = 0
and 8 qualifying clean triangles: 1.1075 vs required > 4.8612 (3 all-tilted
walls short of k = 3; 38 triangles short of k = 0).

## Reproduction

`python teams/team-b/runs/20260922-01/struct-void/check_void_budget.py` (repo
root; ~11-15 s) -> `VERDICT: PASS`. All decisions in Fractions. C1: algebra,
v0/ve, psi, thresholds. C2-C4: seeded randomized exact TESTS of Lemmas 1-3 (not
proofs): 652 axis and 511 near-axis squares entering triangles, all
uniqueness-predicted overlaps, 25 random packings for Lemma 3. C5-C6: Theorem 4
on E1V/E1R and exact void decomposition by inclusion-exclusion over 28
triangles. C7: negative control. `discovery/`: float only.

## Adversarial checks

Attack first: uniqueness step of Lemma 2 (box inclusion,
Delta_sigma ⊆ [-s,a] x [-s,b]); then Lemma 3's section-shift claim in the
non-apex band and its 2 sum |J| bookkeeping.

## Coverage row

TEAM-B-R01-VOIDBUDGET | candidate | packings with L <= V meeting Corollary 5's
condition: (k, m) >= (3,12), (2,23), (1,35), (0,46); other walls and interior
unrestricted | everything below thresholds, incl. all E1-like configurations
(E1: k = 0, m = 8) | `struct-void/VOID_BUDGET.tex`, `check_void_budget.py`.
