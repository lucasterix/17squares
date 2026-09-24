# AUDIT — rti-flow-adv (non-author)

Provenance: transcribed by the Team B spawner from the final reply of `rti-flow-adv` (wave-8 workflow `wf_d3ec02fa-87e` (queue revision 8, 2026-09-24)); report `.md` writes are blocked for subagents.

**Final reply (rti-flow-adv: non-author audit of TEAM-B-R02-RTIFLOW, B-20260924-006 rev 1 part 3)**

**Overall verdict: SOUND, with a wording repair (SOUND-WITH-REPAIR).** I imported none of the producer's code and made no git mutations. I rebuilt the six families and the whole strip/flow computation myself. My continuum certificates cover every τ in (0, τ0] for all 18 family and mode pairs, and every value matches Table 1. No counterexample and no load-bearing objection was found.

| # | Item | Verdict |
|---|---|---|
| 1 | Packing ⇒ integer flow (half-open strips, closed cells, exact capacities) | SOUND |
| 2 | Exact centre region along the whole τ-interval (jets, subdivision, enclosure directions) | SOUND (two harmless remarks) |
| 3 | Independent recomputation of the flow | SOUND: all 18 certificates reproduced |
| 4 | Negative controls | SOUND |
| 5 | Scope and stop-the-tier conclusion | SOUND-WITH-REPAIR (wording) |
| — | rev-8 section "rti-flow (continued rti role)" | COMPLIANT |

**What I checked independently:**
- **Arithmetic.** My own K arithmetic uses interval Horner signs. P_t is irreducible mod 7, so it is irreducible over Q. My E1, built from the archive formula text, agrees with the 60-digit data to 4.9e-60.
- **Families.** Rebuilt from RTI's committed data at 2781838 (rays sha256 f8f997d6…, τ0 from b2_family.json, family A and E1p formulas).
- **Continuum certificates.** My own sweep and exact jets on 1 to 23 pieces per family and mode. The piece boundaries differ from the producer's, but flow, strip sums and every capacity vector are identical to Table 1.
- **Second method.** Projections by exact polygon clipping, a different algorithm with no critical heights, are identical to the sweep at τ = 0, τ0/3 and τ0 (36 points).
- **Producer's split points.** All 71 of them give the table value.
- **Controls.** E1 and E1p at τ = 0, E1R and E1V at V: flow 10 at all 16 phase pairs, and the axis centres or cores lie in E_b. C4 holds for all families. C8 reproduces the same least k (12, 6, 32, 48, 12, 12 for H1, H2, H3, H4, A@E1, A@E1p) with the same failure reasons.
- **Coupling (ii).** At τ0, 60 exact phase pairs on four family and mode pairs show coupling gain 0.
- **Octagon formula.** Agrees with a direct separating-axis test on 24,000 exact points, including boundary points.

**Repairs needed (wording only):**
- **R1.** The final reply says "the tolerated tilt lies between 2τ … and 6τ–48τ (proved survivors)". It should say "the tilt tolerance of core-based centre/strip/flow bounds". C4 and C8 are exact witnesses for the core relaxation, not packings with tilted squares. The tex wording is already correct.
- **R2.** "The coupling adds nothing" is exact only at phase 0 on every piece. At other phases it rests on the float scan plus my 60 exact phase pairs at τ0. The tex labels this correctly.
- **R3 (code, optional).** `flowgeo.strips` starts from a float estimate with no exact guard. It is harmless at α = 0, where it starts at k = −2.

**Scope and stop rule.** The result covers only the six one-parameter families and the τ/4 tubes; no neighbourhood of E1 and no set of all packings. Obligation G is unchanged. The survivors behind a stop-the-tier decision are exact: C4 at the ER6 scale (cores of side 64/65, or unit squares against 15/16 inner squares) and C8 at k·τ. Beating them needs a new mechanism: an exact treatment of tilted near-axis squares at scale U − L.

**Remaining gap (as the producer states it):** (a) the tilt/radius loss between 2τ and the C8 thresholds; (b) the 22-parameter free-pose complement; (c) G.

**Audit status for the claim registry:** independent audit PASS at the files hashed below (the object has no producer commit yet). The spawner should pin the commit.

Files are in `C:\Users\Lucas\Documents\Programmieren\17squares-team-b\teams\team-b\runs\20260924-01\rti-flow-adv\`:
- adv_k.py, adv_fam.py, adv_geo.py, adv_flow.py, adv_poly.py, adv_controls.py, adv_points.py, adv_octtest.py, adv_whysplit.py
- checkpoint.json
- logs/

---

# AUDIT — TEAM-B-R02-RTIFLOW (worker rti-flow-adv; I did not author RTI, rti-flow or ER6)

## Object and pins
- **Object:** `teams/team-b/runs/20260924-01/rti-flow/` (working copy, not yet committed). Short sha256 prefixes of the audited files:
  - RTI_FLOW.tex cb0cbf33…
  - claim.json 300e672e…
  - flowgeo.py 580667d1…
  - families.py fa571e39…
  - flow_cert.py fdf88bd2…
  - summarize.py 1740ef67…
  - controls.py 0bf7f601…
  - kfield.py 0d5b1ba8…
- **Pinned inputs:**
  - RTI at 2781838: fo_rays.json sha256 f8f997d6…, identical to the producer's `inputs/` copy; b2_family.json for τ0.
  - NEW_ROUTES.tex at 14a1856: Strip capacity theorem, Corollary "A further finite coupling", Lemma "Guaranteed inner obstacle".
  - ER6 audit: SOUND on items 1–4 and on the coupling corollary.
  - Archive: root_exact2.py and candidate_data.json.
  - E1R at 532630f (sha 80517f41…) and E1V at 8788a6b (sha e6198777…), read with git show.
- **Audit code:** all my own, Python 3.12 stdlib, exact arithmetic, no `-O`, at most 2 processes. Nothing from rti or rti-flow is imported.
  - adv_k.py: K = Q[t]/(P_t). Signs come from exact integer interval Horner on a dyadic bisection bracket of t0 in [3/8, 1/2]; it raises and never guesses. The zero test is the zero representative. It is complete because P_t mod 7 is irreducible, and a monic polynomial irreducible mod p is irreducible over Q.
  - adv_fam.py: E1 evaluated from the archive formula text (deviation from the 60-digit data 4.9e-60); families as described above.
  - adv_geo.py: open octagons, a critical-height sweep, greedy ν_b, cells, max flow and min cut, and my own jets p + qσ.
    - Every branch goes through J.sign(). It takes the sign at 0⁺ and asserts the same sign at the right end; a zero is accepted only at an open right end.
    - Otherwise it raises Split at the exact root. My driver subdivides into (a, τ*), {τ*}, (τ*, b] and checks the exact partition.
  - adv_poly.py: a second projection algorithm by exact convex clipping over the exterior half-planes, with no critical heights.

## 1. Packing ⇒ integer flow — SOUND
- **Half-open strips.** Each centre lies in exactly one I_k × J_m. Two centres in one I_k differ by less than b in x, so disjoint cores force |Δy| ≥ b. Their heights lie in Y_k, the projection of E_b ∩ (cl I_k × R), which contains I_k × R.
- **Cells.** One cell holds at most one centre. An occupied cell meets E_b in its closure, so testing closed intersections only adds edges.
- **Capacities.** ν_b on a finite union of closed intervals and points is attained by the greedy rule (exchange argument). Y_k is computed exactly: closures of free open height cells plus free critical heights.
- **Consequence.** Any admissible completion yields an integral flow of value N, so N ≤ maxflow ≤ min(ΣV, ΣH).
- **Lemma core.** The corners (±b/2, ±b/2) satisfy |u·w|, |v·w| ≤ (b/2)(cos t + sin t) ≤ (b/2)(1 + t) ≤ 1/2 when b ≤ 1/(1 + t). With b = 1 − kτ and t = kτ this holds, since (1 − kτ)(1 + kτ) ≤ 1.
- **Lemma inner, for general ρ.** For a point z of the inner square, n·(z − z_new) is bounded by a/2 + ρa + 2ρ ≤ 1/2 − ρ when a = 1 − 8ρ. So ρ = τ/4 gives a = 1 − 2τ.
- **Enclosure directions.** In S2 the cores avoid the actual moved squares, which contain the fixed inner obstacles. So the computed E_b is a superset of the feasible centres, and the bound is valid. For L' ≤ L(τ), E_b(L') ⊆ E_b(L(τ)).

## 2. Exact centre region along (0, τ0] — SOUND
- **Everything stays affine in τ.** Frames are fixed (translation families); a and b are affine in τ, and so are the octagon offsets. Vertices and line crossings have constant denominators, so every compared quantity is affine in τ.
- **Code review of the producer.**
  - `Jet.sign` is correct: lexicographic sign at 0⁺, asserted at the right end, a zero accepted only at an open end.
  - `certify` and `check_coverage` are correct, and `summarize.coverage` re-checks the partition from the serialised end points.
  - `ksign` is correct. The bound is |N(t0) − N(a/2^k)| ≤ 2^−k Σ i|n_i|, valid because |t| ≤ 1. The truncated bracket a = A >> (K − k) contains kfield's bisection bracket, and the root is confirmed by the 60-digit agreement. Otherwise kfield's routine decides.
  - Vertex heights use the superset {obstacle vertex y ± b/2}, which is valid: every vertex of a Minkowski sum is a sum of vertices.
  - The relevance filter (min x < x_b and max x > x_a) is sound. An irrelevant octagon's open chords lie in (min x, max x), which is disjoint from [x_a, x_b].
  - The "generous" `except StructureBreak: keep = True` branches only add octagons or heights. An added height outside [lo, hi] cannot survive: either msort's constant comparisons place it before lo and `assert eq(H[0], lo)` fails loudly, or its order relative to lo changes and msort raises StructureBreak.
- **Lemma sweep completeness.** Between consecutive heights of H, chord emptiness changes only at vertex heights. An end point meets x_a or x_b only at a boundary point on that line. End points of two octagons swap order inside [x_a, x_b] only at a common boundary point. Collinear boundary overlaps change only at vertex heights. So the set is complete.
- **Remark A (harmless).** Piece boundaries depend on implementation-specific comparisons. My H1 S0 run splits at τ ≈ 1.1559e-4 while the producer's does not. The diagnostic (`adv_whysplit.py`) traces it to a max over lower chord bounds of one octagon, which is a spurious split. Every piece is certified on its own and the values are identical.
- **Remark B.** `flowgeo.strips` uses a float starting index with no exact guard. It is harmless at α = 0 (it starts at k = −2). Mine asserts it exactly.

## 3. Independent recomputation — SOUND
Continuum certificates from my own jets (exact partition of (0, τ0] checked):

| Family | S0 | S1 | S2 | Pieces (S0/S1/S2) |
|---|---|---|---|---|
| H1 | 7 | 9 | 9 | 3/3/3 |
| H2 | 7 | 9 | 9 | 1/1/1 |
| H3 | 7 | 8 | 8 | 11/11/13 |
| H4 | 7 | 8 | 8 | 13/13/15 |
| A@E1 | 7 | 8 | 8 | 21/23/21 |
| A@E1p | 7 | 8 | 8 | 23/21/23 |

- The strip sums and the vertical and horizontal capacity vectors are constant and identical to the producer's (for example H4 S0: V 4,1,0,1,1 and H 4,2,1,0,1; A S1: V 3,1,1,1,2 and H 4,2,0,0,3).
- Flow equals the vertical sum on every piece.
- **Point checks:**
  - The polygon-clipping projections equal the sweep projections at 36 points (τ0/3 and τ0 for every family and mode) and at τ = 0.
  - All 71 exact split points of the producer give the table flow.
- **At E1 (τ = 0),** Y_k matches the tex exactly. Strip [0,1] is [½, 3/2] ∪ {2.61346} ∪ {U − ½}; the other strips give caps 1, 1, 1, 3. So the vertical capacities are 4,1,1,1,3 and the flow is 10.
- **At H4, τ0:**
  - Strip [0,1] is [½, 3/2] ∪ {2.61361} ∪ [4.17167, 4.17541].
  - Strip [2,3] is empty.
  - Strip [4,5] is [½, 1.49512].
  - These agree with the "where the squares are lost" jets.

## 4. Negative controls — SOUND
- E1 and E1p at τ = 0 (b = 1), E1R at V (b = 1) and E1V at V (b_V = 100000000000001/100000019999999) all give flow exactly 10 at all 16 phase pairs {0, ¼, ½, ¾}².
- In each case the ten axis centres or cores lie in E_b.
- E1R and E1V are admissible by my own separating-axis check.
- Every exclusion requires L' ≤ U − τ < U, so E1, E1V and E1R lie in no domain.
- C(τ) is admissible at τ ∈ {τ0/1000, τ0/3, τ0/2, τ0} for every family.

## 5. Scope and survivors — SOUND-WITH-REPAIR
- **Scope.** Six one-parameter families and τ/4 tubes, at tilt ≤ 2τ (S1) or ≤ τ (S2). No neighbourhood of E1 and no set of all packings is covered, and the object claims neither.
- **C4 (exact, on the whole interval, my code).** Ten E1-centred, wall-anchored cores of side 64/65 fit beside C(τ). Ten unit axis squares fit beside the 15/16 inner squares. Both hold for all six families.
- **C8 (exact).** The least listed k is 12, 6, 32, 48, 12, 12 for H1, H2, H3, H4, A@E1, A@E1p. The failures below that are "core 10 meets square 0" on the rays and "core 15 meets square 7" on H1 and A, as the producer reports.
- **Stop rule.** These exact survivors support stopping this tier for core-based and ER6-scale robust bounds; the conclusion does not rest on a numerical impression.
- **R1.** In the final reply, write "tilt tolerance of core-based bounds" instead of "tolerated tilt … proved survivors". The survivors are relaxation witnesses, not packings.
- **R2.** State that the "no coupling gain" result is exact at phase 0 on every piece and exact at 60 further phase pairs at τ0 (this audit). Elsewhere it is float discovery.
- **Not re-derived (not load-bearing):** Table 2 line counts, C5–C7, `selftest.py` and `discover.py`.

## rev-8 compliance — COMPLIANT
- No placeholders remain (grep is clean). Table 1 is exact and independently reproduced.
- The gain of type (i) is separated from type (ii).
- All pieces and degeneracies are covered, including exact points.
- The free-pose complement and the tilt/radius loss are stated as open.
- The ER6 audit is cited.

## Replay
From `teams/team-b/runs/20260924-01/rti-flow-adv/`:

| Command | Expected result |
|---|---|
| `python adv_k.py` | irreducible mod 7 |
| `python adv_fam.py` | deviation 4.9e-60 |
| `python adv_flow.py cont F M`, for F in H1 H2 H3 H4 A@E1 A@E1p and M in S0 S1 S2 | `ADV CONT: DONE F M max flow v` (15 s to 10 min each) |
| `python adv_controls.py N` / `S` / `A` | PASS |
| `python adv_points.py grid` / `prodpts` / `phases` | PASS |
| `python adv_octtest.py` | PASS |

Logs are in `logs/`.
