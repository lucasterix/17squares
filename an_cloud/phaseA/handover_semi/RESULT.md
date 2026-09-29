# RESULT a3a-semi-handover (29 Sep 2026, 19:04–20:00 CEST)

Directory: `/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/A/a3a-semi-handover`

CPU used: about 0.21 CPU-h (cap 1). Everything ran at `nice -n 15`, one process at a time.

## Gate report

A3a:

- **wall-touch lemma exact:** YES. Two paths, flint half-extent and Fraction vertex-based, give 12 zero and 40
  positive core gaps; the smallest positive gap is 0.58328; 4/4 NCs are detected; exit 0.
- **checker two paths agree:** YES. The flint/arb path and the Fraction path agree on every request; a third
  path in Node.js/BigInt agrees on 495/495.
- **tests:** run_tests 513/513 PASS (exit 0); FLOAT cross-check 1200/1200 agree with 0 violations in 4744
  samples; native bnb2 nodes 8/8 leaf checks PASS (4 images × 2 r) with 48/48 sibling checks FAIL (24 siblings × 2 r); JS 495/495.
- **NCs:** 30/30 checker NCs, plus 4/4 wall-touch NCs, plus 106/106 target-region widenings that fail.
- **uniform radii:**
  - r = 3/100: 0.0239792655506304…; the draft's 0.02389 is valid but not sharp.
  - r = 17/500: 0.0279925874908018…; the draft's 0.02789 is valid but not sharp.
- **per-square table:** YES. It is in `tex/tab_allowance.tex` and `logs/allowance.json`, with the exact target
  rectangles in `logs/target_regions.json`.
- **format:** `a3a-semi-handover/1`. It has a JSON schema and a bnb2 adapter (in-memory node or the `residual`
  leaves of `events.jsonl`). The CLI has single, `--search` and `--batch` modes; exit codes are 0 PASS,
  1 FAIL, 2 input error, 3 disagree.

## Summary

**Wall-touch lemma.** Status: VERIFIZIERT-EXAKT. The computation is exact from `e1_exact.json` in
K = Q[t]/(P_t). The gaps x − h, U − x − h, y − h and U − y − h use h = (|cos| + |sin|)/2. The E1 core squares
touching each wall are exactly:

- x = 0: 1, 6, 15;
- x = U: 5, 11, 14, 16;
- y = 0: 11, 12;
- y = U: 1, 10, 14.

Twelve gaps are the zero element of K. The other 40 core gaps are positive, the smallest 0.58328.

- **Path A** uses python-flint. t0 is isolated by flint itself and must lie inside the JSON interval; the gaps
  are fmpq_poly reduced mod P_t; signs come from arb.
- **Path B** uses fractions and a different formula. The vertices are recomputed in exact K arithmetic and
  equal all 68 JSON vertices; touching means that some vertex coordinate is the zero element.
- **Negative controls, all detected:** container U − 1e−9, square 1 shifted by 1e−9, wrong half-extent,
  corrupted vertex.
- **Consequence.** Every member of Fam touches all four walls. This is BEWIESEN.

**Translation lemma.** Status: BEWIESEN given SEMI-E1 C(i)/x(i). For L < U and t ∈ [0, U−L]²:

- P + t is a packing in [0,U]²;
- δ(P+t) > r for r ∈ {3/100, 17/500}.

Otherwise a minimising g′ gives g′(P+t) ∈ Fam, which touches all four walls, but P + t misses one wall of each
pair.

**Commuting lemma.** Status: BEWIESEN. With the centred placement t_L = ((U−L)/2, (U−L)/2) and
Φ_L(x) = xL/T + (U−L)/2, we have Φ_L∘g_T = g_U∘Φ_L, and g acts on angles mod π/2 by det(g).

**Handover theorem.** Status: BEWIESEN modulo SEMI-E1 C(i)/x(i), LE1 Prop. 3.3 and Kleddamag's
s17 > 4.66001. Suppose a node has an injective map κ from the 13 core labels to classes with n = 1, a frame
element g and r ∈ {3/100, 17/500}, and satisfies:

- **(P)** |X·L/T + (U−L)/2 − a_i| ≤ r at both corners of the g-image of the box, for L ∈ {L_min, U}, in x and y;
- **(A)** the half-angle tangent window around ψ_i with the sign condition.

Then no packing of side L < U realises the node. The corner test suffices because e is affine in X and in L.

**Checker.** `code/check_semi_handover.py` decides (P) and (A) exactly with two independent paths:

- **Path A:** flint and arb at 400 bits; D4 as matrices; θ from atan2; arb tan.
- **Path B:** Fraction only; its own D4; the U and a_i enclosures from interval Horner; the exact identities
  c(1+t²) = 1−t², s(1+t²) = 2t, c7(1+w²) = 1−w², s7(1+w²) = 2w, so tan(|ψ_B|/2) = (1−t0)/(1+t0) and
  tan(ψ7/2) = w0; tan(r/2) enters through a rational lower bound.
- **Search:** a float prefilter that may skip a pair but never accepts one, then a bipartite matching, then
  verification by both paths.
- **Batch:** all residual leaves of a bnb2 run directory.

## Tests

The suite gives 513/513, with the paths never disagreeing.

| group | tests | content |
|---|---|---|
| T1 | 2 | E1 poses at side T |
| T2 | 64 | 8 D4 images × 8 elements; only the inverse passes |
| T3 | 16 | 0.02 / 2° boxes centred on E1 pass for all images and both r |
| T4 | 208 | position thresholds at ρ± − 0.01 ± 1e−9 fail exactly there, and only for the shifted square |
| T4 | 62 | chain windows [K0, K1] pass; K0 − 1 and K1 + 1 fail |
| T5 | 30 | negative controls |
| T5 | 3 | positive controls |
| T6 | 5 | search |
| T7 | 4 | adapter |
| T8 | 4 | CLI |
| T9 | 9 | batch, coarse chain, malformed input |
| T10 | 106 | exact target rectangles |

The negative controls in T5 are:

- wrong labels ×4, and a non-core class used for a core label;
- missing core squares ×2;
- wrong frame element ×7;
- r = 1/25, 7/200 and 1/100 rejected; L_min = 4.661 rejected;
- a box between the two radii: FAIL at 3/100 and PASS at 17/500;
- n = 2 and a non-injective labelling;
- wrong sign sets ×3;
- an oversized box and a full chain;
- a wrong side or chain, and an unknown class.

Further evidence:

- **FLOAT cross-check.** 1200 random nodes (593 PASS, 607 FAIL), evaluated directly without the commuting
  lemma: 1200/1200 agree; 4744 interior samples, 0 with δ > r.
- **Native bnb2 nodes.** This uses copies of the cloud's `make_pattern_root.py`, `bnb.split_children` and
  `basin_match.match`. For 4 D4 images of E1 it runs 83 E1-guided splits each. The cloud's membership test
  confirms E1 in every step. The leaf PASSes for both r with the inverse g, and its certificate request
  re-verifies; the siblings FAIL.
- **Third path.** Node.js with BigInt: 495/495 verdicts agree.

## Numbers

**Uniform radii.** Status: exact, BEWIESEN (closed form) and VERIFIZIERT-EXAKT (values, two paths).

ρ_unif(r) = (r − κ_max)·T/L_min, with κ_max = (U − L_min)(U/2 − 1/2)/U = 0.0061003319363846 and
T/L_min = 1.00333048504.

| r | ρ_unif(r) |
|---|---|
| 3/100 | 0.0239792655506304 |
| 17/500 | 0.0279925874908018 |

**Per-square allowances.** Each coordinate interval passes iff it lies in [c − ρ⁻, c + ρ⁺], with
c = T·a/U. The middle squares keep r·T/U, which binds at L = U. The maximal passable width is:

- 0.053979 to 0.06 for r = 3/100;
- 0.061992 to 0.068 for r = 17/500.

**Chain windows** (g = id, k1 exclusive):

| squares | r = 3/100 | r = 17/500 |
|---|---|---|
| axis squares | k1 ≤ 90 | k1 ≤ 102 |
| B squares, sign −1 | k0 ≥ 2072, k1 ≤ 2274 | k0 ≥ 2058, k1 ≤ 2288 |
| square 7, sign +1 | k0 ≥ 1887, k1 ≤ 2086 | k0 ≥ 1874, k1 ≤ 2099 |

## Corrections to prior work

1. **SCHNITTSTELLE §3: uniform radii.**
   - The draft's 0.02389 and 0.02789 equal r − κ_max. The draft drops the factor L/T in d·L/T.
   - They are valid but not sharp. The exact radii are larger by the factor T/L_min: 0.02397927 and 0.02799259.
2. **SCHNITTSTELLE §4: box width.**
   - The draft says a position box can pass only if it is at most 0.048 wide (0.056 for r = 0.034).
   - This holds only for boxes centred at c_i. The exact maximal passable width is ρ⁺ + ρ⁻, which is 0.053979
     to 0.06 for 3/100 and 0.061992 to 0.068 for 17/500.
   - So a well-placed box of width 0.05 can pass.
3. **SCHNITTSTELLE §4 and SCHRITT2: res_deg.**
   - res_deg = 2° does not guarantee the angle test, because the window is ±r = ±1.7189° for 3/100 and
     ±1.9481° for 17/500.
   - Use res_deg ≤ 1.7° or ≤ 1.9°, or use the exact test as the leaf test.
4. **Own correction during this run.**
   - A first float-derived table of target rectangles printed the lower bound 0.470000. The true bound is
     0.4700000000000000047, so the printed value was unsafe by 5e−18.
   - Test T10 caught it, and the table was replaced by exact inward rounding.
5. **Note, not an error: scaling wording in FRAMEWORK.**
   - FRAMEWORK §8 says "scaled about the container centre", while §0 says "about the origin". The two agree
     up to a translation.
   - The checker implements §0 (c^T = (T/L)·c), as the SCHNITTSTELLE does.

## Open

- **No real nodes yet.** No real `bnb2_e1p` residual node exists (29.09.). All nodes are synthetic or native by
  construction.
- **LaTeX not compiled.** No offline TeX is available: the tectonic cache is incomplete. Environments, braces
  and references were checked by script.
- **Inherited status.** The theorem inherits the status of SEMI-E1 C(i)/x(i) (BEWIESEN modulo
  VERIFIZIERT-EXAKT) and of Kleddamag (external).
- **Scope.** The handover certifies single nodes only; covering all E1-pattern packings stays with the cloud's
  B&B and tree replay.
- **No independent review yet.** The tex (Lemmas 3–4, Theorem 6) has not been reviewed independently.
