# REPORT — TEAM-B-R02-E1CONTACTS (reconciled contact inventory of E1)

Provenance: transcribed by the Team B spawner from the final reply of `e1-contacts` (wave-5 workflow `wf_eb7965eb-8f4` (queue revision 4, 2026-09-23/24)); report `.md` writes are blocked for subagents.

## e1-contacts: reconciled exact contact list for E1

**Outcome.** The two counts use the same data and the same indexing. The 22 in cons-e1local is the real number of closed contacts. The 24 in RTI (`kfield.py`, copied from the archive's `root_exact2.py`/`exact_certificate.txt`) counts two extra pairs, (1,9) and (12,14), that do not touch. Both replays pass: `E1 CONTACTS: PASS` and `STRESS ALL: PASS (512 verified)`.

**Indexing.** Squares are numbered 0–16, 0-based, in the order of `candidate_data.json` "squares". cons-e1local, RTI, the archive and E1R/E1V all use this same order, so the mapping is the identity (checked). The exact E1 matches the 60-digit data to 4.9e-60.

**Why 22 vs 24.** RTI's rule looks at the *first* separating edge line in the order (square i: u+, v+, u−, v−, then square j) and counts the pair if any vertex of the other square has margin exactly 0 on that line. For (1,9) that line is x = 1, and for (12,14) it is x = L−1. In both cases the vertices lie on the extension of the edge line, not on the edge, and the squares are 2.6755 apart vertically. Counting a pair when *any* separating line has a zero-margin vertex gives 30: the 22 contacts plus 8 non-contacts. There is no flex, no wall incidence counted as a pair, no threshold effect and no 1-based indexing involved.

- **Separate coincidence:** RTI's flexed copy E1pp also has 24 closed contacts: the 22 plus (9,13) and (4,13). The "24" in RTI's log is not this one; it is the first-line count on E1 itself.
- RTI's `contacts_inventory.py`, still being written at 23:46, now also reports 22 closed-intersection pairs.

**Canonical list (C1: gap exactly 0; 22 pairs):**
- **Flush, tilted:** (0,5), (0,8), (3,8), (3,13), (4,8).
- **Flush, axis-parallel:** (2,6), (2,9), (11,12), (11,16).
- **Corner to corner:** (6,9), (12,16).
- **Vertex on edge:** (0,10), (0,14), (1,7), (3,6), (3,15), (4,16), (5,16), (7,8), (7,10), (7,15), (12,13).

There are 29 (vertex, wall) incidences. There are no near-contacts (C2): every other gap is at least 0.0231613 (smallest at (4,5)), and every nonzero wall margin is at least 0.58328.

**Multipliers (C5), proved for all 512 first-order-distinct choices of separating face:**
- **Zero in every stress:** (2,9) and square 2's two x = 0 wall contacts, in all 512 choices.
- **Depends on the face chosen for (6,9):** (6,9) and square 9's floor contacts are zero in every stress when (6,9) uses the line x = 1, and partly stressed when it uses y = 1.
- **Positive in some stress:** all other 20 pairs and 25 wall contacts, in every choice.
- **Not unique:** the equilibrium stress is never unique; the set of stresses has dimension 8, 10, 9 or 8 depending on the (6,9) choice.
- **First-order optimality:** every choice admits an exact stress, so E1 has no first-order descent. This is first-order only.

**Replay:**
- `python teams/team-b/runs/20260923-02/e1-contacts/e1_contacts_exact.py` → `E1 CONTACTS: PASS` (about 20 s).
- `python teams/team-b/runs/20260923-02/e1-contacts/stress_all.py --verify` → `STRESS ALL: PASS (512 verified)` (972 s).

**What a checker should attack first:**
1. The step in `stress_cert.certify_stress` that drops equations using exact null vectors. A first version missed a pivot-rotation null motion of square 9 (found at selection 8) and was fixed.
2. The interval bound used to prove each stress exists and is positive.
3. Running the formulas out of `root_exact2.py` with `exec`.

`stress_all.jsonl` is about 1 MB; the spawner should decide whether to commit it. The `.md` report was not written; the full text follows.

---

# REPORT — e1-contacts (neutral reconciliation of E1's contact inventories)

- **Claim ID / family:** TEAM-B-R02-E1CONTACTS (`claim.json`, status candidate); B-STRUCT, E1 local structure. No lower-bound implication.
- **Producer / base:** Team B worker e1-contacts, run 20260923-02, base `106a8fa`. I am the author of neither inventory.
- **Queue task:** B-20260922-002 revision 3.
- **Inputs (committed bytes, sha256):**
  - `candidate_data.json` c317736, 3928c7e5…
  - `root_exact2.py` c317736, 46f7e8c6…
  - `exact_certificate.txt` c317736, f9944ade…
  - E1R `e1_rational_at_V.json` 532630f, 80517f41…
  - E1V `e1v_certificate.json` 8788a6b, e6198777…
  - cons-e1local `analysis/e1_contacts.json` bbbf6ce, 0afaaf52…
  - RTI files are uncommitted work in progress (`kfield.py` sha 00b51ed9…, `contacts_inventory.py` 3c43cd0e…, read around 23:46 on 2026-09-23). They were read only, never imported.
- **Domain:** the single configuration E1 at L = U (with the archived positions of sliders 4 and 13 and rattler 9), and its linearised constraint cones. Boundary contact is allowed; interiors must be disjoint. Everything said about E1R, E1V, E1V-5, E1V-78, TI-S1/S2, E1p and E1pp concerns those exact data only.

## Definitions

- **Vertices and faces:** vertex k = centre + (e·u + d·v)/2, with (e,d) = (−1,−1), (1,−1), (1,1), (−1,1) for k = 0..3, u = (c,s), v = (−s,c). Faces F0..F3 have outward normals +u, +v, −u, −v. This is the same convention as cons-e1local and as RTI/archive's u+, v+, u−, v−.
- **Margin and gap:** margin m(o,F,q,k) = n_F·(P_{q,k} − a_o) − 1/2. The pair gap γ is the maximum over the 8 edge lines of the two squares of the minimum over the other square's 4 vertices. Interiors are disjoint iff γ ≥ 0; the closed squares meet iff γ ≤ 0 (separating-axis theorem).
- **C1 (closed contact):** γ = 0, decided exactly.
- **C2 (near contact):** 0 < γ < 1e-3.
- **C3 (wall contact):** a vertex coordinate equals 0 or L exactly; counted as (vertex, wall) incidences.
- **C4 (active faces):** faces with all margins ≥ 0 and at least one margin exactly 0. They are grouped into geometric lines and into first-order options (vertex-row sets, merged when exactly equal).
- **C5 (stress):**
  - A *selection* picks one first-order option per contact pair.
  - A *stress* is λ ≥ 0 with Σ λ_k ∇g_k = e_L.
  - A row is *stressed* if λ_k > 0 in some stress, and *zero* if λ_k = 0 in every stress.
- **ZM (RTI/archive):** the first weakly separating line in enumeration order has an exact zero margin.
- **ZA:** some separating line has an exact zero margin.

## Method (exact)

- **Arithmetic** (`kexact.py`, independent of RTI's code): K = Q[t]/(P_t). An element is declared zero only if its polynomial representative is zero. Otherwise its sign comes from the bound |N(t0) − N(a)| ≤ 2^-k·Σ i|n_i| on a bisected bracket around the root t0 (width 2^-400). Irreducibility of P_t is not used.
- **Root uniqueness:** P_t' > 0 on [3/8, 1/2], checked exactly on 64 subintervals, so t0 is the only root there.
- **E1:** built by running the W block and the SQ block of `root_exact2.py` directly, not by copying the formulas.
- **Checks:** c² + s² = 1 exactly for every square, and 4.6755 < L < 4.6756.

## Results on E1

- **Admissibility:** E1 is exactly admissible.
- **C1 — 22 pairs, all gaps exactly 0:**

  | Pair | Type | Active faces (face ← other square's tight vertices) | Distinct lines | First-order options |
  |---|---|---|---|---|
  | (0,5) | flush, tilted | F3(0)←5 v2,v3; F1(5)←0 v0,v1 | 1 | 2 |
  | (0,8) | flush, tilted | F2(0)←8 v1,v2; F0(8)←0 v0,v3 | 1 | 2 |
  | (3,8) | flush, tilted | F0(3)←8 v0,v3; F2(8)←3 v1,v2 | 1 | 2 |
  | (3,13) | flush, tilted | F3(3)←13 v2,v3; F1(13)←3 v0,v1 | 1 | 2 |
  | (4,8) | flush, tilted | F1(4)←8 v0,v1; F3(8)←4 v2,v3 | 1 | 2 |
  | (2,6), (2,9), (11,12), (11,16) | flush, axis-parallel (edges coincide) | two faces with identical rows | 1 | 1 |
  | (6,9) | corner–corner | F0(6), F3(6), F1(9), F2(9) | 2 | 4 |
  | (12,16) | corner–corner | F0(12), F1(12), F2(16), F3(16) | 2 | 4 |
  | (0,10) | vertex on edge | F1(0)←10 v1 | 1 | 1 |
  | (0,14) | vertex on edge | F0(0)←14 v0 | 1 | 1 |
  | (1,7) | vertex on edge | F1(7)←1 v1 | 1 | 1 |
  | (3,6) | vertex on edge | F2(3)←6 v2 | 1 | 1 |
  | (3,15) | vertex on edge | F1(3)←15 v1 | 1 | 1 |
  | (4,16) | vertex on edge | F3(4)←16 v3 | 1 | 1 |
  | (5,16) | vertex on edge | F1(16)←5 v0 | 1 | 1 |
  | (7,8) | vertex on edge | F1(8)←7 v1 | 1 | 1 |
  | (7,10) | vertex on edge | F0(7)←10 v0 | 1 | 1 |
  | (7,15) | vertex on edge | F2(7)←15 v2 | 1 | 1 |
  | (12,13) | vertex on edge | F3(13)←12 v3 | 1 | 1 |

  - The 7 "ambiguous" pairs of cons-e1local are the 5 tilted flush pairs and the 2 corner pairs.
  - Raw selections: 2^9·4^2 = 8192. First-order-distinct selections: 2^5·4^2 = 512.
- **C2:** none. The smallest nonzero gaps are, as enclosures:
  - (4,5): [0.02316130312971268237, …38]
  - (4,13): 0.024 exactly
  - (9,13): 0.0240519264565029441
  - (3,7): 0.0394691039278073135

  Enclosure widths are at most 3.9e-116.
- **C3 — 29 incidences, by square:**
  - 1: v0 x=0, v2 y=L, v3 x=0, v3 y=L
  - 2: v0 x=0, v0 y=0, v1 y=0, v3 x=0
  - 5: v1 x=L
  - 6: v0, v3 x=0
  - 9: v0, v1 y=0
  - 10: v2, v3 y=L
  - 11: v0, v1 y=0; v1, v2 x=L
  - 12: v0, v1 y=0
  - 14: v1, v2 x=L; v2, v3 y=L
  - 15: v0, v3 x=0
  - 16: v1, v2 x=L

  The smallest nonzero wall margin is 0.5832845 (square 0, v2, y = L).
- **Zero margin but not in contact:** 8 pairs — (1,9), (2,16), (5,6), (6,11), (6,12), (9,15), (9,16), (12,14) — with gaps between 1.11 and 2.68. ZM picks up only (1,9) and (12,14), which gives 24 and reproduces `exact_certificate.txt` exactly.
- **60-digit data, gaps computed exactly on the decimals:**
  - |γ| ≤ 7.5e-60 on the 22 C1 pairs, and γ ≥ 0.0231613 on the other 114.
  - |margin(data) − margin(E1)| ≤ 1.29e-59.
  - So cons-e1local's threshold of 1e-40 classifies correctly.

## Other exact versions (negative controls and flexes)

- **E1R (L = V):** all 136 gaps > 0 and no wall contacts.
  - Smallest gap 1.49453e-5 at (3,13); smallest wall margin 7.48e-6.
  - E1's 22 contact pairs have gaps between 1.4945e-5 and 1.8007e-5.
- **E1V (L = V):** all gaps > 0 and no wall contacts.
  - Smallest gap 1.49515e-5 at (2,6); smallest wall margin 7.3758e-6.
  - E1's 22 contact pairs have gaps between 1.4952e-5 and 1.8033e-5.
- **Variants and flexes:**

  | Version | Level | What was moved | Closed contacts / wall contacts |
  |---|---|---|---|
  | E1V-5 | V | square 5 shifted right | none; 1 wall contact (square 5) |
  | E1V-78 | V | square 7 moved toward 8 | (7,8) only |
  | TI-S1 | V | square 13 slid; its range was [−0.024070, 0.024015] | (9,13) |
  | TI-S2 | V | then square 4 slid | (9,13), (4,13) |
  | E1p | U | square 13 slid by σ = 0.0240519264565 (exact) | 23 = the 22 + (9,13) |
  | E1pp | U | then square 4 slid by 0.0480519264565 (exact) | 24 = the 22 + (9,13) + (4,13) |

## C5 — stress, rigorous for all 512 selections

- **Certificate for one selection** (`stress_cert.py`):
  - **Z side:** an exact rational motion d with d_L = 0 and G d ≥ 0, strictly positive on Z. Hence λ_Z = 0 in every stress.
  - **P side:** an exact stress positive on P. Existence is proved by an interval (Krawczyk-type) bound on the kept square subsystem; the dropped equations are justified by exact null vectors of G_P, which are checked in K.
  - **Rank:** rank(G_P) is proved equal to the basis size. Floating-point LPs only propose candidates.
- **The partition depends only on the option chosen for (6,9).** Each option covers 128 selections:

  | (6,9) option | Exact motion d | Zero rows Z | \|P\| | rank(G_P) | Dimension of stress set |
  |---|---|---|---|---|---|
  | F0(6) (x = 1) | x2 + 2x9 + y9 | square 2's x=0 walls, square 9's floor, (2,9), (6,9) | 54 | 46 | 8 |
  | F3(6) (y = 1) | x2 + 2x9 | square 2's x=0 walls, (2,9) | 58 | 48 | 10 |
  | F1(9) (y = 1) | x2 + 5/2 x9 + 1/2 y9 + θ9 | square 2's walls, square 9's floor v1, (2,9), F1(9)←6 v0 | 56 | 47 | 9 |
  | F2(9) (x = 1) | x2 + 5/2 x9 + 3/2 y9 + θ9 | square 2's walls, square 9's floor, (2,9), (6,9) | 54 | 46 | 8 |

  - Smallest certified lower bound on a basis multiplier: 5.16e-3. Largest enclosure error: 4.1e-62.
- **Consequences:**
  - E1 has no first-order descent in any selection, which is the union of all 8192 raw cones. This is a KKT statement only.
  - The stress is never unique.
- **Canonical selection σ0** (first active face of every pair; equal to cons-e1local combination 0 and to the archive's selection; 62 rows):
  - 54 rows are stressed and 8 are zero, with dimension 8.
  - SOLUTION.tex's "43 positive multipliers" and cons-e1local's 42 are vertices of this 8-dimensional set of stresses.
  - SOLUTION.tex's "dimension 12" is the affine solution set of the equations (62 − 50); nonnegativity plus the 8 forced zeros cut it to 8.

## Remaining gap and what to attack

- **Gap:** second-order or local optimality at E1 is still open. Sliders 4 and 13 and rattler 9 give L-preserving motions, and nothing here says anything away from E1. Neither count supports a rigidity claim on its own.
- **Attack first:**
  1. The null-vector construction and dropped-equation logic in `certify_stress`.
  2. The interval bound (`rigorous_solve`).
  3. Running the `root_exact2.py` blocks via `exec`.
  4. The row gradients in `stress.py`.

Files are in `teams/team-b/runs/20260923-02/e1-contacts/`:
- E1_CONTACTS.json
- e1_contacts_exact.py
- e1_contacts_exact.log
- STRESS_ALL_SUMMARY.json
- stress_all.jsonl
- stress_all.py
- stress_all_produce.log
- stress_all_verify.log
- stress_cert.py
- stress.py
- lpfloat.py
- kexact.py
- geom.py
- inventory.py
- datasets.py
- claim.json
- checkpoint.json
