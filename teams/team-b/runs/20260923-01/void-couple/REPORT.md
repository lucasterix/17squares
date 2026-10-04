# REPORT — TEAM-B-R02-TRANSINT (transversal integrality)

Provenance: transcribed by the Team B spawner from the worker's final reply
(report `.md` writes blocked for subagents). Spawner replay:
`python teams/team-b/runs/20260923-01/void-couple/check_ti.py` -> `VERDICT: PASS`
(51 s). Proof `TI.tex` (6 pages; build products not committed).

- Claim ID / family: TEAM-B-R02-TRANSINT, family B-STRUCT void budget (coupling
  across contacts).
- Producer / base: Team B worker `void-couple`, run 20260923-01, base `4ea6138`.
- Status: candidate. Internal adversary `void-couple-adv`: Theorem 1 and
  Corollary 2 SOUND, all E1V/E1R numbers reproduced independently; wording
  repairs R1-R5; the claim that excluding E1's neighbourhood 'reduces to a
  first-order question' is OVERSTATED (conjectural next step only: the fault-line
  capacity is flat along the 13/4 flex at L = U). See `../void-couple-adv/AUDIT.md`.
- Domain: Theorem 1 and Corollary 2 — every admissible packing of any number of
  unit squares in [0,L]^2 and any subfamily F with an exactly common orientation
  (mod pi/2); boundary contact allowed; interiors disjoint. The E1V/E1R
  propositions concern only those exact rational packings at L = V and their
  exact flexed copies.

## Statement

d is an edge direction of F, n = d-perp, l_w = {n.z = w}. H is empty or a closed
half-plane {d.z <= h} or {d.z >= h} whose boundary line meets no F-interior.
Obstacle set O = (R^2 \ (0,L)^2) ∪ (squares not in F) ∪ H. For all w outside a
finite set, every component sigma of l_w \ O has uncovered length
|sigma| - n_F(sigma) with n_F(sigma) <= floor|sigma|. Hence
void({z in (0,L)^2 \ H : w1 < n.z < w2}) >= int_{w1}^{w2} sum_sigma frac|sigma| dw,
with equality iff every component is saturated. Corollary 2 (capacity form):
#{X in F : X not in H} <= cap_d = int sum_sigma floor|sigma| dw, and the slack
cap_d - #F equals void minus certificate, which is >= 0 on every packing. A domain
is excluded exactly when the slack is negative on all of it. The bound depends only
on L and the squares outside F, so it is invariant under any motion of F that
keeps each square's orientation fixed (repair R2: rotating F changes d and the
certificate). With
F = all squares it reduces to Fact 3 of the blocked B-DTL family; the new part is
cutting each line at the other squares.

Dependencies: none in the proofs. Compared only: VOIDBUDGET, VOID2 (candidates).
Cited: MINRED.

## Proof (TI.tex)

Unit chords: X in F is {m <= n.z <= m+1, m' <= d.z <= m'+1}; for m < w < m+1,
int X ∩ l_w is an open segment of length exactly 1. The chord avoids O (int X in
(0,L)^2; a point of int X in another closed square would give overlapping
interiors; the cut line misses int X by hypothesis), so it lies in one component.
Chords of distinct F-squares are disjoint and non-F squares lie in O, so the
covered length of a component is n_F(sigma) <= floor|sigma|. Fubini in (t, w)
gives the area statement; each F-square has n-width exactly 1, giving the
capacity form.

## Results on E1V (exact; E1R agrees to 1e-5; certified <= actual on every piece; pieces' actual voids sum to exactly V^2 - 17)

| Certificate (information used) | Certified | Share of 4.86124 | Slack |
|---|---|---|---|
| six squares at 50.195 deg (13, 3, 4, 8, 5, 0), lines along u | 3.47510 | 71.49% | 1.38613 |
| same six, lines along u-perp | 3.85183 | 79.24% | 1.00941 |
| ten axis squares, horizontal lines | 4.22604 | 86.93% | 0.63519 |
| ten axis squares, vertical lines | 4.82325 | 99.22% | 0.037985 |
| axis vertical after sliding 13 to touch 9 | 4.860849 | 99.992% | 0.000386 |
| axis family with a fault line between the bottom row and the rest | 4.860903 | 99.9932% | 0.000332 |
| pure measurement, all 17 positions (every square an obstacle) | 4.82954 | 99.35% | — |
| VOID2 (comparison) | 4.13208 | 85.00% | — |

Flex: square 13 slides along u by t in [-0.024070, 0.024015], square 4 by
t in [-0.024015, 0.023177] (exact endpoints, both ends admissible); each has
exactly two contacts with antipodal normals (MINRED (c) permits this; it does not
make them pinned). The certificates of the six same-orientation squares are
exactly equal on all flexed copies. Unflexed, the axis-vertical loss is the floor
slot under 13 between 9 and 12; after the flex all 31 unsaturated pieces are
slivers from E1V's inflation from U to V. Exact probe (four motions, not coverage):
shrinking L by eps and translating the seven tilted squares drives the fault-line
capacity below 10 (-0.00037 at eps = 1e-4, ~ -0.0067 at 1e-3): only finitely many
configurations excluded; vertical-only capacity stays above 10. No natural
coupling lemma was refuted (the corner-triangle half-fill with same-orientation
truncation appears true; not certified either way).

## How far the void route is from a robust exclusion near E1

1. "Certified fraction of E1V's void" is mis-specified: a pure measurement already
   reaches 99.35%, and every valid certificate is <= L^2 - 17 on every actual
   packing. An exclusion needs a bound computed on a whole DOMAIN that exceeds
   L^2 - 17.
2. E1 is TI-tight (slack 0 up to inflation after the flex or with the fault line;
   at L = U only numerical 60-digit evidence, repair R3). A natural next step
   (CONJECTURAL, not a proved reduction — repair R5) is to study how the capacity
   varies when the seven tilted squares move with L < U; the fault-line capacity is
   flat along the 13/4 flex at L = U, so first-order variation alone does not
   settle a neighbourhood.
3. TI needs an exactly common orientation; a robust version for nearly common
   orientations is missing.
4. Globally TI yields no count-level feature (frac|sigma| has no lower bound); for
   E1 the count-level void route stays at VOID2's 2.78 of the required 4.86.
5. A straight fault line is positional information and need not exist near E1.

## Reproduction

`python teams/team-b/runs/20260923-01/void-couple/check_ti.py` -> `VERDICT: PASS`
(~50 s; Fractions; stdlib; never -O). C1 all classes and both directions on E1V
and E1R (unit chords, no chord crossing a component end, n <= floor|sigma| on every
piece, certified <= actual, Σ actual = V^2 - 17 exactly, slack >= 0); C2 pure
measurement; C3 exact flex; C4 fault line; C5 60 random mixed-orientation packings
(232 runs, 12,980 pieces, 431 saturated family pieces, 108 cut runs, no violation;
tests, not proofs); C6 exact probe. Inputs (sha256 of committed bytes): E1V at
`8788a6b` e6198777..., E1R at `532630f` 80517f41.... `discovery/`: floats only.

## Adversarial checks

Negative control: slack >= 0 on E1V and E1R (nothing about E1 excluded; same for
rotations/reflections). The C6 probe excludes only exact configurations at L < V;
E1V is not among them. Attack first: (1) Theorem 1(a) with chords ending exactly
at an obstacle (flush contacts) and the cut hypothesis; (2) kernel breakpoints,
incl. cut crossings with obstacle edges, and the constant-structure assertion;
(3) the "inflation sliver" criterion in C3.

## Coverage row

TEAM-B-R02-TRANSINT | candidate, not audited | excludes no domain of positive
measure (C6 probe: finitely many configurations) | observation: the
configuration-level "certified fraction of E1V" metric (pure-measurement baseline
99.35%); E1 is TI-tight after the flex (slack 0.000386) or with a fault line
(0.000332) | `void-couple/TI.tex`, `check_ti.py`.

Remaining gap: (a) whether every perturbation of the seven tilted squares with
L < U drives a TI capacity below the count it must hold (first-order question at
E1, open); (b) robust TI for nearly common orientations; (c) no count-level form;
(d) the fault line is positional information. G unchanged.
