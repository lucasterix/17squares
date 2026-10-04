# Internal adversarial audit: TEAM-B-R01-LPSUPPORT

- Auditor: Team B worker `lp-branch-adv` (not the author). Producer `lp-branch`,
  evidence at Team B commit `532630f` (base `c91f22d`). Auditor code does not
  import the producer's `exact_core.py`.
- Provenance: transcribed by the spawner from the auditor's final reply (report
  `.md` writes are blocked for subagents). Proofs: `ADV_AUDIT.tex` (compiles).
- Recommended status: candidate -> internally audited (SOUND with one repair
  and wording fixes). Team A cross-audit and master review still required.
  Removes nothing; coverage unchanged.

| Item | Verdict | Main finding |
|---|---|---|
| 1. SAT disjunction | SOUND | both directions proved independently; 8 branches non-redundant for non-parallel pairs; parallel collapse to 4 |
| 2. Obstruction theorem | SOUND-WITH-REPAIR | "other squares at P_1" is false for O2a, O2b, O3 (exact counterexample); fix: put squares outside G_S at (V/2, V/2) |
| 3. Common-tilt chi >= 15; near-axis thresholds | SOUND | all 90 intervals re-checked with an exact sigma bound; min capacity 14 |
| 4. Chain leaf | SOUND | iff holds for all phi; "phi >= 7.856 deg" requires fold tilt phi in [0, 45 deg] (missing in claim (c)) |
| 5. `e1_rational_at_V.json` | SOUND | exact strictly admissible 17-packing at L = V; safe negative control |

## Item 1 — SAT disjunction: SOUND

Let K_o = R_{theta_o}Q, M = K_j - K_i = K_j + K_i (central symmetry),
d = a_j - a_i, h_M = h_i + h_j.

(a) Interiors disjoint <=> d not in int M. (<=, contrapositive) if
z + B_r in Q_i ∩ Q_j then for |v| < r, v - d = (z+v-a_j) - (z-a_i) in M, so
-d in int M, hence d in int M. (=>) disjoint interiors are disjoint nonempty
convex sets; a separating u != 0 gives, after closures, <u,d> >= h_M(u), while
every x in int M has <u,x> < h_M(u).
(b) Outer edge normals of M are exactly the 8 vectors sigma e_k(theta_o) (face
of a Minkowski sum is the sum of faces; an edge iff one summand is an edge).
For each, h_M = 1/2 + w(D)/2 = tau_ij.
(c) A convex polygon is the intersection of its closed edge half-planes and its
interior the intersection of the open ones; so d not in int M iff some branch
holds; equality = touching, admitted.
Non-redundancy: for D != 0 mod 90 the 8 normals are distinct; d = (1+eps) times
an edge midpoint satisfies exactly that branch. Parallel: M = 2K_i, tau = 1,
4 distinct constraints each listed twice. Relabelling theta -> theta + 90
permutes signed normals, tau unchanged.
Checks: 4000 random/touching/+-1e-7 instances agree with exact clipping area
(0 mismatches); h_i + h_j = tau per normal; 1200 non-redundancy cases.

## Item 2 — Hosting obstruction: SOUND-WITH-REPAIR

Gap: Theorem 5's proof places squares outside G_S at P_1, which only hosts
angles in A_1. Exact counterexample: O2a, P_1 = (V/8, V/8), a square with
t = 2/5 has w = 41/29, w/2 = 41/58 > V/8 — not contained. Same failure at the
first O3 centre of J_1.
Repair: place every square outside G_S at (V/2, V/2), contained at any angle
(w <= sqrt2 <= V); such squares occur in no pair row of S.
After repair (a, V) satisfies every wall row of all 17 squares and one branch
of every pair in S: a model of "theta* in Theta, L = V, containment of all
squares, non-overlap of the pairs in S". Hence no sound argument using only
those facts excludes theta* at L <= V — including position case-splits, with S
the union of pairs used for the box containing theta*. Theorem 6 certificates
are a special case; residual Lemma 4 checked sound.
Per-class containment verified: O1 (17/12)^2 = 289/144 > 2 >= w^2; O2a cells
host |t| <= 47/500; O2b small cells |t| <= 4529/100000, universal cell any
angle; O3 W_k >= max w over J_k; only sets matter (labels invariant mod 90).
O1 grid exact: 3 * 17/12 = 17/4 <= V. chi >= k implies |S| >= C(k,2): 45, 105, 136.
Scope: (i) hosts at L = 17/4, valid for every target L0 >= 17/4; (ii), (iii)
host at exactly L = V, so proved only for exclusions of the form L <= V (O2a
still works for L0 >= 4 w(47/500) ~ 4.67534). Wording: "exact capacities m_k"
should read "capacities of the verified arrangements" (lower bounds on hosting
capacity, not maxima).

## Item 3 — Common-tilt chi >= 15 and near-axis: SOUND

Exact sigma: D = phi - phi_L monotone over [D_a, D_b] containing 0;
cos D >= |sin D| at both ends so |D| <= pi/4; w(D) increasing in |D|;
sigma_k = max(w(D_a), w(D_b)), rational. Exact W: W_k = w(t_b) when
t_b^2 + 2 t_b <= 1 (dw/dt = -2(t^2+2t-1)/(1+t^2)^2), else 14143/10000 >= sqrt2.
Cover: 90 intervals contiguous from 0 to t_max = 20711/50000, (1+t_max)^2 >= 2;
each t_L in its J_k. Producer's interval sigma is a valid upper bound on exact
sigma everywhere; every row gap >= producer sigma. Centres regenerated; all
pairs separated by >= exact sigma along e_1 or e_2 of phi_L; centres in
[W/2, V - W/2]^2. Counts: exact sigma {14: 43, 15: 28, 16: 19}; producer sigma
{14: 44, 15: 27, 16: 19}; min 14. Capacity changes near 9.995, 13.648,
35.715 deg. Real-square spot checks incl. endpoints and mirrored arrangements
(x -> V - x, tilts in -J_k) pass. Near-axis: w(47/500) = 294791/252209 <= V/4
(slack 6.4e-5; sufficient, not maximal — 0.09401 also works);
w(4529/100000) <= s = 12221/11250 < w(4530/100000). Grid spot checks pass.

## Item 4 — Chain leaf: SOUND

(=>) multipliers 1 on the four chain rows, |cos phi| on the x-walls, |sin phi|
on the y-walls give 0 >= 4 - w(V - w) (A^T y = 0, b^T y = 4 - w(V-w) exact).
(<=) a_r = (w/2, w/2) + ((r-1)/w)(sgn cos phi, sgn sin phi) at the matching
corner is feasible; at t = 1/4 an actual touching chain, (V-w)w =
3247899/722500 >= 4. Threshold t* in [17166331/250000000, 2746613/40000000],
phi* in (7.85613, 7.85614) deg. The iff holds for all phi; the form
"phi >= phi*" needs phi in [0, 45 deg] (fails again above ~82.1 deg).

## Item 5 — E1 at V: SOUND

L = V, 17 squares, exact rotations (c^2 + s^2 = 1), all vertices in [0,V]^2
(min slack 7.48e-6), all 136 pairs strictly separated (best-branch margin
>= 1.495e-5), every pair clipping area 0. Centres match archive E1 scaled by
V/U to 4.9e-9, angles to 4e-13 rad (mod 90). Caution: angles are rationalised;
domain-membership tests must use this file's exact values.

## Replay (from this directory, stdlib, each < 5 s; spawner replay PASS)

    python adv_check_sat.py          # ADV SAT CHECK PASS
    python adv_check_obstruction.py  # ADV OBSTRUCTION CHECK PASS
    python adv_check_chain.py        # ADV CHAIN CHECK PASS
    python adv_check_e1.py           # E1-AT-V CHECK PASS

Note: the producer's `check_obstruction.py` and `box_certificate.py` rewrite
`obstruction_certificate.json` and `e1_rational_at_V.json` in `lp-branch/`;
the spawner confirmed the regenerated bytes equal the committed files.

## Recommended claim edits

Add the outside-G_S repair to Theorem 5; "capacities of the verified
arrangements"; fold tilt phi in [0, 45 deg] in (c); (ii)/(iii) apply only to
exclusions of the form L <= V, (i) for any L0 >= 17/4.
