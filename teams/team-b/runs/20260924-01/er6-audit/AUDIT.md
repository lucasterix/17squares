# AUDIT — master ER6 (centre-capacity exclusions), non-author audit

Auditor: Team B `er6-audit` (did not author ER6 or any master code).
Task: queue B-20260924-006 revision 1 (master `14a1856`, input `1184c11`).
Objects (read at `origin/main` = `14a1856`, byte copies in `inputs/`, never imported):
`research/master/new-routes-20260924/NEW_ROUTES.tex` (Theorem "Strip capacity of the
available-centre set", Corollary "A further finite coupling", Lemma "Guaranteed inner
obstacle", Theorem "Computed restricted exclusions"), `REPORT.md`, `TEAM_B_NEXT.md`,
`robust_erosion.py/_result.json`, `centre_capacity.py/_result.json`, `capacity_replay.json`,
`replay_capacity.py`, `line_capacity.py`, `line_comparison.json`, `inputs/e1v.json`.

Pinned construction: `inputs/e1v.json`, sha256 `80517f416215e07ae4202a28d53c9fdbb0f3e6d27ebf00de9d059d82ddbddc70`
(committed bytes at `1184c11`; identical to `research/master/open-search-20260923/control_packing_at_V.json`
at `eb7d432` and to Team B `teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json` at `532630f`).
The seven tilted indices are exactly S = {0,3,4,5,7,8,13}; the centres and the two frames in the
.tex table equal the JSON entries exactly; all 17 frames satisfy c^2+t^2 = 1 exactly (checked by
`er6_check.py`, function `load_e1v`).

## Verdicts

| # | Item | Verdict |
|---|------|---------|
| 1 | Lemma "Guaranteed inner obstacle" (side 15/16) | SOUND |
| 2 | Near-axis square contains axis core of side 64/65 | SOUND |
| 3 | Centre region: open Minkowski sums, container, open/closed conventions | SOUND (wording note) |
| 4 | Strip capacity theorem, greedy nu_b, phases | SOUND |
| 5 | Five bounds of 10, strip capacities 4,1,2,3 / 4,1,1,1,3 | SOUND (independently recomputed; every interval and greedy point equal) |
| 6 | Controls and mutations | SOUND (all controls pass; every mutation moves in the expected direction or is shown harmless) |
| 7 | Line comparison (two whole-container TI counts >= 11) | SOUND (exact values equal to master's rationals) |
| 8 | Scope | SOUND (no text claims an exhaustive reduction; E1 not excluded) |
| — | Corollary "A further finite coupling" (flow) | SOUND (proof checked; no numerical use yet) |

Conclusion: ER6 as stated in NEW_ROUTES.tex (Theorem "Computed restricted exclusions") is
correct. I found no counterexample and no load-bearing gap. The audit confirms only the
five restricted domains. It gives no global bound and no exhaustive cover.

## 1. Lemma "Guaranteed inner obstacle" — SOUND

Setting. Reference unit square: centre z0, frame u0=(c0,t0) with c0^2+t0^2=1, v0=(-t0,c0).
Actual unit square Q = z + R_theta [-1/2,1/2]^2 with frame u=(c,t)=(cos theta, sin theta),
v=(-t,c), so Q = { q : |u.(q-z)| <= 1/2 and |v.(q-z)| <= 1/2 } (because R_theta^T(q-z) =
(u.(q-z), v.(q-z))). The frame is unit because it is (cos theta, sin theta). Hypothesis:
|z_x-z0_x|, |z_y-z0_y| <= rho and |c-c0|, |t-t0| <= rho. Here some representative of the
actual frame modulo quarter turns is within rho. The lemma needs only one such representative.
Claim: the closed square K = { p : |u0.(p-z0)| <= a/2, |v0.(p-z0)| <= a/2 }, a = 1-8rho, lies in Q.

Proof (re-derived). Let p in K and n in {u,-u,v,-v}. Let n0 be the corresponding
reference normal in {u0,-u0,v0,-v0}: the same sign and the same letter. Then
n.(p-z) = n0.(p-z0) + (n-n0).(p-z0) + n.(z0-z).
(i) |n0.(p-z0)| <= a/2 by definition of K (all four sign cases are the same inequality).
(ii) ||n-n0||_inf <= rho: for n=±u it is max(|c-c0|,|t-t0|), and for n=±v the components
    are ∓(t-t0) and ±(c-c0). Also ||p-z0||_1 <= sqrt2 ||p-z0||_2 <= sqrt2 (a/sqrt2) = a, because
    the half-diagonal of K is a/sqrt2. Hence |(n-n0).(p-z0)| <= rho*a <= rho.
(iii) |n.(z0-z)| <= ||n||_1 ||z0-z||_inf <= sqrt2*rho <= 2rho. The text uses ||n||_1 <= 2,
    which is true and conservative. Here the unit-frame constraint is used: |c|+|t| <= sqrt2.
Sum: n.(p-z) <= a/2 + 3rho = 1/2 - rho < 1/2. Applied to all four n, this puts p in Q.
With rho=1/128, a = 15/16 exactly. The inclusion holds for every rho > 0 with a = 1-8rho > 0,
by the same computation. The inner square is fixed: it depends only on the reference. This is
what ER6 needs.
Margin (discovery-level float, not used): the sharp admissible side is about
(1-2sqrt2 rho)/(cos d+sin d) ≈ 0.967 with |d| ≈ 0.011, so 15/16 has slack of about 0.03.

## 2. Near-axis cores of side 64/65 — SOUND

Q is invariant under R_{pi/2}. So choose the representative theta in [-pi/4,pi/4]. The
unsigned tilt is |theta| <= 1/64 rad. The axis-parallel square [-s/2,s/2]^2 + z lies in Q iff
every corner (±s/2,±s/2) satisfies |u.w|,|v.w| <= 1/2. The maximum over corners is
(s/2)(|c|+|t|) = (s/2)(cos|theta| + sin|theta|). Since cos x <= 1 and sin x <= x for x >= 0,
cos|theta|+sin|theta| <= 1+|theta| <= 65/64. So s = 64/65 works. (Tex line 217 has the same
argument.) The cores of distinct squares, and the inner obstacles, are subsets of distinct
packed squares. Their interiors are therefore pairwise disjoint. Contacts are possible.

## 3. Centre region E_b — SOUND (one wording note)

* Exactness of (7). For convex bodies A, P with nonempty interior, int A + int P = int(A+P).
  The inclusion ⊆ holds because the left side is open and lies in A+P. For ⊇, take w in
  int(A+P) and c = a0+p0 with a0 in int A and p0 in int P. Then w' = w + eps(w-c) lies in A+P
  for small eps, so w' = a'+p'. Now w = (a'+eps a0)/(1+eps) + (p'+eps p0)/(1+eps), and each
  summand is interior. Since P = -P, the interiors of O and z+P meet iff z is in
  int(O+P). So the forbidden set is OPEN, and a centre on its boundary is a contact, which
  is allowed.
* Formula (8). I did not use (8). My code builds O+P as the exact convex hull of all 16 vertex
  sums (`er6_lib.minkowski`). `formula8_check` then verifies, for every obstacle in every
  case, that the support values in ±e_x, ±e_y, ±u, ±v equal (a(|c|+|t|)+b)/2 and
  (a+b(|c|+|t|))/2. It also verifies that every hull edge normal is parallel to one of these
  four directions, so the octagon equals the intersection of the eight half-planes.
* Container. A core lies in its unit square, which lies in [0,L]^2, which lies in [0,V]^2
  (L <= V, and the container is anchored at the origin as in PROBLEM.tex). Hence the core
  centre lies in [b/2, V-b/2]^2. The obstacles are placed absolutely, so the direction of
  enclosure is correct.
* Closed projections. E_b is a closed box minus finitely many open sets, so it is compact.
  E_b ∩ (closed strip) is compact, and its projection is compact: a finite union of closed
  intervals, possibly with points. Both of my methods keep points and segments. Method S
  tests every critical height individually. Method C keeps zero-area clip pieces. In all five
  ER6 cases there are no point components (out_main.json), and dropping every zero-area
  piece leaves every Y_k unchanged (er6_selftest part d). The counts therefore do not rest
  on degenerate components. The toy controls (item 6) show that the code does keep them
  when they matter.
* Wording note (not load-bearing). Tex line 269 says the cores are "disjoint ... disjoint
  from the inner obstacles". It should read "with pairwise disjoint interiors, and interiors
  disjoint from the inner obstacles". The computation already uses the correct (open)
  convention.

## 4. Strip capacity theorem — SOUND

The half-open strips I_k = [alpha+kb, alpha+(k+1)b) partition R, so each actual centre lies
in exactly one strip. Two axis-parallel b-squares have disjoint interiors iff |dx| >= b or
|dy| >= b. In one strip |dx| < b, so |dy| >= b. The heights lie in Y_k, which contains the
projection of E_b over the CLOSED strip, a superset of the projection over the half-open
strip. So the number of centres in the strip is at most nu_b(Y_k). Summing gives (9).
Replacing [.,.) by (.,.] changes nothing, because Y_k uses closed strips.
nu_b of a finite union of closed intervals: the greedy rule takes the least point, then
repeatedly the least point >= previous + b. Exchange lemma: if q_1 < ... < q_m are
b-separated in Y and g_1 < g_2 < ... are the greedy points, then g_j <= q_j for all j <= m.
Induction: g_1 = min Y <= q_1. If g_j <= q_j, then q_{j+1} >= q_j + b >= g_j + b and
q_{j+1} is in Y. The greedy point g_{j+1} is the least point of Y that is >= g_j + b, so
g_{j+1} <= q_{j+1}. So the greedy never runs out before any competitor, and the greedy count
is maximal. The minimum exists because Y is closed. Boundary equality (distance exactly b)
is allowed. `nu_bruteforce_check` certifies each computed count: the points lie in Y, are
b-separated, and nothing of Y lies at or above last+b.
Phases: alpha = 1/4 for r = 0,4,13, which gives 4 strips k=0..3 covering [1/4, 1089/260).
alpha = 0 for r = 5,8, which gives 5 strips k=0..4 covering [0, 320/65 = 64/13). Both
cover [32/65, V-32/65] = [0.4923.., 4.1833..]. My strip lists equal the master's exactly.
Every phase gives a valid bound, and the phase choice is free.

## 5. Independent recomputation of the five bounds — SOUND

This is my own kernel (`er6_lib.py`), with two projection methods that differ in mechanism:
* Method S (height sweep). The critical heights are y0, y1 and the height of every pairwise
  intersection of every edge line of every relevant octagon and the lines x=x0, x=x1. This
  is a superset of every height where the order of the slice endpoints {lo_j(y), hi_j(y),
  x0, x1} or the active set can change. On each open cell all endpoints are affine and
  their order is constant, so the coverage predicate is constant. The predicate is tested
  exactly at every critical height and at every cell midpoint. It asks whether the closed
  segment [x0,x1] is covered by the open slices. The chain test requires lo < cur < hi.
  Closedness is checked: an allowed cell with a forbidden endpoint raises an error.
* Method C (clipping). Start from the closed strip box. For each open octagon, replace each
  piece P by all nonempty P ∩ {n.z >= h} over its 8 rows. Clipping keeps the vertices and
  the crossing points of all vertex PAIRS, then takes an exact hull. This is robust for
  segments and points. Then project the pieces.
Results (`python er6_check.py main`): for all five cases, S == C on every strip, and both
equal the master's `robust_erosion_result.json` exactly: every projection interval
endpoint, every strip boundary and every greedy point.

| omitted r | alpha | strips | capacities | bound |
|---|---|---|---|---|
| 0 | 1/4 | 4 | 4,1,2,3 | 10 |
| 4 | 1/4 | 4 | 4,1,2,3 | 10 |
| 5 | 0 | 5 | 4,1,1,1,3 | 10 |
| 8 | 0 | 5 | 4,1,1,1,3 | 10 |
| 13 | 1/4 | 4 | 4,1,2,3 | 10 |

Each greedy height is realised by an explicit centre. The b-core at that centre is checked
against the actual inner obstacle squares with a separating-axis test (a predicate that does
not use the Minkowski hull) and against the container.
Kernel self-tests (`python er6_selftest.py`):
(a) S == C exactly on 300 random configurations built to be degenerate: 1/8-grid centres,
    Pythagorean frames, touching squares, and strip lines through vertices.
(b) Soundness probe: 799797 rational grid centres that are free by the separating-axis test
    all have heights inside the computed Y. Too small a Y is the dangerous direction.
(c) Float sanity grid (discovery only, labelled; not a certificate): 427472 free ER6 grid
    centres, all inside the exact Y_k.

## 6. Controls and mutations — SOUND

Controls (`python er6_check.py controls`):
* All seven full obstacles, b = 1 and b = 64/65: the ten E1V axis centres are admissible.
  They lie outside every open octagon and pass the separating-axis test and the container
  test. Over 20 phases alpha = k/20 each bound is >= 10 and each of the ten centres' heights
  lies in its strip's Y_k. At alpha = 0 both give 10 with capacities (4,1,1,1,3), as in
  `capacity_replay.json`. The minimum over phases is 10 for both b.
* ER6 obstacle sets: in all five cases the ten E1V axis centres are admissible b-core
  centres. So any valid bound must be >= 10, and every computed bound (all phases, all
  mutations) is >= 10.
* Slanted corridor 0<=x<=1, x<=y<=x+1 in [0,1]x[0,2]: the unit-square centre set is empty by
  both methods. The exact vertical line capacity is 1.
* Toy boundary cases (they show that the conventions matter and are implemented):
  - Point component. Container [0,3]x[0,1], obstacles [0,1]^2 and [2,3]x[0,1]: centre set
    {(3/2,1/2)}, capacity 1. Dropping degenerate pieces gives 0, and closing the forbidden
    sets gives 0. Both are unsafe mutations, and both change the result as expected.
  - Segment component. Container [0,3]x[0,2], obstacles of width 1 at both ends: centre set
    {3/2}x[1/2,3/2], capacity 2. Dropping degenerate pieces gives 0.
  - Strip-boundary segment at x = 3/2: both closed strips see it (capacity 2 each, a safe
    overcount). An open-strip projection loses it (0).
Mutations on the five ER6 cases (`python er6_check.py mutations`):
* Closing the open forbidden sets (contact forbidden; unsafe): capacities unchanged in all
  five cases. Harmless: no count depends on a contact.
* Open-strip projection (unsafe) and the other half-open convention: unchanged. The latter
  is unchanged by construction. So no count depends on a boundary column.
* Dropping point/segment pieces (unsafe): unchanged, and Y_k is unchanged as a set.
* Omitting one obstacle (safe; the bound can only rise): every result is >= 10. It rises to
  11–13 in 20 of 30 cases. It stays 10 in 10 cases, which are 7 distinct five-obstacle sets.
  Observation, recomputed by both methods in er6_selftest part e: {3,5,7,8,13},
  {3,4,5,7,13}, {3,4,5,7,8}, {0,3,5,7,13}, {0,3,4,5,7}, {0,3,4,7,8} with alpha = 1/4, and
  {0,3,4,7,13} with alpha = 0 give bound 10. Every such set contains labels 3 and 7. So in
  10 of the 30 omissions the sixth obstacle is not needed for the count. This is harmless
  for ER6 and suggests a strengthening that needs its own claim and audit. I do not promote
  it here.
* Enlarging rho (inner side 1-8rho; safe direction, the bound must be non-decreasing in
  rho): monotonicity is checked. Case 5 (alpha 0) rises to 11 already at rho = 1/112.
  Cases 0, 4 and 13 stay 10 up to rho = 1/64 and reach 11 at 1/48. Case 8 stays 10 through
  rho = 1/48. So rho = 1/128 is tight for case 5 at its phase and has slack elsewhere.
* Core side: b = 1 (unsafe for tilted near-axis squares) gives 10, and b = 63/64 (a weaker
  valid core) gives 10.
* Phase scan alpha = (k/20)b, k = 0..19: the minimum is 10 in every case and the maximum
  is 14–15. The bound depends on the phase, and the stated phases attain the minimum.
  Every phase is valid, and none gives less than 10, as the E1V control requires.

## 7. Line comparison — SOUND

The quantity is (1/b) ∫_0^V Σ_J floor(|J|/b) dx over the free vertical intervals J of
[0,V] minus the open inner obstacles, and likewise for its transpose. I computed it exactly
with my own code (`python er6_check.py lines`). The breakpoints are all vertex abscissae.
On each piece the gaps are affine: the chord ends are checked affine at midpoints, and the
order is fixed because the obstacles are disjoint. Each floor integral is split exactly at
the crossings with multiples of b. The inner obstacles are checked pairwise interior-disjoint
and inside [0,V]^2.

| r | vertical | horizontal | centre bound |
|---|---|---|---|
| 0 | 11.81332 | 12.42759 | 10 |
| 4 | 11.60803 | 12.08474 | 10 |
| 5 | 11.76488 | 12.42140 | 10 |
| 8 | 11.38468 | 11.98457 | 10 |
| 13 | 11.72448 | 12.35549 | 10 |

All ten exact rationals equal the master's `line_comparison.json` values, and all are >= 11.
So neither whole-container single-direction test excludes eleven cores, while the centre
bound gives 10. This comparison covers only those two tests, as the text states. It is not
a comparison with every RTI refinement.

## 8. Scope — SOUND

* NEW_ROUTES.tex lines 301–305 say "six spatial neighbourhoods, not a universal classification
  of packings". They also say that an exhaustive global cover "remains a separate unproved
  obligation".
* REPORT.md says "No universal reduction to these spatial neighbourhoods is asserted" and
  that the five domains "do not cover all six-obstacle configurations".
* TEAM_B_NEXT.md says "Do not claim all packings contain one of the six-obstacle
  neighbourhoods".
* STATUS.md says "No global bound or exhaustive spatial cover follows".
* The `robust_erosion_result.json` scope field makes the same restriction.
No inspected text claims otherwise.
E1 and E1V have seven tilted and ten near-axis squares. Each ER6 domain requires eleven
near-axis squares, so neither E1 nor any rotation or reflection of it lies in a domain. The
same holds for E1 at U, whose tilted centres are within about 1e-4 of E1V (the e1v.json note says
that E1V scales E1 by V/U). So E1 is not
excluded. In every domain the six perturbed squares have min(|c|,|t|) >= 0.5966 - 1/128 >
sin(1/64), so the tilt exceeds 1/64. Each domain therefore has exactly six exceptional tilts
and is disjoint from the F15 (at most 2), C14 (3) and CM9 (all <= 9 deg) domains, as REPORT
says. Wording nit: "six spatial neighbourhoods" means six per case, in five cases.

## Corollary "A further finite coupling" — SOUND

A centre lies in exactly one half-open cell I_k x J_l. Two centres in one cell differ by
less than b in both coordinates, so their cores would overlap. Hence each cell edge carries
at most 1. Its closed cell meets E_b because it contains the centre. The vertical and
horizontal strip loads are bounded by (9) and its transpose. So the centres define a
feasible integer flow of value N, and the maximum flow is >= N. The vertical and horizontal
phases may be chosen independently. No numerical gain is claimed in the text, and I
verified none.

## Replay (from this directory; Python 3.12 stdlib; never -O)

| command | expected final line | time |
|---|---|---|
| `python er6_check.py main` | `MAIN PASS: all five bounds = 10; own sweep == own clip == master intervals/greedy points` (caps 4,1,2,3 / 4,1,2,3 / 4,1,1,1,3 / 4,1,1,1,3 / 4,1,2,3) | ~2 s |
| `python er6_check.py controls` | `CONTROLS PASS` (min bound over 20 phases 10 for b=1 and 64/65; corridor empty, line capacity 1) | ~3 s |
| `python er6_check.py mutations` | `MUTATIONS PASS` | ~16 s |
| `python er6_check.py lines` | `LINES PASS` (five rows, `equal to master exact: True`) | ~1 s |
| `python er6_selftest.py` | `SELFTEST PASS` (300 random tests, 799797 SAT-free grid centres, float sanity 427472) | ~4 min |

Outputs: `out_main.json`, `out_controls.json`, `out_mutations.json`, `out_lines.json`,
`out_selftest.json`. Inputs: `inputs/` holds byte copies from `origin/main` (`14a1856`). The
checker verifies the e1v sha256. Master JSONs are read only for comparison.
NEW_ROUTES.tex compiles with pdflatex (MiKTeX, 5 pages, no warnings), built in a temp dir.

## Remaining gaps (not defects of ER6)

* ER6 excludes five explicit spatial neighbourhoods only. A reduction from all packings to
  such neighbourhoods is absent. This gap is stated correctly in every master text.
* Both kernels are mine, and they agree with the master's two kernels. The analytic steps
  (items 1–4) are proved above, independently of the arithmetic.
* The five-obstacle and larger-rho observations are computed but not promoted.
