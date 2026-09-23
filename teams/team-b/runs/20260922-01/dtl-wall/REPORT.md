# REPORT — TEAM-B-R01-DTLWALL (container-aware line rules)

Provenance: transcribed by the Team B spawner from the worker's final reply
(report `.md` writes blocked for subagents). Spawner replay: `selftest_wall.py`
-> `SELFTEST: ALL CHECKS PASSED` (40 s); `controls_wall.py` -> `CONTROLS: ALL AS
EXPECTED` (8 s).

- Claim ID / family: TEAM-B-R01-DTLWALL / B-DTLC, container-aware line rules.
- Producer and base: worker `dtl-wall`; inputs read at `fdc4270` (`dtl-offset`
  at `66e9704`, plus `dtl-offset-adv`).
- Status: candidate. Internal adversary `dtl-wall-adv`: SOUND-WITH-REPAIR (minor):
  no unsound certification; Thm 3 strict-threshold direction needs a compactness
  step (true, verified); float-run wording overstated (title; statement (7)
  must say 'in these runs' and note that no float run reached U or V although
  E1 at U is R_wall-feasible). See `../dtl-wall-adv/AUDIT.md` (spawner replay of all
  six adversary checks: AGREE / NO RULE CERTIFIES OUTSIDE / ALL CONFIRMED / ALL
  PASS / ALL PASS / ALL FOUR WITNESSES SATISFY R1-R3). No configuration
  excluded; no bound changed.
- Domain: single-square statements hold for any tilt with 0 < fold < pi/4, any
  L >= 2 sqrt2, any position in [0,L]^2. Probe lines have normals (1,0), (0,1),
  (1,1), (1,-1); hypotheses are thresholds chi >= h or chi > h, with at most two
  lines. Closed squares, boundary contact allowed, interior chords vanish on
  supporting lines (STATUS correction 9).
- Dependencies: COUPLED window lemma (W); OFFSET Theorems 3 and 6 and
  Proposition 7 (both internally audited SOUND).

## Proved (WALL.tex: Theorems 3, 5, 6, 7, Corollary 4, Propositions 8, 10, Theorem 13)

- Thm 3 (what gets certified). A point p is certified for a tilted square
  c + R_theta Q by a container-aware threshold rule with <= 2 lines iff a
  minimal hypothesis set, intersected with Cont = [w/2, L - w/2]^2, lies in
  p + int R_theta Q. Minimal sets are plateau windows containing c: an L-inf
  ball of radius (cos a - sin a)/2 (axis pair), an L1 ball of radius sin a
  (diagonal pair), parallelograms (oblique pairs), the line through c (parallel
  lines).
- Cor 4. The certified set depends only on theta and the four wall gaps and is
  non-increasing in each gap; beyond explicit thresholds it equals the
  container-free int(Z ∪ D).
- Thm 5 (axis pair, closed form). It adds W_R(g) = int(Q ∩ (Q + g e1)) ∩
  {g - rho < x < rho} plus corner terms, only for gaps g < cos a - sin a; as
  g -> 0 the two tips running along the wall become certified.
- Thm 6 (diagonal pair). A square touching a wall (gap 0) is certified at every
  interior point.
- Thm 7 (general gaps). For any gap vector the certified set is an exact finite
  union of polygons (LP duality plus Fourier-Motzkin with strictness flags),
  implemented in `wall_core.py`.
- Prop 8 (exact). The whole tip facing a wall is certified at gap <= 23/20
  (theta_B) and <= 21/20 (theta_C).
- Prop 10. For E1's sign of square 5 the wall-side vertex stays certified while
  the square moves off the wall by less than cos a - sin a ~ 0.128.
- Remark 11. Arbitrary chord predicates are outside R_wall; they would be
  strictly stronger (every tilted square with a gap below cos a certified on its
  whole interior).

## Exact controls (Task 4)

All four `dtl-offset` witnesses satisfy R1-R3 but violate R_wall at two pairs,
each with an explicit rule re-verified from the definition: (5,16) via an
axis-pair wall rule (reproduces the adversary's counterexample) and (3,6) via an
oblique y + (1,1) (or y + (1,-1)) rule at left gap 0.937 (new). The (7,8)
overlap is not certified for both squares. Both exact packings at V (E1V and
`e1_rational_at_V`) satisfy R_wall.

## Float discovery only (Task 2)

| Run set | Final L per run |
|---|---|
| R_off control, same optimiser | 4.67081-4.67250 (4 runs; reproduces `dtl-offset`) |
| R_wall, all rule types | 4.67575-4.67681 (9 runs, all above V) |
| R_wall, axis+diagonal pairs only | 4.67569, 4.67625 |
| R_off optima repaired into R_wall at 4.6745 | infeasible (3 runs) |
| R_off with square 5 made solid | 4.67606, 4.67606, 4.67700 |
| R_off with square 3 made solid | 4.67569, 4.67569, 4.67606 |

The R_off gain from E1 uses exactly the two tip overlaps that container-aware
rules certify. At E1, R_wall keeps 21 of the 22 packing contacts (only (7,8)
relaxes); a local first-order analysis finds E1 locked, but also for R_off, so
it does not discriminate. The best exact R_wall configuration known in the class
is the packing at V. Note (spawner): the float optimiser did not reach E1's own
value U, which is R_wall-feasible, so the float runs are not evidence of a gap
above U.

## Task 3 (domain certificate): not delivered

Missing ingredient: a global treatment of all centre configurations — finitely
many combinatorial classes, each refuted by a Farkas certificate over an angle
box, plus a proof that the classes cover. Near E1, R_wall differs from the
packing problem only at the inward tips of tilted squares far from the walls.
The angle part (interval version of Thm 7) is routine; exact spot checks at
folds 35-42 deg show the facing tip is certified up to gaps of 1-5/4.

## Reproduction (from this directory; never -O)

    python selftest_wall.py            # SELFTEST: ALL CHECKS PASSED (~15-40 s); --brute 60: 1080 float points consistent
    python controls_wall.py            # REPRODUCED; VIOLATES R_wall [(3,6),(5,16)] x4; PACKING SATISFIES R_wall x2; CONTROLS: ALL AS EXPECTED
    python check_wall.py ../dtl-offset/witness_roff_tight_L467085.json --dump violations_tight_L467085.json
    python wall_table.py --tip ; python wall_table.py --folds

`discovery/` is float only, not part of any certificate. Every extracted rule is
re-verified by clipping the hypothesis polygon from Cont and checking its
vertices, with chords computed directly.

## Adversarial checks (attack first)

Thm 3 (quantifiers of container-aware validity, parallel-pair case); Thm 7 and
`wall_core` (completeness of the dual enumeration, strictness in
Fourier-Motzkin, the rule for omitting far walls); `check_wall.certify_point`;
whether the float search is representative (explores only near E1's arrangement).

## Coverage row

TEAM-B-R01-DTLWALL | candidate, not audited | nothing; exact: all four
`dtl-offset` R_off witnesses violate R_wall at (3,6) and (5,16); wall-certified
sets characterised (squares touching a wall fully certified; facing tips
certified up to gap 23/20 for theta_B) | unchanged; R_wall feasibility below U in
E1's class OPEN (float: none found, runs >= 4.67575 vs R_off 4.6708) |
`dtl-wall/WALL.tex`, `check_wall.py`, `claim.json`.
