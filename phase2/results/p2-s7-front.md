# Result: p2-s7-front

## label
p2-s7-front

## dir
/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S7/s7-front

## gate_report
front: new since 25.09 = yes. Kleddamag v1.1.0 (2026-09-26 06:48Z) CLAIMS s17 > 232001/50000 = 4.640020 (2,048 intervals; weighted thresholds and pairwise-intersecting subset rules; 17Γ−M = 5629 at 1e-9; not yet replayed by anyone else). Guzhou R052 continuation gives 4.62003 (2026-09-25 16:50Z). Gap to U is now 0.0355. No better packing, no new basin, no local/isolation/type theorem, no claim that s17 = U. jlevy unchanged since 2026-09-25 10:54Z.
priority = mixed.
- Ours first (as far as searchable): LOCAL-E1 (method = jlevy BC-240, n=11) and the pocket type-optimality inequality.
- Preempted: the chain identity and the whole E1 closing system, including the degree-18 polynomials of s, cos a and csc b. Sources: Gensane–Ryckelynck 2004 and Ellsworth 2023 on Kingbird square-17.svg; exact matches with our data, 3 checkers.
- Preempted: the Burns word statement L ≥ max(A,B) with both quintics (Burns's blog, 2026-08-05; A ≡ our f, B ≡ our h exactly). Only our rigorous proof is new.
jlevy T-036:
- cells = 139,441,005 records (19,883,887 branch + 21,834,304 dual + 97,722,555 Farkas + 3 Trump-degenerate + 256 frontier); about 1.70e8 producer nodes and 8.6e8 LPs.
- CPU: about 95 worker-hours producer and 6.7 worker-hours reader.
- L = U (a node closes iff its certified bound > U_hi; U_hi − U = 2.03e-45).
- angles = 6 exactly at 0°, plus 5 at one common tilt with half-tangent in [91442076901/2.5e11, 73154061521/2e11] (width 2e-6 at t* = 0.3657693, 40.18°). Tilted squares are relaxed to inscribed rational square cores.
- branching = the most-overlapped pair at the LP optimum, strong branching over 6, one child per separating axis (4 or 8; about 7 on average, about 1.7 kept). Split depth 5 gives 256 subtrees.
- symmetry = Z/4 quadrant rows × S6×S5 order rows.
- Leaves peak at depth 19–21 of 55 (from rung-1 pilot trees, not the T-036 tree). Far boxes and targets above U are not cheaper.

## summary
This is the external front check (S7) and the jlevy statistics read-out (S2.2). All reading was read-only (GitHub API, raw files, web). CPU use was about 3 s, for exact identity checks with negative controls.

(a) What is new since 25 Sep 2026. Two new lower-bound claims:
- Kleddamag v1.1.0 (26 Sep 06:48 UTC) claims s(17) > 232001/50000 = 4.640020.
  - Setup: 2,048 orientation intervals. Besides point captures it uses two new charge types: weighted thresholds with budget floor(Σaᵢ/k), and pairwise-intersecting winning-subset rules.
  - Result: M = 16,978,369,232, Γ = 998,727,933, 17Γ − M = 5,629. Two of Kleddamag's own exact implementations agree.
  - This is +0.0202 over v1.0.0, and the gap to U is now 0.0355. Nobody else has replayed it yet.
- Guzhou's R052 continuation (25 Sep 16:50 UTC) gives 4.62003.
Nothing else is new: no better packing, no new basin, no local or isolation theorem, no claim that s17 = U. jlevy/squares has not changed since 25 Sep 10:54 UTC; PR #235 is still open. Kingbird, Friedman, Burns, Massaccesi, Mira, MacIver, arXiv, Manifold and GitHub search show nothing on n=17 structure. A WebSearch summary claiming Allen Chang improved s(17) is false: the primary page shows his results are for n = 68, 83 and 87.

(b) Priority of our Phase-1 results is mixed.
- LOCAL-E1: nothing comparable exists for n=17, so it appears to be ours first. The method comes from jlevy's BC-240 (n=11, ρ = 0.0040426), which must be cited.
- Pocket theorem: the E1 closing system and all three degree-18 minimal polynomials (side s, cos a, csc b) are prior art.
  - Gensane–Ryckelynck published the analytic solution before May 2004. David Ellsworth published the exact polynomial-root solution on 4 June 2023, confirmed by Boris Alexeev. Both are on Kingbird's square-17.svg.
  - Our P_L is coefficient-identical to the published polynomial. Kingbird's cos a polynomial is exactly the image of our P_t. Its csc b polynomial is exactly the minimal polynomial from our square-7 data.
  - What is new is the type-optimality inequality (L ≥ U for all block angles, with equality only for the E1 family) and the explicit resultant factorization.
- Chain identity: preempted twice. Kingbird's first equation, s + (s−2)tan a − 3 sec a = 3, is our identity for E1. Burns's certificate A (5 Aug 2026) is the same function for his packing.
- Burns word theorem: the statement is Burns's own. He published A ≡ our f and B ≡ our h, argued that W = max(A,B) for any common angle, and gave both quintics. His "certificates" are schematic with no written proof, so our contribution is the rigorous proof with explicit hypotheses.
- Also cite MacIver's H(δ) for our octagon-lemma constant.

(c) jlevy's T-036 tree (numbers as reported):
- 139,441,005 records: 19.9M branch nodes, 21.8M dual-bound leaves, 97.7M Farkas leaves, 3 Trump-degenerate leaves closed by BC-240.
- About 1.70e8 producer nodes and 8.6e8 LP solves, roughly 95 worker-hours on a heavily loaded host.
- Family: 6 squares at 0° plus 5 at a common tilt whose half-tangent lies in a box of width 2e-6. Side L = U. Tilted squares are replaced by inscribed rational square cores.
- Branching: fail-first on the most-overlapped pair, strong branching over 6, one child per separating axis.
- Symmetry: Z/4 × S6 × S5.
- Leaves peak at depth 19–21 of 55 pairs; about 82% are Farkas certificates.
- A-priori estimates were 10³–10⁴ times too low.
- Boxes far from the optimum, and targets up to U + 0.073, are not cheaper, because the LP ignores every pair that has not yet been branched on.

Implications:
- S2: the plain LP cell tree (variant a) will be No-Go at n=17. The extrapolated size is about 8e12–2e13 nodes, so a Go needs a counting-type bound at each node. For the static charge table (variant d), use Kleddamag's v1.1.0 charges.
- S3: the manuscript must add the citations above and reword the closing-condition and Burns claims.
- S4: frame it as extending Burns's A/B bounds to an open type.
- S6: no external far-region theorem exists, so ours would be the first of its kind.
- Run S7 again before G2 and before any publication.

## milestones
- {"name": "A: external front scan since 25.09", "reached": true, "detail": "All listed sources checked, with last-change dates. New: Kleddamag v1.1.0 claims 4.640020 (2026-09-26 06:48Z); Guzhou R052 continuation gives 4.62003 (2026-09-25 16:50Z). Nothing else new. See sources.json."}
- {"name": "B: priority check with exact identity checks", "reached": true, "detail": "priority_checks.py: 16 PASS, including 5 negative controls, exit 0. check_PL_node.js: Node BigInt, exit 0. pocket_angle_check.py: 5 PASS, exit 0. Findings: E1 closing data (s, cos a, csc b) and the chain equation are published (Gensane–Ryckelynck 2004 / Ellsworth 2023, Kingbird). Burns's A/B equal our f/h (Burns blog, 2026-08-05). LOCAL-E1 and the pocket inequality theorem have no external counterpart."}
- {"name": "C: jlevy T-035/T-036 calibration numbers for S2", "reached": true, "detail": "Collected: problem statement, relaxation, LP, branching rule, symmetry, leaf-type counts, nodes, LP solves, CPU, per-region data (exp-234; subtree sizes), BC-240 method and radius, n=11 far-region status. The Knuth-probe values (exp-231-knuth-strong{1,6}.json.gz) were not read because they are data files."}
- {"name": "Deliverables", "reached": true, "detail": "RESULT.md, sources.json, STATE.md, check scripts and evidence extracts, MANIFEST.json with SHA-256 hashes."}

## claims
- {"claim": "Kleddamag v1.1.0 (released 2026-09-26 06:48 UTC, commit 13821ddfa2) claims s(17) > 232001/50000 = 4.640020. Its data: 2,048 intervals; point, weighted-threshold and pairwise-intersecting-rule charges; M = 16978369232, Γ = 998727933. The headline arithmetic is consistent: 17Γ−M = 5629 and (4613/1000)/(32950/33143) = 232001/50000.", "status": "OFFEN", "evidence": "Release notes, README, METHOD.md and PROOF.md at 13821ddfa2. We rechecked the arithmetic in Python Fractions. The bound itself has not been replayed by us or by any third party.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S7/s7-front/sources.json"]}
- {"name": "x", "claim": "Guzhou R052 continuation (2026-09-25 16:50 UTC, commit 6f64e4b206) claims s(17) > 462003/100000 = 4.62003. Data: 15,727 intervals; surplus 17·999426274093 − 16990246659579 = 2 at 1e-12.", "status": "OFFEN", "evidence": "Repository README and commit file list; surplus rechecked. Not replayed.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S7/s7-front/sources.json"]}
- {"claim": "Between 25 Sep and 26 Sep 2026 11:20 UTC, none of the checked sources published a better packing than E1, a new basin, a local, isolation or type-optimality theorem for E1 or Burns, or a claim that s17 = U.", "status": "VERMUTUNG", "evidence": "Search-based. Checked: jlevy (no push after 2026-09-25 10:54Z), Guzhou, Kleddamag, Mira, MacIver, Burns's blog, Massaccesi's blog, Kingbird and Friedman pages, the arXiv API (8 queries), the Manifold API, and GitHub repository and code search.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S7/s7-front/sources.json"]}
- {"claim": "Our P_L (e1_exact.json) is coefficient-for-coefficient identical to the degree-18 minimal polynomial of Bidwell's side published on Kingbird and in jlevy n-017.md.", "status": "VERIFIZIERT-EXAKT", "evidence": "Checked three ways: Python integers, python-flint fmpz_poly, and Node BigInt. A tampered coefficient is rejected in each. Exit code 0.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S7/s7-front/priority_checks.py", "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S7/s7-front/check_PL_node.js", "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S7/s7-front/jlevy_n017_minpoly_de282a8.txt"]}
- {"claim": "Kingbird square-17.svg (Last-Modified 2024-12-29) credits Gensane–Ryckelynck (analytic solution, before May 2004) and Ellsworth (exact polynomial-root solution, 4 June 2023, confirmed by Alexeev). Its equation 1, s+(s−2)tan a−3 sec a = 3, is our chain identity L(cos θ+sin θ) = 3+2cos θ+3sin θ with a = 90°−θ. Its degree-18 polynomial for cos a is exactly Res_t(P_t, x(1+t²)−2t). Its degree-18 polynomial for csc b is exactly the minimal polynomial of (1+w0²)/(2w0) from our K data, i.e. square 7's angle. So the E1 closing system and all its minimal polynomials are prior art.", "status": "VERIFIZIERT-EXAKT", "evidence": "Two symbolic paths: sympy simplify and a polynomial identity in u = tan(θ/2). Resultants via sympy, comparison in python-flint. Negative controls rejected: a wrong chain (3+2c+2s) and perturbed polynomials. Exit code 0 for both scripts.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S7/s7-front/priority_checks.py", "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S7/s7-front/pocket_angle_check.py", "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S7/s7-front/kingbird_square17_svg_header.txt"]}
- {"claim": "Burns's blog post (2026-08-05) contains our Burns word statement. His A(θ) = (3+2q+3c)/(q+c) equals our chain f(b), and his B(θ) = (2c²+2qc+3q²+3c+2q)/(1+qc) equals our h(b), under θ = 90°−b. He writes W = max(A,B) for any common angle in the family. His quintic W⁵−11W⁴+41W³−37W²−81W+19 is our L_B quintic. Our new contribution is only the rigorous proof, with explicit word hypotheses and the non-tight version.", "status": "VERIFIZIERT-EXAKT", "evidence": "sympy simplify gives 0, confirmed by a u-polynomial identity. The quintic was parsed from both sources and compared. A tampered h and a perturbed quintic are rejected. Burns gives no written proof: his 'certificates' come with a schematic diagram only.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S7/s7-front/priority_checks.py", "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S7/s7-front/burns_formulas_extract.txt"]}
- {"claim": "LOCAL-E1 appears to be the first rigorous local-optimality and isolation theorem for n=17. Its method follows jlevy's BC-240 for n=11 (zero cones from exact stresses, face-LP modulus, second-order remainder), which must be cited.", "status": "VERMUTUNG", "evidence": "We found no external n=17 local theorem. jlevy n-017.md only records E1 as 'not-rigid' and 'not yet independently verified'. Kleddamag only checks the upper packing. MacIver's Krawczyk exactification is an unexecuted conjecture. Mira's RESULTS.md mentions unspecified 'computer-assisted local results around Bidwell', with no theorem and no files.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S7/s7-front/RESULT.md"]}
- {"claim": "No external counterpart was found for the pocket type-optimality inequality: in E1's type, L ≥ U for every block angle, with equality only for the E1 family.", "status": "VERMUTUNG", "evidence": "The closest analogues are Burns's heuristic max(A,B) for his own type and jlevy's T-036, which is a different restriction (fixed angles, all centres free, n=11).", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S7/s7-front/RESULT.md"]}
- {"claim": "jlevy T-036 tree, as reported: 139,441,005 records = 19,883,887 branch + 21,834,304 dual-bound + 97,722,555 Farkas + 3 Trump-degenerate + 256 frontier. About 1.70e8 producer nodes and 8.6e8 LP solves. Producer wall time 38,177 s on 8–10 workers (about 95 worker-hours); reader 2,414 s on 10 workers. Throughput about 1.4e6 nodes per worker-hour. Family F_{6,5} on a half-tangent box of width 2e-6, target U. Leaves peak at depth 19–21 of 55 pairs.", "status": "FLOAT", "evidence": "External report, not replayed. Sources: exp-231, exp-232, review-2026-09-24-rung0-closed-tree, the frozen-run record, and the PR #235 plan. Our exact arithmetic confirms the record sum is 139,441,005 and the Farkas share is 81.7%.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S7/s7-front/RESULT.md"]}
- {"claim": "At n=11, jlevy's LP cell tree is no cheaper far from the optimum. In 18 rung-1 boxes at 6°–43.5° and widths 1e-4 to 1e-2, each closed only 0.624–0.672 of its measure after 3.5–4.0M nodes, with no trend in tilt or width. Targets 3.90 and 3.95 behave like U. The heaviest subtree (128, 8.0M nodes) contains no Trump leaf.", "status": "FLOAT", "evidence": "External measurements: exp-234, the PR #235 plan and the closed-tree review.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S7/s7-front/RESULT.md"]}
- {"claim": "With jlevy's relaxation, a rung-0 cell tree for E1's angle pattern at n=17 would need about 8e12–2e13 nodes. This is jlevy's per-square factor of 6–7 applied to 1.7e8. So a plain LP cell tree (S2 variant a) cannot meet the 1e10 Go threshold.", "status": "VERMUTUNG", "evidence": "Extrapolation only: 1.7e8·6^6 = 7.9e12 and 1.7e8·7^6 = 2.0e13.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S7/s7-front/RESULT.md"]}
- {"claim": "'Allen Chang improved s(17) in September 2026' (a WebSearch summary) is false. The primary Kingbird page credits Allen Chang (GPT-5.6/GPT-6) with n = 68, 83 and 87. s(83) 'extends the s(17)' packing. The n=17 entry is still Bidwell 1998.", "status": "WIDERLEGT", "evidence": "We parsed the text of kingbird squares_in_squares.html (Last-Modified 2024-09-24... see sources.json; page sha256 b99c3265...).", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S7/s7-front/sources.json"]}
- {"claim": "jlevy's unreviewed capacity-one ceiling lemma (BC-387: a triangle-free family of 34 squares at side S blocks certificates at S) does not directly bound Kleddamag's new weighted-threshold features, because their capacity floor(Σaᵢ/k) can exceed 1. The pairwise-intersecting rules are still capacity-one in the lemma's sense.", "status": "VERMUTUNG", "evidence": "A one-line scope argument: two squares firing the same intersecting rule share a site, so they overlap. Two squares firing a weighted threshold need not.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S7/s7-front/RESULT.md"]}

## open_issues
- Kleddamag's 4.640020 has not been replayed by us or by any third party. Treat it as claimed until it is.
- Gensane–Ryckelynck (DCG 2005) is paywalled and only the abstract was read. It is unverified whether they claim anything like local optimality for n=17; the abstract does not.
- jlevy's Knuth-probe results (exp-231-knuth-strong{1,6}.json.gz, 20k and 100k probes on the same tree as T-036) were not read, because they are data files. They are the best available external ground truth for validating the S2.1 estimator.
- Mira's RESULTS.md mentions 'computer-assisted local results around Bidwell' with no details or files. There may be unpublished parallel local work.
- The Medium popular article is still HTTP 403.
- Search coverage: GitHub, the web (English), arXiv and Manifold only. Social media, Discord, Zhihu and Google Scholar were not checked.
- jlevy has published no depth histogram for the T-036 tree itself. The 'depth 19–21 of 55' statistic comes from rung-1 pilot trees plus 4 extra boxes.
- The reported T-036 CPU (about 95 worker-hours) is a wall×workers estimate on a host at load 80–150, not measured CPU.

## cpu_hours_used
```
0.001
```

## key_numbers
- Kleddamag v1.1.0 (2026-09-26 06:48Z): claims s17 > 232001/50000 = 4.640020; M = 16978369232, Γ = 998727933, 17Γ−M = 5629; 2,048 intervals; gap to U = 0.0355101
- Guzhou R052 continuation (2026-09-25 16:50Z): 462003/100000 = 4.62003; surplus 2 at 1e-12; 15,727 intervals
- Verified-by-others counting bound unchanged: 4.62002 (R052, jlevy V4/C3)
- P_L identical to Kingbird/jlevy degree-18 polynomial; Kingbird cos a and csc b polynomials are the exact images of our P_t and w0 (Ellsworth 2023; Gensane–Ryckelynck 2004)
- Burns (2026-08-05): A ≡ f, B ≡ h, W⁵−11W⁴+41W³−37W²−81W+19 ≡ our L_B quintic
- T-036: 139,441,005 records (19,883,887 b / 21,834,304 c / 97,722,555 f / 3 t / 256 s); about 1.70e8 nodes; 8.6e8 LPs; about 95 + 6.7 worker-hours; 7.8 GB tree
- T-036 box: half-tangent in [91442076901/250000000000, 73154061521/200000000000], width 2.0e-6, t* = 0.365769307604677 (40.1819°); U(11) = 3.877083590022814; U_hi−U = 2.03e-45
- T-036: min certified margin 6.04e-10; enclosure reach 2.93e-5 vs ρ = 0.0040426; heaviest subtree 7,987,265 nodes (no Trump leaf)
- exp-234: 18 far boxes, 3.49–4.04M nodes each, closed measure 0.624–0.672, no trend; a-priori estimates were 1e3–1e4 times too low
- BC-240: ρ_row = 808514697/2e11 = 0.0040426, ρ_uniform = 0.0023089, K = 9.944, 128 branches of rank 33, 8,448 face LPs per pass
- n=11 Trump side (6u+4)/(1+2u−u²) ⇔ L(c+s) = 2+2c+3s, the n=11 analogue of the E1/Burns chain 3+2c+3s
- Manifold 'better packing of 17?': 40.7% (last bet 2026-09-23)

## next_steps
- Lead decision: replay Kleddamag v1.1.0 (Python + Node, 2,048 intervals; cost unknown) before quoting 4.640020 as verified, or wait for jlevy's intake. Either way, report it in G1 as claimed.
- Ask the user for permission to read jlevy's two approx. 6 KB files exp-231-knuth-strong{1,6}.json.gz. They give the Knuth estimate against the true tree size (1.39e8 records / 1.70e8 nodes) for S2.1 estimator validation.
- S3.1 manuscript: cite jlevy BC-240/BC-241/BC-382 (method), Gensane–Ryckelynck 2005, Ellsworth 2023 / Kingbird square-17.svg (closing system and polynomials), Burns 2026 (chain form A, statement L ≥ max(A,B)), MacIver H(δ), and jlevy's translation screen. Reword 'U is the closing condition' as a re-derivation plus the new inequality theorem, and 'Burns theorem' as a rigorous proof of Burns's two-certificate bound.
- S2.3: build the static charge table (variant d) from Kleddamag v1.1.0's certificate, not from R052-type weights. Expect variant (a) to be No-Go; calibrate the n=11 engine against jlevy's box (F_{6,5}, half-width 1e-6, target U, inscribed cores, strong 6) at order 1e8 nodes.
- S4: frame the open-type Burns work as extending Burns's A/B certificates.
- Re-run S7 (about 20 min, 0 CPU) before G2 and before any publication. Optionally make a dated record of LOCAL-E1 and the pocket theorem to protect priority (user's decision).

## corrections_to_prior_work
- Phase-1 (BERICHT §0.2/§2, b3 results): the chain identity and 'U is exactly the closing condition of the pocket' are presented without attribution. The E1 closing system (chain equation plus two pocket equations) and all its degree-18 minimal polynomials (s, cos a, csc b) are published: Gensane–Ryckelynck before May 2004, and Ellsworth on 4 June 2023 with confirmation by Alexeev, on Kingbird square-17.svg. Our data matches exactly. New are only the inequality (type-optimality for all block angles) and the explicit resultant factorization.
- Phase-1 'Burns word theorem (BEWIESEN)': the statement W = max(A,B) for any common angle, both functions (A ≡ f, B ≡ h) and both quintics were published by Sam Burns on 5 Aug 2026. Our contribution is the rigorous proof with explicit hypotheses and the non-tight version; it must cite Burns.
- The Phase-1 octagon-lemma threshold (1+ω(a−b))/2 is MacIver's H(δ) = (1+cos δ+sin δ)/2 (Aug 2026) and should be cited.
- Baseline 25.09 (assess-external-frontier, verify-external): 'strongest public claimed lower bound = R052 4.62002' is superseded by Kleddamag v1.1.0, which claims 4.640020 (26.09), and by Guzhou's R052 continuation at 4.62003 (25.09 16:50Z).
- Baseline verify-external: the T-036 CPU of 'about 98 core-hours' becomes about 95 worker-hours from the stated worker counts (8, 8, 10, 9). The 'leaves at depth 19–21 of 55' statistic comes from rung-1 pilot trees plus 4 extra boxes, not from the T-036 tree.
- PLAN v2 S2 ('≈1,4–1,7·10⁸ Zellen bei n=11') is consistent, but the two numbers are different counts: 1.394e8 records in the final tree versus 1.70e8 producer nodes, which include partial subtrees that were discarded and re-grown.
