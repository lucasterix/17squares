# REPORT — TEAM-B-R02-H16W (H16W(21/20), Corollary M3)

Provenance: transcribed by the Team B spawner from the final reply of `h16w` (wave-5 workflow `wf_eb7965eb-8f4` (queue revision 4, 2026-09-23/24)); report `.md` writes are blocked for subagents. Two execution copies of this worker ran from ~22:22Z (spawner message; see `../../20260923-02/PLAN.md` "Incident" and `cert/sub/COORDINATION.txt`). This file is the final reply of the copy that returned to the workflow (21/20); the other copy had reported 521/500 at ~22:58Z. The committed files (claim.json, H16W.tex, checkpoint.json: 21/20) are authoritative. Excluded from Git by the spawner: `cert/cert_w1_full.json` (w1 = 1 method-validation certificate, 6.9 MB) and the merge inputs `cert/sub/` (hashes in `EXCLUDED_FILES_MANIFEST.json`); the final certificate `cert/cert_w1050.json.gz` is verified from the root.

## h16w final reply

**Result:** H16W(w₁) is proved exactly for **w₁ = 21/20** (tilt t(w₁) = arcsin(w₁/√2) − π/4 ≈ 2.9416°, 0.051340 rad). Status is **candidate**: no non-author audit has been done yet. The target 5479/5000 was **not** reached, and this result is not a claim about it.

**Exact statements (domain L ≤ V = 11689/2500; squares closed, disk open, interiors pairwise disjoint, boundary contact allowed):**
- **Theorem H16W(21/20).** Take fifteen closed unit squares of width |cos θ|+|sin θ| ≤ 21/20 and one closed unit square Z of any orientation in [0,L]². They leave no open disk of radius 1/2 inside [0,L]² that misses all sixteen interiors. The same holds for every w₁′ ≤ 21/20.
- **Corollary M3.** Every admissible 17-square packing with L ≤ V has at least 3 squares of width > 21/20, i.e. τ₃ > t(21/20) = 2·arctan((20−√359)/41) ∈ (2.94157°, 2.94158°) (safe decimal: τ₃ > 2.9415°). [Spawner correction 2026-09-24, F1 of h16w-adv and Team A 8603ff1/81c9d845: the transcribed reply said "τ₃ > 2.9416°", which overstates M3.]
- **Corollary H16-1.** H16 holds whenever at most one of the sixteen squares has width > 21/20.
- **Proof chain in H16W.tex:**
  - Dependencies: only Lemmas A, B, the first half of C, and E of H16.tex at 370fcae. These are master-accepted with H16-R3 at eb7d432. The bijection, Lemma D, Lemma F, CM9, F15, the pair-rank corollary, RP/MP/TKPG/TA1/SC1 are not used.
  - New lemmas:
    - CL: catch box → labelled rectangle inside one narrow square.
    - FLL: forced line → full-line rectangle.
    - EN: Lemma E for narrow squares.
  - Proposition RS⁺: the complete rule list O, K, G, V1, V2, H1, H2, E.
  - Theorem PR: the packing-to-rule implication (L→V, D₄ normalisation, parametrisation).
  - Certificate section: the exact tiling, every enclosure direction, and the convexity argument.

**Certificate:** `cert/cert_w1050.json.gz` has 113,923 leaves; the verifier passes in 110 s.
- It was built from 37 generator subtrees merged into `cert/partial_w1050.json.gz`. Of that file, 113,301 leaves were checked exactly and 13 residual cells (share 1.4·10⁻⁸ of the parameter box) were listed exactly. Those 13 cells were then regenerated fresh (each closed in ≤ 7 s) and grafted in.
- The final file is verified from the root, and the merge/graft tools are not trusted.
- Also certified: 521/500, 207/200, 1029/1000, 127/125 and 1. The case w₁ = 1 is method validation only, because it lies inside the fifteen-core domain.

**Replay (repo root, stdlib, never -O), H=teams/team-b/runs/20260923-01/h16w:**
- `python $H/h16w_certificate.py $H/cert/cert_w1050.json.gz` → `H16W CERTIFICATE PASS`
- `python $H/h16w_residual.py $H/cert/partial_w1050.json.gz` → `RESIDUAL LISTING DONE (13 residual cells; not a certificate)`
- `python $H/h16w_lemmas_check.py` → `H16W LEMMA CONSTANTS PASS`
- `python $H/controls/mutation_test.py $H/cert/cert_w1050.json.gz` → `MUTATION TEST PASS` (11 mutations, all rejected)
- `python $H/controls/soundness_targets.py 21/20` → `SOUNDNESS TARGET CONTROL PASS` (31 target runs; 89 at the earlier widths; the cross is never certified)
- `python $H/controls/zdisk_control.py 21/20` → `ZDISK CONTROL PASS`
- `python $H/controls/random_control.py 21 20` → `RANDOM CONTROL PASS`
- `python $H/controls/e1_control.py` → `E1 CONTROL PASS` (E1 and E1V are vacuous: each has 7 wide squares)

**Coverage (sorted tilts, revisions 5 and 6):**
- Accepted: CM9 (τ₁ > 9°), F15 (τ₃ > 1/64 rad), H16-R3 (τ₂ > 5.79°), and the pair-rank corollary.
- The pair-rank corollary forces at least **two** wide exceptional squares, not three. This matches the master's correction 14a1856 and MASTER_LEMMAS.tex.
- New from M3: exactly the set N = {τ₁ > 9°, τ₂ > t(5479/5000), 1/64 rad < τ₃ ≤ t(21/20)}. It has two parts:
  - (i) **Inside C14**: the third exceptional square satisfies m = tan(t/2) ≤ r₃ = 110276394/2³² (exact bracket). The pair-rank corollary does not exclude these.
  - (ii) **Outside C14**: 1/64 < τ₄ ≤ τ₃ ≤ t(21/20).
- M3 contains the F15 conclusion, since 21/20 > cos(1/64) + sin(1/64).

**Remaining gap and obstruction data:**
- H16W(w₁) is open for w₁ in (21/20, 1.0958768). For w₁ ≥ 1.0958768 the tight sets are empty, so the mechanism says nothing there. That is an obstruction of the mechanism, not a proof that H16W fails.
- The larger widths I tried (1.06, 1.07, 1.075) timed out with minimum-width failures. Most of them sit at the wall: D touches x = 0 and Z is at −45°.
- At 1.07, 36 of 243 sampled points are certified by no rule at N_S = 16. The point I re-checked (p = (0.5, 1.29555)) is certified by rule E at N_S ≥ 32, so these are sampling-resolution survivors, not survivors of the continuum rules. No exact survivor is known. Reopening path: N_S ≥ 32 with the subtree/graft pipeline.
- The float campaign (227 starts) found nothing below 4 + 1/√2.
- Exact method-limit witnesses: 15 squares + 2 disks fit at L = 467/100, so Z's full body is necessary.
- Team A rd-zone-2 (unaudited): its K3 bounds the maximal tilt, not τ₃. It is independent of M3, so the H16-1-only fallback does not apply.

**Adversary should attack first:**
1. Lemma CL: the partner-offset order at closed box ends, the claim that the fifteen chosen points are exactly g∖{P}, and the connectedness step.
2. Lemma FLL and W(iv): forced ⇒ not full ⇒ every compatible line full, and the direction of the compatible interval.
3. The catching and compatibility equivalence.
4. Open/closed conventions: rectangle overlap and face points of the tiling.
5. The Z enclosure near 45° (HM = 4143/10000, K witness).
6. The Lemma-E enclosure.
7. The D₄ reduction.

**Process notes for the spawner:**
- From about 00:22 local, two execution copies of this agent (a5249c57ca21af45c) acted in this directory, each with its own context. Their tool calls are interleaved in `tasks/a5249c57ca21af45c.output`. The protocol is in `cert/sub/COORDINATION.txt`. The files (`claim.json`, H16W.tex, `checkpoint.json`: 21/20) are authoritative over either copy's reply.
- The directory is 17 MB. `cert/cert_w1_full.json` is 6.9 MB uncompressed and `__pycache__/` is present; please exclude both from commits. The PDF was built only in `%TEMP%\tb_tex_h16w` (13 pages, no undefined references).
- REPORT.md was not written; the full report text follows.

---

# REPORT — TEAM-B-R02-H16W (h16w, run 20260923-01, resumed rev 4, rev-5/6 notes applied)

- **Claim ID / family:** TEAM-B-R02-H16W, B-CM9X count extension (grid/defect-budget covering; not the blocked tilt extension).
- **Producer:** worker h16w; no commit yet. Inputs: H16.tex / r3 at 370fcae (master-accepted at eb7d432), h16-adv 15ace68, Team A ef27daf, MASTER_LEMMAS.tex eb7d432, TEAM_B_NEXT 14a1856.
- **Status:** candidate, exact-replayed by the producer only.
- **Domain:** L ≤ V; fifteen closed unit squares of width ≤ w₁ (|h| = |tan(θ/2)| ≤ h₁ = 25677/10⁶); one arbitrary closed unit square Z (θ ∈ (−45°, 45°], h ∈ [−4143/10⁴, 4143/10⁴]); one open disk D of radius 1/2 with D ⊆ [0,L]²; interiors disjoint; contacts allowed.
- **Statement:** H16W(21/20), with Corollaries M3 and H16-1 as stated above.

## Proof or certified construction
- **Structure of H16W.tex:** H16W_lemmas / H16W_rules / H16W_cert / H16W_results / H16W_limits.
- **Lemmas:** O (offsets); comp (exact compatibility); P (per-square grid point); G (defect budget: int Z ∪ D holds at most one point of each grid); K (catching); W (window counts n ≤ 4, Σ ≥ 15, n ≥ 3, and no two compatible lines with n ≤ 3); FL (full lines contain 𝒜₁…𝒜₄; free part ≤ L−4); CL; FLL; EN.
- **Proposition RS⁺:**
  - (O) |p−c| ≥ 1 and D ∩ int Z = ∅.
  - (K) Z ⊆ [0,L]².
  - (G), (V1), (V2), (H1), (H2).
  - (E) chains of overlapping labelled rectangles lie in one narrow square N, whose Lemma-E points avoid D ∪ int Z for every narrow tilt.
- **Theorem PR:** packing / H16 / H16W configurations reduce to a parameter in ℛ = Φ × [½, L−½]² × [−HM, HM] that satisfies every rule.
- **Certificate:** closed bisection tree of R₀. Membership tests are outward (D and inscribed-disk tests by exact maximal distance; the Zs test by interval products of cos/sin enclosures, monotone in h). Box containment follows from convexity. The Lemma-E box uses monotone s² and increasing sc on each tilt interval.
- **Relaxations:** exact method-limit witnesses A and B (15 squares + 2 disks at L = 467/100) and C (14 squares + 3 disks at 23/5). These are relaxations, not packings.

## Reproduction
- **Commands:** as listed in the reply above (verifier, residual listing, lemma constants, and the controls C1–C6).
- **Regeneration (discovery only):** `cover_search.js`, `cover_search_v2.js` (SUBPATH option), `merge_subtrees.py`, `graft_subtrees.py`. These are float generators that are wall-clock limited; only the verifier output is evidence.
- **Key hashes (working copy, LF):**
  - `cert_w1050.json.gz` sha256 f8f5c465…a64df5
  - `h16w_certificate.py` sha256 470a117f…ac1ac4e

## Adversarial checks
All checks below are by the producer; a non-author adversary is pending.
- **C1** Cross 4+985/1393 with Z axis-parallel: never certified (89 + 31 target runs).
- **C2** Disk-only runs on witnesses A and B: never certified.
- **C3** H16 exact exports and float optima: never certified.
- **C4** E1 / E1V: vacuous.
- **C5** Random exact configurations: all lemmas hold; the loose-set mutation is detected.
- **C6** Mutation tests: 11 of 11 rejected on three certificates.
- **Vulnerable steps:** the seven adversary targets listed in the reply above.

## Coverage gained and exact remaining gap
- **New exclusion:** the set N (C14 part (i) and non-C14 part (ii)), as described in the reply above.
- **Open:**
  - H16W for widths in (21/20, 1.0958768).
  - The set {τ₁ > 9°, τ₂ > t(5479/5000), τ₃ > t(21/20)}, inside or outside C14. [Spawner correction, N1: the transcribed reply said "τ₃ > 2.94°".]
  - G and OPT.
- **Reopening criterion:** larger w₁ via finer sampling (N_S ≥ 32) or adaptive catch boxes near the offset-range ends. The observed failures are sampling-resolution effects, not rule-system survivors.
