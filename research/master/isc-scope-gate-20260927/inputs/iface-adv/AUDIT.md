<!-- Transcribed verbatim by the Team B spawner on 2026-09-25 from the iface-adv
worker's final reply (workflow wf_2f641b79-9ed); the worker's AUDIT.md write was
blocked by the harness. -->

# AUDIT — iface-adv, B-20260924-011 stage 1 (non-author)

**Object.** `teams/team-b/runs/20260924-07/iface/` (untracked at 2378ad50; no producer commit yet). I bound the audit by sha256 to these files:
- INTERFACE.tex 9057c113…
- MECHANISM.md 8e004a69…
- check_interface.py 9c94ede2…
- CERTIFICATE.json cbc6e4f0…
- COUNTEREXAMPLE_S1.json 772b1c7d…
- CHECKS.json 56857654…

**Inputs** are at origin/main 7779d0f2:
- WITNESS_SIMPLE.json 1436aff5…
- WITNESS.json bd56e000… (copied byte-identically to `iface-adv/inputs/`)
- e1v.json 80517f41…
- archive E1 record `candidate_data.json` 3928c7e5…

**Replay:** `python teams/team-b/runs/20260924-07/iface-adv/adv_check.py`. It takes about 1 s, prints PASS 1–10b and then "PASS: iface-adv exact controls complete", and writes a deterministic AUDIT_CHECKS.json.

My code is independent of the author's. It does not import the author's module. It computes support values, gaps and wall slacks by projecting exact rational vertices, rather than from the closed form h. It uses Fractions throughout. The one float LP is labelled as discovery, and every point it produces is re-verified exactly.

Author replay: run on a scratch copy, it produced a byte-identical CHECKS.json. The TeX compiles to 7 pages with one 2.7 pt overfull box.

## Verdicts

| Item | Verdict |
|---|---|
| 1 Quantifiers, domain, boundary | SOUND |
| Lemmas 1.1–1.3 | SOUND |
| Lemma 2.1 (SAT for closed squares) | SOUND |
| Lemma 3.2 (stress identity) | SOUND |
| Theorem A | SOUND (openness is load-bearing and stated correctly) |
| Theorem B: B1 / B2 / B3 / B4 | SOUND / SOUND / SOUND / SOUND |
| Prop. 5.2, Cor. 5.3 (instance, boxes) | SOUND |
| Prop. 5.4 (collectivity) | SOUND as worded; wording repair R3 |
| Prop. 6.1 (S1 false) and the Section 6 threshold sentence | SOUND-WITH-REPAIR (R1, R2) |
| Hidden E1 topology or partition assumption | SOUND (none hidden) |
| Noncircularity | SOUND |
| Controls (witness, E1V, E1, contact) | SOUND |
| k=7 consumer assessment | SOUND (not available; sharpened below) |

## 1. Quantifiers and conventions

- Squares are closed unit squares Q(c,u) in the closed container [0,L]².
- Contact is allowed; only interior-disjointness is required.
- Hypotheses apply only to the ten stressed pairs and the seven stressed walls.
- Theorem A: frames exactly u*, and centres in the open set D(u*).
- Theorem B: |ε_i| ≤ η and ‖c_i − c_i⁰‖∞ ≤ ρ, plus the branch-forcing condition (BF).
- Squares 0, 2, 5, 6, 9, 10 and 14 are unrestricted.

These are consistent throughout.

## 2. Proof steps

**Lemmas 1.1–1.3.**
- The support formula is correct.
- The relative-angle formula checks out: cos(φ*+a−b) and sin(φ*+a−b).
- The Taylor bound holds: f'' = −f and |f| ≤ √2, and √2/2 ≤ 3/4.

**Lemma 2.1.**
- The separation theorem is applied to the open interiors, then extended to the closures by continuity.
- The four side normals of either square are π/2 apart, so the arcs between consecutive normals have length at most π/2.
- n·u = 0 exactly at ±Ju, which is in N_ij, so the signs of the four products are constant on each closed arc. Hence σ_n = n·w on the arc.
- Suppose some interior point t_m has σ ≥ 0. The closed nonnegativity interval of length π containing t_m cannot sit strictly inside an arc of length at most π/2. So at least one arc endpoint in N_ij has σ ≥ 0.
- Every case is covered: m at an endpoint, and w = 0.

**Lemma 3.2.** I checked the algebra: the centre terms cancel by F_i* = 0, and the L-terms sum to L. I also verified the identity exactly at perturbed rational frames: Σλσ + wall slacks = L − P(u,c) at 48 box samples, where P(u,c) = Φ(u) − Σλ_k(n_k − n_k*)·(c_j − c_i) is the frame-dependent part.

**Theorem A.**
- By SAT some normal separates. By the strict inequalities defining D, that normal must be n_k*.
- Openness is essential. My exact control:
  - Take A = Q((1/2,1/2), e_x) and B = Q((19/14,19/14), (3/5,4/5)) with L = 72/35.
  - Certificate: pair (A,B) with owner A and n = e_x, λ = 1, plus a left wall on A and a right wall on B. It is balanced, with Φ = 12/5.
  - The configuration is legal, with contacts on the separating normal and on the walls.
  - The only separating normal is (3/5,4/5), with gap exactly 0. So the configuration lies on the boundary of D, and L < Φ.
  - Theorem A would therefore be false on the closure of D; it is stated for the open D.
- I also re-verified the author's Example 5.4 exactly: legal, inside the open D, σ = 0, Φ = L.

**Theorem B.**
- **B1.** n = R(ε_m)n°. The difference |n − n°| is at most η, and ‖Δc‖₂ ≤ 2√2ρ ≤ 3ρ. The lower bound h ≥ ℓ uses |e| ≤ 2η. I re-derived and re-implemented BF and its sign conventions.
  - Samples: the largest non-designated, non-twin gap was −0.047.
- **B2.** Both h_{u_p}(n_k) and h_{u_o}(n'') equal ½(|cos(ε_o−ε_p)| + |sin(ε_o−ε_p)|), so σ_k − σ_{n''} = (n_k − n'')·d. The mean-value bounds 2η² and 2η are correct.
  - Samples: max |σ_k − σ_{n''}|/τ_k = 0.987 (holds, nearly tight).
- **B3.** The signs are correct.
  - My exact symmetric differences at t = 1e-9 reproduce g_m to better than 1e-6 for all ten squares. They also reproduce the |ε| kink coefficients from twin pairs and axis walls.
  - My Δ equals the author's Δ exactly, as strings, for all three boxes.
  - The 16 corner samples, plus 8 samples at the most adverse frame choice with kinks taken into account (P − Φ* = −3.41e-4 against −Δ₀ = −7.49e-4), all satisfy B3.
- **B4.** Follows from B1–B3.

**Disjunctions, enclosure directions, open versus closed.**
- The SAT disjunction is resolved only by the explicit hypotheses D or BF. Both use strict inequalities.
- The wall brackets and σ_k ≥ 0 enter as lower bounds on L − Φ, which is the correct direction.

**Hidden assumptions.** None. The pairs are E1's active contacts (E1's weighted slack is 3.5e-61), but the branch region is an explicit hypothesis. The components are labels only.

**Noncircularity.** The certificate is the Lagrange/LP dual of one fixed SAT branch at fixed frames. It is not a renamed full SAT disjunction, and it assumes no global lemma. Reaching the branch region is G2 and is not assumed.

**Instance claims.** All reproduced by my code:
- Φ* = a/b ≈ 4.6755300936046673. Constant over the witness, E1V, the full witness and random centres, with exact force balance and M = 1.
- The boxes (1/2000, 1/100) → 4.6750045 and (1/1000, 1/200) → 4.6745603, both above 2337/500.
- The E1V-referenced box → 4.6750324 ≤ V.

**Prop. 5.4.** Reproduced: each overlapping cross pair is individually repairable by a 1/500 shift, with all ten squares still contained, and the other 40 pairs are already disjoint.

**Prop. 6.1.**
- The configuration is legal and contained, with L′ ≈ 4.6731057 < 2337/500.
- Square 7 is rotated by exactly 2·atan(1/250).
- All ten designated gaps are exactly 0.
- The centre sup-distance is exactly 1/100.
- Remark: L′ ≈ Φ* + g₇ε₇ ≈ 4.67312, the first-order prediction.
- Repairs R1 and R2 apply.

## 3. Controls

**Joint witness (both files).**
- WITNESS_SIMPLE: L − Φ* = −1.5301e-3. D margin −0.05657. Stressed wall slacks ≥ 1.35e-6.
- WITNESS.json at 7779d0f2: L ≈ 4.6739874. L − Φ* = −1.5427e-3. D margin −0.05657. Wall slacks ≥ 3.6e-11.
- Both files:
  - the ten overlaps match the master list exactly;
  - the short-neighbour components are the six listed ones;
  - all intra-component pairs are disjoint;
  - negative designated gaps occur exactly on (1,7), (3,15), (4,16), (7,15) and (12,13).

Excluded: SOUND.

**E1V retained.** 136 pairs disjoint, all contained, D margin −0.05578, minimum designated gap 1.49e-5, V − Φ* = 6.99e-5 exactly equal to the weighted slack.

**E1 (60-digit record).**
- Frame deviation from u*: cluster 1.45e-13 rad, square 7 4.03e-13 rad.
- BF holds at the E1-centred box (worst −0.0558).
- Bound − U = −2.15e-13, so E1 is not excluded.
- P(E1) − Φ* − g·ε = −5.7e-27. U − P(E1) = 3.5e-61.

This independently confirms that the exact-frame statement is consistent with E1, and that the author's "Φ* − U ≈ 1.2e-13" (measured: 1.1636e-13) is correct.

## 4. New information and cross-component coupling

- The witness satisfies the 136 distance-angle rows and all within-component constraints. Neither of those can exclude the box.
- The master's all-chord and WALL-ADAPTIVE-CORE rejections use squares 0 and 10, which the certificate leaves free. The scopes differ, and neither implies the other.
- SHARED-ANGLE (fixed centres) was not tested. Neither side covers the other's domain.
- Rejecting the witness point itself is not new, since it overlaps. What is new is the domain: the fixed-frame polyhedron and the pose boxes.

Cross-component coupling is genuine. The drop-set test was run in the fixed-frame box with ρ = 1/200 at L = 2337/500, with points re-verified exactly:
- Dropping (1,7), (4,16), (4,8) or (7,8) alone gives a legal ten-square point, so each is necessary.
- For (3,15), (7,15), (12,13), (3,13), (11,12), (11,16) and {(3,15),(7,15)} I found no point. This is inconclusive: it is not an exclusion.

So A–B and A–D are proven necessary, but "four components" is not a proven minimum for the box. Exploratory runs outside the replay: at ρ = 1/100, (7,15) can be dropped; at ρ = 1/50 every cross pair can be dropped individually.

## 5. Consumer and k=7

I agree that the consumer is not available. As control/STATUS.md states, no accepted result reduces an optimum to E1's contact pattern or its neighbourhood.

Sharpening: u* is 4.03e-13 rad from E1. Any Theorem B box containing E1 therefore gives a bound below U (by 2.15e-13 already at the smallest such box). A G1 certificate for an E1 leaf would need E1's exact algebraic frames.

Pointer: the legacy record `candidate_data.json` stores a numerical 45-entry `stress_support` that uses squares 0, 5, 10 and 14. I did not audit it.

## Repairs

- **R1.** Add the box (1/1000, 1/100): BF holds and Φ* − Δ ≈ 4.6744752 > 2337/500, checked exactly. The threshold sentence in Section 6 depends on it.
- **R2.** In Prop. 6.1, state that the seven short edges within I, and their unique caps, are unchanged from the witness (checked exactly). Both readings of S1 are then refuted.
- **R3.** Two wording fixes:
  - "open polyhedron" means open in centre space at frames exactly u*, and this slice lies 4.03e-13 rad from E1 at U < Φ*;
  - the four-component description is not a minimality claim.
- **R4 (optional).** A Δ that accounts for the kink terms would roughly double the admissible η.

Nothing is false, and the originals must not be overwritten.

**Classification (conditional, pending master review):** Kandidat für einen Fortschritt in Aufgabe B-011. This covers a local proof ingredient and a method obstruction (S1). The adversarial check is now done. There is no scalar change (461300/99853 < s17 ≤ U) and no k=7 closure.

FILES: (under `C:\Users\Lucas\Documents\Programmieren\17squares-team-b\teams\team-b\runs\20260924-07\iface-adv\`, LF)
- adv_check.py d87569e94ea12ce59cc75b9cf403c3bfff16c79aa7c7af63f68614d5926e1d3f
- AUDIT_CHECKS.json c3de57e6b985ed24ecaeeb71b0a0a2fab270af07d83207f6d479c7bc62dfa2b7
- checkpoint.json 3899e88170cdee295b4020fb393d58d70238f7d34a1a13d12ef854676bb591bd
- inputs/WITNESS.json bd56e0001fe2a4dc12a27cceb3e24f488272cf1ebf8af61609d91c320147b436
