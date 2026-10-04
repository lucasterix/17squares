# h16w-adv — final reply (audit of H16W(21/20) at cfe8ee4)

Provenance: transcribed by the Team B spawner from the final reply of `h16w-adv` (wave-8 workflow `wf_d3ec02fa-87e` (queue revision 8, 2026-09-24)); report `.md` writes are blocked for subagents. The full audit is `AUDIT.md` (written by the adversary).

## h16w-adv final reply (auditor did not author the object)

**Object:** immutable producer commit `cfe8ee4`, directory `teams/team-b/runs/20260923-01/h16w/` (the working copy is byte-identical). I audited the final 21/20 version, including the grafted cover.

**Verdict:** No load-bearing objection. One wording finding (F1).
- **SOUND:** Theorem H16W(21/20), Theorem PR (packing-to-rule), Propositions RS and RS+, Lemmas O, comp, P, G, K, W, FL, CL, FLL and EN, and the 113,923-leaf certificate checked from the root.
- **SOUND:** Corollary H16-1, and Corollary M3 in its exact form τ₃ > t(21/20).
- **OVERSTATED (F1):** the decimal form "τ₃ > 2.9416°". The true threshold is t(21/20) = 2·arctan((20−√359)/41) = 2.941575°, which is below 2.9416°. A packing with τ₃ in (2.941575°, 2.9416°] is not excluded. The flat inequality appears in:
  - H16W_results.tex, line 104 ("τ₃ > 2.9416°");
  - REPORT.md ("i.e. τ₃ > 2.9416°");
  - the commit subject and the claim title.
- **F1 repair:** write "τ₃ > t(21/20) ∈ (2.94157°, 2.94158°)", or as a decimal "τ₃ > 2.9415°". Statements written "≈ 2.9416°" are fine.

**What I checked, with my own exact code (no producer imports, stdlib `Fraction`, explicit raises):**
1. **Full independent replay.** `adv_verify.py` passes on all 113,923 leaves. The per-rule counts match the producer's exactly (E 58,907, V2 30,202, G 14,517, O 6,975, S 1,872, OQ 940, K 477, V1 33). It uses different enclosures from the producer's verifier:
   - Z membership is decided exactly by quadratic inequalities in h, not by interval products;
   - the Lemma-E point is tested at the corners of its exact image parallelogram, not a bounding box;
   - compatibility is recomputed in plane coordinates;
   - every cell is rebuilt from the root, and the leaf volumes sum exactly to the root volume.
2. **Grafted cover.** All 13 grafted subpaths are nodes of the final tree, and their boxes equal the 13 residual cells of `partial_w1050`. The 622 leaves below them (113,923 − 113,301) were re-checked. The partial file itself is rejected by the header check.
3. **Proofs.** I checked every lemma and every case split by hand. This covers:
   - strictness of CL at closed box ends, and the "exactly g∖{P}" count;
   - the direction of the FLL interval, and forced ⇒ not full;
   - the connectedness steps;
   - the Lemma-E enclosure, the D₄ reduction, HM near 45°, and the K minimum-width bound;
   - PR (a), (b) and (c).

   All seven items on the producer's attack list are addressed; each is SOUND.
4. **Lemma-level control on 100 actual exact configurations** (15 narrow squares + Z, or + D, at L = V; gap configurations with both at L > V, including the cross). W, Lemma A, FL, V1, V2 and G all held. Every CL rectangle (4,740) and every FLL rectangle (153,348) lies inside a single actual narrow square.
5. **Required failures.**
   - The relaxation witnesses A and B (15 squares + 2 disks at L = 467/100, rebuilt and checked exactly) are satisfiable when Z is replaced by its inscribed disk. Every leaf containing their parameters (8 in total) is rejected under inscribed-disk semantics and passes with the full body of Z.
   - Every required mutation (header, witnesses, tiling structure) is rejected.
6. **Negative controls.** E1@V and E1V each have 7 squares of width > 21/20, so M3, H16W and H16-1 are vacuous for them. Nothing claimed excludes E1.
7. **Constants and coverage.**
   - A = 799/800, ℓ = 379/400, δ = 411/2500; h₁ ≥ m*; HM covers |θ| ≤ π/4.
   - The r₃ bracket holds exactly, and M3 contains F15.
   - The set excluded only by M3 is exactly 𝒩 = {τ₁ > 9°, τ₂ > t(5479/5000), 1/64 rad < τ₃ ≤ t(21/20)}.
   - The C14 pair-rank corollary forces only two wide squares, so M3 adds new coverage inside C14 as well as outside it.

**Scope and dependencies:** Float and generator output is labelled discovery, and larger widths are stated as open. H16W depends on H16.tex Lemmas A, B, the first half of C, and E at `370fcae` (accepted at `eb7d432`). I did not re-audit the smaller-width certificates (521/500 and below); they are implied by 21/20.

**Remaining gap:** H16W is open for w₁ in (21/20, 1.0958768). G and OPT are unchanged. The Team A cross-audit and master inspection are still pending.

**Replay** (repository root; `A=teams/team-b/runs/20260923-01/h16w-adv`, `C=teams/team-b/runs/20260923-01/h16w/cert/cert_w1050.json.gz`):
- `adv_verify.py $C` → `ADV H16W VERIFY PASS` (252 s)
- `adv_graft_check.py $C`
- `adv_mutations.py $C`
- `adv_zdisk_control.py $C`
- `adv_lemma_control.py 30`
- `adv_constants.py`

Each prints `... PASS`. Logs are in `$A/logs/`.

**Files:**
- `C:\Users\Lucas\Documents\Programmieren\17squares-team-b\teams\team-b\runs\20260923-01\h16w-adv\AUDIT.md` (the write succeeded)
- `checkpoint.json` (status done)
- `adv_verify.py`, `adv_constants.py`, `adv_lemma_control.py`, `adv_mutations.py`, `adv_graft_check.py`, `adv_zdisk_control.py`
- `logs/`

---

# AUDIT: h16w delivery (TEAM-B-R02-H16W, H16W(21/20)), by the internal non-author adversary h16w-adv

- **Auditor:** Team B worker `h16w-adv`, run 20260923-01. I did not author the object. I made no git mutations and imported no producer code. The only thing I took from the producer is the JSON certificate format.
- **Object:** immutable producer commit `cfe8ee49b15e93d5b482805b389dea335dea3c2f`, path `teams/team-b/runs/20260923-01/h16w/`.
  - The working copy is byte-identical to the commit. I checked the SHA-256 of the committed bytes against the working copy for `cert/cert_w1050.json.gz` (f8f5c465de87acb4…), `cert/partial_w1050.json.gz`, all six `.tex` files and `h16w_certificate.py`.
  - Dependencies: Lemmas A and B, the tight/loose characterisation (§3), the per-square half of Lemma C, and Lemma E of H16.tex at `370fcae`. These were master-accepted with H16-R3 at `eb7d432`.
- **Scope:** the FINAL 21/20 version, including the grafted cover. My earlier partial run (this directory, first session) already concerned `cert_w1050`; it is superseded by the full replay below.
- **Overall verdict:**
  - The following are **SOUND**: Theorem H16W(21/20), Theorem PR, Proposition RS+/RS, Lemmas O, comp, P, G, K, W, FL, CL, FLL and EN, and the 113,923-leaf certificate verified from the root.
  - **Corollary M3 is SOUND as stated in the tex, τ₃ > t(21/20).** The decimal shorthand "τ₃ > 2.9416°" is **OVERSTATED**, because t(21/20) = 2.941575° < 2.9416° (finding F1).
  - Corollary H16-1 is SOUND.
  - The coverage statements against CM9, F15, H16-R3 and the C14 pair-rank corollary are SOUND.
  - No load-bearing objection was found. The master must still inspect the argument, and the Team A cross-audit is still pending.

## Replay (repository root, Python 3.12 stdlib, exact `fractions.Fraction`, never `-O`)

In the commands below, `A=teams/team-b/runs/20260923-01/h16w-adv` and `C=teams/team-b/runs/20260923-01/h16w/cert/cert_w1050.json.gz`. Logs are in `$A/logs/`.

| Command | Result | Time |
|---|---|---|
| `python $A/adv_verify.py $C` | `ADV H16W VERIFY PASS`: 113,923 leaves; E 58,907, V2 30,202, G 14,517, O 6,975, S 1,872, OQ 940, K 477, V1 33. This matches the producer's counts. | 252 s |
| `python $A/adv_graft_check.py $C` | `ADV H16W GRAFT CHECK PASS`: all 13 grafted subpaths are nodes of the final tree, and their boxes equal the residual cells in `partial_w1050.residual.log`. The 622 leaves below them (= 113,923 − 113,301) were re-checked. | |
| `python $A/adv_mutations.py $C` | `ADV H16W MUTATIONS PASS`: every required mutation is rejected (details in item 4). | |
| `python $A/adv_zdisk_control.py $C` | `ADV H16W ZDISK CONTROL PASS` (item 4). | |
| `python $A/adv_lemma_control.py 30` | `ADV H16W LEMMA CONTROL PASS`: 100 actual configurations (item 2). | |
| `python $A/adv_constants.py` | `ADV H16W CONSTANTS PASS` (items 2 and 5). | |

The producer's `h16w_lemmas_check.py` was rerun unchanged and prints `H16W LEMMA CONSTANTS PASS`.

Script SHA-256 prefixes (LF, ASCII):

| Script | SHA-256 prefix |
|---|---|
| `adv_verify.py` | e9787af604951816 |
| `adv_constants.py` | a2542179ad129c09 |
| `adv_lemma_control.py` | cc38146627eefbb5 |
| `adv_mutations.py` | f74d30b38f7cab64 |
| `adv_graft_check.py` | 112cd2f1ab1887ea |
| `adv_zdisk_control.py` | f22e155a400474db |

## Item 1: exact re-verification of the certificate (different enclosures)

H16W claims nothing FALSE. The main certificate was re-certified with my own verifier, `adv_verify.py`. It uses different enclosure methods from the producer's verifier:

- **Z membership (exact, not interval products).** For a fixed corner of the c-box, the conditions |(q−c)·u_Z| < ½ and |(q−c)·u′_Z| < ½ are checked on the whole h-interval. After multiplying by 2(1+h²) > 0 they become four strict quadratic inequalities in h. Each is decided exactly from the endpoints and, for a concave quadratic, the vertex.
  - This reduction to corners is valid: for fixed h the set of centres c with q ∈ int Z(c,h) is convex, so all four corners for all h implies the whole box for all h.
  - A sufficient pre-test is tried first: the inscribed disk at every c-corner.
- **D membership:** the exact maximum of |q−p|² over the p-box corners (convex in p).
- **Lemma-E point.** q = P + M·(s², sc) is affine in (s², sc). On each tilt interval, s² is monotone (it depends on |h|, and the interval lies on one side of 0), and sc is increasing.
  - The increase of sc follows from d(sc)/dh = (2 − 12h² + 2h⁴)/(1+h²)³ > 0 for h² < 3 − 2√2. The verifier checks h₁⁴ − 6h₁² + 1 > 0 exactly.
  - All four vertices of the image PARALLELOGRAM are tested, not the bounding box. This is sufficient because the target is convex.
- **Compatibility:** recomputed in plane coordinates (0 < x′−x < (k′−k)ℓ for tight, 0 < y′−y < m′−m for loose). CL partner rectangles and FLL intervals are rebuilt from Lemmas CL and FLL, and the chain condition uses strict inequalities.
- **Tiling:** every cell is rebuilt from R₀ by exact midpoint bisection. Codes and witnesses must be exhausted exactly, and the leaf volumes sum exactly to vol(R₀).
- **Header:** the verifier requires L = V exactly, and checks (H), HM² + 2HM − 1 ≥ 0, h₁² + 2h₁ − 1 < 0, w(h₁) ≥ w₁, an even NT with no interval straddling 0, and n_fail = 0 with no timeout.
- JSON floats are read as their exact binary rationals. Any rational point that passes a test is a valid witness, so this choice is sound.

## Item 2: every proved statement

- **Conventions and (H).** At w₁ = 21/20, L = V (exact): A = 799/800, ℓ = 379/400, δ = 411/2500 > 0, ℓ > δ, 4 < V < 5. The T_k are disjoint and ordered, and T_k ⊆ A_k.
  - Embedding [0,L′]² ⊆ [0,V]² for L′ ≤ V is valid.
  - Open/closed conventions are correct: D and int Z are open, and every square is the closure of its interior, so disjointness from the interior gives disjointness from the square.
  - **SOUND.**
- **Lemma O and Corollary comp (both "iff").** The converse direction uses |σ_{k+1} − σ_k| < δ < ℓ, so gaps lie in (ℓ−δ, ℓ) ⊆ (0, ℓ), with x₁ < b₁ = A and x₄ > a₄ = L−A. For the loose case, δ is replaced by 5−L < 1.
  - Sufficiency of comp: the offset ranges are open, so the two (or three) missing offsets can always be filled strictly monotonically.
  - A grid has sixteen distinct points.
  - **SOUND.**
- **Lemma P** (first half of Lemma C, for width w ≤ w₁). ℓ(w) ≥ ℓ(w₁) and A(w) ≥ A(w₁) because both are non-increasing. The right end of the window is ≥ w/2 + ℓ(w)/2 = A(w). Lemma B then applies twice. **SOUND.**
- **Lemma G** (15 distinct points in the narrow interiors, so at most one point of g in int Z ∪ D). **SOUND.**
- **Lemma K.** SOUND (definitional).
- **Lemma W.**
  - (i): five disjoint open chords of length ≥ 1 do not fit in (0,L) with L < 5.
  - (ii): Lemma B.
  - (iii) and (iv): extension to a tight quadruple, where 3+3+4+4 = 14 < 15.
  - **SOUND.**
- **Lemma FL.** e_i ≥ i−1 and f_i ≤ L−4+i give e_i ≤ α_i and f_i ≥ β_i. The free part is ≤ L−4 and misses ∪A_m. **SOUND.**
- **Proposition RS.**
  - (V1): n ≥ 3 on tight lines.
  - (V2): forced ⇒ not full, then W(iv). A 'pt' reason needs the coordinate in the OPEN A_m; I checked this, and a closed-end mutation is rejected.
  - (H1)/(H2): diagonal reflection.
  - **SOUND.**
- **Lemma CL.** All three cases k′ =, >, < k (same for m) are covered, and ord holds strictly at the closed box ends:
  - for k′ > k, o₁ = s₁ > o₁′ because I₁ = (inf Ω₁, s₁) is open;
  - for k′ < k, o₁ = s₀ < o₁′.

  P ∈ Π_λ(B) ⊆ O and P′ lie in a common grid g. The fifteen distinct points chosen from the narrow interiors avoid P, so they are exactly g∖{P}, since g has 16 distinct points and P′ ≠ P because the labels differ. The open rectangle is connected and lies in a union of pairwise disjoint open sets, hence in one of them, and its closure lies in N. **SOUND.**
- **Lemma FLL.** Forced ⇒ n(ξ₀) ≤ 3 by FL. The interval I is exactly the set of ξ ∈ T_k compatible with ξ₀: (a_k, σ(ξ₀)+(k−1)ℓ) for k > k₀, and (σ(ξ₀)+(k−1)ℓ, b_k) for k < k₀. This is the right direction.
  - Every such ξ is full by W(iv) and (i). The m-th long chord contains A_m, and connectedness then applies.
  - The horizontal version follows by reflection.
  - **SOUND.**
- **Lemma EN.**
  - q·u = P·u and q·u′ = P′·u′, so q ∈ N. I re-derived the coordinate formula.
  - |h_N| ≤ h₁ because w is strictly increasing in |h| on [0, √2−1].
  - N misses D and int Z.
  - **SOUND.**
- **Proposition RS+.**
  - (O): inscribed disk plus the disjoint-disks criterion.
  - (K): coordinate projections.
  - (E): induction over the chain of meeting open rectangles; corners may come from different rectangles because all of them lie in one N. The true h_N lies in some H_ν.
  - **SOUND.**
- **Theorem PR.**
  - (a): the D₄ normalisation maps the configuration into Φ. h ∈ (−(√2−1), √2−1] ⊆ [−HM, HM], and c ∈ [w_Z/2, V−w_Z/2]² ⊆ [½, V−½]².
  - (b): choose two squares containing all wide ones; D is the inscribed disk of one.
  - (c): immediate.
  - No case is missing. **SOUND.**
- **Lemmas NC and DC** (stated as not used). I checked both arguments and they are SOUND. DC is void at 21/20, because the interior T-gap 7831/10000 exceeds 2ρ₀ (exact). The certificate does not rely on either lemma.
- **Theorem H16W(21/20).** PR(a) + RS+ + the certificate (re-verified in Item 1). R₀ ⊇ ℛ, and the closed cells cover R₀ with face points in several leaves. **SOUND.**
- **Lemma-level control on ACTUAL configurations** (`adv_lemma_control.py 30`; exact rational rotations, exact containment and SAT disjointness). The configurations were:
  - 30 ZONLY (15 narrow + Z of random orientation, L = V);
  - 30 DONLY (15 narrow + a free disk, L = V; cell and brick layouts, random transposition);
  - 40 GAP (L = 4 + g > V with D at the crossing, Z = any square, including the cross g = 985/1393).

  At the certificate's sample resolution, every one of the following held:
  - W(i) and W(iii) on every tight line, Lemma A, FL (38,400 full lines), V1, "forced ⇒ n ≤ 3" (12,779 forced lines), and V2;
  - G on all sample points in the objects, and P and G on 8,000 sample grids;
  - every CL rectangle of every maximal catch box (4,740) lies inside ONE actual narrow square;
  - every FLL rectangle (153,348) lies inside ONE actual narrow square.

  Limitation: at L = V, Z always covered whole label rectangles, so partial catch boxes were exercised only with D.

## Item 3: the producer's "attack first" list

1. **CL: closed box ends, g∖{P}, connectedness.** SOUND (Item 2). Strictness at the box ends comes from the open I₁ and I₂. The non-degenerate box (i₀ < i₁, j₀ < j₁) is enforced by my verifier.
2. **FLL and W(iv).** SOUND. The direction of I was checked against ord and against the verifier formula t₀ + (k−k₀)ℓ. In the lemma control, all FLL rectangles lie in actual squares.
3. **Catching/compatibility equivalence.** SOUND (Lemma O "iff", comp "iff", Lemma K).
4. **Open/closed conventions.**
   - Chain overlap uses strict inequalities.
   - Closed cells share faces, and every face point lies in leaves that are all excluded.
   - The p = diagonal case is covered by non-S leaves, since S needs p_x0 > p_y1.
   - SOUND.
5. **Z enclosure near 45° (HM = 4143/10000, K).**
   - My Z test is exact, not an interval enclosure.
   - K takes w_min over the h-interval at its endpoints (and at 0 when the interval contains 0). This is valid because w is unimodal in |h| on [0,1): it increases up to √2−1 and decreases after.
   - h beyond √2−1 up to HM only adds redundant squares.
   - SOUND.
6. **Lemma-E enclosure.** SOUND, re-certified with parallelograms (a tighter enclosure than the producer's box).
7. **D₄ reduction.** SOUND.

## Item 4: negative and required-failure controls

- **E1 and E1V.**
  - `lp-branch/e1_rational_at_V.json` and `struct-extremal/e1v_certificate.json` each have 7 squares of width > 21/20 (and > 5479/5000). So M3 and H16-1 are vacuous for them, and H16W cannot apply: there are only 10 narrow squares.
  - Nothing claimed excludes E1 or its copies at V.
- **Required failures on the certificate** (`adv_zdisk_control.py`). I rebuilt the exact relaxation witnesses A and B from their statement: 15 axis squares + 2 disjoint free disks at L = 467/100 < V, validated exactly.
  - These satisfy every rule when Z is replaced by its inscribed disk.
  - Every leaf containing their four normalised parameters (p, c, 0) is REJECTED under inscribed-disk semantics: 8 leaves, of which 6 fail OQ and 2 fail G with "point outside object".
  - The same leaves pass with the full body of Z.
  - So the certificate really uses Z's body, and my verifier does not certify satisfiable relaxations.
- **Mutations** (`adv_mutations.py`, all required ones rejected):
  - Header: w₁ = 5479/5000; L = V ± small; HM = 4142/10⁴; h₁ = 25000/10⁶ and 41422/10⁵; NT = 3; w₁ = 1.096 (T-sets empty).
  - G witnesses: same label; swapped offsets (incompatible).
  - V2 witnesses: swapped line offsets; equal labels; 'pt' coordinate on the closed end of A_m.
  - V1: segment end moved outside its body.
  - E: target switched; one tilt interval dropped; F source with k = k₀; C source with μ = λ.
  - Misplaced witnesses: O, S and OQ put on other leaves.
  - Structure: last leaf removed; n_fail = 1 flagged; root split letter changed.
  - Informative (not required to fail): 209 of 300 alternative Lemma-E corner choices were rejected, and 18 chain reorderings were rejected with "does not meet".
- The partial file `partial_w1050.json.gz` (n_fail = 13, timeout) is rejected by the header check. The final file is the only certificate relied on.

## Item 5: scope, constants and coverage

- **F1 (OVERSTATED, wording only).** t(21/20) = 2·arctan((20−√359)/41) = 2.9415749…° (0.0513402 rad), which is **below** 2.9416°.
  - The value comes from a 50-digit bracket, labelled DISCOVERY, and is confirmed by the float value 2.94157494°.
  - M3 therefore proves τ₃ > t(21/20) ≈ 2.941575°, but **not** τ₃ > 2.9416°. A packing with τ₃ ∈ (2.941575°, 2.9416°] is not excluded.
  - The flat inequality "τ₃ > 2.9416°" appears in H16W_results.tex (combined conditions, line 104), in REPORT.md ("i.e. τ₃ > 2.9416°"), in the commit subject and in the claim title. Statements of the form "t(21/20) ≈ 2.9416°" are fine.
  - **Repair:** "τ₃ > t(21/20) = 2 arctan((20−√359)/41) ∈ (2.94157°, 2.94158°)". If a decimal is wanted, use "τ₃ > 2.9415°".
- **Exact constants.** h₁ = 25677/10⁶ ≥ m* = (20−√359)/41 (exact quadratic test). The r₃ bracket is exact: w(r₃) < 21/20 ≤ w(r₃ + 2⁻³²). F15 is contained, since cos(1/64) + sin(1/64) ≤ 1.0155030 < 21/20.
- **Coverage.**
  - With the accepted results CM9 (τ₁ > 9°), F15 (τ₃ > 1/64 rad) and H16-R3 (τ₂ > t(5479/5000)), the set excluded only by M3 is exactly 𝒩 = {τ₁ > 9°, τ₂ > t(5479/5000), 1/64 < τ₃ ≤ t(21/20)}.
  - Within C14 (τ₄ ≤ 1/64), the pair-rank corollary is equivalent to τ₂ > t(5479/5000) and forces only TWO wide squares. The third exceptional square with tilt in (1/64, t(21/20)] is new coverage, so M3 adds C14 coverage. Removing the boxes {m_i ≤ r₃} is valid because r₃ < m*.
  - Outside C14, the new part is 1/64 < τ₄ ≤ τ₃ ≤ t(21/20).
  - WP147 and the other accepted items do not change this tilt-profile comparison.
  - **SOUND.**
- **Labels and dependencies.**
  - Float generator, campaign and probe runs are labelled discovery.
  - Larger widths are stated as open, with no survivor claimed, and the 13 residual cells are not called coverage.
  - The dependencies (370fcae/eb7d432) are stated.
  - The other certificates (521/500, 207/200, 1029/1000, 127/125, 1) are implied by 21/20; I did not re-audit them.
- The producer's two execution copies do not matter for validity: the committed final file was verified from the root.

## Remaining gap

- H16W(w₁) is open for w₁ ∈ (21/20, w_T ≈ 1.0958768).
- M3 does not touch packings with τ₃ > t(21/20).
- G and OPT are unchanged.
- Before promotion: the Team A cross-audit and master inspection. Also apply the F1 wording repair in the claim title and summary.
