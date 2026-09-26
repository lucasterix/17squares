# RESULT p2-s7-front: external front check (S7) and jlevy T-035/T-036 statistics (S2.2)

- **Directory:** /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S7/s7-front
- **Run:** 2026-09-26, 13:00–13:25 CEST (web checks at 11:00–11:20 UTC). Everything was read-only: GitHub REST GET, raw files to stdout, WebSearch/WebFetch. Nothing was cloned, and no data files (.gz/.zip) were downloaded.
- **CPU:** about 3 s in total (exact identity checks), i.e. about 0.001 CPU-h of the 0.1 CPU-h cap.
- **Baseline:** 25 Sep 2026 (design/results/assess-external-frontier.md, verify-external-and-jlevy-template.md).

## Gate report

front: new since 25.09 = **yes**.
- Kleddamag v1.1.0 (2026-09-26 06:48Z) **claims** s17 > 232001/50000 = 4.640020. It is not yet replayed by any third party.
- Guzhou R052 continuation (2026-09-25 16:50Z) gives 4.62003.
- Nothing else is new: no better packing, no new basin, no local or isolation theorem, no claim that s17 = U.
- jlevy/squares has not changed since 2026-09-25 10:54Z.

priority = **mixed**.
- **Ours first**, as far as we could search:
  - LOCAL-E1, the first rigorous n=17 isolation/local-optimality theorem. The method follows jlevy BC-240 (n=11).
  - The pocket inequality theorem: E1 is type-optimal for all block angles.
- **Preempted:**
  - The chain identity and the whole degree-18 closing system and minimal polynomials of E1. Sources: Gensane–Ryckelynck 2004 and Ellsworth 2023 on Kingbird square-17.svg. Our data matches exactly.
  - The Burns word **statement** L ≥ max(A,B), with the quintic. Source: Burns's blog, 5 Aug 2026; A equals our f and B equals our h exactly. Our contribution there is only the rigorous proof.

jlevy T-036:
- **cells:** 139,441,005 tree records = 19,883,887 branch + 21,834,304 dual-bound + 97,722,555 Farkas + 3 Trump-degenerate + 256 frontier. That is about 1.70e8 producer nodes and 8.6e8 LP solves.
- **L:** U. A node closes when its certified bound exceeds U_hi, with U_hi − U = 2.03e-45.
- **angles:** 6 squares exactly at 0°, and 5 at one common tilt. The tilt's half-tangent lies in [91442076901/250000000000, 73154061521/200000000000], a box of width 2.0e-6 around t* = 0.3657693076 (40.18°). The tilted squares are relaxed to inscribed rational square cores.
- **branching:** fail-first on the pair most overlapped at the LP optimum, with strong branching over 6. There is one child per candidate separating axis: 4 or 8, about 7 on average, of which about 1.7 are kept. The tree is split at depth 5 into 256 subtrees.
- **symmetry:** Z/4 quadrant rows × within-class order rows x + y/4, i.e. Z/4×S6×S5.

---

## A. What is new since 25 Sep 2026?

| Item | Date (UTC) | Content | Status |
|---|---|---|---|
| **Kleddamag v1.1.0** ([release](https://github.com/Kleddamag/17-squares-certified-bound/releases/tag/v1.1.0), commit 13821ddfa2) | release 2026-09-26 06:48; own 2-implementation check completed 2026-09-25 19:39 | **s(17) > 232001/50000 = 4.640020** (see details below) | OFFEN (claimed; not replayed by anyone else yet) |
| **Guzhou R052 continuation** (commit 6f64e4b206) | 2026-09-25 16:50 | **s(17) > 462003/100000 = 4.62003** (see details below) | OFFEN (claimed; superseded by 4.640020) |
| jlevy/squares | last push 2026-09-25 10:54 | Nothing new. PR #235 is still open, unmerged and has no comments. | — |
| Everything else | — | No better packing, no new basin, no local, isolation, pocket or chain theorem, no claim that s17 = U. Checked: arXiv, Kingbird, Friedman, Burns, Massaccesi, Mira, MacIver, Manifold, GitHub search. | VERMUTUNG (search-based) |

**Kleddamag v1.1.0 details:**
- Container L = 4613/1000, parent side A = 32950/33143.
- 2,048 orientation intervals.
- Point captures plus two new charge types:
  - weighted thresholds, with budget ⌊Σaᵢ/k⌋;
  - pairwise-intersecting winning-subset rules (Fano triples, budget 1).
- Budget M = 16,978,369,232 and Γ = 998,727,933, so 17Γ − M = 5,629 > 0 at scale 1e-9.
- Python (rational) and JavaScript (BigInt) sweeps agree.
- Gain over v1.0.0 is +0.0202289, closing 36.29 % of that gap. The **gap to U is now 0.0355101**.

**Guzhou R052 continuation details:** 15,727 intervals and an exact D4 site deformation. Surplus 17·999426274093 − 16990246659579 = 2 at 1e-12. A C++ replay was added.

**Notes**
- **Allen Chang is not an n=17 result.** A WebSearch summary claimed that "Allen Chang improved s(17) in September 2026". The primary Kingbird page shows that Allen Chang's improvements (GPT-5.6/GPT-6) are for **n = 68, 83 and 87**. s(83) "extends the s(17)" packing. The n=17 entry is unchanged: Bidwell 1998, based on Hämäläinen 1980.
- **Kleddamag's new charges escape jlevy's ceiling lemma.** Weighted thresholds can have capacity above 1. So jlevy's unreviewed capacity-one ceiling lemma (BC-387: a triangle-free family of 34 squares at side S blocks capacity-one certificates) does not directly bound Kleddamag's new architecture.
- **jlevy's reconsideration threshold is now met.** jlevy's plan says a first-party n=17 counting producer is reconsidered "only if the ceiling is at least 4.64". Kleddamag has now reached 4.64002 empirically.

## B. Priority assessment for our Phase-1 results

All identity checks are in `priority_checks.py`: sympy plus python-flint, 16 PASS including 5 negative controls, exit 0. `check_PL_node.js` (Node BigInt) is a second-language check, also exit 0.

| Our result | External prior or parallel work | Verdict |
|---|---|---|
| **LOCAL-E1**: sup-norm chart radius 0.01 in chart B′, zero first-order cones, moduli, growth L − U > 0.006741δ | **For n=17: none found.** jlevy n-017.md only says E1 is "not rigid" (translation screen: 2 squares move, 0.071507) and that the packing is "not yet independently verified here". Kleddamag only checks the upper packing. MacIver lists Krawczyk exactification as an unexecuted conjecture. Mira's RESULTS.md (2026-09-20) mentions unspecified "computer-assisted local results around Bidwell", with no theorem and no files. **Method precedent:** jlevy BC-240 for n=11 (Trump; launched 2026-09-06, closure review BC-382 on 2026-09-24): exact positive stresses give zero cones, then face-LP modulus, then a second-order remainder, giving ρ_row = 0.0040426. Our chart B′ additions (struts, shelf row, rattler dropped, SAT and SLOT confinement) handle E1's non-rigidity, which BC-240 did not need. | **Ours first** for the result, as far as searchable (VERMUTUNG). The method is jlevy's: cite BC-240, BC-241 and BC-382. |
| **Pocket theorem**: in E1's type L ≥ U for every block angle, with equality only for the E1 family; Res_w = −16t²(t−1)⁴(t+1)⁴P_t | **The closing system and all minimal polynomials are prior art.** Kingbird [square-17.svg](https://kingbird.myphotos.cc/packing/square-17.svg) (Last-Modified 2024-12-29) gives "First high-precision analytic solution by Gensane and Ryckelynck before May 19, 2004" (DCG 34 (2005), doi 10.1007/s00454-004-1129-z, p. 11) and "Exact polynomial root solution by David Ellsworth on June 4, 2023", confirmed by Boris Alexeev. It lists the 3-equation system in (s, a, b): the chain equation plus two pocket equations for square 7. It also lists s = Root[P_L] (**identical** to our P_L), cos a = Root[deg-18 poly], which is **exactly** the image of our P_t under x = 2t/(1+t²), and csc b = Root[deg 18], which is **exactly** the minimal polynomial of (1+w0²)/(2w0) from our K data, i.e. square 7's angle 36.62378638344658932° (`pocket_angle_check.py`: 5 PASS, 1 negative control, exit 0). jlevy n-017.md restates degree 18 and the G&R derivation. **The inequality theorem itself has no external counterpart found.** jlevy T-036 is a different restriction: fixed angles, all centres free, n=11. | **Mixed.** The closing condition and polynomials are **preempted** (2004/2023). Our explicit resultant factorization is a new derivation of known data. The **type-optimality inequality is ours first** (VERMUTUNG). |
| **Chain identity** L(cos θ + sin θ) = 3 + 2cos θ + 3sin θ, i.e. U = (t+1)(t+5)/(1+2t−t²), shared by E1 and Burns | **E1:** Kingbird eq. 1, s + (s−2)tan a − 3sec a = 3 with a = 90° − θ, is identical (sympy simplify = 0 and a u-polynomial identity; a wrong chain is rejected). **Burns:** his certificate A(θ) = (3+2q+3c)/(q+c), 5 Aug 2026, equals our f exactly. The remark that the curve is "shared" is not stated anywhere, but it is immediate from the two published forms. jlevy's review gives the n=11 analogue: Trump's side (6u+4)/(1+2u−u²), i.e. L(c+s) = 2+2c+3s (checked numerically, residual 8e-31). | **Preempted** (both halves published). The "shared" remark is a trivial corollary. |
| **Burns word theorem** L ≥ max(f(b), h(b)) ≥ L_B, with h = 1 + (sc+s²+3s+2c²+2c)/(1+cs) and the L_B quintic | **Burns's blog, "n=17 Square Packing: A Near-Record Arrangement", 5 Aug 2026:** A = (3+2q+3c)/(q+c) ≡ our f; B = (2c²+2qc+3q²+3c+2q)/(1+qc) ≡ our h (exact). He writes "for any chosen common angle in this family, the container must satisfy both bounds", W = max(A,B), minimum at A = B. His crossing quintic is 5q⁵+5q⁴+3q³−3q²−3q+1, and W⁵−11W⁴+41W³−37W²−81W+19 ≡ our L_B quintic (parsed from both sources and compared). His "certificates" are schematic, with no written proof and no explicit hypotheses. | **Statement preempted by Burns** (must be cited as the source of the statement, both functions and both quintics). **Ours:** a complete human proof with explicit word hypotheses, the non-tight version, the one-line pocket form L cos²b ≥ 1+2cos b+2cos 2b, and the factor (L−5)·quintic. |
| Side items | Octagon-lemma constant (1+ω(a−b))/2 = MacIver's H(δ) = (1+cos δ+sin δ)/2 (Aug 2026, elementary separating-axis fact). E1 slider and rattler facts: jlevy's translation screen (2 movable squares, 0.0715). B1 general layered-chain lemma (any family, disjointness not needed): no general external statement found; only specific chains (Kingbird eq. 1, Burns A/B). | Cite MacIver and jlevy. B1 as a general lemma: ours (VERMUTUNG). |

## C. jlevy n=11 statistics (calibration for S2)

**Sources:**
- [exp-231](https://github.com/jlevy/squares/blob/db3f5f31ca/packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-231-h236-rung-zero-cell-tree.md)
- [exp-232](https://github.com/jlevy/squares/blob/db3f5f31ca/packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-232-h236-rung-zero-closed.md)
- [closed-tree review](https://github.com/jlevy/squares/blob/db3f5f31ca/docs/project/reviews/review-2026-09-24-rung0-closed-tree.md)
- [frozen run record](https://github.com/jlevy/squares/blob/db3f5f31ca/packing/campaign/series/series-000-smoke-and-calibration/results/agenda-042/exp-232-h236-frozen.txt)
- [fixed_angle_tree.py docstring](https://github.com/jlevy/squares/blob/db3f5f31ca/packing/cases/trump11/fixed_angle_tree.py)
- [exp-234](https://github.com/jlevy/squares/blob/db3f5f31ca/packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-234-h242-rung1-pilot.md)
- [PR #235 plan](https://github.com/jlevy/squares/blob/de282a855b37be5724b47f30cf793cd94d28e9d0/docs/project/specs/active/plan-2026-09-25-after-r052-planning.md)
- [RESULTS.md T-035/T-036](https://github.com/jlevy/squares/blob/db3f5f31ca/packing/frontier/RESULTS.md)
- [BC-240](https://github.com/jlevy/squares/blob/db3f5f31ca/packing/cases/trump11/isolation-theorem.md)
- [exp-228](https://github.com/jlevy/squares/blob/db3f5f31ca/packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-228-h238-descent-filtered-census.md)

These are external reports that we did not replay. Our only arithmetic check is consistency: the records sum exactly to 139,441,005, and the Farkas share is 81.7 %.

| Quantity | Value |
|---|---|
| Problem (T-035/T-036, H-236) | Family F_{6,5}: 6 unit squares at orientation exactly 0, and 5 sharing one orientation mod π/2 with half-tangent in [91442076901/250000000000, 73154061521/200000000000]. That box has width 2.000001e-6 and contains t* ± 1e-6, with t* = 0.365769307604677 (tilt 40.1819°). Centres and side are free; the container is [0,S]². |
| Relaxation | Each tilted square is replaced by an **inscribed square core** of rational side λ (15 digits) at the box-midpoint half-tangent, valid for the whole window. It is a square, not an octagon: 4 normals instead of 8, which halves the branching. The loss is below 1e-6 in side at this window. Axis squares are exact. |
| Side / target | U(11) = 3.877083590022814… (exact, degree 8). A leaf closes if the certified dual bound exceeds U_hi (U_hi − U = 2.03e-45). |
| Node LP | Minimise S subject to containment, the fixed separating half-planes of the pairs branched so far, and the symmetry rows. Variables lie in the box [0,4]. HiGHS (via scipy) proposes the dual in floats; the exact bound is evaluated in Fraction arithmetic. |
| Branching | The branched pair is the one most overlapped at the LP optimum (smallest overlap over its axes, maximised over pairs). `--strong 6` means strong branching over the 6 most violated pairs. There is one child per candidate separating axis, from the union of both cores' edge normals: 4 for same-orientation pairs, 8 for axis–tilted pairs. Children are taken in natural order. Top tree split at depth 5 into 256 subtrees. |
| Symmetry | Quadrant rows Σ_class x_i − (m/2)S ≥ 0 (same in y) on the tilted class, plus order rows by x + y/4 within each class, i.e. Z/4 × S6 × S5. Reflections are outside the family, because they map the tilt to π/2 − θ*, whose half-tangent is 0.464. |
| Leaf types | c (dual bound > U_hi): 21,834,304. f (Farkas): 97,722,555, which is 81.7 %. t (Trump-degenerate, enclosure within ρ, closed by BC-240 clause 1): 3, in subtrees 93, 109 and 117. u (unresolved): 0. Frontier markers s: 256. Branch nodes: 19,883,887. **Total records: 139,441,005.** |
| Nodes, LPs | About **1.70e8 producer nodes** and **8.6e8 LP solves** (about 5 per node). Partial subtrees were re-grown from scratch, so the producer count is larger than the final tree. Four runs: M1 1.1e7 nodes in 3,300 s on 8 workers, R1 6.7e7 in 9,118 s on 8, R3 about 4.1e7 in 11,409 s on 10, R4 5.12e7 in 14,350 s on 9 (2.62e8 LPs). |
| Depth | Leaves peak at **depth 19–21 of 55 pairs**, and each branch node keeps **about 1.7 of its 7 children**. This comes from the rung-1 pilot trees plus 4 extra box runs (PR #235 plan), not from a published T-036 depth histogram. The best LP value at every expanded node is within 1e-6 of the target. |
| CPU | About 38,177 s of producer wall time on 8–10 workers, which is **about 95 worker-hours** (baseline: about 98 core-h). The host was at load 80–150, so this is an upper estimate. The reader took 2,414 s on 10 workers, about 6.7 worker-hours. Throughput in R4 was about 400 nodes per worker-second, i.e. **about 1.4e6 nodes per worker-hour**. The tree is 7.8 GB and kept off-record, with a SHA-256 manifest. |
| Estimates vs reality | The H-236 a-priori estimate was "≤ 10⁶ nodes / 2 h". X-046 estimated 10³–10⁵ LPs per box. The actual count was 1.7e8 nodes, **3–4 orders of magnitude larger**. The n=5 control closed in 229 nodes; jlevy reads this as a per-square factor of about 6–7. **Knuth probes exist** (20,000 probes at strong 6 and 100,000 at strong 1; `exp-231-knuth-strong{6,1}.json.gz`, about 6 KB each), but they are data files and were not read. |
| Per-region data | Subtree sizes are very uneven. The heaviest, subtree 128 (7,987,265 nodes), contains **no** Trump leaf. The Trump subtrees 93, 109 and 117 have 4.37M, 0.65M and 0.23M records. Many frontier cells close at once: subtrees 50, 90, 138 and 190 each consist of a single Farkas leaf, and 89 subtrees finished within M1's first 3,300 s. **Boxes away from the optimum are not cheaper** (exp-234): 18 boxes at 6°–43.5°, widths 1e-4 to 1e-2, capped at 150k nodes per subtree, reached a closed measure of 0.624–0.672 after 3.49–4.04M nodes each, with no trend in tilt or width. **Targets 3.90 and 3.95 (U + 0.023 and U + 0.073) behave like U.** jlevy's diagnosis: the LP ignores every unbranched pair, so a useful per-node bound must be counting-type. Certificates found at one tilt hold across a box 1e-2 wide. |
| Margins | Smallest certified margin 6.04e-10 above U_hi. Sampled heavy subtrees have margins 3.1e-7 to 4.5e-6. The enclosure reach of the t leaves is 2.93e-5, against ρ = 4.04e-3. |
| Ratings | T-035 V4/C5 (machine-verified reduction). T-036 V3/C2 (composed with BC-240; "apparently-novel", S3). |
| **BC-240** (method and radius) | Labelled, anchored 33-coordinate sup-norm chart with the side fixed at U. Exact witness in Q(u), degree 8. Active set of 20 wall rows and 22 pair rows (42×33). 512 raw branches reduce to 128 derivative-distinct ones. Each has an exact positive stress with A_bᵀλ = 0 and rank 33, so every first-order cone is {0}. Modulus κ_b is computed from 66 face LPs per branch (8,448 per pass; κ_uniform = 0.01148). K = 4972105219/5e8 = 9.944. ρ = min(2κ/K, caps): **ρ_row = 808514697/2e11 = 0.0040426**, ρ_uniform = 288616983/1.25e11 = 0.0023089. Caps: box 1/64, inactive gap 0.0058755, symmetry 1/16. C_row = 12.873. Checked by BC-241 (a source-distinct checker) and BC-382 (full replay, 24 Sep). |
| n=11 far-region results | No rigorous result beyond Stromquist 2003 Thm 3 (0°/45° patterns give ≥ 3.885618 = U + 0.008534) and the transfer strips (1.8465° around the axes, 0.1263° around the 0/45 pattern). The exp-228 FLOAT census (1,000 terminals) finds that the only descent-stable minimum below 3.885618 is Trump (363 hits). Within U + 0.02 it finds Stromquist's 3.8856181, a two-class minimum at 0°/41.56° with side 3.8867460, and a three-class minimum at 3.8943219. X-046 says the far region is "priced by two unmeasured constants" c and V(ε), putting it "between a week and never". Rung 1 is priced out (exp-234). BC-388 (side-profile census), BC-389 (two-class certificate closing a rung-1 box at 20°) and BC-390 (rung 0 at half-width 1e-4, about 1.7e8 nodes) are planned but have not run. |

## D. Implications for the plan

1. **G1 report / counting frontier.** Record Kleddamag's 4.640020 as a **claimed** external bound; the gap to U is now 0.0355. The verified-by-others value is still 4.62002 (R052, V4/C3 at jlevy).
   - If a verified number matters for G1 or G2, either replay v1.1.0 (Python plus Node; 2,048 intervals; cost unknown) or wait for jlevy's intake.
   - For **S2 variant (d)** (static charge table), use v1.1.0's certificate (weighted thresholds and intersecting rules), not R052-type weights. It is the strongest public per-square charge.
2. **S3 manuscript (LOCAL-E1 + pocket), mandatory changes.**
   - Cite jlevy BC-240, BC-241 and BC-382 as the method. Cite Gensane–Ryckelynck (DCG 2005) and Ellsworth 2023 (Kingbird square-17.svg) for the closing system and the degree-18 polynomials. Cite Burns (2026) for the chain form A and the Burns two-certificate statement. Cite MacIver for H(δ), and jlevy's translation screen for the sliders.
   - Reword "U is exactly the closing condition of chain + pocket" as a re-derivation, via a resultant identity, of the known closing system, plus the **new inequality version** for the whole type.
   - Reword the Burns theorem as a **rigorous proof of Burns's two-certificate bound** (explicit hypotheses and a non-tight version).
3. **S4 (Burns word, open type).** It remains new, since Burns has no open-type or loss-term version, but it must be framed as extending Burns's A/B.
4. **S2 (gate).** jlevy's data predicts a clear No-Go for the base variant (a) at n=17:
   - rung 0 at n=11 needed 1.7e8 nodes for a 2e-6 box;
   - far boxes and targets far above U are no cheaper;
   - the per-square factor of 6–7 extrapolates to about 8e12–2e13 nodes for the E1 pattern (VERMUTUNG).
   So the absolute Go criterion (≤ 1e10 for every pattern, including the cross family and S007) can only be met by variants (b)–(e), with a counting-type per-node bound.
   - **Calibration target for S2.1:** reproduce jlevy's box (F_{6,5}, half-width 1e-6, target U, inscribed cores, strong 6) at order 1e8 nodes, within a factor 100.
   - The Knuth-probe files `exp-231-knuth-strong{1,6}.json.gz` would give an external check of estimate against true size on the same tree. **Reading them needs permission, because they are data files.**
5. **S6 (far region).** No n=17 far-region theorem exists externally, and at n=11 only Stromquist and the strips exist. SIX-TILT or FULL-RING would be the first of their kind.
6. **Priority risk.** Nobody else is working on E1 local optimality right now. jlevy's plan lists no n=17 local item, though its BC-240 template is ready. The field moves fast (Kleddamag gained +0.02 overnight). A dated internal record of LOCAL-E1 and the pocket theorem, e.g. a commit hash or signed timestamp, is advisable; that is the user's decision. Re-run S7 before G2 and before any publication.

## Files (all SHA-256 in MANIFEST.json)

- `RESULT.md` (this file), `STATE.md`, `sources.json` (the sources table in machine-readable form).
- `priority_checks.py`: exact identity checks (sympy plus python-flint), 16 PASS including 5 negative controls, exit 0.
- `check_PL_node.js`: second-language check of P_L (Node BigInt), exit 0.
- `pocket_angle_check.py`: Kingbird csc(b) degree-18 polynomial against our square-7 angle w0 (flint plus sympy resultant, numeric sanity check, negative control), exit 0.
- Evidence extracts, each a few lines of raw text used as inputs to the checks:
  - `jlevy_n017_minpoly_de282a8.txt`: the minimal-polynomial line of jlevy n-017.md at de282a8.
  - `kingbird_square17_svg_header.txt`: the header comment of square-17.svg, fetched 2026-09-26.
  - `burns_formulas_extract.txt`: the formulas transcribed from Burns's post.

## Unfinished / open

- Kleddamag 4.640020 has not been replayed, by us or anyone else.
- The Gensane–Ryckelynck paper was not read in full (paywalled; abstract only). It is unverified whether they claimed anything like local optimality for n=17; the abstract does not.
- The Medium article returns HTTP 403 and remains unread.
- Mira's "computer-assisted local results around Bidwell" are unspecified.
- The Knuth-probe files were not read (data-file rule).
- Search coverage: GitHub, the web (English), arXiv and Manifold only. Social media, Discord, Zhihu and Google Scholar were not checked.
- jlevy has published no T-036 depth histogram. The depth statement comes from the rung-1 pilot and extra boxes.
