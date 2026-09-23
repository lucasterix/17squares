# TEAM-B-R01-VOID2: void budget II (inner corners, sealed pockets, different-tilt contacts)

Provenance: transcribed verbatim by the Team B spawner from the worker's final
reply (report `.md` writes are blocked for subagents). Spawner replay of
`check_void2.py`: `VERDICT: PASS` (14.9 s). Proof `VOID2.tex` (9 pages, compiles).

- Claim ID / family: TEAM-B-R01-VOID2, B-STRUCT void budget.
- Producer / base: worker `struct-void2` (launched mid-run, interrupted by the
  usage limit, resumed from `checkpoint.json`). Base c91f22d; inputs read at 1bd5e87.
- Status: candidate. Internal adversary `struct-void2-adv`: SOUND-WITH-REPAIR
  — Theorem 3 (i)/(ii) false as stated (missing hypothesis that entering
  squares are interior-disjoint from R1, R2 and that the holders of R1, R2 stay
  off the box; exact counterexample); repaired without changing any constant,
  threshold or E1V figure. See `../struct-void2-adv/AUDIT.md`.
- Domain: admissible packings of closed unit squares in [0,L]^2; boundary
  contact allowed; tilt = dist(theta, (pi/2)Z). Orientation phi in (0, pi/2)
  measured in a corner frame (a rigid motion, possibly with a reflection).
  Corollary 8: n = 17 and L <= V = 11689/2500.

Corrections made on resume (relative to the pre-interruption draft): the
constant kappa is 537289/2867200 ~ 0.187392 (not 1291163/6881280); threshold
entry k=2, c=1 needs 21 triangles (not 22); a test that checked nothing
(`clip()` returned the whole polygon for an empty clipping region) was replaced
by an exact sweep with 0 violations (E1V numbers unaffected).

## Exact statements (full quantifiers in `claim.json` and `VOID2.tex`)

- Lemma 1 (inner corner). Setting: R1 = [-w1,0] x [beta,p] and
  R2 = [alpha,q] x [-w2,0] lie in obstacles. Hypotheses: (a) p >= cos phi1 and
  q >= sin phi2; (b) alpha <= sin phi1 and beta <= cos phi2; (c)
  beta tan phi2 <= w1 and alpha cot phi1 <= w2; (d) alpha + beta < 1.
  Conclusion: every square with orientation phi in [phi1, phi2] that is
  interior-disjoint from R1, R2 and meets the box (alpha,q) x (beta,p) satisfies
  min n(phi).u >= sin phi cos phi (it stays behind its "ladder" line).
- Lemma 2 (window). Tri(phi1) ∩ Tri(phi2) ⊆ Tri(phi) for every phi between
  them; |K0(t0)| = S^2 C/(S + C).
- Theorem 3. K = Tri(phi1) ∩ Tri(phi2) ∩ {x > alpha, y > beta} is empty of
  squares whenever every square meeting it has orientation in the window.
  (U) Unsigned window [t0, pi/2 - t0]: region K0(t0), sharp as a region (two
  ladder configurations leave exactly K0 empty in common). (S) Single
  orientation phi: |K| = (1/2) s c (1 - alpha/s - beta/c)_+^2 >=
  (1/4) sin 2phi - alpha c - beta s; (1/4) sin 2phi is the exact least void of
  the box (0, sin phi) x (0, cos phi) (one ladder square). Without a tilt bound
  nothing is forced (an axis-parallel square fills the corner).
- Lemma 4 (sealed pocket). If |R| + (1/4) sum |O_j|^2 < 1, squares outside the
  obstacle set cover at most (1/4) sum |O_j|^2 of R (openings O_j of length < 1).
- Corollary 5 (interface pocket). void(Pi) >= F + (g/2)(a + b(cos delta -
  sin delta)) - g^2/2 with F = ab(sin delta + cos delta)/2 - (a^2 + b^2)/4 and
  max over b of F = (1/4) a^2 sin 2delta. Sharp.
- Corollary 6 (vertex-edge contact). Gap g <= 1/100, relative tilt theta, foot
  at distances a± from the edge ends: void of the two contact pockets >=
  (1/4) sin 2theta (min(a+, 7/10)^2 + min(a-, 7/10)^2) - g >=
  (49/400) sin 2theta - g; >= (1/8) sin 2theta - g near central contact;
  (1/8) sin 2theta attained. No assumption on other squares.
- Theorem 7 (charging). L^2 - n >= sum(wall bounds) + sum_k (|P_k| -
  min(c_k, |P_k|)); each point charged to the first region containing it; all
  regions in [0,L]^2; untouched triangles pay nothing (VOIDBUDGET adversary
  repair).
- Corollary 8 (excluded at L <= V). No admissible 17-packing has
  k psi* + m1 v0 + m2 ve + c kappa + c_s kappa_s + l_c pi_c + sum(pocket bounds)
  > V^2 - 17, with kappa = 537289/2867200, kappa_s = 537289/2457600,
  pi_c = 583/5000. Least m1 by (k, c), c in {0, 1, 2, 4, 6, 8, 10}:

  | k | least m1 |
  |---|---|
  | 0 | 46, 44, 42, 39, 35, 32, 28 |
  | 1 | 35, 33, 31, 28, 24, 21, 17 |
  | 2 | 23, 21, 20, 16, 13, 9, 6 |
  | 3 | 12, 10, 8, 5, 1, 0, 0 |

Dependencies: VOIDBUDGET Lemmas 2 and 3, Remark 1, Theorem 4 and Corollary 5
(candidate; internal adversary SOUND with repairs R1-R3), used only for walls
and clean triangles, never inside Lemmas 1-6.

## Proof or certified construction

All in `VOID2.tex`. Lemma 1: separating-axis case analysis over 8 + 8 lines,
reduced to four combinations. Lemma 2: phi -> x/sin phi + y/cos phi is convex.
Lemma 4: chords shorter than 1 cut corner caps of area <= |gamma|^2/4; the rest
of the square is convex and misses the boundary of R, and the area condition
prevents it from lying inside R (union bound). Corollaries 5 and 6: explicit
algebra; Lemma 4's hypotheses hold for a <= 7/10 and g <= 1/100. Theorem 7:
first-region charging over disjoint pieces inside [0,L]^2.

## E1V breakdown (each piece certified <= its exact actual void; E1R agrees to 1e-5)

| Region | Certified | Actual void |
|---|---|---|
| 4 wall trapezoids | 2.72321 | 2.75426 |
| 11 clean triangles | 0.81520 | 1.12919 |
| 2 corners | 0.39797 | 0.39797 |
| 5 pockets | 0.19570 | 0.31212 |
| Total | 4.13208 (85.00% of 4.86124) | 4.59354 |

The six ~39.8 deg squares of E1V (0, 3, 4, 5, 8, 13) share one signed angle
(50.195 deg), so each E1V corner forces the full ladder triangle (0.24588)
rather than the unsigned region (0.22352).

## Reproduction

`python teams/team-b/runs/20260922-01/struct-void2/check_void2.py` -> `VERDICT:
PASS` (15-30 s, exact fractions). C1: window algebra, kappa and kappa_s, both
sharpness configurations. C2: exact sweep of all translates: 3754 non-empty
cases, 64 with equality, 509 tight, 0 violations (tests, not proofs). C3: Lemma
4 cap inequality: 182 intruders, 65 near equality, 0 violations. C4/C5: E1V/E1R
accounting. C6: Corollaries 5 and 6: sharp configurations (3/50, 3/25) and a
3960-case grid. C7: threshold table, contact enumeration, negative control.
Inputs hashed on committed bytes at 1bd5e87: `struct-extremal/e1v_certificate.json`
e6198777..., `lp-branch/e1_rational_at_V.json` 80517f41.... Discovery (not
evidence): `explore_greedy2.py` (~7 min, 4.1320772), `remaining_float2.py`.

## Adversarial checks

Negative control: E1V and E1R have no all-apex walls, 6 half-filled and 2
untouched clean triangles, 2 same-orientation corners and 7 qualifying
contacts; even summing every feature's value with overlaps gives 2.77519 <
4.86124, so both lie outside every excluded domain. Attack first: (1) Lemma 1
cases (1a)&(2h) and (1h)&(2a), corners with slits; (2) the Lemma 4 component
argument; (3) the constants in Corollary 6; (4) that exactly squares 3,13 and
4,13 enter the E1V corner boxes (asserted exactly by the checker).

## Coverage gained and exact remaining gap

| Result | Status | Exact domain removed | Remaining complement | Evidence |
|---|---|---|---|---|
| TEAM-B-R01-VOID2 | candidate, not audited | at L <= V: VOIDBUDGET Corollary 5 domains widened by clean inner corners (0.18739 each; 0.21862 same-orientation) and qualifying contacts (>= 0.1166 each), e.g. (k=3, c=8) or (k=2, c=10, m1 >= 6); certifies 85.00% of E1V's void | everything below the thresholds, including E1 (feature sum 2.78 of the required 4.86) | `struct-void2/VOID2.tex`, `check_void2.py`, `claim.json` |

Remaining gap on E1V, 0.72916 = wall slack 0.03105 + triangle slack 0.31399
(sharp-constant loss) + pocket slack 0.11643 (0.0755 in pocket 10|7) + void in
no region 0.26770. About 0.19 of the last term (float) lies between
same-orientation squares; flush equal-orientation contact leaves zero void, so
no local lemma can force it. ~0.06 is in flat-to-tilted gaps (incl. under the
interior flat edge of square 10), 0.015 in the slit between flat squares 15 and
6. Conclusion: local lemmas of this kind cannot reach 100% on E1; excluding
E1's neighbourhood below U needs a mechanism coupling several contacts (e.g.
contact-graph rigidity). Pockets bounded by many squares would certify almost
everything only by restating the actual void, so they were not used. Open: the
least corner void under the unsigned hypothesis; a coupling/rigidity mechanism.
G remains open.
