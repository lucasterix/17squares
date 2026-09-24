# AUDIT: h16 delivery (TEAM-B-R02-H16-R3), by the internal non-author adversary h16-adv

- **Auditor:** Team B worker `h16-adv`, run 20260923-01. I did not author the object. No git mutations, and no producer code was imported.
- **Object:** `teams/team-b/runs/20260923-01/h16/` (uncommitted working copy on `codex/team-b`, HEAD `682e78d`). The files are LF-only. Working-copy SHA-256 of the audited files:
  - `H16.tex` 2bcce6058b4dd878e96959dd8bb9b0ddf1cdd4524e5c787214ed0d62a6b0b99d
  - `r3_certificate.py` 24c29954493ffd93322e408ac2d03b0e6d6b6bcff7a4f364273e71ea5b40b167
  - `r2_certificate.py` 005a99a8f1341c97f09c93508c2762ff0908e05a7a2ecb982affbccf2fd52bdd
  - `h16_exact.py` 149d6acee126f187713f67a4bb17802b956f46068ecfc62a4c431e98762a3921
  - `controls/random_control.py` 9c1b5b22afe97b88c2758a9dfe3ce06eacb57fd8ddba4412911c93d5ae86aae6
  - `claim.json` 5561cef459db75b9da1f06c5e61327fcb5b4b72bddf054e67e8901cefff86722
- **Background checked:** Conjecture H16 and Lemma AX in `cm9-evade/CM9X_EVADE.tex`.
- **Overall verdict:** Theorem R3, Corollary M and Lemmas A to F are **SOUND**. No load-bearing objection was found. Only cosmetic and wording issues remain (O1 to O4). The master must still inspect the argument before promoting it.

## Replay (repository root, Python 3.12 stdlib, exact Fractions)

- `python teams/team-b/runs/20260923-01/h16-adv/adv_r3_thales.py` prints `ADV R3 THALES PASS` (about 2 s).
- `python teams/team-b/runs/20260923-01/h16-adv/adv_configs.py` prints `ADV CONFIGS PASS` (about 3 s).
- The producer's four replays were rerun unchanged, and all of them print PASS:
  - `r3_certificate.py`: 88 cells, h0 = 8101/160159, 32 tilt intervals.
  - `r2_certificate.py`: 136 cells.
  - `h16_exact.py selftest`
  - `controls/random_control.py`

## Item 1: anything claimed FALSE or refuted. Nothing claimed, so N/A.

- H16 is not claimed refuted. I verified the four exported 16+disk optima exactly with my own checker (`adv_configs.py`). Each has:
  - all squares inside the container;
  - pairwise disjoint interiors, checked with separating axes over the four edge normals;
  - every width ≤ W;
  - disk centre in [1/2, L−1/2]² and squared distance ≥ 1/4 from every square.
- All four are valid, and all have L > V, so none is an H16 counterexample:

  | File | L | Max width |
  |---|---|---|
  | `exact_disk_cross_s11.json` | 4.70710744 | 1.02907 |
  | `exact_disk_diskcorner_s13.json` | 4.70710743 | 1.07968 |
  | `exact_disk_e1derived_s13.json` | 4.70711038 | 1.00022 |
  | `exact_disk_stagger_s12.json` | 4.70710742 | 1.03115 |

  In each, the minimum squared distance from the disk centre is exactly 1/4, which is a contact.

## Item 2: FROZEN actual configuration with L < U. None exists, so N/A.

- No sq17-mode result is below U: the best is 4.7071068. The FREEZE rule was correctly not triggered.

## Item 3: proved statements

### Lemma A (chord): SOUND

- I re-derived the proof by hand:
  - vertices at ±½(c−s, c+s) and ±½(c+s, s−c);
  - chord length 1/c when |v| ≤ (c−s)/2;
  - chord length (w/2−|v|)/(sc) beyond that;
  - 2sc = w² − 1.
- Exact random test (`chord_test`): 3000 rational tilts in (−45°, 45°). The chord is ≥ 1 for |v| < ℓ(w)/2, exactly 1 at |v| = ℓ(w)/2 when the tilt is nonzero, and < 1 just outside. So the bound is also sharp.

### Lemma B (interval hitting): SOUND

- The proof takes the maximal i with x_i < f, and the argument is complete.

### Lemma C (grid covering): SOUND

These were the adversary's first targets.
- **Endpoint claims:**
  - The right end of J is c_x + ℓ(w)/2 ≥ w/2 + ℓ(w)/2 = A(w). The first inequality uses c_x ≥ w/2, which holds because Q ⊆ [0,L]².
  - A′(w) = 1 − w ≤ 0 and ℓ′(w) = 1 − 2w < 0. So for every w ≤ w0, A(w) ≥ A(w0) and ℓ(w) ≥ ℓ(w0).
  - The left end is ≤ L − A(w) ≤ L − A, by symmetry.
- **Second application of Lemma B:**
  - The open chord (e, f) lies in (0, L), so f ≥ 1 and e ≤ L − 1.
  - The loose gaps are < 1 ≤ f − e.
- **Bijection:** a point lies in at most one open interior, and there are 16 squares and 16 distinct points.
- **Transpose:** the case with x loose and y tight follows by reflection in x = y, which preserves widths.
- **"T_k and A0_k are exactly the sets of k-th entries":** both inclusions are correct. The construction x_i = ξ + (i−k)λ works because both lower bounds for λ are < ℓ.
- **Exact random stress test:** 60 seeded exact configurations at L = V with every width ≤ w0, built from rows, columns and 2×2 blocks with mixed row and column orientation. Many squares touch the walls or each other with zero gap. On random tight and loose quadruples in both orientations, every grid point lies in exactly one open square, and every square contains exactly one grid point.

### Lemma D (structure): SOUND

- **Connectedness step:**
  - An open rectangle covered by pairwise disjoint open sets lies in one of them.
  - The two rectangles share T_k × T_j, which is nonempty because T_k ⊆ A0_k. So they lie in the same square.
  - Closedness and convexity then give the octagon.
- **Distinctness:** follows from one grid of Lemma C.
- **Hypothesis:** only L < 2A + 3ℓ is used, as claimed. It implies L < 5, so the A0_k are nonempty.
- **Exact tests:** all 60 random configurations satisfy it, with every octagon vertex inside exactly one closed square and 16 distinct labels. A mutation that enlarges the loose sets by 0.03 is detected in 60 of 60 configurations. It also holds on the cross and on the four exported optima, each at its own L and maximal width.

### Lemma E (combined point): SOUND

- q·u = P·u and q·u′ = P′·u′.
- **New observation (useful, not needed):**
  - q(θ) = M + ½·Refl_θ(P − P′) = M + ½·Rot(2θ)(d₁, −d₂), where M = (P + P′)/2 and d = P − P′.
  - So as the tilt varies, q runs along the Thales circle on diameter PP′, and its angle changes by 2θ.
  - This confirms the producer's formula for q − Z. I expanded it independently and it agrees coordinate by coordinate.

### Lemma F (junctions): SOUND

- The unit interval I lies in [0, L]. If I missed every T_m it would lie in one closed T-gap, which is shorter than 1. That is impossible.
- The point (p_x, y) is a loose×tight grid point, so it lies in some interior. Since it is in D, the disk is not free.
- The T-gaps, recomputed exactly, are 0.995122, 0.894733 (three times) and 0.995122. They are ordered, positive, and all < 1.
- The complement of the loose sets gives G_0 = [0, L−4], G_k = [k, L−4+k] and G_4 = [4, L]. Clipped to [1/2, L−1/2], each is nonempty.

### Theorem R3: SOUND, independently re-certified by a different enclosure

- **Reduction to L = V:** valid by inclusion.
- **Tilt bound:** the tilt of a square with width ≤ w0 satisfies |h| ≤ h0.
  - Checked exactly: (1 + w0)h0² − 2h0 + (w0 − 1) ≤ 0, i.e. width(h0) ≥ w0, with slack 9.5e−13.
  - Checked exactly: h0² + 2h0 < 1, i.e. h0 < tan(π/8).
  - Width is strictly increasing in |h| on [0, √2−1].
- **Producer's enclosure (inspected):**
  - The intervals lie on one side of 0, so s² is monotone there.
  - sc = ½ sin 2θ is increasing, and the script asserts this.
  - Box arithmetic on an expression that is affine in (s², sc) is a sound over-approximation.
  - The per-interval choice of the vertex pair (P, P′) is valid, because Lemma E holds for every pair.
  - The label (k, j) is fixed for each cell, which is correct because the tilts of different squares are independent.
  - `cell_ok` uses the correct maximum of |x − X|.
  - The junctions are closed and the cells are closed rectangles.
- **Independent certificate (`adv_r3_thales.py`):**
  - **Tilt range:** h_e = 50581/1000000 (2·atan h_e = 5.791220° ≥ t0 = 5.791218°), checked exactly, split into 20 pieces that do not use 0 as an endpoint.
  - **Enclosure:** for each piece, the arc of q is enclosed in the triangle formed by its end points E1, E2 and the intersection T of the tangents at E1 and E2. The script asserts exactly that:
    - E1 and E2 lie on the Thales circle;
    - the swept angle is below 90° and runs counterclockwise;
    - T lies on both tangents.
  - **Vertex pairs:** all 64 ordered pairs are allowed in each piece. Floats are used only to choose among them.
  - **Cell test:** convexity of max over (p, q) of |p − q|² in both arguments means only the cell corners and the triangle vertices need to be checked.
  - **Result:** all 25 junctions are covered with 88 cells.
- **Controls of the method:**
  - At L = 4 + 985/1393 with w0 = 1, the covering fails, as it must: the cross has a free disk there.
  - At L = 4.707 with w0 = 1 it passes, which is the H16 consequence of Lemma AX.
- **Exploration (not a claim):** the covering also passes at w0 = 109587/100000 and at L = 4.6758 with w0 = 5479/5000. So the covering step has slack, and the only limit is T-nonemptiness, 4w² − 5w + (V − 4) < 0, i.e. w < 1.0958768. This matches the producer's "method limit".

### Corollary M: SOUND

- The open inscribed disk of the 17th square lies in that square's interior. It is therefore inside [0, L]² and disjoint from the other interiors.
- If at most one square has width > w0, choose that square (or any square, if none) as the 17th. The other sixteen then satisfy R3.
- Unconditional: it does not depend on CM9, RP3 or RP4, and CM9's pinned profile is not used anywhere.

### Proposition R2: SOUND, and subsumed by R3

- Width ≤ 1029/1000 implies width ≤ 5479/5000, so R3 implies R2.
- R2's own argument is also correct. Its corner points lie in the closure of ∪T × ∪A0, and an open free disk misses that closure. Wall endpoints are correctly excluded.
- LOC is correctly withdrawn. The script asserts that the claim fails at w = 53/50, and no remaining text asserts it.

### Other statements

- **Method remark (§7 of H16.tex):** for the symmetric chord-h variant at w = W, the tight sets need h < 0.84460 and the loose sets need h > V/5 = 0.93512. I verified this, so the variant is correctly shown to be incompatible. It is a statement about that variant only; see O4.
- **Targets T1 and T2 and any wall or corner statements:** not claimed, so nothing to check.

## Item 4: negative controls (own code): SOUND

- **E1:**
  - The 60-digit `candidate_data.json` (L = U) has 7 squares of width > W > w0. The other ten have width 1.000000000000.
  - `e1_rational_at_V.json` and `e1v_certificate.json` (squares_E1V) are exactly valid at L = V, each with 7 squares of width > W.
  - Corollary M needs at least two squares of width > w0, so it is consistent with all three. R3 applies to no sixteen of E1's squares, because every sixteen include at least six wide ones.
- **Cross, 16+disk at 4 + 985/1393:** exactly valid, with 2g² − 1 = 1/1940449 > 0.
  - At w0 = 1, Lemma D and E hold: the octagon (the square A0_k × A0_j) lies in exactly one square, the labels are distinct, and the Lemma-E points lie inside their squares.
  - The disk centre avoids every loose set, as Lemma F requires.
- **Cross packing:** the 16 squares plus a centre square with half-angle tangent 12/29 are exactly valid. It has L > V and one square of width > w0, so it does not conflict with Corollary M.

## Item 5: search records: SOUND

- `h16search.js` and every record are labelled "DISCOVERY ONLY". CAMPAIGNS.json says "A failed search proves no lower bound and excludes nothing".
- **The penalties are zero exactly on admissible configurations:**
  - Pairs: the penalty is (1 + w_rel)/2 − max_k |d·n_k| over the four edge normals. This is the separating-axis criterion for two squares, and touching gives 0. The skip test |d|² ≥ 2 is safe.
  - Containment: the penalty is zero when the bounding box is inside the container, which is equivalent to the square being inside.
  - Disk: the penalty uses the signed distance, and it is zero iff the distance is ≥ 1/2. The skip threshold 1.4572 > (1/2 + √2/2)² = 1.457107 is safe.
  - Tilts: narrow squares use θ = t_W sin φ; the wide square in sq17 mode has θ ∈ [t_W, π/2 − t_W].
- The residuals in the records are of order ±1e−11 and are declared as float noise.
- "Best L" values (best in disk mode 4.7071068150, above 4 + 1/√2) are not presented as bounds anywhere.
- The record and budget claims in the final reply match: 21 records and 5533.3 s in total.

## Objections (none load-bearing)

- **O1 (cosmetic): lemma names are inconsistent.**
  - `claim.json` says "Lemma S".
  - `checkpoint.json` and `random_control.py` say "Lemmas G, S, B" or "C, D, E".
  - The final reply says "Lemmas B and C (grid covering)", while in the PDF, Lemma B is interval hitting and Lemma C is grid covering.
  - Repair: use the PDF letters everywhere: A chord, B interval hitting, C grid covering, D structure, E combined point, F junctions.
- **O2 (wording): the Remark says "Lemma AX of CM9X is the case w0 = 1".**
  - Lemma AX is a statement about open axis-parallel boxes for 4 < L < 5.
  - R3 at w0 = 1 recovers only AX's tilt-0 H16 consequence, the disk version for L ≤ V.
  - Repair: say "the tilt-0 case of H16 (the H16 consequence of Lemma AX)".
- **O3 (cosmetic):** the H16.tex replay says "each run < 1 s", but `random_control.py` takes about 3 s.
- **O4 (scope): the final reply says "Variants with a chord threshold h < 1 cannot reach W either".**
  - This is proved only for the one-parameter symmetric variant of §7 of H16.tex.
  - Repair: keep the tex's wording, "no grid of this type".
- **O5 (bookkeeping):** `producer_commit` is null. When the object is committed, the spawner should record that commit next to this audit. The audit applies to the hashes listed above.

## Remaining gap (unchanged)

- H16 when some square has tilt in (5.7912°, 9.026°]. Equivalently, the packings with L ≤ V that have at least two squares of width > 5479/5000 but at most one of width > W.
- The obstruction is exact: at w ≥ 1.0958768 the tight sets T_k become empty, so Lemma D is unavailable.
- The covering step itself has slack: my certificate still passes at w0 = 109587/100000. The next mechanism therefore has to replace Lemma C or D, not the covering.
- CM9X targets T1 and T2 are not addressed.
